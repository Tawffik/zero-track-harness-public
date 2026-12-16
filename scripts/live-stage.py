#!/usr/bin/env python3
"""live-stage.py - the one artefact that says which stage is live, and refuses when the record disagrees.

The refusal is the product. This script does not merge two sources and pick the more likely one; when a
target's lifecycle record and the lane table disagree, it says which two files disagree, on which row, and
exits non-zero. A generator that picks a winner has hidden the only fact worth knowing.

A refusal is a disagreement between the record and the lanes, and it is resolved by a decision with a file
behind it - a lane named for the target, a row measured and closed on its evidence, or a target closed on a
written negative - never by closing the row to make the list shorter. This script has no way to close a row,
on purpose.

Inputs, all in the repo, all read as they are:
  _knowledge/LANES.md          the generated lane table: per project, how many lanes exist and how many run
  _shared/AGENT-TASKS.md       the lane table: lane name -> agent, state
  _shared/ALARMS.md            lanes that have stopped, by AT id
  programmes/<slug>/LIFECYCLE.md   per target, one row per class or attempt, and the state it is in

Output: _shared/LIVE-STAGE.md, one row per target: the live rows the record holds, the lanes the lane table
says are running, and a verdict. Any refusal is printed at the top of the file as well as on stderr.

Usage:
    python3 scripts/live-stage.py --repo .            # check: prints the table, exits 1 on refusal or drift
    python3 scripts/live-stage.py --repo . --write    # writes _shared/LIVE-STAGE.md, still exits 1 on refusal
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

# The vocabulary is derived from the status cells the records actually use, read 2026-12-10. A token
# outside both sets is a refusal, not a guess: the record is telling us it has a state we cannot read.
TERMINAL = ("CLOSED", "REFUSED-BY-CHOICE", "MEASURED-NOT-A-FINDING", "DEAD", "NEGATIVE", "PAID",
            "READY-BUT-DECLINED", "UNMEASURABLE-OUT-OF-SCOPE",
            # Measured on the same run: WITHDRAWN is a row its own lane took back, EXCLUDED-BY-CLASS is a class the
            # programme's scope removes, and DONE is a row that delivered. Each ends a row rather than leaving it live.
            "WITHDRAWN", "EXCLUDED-BY-CLASS", "DONE")
LIVE = ("OPEN", "UNMEASURED", "SUBMITTED", "CANDIDATE", "FINDING", "BLOCKED-BY-EDGE-FILTER", "READY",
        "BLOCKED-ON-OWNER", "BLOCKED",
        # Read from the records themselves on 2026-12-16, when this reader refused 62 rows on words it did not know. Each
        # of these is a row that is not finished, and each says something the standard words do not: PREPARED is a row
        # built and not measured, PARTIAL is a measurement with a count behind it, UNVERIFIED and UNPROVEN are a reading
        # nobody has checked, CORRECTED is a reading that changed, and CLAIMED, NOT DELIVERED is a lane that says it owes
        # the work. Teaching the reader was the fix and not rewriting the rows: the rows say more than the vocabulary did.
        "PREPARED", "PARTIAL", "UNVERIFIED", "UNPROVEN", "CORRECTED", "CLAIMED")
TOKEN = re.compile(r"[A-Z][A-Z-]{2,}")
TERMINAL_SORTED = tuple(sorted(TERMINAL, key=len, reverse=True))
LIVE_SORTED = tuple(sorted(LIVE, key=len, reverse=True))
STATUS_COLUMN_NAMES = ("status", "state")


def cells(line: str) -> list[str]:
    # Markdown emphasis is not part of a status: `**done**` and `done` are the same word, and on 2026-12-16 this reader
    # refused five rows because it compared the asterisks too.
    return [c.strip().replace("**", "") for c in line.rstrip("\n").strip().strip("|").split("|")]


def tables(text: str):
    """Yield (header, rows) for every markdown table in a document."""
    header, rows = None, []
    for line in text.splitlines():
        if line.startswith("|"):
            if header is None:
                header = cells(line)
            elif set(line.replace("|", "").strip()) <= set("-: "):
                continue
            else:
                rows.append(cells(line))
        else:
            if header is not None:
                yield header, rows
            header, rows = None, []
    if header is not None:
        yield header, rows


def lane_summary(text: str):
    """The per-project table in _knowledge/LANES.md: project, programme, lanes, running, idle, ..."""
    for header, rows in tables(text):
        low = [h.lower() for h in header]
        if "project" in low and "running" in low and "lanes" in low:
            ix = {k: low.index(k) for k in ("project", "lanes", "running", "idle", "finished", "no agent")}
            out = {}
            for r in rows:
                if len(r) <= max(ix.values()):
                    continue
                try:
                    out[r[ix["project"]]] = {
                        "lanes": int(r[ix["lanes"]]),
                        "running": int(r[ix["running"]]),
                        "idle": int(r[ix["idle"]]),
                        "finished": int(r[ix["finished"]]),
                        "no_agent": int(r[ix["no agent"]]),
                    }
                except ValueError:
                    continue
            return out
    return {}


def lane_detail(text: str):
    """The per-lane table: programme, platform, lane, hosts, agent, ... , state, note."""
    counts = {}
    for header, rows in tables(text):
        low = [h.lower() for h in header]
        if "programme" in low and "lane" in low and "agent" in low:
            pi = low.index("programme")
            for r in rows:
                if len(r) > pi and r[pi]:
                    counts[r[pi]] = counts.get(r[pi], 0) + 1
            return counts
    return {}


def lifecycle_rows(path: pathlib.Path):
    """Return (live, terminal, unknown) row lists from a programme LIFECYCLE.md status column."""
    text = path.read_text(encoding="utf-8", errors="replace")
    live, terminal, unknown = [], [], []
    for header, rows in tables(text):
        low = [h.lower() for h in header]
        si = next((low.index(n) for n in STATUS_COLUMN_NAMES if n in low), None)
        if si is None:
            continue
        for r in rows:
            if len(r) <= si or not r[si]:
                continue
            cell = r[si]
            label = (r[0] if r else "?")[:70]
            # The head token is the row's state; the rest of the cell is detail and is not classified.
            m = TOKEN.search(cell)
            head = m.group(0) if m else ""
            # Prefixes, longest first: CLOSED-NEGATIVE is a CLOSED row, READY-BUT-DECLINED is not READY.
            term = next((t for t in TERMINAL_SORTED if head.startswith(t)), None)
            liv = next((t for t in LIVE_SORTED if head.startswith(t)), None)
            if term:
                terminal.append((label, cell))
            elif liv:
                live.append((label, cell))
            else:
                unknown.append((label, cell))
    return live, terminal, unknown


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    lanes_path = repo / "_knowledge/LANES.md"
    if not lanes_path.exists():
        print("REFUSED: _knowledge/LANES.md is absent; there is no lane table to read the stage against",
              file=sys.stderr)
        return 2
    lanes_text = lanes_path.read_text(encoding="utf-8", errors="replace")
    summary = lane_summary(lanes_text)
    detail = lane_detail(lanes_text)

    alarms = set()
    ap_path = repo / "_shared/ALARMS.md"
    if ap_path.exists():
        alarms = set(re.findall(r"`(AT-\d+)`", ap_path.read_text(encoding="utf-8", errors="replace")))

    refusals: list[str] = []

    # R6: the lane table disagreeing with itself.
    for project, s in summary.items():
        if project in detail and detail[project] != s["lanes"]:
            refusals.append(
                f"R6 `_knowledge/LANES.md` disagrees with itself on `{project}`: the summary row says "
                f"{s['lanes']} lanes, the lane table carries {detail[project]}")

    rows = []
    for slug in sorted({p.parent.name for p in (repo / "programmes").glob("*/LIFECYCLE.md")}):
        live, terminal, unknown = lifecycle_rows(repo / "programmes" / slug / "LIFECYCLE.md")
        s = summary.get(slug)
        if s is None:
            refusals.append(
                f"R3 `programmes/{slug}/LIFECYCLE.md` exists and `_knowledge/LANES.md` carries no row for "
                f"`{slug}`: a target with a record and no lane")
            rows.append((slug, "-", f"{len(live)}", "no lane row", "no lane named"))
            continue
        for label, cell in unknown:
            refusals.append(
                f"R4 `programmes/{slug}/LIFECYCLE.md` row `{label}` carries a status outside the vocabulary: "
                f"`{cell[:90]}`")
        running = s["running"]
        if live and running == 0 and s["idle"] == 0:
            refusals.append(
                f"R1 `programmes/{slug}/LIFECYCLE.md` holds {len(live)} live row(s) and `_knowledge/LANES.md` "
                f"says no lane is running: a stage with files and no live lane is waiting on a person")
        if running > 0 and not live:
            refusals.append(
                f"R2 `_knowledge/LANES.md` says {running} lane(s) run on `{slug}` and its LIFECYCLE.md holds "
                f"no live row: a lane working something the record does not show")
        rows.append((slug, str(s["lanes"]), f"{len(live)}", f"{running} running / {s['idle']} idle",
                     "live" if live and running else ("waiting on a person" if live else "no live row")))

    lines = ["# LIVE-STAGE - which stage is live, read from the repository",
             "",
             "**Generated by `scripts/live-stage.py`. Never hand-edited.** It joins "
             "`_knowledge/LANES.md` (which lanes exist and how many run), `programmes/<slug>/LIFECYCLE.md` "
             "(which rows are live) and `_shared/ALARMS.md` (which lanes have stopped). It does not choose "
             "between them: where they disagree, the disagreement is printed below and the command exits "
             "non-zero.",
             "",
             "**A stage with files and no live lane is waiting on a person.** The presence of a file is not "
             "work happening. This line is the reason the file exists and it stays true whether or not this "
             "file exists.",
             "",
             "**What a refusal is, and what resolves it.** A refusal is a disagreement between the record and "
             "the lanes. It is resolved by a decision with a file behind it: a lane named for the target, a row "
             "measured and closed on its evidence, or a target closed on a written negative. It is never "
             "resolved by closing the row to make the list shorter, and this script has no way to close a row.",
             ""]
    if refusals:
        lines += ["## REFUSALS", ""] + [f"- {r}" for r in refusals] + [""]
    else:
        lines += ["## REFUSALS", "", "- none", ""]
    lines += ["## The table", "",
              "| target | lanes | live rows | lanes running | verdict |",
              "| --- | --- | --- | --- | --- |"]
    lines += [f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in rows]
    lines += ["", f"Alarm rows read: {len(alarms)}. Targets with a lifecycle record: {len(rows)}.", ""]
    body = "\n".join(lines)

    out = repo / "_shared/LIVE-STAGE.md"
    if args.write:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(body, encoding="utf-8")
        print(f"wrote {out}")
    elif out.exists():
        if out.read_text(encoding="utf-8") != body:
            print("DRIFT: _shared/LIVE-STAGE.md does not match the inputs; run with --write", file=sys.stderr)
            return 1
    print(body)
    if refusals:
        print(f"REFUSED: {len(refusals)} disagreement(s) between the lifecycle records and the lane table",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
