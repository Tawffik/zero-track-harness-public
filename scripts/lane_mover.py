#!/usr/bin/env python3
"""lane_mover - the hourly coordinator: who needs a nudge, and with which one action.

His instruction, 2026-12-12 09:47 EET: every hour, unattended, scan the lanes. Any lane with no wake, or with no
movement in two hours while it still has open work, gets a move message naming the one next action it owns. Log each
move with the lane, the reason and the time. A lane that has genuinely finished gets its todo closed, not a nudge.

What this does and does not do. It decides and it writes the log. It does not send the messages: an agent may only
message its own parent, so the moves are printed and written for the main agent to send, one line each, already
addressed. A mover that cannot deliver is still worth more than a red check nobody reads - but it is not allowed to
pretend it delivered.

The snapshot rule is the same one `scripts/agents.py` learned the hard way at 09:47: a scheduler snapshot older than
SNAPSHOT_MAX_AGE_MIN is a photograph, and a lane that set a wake since it was taken is invisible in it. This refuses to
answer from one.

  python3 scripts/lane_mover.py --tasks /tmp/tasks.json --todos /tmp/todos.json --repo . --write
  python3 scripts/lane_mover.py --tasks /tmp/tasks.json --todos /tmp/todos.json --repo . --check   # exit 1 on drift

Exit: 0 nothing to do, 1 the log is stale against these inputs (with --check), 2 a snapshot that cannot be trusted.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

OUT_JSON = os.path.join("_shared", "LANE-MOVES.json")
OUT_MD = os.path.join("_shared", "LANE-MOVES.md")
DISTRIBUTION = os.path.join("_shared", "DISTRIBUTION.json")
EXEMPT = os.path.join("_shared", "AGENT-WAKE-EXEMPT.json")
SNAPSHOT_MAX_AGE_MIN = 10
IDLE_LIMIT_MIN = 120


def load(path, default=None):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def age_minutes(path):
    try:
        return (dt.datetime.now().timestamp() - os.path.getmtime(path)) / 60.0
    except OSError:
        return None


def last_active_minutes(stamp):
    """Minutes since the scheduler last saw this lane work, or None when it has never been seen."""
    if not stamp:
        return None
    try:
        when = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (dt.datetime.now(dt.timezone.utc) - when.astimezone(dt.timezone.utc)).total_seconds() / 60.0


def parse_linked(row):
    """The scheduler renders a linked todo as one line: `<id> · <status> · owner <who>, <age> · <title>`.

    2026-12-12 09:48: the first cut expected a dict and silently matched nothing, so every move carried "-" as its next
    action. A lane nudged with no action named is a ping, not a move, so the row is parsed rather than assumed.
    """
    if isinstance(row, dict):
        return {"id": row.get("id") or "", "status": row.get("status") or "", "title": row.get("title") or ""}
    parts = [p.strip() for p in str(row).split("·")]
    return {"id": parts[0] if parts else "", "status": parts[1] if len(parts) > 1 else "",
            "title": parts[-1] if len(parts) > 2 else ""}


def next_action(todo, by_todo):
    """The one action a lane owns: the distribution's next step for that todo, or the todo's own words."""
    if not todo:
        return ""
    item = by_todo.get(todo.get("id") or "")
    if item and (item.get("next_step") or "").strip():
        return item["next_step"].strip()
    return (todo.get("title") or todo.get("row") or "").strip()



ROWS = os.path.join("_shared", "AGENT-TASKS.md")
CLOSED = ("done", "retired", "stopped", "withdrawn", "dormant")


def row_states(repo):
    """agent id -> (row id, state word) from `_shared/AGENT-TASKS.md`.

    Main's instruction, 2026-12-12 15:12: the mover read the scheduler's agents and never asked whether the row was still
    open, so five of six proposed closes named rows that had already been closed - a reader saw six moves where one
    existed. The row is the estate's own answer to "is this work", and it is read here before any move is proposed.
    """
    out = {}
    path = os.path.join(repo, ROWS)
    if not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith("| AT-"):
                continue
            cells = line.split("|")
            if len(cells) != 14:
                continue
            rid, agent, state = cells[1].strip(), cells[3].strip().strip("`"), cells[9].strip()
            if agent.startswith("agent-"):
                out[agent] = (rid, (state.split() or [""])[0])
    return out


def scan(tasks_doc, todos_doc, dist, rows=None):
    by_todo = {i.get("todo_id"): i for i in (dist or {}).get("items") or []}
    open_todos = {t.get("id"): t for t in (todos_doc or {}).get("todos") or [] if t.get("status") == "open"}
    exempt = {e.get("agent_id") or e.get("name") for e in (load(os.path.join("_shared", "AGENT-WAKE-EXEMPT.json"),
                                                                {}) or {}).get("agents") or []}
    moves, finished, quiet, stood_down, closed_rows = [], [], [], [], []
    rows = rows or {}
    stood_down_names = set((dist.get("counts") or {}).get("agents_stood_down") or [])
    # Zero-match guard, the same shape as the one in distribution.py: a lane's next action comes from joining the
    # scheduler's linked-todo rows to the todo list, and that join matched nothing once already (2026-12-12 09:48, when
    # the rows were expected as dicts). A join that matched nothing is a failure, not a lane with no action.
    seen = parsed = 0
    for a in tasks_doc.get("task_agents") or []:
        name, aid = a.get("name") or (a.get("task") or "")[:60], a.get("agent_id")
        if aid in exempt or name in exempt:
            # platform-owned: not ours to schedule, so a move here would be a nudge at a lane nobody owns
            continue
        wakes = a.get("wake_schedules") or []
        # The reason a wake count fell, read from the rebuild rather than re-derived: main's fix of 2026-12-12 13:05
        # was that a deliberate stand-down was flagged exactly like a crash, which put three false alarms in one run.
        # A lane with no wake and no open item is stood down - there is nothing for a wake to check and nothing to
        # move - and only a lane with open work and no wake is lost.
        idle = last_active_minutes(a.get("last_active"))
        linked = [parse_linked(t) for t in (a.get("linked_todos") or [])]
        seen += len(a.get("linked_todos") or [])
        parsed += len([x for x in linked if x.get("id")])
        open_linked = [t for t in linked if (t.get("status") or "").lower() == "open"]
        action = next_action(open_linked[0], by_todo) if open_linked else ""
        row = {"lane": name, "agent_id": aid, "wakes": len(wakes), "idle_minutes": None if idle is None else int(idle),
               "open_items": len(open_linked), "next_action": action,
               "last_active": a.get("last_active") or "", "expires_at": a.get("expires_at") or ""}
        rid, rstate = rows.get(aid, ("", ""))
        row["row"], row["row_state"] = rid, rstate
        if rstate in CLOSED:
            # Not a move: the row says this is not work any more. The scheduler still keeping the agent is a different
            # fact - an agent to stop - and it is reported as that rather than as something to do.
            row["reason"] = ("its row %s is %s and the scheduler still keeps the agent: not a move - what needs stopping "
                             "is the agent, not the row" % (rid, rstate))
            closed_rows.append(row)
            continue
        closed_linked = [t for t in linked if (t.get("status") or "").lower() not in ("open", "")]
        if closed_linked and not open_linked:
            # His correction of 2026-12-12 09:48 EET: hunt: reddit and hunt: tiktok are finished, not idle - their
            # cells closed today - and a mover that keeps flagging a closed lane is noise that hides the real ones.
            row["reason"] = ("its linked todo is closed (%s): finished, so delete the lane or close its todo rather than "
                             "nudge it" % closed_linked[0]["id"])
            finished.append(row)
            continue
        if not wakes:
            if open_linked:
                row["reason"] = ("no wake with %d open item(s): lost - work is owed and nothing will start it again"
                                 % len(open_linked))
                moves.append(row)
            else:
                row["reason"] = ("no wake and no open todo: stood down%s - a wake would have nothing to check, so this is "
                                 "not a move" % (" (the rebuild records it as stood down)" if name in stood_down_names
                                                 else ""))
                stood_down.append(row)
        elif idle is not None and idle >= IDLE_LIMIT_MIN and open_linked:
            row["reason"] = "no movement in %d minutes with %d open item(s)" % (int(idle), len(open_linked))
            moves.append(row)
        elif idle is not None and idle >= IDLE_LIMIT_MIN and not open_linked:
            row["reason"] = "no movement in %d minutes and no open item: finished, close its todo rather than nudge it" % int(idle)
            finished.append(row)
        else:
            quiet.append(row)
    return moves, finished, quiet, stood_down, closed_rows, seen, parsed


def render(doc):
    lines = ["# Lane moves - the hourly coordinator", "",
             "**What this is.** His instruction of 2026-12-12 09:47 EET: every hour, unattended, scan the lanes; a lane "
             "with no wake, or with no movement in two hours while it still has open work, gets a move message naming "
             "the one next action it owns; a lane that has finished gets its todo closed, not a nudge.", "",
             "**Read at** %s · scheduler snapshot taken %s · %d lane(s) · %d to move · %d finished · %d quiet · "
             "%d stood down · %d whose row is closed" %
             (doc["generated_at"], ((doc.get("inputs") or {}).get("read") or {}).get("tasks", {}).get("taken") or "-",
              doc["counts"]["lanes"], len(doc["moves"]), len(doc["finished"]), len(doc["quiet"]),
              len(doc.get("stood_down") or []), len(doc.get("row_closed") or [])), "",
             "**It does not send.** An agent may only message its own parent, so each move below is printed and written "
             "for the main agent to send, already addressed. A mover that cannot deliver says so rather than counting "
             "itself done.", ""]
    if doc["moves"]:
        lines += ["## To move", "", "| lane | reason | the one next action | idle (min) | open items | read at |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for m in doc["moves"]:
            lines.append("| %s | %s | %s | %s | %d | %s |" % (
                m["lane"], m["reason"], (m["next_action"] or "-").replace("|", "\\|"),
                "-" if m["idle_minutes"] is None else m["idle_minutes"], m["open_items"], m.get("read_at") or "-"))
        lines.append("")
    if doc["finished"]:
        lines += ["## Finished - close the todo, do not nudge", "",
                  "Each reason was measured against the snapshot named in the header: a lane that has just reported still "
                  "reads quiet until the next read.", "",
                  "| lane | reason | read at |", "| --- | --- | --- |"]
        for f in doc["finished"]:
            lines.append("| %s | %s | %s |" % (f["lane"], f["reason"], f.get("read_at") or "-"))
        lines.append("")
    if doc.get("row_closed"):
        lines += ["## The scheduler keeps an agent whose row is closed", "",
                  "Not work: the row says so. What needs stopping is the agent.", "",
                  "| lane | row | reason |", "| --- | --- | --- |"]
        for f in doc["row_closed"]:
            lines.append("| %s | %s | %s |" % (f["lane"], f.get("row") or "-", f["reason"]))
        lines.append("")
    if doc.get("stood_down"):
        lines += ["## Stood down - nothing to check and nothing to move", "",
                  "| lane | reason |", "| --- | --- |"]
        for f in doc["stood_down"]:
            lines.append("| %s | %s |" % (f["lane"], f["reason"]))
        lines.append("")
    if not doc["moves"] and not doc["finished"]:
        lines.append("Nothing to move and nothing to close this hour.")
        lines.append("")
    lines += ["## Every lane, so the quiet ones are visible", "",
              "| lane | wakes | idle (min) | open items |", "| --- | --- | --- | --- |"]
    for q in doc["quiet"]:
        lines.append("| %s | %d | %s | %d |" % (
            q["lane"], q["wakes"], "-" if q["idle_minutes"] is None else q["idle_minutes"], q["open_items"]))
    lines.append("")
    return "\n".join(lines) + "\n"


def _comparable(rows):
    """What a rebuild is meant to have changed, which is not everything in the row.

    Main's decision, 2026-12-12 13:08: `idle_minutes` ticks on its own, so a `--check` that compared it could never be
    green a minute after its own `--write`, and a gate that can never be green is a gate people learn to ignore. The
    field is left out of the comparison and stays in the record.
    """
    return [{k: v for k, v in (r or {}).items() if k != "idle_minutes"} for r in (rows or [])]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lane_mover")
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--todos", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--allow-stale", action="store_true")
    a = ap.parse_args(argv)

    ages = {p: age_minutes(p) for p in (a.tasks, a.todos)}
    stale = {p: v for p, v in ages.items() if v is None or v > SNAPSHOT_MAX_AGE_MIN}
    if stale and not a.allow_stale:
        for p, v in stale.items():
            print("lane_mover: %s is %s - re-read the scheduler before deciding anything about a lane"
                  % (p, "unreadable" if v is None else "%.0f minutes old" % v))
        return 2

    tasks_doc = load(a.tasks, {})
    todos_doc = load(a.todos, {})
    dist = load(os.path.join(a.repo, DISTRIBUTION), {})
    moves, finished, quiet, stood_down, closed_rows, linked_seen, linked_parsed = scan(
        tasks_doc, todos_doc, dist, row_states(a.repo))
    if linked_seen and not linked_parsed:
        print("lane_mover: FAIL - the linked-todo join matched no row: %d entr(y/ies) were read and none carried an id, "
              "so every move would name no action; nothing was written" % linked_seen)
        return 1
    # Main's instruction, 2026-12-12 17:16: a lane that has just reported looks quiet to a mover reading a snapshot
    # taken before that message arrived. Every row now carries the instant its snapshot was taken, so a reader can tell
    # "quiet for 163 minutes" from "quiet for 163 minutes according to a snapshot that predates the last message".
    def stamp(path):
        try:
            return dt.datetime.fromtimestamp(os.path.getmtime(path)).astimezone().isoformat(timespec="seconds")
        except OSError:
            return ""
    read = {"tasks": {"path": a.tasks, "taken": stamp(a.tasks), "age_minutes": ages.get(a.tasks)},
            "todos": {"path": a.todos, "taken": stamp(a.todos), "age_minutes": ages.get(a.todos)}}
    for group in (moves, finished, quiet, stood_down, closed_rows):
        for r in group:
            r["read_at"] = read["tasks"]["taken"]
    doc = {"schema": "zt-lane-moves/1",
           "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "inputs": {"tasks": a.tasks, "todos": a.todos, "distribution": DISTRIBUTION, "read": read,
                      "snapshot_age_minutes": {p: (None if v is None else int(v)) for p, v in ages.items()}},
           "rule": "no wake, or no movement in %d minutes with open work; a finished lane is closed, not nudged" % IDLE_LIMIT_MIN,
           "counts": {"lanes": len(moves) + len(finished) + len(quiet) + len(stood_down) + len(closed_rows),
                      "to_move": len(moves), "finished": len(finished), "quiet": len(quiet),
                      "stood_down": len(stood_down), "row_closed": len(closed_rows)},
           "moves": moves, "finished": finished, "quiet": quiet, "stood_down": stood_down,
           "row_closed": closed_rows}
    text, md = json.dumps(doc, ensure_ascii=False, indent=1) + "\n", render(doc)

    if a.write:
        for path, body in ((os.path.join(a.repo, OUT_JSON), text), (os.path.join(a.repo, OUT_MD), md)):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        print("lane_mover: wrote %s - %d lane(s), %d to move, %d finished, %d quiet, %d stood down, "
              "%d whose row is closed" % (OUT_MD, doc["counts"]["lanes"], len(moves), len(finished), len(quiet),
                                          len(stood_down), len(closed_rows)))
        for m in moves:
            print("  MOVE  %-40s %s | next: %s" % (m["lane"], m["reason"], m["next_action"] or "-"))
        for f in finished:
            print("  CLOSE %-40s %s" % (f["lane"], f["reason"]))
        return 0

    on_disk = load(os.path.join(a.repo, OUT_JSON), {})
    if (_comparable(on_disk.get("moves")) != _comparable(moves)
            or _comparable(on_disk.get("finished")) != _comparable(finished)
            or _comparable(on_disk.get("quiet")) != _comparable(quiet)
            or _comparable(on_disk.get("stood_down")) != _comparable(stood_down)):
        print("lane_mover: %s does not match these snapshots; run --write" % OUT_JSON)
        return 1
    print("lane_mover: CLEAN - %d lane(s), %d to move, %d finished, %d quiet, %d stood down, from a %.0f-minute-old snapshot"
          % (doc["counts"]["lanes"], len(moves), len(finished), len(quiet), len(stood_down),
             max(v for v in ages.values() if v is not None)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
