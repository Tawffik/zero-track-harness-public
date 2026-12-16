#!/usr/bin/env python3
"""lanes - one registry of every project, its lanes, and the agents and wakes carrying them.

The estate had five records that nothing joined: an index of projects (`programmes/_INDEX.md`), a lane
registry (`_knowledge/LANES.md`), a task table (`_shared/AGENT-TASKS.md`), the live task agents, and the
wakes those agents carry. A lane could be named in one file, carried by an agent that no longer existed,
attached to a todo nobody read, with a wake that fired into an empty chair. That gap is why a project
could look live and have nothing running on it.

This script joins them and writes the answer. It does not read a lane's state from prose: the state of
every row is computed from the live task list, the todo list and the wake list, and from the programme's
own record (`programmes/<slug>/LEDGER.json`, then `STATE.md`).

    python3 scripts/lanes.py --repo . --live --write     # read the scheduler, regenerate _knowledge/LANES.md
    python3 scripts/lanes.py --repo . --live             # print it instead of writing it
    python3 scripts/lanes.py --repo . --check            # exit 1 when the committed file is not what the
                                                         # sources say (the gate form)
    python3 scripts/lanes.py --repo . --strict           # exit 1 on a lane with a live agent and no wake, or
                                                         # an agent running with no lane

**Where the live state comes from.** `--live` runs the tools CLI itself (`tools tasks list --with-cost
--json`, `tools tasks get --agent-id <id> --json` for the wake ids, `tools todos list --json`,
`tools wake_schedule list --json`). Where the CLI is not reachable, pass the same commands' output as
`--tasks-json`, `--todos-json` and `--wakes-json`; that is the route for any environment without the CLI.

**`--live` refuses rather than guessing.** If the CLI is unreachable and no snapshot file was given for one
of those three lists, the script prints which reading failed and the commands that produce it, and exits 2
without writing anything. The reason is a defect that cost a night: the CLI was not on PATH, every read
came back empty, every lane was written as `finished (its agent is not in the live task list)`, and the
script still printed a success line. A reading that cannot be taken is not a reading of nothing. A snapshot is dated in the file it is printed in, because a reading that cannot say when
it was taken cannot say who is live.

**The two rules it enforces, and why they are rules.**

1. *A lane with a live agent and no wake is `no wake`.* An agent that stops after one cell because nothing
   re-arms it is the failure that cost a night: the work was staffed, the lane read staffed, and no clock
   ever came back to it. It is a state, and it is printed in the summary at the top.
2. *A project with an agent running on it and no lane in the registry is `unregistered`.* Work that happens
   off the books is work nobody can find, measure or hand over. The row names the agent and what it is
   doing, so the registry can be corrected rather than the agent quietly stopped.

**The states, exactly one per lane row.**

- `running` - a live agent carries it, it has a wake or a subscription, and it has an open todo it is working
  toward. Something will re-arm it and something is owed.
- `idle` - a live agent carries it and it has a wake, but no open todo: the wake will fire with nothing
  recorded to do. Alive, re-armed, and not pointed at anything.
- `no wake` - a live agent carries it, and there is no wake schedule and no subscription. Rule 1.
- `finished` - the row names an agent the scheduler no longer holds, so the lane is not running; the row
  names when it last ran.
- `no agent` - the row names no agent at all.

A project row with no lane at all carries `no lane`: the index has the project and the registry has nobody on
it. That is the finding, not a gap to hide.

**Why `unknown` is printed rather than a number.** A cell that was never recorded and a cell that was
recorded as clean look the same if both are written as `0`. Every cell this script cannot read says
`unknown` and the reason it could not be read.

Exit codes: 0 read and rendered; 1 `--check` found the file out of date, or `--strict` found a `no wake`
lane or an unregistered agent; 2 an input the file is built from could not be read.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

INDEX = os.path.join("programmes", "_INDEX.md")
REGISTRY = os.path.join("_knowledge", "LANES.md")
TASK_TABLE = os.path.join("_shared", "AGENT-TASKS.md")
ROSTER = os.path.join("_shared", "AGENT-ROSTER.md")
OUT = os.path.join("_knowledge", "LANES.md")

AGENT_ID = re.compile(r"agent-[0-9A-Z]{26}")
BACKTICK = re.compile(r"`([^`]+)`")
PROG_PATH = re.compile(r"programmes/([A-Za-z0-9._-]+)/")
TARGET_PATH = re.compile(r"_knowledge/targets/([A-Za-z0-9._-]+)/")
TODO_ID = re.compile(r"todo-[0-9A-Z]{26}")
HOSTNAME = re.compile(r"^(?:\*\.)?(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$", re.I)
ROSTER_STAMP = re.compile(r"read from the task scheduler at\s+(\d{4}-\d{2}-\d{2}T[0-9:+\-Z]+)", re.I)

# A cell whose status is one of these has an answer. Anything else is still open, and the row says so
# rather than counting it as measured.
TERMINAL = {"tested_negative", "dead", "filed", "verified", "confirmed", "resolved", "closed",
            "duplicate", "informative", "accepted", "rejected"}
SECOND_LEVEL = {"co.uk", "org.uk", "ac.uk", "com.au", "co.nz", "co.jp", "com.br", "com.eg", "co.za",
                "com.tr", "co.in", "com.sg", "com.mx"}

ESTATE = "estate"


# --------------------------------------------------------------------------------------------------
# markdown tables, read the way the estate writes them
# --------------------------------------------------------------------------------------------------

def tables(text):
    """Every pipe table in a document, as (header, [row dicts], heading above it).

    A cell in this estate is long enough to be wrapped by hand, and a wrapped row used to end the table it
    sat in: the registry's own table read as three rows out of twenty-four because one `Owns` cell ran onto
    a second line. A line that is not a pipe line, is not a heading, and is followed by a pipe line before
    the next blank line is therefore read as the rest of the row above it, not as the end of the table.
    """
    lines = text.splitlines()
    out, block, heading, last_heading = [], [], None, ""
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("#"):
            last_heading = stripped.lstrip("#").strip()
        if stripped.startswith("|"):
            if not block:
                heading = last_heading
            block.append(stripped)
            continue
        if block and stripped and not stripped.startswith("#"):
            # A wrapped row: keep going while a pipe line follows before a blank line.
            j = i
            while j < len(lines) and lines[j].strip() and not lines[j].strip().startswith("|") \
                    and not lines[j].strip().startswith("#"):
                j += 1
            if j < len(lines) and lines[j].strip().startswith("|"):
                block[-1] = block[-1] + " " + stripped
                continue
        if block:
            out.append(_table(block, heading))
            block = []
    if block:
        out.append(_table(block, heading))
    return [t for t in out if t]


def _table(block, heading):
    if len(block) < 2:
        return None
    header = [c.strip() for c in block[0].strip().strip("|").split("|")]
    rows = []
    for line in block[1:]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        rows.append(dict(zip(header, cells)))
    return {"header": header, "rows": rows, "heading": heading or ""}


def first_backtick(text):
    m = BACKTICK.search(text or "")
    return m.group(1).strip() if m else ""


def clean(text, limit=None):
    """A cell as one line: pipes and newlines out, markdown emphasis off, length capped."""
    s = re.sub(r"\s+", " ", (text or "")).strip()
    s = s.replace("|", "/")
    s = s.replace("**", "").replace("`", "")
    if limit and len(s) > limit:
        s = s[: limit - 1].rstrip() + "…"
    return s


def parse_iso(stamp):
    if not stamp:
        return None
    try:
        dt = datetime.fromisoformat(str(stamp).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def hhmm(dt):
    return dt.strftime("%Y-%m-%d %H:%M") if dt else ""


# --------------------------------------------------------------------------------------------------
# the index: which projects exist
# --------------------------------------------------------------------------------------------------

def read_index(repo):
    """The projects, from `programmes/_INDEX.md` section 3, and the platform each one targets.

    Section 3 is the index's own list of the things a lane can be pointed at. Sections 4 to 9 hold the
    findings, the plans, the tools and the content workstreams: they are records of work, not targets a
    lane is opened on, so they are not projects here. A project with no lane is still a project, and it
    still gets a row - an empty row with a reason is the answer, not a gap.
    """
    path = os.path.join(repo, INDEX)
    if not os.path.isfile(path):
        sys.stderr.write("lanes: %s is not in the tree, so there are no projects to join lanes to\n" % INDEX)
        raise SystemExit(2)
    text = open(path, encoding="utf-8", errors="replace").read()
    section = None
    for t in tables(text):
        if re.match(r"^3\.\s*Programmes", t["heading"] or ""):
            section = t
            break
    if section is None:
        sys.stderr.write("lanes: %s carries no table under `## 3. Programmes`, so the project list cannot be "
                         "read\n" % INDEX)
        raise SystemExit(2)
    projects = {}
    for row in section["rows"]:
        entry = row.get("Entry", "")
        slug = first_backtick(entry)
        if not slug:
            continue
        platform = ""
        m = re.search(r"\(([^)]+)\)", entry)
        if m:
            platform = m.group(1).strip()
        projects[slug] = {
            "key": slug,
            "name": slug,
            "programme": platform or "not named in the index",
            "state": (row.get("State") or "").strip(),
            "move": (row.get("Move") or "").strip(),
            "next": clean(row.get("Next action"), 150),
            "why": clean(row.get("Blocked on / why it stopped"), 150),
        }
    if not projects:
        sys.stderr.write("lanes: %s section 3 names no project\n" % INDEX)
        raise SystemExit(2)
    return projects


# --------------------------------------------------------------------------------------------------
# the previous registry and the task table: which lanes exist, and who was bound to them
# --------------------------------------------------------------------------------------------------

CARRY = "## Carried from the previous registry (not generated)"


def read_registry(repo):
    """The previous `_knowledge/LANES.md`: its lane rows, the files each lane owns, and its prose.

    Two shapes are read, because after the first run this file is the generated one. The hand-written registry
    is a table of `Lane | Agent | Owns (files) | ...`; the generated file is a lane table plus a
    `What each lane owns` table. Reading only the first shape made the second run assign every lane to the
    estate - the registry it had just written carried no `Owns (files)` column to read - so the generator has
    to be able to read its own output, and running it twice has to produce the same file.

    The prose is not regenerated. The one-writer-per-file rule, the push lane, the lease rule and the patch
    form are rules other lanes answer to, and a generator that dropped them because they are not a table
    would have deleted the estate's rules. They are carried into the generated file under a heading that
    says they are carried, and a second run re-carries that block rather than nesting it inside itself.
    """
    path = os.path.join(repo, REGISTRY)
    if not os.path.isfile(path):
        return [], [], ""
    text = open(path, encoding="utf-8", errors="replace").read()

    hand, generated, owns_rows = None, None, []
    for t in tables(text):
        header = [h.lower() for h in t["header"]]
        if "lane" in header and any(h.startswith("owns") for h in header) and "project" not in header:
            hand = hand or t
        elif header[:1] == ["lane"] and "project" in header and any(h.startswith("owns") for h in header):
            owns_rows.extend(t["rows"])
        elif header[:1] == ["project"] and "lane" in header:
            generated = generated or t

    # The hand registry has lane rows appended at the end of the file, after the last prose section and
    # with no header of their own, so a table reader does not see them. They are still lane rows and a
    # reader of the file still reads them as lanes, so they are picked up by their shape: the registry's
    # column count, an agent id or `none` in the agent column, and a lane name rather than a file path.
    if hand is not None:
        names = {lane_key(clean(r.get("Lane"), 80)) for r in hand["rows"]}
        for line in text.splitlines():
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) != len(hand["header"]) or not cells[0] or cells[0].startswith("`"):
                continue
            if not (AGENT_ID.search(cells[1] or "") or (cells[1] or "").lower() == "none"):
                continue
            if lane_key(cells[0]) in names:
                continue
            hand["rows"].append(dict(zip(hand["header"], cells)))
            names.add(lane_key(cells[0]))

    prose = ""
    if CARRY in text:
        rest = text.split(CARRY, 1)[1].lstrip("\n")
        prose = rest.split("\n\n", 1)[1].strip() if "\n\n" in rest else ""
    elif hand is not None:
        keep, skipping = [], False
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("|"):
                if not skipping:
                    header = [c.strip().lower() for c in stripped.strip("|").split("|")]
                    if "lane" in header and any(h.startswith("owns") for h in header) and "project" not in header:
                        skipping = True
                continue
            skipping = False
            if stripped.startswith("# ") and not keep:
                continue
            keep.append(line)
        prose = "\n".join(keep).strip()
    else:
        prose = text.strip()

    if hand is not None:
        return hand["rows"], owns_rows, prose

    # The generated shape: lane rows carry the agent, the owns table carries the files.
    owns_by_lane = {}
    for row in owns_rows:
        name = clean(row.get("lane"), 80)
        if name:
            owns_by_lane[lane_key(name)] = row.get("owns (files)") or ""
    rows = []
    for row in (generated["rows"] if generated else []):
        name = clean(row.get("lane"), 80)
        if not name or name in ("(no lane)",):
            continue
        m = AGENT_ID.search(row.get("agent") or "")
        rows.append({"Lane": name, "Agent": m.group(0) if m else "none",
                     "Owns (files)": owns_by_lane.get(lane_key(name), ""),
                     "Project": clean(row.get("project"), 40),
                     "Surface": clean(row.get("surface (host or host family)"), 200)})
    return rows, owns_rows, prose


REG_FILE = "_knowledge/lanes-registered.json"


def read_registered(repo):
    """The lanes this estate has registered, as data: lane, project, agent, surface.

    A row inside a generated file cannot be the only record of a lane, because the file is rebuilt from
    whatever base the estate holds and that base may not carry the row. This file is the registration;
    the generator fills every other cell of these rows from the live estate, and never invents a lane.
    """
    path = os.path.join(repo, REG_FILE)
    if not os.path.isfile(path):
        return []
    try:
        data = json.load(open(path, encoding="utf-8"))
    except ValueError:
        return []
    out = []
    for item in (data.get("lanes") or []) if isinstance(data, dict) else []:
        if not isinstance(item, dict):
            continue
        name = clean(item.get("lane"), 80)
        if not name:
            continue
        m = AGENT_ID.search(str(item.get("agent") or ""))
        ni = item.get("not_in_use")
        out.append({"lane": name, "project": clean(item.get("project"), 40) or None,
                    "agent": m.group(0) if m else None,
                    "surface": clean(item.get("surface"), 200) or None,
                    "not_in_use": ni if isinstance(ni, dict) else None,
                    # When the lane was opened. R8 needs this to catch the act rather than the state: a lane opened
                    # while another programme sat idle with a missing artefact is the shape the rule names, and it
                    # cannot be seen without a date per lane. None means "not recorded", which is a fact to report and
                    # not a date to invent.
                    "created_at": clean(item.get("created_at"), 40) or None,
                    "why": clean(item.get("why"), 300) or None})
    return out


def read_task_table(repo):
    """`_shared/AGENT-TASKS.md`: the lane bindings, with the agent each lane is bound to."""
    path = os.path.join(repo, TASK_TABLE)
    if not os.path.isfile(path):
        return []
    text = open(path, encoding="utf-8", errors="replace").read()
    for t in tables(text):
        header = [h.lower() for h in t["header"]]
        if header[:2] == ["id", "lane"]:
            return t["rows"]
    return []


def read_roster(repo):
    """Who the scheduler held when the roster was written, and when that was.

    The task list is live; the roster is the dated fallback. It is read for one reason the live list cannot
    answer: an agent id that is not a task agent (main, whose lane is the channel he writes on) is still a
    live agent, and a row naming it is not a row that has finished.
    """
    path = os.path.join(repo, ROSTER)
    if not os.path.isfile(path):
        return {}, None
    text = open(path, encoding="utf-8", errors="replace").read()
    m = ROSTER_STAMP.search(text)
    stamp = m.group(1) if m else None
    agents = {}
    for t in tables(text):
        header = [h.lower() for h in t["header"]]
        if header[:1] != ["agent"]:
            continue
        for row in t["rows"]:
            aid = (row.get("agent") or "").strip("` ")
            if not AGENT_ID.fullmatch(aid):
                continue
            agents[aid] = {
                "name": clean(row.get("name"), 60),
                "keeps": clean(row.get("what keeps it alive"), 200),
                "platform": (row.get("platform") or "").strip().lower().startswith("yes"),
            }
    return agents, stamp


# --------------------------------------------------------------------------------------------------
# the live estate: agents, their wakes, and the todos they are working toward
# --------------------------------------------------------------------------------------------------

class Refused(Exception):
    """A reading that could not be taken. Raised instead of writing a confident default."""


def tools_json(argv):
    """One tools CLI call as JSON, or None when the CLI is not there or the call failed."""
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.SubprocessError):
        return None
    if p.returncode != 0 or not p.stdout.strip():
        return None
    try:
        return json.loads(p.stdout)
    except ValueError:
        return None


def read_live(args, repo):
    """The live estate: agents and their wakes, the todos, and where each reading came from."""
    tasks, todos, wakes, notes = [], {}, [], []
    stamp = None

    refused = []

    def load(flag_path, live_argv, label, required=True, hint="--live or --tasks-json"):
        if flag_path:
            try:
                return json.load(open(flag_path, encoding="utf-8")), "%s from a snapshot file" % label
            except (OSError, ValueError) as exc:
                notes.append("%s could not be read from %s (%s)" % (label, flag_path, exc))
                refused.append("%s (%s could not be read)" % (label, flag_path))
                return None, None
        if live_argv:
            data = tools_json(live_argv)
            if data is not None:
                return data, "%s from `%s`" % (label, " ".join(live_argv[:3]))
            notes.append("%s: the tools CLI returned nothing" % label)
            refused.append("%s (`%s`)" % (label, " ".join(live_argv)))
            return None, None
        # Neither a snapshot nor the CLI. On the default path this used to return (None, None) and append
        # nothing, so `lanes.py --repo . --write` with no flags wrote a definite per-lane state from a
        # reading nobody took - the invocation that made this file assert no live agent lacked a wake.
        if required:
            notes.append("%s: no reading taken" % label)
            refused.append("%s (no reading taken: pass %s)" % (label, hint))
        return None, None

    data, how = load(args.tasks_json, ["tools", "tasks", "list", "--with-cost", "--json"] if args.live else None,
                     "the task list")
    if data:
        # A snapshot presented as a live reading is the same defect as a stale photograph, one layer in:
        # the stamp is when the reading was taken, which for a file is the file's own time.
        snapshots = [f for f in (args.tasks_json, args.todos_json, args.wakes_json) if f]
        if snapshots and not args.live:
            taken = max(os.path.getmtime(f) for f in snapshots)
            stamp = datetime.fromtimestamp(taken, timezone.utc).isoformat(timespec="seconds")
            notes.append("read from a snapshot file taken %s, not live" % stamp)
        else:
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        tasks = data.get("task_agents") or []
        notes.append(how)
    data, how = load(args.todos_json, ["tools", "todos", "list", "--json"] if args.live else None,
                     "the todo list")
    if data:
        for t in data.get("todos") or []:
            tid = t.get("id") or ""
            if tid:
                todos[tid] = {"title": clean(t.get("title"), 80), "status": (t.get("status") or "").strip(),
                              "owner": (t.get("owner") or "").strip()}
        notes.append(how)
    data, how = load(args.wakes_json, ["tools", "wake_schedule", "list", "--json"] if args.live else None,
                     "the wake list", required=False, hint="--live or --wakes-json")
    if data:
        wakes = data.get("wake_schedules") or []
        notes.append(how)
    if not wakes and tasks:
        # One reading, one file: the task list carries each agent's own wake_schedules estate-wide, and a
        # separate wake snapshot is a second photograph of the same fact that can disagree with the first.
        wakes = [w for a in tasks for w in (a.get("wake_schedules") or [])]
        notes.append("the wakes from each agent's own wake_schedules in the task list, not from a wake list")

    if refused:
        raise Refused(
            "a required read is absent, so %d of the three lists could not be read: %s.\n"
            "Writing the file from this reading would mark every lane 'finished (its agent is not in the live "
            "task list)' and print success. Nothing was written.\n"
            "Run it where the CLI is reachable, or pass a snapshot for each list: --tasks-json "
            "(`tools tasks list --with-cost --json`), --todos-json (`tools todos list --json`), --wakes-json "
            "(`tools wake_schedule list --json`)."
            % (len(refused), "; ".join(refused)))

    agents = {}
    for a in tasks:
        aid = a.get("agent_id") or ""
        if not AGENT_ID.fullmatch(aid):
            continue
        linked = []
        for entry in a.get("linked_todos") or []:
            # The task list carries each linked todo as an object; older snapshots carried the id as a
            # string. Reading only the string shape crashed on the object shape, so the live path could
            # not have run against today's payload either.
            entry = entry.get("id") if isinstance(entry, dict) else entry
            m = TODO_ID.search(entry or "")
            if m:
                linked.append(m.group(0))
        agents[aid] = {
            "id": aid,
            "name": clean(a.get("name") or a.get("task"), 60),
            "task": clean(a.get("task"), 400),
            "platform": bool(a.get("platform_owned")),
            "wakes": list(a.get("wake_schedules") or []),
            "subs": list(a.get("subscriptions") or []),
            "todos": linked,
            "last_active": a.get("last_active"),
            "expires": a.get("expires_at"),
            "live": True,
        }

    # The list carries a wake's next fire but not its id; the per-agent read carries the id. Only the id
    # is taken from it, and a failure there leaves the id blank rather than the row wrong.
    if args.live and agents:
        for aid, a in agents.items():
            if not a["wakes"] or not any(w.get("id") for w in a["wakes"]):
                if not any(w.get("next_fire_at") for w in a["wakes"]):
                    continue
                detail = tools_json(["tools", "tasks", "get", "--agent-id", aid, "--json"])
                got = ((detail or {}).get("task_agent") or {}).get("wake_schedules") or []
                if got:
                    a["wakes"] = got

    # Wakes the scheduler holds that no agent row claims: still wakes, and still this estate's.
    claimed = {(w.get("next_fire_at"), w.get("schedule_summary")) for a in agents.values() for w in a["wakes"]}
    for w in wakes:
        if (w.get("next_fire_at"), w.get("schedule_summary")) not in claimed:
            w["_unclaimed"] = True
    return agents, todos, wakes, notes, stamp


# --------------------------------------------------------------------------------------------------
# the programme's own record: the last cell and what it came back with
# --------------------------------------------------------------------------------------------------

def registrable(host):
    parts = host.lower().lstrip("*.").split(".")
    if len(parts) <= 2:
        return ".".join(parts)
    if ".".join(parts[-2:]) in SECOND_LEVEL:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


# A filename is not a host, and the fallback below reads a whole document: without this, `SCOPE.md`,
# `notes-2026-12-09.md` and `scope.json` all read as hostnames and the surface column fills with files.
FILE_EXT = {"md", "py", "json", "jsonl", "txt", "tsv", "csv", "yaml", "yml", "html", "htm", "pdf", "js",
            "sh", "png", "jpg", "jpeg", "log", "xml", "toml", "ini", "cfg", "lock", "gz", "zip", "exe",
            "tld", "example", "invalid", "local", "localhost", "test"}
FREE_MAIL = {"gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "proton.me", "protonmail.com"}
# The programme's own platform, and the places a scope file links to, are not the surface the programme pays
# on. A surface column that reads `*.bugcrowd.com` tells a reader the target is Bugcrowd.
PLATFORM = {"bugcrowd.com", "bugcrowdninja.com", "hackerone.com", "wearehackerone.com", "intigriti.com",
            "immunefi.com", "yeswehack.com", "huntr.dev", "openbugbounty.org", "synack.com",
            "hackenproof.com", "firebounty.com", "etherscan.io", "twitter.com", "x.com", "linkedin.com",
            "youtube.com", "medium.com", "discord.gg"}


def is_host(token):
    if not HOSTNAME.match(token or ""):
        return False
    host = token.lower().lstrip("*.")
    tld = host.rsplit(".", 1)[-1]
    return tld not in FILE_EXT and host not in FREE_MAIL and host not in PLATFORM


def hosts_from_text(text, covers_only=False, slug=""):
    """Hostnames a scope document names, in the column the programme keeps them in."""
    found = []
    for t in tables(text):
        col = next((h for h in t["header"] if "covers" in h.lower()), None)
        if col is None:
            continue
        for row in t["rows"]:
            for token in re.split(r"[,\s]+", row.get(col, "")):
                token = token.strip("`()[];")
                if is_host(token):
                    found.append(token)
    if found or covers_only:
        return found
    # The whole document, ranked. A scope file names its own hosts many times and links out to a
    # programme page, an etherscan contract or a colleague's mailbox once or twice; the links are not the
    # surface. A host is taken when it is named three times or more, or when it is the programme's own name.
    counts = {}
    for token in re.findall(r"\b(?:\*\.)?(?:[a-z0-9][a-z0-9-]*\.)+[a-z]{2,}\b", text):
        if is_host(token):
            key = token.lower().lstrip("*.")
            counts[key] = counts.get(key, 0) + 1
    stem = (slug or "").split("-")[0].lower()
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    for host, n in ranked:
        if n >= 3 or (len(stem) >= 4 and stem in host):
            found.append(host)
    return found[:12]


def programme_record(repo, slug):
    """(hosts, families, source) and (last cell, result, source) from the programme's own files."""
    root = os.path.join(repo, "programmes", slug)
    hosts, host_source, loose = [], None, []
    for name in ("SCOPE.md", "scope.md"):
        path = os.path.join(root, name)
        if os.path.isfile(path):
            text = open(path, encoding="utf-8", errors="replace").read()
            hosts = hosts_from_text(text, covers_only=True, slug=slug)
            if hosts:
                host_source = "programmes/%s/%s asset table" % (slug, name)
            else:
                loose = hosts_from_text(text, slug=slug)
            break
    ledger = os.path.join(root, "LEDGER.json")
    cell, result, record_source = None, None, None
    if os.path.isfile(ledger):
        try:
            data = json.load(open(ledger, encoding="utf-8"))
        except ValueError:
            data = None
        if isinstance(data, dict):
            cov = data.get("coverage") or {}
            surfaces = [s for s in (data.get("surfaces") or []) if isinstance(s, dict)]
            if not hosts:
                hosts = [a.get("name") for a in (data.get("assets") or [])
                         if isinstance(a, dict) and is_host(str(a.get("name") or ""))]
                if hosts:
                    host_source = "programmes/%s/LEDGER.json assets" % slug
            done = [s for s in surfaces if str(s.get("status", "")).lower() in TERMINAL]
            last = done[-1] if done else (surfaces[-1] if surfaces else None)
            cov_text = ""
            if cov.get("cells"):
                cov_text = "%s/%s cells terminal (%s%%)" % (
                    cov.get("terminal", "?"), cov.get("cells"), cov.get("percent_terminal", "?"))
            if last:
                cell = "%s / %s" % (clean(last.get("asset") or last.get("asset_name") or "?", 40),
                                    clean(last.get("class") or "no class", 30))
                result = "%s%s" % (clean(last.get("status") or "no status", 40),
                                   (", " + cov_text) if cov_text else "")
                record_source = clean(last.get("source") or ("programmes/%s/LEDGER.json" % slug), 80)
            elif cov_text:
                cell, result = "no cell recorded", cov_text
                record_source = "programmes/%s/LEDGER.json coverage" % slug
    if cell is None:
        state = os.path.join(root, "STATE.md")
        if os.path.isfile(state):
            text = open(state, encoding="utf-8", errors="replace").read()
            m = re.search(r"\*\*Status:\s*(.+?)\*\*", text) or re.search(r"^\s*Status:\s*(.+)$", text, re.M)
            if m:
                cell = "no LEDGER.json"
                result = clean(m.group(1), 160)
                record_source = "programmes/%s/STATE.md" % slug
    if not hosts and loose:
        hosts, host_source = loose, "programmes/%s/SCOPE.md (hosts named anywhere in it)" % slug
    families = []
    for h in hosts or []:
        fam = registrable(h)
        if fam and fam not in families:
            families.append(fam)
    return families, host_source, cell, result, record_source


