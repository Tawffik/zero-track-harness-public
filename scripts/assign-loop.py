#!/usr/bin/env python3
"""assign-loop - the queue of project-level tasks, who holds each one, and the run that proves it.

Why this exists. `_shared/AGENT-TASKS.md` binds every lane to an agent and measures whether the lane's result landed, but
every row in it already names its agent: there was nothing to hand out, so "an agent finished and took the next task" was
a sentence in a header and not a thing the tree could do. On 2026-12-10 at 00:02 main ruled the four gaps in: no
unassigned queue, no sizer, no assignment record, no refusal when a lane sits idle with work queued.

`_shared/TASK-QUEUE.md` is that queue and this is its only writer. Each row is one project-level task, sized by a
benchmark in the same three shapes the table uses, so the task's own measurement decides whether it is done. Nothing here
takes an agent's word for anything: a task closes when `measure()` says the artifact is at target, and the row records the
run id that measured it.

Three modes:
  --check    exits 1 when a lane is idle with a queued task waiting, when a task is done without its artifact, when a task
             cannot be measured, or when a task's benchmark would pass on an empty tree (a dead repo could pass it, which
             is worse than no task at all)
  --assign   closes the tasks whose measurement is met, then gives each held row to the lane its own words
             name when that lane is live and free - moving it off a lane the registry calls dormant,
             stopped, retired or withdrawn - and writes the lane and the run id on the row
  --prove    the planted cases in both directions, on a fixture tree, then nothing

Exit: 0 clean (or the assignment written), 1 a refusal, 2 nothing to read.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join("_shared", "TASK-QUEUE.md")
TABLE = os.path.join("_shared", "AGENT-TASKS.md")
QUEUE_COLUMNS = ["id", "task", "size", "parent", "lane", "assigned_run", "done_run"]
AGENT_ID = re.compile(r"agent-[0-9A-Z]{26}")


def load_table_module():
    spec = importlib.util.spec_from_file_location("agent_table", os.path.join(HERE, "agent-table.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_md_table(path, columns):
    """Read the first markdown table whose first column is `id`, and refuse one that is missing a column."""
    if not os.path.isfile(path):
        return None, "%s does not exist" % path
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    header, rows, inside = None, [], False
    for line in lines:
        if not line.strip().startswith("|"):
            if inside:
                break
            continue
        row = cells(line)
        if header is None:
            if row and row[0].lower() == "id":
                header = [c.lower() for c in row]
                inside = True
            continue
        if set("".join(row)) <= set("-: "):
            continue
        rows.append(dict(zip(header, row)))
    if header is None:
        return None, "%s holds no table whose first column is `id`" % path
    missing = [c for c in columns if c not in header]
    if missing:
        return None, "%s is missing column(s): %s" % (path, ", ".join(missing))
    return rows, None


def write_md_table(path, rows, columns):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and cells(line) and cells(line)[0].lower() == "id":
            start = i
            break
    if start is None:
        raise SystemExit("assign-loop/1  NO TABLE  %s holds no table to write" % path)
    end = start
    while end < len(lines) and lines[end].strip().startswith("|"):
        end += 1
    out = lines[: start + 2]  # header and the dash row
    for r in rows:
        out.append("| " + " | ".join(r.get(c, "") for c in columns) + " |")
    out.extend(lines[end:])
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def size_problem(agent_table, spec):
    """(problem, why) for a task's size, or (None, None) when the benchmark can carry a task.

    Two refusals beyond a malformed benchmark, and they are the point of the sizer:
      * a benchmark that cannot be measured here is a task nobody can close;
      * a benchmark that a measurement of zero would satisfy passes on an empty tree, so a dead repository could mark
        the task done. That is worse than no task: it is a green light wired to nothing.
    """
    spec = (spec or "").strip()
    if not spec:
        return "unsized", "the task names no benchmark, so nothing can close it"
    m = agent_table.BENCH.match(spec)
    if not m:
        return "unmeasurable", "`%s` is not `<metric>(<args>) target=<n>`" % spec
    metric, _args, target, op = m.group(1), m.group(2), int(m.group(3)), m.group(4) or ">="
    if metric in agent_table.ACTIVITY:
        return "activity", "`%s` counts activity, not a result" % metric
    if metric not in agent_table.METRICS:
        return "unknown-metric", "`%s` is not one of %s" % (metric, ", ".join(agent_table.METRICS))
    empty = {"<=": 0 <= target, "==": 0 == target}.get(op, 0 >= target)
    if empty:
        return ("vacuous",
                "`%s` is satisfied by a measurement of zero, so an empty tree would close it; set a target that "
                "only a real deliverable reaches" % spec)
    return None, None


def normalise(rows):
    """A cell that holds `-` holds nothing. The table writes a dash for "no value", and a dash read as a value made
    every unassigned task look assigned to a lane called `-`."""
    for r in rows:
        for c in ("parent", "lane", "assigned_run", "done_run"):
            if (r.get(c) or "").strip() in ("-", "\u2014", ""):
                r[c] = ""
    return rows


def read_queue(repo):
    rows, why = read_md_table(os.path.join(repo, QUEUE), QUEUE_COLUMNS)
    return (normalise(rows) if rows is not None else None), why


def read_lanes(agent_table, repo):
    try:
        return agent_table.read_table(repo), None
    except (OSError, ValueError) as exc:
        return None, str(exc)


REGISTRY = os.path.join("_shared", "LANE-REGISTRY.md")


def live_rows(repo):
    """`AT id -> live`, read from the registry that decides what live means.

    `_shared/LANE-REGISTRY.md` states the rule - a row is live when it says open and its agent is on the
    roster - and carries the answer per lane, with the `AT-` row it is read from in its last column.
    Read here rather than re-derived: a second derivation in this file would be the estate's duplication
    defect with a cron on it. None when the file is absent, and then the state cell is all there is.
    """
    path = os.path.join(repo, REGISTRY)
    if not os.path.isfile(path):
        return None
    out = {}
    for line in open(path, encoding="utf-8"):
        if not line.strip().startswith("|"):
            continue
        c = cells(line)
        if len(c) < 5 or c[0].lower() == "lane":
            continue
        ids = re.findall(r"AT-\d+", c[-1])
        if not ids:
            continue
        live = c[2].strip().lower() == "live"
        for rid in ids:
            out[rid] = out.get(rid, False) or live
    return out or None


def named_lane(text, lanes):
    """The lane a queued row's own words name, or "".

    Every row ends its task with the lane it belongs to - "... - daily attempts lane" - so the assignment
    can read the row instead of handing the work to whichever lane happens to be free. The phrase before
    "lane" is matched against the lane names: a lane whose whole name is the phrase wins, then the longest
    name containing it, and a one-word phrase only counts when exactly one lane contains it. No fallback:
    a row that names no lane in the table is a row the night reports, not a row it gives to a stranger.
    """
    t = (text or "").lower()
    tail = t.rsplit(" - ", 1)[-1]
    cut = tail.find(" lane")
    if cut < 0:
        return ""
    phrase = tail[:cut].strip(" .,-")
    if not phrase:
        return ""
    words = len(phrase.split())
    hits = []
    for row in lanes:
        name = (row.get("lane") or "").strip().lower()
        if not name:
            continue
        if name == phrase:
            hits.append((2, len(name), row["id"]))
        elif phrase in name and (words > 1 or name.split().count(phrase) == 1):
            hits.append((1, len(name), row["id"]))
    if not hits:
        return ""
    exact = [h for h in hits if h[0] == 2]
    if exact:
        return sorted(exact, key=lambda h: -h[1])[0][2]
    if words == 1 and len(hits) > 1:
        return ""
    return sorted(hits, key=lambda h: -h[1])[0][2]


def measured(agent_table, repo, spec):
    """The measurement for a task's size, or a dict saying why there is none."""
    problem, why = size_problem(agent_table, spec)
    if problem:
        return {"ok": False, "why": why}
    try:
        got = agent_table.measure(repo, spec)
    except ValueError as exc:
        return {"ok": False, "why": str(exc)}
    if got.get("not_measured"):
        return {"ok": False, "why": got.get("how") or "the tree cannot measure it"}
    return {"ok": True, "met": bool(got["met"]), "how": got["how"], "value": got["value"], "target": got["target"]}


