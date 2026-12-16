#!/usr/bin/env python3
"""Name the owners of AT-08 and AT-10, and record the lifecycle document's owner on AT-02.

Run this at apply time, on the branch you are landing, so the edit is made against the file as it
exists then (estate rule 68: a lane edits a shared file in place after re-fetching it, never by
pasting back a whole copy it fetched earlier).

    python3 _shared/patches/2026-12-10-agent-tasks-owners.py --repo .

It is idempotent: a row that already carries the agent is left alone and reported as skipped.
It refuses loudly if a row id is missing, if the agent cell holds something other than `none` and
something other than the intended agent, or if the table shape is not the one it expects.
"""
import argparse
import pathlib
import sys

LIFECYCLE = "agent-01M982BSJRQMAR2H3SG253PP2R"   # AT-08 From finding to paid, and AT-02 Lifecycle and push
DAILY = "agent-01M9B7M82DERYXX22BT7469J88"       # AT-10 Chain runner

# row id -> (agent to name, note appended to the task cell)
ROWS = {
    "AT-08": (LIFECYCLE,
              " 2026-12-10 05:52 EET: owner named by main - the lifecycle lane, which already holds the filing "
              "register and the push route. AT-08 and AT-10 are two rows, one agent: a proven finding becomes a "
              "report, the report is filed, the filing is followed, the payout is recorded. No run yet, so the "
              "last-activity stamp on this row is unchanged."),
    "AT-10": (DAILY,
              " 2026-12-10 05:52 EET: owner named by main - the daily attempts lane, which wrote the Cloudinary "
              "report and its video on 2026-12-10 and so already does this work without a row. It wrote the "
              "Cloudinary report and spent three takes on its video; the lane exists in practice and had no row. "
              "No run yet, so the last-activity stamp on this row is unchanged."),
}

AT02_NOTE = (" 2026-12-10: owns `_shared/BUG-BOUNTY-LIFECYCLE-2026-12-10.md`, the one path from target selection "
             "to money, named by main when the document was written. It names the holes in the estate's own "
             "path; this row is what keeps it from being an unowned file that describes unowned files.")

# column indices after splitting a table line on '|' (the first and last cells are empty)
IDX_ID, IDX_LANE, IDX_AGENT, IDX_TASK, IDX_STATE = 1, 2, 3, 4, 9


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", help="repository root")
    ap.add_argument("--path", default="_shared/AGENT-TASKS.md", help="table path, relative to --repo")
    args = ap.parse_args()

    path = pathlib.Path(args.repo) / args.path
    if not path.exists():
        print(f"REFUSED: {path} does not exist", file=sys.stderr)
        return 2

    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    seen = {}
    changed = 0

    for i, line in enumerate(lines):
        if not line.startswith("| AT-"):
            continue
        cells = line.rstrip("\n").split("|")
        if len(cells) != 14:
            continue  # not the lane table's shape; leave it to the reader
        row_id = cells[IDX_ID].strip()
        if row_id not in ROWS and row_id != "AT-02":
            continue
        seen[row_id] = True

        if row_id == "AT-02":
            if AT02_NOTE.strip()[:40] in cells[IDX_TASK]:
                print(f"skip  {row_id}: note already present")
                continue
            cells[IDX_TASK] = cells[IDX_TASK].rstrip() + AT02_NOTE
            lines[i] = "|".join(cells) + "\n"
            changed += 1
            print(f"edit  {row_id}: task cell now names the lifecycle document")
            continue

        agent, note = ROWS[row_id]
        current = cells[IDX_AGENT].strip().strip("`")
        if current == agent:
            print(f"skip  {row_id}: already {agent}")
            continue
        if current != "none":
            print(f"REFUSED: {row_id} agent cell is {current!r}, not 'none'", file=sys.stderr)
            return 3
        cells[IDX_AGENT] = f" `{agent}` "
        if cells[IDX_STATE].strip() == "dormant":
            cells[IDX_STATE] = " open "
        cells[IDX_TASK] = cells[IDX_TASK].rstrip() + note
        lines[i] = "|".join(cells) + "\n"
        changed += 1
        print(f"edit  {row_id}: agent={agent}, state=open")

    missing = [r for r in list(ROWS) + ["AT-02"] if r not in seen]
    if missing:
        print(f"REFUSED: rows not found: {', '.join(missing)}", file=sys.stderr)
        return 4

    if changed:
        path.write_text("".join(lines), encoding="utf-8")
    print(f"{changed} row(s) changed in {path}")
    print("next: python3 scripts/agent-table.py --repo . --write   (regenerate ALARMS/LANES from the table)")
    print("then: python3 scripts/gate-loop.py --repo . --pre-push")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