# --------------------------------------------------------------------------------------------------
# joining: which project a lane or an agent belongs to
# --------------------------------------------------------------------------------------------------

def slugs_in(text):
    """The programme slugs a path cell names, in the order they appear."""
    out = []
    for regex in (PROG_PATH, TARGET_PATH):
        for m in regex.finditer(text or ""):
            slug = m.group(1)
            if slug and slug not in out:
                out.append(slug)
    return out


def project_of_paths(owns):
    """The project a lane's owned files sit in: one slug, or the estate when it spans more than one."""
    slugs = slugs_in(owns)
    if len(slugs) == 1:
        return slugs[0]
    if len(slugs) > 1:
        return ESTATE
    return ESTATE


def aliases(projects):
    """The spellings a project is named by in an agent's own name: the slug, and the ways it is written.

    An agent's name is the strongest signal there is that it is working on a project - `superdrug api authz`,
    `Swisscom target`, `Make.com authorised test`. A task paragraph is not: one lane's task names six
    programmes because it builds a ledger across all of them, and reading that paragraph as six matches is
    how a lane gets filed under a target it never touches.
    """
    out = {}
    for key in projects:
        words = {key, key.replace("-", " "), key.replace("-", ""), key.replace("-", ".")}
        for part in re.split(r"[-_.]", key):
            if len(part) >= 6:
                words.add(part)
        out[key] = words
    return out


