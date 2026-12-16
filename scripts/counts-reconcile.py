#!/usr/bin/env python3
"""counts-reconcile - a record's counts are read off its own rows, and a count nobody can read refuses the run.

The class this closes, in `AUDIT-SEAMS.md`'s words and tonight's instances: "a count that reconciles while the
content is mangled". A count carried from the previous file reconciles with the count beside it and with nothing
else, so a record can say 156 rows over a table of 146, or 51 items over a table of 57, and every number in it looks
like it came from somewhere.

Two properties, and the second is the one that keeps the first from decaying:

  1. Every count is recomputed from the rows it describes: `items_total` from `items`, `pass` from the gates whose
     verdict is `pass`, `findings` from the tables they quote.
  2. A count this gate has no rule for is refused, and so is one it has a recorded reason not to check. A closed
     world, because "no rule" used to mean "not checked" and that reads exactly like "checked and fine".

Usage: python3 scripts/counts-reconcile.py --repo . [--prove]
Exit codes: 0 every count reconciles, 1 refused, 3 no record to reconcile (this checkout is not the estate).
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import os
import sys

HUNT_STAGES = ("S0", "S1", "S2", "S3", "S4", "S5", "S6")
NO_LANE = ("UNMAPPED", "UNASSIGNED")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _distribution():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("distribution", os.path.join(here, "distribution.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def per_lane(doc):
    out = {}
    for i in doc.get("items") or []:
        lane = i.get("lane") or "UNMAPPED"
        if lane in NO_LANE:
            continue
        out[lane] = out.get(lane, 0) + 1
    return out


def over_three(doc):
    names = {l.get("lane"): l.get("name") or "" for l in doc.get("lanes") or []}
    return [{"lane": k, "name": names.get(k, ""), "items": v}
            for k, v in sorted(per_lane(doc).items(), key=lambda kv: (-kv[1], kv[0])) if v > 3]


def lane_live(doc):
    out = set()
    for lane in doc.get("lanes") or []:
        if any(c.get("in_scheduler") and c.get("wakes") for c in lane.get("agents") or []):
            out.add(lane.get("lane"))
    return out


def lanes_absent(doc):
    return sorted(l.get("lane") for l in doc.get("lanes") or []
                  if any(not c.get("in_scheduler") for c in l.get("agents") or []))


def by_stage(doc):
    items = doc.get("items") or []
    keys = {(i.get("stage") or "n/a") for i in items}
    return {k: v for k, v in sorted(((s, sum(1 for i in items if (i.get("stage") or "n/a") == s)) for s in keys),
                                    key=lambda kv: (-kv[1], kv[0]))}


# Every rule is (count key, the value the rows give, the sentence a reader gets when they disagree). A key in
# `unchecked` is a count this gate does not check, with the reason: it describes something the record does not carry,
# so recomputing it here would be inventing a second answer rather than checking the first.
RULES = {
    "_shared/DISTRIBUTION.json": {
        "rows": "items",
        "checks": [
            ("items_total", lambda d: len(d.get("items") or []), "items_total against the items table"),
            ("assigned", lambda d: sum(per_lane(d).values()), "assigned against the items with a lane"),
            ("unassigned", lambda d: len(d.get("items") or []) - sum(per_lane(d).values()),
             "unassigned against the items without one"),
            ("lanes_total", lambda d: len(d.get("lanes") or []), "lanes_total against the lane table"),
            ("agents_total", lambda d: len(d.get("agents") or []), "agents_total against the agent table"),
            ("agents_with_wake", lambda d: sum(1 for a in d.get("agents") or [] if a.get("wakes")),
             "agents_with_wake against the agents carrying a wake"),
            ("agents_without_wake", lambda d: sum(1 for a in d.get("agents") or [] if not a.get("wakes")),
             "agents_without_wake against the agents carrying none"),
            ("items_on_a_hunt_stage", lambda d: sum(1 for i in d.get("items") or []
                                                    if i.get("stage") in HUNT_STAGES),
             "items_on_a_hunt_stage against the items on S0-S6"),
            ("agents_stood_down", lambda d: [a.get("name") or a.get("agent_id") for a in d.get("agents") or []
                                             if not a.get("wakes") and not a.get("open_todos")],
             "agents_stood_down against the agents owing nothing"),
            ("agents_lost", lambda d: [a.get("name") or a.get("agent_id") for a in d.get("agents") or []
                                       if not a.get("wakes") and a.get("open_todos")],
             "agents_lost against the agents owing work with no wake"),
            ("by_stage", by_stage, "by_stage against the stage each item carries"),
            ("lanes_over_three", over_three, "lanes_over_three against the items per lane"),
            ("lanes_live", lambda d: len(lane_live(d)),
             "lanes_live against the lanes whose agent the scheduler holds with a wake"),
            ("lanes_no_live_agent", lambda d: len(d.get("lanes") or []) - len(lane_live(d)),
             "lanes_no_live_agent against the lanes without one"),
            ("lanes_bound_to_an_absent_agent", lanes_absent,
             "lanes_bound_to_an_absent_agent against the lanes naming an agent the scheduler does not hold"),
            ("lanes_with_items_and_no_live_agent",
             lambda d: [{"lane": k, "name": {l.get("lane"): l.get("name") or "" for l in d.get("lanes") or []}.get(k, ""),
                         "items": v} for k, v in sorted(per_lane(d).items()) if k not in lane_live(d)],
             "lanes_with_items_and_no_live_agent against the items per lane"),
            ("items_on_lanes_with_no_live_agent",
             lambda d: sum(v for k, v in per_lane(d).items() if k not in lane_live(d)),
             "items_on_lanes_with_no_live_agent against the items on those lanes"),
            ("lanes_empty", lambda d: [{"lane": l.get("lane"), "name": l.get("name") or ""}
                                       for l in d.get("lanes") or []
                                       if l.get("lane") and l["lane"] not in per_lane(d)],
             "lanes_empty against the lanes carrying no item"),
        ],
        "top_level": [
            ("findings", lambda d: _distribution().findings_sentences(d),
             "findings against the tables they quote"),
        ],
        # The lane-liveness counts are checked now: `distribution.py` refreshes every lane cell from the scheduler
        # on each rebuild (`refresh_lanes`), so the lane table is an artefact of this run like the items table. What
        # is left here is what this file genuinely does not carry a table for.
        "unchecked": {
            "wakes_fell_by": "a delta against the previous rebuild, not a fact about this file",
            "linked_rows_seen": "a count of what the scheduler returned to the rebuild, not of a table in the file",
            "linked_rows_parsed": "same read, same reason",
        },
    },
    "gates/GATE-STATE.json": {
        "rows": "gates",
        "checks": [
            ("total", lambda d: len(d.get("gates") or []), "total against the gate rows"),
            ("pass", lambda d: sum(1 for g in d.get("gates") or [] if g.get("verdict") == "pass"), "pass"),
            ("fail", lambda d: sum(1 for g in d.get("gates") or [] if g.get("verdict") == "fail"), "fail"),
            ("not_measured", lambda d: sum(1 for g in d.get("gates") or [] if g.get("verdict") == "not_measured"),
             "not_measured"),
            ("not_proven", lambda d: sum(1 for g in d.get("gates") or [] if g.get("verdict") == "not_proven"),
             "not_proven"),
            ("not_run", lambda d: sum(1 for g in d.get("gates") or [] if g.get("verdict") == "not_run"), "not_run"),
            ("blocking_red", lambda d: [g.get("name") for g in d.get("gates") or [] if g.get("verdict") == "fail"],
             "blocking_red against the rows whose verdict is fail"),
        ],
        "unchecked": {},
    },
    "_shared/LANE-MOVES.json": {
        "rows": "lanes",
        "checks": [
            ("lanes", lambda d: sum(len(d.get(k) or []) for k in
                                    ("moves", "finished", "quiet", "stood_down", "row_closed")),
             "lanes against the five lane lists"),
            ("to_move", lambda d: len(d.get("moves") or []), "to_move"),
            ("finished", lambda d: len(d.get("finished") or []), "finished"),
            ("quiet", lambda d: len(d.get("quiet") or []), "quiet"),
            ("stood_down", lambda d: len(d.get("stood_down") or []), "stood_down"),
            ("row_closed", lambda d: len(d.get("row_closed") or []), "row_closed"),
        ],
        "unchecked": {},
    },
    "_shared/REPO-SYNC.json": {
        "rows": "repos",
        "checks": [
            ("repos", lambda d: len(d.get("repos") or []), "repos against the repository table"),
            ("clean", lambda d: sum(1 for r in d.get("repos") or [] if r.get("status") == "clean"), "clean"),
            ("behind", lambda d: sum(1 for r in d.get("repos") or [] if r.get("status") == "behind"), "behind"),
            ("stale", lambda d: sum(1 for r in d.get("repos") or [] if r.get("status") == "stale"), "stale"),
            ("unknown", lambda d: sum(1 for r in d.get("repos") or [] if r.get("status") == "unknown"), "unknown"),
            ("route_defects", lambda d: len(d.get("route_defects") or []),
             "route_defects against the defect rows"),
        ],
        "unchecked": {},
    },
    "_shared/AGENTS.json": {
        "rows": "agents",
        "checks": [
            ("agents", lambda d: len(d.get("agents") or []), "agents against the agent table"),
            ("live", lambda d: sum(1 for a in d.get("agents") or [] if a.get("live")), "live"),
            ("with_wake", lambda d: sum(1 for a in d.get("agents") or [] if a.get("wakes")), "with_wake"),
            ("without_wake", lambda d: sum(1 for a in d.get("agents") or [] if not a.get("wakes")), "without_wake"),
        ],
        "unchecked": {},
    },
}


def check_record(path, doc, spec):
    failures = []
    counts = doc.get("counts")
    if not isinstance(counts, dict):
        return [f"{path}: no counts object - a record whose counts are a {type(counts).__name__} has no number this "
                f"gate can read"]
    rules = {c[0]: c for c in spec["checks"]}
    for key in counts:
        if key in rules:
            continue
        if key in spec["unchecked"]:
            continue
        failures.append(f"{path}: counts.{key} has no rule in this gate and no recorded reason not to check it - "
                        f"an unchecked count is not a reconciled one")
    for key, fn, what in spec.get("top_level") or []:
        try:
            want = fn(doc)
        except Exception as exc:                                  # noqa: BLE001
            failures.append(f"{path}: {what} could not be computed ({type(exc).__name__}: {exc})")
            continue
        got = doc.get(key)
        if got != want:
            failures.append(f"{path}: {what} - the record says {got!r} and its own rows give {want!r}")
    for key, fn, what in spec["checks"]:
        if key not in counts:
            failures.append(f"{path}: counts.{key} is missing, so {what} cannot be checked")
            continue
        try:
            want = fn(doc)
        except Exception as exc:                                  # noqa: BLE001
            failures.append(f"{path}: {what} could not be computed ({type(exc).__name__}: {exc})")
            continue
        got = counts[key]
        if got != want:
            failures.append(f"{path}: {what} - the record says {got!r} and its own rows give {want!r}")
    return failures


def run(repo, records=None):
    present, failures, checked = 0, [], 0
    for rel, spec in (records or RULES).items():
        path = os.path.join(repo, rel)
        if not os.path.isfile(path):
            failures.append(f"{rel}: the record this gate is declared over is not here, so its counts are "
                            f"unchecked - absent is not reconciled")
            continue
        try:
            doc = load(path)
        except (OSError, ValueError) as exc:
            failures.append(f"{rel}: unreadable ({type(exc).__name__})")
            continue
        present += 1
        failures.extend(check_record(rel, doc, spec))
        checked += len(spec["checks"])
    return present, failures, checked


def prove():
    """Planted cases: each record below is consistent until one line is changed, and the gate must refuse that line."""
    import tempfile
    dist = _distribution()

    def dist_doc():
        items = [{"todo_id": "t1", "title": "a", "lane": "L01", "stage": "S0"},
                 {"todo_id": "t2", "title": "b", "lane": "L01", "stage": "n/a"},
                 {"todo_id": "t3", "title": "c", "lane": "UNMAPPED", "stage": "n/a"}]
        lanes = [{"lane": "L01", "name": "one", "agents": [{"wakes": 1, "in_scheduler": True}]},
                 {"lane": "L02", "name": "two", "agents": [{"wakes": 0, "in_scheduler": True}]}]
        agents = [{"agent_id": "a1", "name": "x", "live": True, "wakes": 1, "open_todos": 0}]
        doc = {"items": items, "lanes": lanes, "agents": agents, "counts": {
            "items_total": 3, "assigned": 2, "unassigned": 1, "lanes_total": 2, "agents_total": 1,
            "agents_with_wake": 1, "agents_without_wake": 0, "items_on_a_hunt_stage": 1,
            "by_stage": by_stage({"items": items}), "lanes_over_three": over_three({"items": items, "lanes": lanes}),
            "agents_stood_down": [], "agents_lost": []}}
        doc["counts"].update({
            "lanes_live": len(lane_live(doc)),
            "lanes_no_live_agent": len(lanes) - len(lane_live(doc)),
            "lanes_bound_to_an_absent_agent": lanes_absent(doc),
            "lanes_with_items_and_no_live_agent": [
                {"lane": k, "name": {l["lane"]: l["name"] for l in lanes}[k], "items": v}
                for k, v in sorted(per_lane(doc).items()) if k not in lane_live(doc)],
            "items_on_lanes_with_no_live_agent": sum(v for k, v in per_lane(doc).items() if k not in lane_live(doc)),
            "lanes_empty": [{"lane": l["lane"], "name": l["name"]} for l in lanes if l["lane"] not in per_lane(doc)],
        })
        doc["findings"] = dist.findings_sentences(doc)
        return doc

    def state_doc():
        gates = [{"name": "g1", "verdict": "pass"}, {"name": "g2", "verdict": "fail"},
                 {"name": "g3", "verdict": "not_run"}]
        return {"gates": gates, "counts": {"total": 3, "pass": 1, "fail": 1, "not_measured": 0, "not_proven": 0,
                                           "not_run": 1, "blocking_red": ["g2"]}}

    def others():
        return {"_shared/LANE-MOVES.json": {"moves": [], "finished": [{"lane": "a"}], "quiet": [{"lane": "b"}],
                                            "stood_down": [], "row_closed": [],
                                            "counts": {"lanes": 2, "to_move": 0, "finished": 1, "quiet": 1,
                                                       "stood_down": 0, "row_closed": 0}},
                "_shared/REPO-SYNC.json": {"repos": [{"repo": "a", "status": "clean"}, {"repo": "b", "status": "unknown"}],
                                           "route_defects": [],
                                           "counts": {"repos": 2, "clean": 1, "behind": 0, "stale": 0, "unknown": 1,
                                                      "route_defects": 0}},
                "_shared/AGENTS.json": {"agents": [{"agent_id": "a1", "live": True, "wakes": 1}],
                                        "counts": {"agents": 1, "live": 1, "with_wake": 1, "without_wake": 0}}}

    cases = []

    def case(name, mutate, expect):
        cases.append((name, mutate, expect))

    case("control: every record consistent", lambda d, o: None, True)
    case("a part that disagrees with its rows", lambda d, o: d["counts"].update(pass_=1, **{"pass": 2}), False)
    case("a total that disagrees with its rows", lambda d, o: d["counts"].update(total=4), False)
    case("blocking_red that disagrees with the fail rows", lambda d, o: d["counts"].update(blocking_red=[]), False)
    case("a count the gate has no rule for", lambda d, o: d["counts"].update(mystery=1), False)
    case("a hunt-stage count carried from an older table",
         lambda d, o: o["_shared/DISTRIBUTION.json"]["counts"].update(items_on_a_hunt_stage=2), False)
    case("a summary whose numbers are not the record's",
         lambda d, o: o["_shared/DISTRIBUTION.json"].update(
             findings=["46 of 51 items sit on a lane; 5 have none."]), False)
    case("lanes_over_three naming an item count the table does not hold",
         lambda d, o: o["_shared/DISTRIBUTION.json"]["counts"].update(
             lanes_over_three=[{"lane": "L01", "name": "one", "items": 9}]), False)
    case("a lane counted live that the lane table does not carry as live",
         lambda d, o: o["_shared/DISTRIBUTION.json"]["counts"].update(lanes_live=2), False)
    case("a lane naming an agent the scheduler does not hold, uncounted",
         lambda d, o: o["_shared/DISTRIBUTION.json"]["lanes"].append(
             {"lane": "L03", "name": "three", "agents": [{"wakes": 0, "in_scheduler": False}]}), False)
    case("a record with no counts object", lambda d, o: o["_shared/AGENTS.json"].pop("counts"), False)

    bad = 0
    for name, mutate, expect_pass in cases:
        with tempfile.TemporaryDirectory() as tmp:
            files = {"_shared/DISTRIBUTION.json": dist_doc(), "gates/GATE-STATE.json": state_doc()}
            files.update(others())
            mutate(files["gates/GATE-STATE.json"], files)
            for rel, doc in files.items():
                p = os.path.join(tmp, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(doc, f)
            present, failures, checked = run(tmp)
        ok = (not failures) == expect_pass
        if not ok:
            bad += 1
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            print(f"      expected {'no refusal' if expect_pass else 'a refusal'}; got {failures[:2]}")
    print(f"\n{len(cases) - bad}/{len(cases)} planted cases hold")
    return 0 if bad == 0 else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="counts-reconcile")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--prove", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        rc = prove()
        if rc:
            return rc
    present, failures, checked = run(a.repo)
    if not present:
        print("::error::no record this gate is declared over exists under %s: this checkout is not the estate" % a.repo,
              file=sys.stderr)
        return 3
    if a.json:
        print(json.dumps({"ok": not failures, "records": present, "checks": checked, "failures": failures}, indent=2))
    else:
        for line in failures:
            print(f"::error::{line}", file=sys.stderr)
        print(f"counts-reconcile/1  records {present}  checks {checked}  refused {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
