#!/usr/bin/env python3
"""harness-run-selftest - prove the runner can say no.

A runner nobody has seen refuse is a runner that prints a green line and means nothing. This
seeds the defects the runner exists to catch and asserts the exit code and the recorded state
for each:

    A  every link produces its result                     -> exit 0, verdict PASS
    B  a link exits 0 and writes nothing it declared      -> EMPTY, the chain stops, later links not-run, exit 1
    C  a link exits 2 (the "answered nothing usable" code) -> FAIL, the chain stops, exit 1
    D  a link's script is not in the tree                  -> MISSING, exit 3, nothing ran
    E  a missing credential, on any link that declares it  -> BLOCKED-CREDENTIAL, later links still run, exit 0
    F  a link exits 3 and declares nothing                 -> FAIL, the chain stops, exit 1
    G  a link exits 3 and declares `unmeasured`            -> NOT-MEASURED, the chain continues, exit 0
    H  every selected link is held back                    -> exit 3, no state written, and never "PASS 0 of 0"
    I  the link's own verdict record contradicts this run  -> FAIL, the chain stops, exit 1
    K  --print exits with the recorded verdict             -> 0 PASS, 2 NOT-MEASURED, 3 BLOCKED
    L  the state names the paths the run needed            -> depends_on says which were absent, on the page too
    M  a link that writes only an empty artifact           -> EMPTY, the chain stops, exit 1
    N  a --scope that resolves to no written record        -> exit 3, no state, nothing attempted
    O  a --scope that resolves is recorded                 -> state carries the record and its sha256

Case B is the one that matters most: exit 0 with no artifact is what a broken fetch looks like on a
quiet day, and it is the failure the estate has paid for more than once. Cases F to I are the ones
added on 2026-12-15, each of them a shape the runner read as green or as a measurement gap in the
tree as it stood: an undeclared exit 3 from `zt_gate.py` ("this checkout is not the estate") was
filed "not measured, external" and the run could end at exit 0; a probe that held every third-party
link printed "PASS - 0 of 0 links passed"; and `dupe` was recorded PASS while its own artifact said
NOT-MEASURED.

    python3 scripts/harness-run-selftest.py        # exit 0 only when every case behaves
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(HERE, "harness-run.py")

WRITES = """import sys, os
open(os.path.join('_shared', 'out.md'), 'a').write('row\\n')
print('wrote a row')
sys.exit(0)
"""
SILENT = """import sys
print('nothing to do')
sys.exit(0)
"""
FAILS = """import sys
print('every source failed')
sys.exit(2)
"""
BLOCKED_CREDENTIAL = """import sys
print('::blocked::credential absent: no credential helper is available')
sys.exit(4)
"""
# Exit 3 is the code `zt_gate.py` returns for "no programmes/ under .: this checkout is not the estate". Nothing
# about that is external and nothing about it is a measurement gap, which is why it is the case that matters here.
EXITS_3_SILENT = """import sys
print('::error::no programmes/ under .: this checkout is not the estate', file=sys.stderr)
sys.exit(3)
"""
EXITS_3_DECLARED = """import sys
print('::notice::not measured, external: the advisory API did not answer (timeout), 2 attempt(s)')
sys.exit(3)
"""
# A link that writes its own verdict record and exits 0 while the record says it could not measure: the exact pair
# that sat committed in the tree, `dupe` PASS in the state and NOT-MEASURED in its own artifact.
# A file that exists with nothing in it. Until 2026-12-15 the runner's whole test was "did a declared artifact
# change", so this passed: a collector that ran, had its input and wrote an empty file was recorded as a result.
EMPTY_ARTIFACT = """import os, sys
open(os.path.join('_shared', 'out.md'), 'w').write('')
print('wrote an empty file')
sys.exit(0)
"""
RECORD_SAYS_NOT_MEASURED = """import json, os, sys
os.makedirs(os.path.join('_shared', 'verdicts'), exist_ok=True)
json.dump({'status': 'NOT-MEASURED', 'exit_code': 2},
          open(os.path.join('_shared', 'verdicts', 'self.json'), 'w'))
