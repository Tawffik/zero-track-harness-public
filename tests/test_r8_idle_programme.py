"""Planted cases for R8: an unfinished programme with nothing and nobody on it.

Each case builds a throwaway tree with a pipeline, a stage table and a lane registry, and asks the check what it says.
The cases that matter are the ones that must NOT be a violation: work in progress with a live lane, and a stage blocked
on a decision of his. A check that reds those is a check people learn to ignore.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECK = REPO / "scripts" / "check-r8-idle-programme.py"

PIPELINE = """# PIPELINE.md - {p}

**Stage: S1 - the duplicate floor.**

## 1. Stage state

| Stage | State | The number that proves it | Where it is written |
| --- | --- | --- | --- |
| S1 Duplicate floor | {state} | 0 of 0 | {where} |
"""


def tree(tmp, state="not done", where="`findings/*/DUPECHECK.md`", lane=None):
    os.makedirs(os.path.join(tmp, "_knowledge", "targets", "demo"))
    os.makedirs(os.path.join(tmp, "_knowledge", "targets", "done"))
    with open(os.path.join(tmp, "_knowledge", "targets", "demo", "PIPELINE.md"), "w") as fh:
        fh.write(PIPELINE.format(p="demo", state=state, where=where))
    with open(os.path.join(tmp, "_knowledge", "targets", "done", "PIPELINE.md"), "w") as fh:
        fh.write(PIPELINE.format(p="done", state="done", where="`programmes/done/RESULT.md`"))
    os.makedirs(os.path.join(tmp, "programmes", "done"))
    with open(os.path.join(tmp, "programmes", "done", "RESULT.md"), "w") as fh:
        fh.write("the artefact\n")
    lanes = [{"lane": "demo lane", "project": "demo", "agent": lane, "why": "x"}]
    with open(os.path.join(tmp, "_knowledge", "lanes-registered.json"), "w") as fh:
        json.dump({"lanes": lanes}, fh)


def run(tmp, check=True):
    args = [sys.executable, str(CHECK), "--repo", tmp] + (["--check"] if check else [])
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def c_dormant_by_decision_is_not_a_violation(tmp):
    tree(tmp, lane=None)
    os.makedirs(os.path.join(tmp, "programmes", "demo"), exist_ok=True)
    with open(os.path.join(tmp, "programmes", "demo", "STATE.md"), "w") as fh:
        fh.write("`tier: dormant since 2026-12-15: parked for a month by decision`\n")
    rc, out = run(tmp)
    return rc == 0 and "dormant by decision" in out, out


def case(name, fn):
    tmp = tempfile.mkdtemp()
    try:
        ok, detail = fn(tmp)
    except Exception as exc:
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + detail.replace("\n", "\n      ")))
    return ok


def c_missing_artefact_and_no_lane(tmp):
    tree(tmp, lane=None)
    rc, out = run(tmp)
    return rc == 1 and "VIOLATION" in out, out


def c_missing_artefact_but_a_live_lane(tmp):
    tree(tmp, lane="agent-01TEST")
    rc, out = run(tmp)
    return rc == 0 and "in progress" in out, out


def c_blocked_on_a_decision_is_not_idle(tmp):
    tree(tmp, state="not done, blocked on his answer", where="his answer")
    rc, out = run(tmp)
    return rc == 0 and "blocked" in out, out


def c_artefact_present_is_ok(tmp):
    tree(tmp, where="`programmes/done/RESULT.md`")
    rc, out = run(tmp)
    return rc == 0 and "ok" in out, out


def c_the_control_run_is_green(tmp):
    tree(tmp, lane="agent-01TEST")
    rc, out = run(tmp)
    return rc == 0 and "0 violation(s)" in out, out


def c_a_lane_created_after_an_idle_programme_is_reported(tmp):
    """The act, not the state: a lane opened while an idle programme sits with a missing artefact."""
    tree(tmp, lane=None)
    import json as _json
    path = os.path.join(tmp, "_knowledge", "lanes-registered.json")
    data = _json.load(open(path))
    data["lanes"].append({"lane": "the new thing", "project": "something-else",
                          "agent": "agent-01NEW", "created_at": "2026-12-15T15:00:00+02:00", "why": "new"})
    _json.dump(data, open(path, "w"))
    rc, out = run(tmp)
    return rc == 1 and "opened after" in out, out


if __name__ == "__main__":
    cases = [("a missing artefact with no live lane is a violation", c_missing_artefact_and_no_lane),
             ("a missing artefact with a live lane is work in progress", c_missing_artefact_but_a_live_lane),
             ("a stage blocked on a decision is not idle", c_blocked_on_a_decision_is_not_idle),
             ("an artefact that exists is ok", c_artefact_present_is_ok),
             ("a dormant programme is not a violation", c_dormant_by_decision_is_not_a_violation),
             ("a lane opened while an idle programme sat is reported", c_a_lane_created_after_an_idle_programme_is_reported),
             ("the control tree is green", c_the_control_run_is_green)]
    results = [case(n, f) for n, f in cases]
    print("\n%d/%d cases behaved" % (sum(results), len(results)))
    raise SystemExit(0 if all(results) else 1)