def _hits(text, words):
    text = (text or "").lower()
    return sum(1 for w in words if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(w), text))


def project_of_agent(agent, projects, alias_map, host_map, todos=None):
    """The project an agent is running on, from its own name, its task and the hosts those name.

    Three signals, in the order a person would use them. The agent's name is the strongest (`Swisscom target`,
    `superdrug api authz`). The hosts it works are next, and they are what catches a lane named by a short
    handle: `sd savers-api` names no programme, and its task opens on `api.savers.co.uk`, which is one of the
    superdrug programme's own host families. The task text alone is the weakest, because a task that builds a
    ledger across every platform names six programmes and is working on none of them.

    A thin score is answered `estate` rather than guessed: filing a lane under a target it does not touch is
    worse than leaving it in the estate group, where it is still listed and still flagged. Where two projects
    score alike - a brand and the map of the same estate name the same hosts - the earlier one in the index
    wins, and both are the same estate anyway.
    """
    name = agent.get("name") or ""
    task = agent.get("task") or ""
    # The todos it is bound to are its own words about what it is doing, and they name the target when a
    # short agent name does not.
    for tid in agent.get("todos") or []:
        task += " " + ((todos or {}).get(tid) or {}).get("title", "")
    both = (name + " " + task).lower()
    scores = {}
    for key, words in alias_map.items():
        if key not in projects:
            continue
        score = 6 * _hits(name, words) + _hits(task, words)
        for fam in host_map.get(key, ()):
            if fam and fam in both:
                score += 2
        if score:
            scores[key] = score
    if not scores:
        return ESTATE
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], list(projects).index(kv[0])))
    best, best_score = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0
    if best_score >= 3:
        return best
    return ESTATE


