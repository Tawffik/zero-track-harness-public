#!/usr/bin/env python3
"""distribution - rebuild _shared/DISTRIBUTION.json from the live task list and the open todos.

The file was generated once by hand at 23:17 on 2026-12-11 and nothing re-read it, so at 03:44 it was four hours stale
and still printed the night's earlier counts. It is the only table that names lanes, agents and live state at once, so a
stale copy is worse than none: it answers "how many are running" with yesterday's number.

    tools tasks list --with-cost --json > /tmp/tasks.json
    tools todos list --json > /tmp/todos.json
    python3 scripts/distribution.py --tasks /tmp/tasks.json --todos /tmp/todos.json --write
    python3 scripts/distribution.py --tasks /tmp/tasks.json --todos /tmp/todos.json --check

What is regenerated every run: `generated_at`, the agent table and its counts, the item list and the item counts, and the
sources block naming the two reads and their sizes. What is kept from the previous file: the lane and stage a todo was
mapped to by hand, matched by todo id. A todo with no mapping is listed as unmapped with that reason rather than given a
lane the generator invented - the mapping is a judgement about the work, not a fact about the todo.
"""
import argparse
import json
import os
import sys
from datetime import datetime

OUT = os.path.join("_shared", "DISTRIBUTION.json")


def _linked_open(rows):
    """Open linked todos, in either shape the scheduler has returned.

    The row arrived as a rendered string ("<id> · open · owner ... · <title>") and now arrives as an object with
    id/status/title. Reading only the string made every agent look as if it owed nothing, which is the defect the
    zero-match guard exists to catch; reading both keeps the guard honest and the count real.
    """
    n = 0
    for x in rows:
        if isinstance(x, dict):
            n += 1 if (x.get("status") or "") == "open" else 0
        elif isinstance(x, str) and " · open · " in x:
            n += 1
    return n


def _linked_parsed(rows):
    """Rows whose status this rebuild could read at all - the denominator for the zero-match guard."""
    n = 0
    for x in rows:
        if isinstance(x, dict) and x.get("status"):
            n += 1
        elif isinstance(x, str) and " · " in x:
            n += 1
    return n


HUNT_STAGES = ("S0", "S1", "S2", "S3", "S4", "S5", "S6")
# `UNMAPPED` and `UNASSIGNED` are the absence of a lane, not a lane: ranking them would report the unassigned pile as
# the busiest lane in the estate, which is a true count of the wrong thing.
NO_LANE = ("UNMAPPED", "UNASSIGNED")


def refresh_lanes(previous_lanes, agents, items=()):
    """The lane table's registration is carried; its live cells are read from the scheduler on every rebuild.

    Until 2026-12-15 the whole lane table was carried, so `lanes_live` said 10 while the agents table in the same
    file said 12 with a wake, and every one of the table's 19 agent bindings named an agent the scheduler no longer
    holds. A carried table is a carried count one level up. The registration - which lane exists, what it is for -
    is a judgement and stays; whether the agent named on it exists and carries a wake is a reading, and is taken
    here. A binding the scheduler does not hold is marked `in_scheduler: false` and counted by name, because an
    agent that is gone is a named gap and not a zero.
    """
    by_id = {a.get("agent_id"): a for a in agents}
    out = []
    for lane in previous_lanes or []:
        row = dict(lane)
        cells = []
        for cell in lane.get("agents") or []:
            live = by_id.get(cell.get("agent_id"))
            cells.append({
                "agent_id": cell.get("agent_id", ""),
                "name": (live or {}).get("name") or cell.get("name") or "",
                "model_mode": (live or {}).get("model_mode") or cell.get("model_mode") or "",
                "wakes": live.get("wakes", 0) if live else 0,
                "subs": cell.get("subs", 0),
                "in_scheduler": bool(live),
            })
        row["agents"] = cells
        # The row's own `live` and `items` cells are readings too, and were carried with the rest: L01 read
        # `"live": true` beside an agent the scheduler no longer held. Both are taken again here.
        row["live"] = any(c["in_scheduler"] and c["wakes"] for c in cells)
        row["items"] = sum(1 for i in items if (i.get("lane") or "") == row.get("lane"))
        out.append(row)
    return out


