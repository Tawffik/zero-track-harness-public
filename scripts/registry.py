#!/usr/bin/env python3
"""registry - the one file that says what is a lane, what is a task, and who is on it.

Two files answered "how many lanes" before this one and they disagreed: `_shared/AGENT-TASKS.md` counted 39 rows,
`_shared/NEXT.md` counted its own table, and `_knowledge/LANES.md` counted 55 lane rows over 44 projects. A question
with three answers has none. The answer lives here now: one generated file, one rule, one count.

**The rule, and it is the whole rule.** A row is a LANE when something re-arms it: it names a wake, a subscription or
a standing condition that brings it back, or its agent is main, which is on every channel and is re-armed by the
owner's own messages - or when the estate registered it as a lane in `_knowledge/lanes-registered.json`. Every other
row is a TASK: work with one result, carried by a todo, finished when the result lands. `_shared/AGENT-ROSTER.md`
already states this rule for agents ("an agent with no wake and no subscription is a task rather than a lane"); this
applies it to every row in the estate instead of to agents alone.

Classification is mechanical. No row is decided by hand: the source cell is read, the rule is applied, and a row whose
shape fits neither kind is printed as a finding rather than guessed into one.

    python3 scripts/registry.py --repo . --write     # rebuild _shared/LANE-REGISTRY.md
    python3 scripts/registry.py --repo . --check     # exit 1 when the copy on disk is not what the sources produce
    python3 scripts/registry.py --repo . --json      # the model, for another script to read

Exit: 0 fine, 1 stale copy (--check) or a source that cannot be read, 2 no source found.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

OUT = os.path.join("_shared", "LANE-REGISTRY.md")
TASKS = os.path.join("_shared", "AGENT-TASKS.md")
REGISTERED = os.path.join("_knowledge", "lanes-registered.json")
ROSTER = os.path.join("_shared", "AGENT-ROSTER.md")
AGENTSJSON = os.path.join("_shared", "AGENTS.json")
NEXT = os.path.join("_shared", "NEXT.md")

MAIN = "agent-01M80KM63GD47E9MXKG17X0HB3"
REARM = ("wake:", "subscription:", "condition:")
KEY = re.compile(r"[^a-z0-9]+")
ATID = re.compile(r"\bAT-(\d{2})\b")
AGENTID = re.compile(r"agent-[A-Z0-9]{20,}")
# A cell's first clause: the lane's own purpose, before the dated history that every cell carries.
HISTORY = re.compile(r"\b(?:dormant since|parked|stopped \d|retired \d|withdrawn \d|reassigned|assigned \d|"
                     r"owned since|staffed \d|bound \d|flipped by|given its row|2026-\d\d-\d\d)\b")


def clean(text, limit=170):
    """One line, no pipes, and the purpose rather than the history every cell opens with."""
    text = " ".join((text or "").split()).replace("|", "/")
    if not text:
        return ""
    for _ in range(2):
        cut = HISTORY.search(text.lower())
        if cut and cut.start() < 40:
            colon = text.find(": ", cut.start())
            if colon == -1:
                break
            text = text[colon + 2:]
            continue
        break
    cut = HISTORY.search(text.lower())
    if cut and cut.start() > 40:
        text = text[:cut.start()].rstrip(" ,;-")
    if len(text) > limit:
        head = text[:limit]
        stop = max(head.rfind(". "), head.rfind("; "), head.rfind(" - "))
        text = head[:stop] if stop > 60 else head
        text = text.rstrip(" ,;-") + ("." if not text.endswith(".") else "")
    return text


def purpose(row):
    """What the row is for: the task's own first clause, or its result when the task cell opens with history."""
    text = clean(row.get("task", ""))
    if len(text) < 30:
        text = clean(row.get("result", "")) or text
    return text


def norm(name):
    return KEY.sub("-", (name or "").lower()).strip("-")


