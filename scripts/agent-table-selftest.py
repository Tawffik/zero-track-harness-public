#!/usr/bin/env python3
"""agent-table-selftest - prove the table gate refuses what it says it refuses.

A gate nobody has seen refuse is a gate that prints a green line. This seeds the defects the
gate exists to catch, one per case, and asserts the exact refusal or alarm:

    A  a row that measures a result, carries a mechanism and returns to main -> exit 0, nothing red
    B  a row with no benchmark                            -> REFUSED
    C  a benchmark that counts commits                    -> REFUSED (activity, not a result)
    D  an agent in the lane registry with no row           -> REFUSED
    E  a row that has not moved inside its alarm window    -> ALARM
    F  a lane nobody is working                            -> ALARM
    G  a row that claims done and misses its benchmark     -> REFUSED
    H  a blocked row whose return channel names no agent   -> REFUSED
    I  an open row whose `brings-back` cell is empty       -> ALARM, and the row is still measured
    J  a row naming an agent the roster does not carry     -> ALARM (the lane that reads staffed and is not)
    K  a scheduled agent on the roster with no row         -> ALARM (every agent the scheduler keeps alive)
    L  a roster a week old                                 -> ALARM, and no row judged against it
    M  a `condition:` cell with no checker                 -> REFUSED
    N  a `condition:` cell naming a checker not in the tree -> REFUSED
    O  --write produces the benchmark page, the alarm page and the per-agent section
    P  --alarms-only exits 1 on a red row and 0 on a clean table
    Q  --strict on a clean table                          -> exit 0
    R  a lane that landed a file after its own marker      -> met
    S  a fresh marker with nothing landed after it         -> MISSED at zero, and not NOT-MEASURED
    T  a checkout that is not a git work tree              -> UNSEEN (never met, never MISSED), exit 6

    python3 scripts/agent-table-selftest.py        # exit 0 only when every case behaves
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "agent-table.py")
NOW = "2026-12-08T18:00:00+00:00"
MAIN = "main `agent-01M80KM63GD47E9MXKG17X0HB3`"
AGENT = "`agent-01M982BSJRQMAR2H3SG253PP2R`"
SPARE = "agent-01M986FXF8YTSYC56VWM32JKFR"
HEADER = ("| id | lane | agent | task | result | benchmark | alarm | last | state | return | brings-back |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")


def row(id="AT-01", lane="L", agent=AGENT, task="t", result="r",
        bench="landed(glob=_shared/out.md) target=1", alarm="24h",
        last="2026-12-08T17:00+00:00", state="open", back=MAIN,
        brings="wake: every 60 min"):
    return "| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |\n" % (
        id, lane, agent, task, result, bench, alarm, last, state, back, brings)


def roster(agents, stamp="2026-12-08T17:00:00+00:00", keeps="wake: every 60 min"):
    lines = ["# AGENT-ROSTER", "",
             "Read from the task scheduler at %s." % stamp, "",
             "| agent | name | what keeps it alive | platform |",
             "| --- | --- | --- | --- |"]
    for a in agents:
        lines.append("| `%s` | a lane agent | %s | no |" % (a.strip("`"), keeps))
    return "\n".join(lines) + "\n"


def fixture(rows, lanes=(AGENT,), roster_agents=(AGENT.strip("`"),), roster_stamp="2026-12-08T17:00:00+00:00",
            roster_text=None):
    tmp = tempfile.mkdtemp(prefix="agent-table-selftest-")
    os.makedirs(os.path.join(tmp, "_shared"), exist_ok=True)
    os.makedirs(os.path.join(tmp, "_knowledge"), exist_ok=True)
    with open(os.path.join(tmp, "_shared", "out.md"), "w", encoding="utf-8") as f:
        f.write("a deliverable\n")
    with open(os.path.join(tmp, "_shared", "AGENT-TASKS.md"), "w", encoding="utf-8") as f:
        f.write("# AGENT-TASKS\n\n" + HEADER + "".join(rows))
    with open(os.path.join(tmp, "_knowledge", "LANES.md"), "w", encoding="utf-8") as f:
        f.write("# LANES\n\n| Lane | Agent |\n| --- | --- |\n")
        for a in lanes:
            f.write("| some lane | `%s` |\n" % a.strip("`"))
    with open(os.path.join(tmp, "_shared", "AGENT-ROSTER.md"), "w", encoding="utf-8") as f:
        f.write(roster_text if roster_text is not None else roster(roster_agents, roster_stamp))
    return tmp


def git_fixture(marker, rows, commit_at="2026-12-08T12:00:00+0000"):
    """A fixture that is a git work tree, with one commit and a previous reading for every row.

    `moved()` counts files whose newest commit is after the row's own marker, so a case for it has to own
    both: real history to date the file, and the benchmark page this run reads the marker from.
    """
    tmp = fixture(rows)
    env = dict(os.environ, GIT_AUTHOR_DATE=commit_at, GIT_COMMITTER_DATE=commit_at,
               GIT_AUTHOR_NAME="selftest", GIT_AUTHOR_EMAIL="selftest@example.invalid",
               GIT_COMMITTER_NAME="selftest", GIT_COMMITTER_EMAIL="selftest@example.invalid")
    for cmd in (["init", "-q", tmp], ["-C", tmp, "add", "-A"], ["-C", tmp, "commit", "-qm", "fixture"]):
        subprocess.run(["git"] + cmd, capture_output=True, text=True, env=env)
    with open(os.path.join(tmp, "_shared", "AGENT-BENCHMARK.md"), "w", encoding="utf-8") as f:
        f.write("# AGENT-BENCHMARK\n\n| id | lane | benchmark | measured | target | met | read at |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n")
        for r in rows:
            rid = r.split("|")[1].strip()
            f.write("| %s | L | moved | x | >= 1 | yes | %s |\n" % (rid, marker))
    return tmp


def run(repo, *extra):
    proc = subprocess.run([sys.executable, GATE, "--repo", repo, "--now", NOW] + list(extra),
                          capture_output=True, text=True)
    return proc, proc.stdout + proc.stderr


CASES = []


def case(name, extra=(), want_exit=0, want_lines=(), forbid_lines=(), write_paths=()):
    def wrap(fn):
        CASES.append((name, list(extra), want_exit, want_lines, forbid_lines, write_paths, fn))
        return fn
    return wrap


@case("A a row that measures a result, carries a mechanism and returns to main", ["--strict"],
      want_lines=["met", "0 refused, 0 alarm"])
def _():
    return fixture([row()])


@case("B a row with no benchmark", want_lines=["REFUSED AT-01:", "benchmark` cell is empty"])
def _():
    return fixture([row(bench="")])


@case("C a benchmark that counts commits", want_lines=["REFUSED AT-01:", "counts activity"])
def _():
    return fixture([row(bench="commits(path=_shared/out.md) target=1")])


@case("D an agent in the registry with no row", want_lines=["REFUSED %s:" % SPARE, "no row"])
def _():
    return fixture([row()], lanes=(AGENT, SPARE))


@case("E a row that has not moved inside its alarm window", want_lines=["ALARM   AT-01", "no progress for 180 minute(s)"])
def _():
    return fixture([row(alarm="1h", last="2026-12-08T15:00+00:00")])


@case("F a lane nobody is working", want_lines=["ALARM   AT-01", "no agent is working this lane"])
def _():
    return fixture([row(agent="none", state="unmanned", brings="")])


@case("G a row that claims done and misses its benchmark", want_lines=["REFUSED AT-01:", "claims done"])
def _():
    return fixture([row(bench="landed(glob=_shared/absent.md) target=1", state="done")])


@case("H a blocked row whose return channel names no agent", want_lines=["REFUSED AT-01:", "stops silently"])
def _():
    return fixture([row(state="blocked", back="nobody")])


@case("I an open row whose brings-back cell is empty", want_lines=["ALARM   AT-01", "nothing brings this lane back",
                                                                  "REFUSED AT-01",
                                                                  "a lane with no mechanism is the defect this column "
                                                                  "exists to catch"],
      forbid_lines=[])
def _():
    return fixture([row(brings="")])


@case("J a row naming an agent the roster does not carry",
      want_lines=["ALARM   AT-01", "does not carry"])
def _():
    return fixture([row()], roster_agents=(SPARE,))


@case("K a scheduled agent on the roster with no row", want_lines=["ALARM   %s " % SPARE, "carries no row for it"])
def _():
    return fixture([row()], roster_agents=(AGENT.strip("`"), SPARE))


@case("L a roster a week old", want_lines=["ALARM   roster", "cannot say who is live"])
def _():
    return fixture([row()], roster_stamp="2026-12-01T17:00:00+00:00")


@case("M a condition cell with no checker", want_lines=["REFUSED AT-01:", "no checker"])
def _():
    return fixture([row(brings="condition: a day file is missing")])


@case("N a condition cell naming a checker not in the tree",
      want_lines=["REFUSED AT-01:", "not a file in this tree"])
def _():
    return fixture([row(brings="condition: something, checked by scripts/no-such-checker.py")])


@case("O --write produces both pages and the per-agent section", ["--write"], want_lines=["wrote"],
      write_paths=("AGENT-BENCHMARK.md", "ALARMS.md"))
def _():
    return fixture([row()])


@case("P --alarms-only exits 1 on a red row", ["--alarms-only"], want_exit=1,
      want_lines=["ALARM   AT-01", "nothing brings this lane back"])
def _():
    return fixture([row(brings="")])


@case("P2 --alarms-only exits 0 on a clean table", ["--alarms-only", "--strict"], want_lines=["0 alarm"])
def _():
    return fixture([row()])


@case("Q --strict on a clean table", ["--strict"], want_lines=["0 refused, 0 alarm"])
def _():
    return fixture([row()])


def main():
    failures = 0
    for name, extra, want_exit, want_lines, forbid_lines, write_paths, fn in CASES:
        repo = fn()
        try:
            proc, out = run(repo, *extra)
            problems = []
            if proc.returncode != want_exit:
                problems.append("exit %s, wanted %s" % (proc.returncode, want_exit))
            for want in want_lines:
                if want not in out:
                    problems.append("output does not carry %r" % want)
            for bad in forbid_lines:
                if bad in out:
                    problems.append("output carries %r" % bad)
            for path in write_paths:
                full = os.path.join(repo, "_shared", path)
                if not os.path.exists(full):
                    problems.append("--write did not write _shared/%s" % path)
            if name.startswith("O") and os.path.exists(os.path.join(repo, "_shared", "AGENT-BENCHMARK.md")):
                body = open(os.path.join(repo, "_shared", "AGENT-BENCHMARK.md"), encoding="utf-8").read()
                if "## Per agent" not in body:
                    problems.append("the benchmark page carries no per-agent section")
            if problems:
                failures += 1
                print("FAIL  %s\n      %s" % (name, "; ".join(problems)))
                print("      gate said:\n%s" % out.strip())
            else:
                print("ok    %s" % name)
        finally:
            shutil.rmtree(repo, ignore_errors=True)

    print("\n%d case(s) failed" % failures if failures else "\nall cases behaved")
    return 1 if failures else 0


@case("R a lane that landed a file after its own marker", ["--strict"],
      want_lines=["AT-01", "met", "1 file(s) matching _shared/out.md landed after this lane's last reading"])
def _():
    return git_fixture("2026-12-08T10:00+0000", [row(bench="moved(glob=_shared/out.md, since=self) target=1")])


@case("S a fresh marker with nothing landed after it", ["--strict"],
      want_lines=["AT-01", "MISSED", "0 file(s) matching _shared/out.md landed after this lane's last reading"],
      forbid_lines=["NOT-MEASURED"])
def _():
    return git_fixture("2026-12-08T14:00+0000", [row(bench="moved(glob=_shared/out.md, since=self) target=1")])


@case("T a checkout that is not a git work tree", ["--strict"], want_exit=6,
      want_lines=["UNSEEN", "NOT-MEASURED", "not a git checkout", "UNSEEN 1 of 1 row(s)"],
      forbid_lines=["met ", "MISSED"])
def _():
    return fixture([row(bench="moved(glob=_shared/out.md, since=self) target=1")])


if __name__ == "__main__":
    sys.exit(main())