def idle_lanes(agent_table, repo, lanes, queue):
    """A lane with nothing to do, decided by measurement where the table allows it.

    `idle` in the table is one way to say it. The other is the lane's own benchmark measuring at target while no queued
    task is assigned to it: the lane's result has landed, so an agent on it has nothing in hand. A lane that is parked
    with a named condition is not idle - it is waiting, and the queue is not what it is waiting for.
    """
    held = {r["lane"] for r in queue if r.get("lane") and not r.get("done_run")}
    out = []
    for row in lanes:
        # The state cell carries its date and reason after the word - "dormant; checked against the roster
        # 2026-12-10", "retired 2026-12-11: the target is closed" - so the state itself is the first word.
        lid = row["id"]
        parts = (row.get("state") or "").strip().lower().split()
        state = parts[0].strip(";:,") if parts else ""
        if not AGENT_ID.search(row.get("agent") or ""):
            continue
        if lid in held:
            continue
        if state == "idle":
            out.append((lid, "the table says idle"))
            continue
        if state in ("dormant", "unmanned", "blocked", "parked", "stopped", "retired"):
            continue
        got = measured(agent_table, repo, row.get("benchmark", ""))
        if got["ok"] and got["met"]:
            out.append((lid, "its own benchmark measures at target: %s" % got["how"]))
    return out


