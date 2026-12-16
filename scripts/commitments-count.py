#!/usr/bin/env python3
"""Count the rows of COMMITMENTS-2026-12-07-08.md and print the count line.

The count line in that file is a derived figure: it is the State column of
every row, bucketed. Three hands can write the file, so the line is
generated here rather than added up by hand - a total that nobody
recomputes is a total that goes wrong the first time a row moves without
the hand that moved it owning the total.

    python3 scripts/commitments-count.py            # print the line
    python3 scripts/commitments-count.py --check    # exit 1 if the file's line disagrees

Bucketing is by the first word of the State cell, and the order of the
tests is the rule. Anything that matches no bucket is reported as
unclassified and makes --check fail, so a new state word cannot enter the
table without someone deciding which bucket it belongs to.
"""
import datetime
import re
import sys
import pathlib

FILE = pathlib.Path("COMMITMENTS-2026-12-07-08.md")
BUCKETS = ("done", "not done", "partly", "running or armed", "open", "not evidenced")
ROW = re.compile(r"^\| (\d+) \|")


def bucket(state: str) -> str:
    s = state.lower().replace("*", "").strip()
    if "not evidenced" in s:
        return "not evidenced"
    if "not done" in s:
        return "not done"
    if s.startswith("partly"):
        return "partly"
    if s.startswith("running") or s.startswith("armed") or s.startswith("answered"):
        return "running or armed"
    if s.startswith("open"):
        return "open"
    if s.startswith("done"):
        return "done"
    return "unclassified"


def counts(text: str):
    out = {b: 0 for b in BUCKETS}
    out["unclassified"] = 0
    rows = 0
    for line in text.splitlines():
        if not ROW.match(line):
            continue
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 6:
            continue
        rows += 1
        out[bucket(cells[4])] += 1
    return rows, out


def figures(line: str):
    """The numbers in a count line, without the date and the prose around them."""
    body = re.sub(r" at \d{4}-\d{2}-\d{2}T[\d:+-]+", "", line)
    head, _, tail = body.partition("**")
    rows = re.search(r"\d+", head + tail)
    counts = re.findall(r"\d+", tail.split(".")[0])[1:]
    return (rows.group(0) if rows else "?", *counts)


def line_for(rows: int, c, when: str) -> str:
    return (
        f"At this revision, counted from the State column at {when}: **{rows} rows** - "
        f"{c['done']} done, {c['not done']} not done, {c['partly']} partly, "
        f"{c['running or armed']} running or armed, {c['open']} open, "
        f"{c['not evidenced']} not evidenced."
    )


def main(argv) -> int:
    if "--help" in argv:
        print(__doc__)
        return 0
    text = FILE.read_text(encoding="utf-8")
    rows, c = counts(text)
    when = datetime.datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M%z")
    when = when[:-2] + ":" + when[-2:]
    line = line_for(rows, c, when)
    if "--check" in argv:
        existing = [l for l in text.splitlines() if l.startswith("At this revision, counted from the State column")]
        if not existing:
            print("no count line in the file")
            return 1
        same = figures(existing[0]) == figures(line)
        print(("count line matches" if same else "count line does not match") + f" ({rows} rows)")
        if not same:
            print(f"  file: {figures(existing[0])}")
            print(f"  rows: {figures(line)}")
        if c["unclassified"]:
            print(f"  unclassified states: {c['unclassified']}")
        return 0 if same and not c["unclassified"] else 1
    print(line)
    if c["unclassified"]:
        print(f"unclassified: {c['unclassified']}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