def lane_state(doc):
    """(per-lane item counts, the lanes with a live agent, the lanes naming an agent the scheduler does not hold)."""
    per = {}
    for i in doc.get("items") or []:
        lane = i.get("lane") or "UNMAPPED"
        if lane in NO_LANE:
            continue
        per[lane] = per.get(lane, 0) + 1
    live, absent = set(), set()
    for lane in doc.get("lanes") or []:
        cells = lane.get("agents") or []
        if any(c.get("in_scheduler") and c.get("wakes") for c in cells):
            live.add(lane.get("lane"))
        if any(not c.get("in_scheduler") for c in cells):
            absent.add(lane.get("lane"))
    return per, live, absent


def derived_counts(doc):
    """Every count this record can read off its own two tables, recomputed instead of carried.

    Until 2026-12-15 the counts block was `dict(prev_counts, **{...})` and only the agent counts and the item totals
    were recomputed: `items_on_a_hunt_stage` still said 8 while the items table held 7 on a hunt stage, and
    `lanes_over_three` still named L07 with 8 items and L11 with 6 while the table held 7 and 5. A count carried
    from the previous file reconciles with the count beside it and with nothing else. This is the list of the ones
    the record can answer for itself.
    """
    items = doc.get("items") or []
    lanes = doc.get("lanes") or []
    real = [i for i in items if (i.get("lane") or "UNMAPPED") not in NO_LANE]
    per_lane = {}
    for i in real:
        per_lane[i["lane"]] = per_lane.get(i["lane"], 0) + 1
    names = {l.get("lane"): l.get("name") or "" for l in lanes}
    per, live, absent = lane_state(doc)
    return {
        "items_total": len(items),
        "assigned": len(real),
        "unassigned": len(items) - len(real),
        "lanes_total": len(lanes),
        "items_on_a_hunt_stage": sum(1 for i in items if i.get("stage") in HUNT_STAGES),
        # The stage table, for the same reason: the carried one summed to 46 over a table of 57.
        "by_stage": {k: v for k, v in sorted(
            ((stage, sum(1 for i in items if (i.get("stage") or "n/a") == stage))
             for stage in {(i.get("stage") or "n/a") for i in items}), key=lambda kv: (-kv[1], kv[0]))},
        # The lane-liveness counts, derived from the refreshed lane table and the items table rather than carried.
        "lanes_live": len(live),
        "lanes_no_live_agent": len(lanes) - len(live),
        "lanes_bound_to_an_absent_agent": sorted(absent),
        "lanes_with_items_and_no_live_agent": [{"lane": k, "name": names.get(k, ""), "items": v}
                                               for k, v in sorted(per.items()) if k not in live],
        "items_on_lanes_with_no_live_agent": sum(v for k, v in per.items() if k not in live),
        "lanes_empty": [{"lane": l.get("lane"), "name": l.get("name") or ""}
                        for l in lanes if l.get("lane") and l["lane"] not in per],
        "lanes_over_three": [{"lane": k, "name": names.get(k, ""), "items": v}
                             for k, v in sorted(per_lane.items(), key=lambda kv: (-kv[1], kv[0])) if v > 3],
    }