def wake_text(agent, unclaimed):
    """The lane's wake: its id and next fire, or the subscription that brings it back, or none."""
    if not agent:
        return "none"
    wakes = agent.get("wakes") or []
    subs = agent.get("subs") or []
    if wakes:
        dated = [w for w in wakes if w.get("next_fire_at")]
        dated.sort(key=lambda w: str(w.get("next_fire_at")))
        w = dated[0] if dated else wakes[0]
        wid = w.get("id") or "id not in the list"
        dt = parse_iso(w.get("next_fire_at"))
        # The scheduler states a fire time in UTC while the estate's own records are local, so the zone
        # is named rather than left to be assumed: a reader comparing the two columns has to know.
        when = (hhmm(dt) + " " + dt.strftime("%Z")) if dt else ""
        extra = "" if len(wakes) < 2 else " (+%d)" % (len(wakes) - 1)
        return "%s, next %s%s" % (wid, when or "not stated", extra)
    if subs:
        return "subscription: %s" % ", ".join(clean(s.get("source"), 20) for s in subs)
    return "none"


def todo_text(agent, todos, todo_list_read, lane_name=""):
    """The open todo a lane is working toward, or why there is none.

    One agent can carry six lanes, and its linked todos are the agent's, not the lane's. The todo whose words
    match the lane's own name is therefore the one shown, and the rest are counted: a row that showed the
    same todo for six lanes would tell a reader the six are one job.
    """
    if not agent:
        return "none"
    ids = agent.get("todos") or []
    if not ids:
        return "none"
    open_ids, closed = [], []
    for tid in ids:
        row = todos.get(tid)
        if row is None:
            (open_ids if not todo_list_read else closed).append((tid, None))
            continue
        (open_ids if row["status"] == "open" else closed).append((tid, row))
    if open_ids:
        words = {w for w in re.split(r"[^a-z0-9]+", (lane_name or "").lower()) if len(w) >= 4}
        def score(item):
            title = (item[1] or {}).get("title", "").lower()
            return sum(1 for w in words if w in title)
        best = max(open_ids, key=score)
        title = (best[1] or {}).get("title") or "not in the todo list"
        more = "" if len(open_ids) < 2 else " (+%d more open)" % (len(open_ids) - 1)
        return "%s %s%s" % (best[0], title, more)
    if closed and todo_list_read:
        return "none (its linked todo is closed)"
    return "none (its linked todo is not in the list read)"