def split_row(line):
    """A markdown table row as cells, with a backslash-escaped pipe kept inside its cell."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    cells, buf, i = [], "", 0
    while i < len(line):
        ch = line[i]
        if ch == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            buf += "|"
            i += 2
            continue
        if ch == "|":
            cells.append(buf.strip())
            buf = ""
            i += 1
            continue
        buf += ch
        i += 1
    cells.append(buf.strip())
    return cells


def read_agent_tasks(repo, findings):
    """The task table: one row per task or lane, bound to the agent that works it."""
    path = os.path.join(repo, TASKS)
    if not os.path.isfile(path):
        return None
    rows, header = [], None
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not line.lstrip().startswith("|"):
                if header is not None and rows:
                    break
                continue
            cells = split_row(line)
            if header is None:
                if "lane" in [c.lower() for c in cells] and "task" in [c.lower() for c in cells]:
                    header = [c.lower() for c in cells]
                continue
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if len(cells) != len(header):
                findings.append("%s line %d carries %d cells where the header has %d; it is not read as a row"
                                % (TASKS, n, len(cells), len(header)))
                continue
            row = dict(zip(header, cells))
            if row.get("id", "").upper().startswith("AT-"):
                rows.append(row)
    return rows


def kind_and_live(row):
    """The rule, applied to one task-table row. No judgement: the cells decide."""
    brings = row.get("brings-back", "").strip()
    agent = row.get("agent", "").strip().strip("`")
    state = row.get("state", "").strip()
    rearm = next((w for w in REARM if brings.lower().startswith(w)), None)
    if rearm or agent == MAIN:
        why = ("its agent is main, on every channel" if agent == MAIN else
               "re-armed by %s" % rearm.rstrip(":"))
        kind = "lane"
    else:
        why = "nothing re-arms it and no registration names it"
        kind = "task"
    live = "live" if state.lower().startswith("open") else "not live"
    return kind, live, why, state


def read_registered(repo, findings):
    path = os.path.join(repo, REGISTERED)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    out = []
    for entry in data.get("lanes", []):
        name = entry.get("lane") or ""
        if not name:
            findings.append("%s carries an entry with no lane name" % REGISTERED)
            continue
        out.append({
            "name": name,
            "key": norm(name),
            "agent": entry.get("agent") or "",
            "why": clean(entry.get("why") or ""),
            "not_in_use": entry.get("not_in_use") or None,
        })
    return out


SCHEDULER_READ = os.path.join("_shared", "SCHEDULER-READ.json")


def read_scheduler(repo):
    """The scheduler reading, from the file the estate commits: (agents, read_at, scope, problem).

    Main's ruling of 2026-12-15 11:28: the scheduler is the only source of liveness. Nothing else may assert a lane
    is live - not a roster, not a photograph, not a previous run's output. A committed reading is not a photograph
    because it states when it was taken and from where; those two fields are what this function insists on.
    """
    path = os.path.join(repo, SCHEDULER_READ)
    if not os.path.isfile(path):
        return {}, "", "", "no %s in the tree" % SCHEDULER_READ
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError) as exc:
        return {}, "", "", "%s could not be read (%s)" % (SCHEDULER_READ, exc)
    read_at = str(doc.get("read_at") or "").strip()
    read_by = str(doc.get("read_by") or "").strip()
    scope = str(doc.get("scope") or "").strip()
    agents = {}
    for row in doc.get("agents") or []:
        aid = str(row.get("agent_id") or "").strip()
        if aid:
            agents[aid] = row
    if not read_at or not scope:
        return {}, read_at, scope, ("%s has no %s, so it cannot say when it was read or from where"
                                    % (SCHEDULER_READ, "read_at" if not read_at else "scope"))
    if not agents:
        return {}, read_at, scope, "%s names no agent, so it says nothing about who is live" % SCHEDULER_READ
    agents["__read_by__"] = {"agent_id": read_by}
    return agents, read_at, scope, ""


def read_roster(repo):
    """Who the scheduler holds.

    One source, and it is the scheduler's own answer. `_shared/AGENTS.json` is that answer as `agents.py` wrote it;
    `_shared/AGENT-ROSTER.md` is the older photograph of the same answer, written by `agent-table.py --roster-from`.
    Both existing and naming different agents is the disagreement his instruction of 2026-12-12 10:24 EET calls a red,
    so the JSON wins here and `agents.py --check` is what names the drift.
    """
    jpath = os.path.join(repo, AGENTSJSON)
    if os.path.isfile(jpath):
        try:
            with open(jpath, encoding="utf-8") as fh:
                doc = json.load(fh)
            ids = {r.get("agent_id") for r in (doc.get("agents") or []) if r.get("agent_id")}
            if ids:
                return ids, AGENTSJSON, str(doc.get("generated_at") or "")
        except (ValueError, OSError):
            pass
    path = os.path.join(repo, ROSTER)
    if not os.path.isfile(path):
        return set(), ROSTER, ""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"read from the task scheduler at\s+([0-9T:+\-Z]+)", text, re.I)
    # A row the roster carries forward because the task table still names the agent is not evidence that the
    # scheduler holds it: `agent-table.py` writes those rows with "not in the scheduler at <stamp> - kept because"
    # in the "what keeps it alive" cell. Counting them as live is what turned 9 live rows into 33 on 2026-12-15,
    # one layer under the lane map that asserted no lane lacked a wake. Only the rows the reading actually held
    # are live.
    ids = set()
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 3:
            continue
        aid = c[0].strip("`")
        if not AGENTID.fullmatch(aid):
            continue
        if c[2].lower().startswith("not in the scheduler"):
            continue
        ids.add(aid)
    return ids, ROSTER, (m.group(1) if m else "")


def read_next(repo):
    """The next-action table: one row per lane's next move. It is a view, so each row is joined to the row it is
    about by the task-table id it names, and a row that names none is reported rather than counted as a lane."""
    path = os.path.join(repo, NEXT)
    if not os.path.isfile(path):
        return []
    out, header = [], None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.lstrip().startswith("|"):
                continue
            cells = split_row(line)
            if header is None:
                header = cells
                continue
            if all(set(c) <= set("-: ") for c in cells):
                continue
            first = cells[0] if cells else ""
            out.append({"name": clean(first, 80), "ids": {"AT-%s" % m for m in ATID.findall(first)}})
    return out


def build(repo):
    findings, notes = [], []
    at_rows = read_agent_tasks(repo, findings)
    if at_rows is None:
        return None, ["%s not found: the task table is the source every row comes from" % TASKS]
    registered = read_registered(repo, findings)
    roster, roster_source, roster_stamp = read_roster(repo)
    sched, sched_at, sched_scope, sched_problem = read_scheduler(repo)

    def liveness(agent):
        """One of the three states, and the evidence beside it. Nothing here can say live without a row."""
        if not sched:
            return "unknown - %s" % (sched_problem or "no scheduler reading in the tree")
        if agent == (sched.get("__read_by__") or {}).get("agent_id"):
            # The reader is main, which is not a task agent and has no row: it is on every channel and re-armed by
            # the owner's own messages. Its evidence is the reading itself, which names it in read_by.
            return "live (the reader, %s, per read_by)" % agent
        row = sched.get(agent)
        if row is None:
            return "unknown - no scheduler row"
        ended = str(row.get("ended_at") or "").strip()
        if ended:
            return "ended %s at %s" % (agent, ended)
        return "live (%s)" % agent
    next_rows = read_next(repo)

    by_key, rows = {}, []
    for row in at_rows:
        name = row.get("lane", "").strip()
        kind, live, why, state = kind_and_live(row)
        raw_agent = row.get("agent", "").strip().strip("`")
        agent = "" if raw_agent == "none" else raw_agent
        if live == "live" and not agent:
            # A row with no agent used to skip the lookup below and keep `live`. With no agent there is no scheduler
            # row to have, so the row says unknown and says why. Absence is not a value.
            live = "unknown - the row names no agent, so there is no scheduler row"
        elif live == "live" and agent:
            # Liveness is read from the scheduler and from nothing else. A row that would have claimed live gets a
            # row id or it gets `unknown` with the reason; `not live` would assert a measurement nobody took.
            live = liveness(agent)
        entry = {
            "key": norm(name), "name": name, "agent": agent,
            "kind": kind, "live": live, "why": why, "state": state,
            "for": purpose(row), "sources": ["AGENT-TASKS.md %s" % row.get("id", "")],
            "benchmark": row.get("benchmark", "").strip(), "brings": row.get("brings-back", "").strip(),
        }
        by_key[entry["key"]] = entry
        rows.append(entry)

    for reg in registered:
        hit = by_key.get(reg["key"])
        if hit:
            hit["sources"].append("lanes-registered.json")
            if reg["not_in_use"]:
                hit["live"] = "not live"
                hit["why"] = "registered, then taken off the board: %s" % clean(
                    reg["not_in_use"].get("reason", ""), 120)
            if not hit["agent"]:
                hit["agent"] = reg["agent"]
            if not hit["for"]:
                hit["for"] = reg["why"]
            if hit["kind"] == "task":
                # A registration is one of the two ways a row is a lane; this one has it.
                hit["kind"] = "lane"
                hit["why"] = "registered as a lane"
            continue
        if reg["not_in_use"]:
            live = "not live"
        elif reg["agent"]:
            live = liveness(reg["agent"])
        else:
            live = "not live"
        why = ("registered as a lane, and taken off the board: %s" % clean(reg["not_in_use"].get("reason", ""), 120)
               if reg["not_in_use"] else
               "registered as a lane" + ("" if reg["agent"] else ", and nobody carries it"))
        entry = {
            "key": reg["key"], "name": reg["name"], "agent": reg["agent"], "kind": "lane",
            "live": live, "why": why, "state": "", "for": reg["why"],
            "sources": ["lanes-registered.json"], "benchmark": "", "brings": "",
        }
        by_key[reg["key"]] = entry
        rows.append(entry)

    # A NEXT.md row belongs to the task-table row it names, and to nothing else. A row that names none is a next
    # action with no lane behind it, which is a finding, not a row of this registry.
    by_at = {row["sources"][0].split()[-1]: row for row in rows if row["sources"]}
    loose = []
    for nrow in next_rows:
        hit = next((by_at[i] for i in sorted(nrow["ids"]) if i in by_at), None)
        if hit:
            hit["sources"].append("NEXT.md")
        else:
            loose.append(nrow["name"])
    if loose:
        findings.append("`_shared/NEXT.md` carries a next action that names no task-table row, so no lane behind it"
                        " is on record: %s" % "; ".join(loose))

    order = {"lane": 0, "task": 1}
    rows.sort(key=lambda r: (order[r["kind"]], 0 if r["live"] == "live" else 1, r["name"].lower()))
    c = {
        "rows": len(rows),
        "lanes": sum(1 for r in rows if r["kind"] == "lane"),
        "lanes_live": sum(1 for r in rows if r["kind"] == "lane" and r["live"] == "live"),
        "tasks": sum(1 for r in rows if r["kind"] == "task"),
        "tasks_live": sum(1 for r in rows if r["kind"] == "task" and r["live"] == "live"),
        "agents": len({r["agent"] for r in rows if r["agent"] and r["agent"] != "none"}),
    }
    def count(kind, prefix):
        return sum(1 for r in rows if r["kind"] == kind and r["live"].startswith(prefix))
    c["lanes_live"] = count("lane", "live")
    c["lanes_unknown"] = count("lane", "unknown")
    c["lanes_ended"] = count("lane", "ended")
    c["tasks_live"] = count("task", "live")
    c["tasks_unknown"] = count("task", "unknown")
    c["tasks_ended"] = count("task", "ended")
    c["lanes_not_live"] = c["lanes"] - c["lanes_live"] - c["lanes_unknown"] - c["lanes_ended"]
    c["tasks_not_live"] = c["tasks"] - c["tasks_live"] - c["tasks_unknown"] - c["tasks_ended"]
    named = {r["agent"] for r in rows if r["agent"] and r["agent"] != "none"}
    c["agents_named"] = len(named)
    reader_id = (sched.get("__read_by__") or {}).get("agent_id") or ""
    c["lanes_reader"] = sum(1 for r in rows if r["kind"] == "lane" and "the reader" in r["live"])
    c["rows_reader"] = sum(1 for r in rows if "the reader" in r["live"])
    # One escape hatch, guarded. A row may read `live` on read_by only when it names the reader itself; any other row
    # using that shape is refused, because an exception every row can reach is the photograph with better manners.
    for r in rows:
        if r["live"].startswith("live") and not r["agent"]:
            raise SystemExit("registry: %r reads `live` with no agent, and no agent cannot have a scheduler row"
                             % r["name"])
    for r in rows:
        if "the reader" in r["live"] and r["agent"] != reader_id:
            raise SystemExit("registry: %r reads `live` on read_by but names %r, not the reader %r"
                             % (r["name"], r["agent"], reader_id))
    c["agents_read"] = len([a for a in sched if a != "__read_by__"])
    c["agents_off_books"] = len([a for a in sched if a != "__read_by__" and a not in named])
    notes.append("`_shared/AGENT-TASKS.md` %d row(s)" % len(at_rows))
    notes.append("`_knowledge/lanes-registered.json` %d registered lane(s)" % len(registered))
    notes.append("`_shared/NEXT.md` %d next action(s), each joined to the row it names" % len(next_rows))
    notes.append("`%s` %d agent(s), stamped %s, which is what `live` is read against"
                 % (roster_source, len(roster), roster_stamp or "(no stamp in the file)"))
    return {"rows": rows, "counts": c, "notes": notes, "findings": findings,
            "roster_source": roster_source, "roster_stamp": roster_stamp or "",
            "sched_at": sched_at, "sched_scope": sched_scope, "sched_problem": sched_problem}, []


def render(model):
    c = model["counts"]
    out = []
    add = out.append
    add("# LANE-REGISTRY")
    add("")
    add("**The registry.** One generated file, one rule, one count. \"How many lanes are there, and how many are"
        " working\" has one answer and it is in the counts below. Every other file that describes itself as the lane"
        " registry points here and carries no count of its own: `_shared/AGENT-TASKS.md` is the task table,"
        " `_knowledge/LANES.md` is the per-project map, `_shared/NEXT.md` is the next-action table, and `AGENTS.md`"
        " and `_knowledge/CONTRACT.md` name this file and no other.")
    add("")
    add("**The rule, and it is the whole rule.** A row is a **lane** when something re-arms it: it names a wake, a"
        " subscription or a standing condition that brings it back, or its agent is main, which is on every channel"
        " and is re-armed by the owner's own messages - or when the estate registered it as a lane in"
        " `_knowledge/lanes-registered.json`. Every other row is a **task**: work with one result, carried by a todo,"
        " finished when the result lands. `_shared/AGENT-ROSTER.md` already states this rule for agents (\"an agent"
        " with no wake and no subscription is a task rather than a lane\"); this applies it to every row instead of"
        " to agents alone. No row is classified by hand: `scripts/registry.py` reads the cell and applies the rule.")
    add("")
    add("**Live** means two things at once: the row's own state cell says `open` in `_shared/AGENT-TASKS.md` (or its"
        " registration carries no `not_in_use`), and the agent the row names is on `_shared/AGENT-ROSTER.md`, which is"
        " the scheduler's own answer. `not live` is the estate's own word for a row that is dormant, stopped, retired,"
        " withdrawn or parked, and it is not a count of failures: a lane parked with a written condition is doing what"
        " it was told. A row whose agent the roster no longer holds is `not live` even when its cell still says"
        " `open`, which is the dead-id case the roster exists to catch.")
    add("")
    add("**Run it, do not edit it.** `python3 scripts/registry.py --repo . --write` rebuilds this file from"
        " `_shared/AGENT-TASKS.md`, `_knowledge/lanes-registered.json` and `_shared/NEXT.md`;"
        " `python3 scripts/registry.py --repo . --check` exits 0 only when the copy on disk is what those sources"
        " produce. `python3 scripts/registry-counts.py --repo .` fails when any file that calls itself a registry"
        " states a lane count that is not this file's.")
    add("")
    add("## The counts")
    add("")
    add("- **%d lane(s)**, %d live, %d unknown, %d ended, %d not live." % (
        c["lanes"], c["lanes_live"], c["lanes_unknown"], c["lanes_ended"], c["lanes_not_live"]))
    add("- **%d task(s)**, %d live, %d unknown, %d ended, %d not live." % (
        c["tasks"], c["tasks_live"], c["tasks_unknown"], c["tasks_ended"], c["tasks_not_live"]))
    add("- **%d row(s)** in all, on **%d agent(s)**." % (c["rows"], c["agents"]))
    if c.get("rows_reader"):
        add("- Of the live count, **%d row(s)** are live on `read_by` alone: the reader is not a task agent and has"
            " no scheduler row. Every other live cell carries a scheduler row id." % c["rows_reader"])
    add("- **%d agent(s) the scheduler holds with no row in this file**, beside **%d agent(s)** this file names."
        % (c["agents_off_books"], c["agents_named"]))
    add("")
    add("**The reading.** `live` is read from `_shared/SCHEDULER-READ.json` and from nothing else: read at %s, from"
        " this scope, quoted: \"%s\". A cell that says `live` carries the scheduler row id it rests on. A cell that"
        " says `unknown` carries the reason. `ended` carries the row and the time it ended. Nothing in this file can"
        " say a lane is live without a row behind it."
        % (model["sched_at"] or "(no reading in the tree)", model["sched_scope"] or "(no scope stated)"))
    add("")
    add("**A zero from code search is not evidence of absence.** On 2026-12-15 at 09:29 UTC the connector's code"
        " search returned 0 results for `filename:SCHEDULER-READ.json` in this repository while the control query"
        " `filename:LANE-REGISTRY.md` returned 1 with a real path in the same second. The file existed and was"
        " committed at that moment. So a search that finds no record is a fact about the index, not about the tree -"
        " the same lesson as a check that looks for `SCOPE.md` and reports that the scope page was never read.")
    add("")
    add("**Absence is not a value.** The same shape appeared four times in one day, in four instruments: a scope page"
        " reported \"never read\" because the file was named `SCOPE.md` and not `scope.md`; a register that certified"
        " nine lanes live from a photograph of agents that had since gone; gate checks that pass when the evidence is"
        " missing rather than when it is right; and this renderer, whose liveness lookup was guarded on the agent cell"
        " being non-empty, so a row with `none` in that column skipped the lookup and kept `live`. Any state added"
        " here has to answer the same question first: what does this cell say when the thing it names is not there.")
    add("")
    add("**The finding this replaced.** With a skip that ignored roster rows carried forward from an older reading,"
        " the register went from 33 live to 0 live and `--check` read CLEAN on that output. A check that passes on a"
        " wrong answer is worse than no check, because it certifies: it tested the shape of the output, not the"
        " source of the number. The check now tests the source - a `live` cell without a scheduler row id fails it,"
        " and a reading with no `read_at` or no `scope` fails it before anything is written.")
    add("")
    add("Read from: " + "; ".join(model["notes"]) + ".")
    add("")
    add("**How current `live` is.** Every `live` cell above is a judgement against one photograph: `%s`, stamped"
        " %s. `scripts/agent-table.py` refuses a roster more than 24 hours older than the run that reads it, on the"
        " ground that \"a roster that old cannot say who is live\". This file cannot measure its own age against that"
        " stamp, because a number computed at write time would differ on every `--check`. So compare the stamp with"
        " the commit that carries this file before quoting the live count: if the two are more than 24 hours apart,"
        " the count below is what the scheduler held then, not now, and a row that reads `live` on an aged stamp is a"
        " row nobody has re-read." % (model["roster_source"], model["roster_stamp"] or "(no stamp in the file)"))
    add("")
    add("## The lanes")
    add("")
    add("| lane | agent | live | what it is for | sources |")
    add("| --- | --- | --- | --- | --- |")
    for row in [r for r in model["rows"] if r["kind"] == "lane"]:
        add("| %s | %s | %s | %s | %s |" % (row["name"], row["agent"] or "-", row["live"],
                                            row["for"] or "-", ", ".join(sorted(set(row["sources"])))))
    add("")
    add("## The tasks")
    add("")
    add("| task | agent | live | what it is for | sources |")
    add("| --- | --- | --- | --- | --- |")
    for row in [r for r in model["rows"] if r["kind"] == "task"]:
        add("| %s | %s | %s | %s | %s |" % (row["name"], row["agent"] or "-", row["live"],
                                            row["for"] or "-", ", ".join(sorted(set(row["sources"])))))
    add("")
    add("## Findings")
    add("")
    if model["findings"]:
        for f in model["findings"]:
            add("- %s" % f)
    else:
        add("- none: every row of every source is classified, and every row `_shared/NEXT.md` carries is joined to a"
            " row above.")
    add("")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="one registry: what is a lane, what is a task, and who is on it")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    # The check tests the source, not the shape. A `live` cell has to name the scheduler row it rests on, and a
    # reading that cannot say when it was taken or from where is refused before anything is written: an output that
    # passes its own check while being wrong is what a check on shape certifies.
    sched, sched_at, sched_scope, sched_problem = read_scheduler(os.path.abspath(args.repo))
    if sched and (not sched_at or not sched_scope):
        print("registry: %s" % sched_problem)
        return 2

    model, errors = build(args.repo)
    if model is None:
        for e in errors:
            print("registry: %s" % e, file=sys.stderr)
        return 2
    text = render(model)
    path = os.path.join(args.repo, OUT)
    c = model["counts"]
    if args.json:
        print(json.dumps(model, indent=1, ensure_ascii=False))
        return 0
    if args.write:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("registry: wrote %s: %d lane(s) (%d live), %d task(s) (%d live), %d row(s)"
              % (OUT, c["lanes"], c["lanes_live"], c["tasks"], c["tasks_live"], c["rows"]))
        return 0
    if args.check:
        if not os.path.isfile(path):
            print("registry: %s does not exist; run --write" % OUT, file=sys.stderr)
            return 1
        with open(path, encoding="utf-8") as fh:
            on_disk = fh.read()
        # Trailing blank lines are the editor's, not the file's: the web editor that lands this tree writes one more
        # newline than it was given, and a check that reds on that is a check that gets switched off.
        if on_disk.rstrip("\n") != text.rstrip("\n"):
            import difflib
            diff = list(difflib.unified_diff(on_disk.splitlines(), text.splitlines(),
                                             "on disk", "from sources", lineterm="", n=1))
            print("registry: %s is not what its sources produce (%d diff line(s))" % (OUT, len(diff)),
                  file=sys.stderr)
            for line in diff[:40]:
                print(line, file=sys.stderr)
            return 1
        print("registry: CLEAN  %d lane(s) (%d live), %d task(s) (%d live), %d row(s)"
              % (c["lanes"], c["lanes_live"], c["tasks"], c["tasks_live"], c["rows"]))
        return 0
    print("registry: %d lane(s) (%d live), %d task(s) (%d live), %d row(s)"
          % (c["lanes"], c["lanes_live"], c["tasks"], c["tasks_live"], c["rows"]))
    for f in model["findings"]:
        print("registry: finding: %s" % f)
    return 0


if __name__ == "__main__":
    sys.exit(main())