def build(tasks, todos, previous):
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    old_map = {i.get("todo_id"): i for i in (previous.get("items") or []) if i.get("todo_id")}
    # `linked_todos` arrives as the scheduler renders it - "<id> · <status> · owner ... · <title>" - not as bare ids,
    # so a set of open ids never matched one and every agent read as owing nothing. The row carries its own status;
    # that is what is read here, and it is the same text the mover parses.
    agents = []
    for t in tasks.get("task_agents") or []:
        agents.append({
            "agent_id": t.get("agent_id", ""),
            "name": t.get("name") or "",
            "live": True,
            "model_mode": t.get("model_mode", ""),
            "wakes": len(t.get("wake_schedules") or []),
            "expires_at": t.get("expires_at", ""),
            "cost_today_pct": t.get("cost_today_pct"),
            # A wake count that falls because a lane finished is healthy; the same fall because a lane crashed is
            # not, and the number cannot tell them apart on its own. Main's ruling on 2026-12-12: record the reason
            # beside the number. The one signal this rebuild holds is the agent's own open work, so that is the
            # reason it gives - stood down means nothing is owed, lost means work is owed and nothing will come back
            # for it. It is a reading of the scheduler and the todo list, not of any agent's intent.
            "open_todos": _linked_open(t.get("linked_todos") or []),
            # Zero-match guard. The line above matches on the scheduler's own row shape, and on 2026-12-12 it matched
            # nothing because the entries were compared against bare ids - every agent read as owing nothing and the
            # page agreed with itself. A comparison that matched no row it recognised is a failure, not a pass.
            "linked_rows_seen": len(t.get("linked_todos") or []),
            "linked_rows_parsed": _linked_parsed(t.get("linked_todos") or []),
        })
    items, unmapped = [], []
    for todo in todos.get("todos") or []:
        tid = todo.get("id", "")
        prev = old_map.get(tid)
        row = {
            "todo_id": tid,
            "title": todo.get("title", ""),
            "owner": todo.get("owner", ""),
            "status": todo.get("status", ""),
            "lane": (prev or {}).get("lane", "UNMAPPED"),
            "room": (prev or {}).get("room"),
            "stage": (prev or {}).get("stage", "n/a"),
            "next_step": (prev or {}).get("next_step", ""),
        }
        items.append(row)
        if row["lane"] == "UNMAPPED":
            unmapped.append({"todo_id": tid, "title": row["title"],
                             "why": "opened after the 23:17 mapping and not assigned to a lane by this generator"})
    prev_counts = previous.get("counts") or {}
    doc = dict(previous)
    doc.update({
        "schema": previous.get("schema") or "zt-distribution/1",
        "generated_at": now,
        "sources": dict(previous.get("sources") or {}, **{
            "agents": "tools tasks list --with-cost --json, %d live agent(s), read %s" % (len(agents), now),
            "todos": "tools todos list --json, %d open item(s), read %s" % (len(items), now),
        }),
        "agents": agents,
        "items": items,
        "unmapped": unmapped,
        "lanes": refresh_lanes(previous.get("lanes") or [], agents, items),
    })
    # The counts are computed from the document that is about to be written, not from the lists on the way in: a
    # count that is right about `items` before the file is assembled is not the same claim as a count that is right
    # about the file.
    doc["counts"] = dict(prev_counts, **dict(derived_counts(doc), **{
            "agents_total": len(agents),
            "agents_with_wake": sum(1 for a in agents if a["wakes"]),
            "agents_without_wake": sum(1 for a in agents if not a["wakes"]),
            "agents_stood_down": [a["name"] or a["agent_id"] for a in agents
                                  if not a["wakes"] and not a["open_todos"]],
            "agents_lost": [a["name"] or a["agent_id"] for a in agents
                            if not a["wakes"] and a["open_todos"]],
            "wakes_fell_by": (prev_counts.get("agents_with_wake", 0)
                              - sum(1 for a in agents if a["wakes"])),
            "linked_rows_seen": sum(a["linked_rows_seen"] for a in agents),
            "linked_rows_parsed": sum(a["linked_rows_parsed"] for a in agents),
    }))
    # `by_gate` was carried from the previous file and describes a column the items table does not have: a mapped
    # item carries no `gate`, so 27 + 15 + 4 summed to 46 over a table of 57 and nothing could recompute it. A count
    # with no source is not carried and not zeroed; it is dropped here, and the gate refuses a count it has no rule
    # for if one reappears.
    doc["counts"].pop("by_gate", None)
    doc["findings"] = findings_sentences(doc)
    return doc


