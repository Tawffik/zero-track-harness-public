#!/usr/bin/env python3
"""Write the class-axis row of the scoreboard from the cells, so no patch has to carry a count.

The gate (`scripts/knowledge-scoreboard.py`) recounts the cells and refuses a scoreboard that disagrees. It must stay
check-only: a gate that computes a number and then writes the number it computed can never disagree with itself, which
is worse than a count that collides. This generator is the other half - it recomputes the axis row from the cells and
writes MEASURE.md, and the gate then judges the result independently.

A patch carries cells. Whoever lands runs this, then the gate.

    python3 scripts/knowledge-measure-gen.py --repo .            # report what would change
    python3 scripts/knowledge-measure-gen.py --repo . --write    # write it
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib

KS = importlib.import_module("knowledge-scoreboard")

WORDS = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
         10: "ten", 11: "eleven", 12: "twelve"}
AXIS_ROW = re.compile(r"^\|\s*The class axis[^|]*\|\s*`classes/PRIMITIVES\.md`\s*\|")


def axis_numbers(repo):
    """The axis row's numbers, from the same table the gate reads: rows with a filled `Tested against` cell, the row
    count, and the count the gate's own recount gives for measurements."""
    path = os.path.join(repo, "_knowledge", "classes", "PRIMITIVES.md")
    rows = filled = 0
    for (_no, head, body) in KS.tables(path):
        if "Tested against" not in head:
            continue
        idx = head.index("Tested against")
        for _cells, row in body:
            rows += 1
            if idx < len(row) and KS.filled(row[idx]):
                filled += 1
    return filled, rows, rows - filled


def main(argv=None):
    ap = argparse.ArgumentParser(prog="knowledge-measure-gen")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)
    path = os.path.join(repo, "_knowledge", "classes", "knowledge", "MEASURE.md")
    if not os.path.isfile(path):
        print("knowledge-measure-gen  NOT MEASURABLE  no _knowledge/classes/knowledge/MEASURE.md")
        return 2
    counts = KS.live_counts(repo)
    filled_rows, total, unmeasured = axis_numbers(repo)
    axis = counts.get(KS.AXIS_KEY)
    if axis is None:
        print("knowledge-measure-gen  REFUSED  the gate's recount named no class-axis number, so there is nothing to write")
        return 1
    measured, days = axis
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    changed = False
    for i, line in enumerate(lines):
        if not AXIS_ROW.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7:
            print(f"knowledge-measure-gen  REFUSED  the axis row has {len(cells)} cell(s), not the 7 the scoreboard uses")
            return 1
        cells[2] = str(measured)
        # Three numbers now sit in this row - the citations, the rows that carry them, and the distinct runs behind
        # them - and they differ whenever one row carries more than one citation, which is most of them. State all
        # three, each with its own noun, so a reader cannot take the citation count for a count of runs.
        plural = "citation" if measured == 1 else "citations"
        day_noun = "programme-day" if days == 1 else "programme-days"
        # The two counts are numerals, not words: the check reads the day count back out of this sentence, and a
        # number it cannot read is a number nobody holds. The row count keeps the words it has always used.
        cells[5] = (f"{unmeasured} of {total} rows have no measurement; "
                    f"{WORDS.get(filled_rows, str(filled_rows))} rows carry "
                    f"{measured} {plural} over {days} distinct {day_noun}, "
                    f"named in their own `Tested against` cells")
        new = "| " + " | ".join(cells) + " |"
        if new != line:
            lines[i] = new
            changed = True
        break
    else:
        print("knowledge-measure-gen  REFUSED  MEASURE.md carries no class-axis row")
        return 1
    if not changed:
        print(f"knowledge-measure-gen  UNCHANGED  axis {measured} citation(s) over {days} distinct programme-day(s), "
              f"{filled_rows} of {total} rows rowed, {unmeasured} with no measurement")
        return 0
    if a.write:
        open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(f"knowledge-measure-gen  WROTE  axis {measured} citation(s) over {days} distinct programme-day(s) of "
              f"{total} rows, {unmeasured} with no measurement")
        return 0
    print(f"knowledge-measure-gen  WOULD WRITE  axis {measured} citation(s) over {days} distinct programme-day(s) of "
          f"{total} rows, {unmeasured} with no measurement")
    return 0


if __name__ == "__main__":
    sys.exit(main())
