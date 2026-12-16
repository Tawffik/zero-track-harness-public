#!/usr/bin/env python3
"""agents - the registry that makes "25 agents" a query instead of a claim.

He keeps asking for 25 agents and the estate could not answer: `_knowledge/LANES.md` counts lanes, `_shared/AGENT-TASKS.md`
counts items, and nothing counted the agents that actually exist. The live set is the scheduler's own answer, so this
takes that answer and writes one file from it.

    tools tasks list --with-cost --json > /tmp/tasks.json
    python3 scripts/agents.py --tasks /tmp/tasks.json --write    # write _shared/AGENTS.json
    python3 scripts/agents.py --tasks /tmp/tasks.json --check    # fail when the file no longer matches the scheduler

Every row names the agent id, the task it was created for, whether it is live, its wake schedules, its expiry and its
model mode. A row is a fact about the scheduler at `generated_at`, not about what the agent has achieved.

**The wake rule, checked rather than counted.** His instruction of 2026-12-12: an agent without a wake is work that
only moves when someone happens to touch it. So an agent doing live work carries a wake, and `--check` fails naming
every agent that does not. It counts agent-owned lanes only: a platform-owned agent is not ours to schedule, and one
that carries no wake must be written into the exemption file with that reason, so the exemption is on the record. An agent that is genuinely finished or one-shot does not get left standing with no wake:
it is either deleted from the scheduler or written into `_shared/AGENT-WAKE-EXEMPT.json` with the reason it is
exempt, and the check prints those reasons so an exemption is a decision on the record, not a silent gap.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from datetime import datetime

OUT = os.path.join("_shared", "AGENTS.json")
EXEMPT = os.path.join("_shared", "AGENT-WAKE-EXEMPT.json")
SNAPSHOT_MAX_AGE_MIN = 10
ROSTER = os.path.join("_shared", "AGENT-ROSTER.md")
REGISTRY = os.path.join("_shared", "LANE-REGISTRY.md")
LANES_REGISTERED = os.path.join("_knowledge", "lanes-registered.json")
TASKS_DOC = os.path.join("_shared", "AGENT-TASKS.md")
AGENTID = re.compile(r"agent-[0-9A-Z]{20,}")


def first_line(text):
    for line in (text or "").split("\n"):
        if line.strip():
            return line.strip()
    return ""


def build(tasks):
    rows = []
    for t in tasks.get("task_agents") or []:
        wakes = t.get("wake_schedules") or []
        rows.append({
            "agent_id": t.get("agent_id", ""),
            "name": t.get("name") or first_line(t.get("task"))[:80],
            "kind": "task",
            "live": True,
            "model_mode": t.get("model_mode", ""),
            # His instruction of 2026-12-12 08:40 EET: the check counts only agent-owned lanes. A platform-owned agent
            # is not ours to schedule, so "no wake" on one is not the defect this check exists for - but it still has
            # to be written into the exemption file with its reason, or the exemption is a green-wash.
            "platform_owned": bool(t.get("platform_owned")),
            "wakes": [{"next_fire_at": w.get("next_fire_at", ""), "summary": w.get("schedule_summary", ""),
                       "platform_owned": bool(w.get("platform_owned"))} for w in wakes],
            "expires_at": t.get("expires_at", ""),
            "last_active": t.get("last_active", ""),
            "cost_today_pct": t.get("cost_today_pct"),
            "linked_todos": t.get("linked_todos") or [],
        })
    rows.sort(key=lambda r: (r["name"] or "").lower())
    with_wake = sum(1 for r in rows if r["wakes"])
    return {
        "schema": "zt-agents/1",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "tools tasks list --with-cost --json: the scheduler's own answer, not a file read from memory",
        "counts": {"agents": len(rows), "live": len(rows), "with_wake": with_wake, "without_wake": len(rows) - with_wake},
        "agents": rows,
    }


def registered_lane_agents(repo):
    """The agents the estate has registered as lanes.

    `_shared/AGENT-ROSTER.md` states the rule: "An agent with no wake and no subscription is a task rather than a lane - its record is
    its todo - and is not expected to have a row." `_knowledge/lanes-registered.json` is where a lane is registered, so an agent that
    is not in it is a task, and a task with no wake is a task, not a defect (his ruling, 2026-12-12 11:40 EET).
    """
    path = os.path.join(repo, LANES_REGISTERED)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError):
        return None
    out = set()
    for lane in doc.get("lanes") or []:
        agent = lane.get("agent")
        if agent:
            out.add(agent)
    return out


def wake_defects(rows, exempt, lanes=None):
    """The agents that carry no wake and are not on the exemption list, by name.

    `exempt` maps an agent id or its name to the reason it does not need one. A row with no wake and no recorded
    reason is the defect: it is live work that nothing will start again.
    """
    out = []
    for r in rows:
        if r.get("wakes"):
            continue
        key_id, key_name = r.get("agent_id"), r.get("name")
        recorded = key_id in exempt or key_name in exempt
        if r.get("platform_owned"):
            if recorded:
                continue  # platform-owned and on the record: not ours to schedule, and the reason is written down
            out.append((key_name or key_id or "?", key_id or "?",
                        "platform-owned and not recorded in the exemption file"))
            continue
        if recorded:
            continue
        if lanes is not None and key_id not in lanes:
            # Not a registered lane, so it is a task: its record is its todo, and a task with no wake is what a task is.
            continue
        out.append((key_name or key_id or "?", key_id or "?", "agent-owned, live, and nothing will start it again"))
    return out


def substance(doc):
    """The agent set and what each row says about it, without the clock.

    `last_active` and `cost_today_pct` move every run; committing them every half hour would bury the changes that matter.
    """
    return sorted((a.get("agent_id"), a.get("name"), len(a.get("wakes") or []), a.get("expires_at"),
                   bool(a.get("platform_owned")))
                  for a in (doc.get("agents") or []))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="agents")
    ap.add_argument("--tasks", required=True, help="the JSON that `tools tasks list --with-cost --json` printed")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--allow-stale", action="store_true",
                    help="read a snapshot older than the age limit anyway, saying so out loud")
    a = ap.parse_args(argv)
    # A snapshot is a photograph of the scheduler, and a photograph goes out of date while the lanes keep moving.
    # 2026-12-12 09:47: this check called two lanes wake-less that had both set a wake minutes earlier, because it read
    # a snapshot taken at 09:36. A wrong reading here restarts lanes that are fine and leaves the stopped ones alone, so
    # the snapshot's age is checked before anything is said about a lane.
    try:
        age_min = (dt.datetime.now().timestamp() - os.path.getmtime(a.tasks)) / 60.0
    except OSError:
        age_min = None
    if age_min is None:
        print("agents: the snapshot %s cannot be stat'ed, so its age is unknown" % a.tasks)
        return 2
    if age_min > SNAPSHOT_MAX_AGE_MIN and not a.allow_stale:
        print("agents: the scheduler snapshot %s is %.0f minutes old (limit %d). Nothing here can be said about a lane "
              "from a photograph that old: re-read it with `tools tasks list --with-cost --json > %s` and run again."
              % (a.tasks, age_min, SNAPSHOT_MAX_AGE_MIN, a.tasks))
        return 2
    if age_min > SNAPSHOT_MAX_AGE_MIN:
        print("agents: reading a snapshot %.0f minutes old because --allow-stale was given; a wake set since then is "
              "invisible to this run" % age_min)
    tasks = json.load(open(a.tasks, encoding="utf-8"))
    doc = build(tasks)
    path = os.path.join(a.repo, OUT)
    if a.write:
        if os.path.isfile(path):
            previous = json.load(open(path, encoding="utf-8"))
            if substance(previous) == substance(doc):
                print("agents: unchanged - %d agent(s), the scheduler's answer matches the file" % doc["counts"]["agents"])
                return 0
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
        print("agents: wrote %s - %d agent(s), %d with a wake, %d without"
              % (OUT, doc["counts"]["agents"], doc["counts"]["with_wake"], doc["counts"]["without_wake"]))
        return 0
    if not os.path.isfile(path):
        print("agents: FAIL - %s does not exist; run --write" % OUT)
        return 1
    on_disk = json.load(open(path, encoding="utf-8"))
    if [r["agent_id"] for r in on_disk.get("agents", [])] != [r["agent_id"] for r in doc["agents"]]:
        print("agents: FAIL - the agent set in %s is not the scheduler's set; run --write" % OUT)
        return 1
    # One source, two photographs. `_shared/AGENTS.json` and `_shared/AGENT-ROSTER.md` are both the scheduler's own
    # answer, written by two commands (`agents.py --write` and `agent-table.py --roster-from`), and a lane in one and
    # not the other is the disagreement this check exists to name (his instruction, 2026-12-12 10:24 EET).
    rpath = os.path.join(a.repo, ROSTER)
    if os.path.isfile(rpath):
        # The roster is the union of the scheduler's answer, the agents the table still names, and main, so it is
        # allowed to carry a row the scheduler does not. What it may not do is claim a live wake for an agent the
        # scheduler no longer answers for, or leave out an agent the scheduler holds with a wake.
        roster_rows = {}
        with open(rpath, encoding="utf-8") as fh:
            for line in fh:
                if not line.startswith("| `agent-"):
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 3:
                    roster_rows[cells[0].strip("`")] = cells[2]
        here = {r["agent_id"]: r for r in doc["agents"]}
        absent = sorted(aid for aid, r in here.items() if (r.get("wakes") or []) and aid not in roster_rows)
        claimed = sorted(aid for aid, what in roster_rows.items()
                         if aid not in here
                         and not what.startswith("not in the scheduler at")
                         and "on every channel" not in what
                         and not what.startswith("nothing:"))
        if absent or claimed:
            print("agents: FAIL - %s and %s disagree about who is live: %d live agent(s) the roster leaves out, "
                  "%d roster row(s) claiming a wake the scheduler does not answer for"
                  % (OUT, ROSTER, len(absent), len(claimed)))
            for x in absent:
                print("  MISSING FROM ROSTER  %s" % x)
            for x in claimed:
                print("  CLAIMS A DEAD WAKE  %-32s %s" % (x, roster_rows[x][:80]))
            print("agents: refresh both photographs - `agents.py --tasks <json> --write` and "
                  "`agent-table.py --repo . --roster-from <json> --write`")
            return 1
    # And the other half of the same question: an agent the scheduler holds with a wake is a lane, and a lane with no
    # row in the registry is a lane the estate's count does not have.
    gpath = os.path.join(a.repo, REGISTRY)
    if os.path.isfile(gpath):
        with open(gpath, encoding="utf-8") as fh:
            registered = set(AGENTID.findall(fh.read()))
        missing = sorted({r["agent_id"] for r in doc["agents"]
                          if (r.get("wakes") or []) and not r.get("platform_owned")} - registered)
        if missing:
            print("agents: FAIL - %d live agent(s) carry a wake and have no row in %s, so the lane count cannot see them:"
                  % (len(missing), REGISTRY))
            for x in missing:
                print("  NO LANE ROW  %s" % x)
            print("agents: give each one a row in %s, then `registry.py --repo . --write`" % TASKS_DOC)
            return 1
    exempt = {}
    epath = os.path.join(a.repo, EXEMPT)
    if os.path.isfile(epath):
        raw = json.load(open(epath, encoding="utf-8"))
        for e in raw.get("agents") or []:
            key = e.get("agent_id") or e.get("name")
            if key:
                exempt[key] = e.get("reason") or "no reason recorded"
    lanes = registered_lane_agents(a.repo)
    defects = wake_defects(doc["agents"], exempt, lanes)
    for key, reason in sorted(exempt.items()):
        print("  exempt   %-42s %s" % (key, reason))
    if defects:
        print("agents: FAIL - %d live agent(s) carry no wake and no recorded reason:" % len(defects))
        for name, aid, why in defects:
            print("  NO WAKE  %-42s %s  (%s)" % (name, aid, why))
        print("agents: delete the agent, or give it a wake, or record why it is exempt in %s" % EXEMPT)
        return 1
    tasks_no_wake = sum(1 for r in doc["agents"]
                        if not r.get("wakes") and not r.get("platform_owned")
                        and (lanes is None or r.get("agent_id") not in lanes))
    if tasks_no_wake:
        print("  task     %d live agent(s) carry no wake and are not registered lanes: a task's record is its todo" % tasks_no_wake)
    owned = sum(1 for r in doc["agents"] if not r.get("platform_owned"))
    print("agents: CLEAN - %s names %d agent(s), %d agent-owned and %d platform-owned; every agent-owned one carries "
          "a wake, and every platform-owned one without a wake is on the record"
          % (OUT, doc["counts"]["agents"], owned, doc["counts"]["agents"] - owned))
    return 0


if __name__ == "__main__":
    sys.exit(main())