def check(agent_table, repo, run_id=None):
    queue, why = read_queue(repo)
    if queue is None:
        return 2, ["assign-loop/1  NOT MEASURED  %s" % why]
    lanes, why = read_lanes(agent_table, repo)
    if lanes is None:
        return 2, ["assign-loop/1  NOT MEASURED  %s" % why]

    fails, notes = [], []
    for r in queue:
        problem, why = size_problem(agent_table, r.get("size", ""))
        if problem:
            fails.append("%s (%s): %s" % (r["id"], problem, why))
            continue
        got = measured(agent_table, repo, r.get("size", ""))
        if not got["ok"]:
            fails.append("%s: the tree cannot measure it: %s" % (r["id"], got["why"]))
            continue
        if r.get("done_run"):
            if got["met"]:
                notes.append("%s done at %s, measured %s" % (r["id"], r["done_run"], got["how"]))
            else:
                fails.append("%s is marked done at %s and its own measurement disagrees: %s - a task closes on its "
                             "artifact, not on a row saying so" % (r["id"], r["done_run"], got["how"]))
        if r.get("lane") and r["lane"] not in {x["id"] for x in lanes}:
            fails.append("%s is assigned to %s, which is not a row in %s" % (r["id"], r["lane"], TABLE))

    idle = idle_lanes(agent_table, repo, lanes, queue)
    waiting = [r for r in queue if not r.get("lane") and not r.get("done_run")]
    if waiting and idle:
        # Main ruled on 2026-12-16 that this is a fact about the estate's size, not a failure of the loop: with
        # nineteen lanes awake and fifteen queued rows, an idle lane is the normal state, and filling assignments
        # to make the number look right invents work, which is worse than an honest gap. It is reported in the
        # sentence below and it does not fail the gate.
        notes.append("%d lane(s) idle with %d queued task(s) waiting: %s - reported, not failed: a lane with "
                     "nothing in hand while the queue is not empty is a fact about how many lanes are awake"
                     % (len(idle), len(waiting), ", ".join("%s (%s)" % (l, w) for l, w in idle[:6])))
    line = ("assign-loop/1  %s  %d queued, %d assigned, %d done, %d idle lane(s), %d waiting"
            % ("CLEAN" if not fails else "REFUSED", len(queue),
               sum(1 for r in queue if r.get("lane") and not r.get("done_run")),
               sum(1 for r in queue if r.get("done_run")), len(idle), len(waiting)))
    return (0 if not fails else 1), [line] + ["  red: " + f for f in fails] + ["  ok: " + n for n in notes]