def lane_state(agent_id, agent, todos, todo_list_read, mechanism, gone=""):
    """One of running, idle, no wake, finished, no agent - and the note that explains it."""
    if mechanism == "channel":
        return "running", "reachable on every channel, so it needs no wake"
    if mechanism == "platform" and agent_id and agent is not None:
        open_now = [t for t in (agent.get("todos") or []) if (todos.get(t) or {}).get("status") == "open"]
        if not open_now:
            return "idle", "platform-owned: the platform holds its schedule, and it has no open todo"
        return "running", "platform-owned: the platform holds its schedule, so it needs no wake"
    if agent_id and agent is not None:
        if not (agent.get("wakes") or agent.get("subs")):
            return "no wake", ""
        if not todo_list_read:
            return "running", "todo list not read"
        open_now = [t for t in (agent.get("todos") or []) if (todos.get(t) or {}).get("status") == "open"]
        if not open_now:
            return "idle", "wake armed, no open todo"
        return "running", ""
    if agent_id:
        return "finished", "its agent is not in the live task list"
    if gone:
        return "no agent", gone
    return "no agent", "the registry names no agent"


def last_run(repo, owns):
    """When the files a lane owns last moved, from git. Empty when this checkout has no history to read.

    The paths are taken from the owns text whatever its markup. The hand registry backticks them and the
    generated table does not, so a reader that only understands backticks finds the files on the first run
    and loses them on the second: the row then drops the clause it just wrote, and the file stops agreeing
    with itself between one write and the next.
    """
    paths = []
    for token in re.split(r"[\s,;()\[\]]+", owns or ""):
        token = token.strip("`'\"*.,:")
        if not token or token.startswith("http") or token in paths:
            continue
        if "/" in token and ("." in token or token.endswith("/")):
            paths.append(token)
    if not paths:
        return ""
    try:
        p = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", "--"] + paths[:4],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return p.stdout.strip() if p.returncode == 0 else ""


def display_name(name):
    """The lane's name without the claim it carries: `(locked by main 2026-12-07)` is history, not a name."""
    return re.sub(r"\s*\([^)]*\)\s*$", "", name or "").strip() or (name or "")


def lane_key(name):
    """The same lane, written two ways, is one lane: `(locked by main 2026-12-07)` is a claim, not a name."""
    n = re.sub(r"\([^)]*\)", " ", name or "")
    n = re.sub(r"\s+lane\s*$", "", n.strip(), flags=re.I)
    return re.sub(r"\s+", " ", n).strip().lower()


def gone_note(text, task_state):
    """Why a lane with no live agent has none: deleted on a date, or dormant since one."""
    m = re.search(r"deleted\s+(\d{4}-\d{2}-\d{2})", text or "")
    if m:
        return "its agent was deleted %s" % m.group(1)
    m = re.search(r"dormant since\s+(\d{4}-\d{2}-\d{2})", text or "")
    if m:
        return "dormant since %s" % m.group(1)
    if (task_state or "").strip() == "dormant":
        return "dormant in the task table"
    return ""


# --------------------------------------------------------------------------------------------------
# the model
# --------------------------------------------------------------------------------------------------

