#!/usr/bin/env python3
"""Does every row in `_shared/AGENT-TASKS.md` name an agent that exists?

The table is the estate's statement of what is running: one row per lane or task, the agent bound to it, and the status
that agent is in. On 2026-12-16 AT-65 read "open", bound to an id with a 30 minute wake, and the agent did not exist, so a
programme nobody was working read as one under active work. A row naming a dead agent is the registry telling the owner
that something is being worked when nothing is.

**It has to be run by the parent.** `tools tasks get` and `tools tasks list` see a parent's own children and nothing else,
and they answer "task agent not found" for an agent that exists outside that scope - measured on 2026-12-16 against main's
own id. So a task box cannot judge this table, and a run from one would delete live rows. Pass `--parent` with the id whose
children the list holds, and only rows that name that parent are judged; every other row is printed as out of scope.

    tools tasks list --json > /tmp/tasks.json
    python3 scripts/agent-registry-check.py --repo . --parent agent-... --tasks-json /tmp/tasks.json
    python3 scripts/agent-registry-check.py --prove

Exit 0 every judged row names a live agent, 1 a row whose status is open names an agent that does not exist, 2 could not
measure (no table, or no task list).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile

ID = re.compile(r"agent-01M[0-9A-Z]{23}\b")
OPEN = ("open", "active", "running")
STATES = ("open", "active", "running", "dormant", "stopped", "retired", "withdrawn", "done", "closed")


def rows_of(path):
    """(at_id, name, agent, status_word, wake_cell, ids) for every row that names an agent."""
    out = []
    for line in open(path, encoding="utf-8", errors="replace"):
        if not line.startswith("| AT-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        ids = ID.findall(line)
        if not ids:
            continue
        # The table's column count varies between rows, so the status is the first cell from the right whose first
        # word is one of the states this file uses, and the return channel is the last cell. Reading a fixed offset
        # is how a row reports "open" when its cell says "dormant".
        status = "?"
        for cell in reversed(cells[2:]):
            word = (cell.split() or [""])[0].strip(";,").lower()
            if word in STATES:
                status = word
                break
        out.append((cells[0], cells[1], ids[0], status, cells[-1], ids))
    return out


def judge(rows, live, parent):
    """(judged, dead_open, dead_other, skipped): rows naming `parent`, split by whether their agent is live."""
    judged, dead_open, dead_other, skipped = [], [], [], []
    for at_id, name, agent, status, wake, ids in rows:
        if parent and parent not in ids[1:] and agent != parent:
            skipped.append((at_id, name, agent))
            continue
        judged.append((at_id, name, agent, status))
        if agent in live:
            continue
        (dead_open if status in OPEN else dead_other).append((at_id, name, agent, status))
    return judged, dead_open, dead_other, skipped


def prove():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        table = os.path.join(d, "AGENT-TASKS.md")
        def aid(ch):
            return "agent-01M" + ch * 22 + "1"
        par0, par1 = aid("P"), aid("Q")
        live = {aid("A"), aid("B")}
        with open(table, "w", encoding="utf-8") as fh:
            fh.write("# t\n\n| row | name | agent | what | out | bench | h | when | status | wake |\n")
            fh.write("| AT-1 | live row | `" + aid("A") + "` | x | x | x | 1h | x | open | parent "
                     "" + par0 + " |\n")
            fh.write("| AT-2 | dead open row | `" + aid("C") + "` | x | x | x | 1h | x | open | "
                     "parent " + par0 + " |\n")
            fh.write("| AT-3 | dead dormant row | `" + aid("D") + "` | x | x | x | 1h | x | dormant | "
                     "parent " + par0 + " |\n")
            fh.write("| AT-4 | someone else's row | `" + aid("E") + "` | x | x | x | 1h | x | open | "
                     "parent " + par1 + " |\n")
        rows = rows_of(table)
        _j, dead_open, dead_other, skipped = judge(rows, live, par0)
        got_open = [r[0] for r in dead_open]
        got_other = [r[0] for r in dead_other]
        got_skip = [r[0] for r in skipped]
        if got_open != ["AT-2"]:
            bad.append("an open row naming a dead agent was not the only open dead row: %r" % got_open)
        if got_other != ["AT-3"]:
            bad.append("a dormant row naming a dead agent was not counted apart: %r" % got_other)
        if got_skip != ["AT-4"]:
            bad.append("a row naming another parent was judged instead of printed as out of scope: %r" % got_skip)
        if any(r[0] == "AT-1" for r in dead_open + dead_other):
            bad.append("a live row was reported dead")
    if bad:
        print("agent-registry-check/1  PROVE DEFECTS (%d)" % len(bad))
        for b in bad:
            print("  " + b)
        return 1
    print("agent-registry-check/1  PROVE CLEAN  four seeded cases: a live row passes, an open row naming a dead agent "
          "is refused, a dormant one is counted apart, and another parent's row is out of scope rather than judged")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--parent", default="")
    ap.add_argument("--tasks-json", default="")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)

    if args.prove:
        if prove() != 0:
            return 1
        if not args.tasks_json:
            return 0

    table = os.path.join(os.path.abspath(args.repo), "_shared", "AGENT-TASKS.md")
    if not os.path.isfile(table):
        print("CANNOT CHECK: no _shared/AGENT-TASKS.md under %s" % os.path.abspath(args.repo))
        return 2
    if not args.tasks_json or not os.path.isfile(args.tasks_json):
        print("CANNOT CHECK: pass --tasks-json with the output of `tools tasks list --json`; a task box cannot see "
              "another parent's children, and a not-found from one is not evidence of absence")
        return 2
    try:
        data = json.load(open(args.tasks_json, encoding="utf-8"))
    except ValueError as exc:
        print("CANNOT CHECK: %s is not JSON (%s)" % (args.tasks_json, exc))
        return 2
    live = {t.get("agent_id") for t in (data.get("task_agents") or []) if isinstance(t, dict)}
    rows = rows_of(table)
    judged, dead_open, dead_other, skipped = judge(rows, live, args.parent)

    print("rows naming an agent: %d | judged against this parent: %d | out of scope: %d"
          % (len(rows), len(judged), len(skipped)))
    print("live agents in the list: %d" % len(live))
    for at_id, name, agent, status in judged:
        if agent in live:
            continue
        print("  %s %s %s - status %s, and the agent is not in the list"
              % (at_id, name[:40], agent, status))
    if dead_open:
        print("\nFAIL: %d row(s) whose status says open name an agent that does not exist. Those rows tell a reader "
              "that something is being worked when nothing is." % len(dead_open))
        return 1
    if dead_other:
        print("\n%d row(s) name an agent that does not exist and do not claim to be open: %d dormant, the rest "
              "stopped, retired, withdrawn or done. They are printed above and are not a failure."
              % (len(dead_other), sum(1 for r in dead_other if r[3].startswith("dormant"))))
    if not args.parent:
        print("\nNOTE: no --parent given, so every row was judged. A parent only sees its own children; pass the id "
              "whose list this is, or the run reports other parents' live agents as dead.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