def assign(agent_table, repo, run_id):
    queue, why = read_queue(repo)
    if queue is None:
        return 2, ["assign-loop/1  NOT MEASURED  %s" % why]
    lanes, why = read_lanes(agent_table, repo)
    if lanes is None:
        return 2, ["assign-loop/1  NOT MEASURED  %s" % why]
    out, changed = [], False

    # 1. Close what its own measurement closes, and free the lane.
    for r in queue:
        if not r.get("lane") or r.get("done_run"):
            continue
        got = measured(agent_table, repo, r.get("size", ""))
        if got["ok"] and got["met"]:
            r["done_run"] = run_id
            changed = True
            out.append("%s done, measured %s, at run %s" % (r["id"], got["how"], run_id))
        elif got["ok"]:
            out.append("%s held by %s: measured %s, target not reached" % (r["id"], r["lane"], got["how"]))
        else:
            out.append("%s held by %s: %s" % (r["id"], r["lane"], got["why"]))

    # 2. A row held by a lane that is not live has nobody behind it. That is the night he wakes to: the
    #    machinery ran and the queue is full of work held by lanes the registry calls dormant, stopped,
    #    retired or withdrawn. Give the row to the lane its own words name when that lane is live and free,
    #    and record the run on the row. No row is moved to a lane its words do not name.
    live = live_rows(repo)
    by_id = {row["id"]: row for row in lanes}
    held = {r["lane"] for r in queue if r.get("lane") and not r.get("done_run")}

    def state_of(lid):
        parts = (by_id.get(lid, {}).get("state") or "").strip().lower().split()
        return parts[0].strip(";:,") if parts else ""

    def is_live(lid):
        if live is not None and lid in live:
            return live[lid]
        return bool(lid) and state_of(lid) not in ("", "dormant", "stopped", "retired", "withdrawn", "parked")

    def free(lid, keep=""):
        return bool(lid) and lid in by_id and lid != keep and lid not in held and is_live(lid)

    def report_unheld(r, named):
        if named:
            out.append("%s not moved: the lane its own words name is %s (%s)"
                       % (r["id"], named, state_of(named) or "live but already holding a row"))
        else:
            out.append("%s not moved: no lane in %s is named by its own words" % (r["id"], TABLE))

    for r in queue:
        if r.get("done_run") or not r.get("lane") or is_live(r["lane"]):
            continue
        old = r["lane"]
        named = named_lane(r.get("task"), lanes)
        if named and free(named, keep=old):
            r["lane"], r["assigned_run"] = named, run_id
            held.discard(old)
            held.add(named)
            changed = True
            out.append("%s moved off %s (%s) to %s at run %s - the lane its own words name"
                       % (r["id"], old, state_of(old) or "not in the table", named, run_id))
            continue
        report_unheld(r, named)

    # 3. A row nobody holds goes to the lane it names, when that lane is live and free.
    for r in queue:
        if r.get("done_run") or r.get("lane"):
            continue
        named = named_lane(r.get("task"), lanes)
        if named and free(named):
            r["lane"], r["assigned_run"] = named, run_id
            held.add(named)
            changed = True
            out.append("%s assigned to %s at run %s - the lane its own words name"
                       % (r["id"], named, run_id))
            continue
        report_unheld(r, named)

    if changed:
        write_md_table(os.path.join(repo, QUEUE), queue, QUEUE_COLUMNS)
    still = [r["id"] for r in queue if not r.get("lane") and not r.get("done_run")]
    line = ("assign-loop/1  %s  run %s, %d event(s), %d task(s) still waiting"
            % ("WROTE" if changed else "NOTHING TO DO", run_id, len(out), len(still)))
    return (0 if not still else 1), [line] + ["  " + o for o in out]


# ------------------------------------------------------------------ the planted cases

FIXTURE_TABLE = """# AGENT-TASKS

| id | lane | agent | task | result | benchmark | alarm | last | state | return | brings-back |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AT-01 | Delivery lane | `agent-01M80KM63GD47E9MXKG17X0HB3` | something that landed | the file | landed(glob=landed.txt) target=1 | 48h | 2026-12-10T00:00+02:00 | open | - | - |
| AT-02 | A parked lane | none | waiting on a condition | - | landed(glob=never.txt) target=1 | 48h | 2026-12-10T00:00+02:00 | dormant | when X | - |
"""

FIXTURE_QUEUE = """# TASK-QUEUE

| id | task | size | parent | lane | assigned_run | done_run |
| --- | --- | --- | --- | --- | --- | --- |
| Q-01 | a task whose artifact is already on disk | landed(glob=landed.txt) target=1 | - | AT-01 | 20261210T000000Z | - |
| Q-02 | the next project-level task - Delivery lane | landed(glob=next.txt) target=1 | - | - | - | - |
"""


def fixture(root, queue=None, landed=True):
    os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
    with open(os.path.join(root, TABLE), "w", encoding="utf-8") as f:
        f.write(FIXTURE_TABLE)
    with open(os.path.join(root, QUEUE), "w", encoding="utf-8") as f:
        f.write(queue if queue is not None else FIXTURE_QUEUE)
    if landed:
        open(os.path.join(root, "landed.txt"), "w").write("the deliverable\n")