print('recorded')
sys.exit(0)
"""


def fixture(tmp, links, scripts):
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "_shared"), exist_ok=True)
    os.makedirs(os.path.join(repo, "scripts"), exist_ok=True)
    for name, body in scripts.items():
        with open(os.path.join(repo, "scripts", name), "w", encoding="utf-8") as f:
            f.write(body)
    path = os.path.join(repo, "_shared", "harness-links.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"links": links}, f, indent=2)
    return repo


def link(id, script, artifacts):
    return {"id": id, "why": "selftest", "argv": ["python3", "scripts/" + script],
            "artifacts": artifacts, "timeout": 60}


def run(repo, *extra):
    proc = subprocess.run([sys.executable, RUNNER, "--repo", repo] + list(extra),
                          capture_output=True, text=True)
    state = {}
    path = os.path.join(repo, "_shared", "HARNESS-STATE.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)
    return proc, state


def verdicts(state):
    return {row["id"]: row["verdict"] for row in state.get("links", [])}


CASES = []


def case(name, want_rc, want_verdict, want_links):
    def wrap(fn):
        CASES.append((name, want_rc, want_verdict, want_links, fn))
        return fn
    return wrap


@case("A every link produces its result", 0, "PASS", {"write": "PASS", "gate": "PASS"})
def _(tmp):
    repo = fixture(tmp, [link("write", "w.py", ["_shared/out.md"]), link("gate", "g.py", [])],
                   {"w.py": WRITES, "g.py": SILENT})
    return run(repo)


@case("B exit 0 and nothing written is EMPTY, not a pass", 1, "FAIL",
      {"write": "EMPTY", "gate": "not-run"})
def _(tmp):
    repo = fixture(tmp, [link("write", "s.py", ["_shared/out.md"]), link("gate", "g.py", [])],
                   {"s.py": SILENT, "g.py": WRITES})
    return run(repo)


@case("C a link that exits 2 stops the chain", 1, "FAIL", {"write": "FAIL", "gate": "not-run"})
def _(tmp):
    repo = fixture(tmp, [link("write", "f.py", ["_shared/out.md"]), link("gate", "g.py", [])],
                   {"f.py": FAILS, "g.py": WRITES})
    return run(repo)


@case("D a link whose script is absent is MISSING and nothing runs", 3, "FAIL",
      {"write": "MISSING", "gate": "not-run"})
def _(tmp):
    repo = fixture(tmp, [link("write", "absent.py", ["_shared/out.md"]), link("gate", "g.py", [])],
                   {"g.py": WRITES})
    return run(repo)


@case("E a missing credential is BLOCKED and later links still run", 0, "BLOCKED",
      {"feed": "BLOCKED-CREDENTIAL", "gate": "PASS"})
def _(tmp):
    # The link is deliberately not called `cve`. Until 2026-12-15 the runner decided BLOCKED-CREDENTIAL from the
    # link's id and from nothing else, so the same output was BLOCKED for one link and a PASS for the next one.
    repo = fixture(tmp, [link("feed", "blocked.py", []), link("gate", "w.py", ["_shared/out.md"])],
                   {"blocked.py": BLOCKED_CREDENTIAL, "w.py": WRITES})
    links = json.load(open(os.path.join(repo, "_shared", "harness-links.json"), encoding="utf-8"))
    links["links"][0]["accepts"] = [{"exit": 4, "says": "::blocked::credential absent"}]
    json.dump(links, open(os.path.join(repo, "_shared", "harness-links.json"), "w"))
    return run(repo)


@case("F an undeclared exit 3 is a FAIL, not a measurement gap", 1, "FAIL",
      {"data": "FAIL", "gate": "not-run"})
def _(tmp):
    repo = fixture(tmp, [link("data", "e3.py", ["_shared/out.md"]), link("gate", "w.py", ["_shared/out.md"])],
                   {"e3.py": EXITS_3_SILENT, "w.py": WRITES})
    return run(repo)


@case("G a declared `unmeasured` exit 3 is NOT-MEASURED and the chain continues", 0, "NOT-MEASURED",
      {"cve": "NOT-MEASURED", "gate": "PASS"})
def _(tmp):
    repo = fixture(tmp, [link("cve", "e3d.py", []), link("gate", "w.py", ["_shared/out.md"])],
                   {"e3d.py": EXITS_3_DECLARED, "w.py": WRITES})
    links = json.load(open(os.path.join(repo, "_shared", "harness-links.json"), encoding="utf-8"))
    links["links"][0]["unmeasured"] = [{"exit": 3, "says": "::notice::not measured, external"}]
    json.dump(links, open(os.path.join(repo, "_shared", "harness-links.json"), "w"))
    return run(repo)


@case("H a run that attempts no link is exit 3, never PASS over zero", 3, None, {})
def _(tmp):
    held = link("fetch", "w.py", ["_shared/out.md"])
    held["third_party"] = True
    repo = fixture(tmp, [held], {"w.py": WRITES})
    return run(repo)


@case("I the link's own verdict record contradicting this run fails the link", 1, "FAIL",
      {"report": "FAIL"})
def _(tmp):
    row = link("report", "rec.py", ["_shared/verdicts/self.json"])
    row["verdict_record"] = True
    repo = fixture(tmp, [row], {"rec.py": RECORD_SAYS_NOT_MEASURED})
    return run(repo)


@case("M a link that writes only an empty artifact is EMPTY, not a pass", 1, "FAIL",
      {"collect": "EMPTY", "gate": "not-run"})
def _(tmp):
    repo = fixture(tmp, [link("collect", "e.py", ["_shared/out.md"]),
                         link("gate", "w.py", ["_shared/out.md"])],
                   {"e.py": EMPTY_ARTIFACT, "w.py": WRITES})
    return run(repo)


def main():
    failures = 0
    for name, want_rc, want_verdict, want_links, fn in CASES:
        tmp = tempfile.mkdtemp(prefix="harness-selftest-")
        try:
            proc, state = fn(tmp)
            got_links = verdicts(state)
            problems = []
            if proc.returncode != want_rc:
                problems.append("exit %s, wanted %s" % (proc.returncode, want_rc))
            if state.get("verdict") != want_verdict:
                problems.append("verdict %r, wanted %r" % (state.get("verdict"), want_verdict))
            for key, want in want_links.items():
                if got_links.get(key) != want:
                    problems.append("%s is %r, wanted %r" % (key, got_links.get(key), want))
            if problems:
                failures += 1
                print("FAIL  %s\n      %s" % (name, "; ".join(problems)))
                print("      runner said: %s" % (proc.stdout.strip().splitlines()[-1:] or ["(nothing)"]))
            else:
                print("ok    %s" % name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # The state has to survive the process, because that is what a fresh agent reads after a reset.
    tmp = tempfile.mkdtemp(prefix="harness-selftest-")
    try:
        repo = fixture(tmp, [link("write", "w.py", ["_shared/out.md"])], {"w.py": WRITES})
        run(repo)
        proc = subprocess.run([sys.executable, RUNNER, "--repo", repo, "--print"],
                              capture_output=True, text=True)
        if "HARNESS-STATE" in proc.stdout and "PASS" in proc.stdout:
            print("ok    E --print reads the state back after the run")
        else:
            failures += 1
            print("FAIL  E --print did not read the state back")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # The board in radar/ is derived from programmes/*/scope.json, and until 2026-12-15 the runner regenerated it
    # unconditionally at the end of every run. On a checkout with no programmes/ that replaced a 45-programme board
    # with a 0-programme board, and printed "regenerated because this run rewrote programmes/*/scope.json" about a
    # run that rewrote nothing. Two cases: a run that changed no scope object leaves the board exactly as it is, and
    # a run that wrote one regenerates it.
    for changed, label in ((False, "no scope object changed"), (True, "a scope object was written")):
        tmp = tempfile.mkdtemp(prefix="harness-selftest-")
        try:
            board = ("import os, sys\n"
                     "open(os.path.join('radar', 'BOARD.md'), 'w').write('regenerated\\n')\n"
                     "print('wrote radar/BOARD.md')\n")
            writer = ("import os, sys\n"
                      "os.makedirs(os.path.join('programmes', 'p'), exist_ok=True)\n"
                      "open(os.path.join('programmes', 'p', 'scope.json'), 'w').write('{}')" "\n"
                      "print('wrote a scope object')\n") if changed else SILENT
            repo = fixture(tmp, [link("scope", "w.py", ["programmes/*/scope.json"])], {"w.py": writer})
            os.makedirs(os.path.join(repo, "radar"), exist_ok=True)
            with open(os.path.join(repo, "radar", "radar_board.py"), "w", encoding="utf-8") as f:
                f.write(board)
            run(repo)
            got = os.path.exists(os.path.join(repo, "radar", "BOARD.md"))
            if got == changed:
                print("ok    J the board is regenerated only when the run wrote a scope object (%s)" % label)
            else:
                failures += 1
                print("FAIL  J the board is regenerated only when the run wrote a scope object (%s)\n"
                      "      radar/BOARD.md %s after a run that %s"
                      % (label, "was written" if got else "was left alone", label))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # `--print` exits with the recorded verdict. The `harness-run` gate in gate-loop.py runs exactly this, so a
    # code of 0 for a state that measured nothing or whose credential was missing is a green gate over nothing.
    for want, label, body, rc_want in (
            (0, "PASS", WRITES, 0),
            (2, "NOT-MEASURED", EXITS_3_DECLARED, 2),
            (3, "BLOCKED", BLOCKED_CREDENTIAL, 3)):
        tmp = tempfile.mkdtemp(prefix="harness-selftest-")
        try:
            row = link("cve", "s.py", ["_shared/out.md"] if body is WRITES else [])
            if body is BLOCKED_CREDENTIAL:
                row["accepts"] = [{"exit": 4, "says": "::blocked::credential absent"}]
            elif body is EXITS_3_DECLARED:
                row["unmeasured"] = [{"exit": 3, "says": "::notice::not measured, external"}]
            repo = fixture(tmp, [row], {"s.py": body})
            run(repo)
            proc = subprocess.run([sys.executable, RUNNER, "--repo", repo, "--print"],
                                  capture_output=True, text=True)
            if proc.returncode == rc_want:
                print("ok    K --print exits %d for a %s state" % (rc_want, label))
            else:
                failures += 1
                print("FAIL  K --print exits %d for a %s state\n      got %d"
                      % (rc_want, label, proc.returncode))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # The state names the paths the run needed and did not find, so "9 of 10 passed" can never again be read as a
    # statement about a tree that does not hold what the nine read.
    tmp = tempfile.mkdtemp(prefix="harness-selftest-")
    try:
        row = link("data", "w.py", ["_shared/out.md"])
        row["needs"] = ["programmes/", "_shared/"]
        repo = fixture(tmp, [row], {"w.py": WRITES})
        run(repo)
        state = {}
        with open(os.path.join(repo, "_shared", "HARNESS-STATE.json"), encoding="utf-8") as f:
            state = json.load(f)
        deps = {d["path"]: d for d in state.get("depends_on") or []}
        page = open(os.path.join(repo, "_shared", "HARNESS-STATE.md"), encoding="utf-8").read()
        if deps.get("programmes/", {}).get("existed") is False and deps.get("_shared/", {}).get("existed") is True \
                and "Paths this run needed and did not find" in page and "`programmes/`" in page:
            print("ok    L the state names the paths the run needed and which were absent")
        else:
            failures += 1
            print("FAIL  L the state does not record its dependencies\n      depends_on=%r" % (state.get("depends_on"),))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # A named scope is resolved to a written record before the first link runs, and the state says which record and
    # which hash. Until 2026-12-15 the runner took any string, wrote it into the state, and let the one link that
    # leaves the estate run on it: the run could not say whose written scope it was working under, and nothing asked.
    tmp = tempfile.mkdtemp(prefix="harness-selftest-")
    try:
        held = link("fetch", "w.py", ["_shared/out.md"])
        held["third_party"] = True
        repo = fixture(tmp, [held], {"w.py": WRITES})
        proc = subprocess.run([sys.executable, RUNNER, "--repo", repo, "--only", "fetch", "--scope", "ghost"],
                              capture_output=True, text=True)
        wrote = os.path.exists(os.path.join(repo, "_shared", "HARNESS-STATE.json"))
        if proc.returncode == 3 and not wrote and "authorises nothing" in (proc.stdout + proc.stderr):
            print("ok    N a --scope name that resolves to no written record stops the run")
        else:
            failures += 1
            print("FAIL  N a --scope name that resolves to no written record did not stop the run\n"
                  "      exit %d, state written: %s" % (proc.returncode, wrote))

        os.makedirs(os.path.join(repo, "programmes", "p"), exist_ok=True)
        with open(os.path.join(repo, "programmes", "p", "scope.json"), "w", encoding="utf-8") as f:
            f.write('{"in_scope_hosts": ["a.example"]}\n')
        proc = subprocess.run([sys.executable, RUNNER, "--repo", repo, "--only", "fetch", "--scope", "p"],
                              capture_output=True, text=True)
        with open(os.path.join(repo, "_shared", "HARNESS-STATE.json"), encoding="utf-8") as f:
            state = json.load(f)
        auth = state.get("scope_authority") or {}
        page = open(os.path.join(repo, "_shared", "HARNESS-STATE.md"), encoding="utf-8").read()
        if (proc.returncode == 0 and auth.get("path") == os.path.join("programmes", "p", "scope.json")
                and len(auth.get("sha256") or "") == 16 and "programmes/p/scope.json" in page):
            print("ok    O a resolved scope is recorded with the record it came from and its hash")
        else:
            failures += 1
            print("FAIL  O the state does not record the written scope it resolved\n      %r" % (auth,))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # Class 3, "an estimate from a proxy instead of a measurement", at the one place the chain writes a number:
    # `seconds` was written as 0.0 for a link whose script was not in the tree and carried no instrument anywhere, so
    # "0.0 s" read as a measured instant and "no measurement" read as zero. A duration is now the monotonic clock
    # around the link's subprocess, recorded with the instrument, and a link that never ran records none.
    tmp = tempfile.mkdtemp(prefix="harness-selftest-")
    try:
        repo = fixture(tmp, [link("ran", "w.py", ["_shared/out.md"]), link("absent", "nothere.py", [])],
                       {"w.py": WRITES})
        proc, state = run(repo)
        rows = {r["id"]: r for r in state.get("links", [])}
        page = open(os.path.join(repo, "_shared", "HARNESS-STATE.md"), encoding="utf-8").read()
        row_absent = next((l for l in page.splitlines() if "`absent`" in l and "MISSING" in l), "")
        for label, ok in (
                ("a measured link records the clock that timed it",
                 isinstance(rows.get("ran", {}).get("seconds"), (int, float))
                 and "monotonic" in (rows["ran"].get("seconds_instrument") or "")),
                ("a link that never ran records no duration, not 0.0",
                 rows.get("absent", {}).get("seconds") is None
                 and rows["absent"].get("seconds_instrument") is None),
                ("the table prints an unmeasured duration as a gap, not a zero",
                 row_absent.count("| - |") >= 2),
        ):
            if ok:
                print("ok    P %s" % label)
            else:
                failures += 1
                print("FAIL  P %s" % label)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\n%d case(s) failed" % failures if failures else "\nall cases behaved")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