def findings_sentences(doc):
    """The record's own summary, computed from the record. Every number in it is read off the artefact.

    On 2026-12-15 this list was carried forward from the previous file by `doc = dict(previous)`, so the committed
    record said "46 of 51 items sit on a lane; 5 have none" while its own table held 57 items with 42 on a lane and
    15 without, and "43 are record, money or content work" where the counts said 49. The counts reconciled with each
    other and the sentences that quote them did not, which is the shape of a count that is right while the content
    beside it is wrong. A sentence is a count in prose, so it is computed here for the same reason the counts are.
    """
    c = doc.get("counts") or {}
    total = c.get("items_total", 0)
    assigned, unassigned = c.get("assigned", 0), c.get("unassigned", 0)
    hunt = c.get("items_on_a_hunt_stage", 0)
    # `UNMAPPED` and `UNASSIGNED` are the absence of a lane, not a lane: ranking them would report the unassigned
    # pile as the busiest lane in the estate, which is a true count of the wrong thing.
    per_lane = {}
    for item in doc.get("items") or []:
        lane = item.get("lane") or "UNMAPPED"
        if lane in ("UNMAPPED", "UNASSIGNED"):
            continue
        per_lane[lane] = per_lane.get(lane, 0) + 1
    out = [
        "%d of %d items sit on a lane; %d have none." % (assigned, total, unassigned),
        "%d items sit on a hunt stage (S0 to S6) and %d are record, money or content work."
        % (hunt, total - hunt),
    ]
    if per_lane:
        lane, n = max(per_lane.items(), key=lambda kv: (kv[1], kv[0]))
        name = next((l.get("name") for l in doc.get("lanes") or [] if l.get("lane") == lane), "")
        out.append("%s %s carries %d items, the most of any lane." % (lane, name, n) if name
                   else "%s carries %d items, the most of any lane." % (lane, n))
    no_live = c.get("lanes_with_items_and_no_live_agent") or []
    out.append("%d lanes carry %d items with no live agent on them; %d lanes have no live agent at all."
               % (len(no_live), c.get("items_on_lanes_with_no_live_agent", 0), c.get("lanes_no_live_agent", 0)))
    absent = c.get("lanes_bound_to_an_absent_agent") or []
    if absent:
        out.append("%d lanes name an agent the scheduler does not hold (%s); the agent table here holds %d with a "
                   "wake, so this is a binding gap, not an idle estate." % (len(absent), ", ".join(absent),
                                                                            c.get("agents_with_wake", 0)))
    empty = sorted(l.get("lane") for l in doc.get("lanes") or [] if l.get("lane") and l["lane"] not in per_lane)
    if empty:
        out.append("%d lanes carry nothing: %s." % (len(empty), ", ".join(empty)))
    return out


def substance(doc):
    """What the file is for: the counts, the agents that exist, and the items with the lane each sits on.

    Timestamps are not substance. A table rebuilt every thirty minutes whose numbers did not move is not a new fact, and
    committing it every half hour would bury the commits that matter under the same line with a new clock.
    """
    return {
        # `wakes_fell_by` is a delta against the previous rebuild, so it is 1 in the file that recorded the fall and 0
        # in the very next build - a field that makes the file disagree with itself the moment it is written, the same
        # shape as `idle_minutes` in the mover. Main's rule of 2026-12-12 13:08: what a rebuild is meant to have changed
        # is not every field it writes.
        "counts": {k: v for k, v in (doc.get("counts") or {}).items()
                   if k not in ("generated_at", "wakes_fell_by")},
        "agents": sorted((a.get("agent_id"), a.get("name"), a.get("wakes")) for a in (doc.get("agents") or [])),
        "items": sorted((i.get("todo_id"), i.get("lane"), i.get("stage")) for i in (doc.get("items") or [])),
    }