def build(repo, args):
    projects = read_index(repo)
    registry_rows, owns_rows, prose = read_registry(repo)
    task_rows = read_task_table(repo)
    roster, roster_stamp = read_roster(repo)
    agents, todos, wakes, notes, live_stamp = read_live(args, repo)
    todo_list_read = bool(todos)

    # The mechanism a lane has when it has no wake of its own. One agent is reachable on every channel -
    # main, whose lane is the conversation itself - and calling that lane `no wake` would be a false alarm
    # on the one agent that is always awake. The roster says so in its own words, so it is read from there
    # rather than from an id typed into this script.
    mechanism = {}
    for aid, a in roster.items():
        if "every channel" in (a.get("keeps") or "").lower():
            mechanism[aid] = "channel"
        elif str(a.get("platform") or "").strip().lower() in ("yes", "true"):
            # The roster's own fourth column says the platform holds this agent's schedule, and
            # `_shared/AGENT-TASKS.md` says a platform agent needs no row of its own for that reason.
            # Reading it here is what stops a platform agent's lane reading `no wake` forever.
            mechanism[aid] = "platform"

    # Lanes: the union of the registry's rows and the task table's, merged on the lane's name.
    lanes = {}
    for row in registry_rows:
        name = clean(row.get("Lane"), 80)
        if not name:
            continue
        owns = row.get("Owns (files)") or next((v for k, v in row.items() if k and k.lower().startswith("owns")), "")
        lane = lanes.setdefault(lane_key(name), {"name": display_name(name), "names": [], "owns": "", "agent": None,
                                                 "agent_source": None, "agent_registry": None,
                                                 "registry": False, "task_row": None, "prose": "",
                                                 "project": None, "surface": None})
        lane["registry"] = True
        lane["names"].append(name)
        lane["owns"] = lane["owns"] or (owns or "")
        lane["project"] = lane["project"] or (clean(row.get("Project"), 40) or None)
        lane["surface"] = lane["surface"] or (clean(row.get("Surface"), 200) or None)
        lane["prose"] = lane["prose"] + " " + (owns or "")
        m = AGENT_ID.search(next((v for k, v in row.items() if k and k.lower().startswith("agent")), "") or "")
        lane["agent_registry"] = m.group(0) if m else None
    for row in task_rows:
        name = clean(row.get("lane"), 80)
        if not name:
            continue
        lane = lanes.setdefault(lane_key(name), {"name": display_name(name), "names": [], "owns": "", "agent": None,
                                                 "agent_source": None, "agent_registry": None,
                                                 "registry": False, "task_row": None, "prose": "",
                                                 "project": None, "surface": None})
        lane["names"].append(name)
        lane["task_row"] = row
        lane["prose"] = lane["prose"] + " " + (row.get("brings-back") or "") + " " + (row.get("task") or "")

    # The registration file, applied last so it wins: it is the estate's own statement of which lanes
    # exist and who carries them, and it survives a base that has never seen the row.
    for item in read_registered(repo):
        lane = lanes.setdefault(lane_key(item["lane"]), {"name": display_name(item["lane"]), "names": [],
                                                        "owns": "", "agent": None, "agent_source": None,
                                                        "agent_registry": None, "registry": False,
                                                        "task_row": None, "prose": "",
                                                        "project": None, "surface": None})
        lane["registry"] = True
        if item["lane"] not in lane["names"]:
            lane["names"].append(item["lane"])
        lane["project"] = item["project"] or lane["project"]
        lane["surface"] = item["surface"] or lane["surface"]
        lane["agent_registry"] = item["agent"]
        if item.get("not_in_use"):
            lane["not_in_use"] = item["not_in_use"]
            lane["why"] = item.get("why")

    for lane in lanes.values():
        from_task = ""
        if lane["task_row"]:
            cell = lane["task_row"].get("agent") or ""
            m = AGENT_ID.search(cell)
            from_task = m.group(0) if m else ""
        if from_task:
            lane["agent"], lane["agent_source"] = from_task, "AGENT-TASKS.md"
        elif lane["agent_registry"]:
            lane["agent"], lane["agent_source"] = lane["agent_registry"], "LANES.md"

    # Off the board: a lane that has neither an agent nor a wake AND whose registration says, in writing and
    # with a date, why. It is not deleted - the registration keeps it and the reason is printed with it - but
    # it is not a lane the estate is carrying, so counting it as a defect forever is the false alarm this
    # removes. A lane that is merely finished, or that a live agent still carries, stays on the board: the
    # point is the two findings, not tidying the table.
    off_board = []

    # Projects: every project the index names, plus the estate for lanes that own no programme.
    model = {key: {"key": key, "name": p["name"], "programme": p["programme"], "index_state": p["state"],
                   "index_move": p["move"], "next": p["next"], "why": p["why"], "lanes": []}
             for key, p in projects.items()}
    model[ESTATE] = {"key": ESTATE, "name": ESTATE, "programme": "none (estate work)",
                     "index_state": "", "index_move": "", "next": "", "why": "", "lanes": []}

    for lane in sorted(lanes.values(), key=lambda l: l["name"].lower()):
        key = project_of_paths(lane["owns"]) if lane["owns"] else (lane.get("project") or ESTATE)
        if key not in model:
            key = ESTATE
        aid = lane["agent"]
        agent = agents.get(aid) if aid else None
        task_state = (lane["task_row"] or {}).get("state")
        gone = gone_note(lane["prose"], task_state)
        state, note = lane_state(aid, agent, todos, todo_list_read, mechanism.get(aid), gone)
        if state == "no agent" and (task_state or "").strip() == "done":
            state, note = "finished", "done in the task table"
        if state in ("finished", "no agent"):
            # When it last ran: the lane's own task row first, because that is the estate's record of a run;
            # the newest commit on the files it owns second, because a file that moved is evidence of one.
            last = clean((lane["task_row"] or {}).get("last"), 40)
            ran = ""
            if last and last not in ("-", "—", "none"):
                ran = "its task row records its last run %s" % hhmm(parse_iso(last)) if parse_iso(last) \
                    else "its task row records its last run %s" % last
            elif lane["owns"]:
                stamp = last_run(repo, lane["owns"])
                if stamp:
                    ran = "its files last moved %s" % hhmm(parse_iso(stamp))
            note = (note + "; " + ran) if (note and ran) else (note or ran or "no run recorded")
        families, host_source, cell, result, record_source = programme_record(repo, key) if key != ESTATE \
            else ([], None, None, None, None)
        # The surface, in order of how directly it is known: what the lane's own task declares, then what
        # the lane was registered with, then the programme's families. A lane whose task names hosts is
        # read as those hosts, not as the whole programme.
        declared = agent_surface(agent)
        if key == ESTATE:
            surface = declared or clean(lane["owns"], 60) or "unknown (the registry names no file it owns)"
            last_cell, last_result, last_source = (
                "unknown", "estate lane: no programme record to read", "")
        else:
            surface = declared or lane.get("surface") or (host_family_text(families) if families
                                                          else "unknown (no scope or ledger hosts)")
            if cell is None:
                last_cell = "unknown"
                last_result = "no LEDGER.json and no STATE.md under programmes/%s/" % key
                last_source = ""
            else:
                own = lane_cell(repo, key, surface, (cell, result, record_source or ""))
                last_cell, last_result, last_source = own[0], own[1], own[2]
        if state in ("no agent", "no wake") and lane.get("not_in_use"):
            ni = lane["not_in_use"]
            off_board.append({"name": lane["name"], "project": key, "state": state,
                              "since": clean(str(ni.get("since") or ""), 20),
                              "reason": clean(str(ni.get("reason") or ""), 300) or (lane.get("why") or "")})
            continue
        model[key]["lanes"].append({
            "name": lane["name"], "names": lane["names"], "agent": aid,
            "agent_registry": lane.get("agent_registry"), "state": state, "note": note,
            "surface": surface, "host_source": host_source,
            "todo": todo_text(agent, todos, todo_list_read, lane["name"]),
            "wake": wake_text(agent, wakes),
            "last_cell": last_cell, "last_result": last_result, "last_source": last_source,
            "registry": lane["registry"], "task_row": bool(lane["task_row"]),
            "owns": lane["owns"],
        })

    # Unregistered: a live agent no lane names, running on a project the registry does not carry it under.
    named = {l["agent"] for l in lanes.values() if l["agent"]}
    alias_map = aliases(projects)
    host_map = {}
    for key in projects:
        families, _, _, _, _ = programme_record(repo, key)
        host_map[key] = families
    unregistered = []
    for aid, a in sorted(agents.items()):
        if aid in named or a.get("platform"):
            continue
        key = project_of_agent(a, projects, alias_map, host_map, todos)
        unregistered.append({
            "agent": aid, "project": key, "name": a["name"],
            "doing": clean(a.get("task"), 140),
            "wake": wake_text(a, wakes),
            "todo": todo_text(a, todos, todo_list_read),
            "last_active": a.get("last_active"),
        })
        model[key]["unregistered"] = model[key].get("unregistered", 0) + 1

    one_source = [l for l in lanes.values() if bool(l["registry"]) != bool(l["task_row"])]
    off_board.sort(key=lambda l: l["name"].lower())
    return {"repo": repo, "projects": model, "unregistered": unregistered, "one_source": one_source,
            "off_board": off_board,
            "prose": prose, "notes": notes, "roster_stamp": roster_stamp, "live_stamp": live_stamp,
            "agents": agents, "todos": todos, "wakes": wakes, "todo_list_read": todo_list_read}


def host_family_text(families, limit=3):
    if not families:
        return "unknown (no host named in the programme's own files)"
    shown = ["*.%s" % f for f in families[:limit]]
    extra = "" if len(families) <= limit else " (+%d more)" % (len(families) - limit)
    return ", ".join(shown) + extra


# --------------------------------------------------------------------------------------------------
# rendering
# --------------------------------------------------------------------------------------------------

