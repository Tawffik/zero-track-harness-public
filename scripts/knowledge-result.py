#!/usr/bin/env python3
"""knowledge-result - land a measurement in a primitive row, from any lane, in one step.

The library is only worth what its result columns hold. A lane that is not the programme that compiled
a row must be able to add its measurement without reading the whole file or guessing the table format,
and without overwriting a result another lane already landed. That is what this does.

    python3 scripts/knowledge-result.py --list
    python3 scripts/knowledge-result.py --id 3 --target acme --date 2026-12-08 \
        --result-file /tmp/result.md
    python3 scripts/knowledge-result.py --id 3 --target acme --result "..." --replace

It writes two cells of one row - `Tested against` becomes `<target>, <date>` and `Result` becomes the
text - and nothing else. It refuses when:

  * the id is not in the library (it lists the nearest ids);
  * the row already holds a result and ``--replace`` was not passed, so a second measurement never
    silently overwrites the first (pass ``--replace``, and say in your report why the old one moved);
  * the text contains a pipe, which would break the table, or is empty;
  * the text carries neither a control nor an explicit "unmeasured" marker. A refusal with no control
    that could have shown the behaviour is not a result, it is a guess about a refusal.

After it writes, run ``scripts/sync-knowledge.py`` so the mirror follows, and if your programme has a
mapping file (``programmes/<slug>/KNOWLEDGE.md``), move its `Measured here` cell in the same commit.
This script does not touch the mapping: that cell belongs to the programme, not to the library.

Exit codes: 0 written / 1 nothing to do / 2 refused.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys

LIB = "_knowledge"
ROW = re.compile(r"^\|\s*((?:C)?\d+)\s*\|")
CONTROL_WORDS = ("control", "unmeasured", "untested", "not applicable", "precondition absent",
                 "no verdict", "blocked", "not testable")
ID_HINT = "run --list to see the rows that have no result yet"


def stack_files(lib):
    if not os.path.isdir(lib):
        return []
    out = []
    for name in sorted(os.listdir(lib)):
        p = os.path.join(lib, name, "PRIMITIVES.md")
        if os.path.isfile(p):
            out.append((name, p))
            continue
        # a group directory, such as clinical/, holds one directory per vendor
        sub = os.path.join(lib, name)
        if os.path.isdir(sub):
            for vendor in sorted(os.listdir(sub)):
                q = os.path.join(sub, vendor, "PRIMITIVES.md")
                if os.path.isfile(q):
                    out.append((name + "/" + vendor, q))
    return out


def rows(lib):
    for stack, path in stack_files(lib):
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        for i, line in enumerate(lines):
            m = ROW.match(line)
            if m:
                cells = line.split("|")
                yield {"id": m.group(1), "stack": stack, "path": path, "line": i,
                       "cells": cells, "raw": line}


def unmeasured(row):
    """No target has taken a result here yet. A row may still carry a sentence saying why."""
    tested = row["cells"][-3].strip() if len(row["cells"]) >= 9 else ""
    return tested in ("", "-")


def short(row, n=64):
    name = row["cells"][2].strip() if len(row["cells"]) > 2 else ""
    return name if len(name) <= n else name[:n - 1] + "…"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--primary", default=".", help="repo that holds _knowledge/ (default: .)")
    ap.add_argument("--id", type=str, help="primitive number to write into, 1-42 or C1-C40")
    ap.add_argument("--target", help="target the measurement was taken on, e.g. acme or acme-api")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="measurement date (default: today)")
    ap.add_argument("--result", help="result text, one line")
    ap.add_argument("--result-file", help="read the result text from this file instead")
    ap.add_argument("--replace", action="store_true", help="overwrite a result the row already holds")
    ap.add_argument("--force", action="store_true",
                    help="write even though the text names no control and no unmeasured marker")
    ap.add_argument("--list", action="store_true", help="list rows with no result, by stack")
    a = ap.parse_args(argv)

    lib = os.path.join(a.primary, LIB)
    if not stack_files(lib):
        print(f"REFUSED: no <stack>/PRIMITIVES.md under {lib}", file=sys.stderr)
        return 2

    all_rows = list(rows(lib))

    if a.list:
        blanks = [r for r in all_rows if unmeasured(r)]
        print(f"{len(all_rows)} row(s), {len(blanks)} with no measurement on any target")
        for stack, _ in stack_files(lib):
            mine = [r for r in blanks if r["stack"] == stack]
            if mine:
                print(f"\n{stack} ({len(mine)}):")
                for r in mine:
                    print(f"  {r['id']:>3}  {short(r)}")
        return 0

    if not a.id:
        print("REFUSED: pass --id, or --list to see what has no result yet", file=sys.stderr)
        return 2
    if not a.target:
        print("REFUSED: pass --target; a result without a target is a story", file=sys.stderr)
        return 2

    if a.result_file:
        if not os.path.isfile(a.result_file):
            print(f"REFUSED: no result file at {a.result_file}", file=sys.stderr)
            return 2
        text = open(a.result_file, encoding="utf-8").read().strip()
    else:
        text = (a.result or "").strip()
    text = " ".join(text.split())

    match = [r for r in all_rows if r["id"] == a.id]
    if not match:
        if a.id.isdigit():
            near = sorted([r for r in all_rows if str(r["id"]).isdigit()],
                          key=lambda r: abs(int(r["id"]) - int(a.id)))[:3]
        else:
            near = [r for r in all_rows if r["id"].upper().startswith(a.id.upper()[:1])][:3]
        print(f"REFUSED: no primitive {a.id} in the library. Nearest: "
              + ", ".join(f"{r['id']} ({r['stack']})" for r in near), file=sys.stderr)
        return 2
    row = match[0]

    if not text:
        print("REFUSED: empty result", file=sys.stderr)
        return 2
    if "|" in text:
        print("REFUSED: the text contains a pipe, which breaks the table. Use a comma or the word 'or'.",
              file=sys.stderr)
        return 2
    if not a.replace and not unmeasured(row):
        print(f"REFUSED: row {row['id']} already holds a result:\n  {row['cells'][-3].strip()} | "
              f"{row['cells'][-2].strip()[:120]}\nPass --replace to move it, and say in your report why.",
              file=sys.stderr)
        return 2
    if not any(w in text.lower() for w in CONTROL_WORDS) and not a.force:
        print("REFUSED: the text names no control and no unmeasured marker. A refusal with no control that "
              "could have shown the behaviour is not a result. Either state the control, say plainly that it "
              "is unmeasured, or pass --force.", file=sys.stderr)
        return 2

    cells = row["cells"]
    # The two cells this writes are always the last two before the closing pipe, so a column added
    # to the left of them (Provenance, added 2026-12-07) does not move the write into a source cell.
    if len(cells) < 9:
        print(f"REFUSED: row {row['id']} does not have the shape this expects (id, primitive, class, "
              f"precondition, shape, provenance, source, tested against, result)", file=sys.stderr)
        return 2
    before = (cells[-3].strip(), cells[-2].strip())
    cells[-3] = f" {a.target}, {a.date} "
    cells[-2] = f" {text} "
    new_line = "|".join(cells)

    with open(row["path"], encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    lines[row["line"]] = new_line
    with open(row["path"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(f"row {row['id']} ({row['stack']}) in {row['path']}")
    print(f"  tested against: {before[0] or '-'}  ->  {a.target}, {a.date}")
    print(f"  result:         {(before[1] or '-')[:80]}  ->  {text[:80]}")
    print("next: run scripts/sync-knowledge.py so the mirror follows, and move your programme mapping's "
          "Measured here cell in the same commit if you have one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
