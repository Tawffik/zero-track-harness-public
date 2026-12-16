#!/usr/bin/env python3
"""Does every programme that says it is live show bounty work today?

Rule 66 (`_shared/OWNER-RULES.md`, his words 2026-12-07 16:05 EET): the bounty never stops, including
on a day spent fixing the estate. A day spent on the system is not a day off the bounty.

The check reads `programmes/_INDEX.md` by column name - never by position, because a column inserted
before a cell is what broke an earlier gate - and for every row whose `State` is `live` it asks git
for the newest commit that touched that programme's own folder. A `live` row with no such commit
since the start of the working day is a finding against the lane that carries it.

What it deliberately does not do:

- It does not read `quiet` rows as findings. `quiet` already means "nothing is running and nobody
  closed it", which the index itself counts as a defect of the one-target rule, not of this one.
- It does not treat a commit as proof of an attempt. A commit is the only dated, mechanical trace the
  estate keeps per programme; the lane's answer is what turns it into an attempt, and the check says
  so rather than claiming more.
- It does not fail the build by default. `--strict` makes it exit 1, which is what a lane should run
  before it reports a day done; `gate-loop.py` runs it advisory, so the finding is visible in the
  gate state without a red build standing between a target's file and a report.

    python3 scripts/bounty-cadence.py --repo .            # report, exit 0
    python3 scripts/bounty-cadence.py --repo . --strict    # exit 1 when a live row is stale
    python3 scripts/bounty-cadence.py --repo . --json
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys as _sys
import tempfile
import sys

INDEX = os.path.join("programmes", "_INDEX.md")
WORKED = {"live"}
NOT_WORKED = {"blocked", "parked", "quiet", "dead", "refused", "no-go", "no go"}
SLUG = re.compile(r"`([a-z0-9][a-z0-9-]{1,40})`")


def table_rows(text):
    """Every markdown table row that sits under a header naming both Entry and State."""
    out, header = [], None
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            if any(c.lower() == "entry" for c in cells) and any(c.lower() == "state" for c in cells):
                header = {c.lower(): i for i, c in enumerate(cells)}
            continue
        if all(set(c) <= set("-: ") for c in cells):        # the |---| separator
            continue
        if len(cells) != len(header):
            continue
        out.append((cells, header))
    return out


def last_touch(root, slug):
    p = subprocess.run(["git", "log", "-1", "--format=%ct %h", "--", os.path.join("programmes", slug)],
                       cwd=root, capture_output=True, text=True)
    line = (p.stdout or "").strip()
    if not line:
        return None, None
    ts, sha = line.split(" ", 1)
    return datetime.datetime.fromtimestamp(int(ts)).astimezone(), sha


def magnitude():
    """The counts, from a fixture whose answers are stated by hand before the gate runs.

    Four live rows, three of them naming a programme folder, one naming none; one parked row that names a folder. The
    fixture is not a git repository, so no live row has a commit and all three are findings. Counted from that
    description: 3 findings against 3 live rows with a folder, 1 live row not judged, 1 parked row excluded. The
    unjudged count is the one this gate got wrong until 2026-12-15, when it printed a subset as the total.
    """
    want = "3 finding(s) against 3 live row(s) that carry a programme folder; 1 live row(s) not judged"
    tmp = tempfile.mkdtemp(prefix="bounty-cadence-magnitude-")
    defects = []
    try:
        for slug in ("alpha", "beta", "gamma", "epsilon"):
            os.makedirs(os.path.join(tmp, "programmes", slug), exist_ok=True)
        with open(os.path.join(tmp, "programmes", "_INDEX.md"), "w", encoding="utf-8") as fh:
            fh.write("# INDEX\n\n"
                     "| Entry | What it is | State | Next action | Move | Blocked on / why it stopped |\n"
                     "| --- | --- | --- | --- | --- | --- |\n"
                     "| `alpha` | one | live | x | ours | - |\n"
                     "| `beta` | two | live | x | ours | - |\n"
                     "| `gamma` | three | live | x | ours | - |\n"
                     "| `delta` | four, and no folder | live | x | ours | - |\n"
                     "| `epsilon` | five | parked | x | ours | - |\n")
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", tmp],
                           capture_output=True, text=True)
        out = ((p.stdout or "") + (p.stderr or "")).strip()
        line = next((l for l in out.splitlines() if l.startswith("bounty-cadence: ") and "finding(s)" in l), "")
        if want not in line:
            defects.append("it printed %r where the fixture states %r" % (line[:200], want))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return defects


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args()
    if args.prove:
        mag = magnitude()
        print("%s %-45s %s" % ("PASS" if not mag else "FAIL", "magnitude: 3 live with a folder, 1 without",
                               "the counts are the ones the fixture states" if not mag else mag[0]))
        if mag:
            return 1
    root = os.path.abspath(args.repo)

    path = os.path.join(root, INDEX)
    if not os.path.exists(path):
        # Exit 2, not 0. The sentence was already right and the return value contradicted it: gate-loop reads the
        # exit code, so a tree with no index read as a clean day. 2 is this estate's "could not measure" - no index
        # means no row to compare against a commit - and gate-loop's UNMEASURED_OK lists this gate for it.
        print(f"bounty-cadence/1  NOT MEASURED - no {INDEX}, so there is no row to compare against a commit "
              f"and this is not a pass")
        return 2

    now = datetime.datetime.now().astimezone()
    boundary = now.replace(hour=0, minute=0, second=0, microsecond=0)

    live, excluded, unknown_state = [], {}, []
    unmapped_live = 0
    for cells, header in table_rows(open(path, encoding="utf-8").read()):
        entry, state = cells[header["entry"]], cells[header["state"]].lower().strip("*` ")
        if not state:
            continue
        slug = next((s for s in SLUG.findall(entry) if os.path.isdir(os.path.join(root, "programmes", s))), None)
        if slug is None:
            # A live row with no programme folder cannot be judged: there is nothing to compare a commit against.
            # Until 2026-12-15 it was dropped silently, so "6 live row(s)" read as the estate's live count while the
            # index carried 45. Counted and named, never judged: an absent folder is a gap in the index, not a
            # verdict, and inventing one would be the absence-as-value defect inside the gate that answers rule 66.
            if state in WORKED:
                unmapped_live += 1
            continue
        if state in WORKED:
            when, sha = last_touch(root, slug)
            live.append({"programme": slug, "state": state,
                         "last_touch": when.isoformat() if when else None,
                         "commit": sha,
                         "stale": (when is None or when < boundary)})
        elif state in NOT_WORKED:
            excluded[state] = excluded.get(state, 0) + 1
        else:
            unknown_state.append((slug, state))

    findings = [r for r in live if r["stale"]]
    for slug, state in unknown_state:
        print(f"bounty-cadence: `{slug}` carries state `{state}`, which is not one of the index's own six "
              f"- read it rather than trusting this check")

    if args.json:
        print(json.dumps({"boundary": boundary.isoformat(), "live": live, "findings": findings,
                          "excluded": excluded, "unknown_state": unknown_state}, indent=2))
        return 1 if (args.strict and findings) else 0

    print(f"bounty-cadence: {len(live)} live row(s), working day from {boundary:%Y-%m-%d %H:%M} local "
          f"(rule 66, his message of 2026-12-07 16:05 EET)")
    for r in sorted(live, key=lambda r: (not r["stale"], r["programme"])):
        when = r["last_touch"][:16].replace("T", " ") if r["last_touch"] else "never"
        if r["stale"]:
            print(f"  FINDING  {r['programme']:<22} last bounty work {when} ({r['commit'] or 'no commit'}) "
                  f"- a full working day with no attempt, and the lane that carries it answers this")
        else:
            print(f"  ok       {r['programme']:<22} last bounty work {when} ({r['commit']})")
    if excluded:
        print("  excluded, not being worked by anyone's choice: "
              + ", ".join(f"{k} {v}" for k, v in sorted(excluded.items())))
    # A live row whose entry names no programmes/<slug> folder cannot be judged: there is nothing to compare a
    # commit against. Until 2026-12-15 it was dropped from the count silently, so "6 live row(s)" read as the
    # estate's live count while the index carried 45. Naming them is the only reading that leaves a reader with an
    # accurate picture: what was found, how much was looked at, and that the rest is a gap in the index. It is not
    # a finding - an absent folder is a gap, not a verdict - and it is not judged here, because inventing a verdict
    # for a row with nothing to compare against is the absence-as-value defect inside the gate that answers rule 66.
    print(f"bounty-cadence: {len(findings)} finding(s) against {len(live)} live row(s) that carry a programme "
          f"folder; {unmapped_live} live row(s) not judged, because the entry names no programme folder")
    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())