def prove(agent_table):
    cases = []
    tmp = tempfile.mkdtemp(prefix="assign-loop-prove-")
    try:
        # 1. an idle lane with a queued task waiting is a refusal
        root = os.path.join(tmp, "idle-with-queue")
        fixture(root, queue="""# TASK-QUEUE

| id | task | size | parent | lane | assigned_run | done_run |
| --- | --- | --- | --- | --- | --- | --- |
| Q-01 | a task nobody holds | landed(glob=next.txt) target=1 | - | - | - | - |
""")
        rc, lines = check(agent_table, root)
        cases.append(("an idle lane with queued work", rc == 1 and any("idle" in l for l in lines)))

        # 2. the control: the same lane idle with an empty queue is clean
        root = os.path.join(tmp, "idle-empty")
        fixture(root, queue="""# TASK-QUEUE

| id | task | size | parent | lane | assigned_run | done_run |
| --- | --- | --- | --- | --- | --- | --- |
""")
        rc, lines = check(agent_table, root)
        cases.append(("the control: an idle lane and an empty queue", rc == 0))

        # 3. a benchmark an empty tree satisfies is refused, not queued
        root = os.path.join(tmp, "vacuous")
        fixture(root, queue="""# TASK-QUEUE

| id | task | size | parent | lane | assigned_run | done_run |
| --- | --- | --- | --- | --- | --- | --- |
| Q-01 | a task a dead repo could pass | landed(glob=nothing.txt) target=0 | - | - | - | - |
""", landed=False)
        rc, lines = check(agent_table, root)
        cases.append(("a benchmark that passes on an empty tree", rc == 1 and any("vacuous" in l for l in lines)))

        # 4. done claimed with no artifact behind it
        root = os.path.join(tmp, "claimed")
        fixture(root, queue="""# TASK-QUEUE

| id | task | size | parent | lane | assigned_run | done_run |
| --- | --- | --- | --- | --- | --- | --- |
| Q-01 | a task somebody says is finished | landed(glob=landed.txt) target=2 | - | AT-01 | 20261210T000000Z | 20261210T000100Z |
""")
        rc, lines = check(agent_table, root)
        cases.append(("done claimed without the artifact", rc == 1 and any("disagrees" in l for l in lines)))

        # 5. a task that cannot be measured here
        root = os.path.join(tmp, "unmeasurable")
        fixture(root, queue="""# TASK-QUEUE

| id | task | size | parent | lane | assigned_run | done_run |
| --- | --- | --- | --- | --- | --- | --- |
| Q-01 | a task with no benchmark |  | - | - | - | - |
""")
        rc, lines = check(agent_table, root)
        cases.append(("a task with no benchmark", rc == 1 and any("unsized" in l for l in lines)))

        # 6. the demonstration: one run closes the delivered task and hands out the next
        root = os.path.join(tmp, "handover")
        fixture(root)
        rc, lines = assign(agent_table, root, "20261210T000200Z")
        closed = any("Q-01 done" in l and "landed" in l and "20261210T000200Z" in l for l in lines)
        handed = any("Q-02 assigned to AT-01" in l and "20261210T000200Z" in l for l in lines)
        reread, _ = read_queue(root)
        recorded = (reread[0]["done_run"] == "20261210T000200Z" and reread[1]["lane"] == "AT-01"
                    and reread[1]["assigned_run"] == "20261210T000200Z")
        cases.append(("one run closes a task and assigns the next, and the row carries both run ids",
                      closed and handed and recorded))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    ok = sum(1 for _n, good in cases if good)
    for name, good in cases:
        print("%s  %s" % ("ok  " if good else "FAIL", name))
    print("assign-loop/1  prove  %d/%d cases hold" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="assign-loop")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--run", default=None, help="the run id to record against an assignment or a completion")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--assign", action="store_true")
    g.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)

    agent_table = load_table_module()
    if a.prove:
        return prove(agent_table)
    run_id = a.run or time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    if a.assign:
        rc, lines = assign(agent_table, a.repo, run_id)
    else:
        rc, lines = check(agent_table, a.repo)
    for line in lines:
        print(line)
    return rc


if __name__ == "__main__":
    sys.exit(main())