def render(model, args):
    projects = model["projects"]
    order = [k for k in projects if k != ESTATE] + [ESTATE]
    lanes = [(k, l) for k in order for l in projects[k]["lanes"]]
    by_state = {}
    for _, l in lanes:
        by_state[l["state"]] = by_state.get(l["state"], 0) + 1
    no_wake = [(k, l) for k, l in lanes if l["state"] == "no wake"]
    off_board = model.get("off_board") or []
    with_lane = [k for k in order if projects[k]["lanes"]]
    without_lane = [k for k in order if not projects[k]["lanes"]]

    stamp = model["live_stamp"] or "no live reading"
    lines = []
    add = lines.append
    add("# LANES.md - every project, its lanes, and the agents and wakes carrying them")
    add("")
    add("**Entry point.** `AGENTS.md` is the file this one sends you to; `_shared/START-HERE.md` carries the read order.")
    add("")
    add("**Generated, not written, with one part written: the lane rows.** `scripts/lanes.py` builds this "
        "file from the estate's own sources: `programmes/_INDEX.md` for the projects, "
        "`_shared/AGENT-TASKS.md` for the lane bindings, `_shared/AGENT-ROSTER.md` for who the scheduler "
        "holds, and the live task list, todo list and wake list for the state of every row. A row's lane "
        "name, project and agent are the registration, and `_knowledge/lanes-registered.json` carries it, "
        "so a lane keeps its row even when the file is rebuilt from a base that never saw it; every other "
        "cell in the row is read from the estate on each run. Register a lane there, and change anything "
        "else here only in the source it was read from, because the next run overwrites it.")
    add("")
    add("**Run it, do not edit it.** `python3 scripts/lanes.py --repo . --live --write` rebuilds this file from the "
        "sources named above, and `python3 scripts/lanes.py --repo . --check` exits 0 only when the copy on disk is "
        "what those sources produce. No gate and no workflow runs either one: a person runs them when a lane is "
        "registered or when a row's state looks wrong, which is why the harness map records this script as run by "
        "hand under this document rather than as wired.")
    add("")
    add("**Readings behind this copy.** task list %s; roster %s; %d todo(s) read."
        % (stamp, model["roster_stamp"] or "not read", len(model["todos"])))
    if model["notes"]:
        add("")
        add("Sources: %s." % "; ".join(clean(n, 120) for n in model["notes"]))
    add("")
    add("## Where the count is, and the findings")
    add("")
    add("- **The count is not in this file.** How many lanes there are, how many are live and who is on each one is "
        "`_shared/LANE-REGISTRY.md`, and it is the only file that answers it. This file is the per-project map: which "
        "lane sits under which project, what surface it covers, and what state its own row records. Two files with a "
        "total is how the estate came to have two answers.")
    add("- Off the board, each with the written reason it has neither an agent nor a wake: %s."
        % ("; ".join(l["name"] for l in off_board) if off_board else "none"))
    if no_wake:
        add("- A live agent and no wake - rule 1, the agent that stops after one cell because nothing re-arms it: %s."
            % "; ".join("%s (%s)" % (l["name"], l["agent"]) for _, l in no_wake))
    else:
        add("- No lane with a live agent and no wake.")
    if model["unregistered"]:
        hot = sorted({u["project"] for u in model["unregistered"]} - {ESTATE})
        loose = [u for u in model["unregistered"] if u["project"] == ESTATE]
        line = ("- An agent running on a project with no lane in the registry - rule 2, work off the books: %s."
                % (", ".join(hot) if hot else "none"))
        if loose:
            line += (" The %d agent(s) in the estate group with no lane: %s."
                     % (len(loose), "; ".join("%s (%s)" % (u["name"], u["agent"]) for u in loose)))
        add(line)
    else:
        add("- **0 agents running without a registered lane.**")
    add("")
    add("## One line per project")
    add("")
    add("| project | programme | lanes | running | idle | finished | no agent | no wake | unregistered |")
    add("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for k in order:
        p = projects[k]
        ls = p["lanes"]
        count = {s: sum(1 for l in ls if l["state"] == s) for s in
                 ("running", "idle", "finished", "no agent", "no wake")}
        add("| %s | %s | %d | %d | %d | %d | %d | %d | %d |" % (
            k, clean(p["programme"], 40), len(ls), count["running"], count["idle"], count["finished"],
            count["no agent"], count["no wake"], p.get("unregistered", 0)))
    add("")
    add("## The lanes, one row per lane, grouped under its project")
    add("")
    add("| project | programme | lane | surface (host or host family) | agent | todo | wake | state | last recorded cell and result |")
    add("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for k in order:
        p = projects[k]
        if not p["lanes"]:
            extra = ""
            if p.get("unregistered"):
                extra = "; %d agent(s) running on it unregistered" % p["unregistered"]
            why = p["why"] if p["why"] not in ("", "-", "—") else p["next"]
            why = why if why not in ("-", "—") else ""
            _, _, cell, result, _ = programme_record(model["repo"], k)
            if cell:
                record = "%s: %s" % (cell, result)
            else:
                record = "unknown: %s" % result
            add("| %s | %s | (no lane) | %s | none | none | none | no lane | %s; index: %s%s%s |" % (
                k, clean(p["programme"], 40), surface_for_project(model, k), clean(record, 110),
                p["index_state"] or "no state", ("; " + clean(why, 100)) if why else "", extra))
            continue
        for l in p["lanes"]:
            agent_cell = l["agent"] or "none"
            if l["agent"] and l["agent_registry"] and l["agent_registry"] != l["agent"]:
                agent_cell += " (LANES.md said %s)" % l["agent_registry"]
            cell = "%s: %s" % (l["last_cell"], l["last_result"]) if l["last_result"] else l["last_cell"]
            state_cell = l["state"] + (" (%s)" % clean(l["note"], 90) if l["note"] else "")
            add("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                k, clean(p["programme"], 40), clean(l["name"], 60), clean(l["surface"], 78),
                agent_cell, clean(l["todo"], 70), clean(l["wake"], 60), state_cell, clean(cell, 150)))
    add("")
    if model["unregistered"]:
        add("## Unregistered work - an agent running with no lane in the registry")
        add("")
        add("| project | agent | name | what it is doing | wake | todo |")
        add("| --- | --- | --- | --- | --- | --- |")
        for u in model["unregistered"]:
            add("| %s | %s | %s | %s | %s | %s |" % (
                u["project"], u["agent"], clean(u["name"], 50), clean(u["doing"], 120),
                clean(u["wake"], 50), clean(u["todo"], 60)))
        add("")
    if model["one_source"]:
        add("## Lanes only one of the two records carries")
        add("")
        add("| lane | in LANES.md | in AGENT-TASKS.md | agent |")
        add("| --- | --- | --- | --- |")
        for l in sorted(model["one_source"], key=lambda x: x["name"]):
            add("| %s | %s | %s | %s |" % (clean(l["name"], 60), "yes" if l["registry"] else "no",
                                           "yes" if l["task_row"] else "no", l["agent"] or "none"))
        add("")
        add("A lane in one record and not the other is a lane that half the estate can see. It is joined "
            "here so it cannot be lost, and the two records still need to agree on it.")
        add("")
    if off_board:
        add("## Off the board - taken off with the reason, not deleted")
        add("")
        add("A lane here is registered in `_knowledge/lanes-registered.json` with `not_in_use`: a date and the fact "
            "that leaves it with neither an agent nor a wake. It is not carried by the estate, so it is not counted "
            "as a lane, and it is not deleted, because a lane that disappears without a record is the failure this "
            "file exists to stop.")
        add("")
        add("| lane | project | since | why it has neither an agent nor a wake |")
        add("| --- | --- | --- | --- |")
        for l in off_board:
            add("| %s | %s | %s | %s |" % (l["name"], l["project"], l["since"] or "-", l["reason"] or "-"))
        add("")
    add("## What each lane owns")
    add("")
    add("Ownership is per file, not per directory: the rule and its two collisions are carried at the foot "
        "of this file. This table is the same record, generated, so a file cannot be owned by a lane that no "
        "longer exists without the row saying so.")
    add("")
    add("| lane | project | owns (files) |")
    add("| --- | --- | --- |")
    for k in order:
        for l in projects[k]["lanes"]:
            if l.get("owns"):
                # The owns cell is kept whole: it is the estate's record of which file belongs to which
                # lane, and a truncated record is a record that has lost a file.
                add("| %s | %s | %s |" % (clean(l["name"], 50), k, clean(l["owns"])))
    add("")
    add("## How a row is read")
    add("")
    add("- **project** - the entry in `programmes/_INDEX.md` section 3, which is the index's own list of "
        "targets. **programme** - the platform that entry names in brackets.")
    add("- **surface** - the host families the programme's own record names: the `Covers` column of its "
        "`SCOPE.md`, then its `LEDGER.json` assets, then the hosts its scope file names repeatedly. For a "
        "lane that owns no programme, the path family it owns. A programme that names no host - an "
        "on-chain asset, a repository - says `unknown` rather than a host it does not have.")
    add("- **agent** - the agent the lane is bound to. `AGENT-TASKS.md` wins over `LANES.md` where they "
        "disagree, and the row shows what `LANES.md` said, because that is the cell that goes stale.")
    add("- **todo** - the open todo the agent is bound to, from the live todo list; `none` with the reason "
        "when there is none.")
    add("- **wake** - the agent's own wake schedule or subscription: its id and next fire, or `none`.")
    add("- **state** - `running` (live agent, a wake, an open todo), `idle` (live agent, a wake, no open "
        "todo: it will wake with nothing recorded to do), `no wake` (live agent, nothing re-arms it - rule "
        "1), `finished` (the row names an agent the scheduler no longer holds), `no agent` (the row names "
        "no live agent, and the note says whether one was deleted or the lane is dormant, and when it last "
        "ran), `no lane` (the project is in the index and no lane carries it).")
    add("- **last recorded cell and result** - read from the programme's own record, `LEDGER.json` first "
        "and `STATE.md` after it. `unknown` is printed with the reason when neither exists, because a cell "
        "nobody measured and a cell measured clean must not look the same.")
    add("")
    if model["prose"]:
        add("---")
        add("")
        add("## Carried from the previous registry (not generated)")
        add("")
        add("The rules below are not this script's output and are not regenerated: they are the estate's "
            "ownership, push and lease rules, carried forward from the previous `_knowledge/LANES.md` so a "
            "generated table does not delete a rule other lanes answer to. They belong in "
            "`_knowledge/CONTRACT.md` section 3; until they move, this file carries them. Where the text "
            "below says `below` or `this table`, the table it means is the generated one above: the lane "
            "rows it was written beside are the rows in `## The lanes`.")
        add("")
        add(model["prose"])
    return "\n".join(lines).rstrip() + "\n"


SURFACE_DECL = re.compile(r"(?:YOUR SURFACE|Your surface and do not leave it|your surface)\s*:?\s*", re.I)


def agent_surface(agent):
    """The surface a lane's own task declares for it, in the lane's own words.

    A lane that names its hosts is read as those hosts. A lane whose surface is a class family rather than
    a host - the money objects, the content and search classes - has no hostname to read, so its own
    sentence stands, cut at the first clause that qualifies it. Nothing here is inferred: a task that
    declares no surface returns None and the lane falls back to the programme's families.
    """
    task = (agent or {}).get("task") or ""
    m = SURFACE_DECL.search(task)
    if not m:
        return None
    rest = task[m.end():]
    rest = re.split(r"(?<=[a-z\)])\.\s+[A-Z]|\n", rest, maxsplit=1)[0]
    rest = clean(rest, 240).rstrip(" .")
    if not rest:
        return None
    hosts = []
    for token in re.split(r"[,\s]+", rest):
        token = token.strip("`'\"().;:")
        if token and is_host(token) and token not in hosts:
            hosts.append(token)
    if hosts:
        return ", ".join(hosts)
    head = re.split(r" - | \(|; ", rest, maxsplit=1)[0]
    if len(head) >= 25:
        rest = head
    rest = re.sub(r"^the ", "", rest)
    return rest


def lane_cell(repo, slug, surface_text, fallback):
    """The last cell the lane's own assets recorded, when the programme's ledger names them.

    The programme's last cell is the programme's, not the lane's: nine lanes under one programme all show
    it, which tells a reader nothing about which of them has measured. The ledger carries a surface row
    per asset and class, so a lane whose surface names hosts is matched to those assets and reports the
    last of its own. A lane whose surface is a class family rather than a host has nothing to match, and
    says so instead of borrowing a neighbour's cell.
    """
    root = os.path.join(repo, "programmes", slug)
    path = os.path.join(root, "LEDGER.json")
    if not os.path.isfile(path):
        return fallback
    try:
        data = json.load(open(path, encoding="utf-8"))
    except ValueError:
        return fallback
    surfaces = [x for x in (data.get("surfaces") or []) if isinstance(x, dict)]
    hosts = [t.strip("`'\"().;:") for t in re.split(r"[,\s]+", surface_text or "")]
    hosts = [h.lower().lstrip("*.") for h in hosts if h and is_host(h)]
    if not hosts:
        # A class-family lane has no host to match, and the programme's cell is all there is to show. Saying
        # which one it is keeps a borrowed cell from reading as the lane's own.
        return (fallback[0], (fallback[1] or "") + "; the programme's cell, this lane has no host",
                fallback[2])
    if not surfaces:
        return fallback
    matched = []
    for x in surfaces:
        name = str(x.get("asset_name") or "").strip().lower()
        if name and any(name == h or h.startswith(name + ".") for h in hosts) and name not in matched:
            matched.append(name)
    if not matched:
        return (fallback[0], (fallback[1] or "") + "; the programme's cell, nothing recorded for these hosts",
                fallback[2])
    rows = [x for x in surfaces if str(x.get("asset_name") or "").strip().lower() in matched]
    done = [x for x in rows if str(x.get("status") or "").strip().lower() in TERMINAL]
    pick = done[-1] if done else rows[-1]
    asset = clean(pick.get("asset") or pick.get("asset_name") or "?", 40)
    cell = "%s / %s" % (asset, clean(pick.get("class") or "no class", 30))
    result = clean(pick.get("status") or "no status", 40)
    if not done:
        result += " (nothing measured on this lane's own hosts)"
    return (cell, result, clean(pick.get("source") or ("programmes/%s/LEDGER.json" % slug), 80))


def surface_for_project(model, key):
    """The surface of a project with no lane: its host families when the programme's files name them."""
    cache = model.setdefault("_surfaces", {})
    if key not in cache:
        families, _, _, _, _ = programme_record(model["repo"], key)
        cache[key] = host_family_text(families) if families else "unknown (no scope or ledger hosts)"
    return cache[key]


# --------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description="Regenerate _knowledge/LANES.md from the live estate.")
    ap.add_argument("--repo", default=".", help="the estate checkout (default: .)")
    ap.add_argument("--live", action="store_true",
                    help="read the task, todo and wake lists from the tools CLI instead of snapshot files")
    ap.add_argument("--tasks-json", help="a file holding what `tools tasks list --json` returned")
    ap.add_argument("--todos-json", help="a file holding what `tools todos list --json` returned")
    ap.add_argument("--wakes-json", help="a file holding what `tools wake_schedule list --json` returned")
    ap.add_argument("--write", action="store_true", help="write _knowledge/LANES.md instead of printing it")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 when the committed file's body is not what these sources produce (the "
                         "reading timestamp is ignored, because it is a timestamp)")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 on a lane with a live agent and no wake, or an agent with no lane")
    args = ap.parse_args(argv)

    repo = args.repo
    try:
        model = build(repo, args)
    except Refused as exc:
        print("lanes: refused: %s" % exc)
        return 2
    text = render(model, args)

    out_path = os.path.join(repo, OUT)
    if args.check:
        try:
            current = open(out_path, encoding="utf-8").read()
        except OSError:
            print("lanes: %s is not in the tree, so it cannot be checked" % OUT)
            return 1
        # The reading line is a timestamp by design, so the check compares the file's body: the counts, the
        # rows and the findings. A file whose body matches the sources is current, whatever time it was read.
        marker = "## Where the count"
        if current[current.find(marker):] != text[text.find(marker):]:
            print("lanes: %s is out of date against the sources this script reads; run "
                  "`python3 scripts/lanes.py --repo . --live --write`" % OUT)
            return 1
        # The gate that would have caught a programme being measured with no lane row: an agent running on
        # a programme the index carries, under no lane in this file, is a failure even when the file is
        # otherwise current. Estate work is exempt because it belongs to no programme.
        off = [u for u in model["unregistered"] if u["project"] != ESTATE]
        if off:
            for u in off:
                print("lanes: agent %s (%s) is measuring %s, which has no lane row"
                      % (u["agent"], u["name"], u["project"]))
            return 1
        print("lanes: %s matches the sources it is generated from" % OUT)
        return 0
    if args.write:
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        lanes = sum(len(p["lanes"]) for p in model["projects"].values())
        no_wake = sum(1 for p in model["projects"].values() for l in p["lanes"] if l["state"] == "no wake")
        print("lanes: wrote %s: %d project(s), %d lane(s), %d with no wake, %d unregistered agent(s)"
              % (OUT, len(model["projects"]), lanes, no_wake, len(model["unregistered"])))
    else:
        sys.stdout.write(text)

    if args.strict:
        bad = [l for p in model["projects"].values() for l in p["lanes"] if l["state"] == "no wake"]
        if bad or model["unregistered"]:
            for l in bad:
                print("lanes: %s is carried by live agent %s with no wake" % (l["name"], l["agent"]))
            for u in model["unregistered"]:
                print("lanes: agent %s (%s) is running on %s with no lane in the registry"
                      % (u["agent"], u["name"], u["project"]))
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