def render_md(doc):
    """The page a person reads, from the same numbers. Written every run so the view cannot lag the data."""
    c = doc["counts"]
    L = ["# Distribution - every open item, every live agent, rebuilt from the scheduler", ""]
    L.append("Generated %s by `scripts/distribution.py`. Never edited by hand." % doc["generated_at"])
    L.append("")
    L.append("| What | Count |")
    L.append("| --- | --- |")
    L.append("| Open items | %d |" % c["items_total"])
    L.append("| On a lane | %d |" % c["assigned"])
    L.append("| Unmapped | %d |" % c["unassigned"])
    L.append("| Agents live | %d |" % c.get("agents_total", 0))
    L.append("| Agents with a wake | %d |" % c.get("agents_with_wake", 0))
    L.append("| ... of the ones without, stood down (no open todo) | %d |"
             % len(c.get("agents_stood_down") or []))
    L.append("| ... of the ones without, lost (open todo, no wake) | %d |"
             % len(c.get("agents_lost") or []))
    L.append("")
    if c.get("agents_lost"):
        L.append("")
        L.append("**Lost, not stood down** - each of these owes work and nothing is armed to bring it back: %s."
                 % ", ".join(c["agents_lost"]))
    if c.get("agents_stood_down"):
        L.append("")
        L.append("Stood down - no open todo, so a wake would have nothing to check: %s."
                 % ", ".join(c["agents_stood_down"]))
    L.append("")
    L.append("## Agents")
    L.append("")
    L.append("| Agent | Name | Model mode | Wakes | Expires |")
    L.append("| --- | --- | --- | --- | --- |")
    for a in sorted(doc.get("agents") or [], key=lambda x: (x.get("name") or "").lower()):
        L.append("| `%s` | %s | %s | %d | %s |" % (a["agent_id"], a.get("name") or "-", a.get("model_mode") or "-",
                                                     a.get("wakes", 0), a.get("expires_at") or "-"))
    L.append("")
    L.append("## Items")
    L.append("")
    L.append("| Item | Lane | Owner | Stage | Next step |")
    L.append("| --- | --- | --- | --- | --- |")
    for i in doc.get("items") or []:
        L.append("| %s | %s | %s | %s | %s |" % (i["title"].replace("|", "/")[:80], i["lane"], i["owner"], i["stage"],
                                                 (i.get("next_step") or "").replace("|", "/")[:80]))
    L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="distribution")
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--todos", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--max-age-minutes", type=int, default=35)
    a = ap.parse_args(argv)
    path = os.path.join(a.repo, OUT)
    tasks = json.load(open(a.tasks, encoding="utf-8"))
    todos = json.load(open(a.todos, encoding="utf-8"))
    previous = json.load(open(path, encoding="utf-8")) if os.path.isfile(path) else {}
    doc = build(tasks, todos, previous)
    # A gate that joins two sources fails when the join matched nothing: the entries were there and none of them looked
    # like what the comparison reads. Both flags are written to the file as well, so the next reader can see the counts.
    seen, parsed = doc["counts"].get("linked_rows_seen", 0), doc["counts"].get("linked_rows_parsed", 0)
    if seen and not parsed:
        print("distribution: FAIL - the linked_todos comparison matched no row: %d entr(y/ies) were read and none "
              "carried the scheduler's ` · ` shape, so every agent would read as owing nothing; nothing was written"
              % seen)
        return 1
    if a.write:
        if previous and substance(previous) == substance(doc):
            print("distribution: unchanged - %d item(s), %d agent(s), the scheduler's answer matches the file; "
                  "generated_at stays %s" % (doc["counts"]["items_total"], doc["counts"]["agents_total"],
                                             previous.get("generated_at", "?")))
            return 0
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
        c = doc["counts"]
        with open(os.path.join(a.repo, "_shared", "DISTRIBUTION.md"), "w", encoding="utf-8") as fh:
            fh.write(render_md(doc))
        print("distribution: wrote %s - %d item(s), %d assigned, %d unmapped, %d agent(s), %d with a wake"
              % (OUT, c["items_total"], c["assigned"], c["unassigned"], c["agents_total"], c["agents_with_wake"]))
        print("distribution: without a wake - %d stood down (no open todo: %s), %d lost (open todo: %s)"
              % (len(c.get("agents_stood_down") or []), ", ".join(c.get("agents_stood_down") or []) or "-",
                 len(c.get("agents_lost") or []), ", ".join(c.get("agents_lost") or []) or "-"))
        return 0
    if not previous:
        print("distribution: FAIL - %s does not exist; run --write" % OUT)
        return 1
    try:
        made = datetime.fromisoformat(previous.get("generated_at", ""))
        age = (datetime.now().astimezone() - made).total_seconds() / 60.0
    except Exception:
        age = float("nan")
    # Staleness is the file disagreeing with the scheduler, not the clock: a table whose counts still match is current
    # however old its stamp is, and one whose counts have moved is stale however fresh the stamp looks.
    if substance(previous) != substance(doc):
        print("distribution: STALE - %s disagrees with the scheduler (file: %d item(s), %d agent(s); now: %d, %d); "
              "run --write" % (OUT, previous["counts"]["items_total"], previous["counts"]["agents_total"],
                               doc["counts"]["items_total"], doc["counts"]["agents_total"]))
        return 1
    print("distribution: CLEAN - %s matches the scheduler: %d item(s), %d agent(s), stamped %s (%.0f minutes old)"
          % (OUT, doc["counts"]["items_total"], doc["counts"]["agents_total"], previous.get("generated_at", "?"), age))
    return 0


if __name__ == "__main__":
    sys.exit(main())
