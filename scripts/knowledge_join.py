#!/usr/bin/env python3
"""Join KNOWLEDGE.md's status claims onto the LIFECYCLE.md rows they cite.

`programmes/<programme>/KNOWLEDGE.md` is the file a lane reads to decide what
is already dead. Each row's status cell names LIFECYCLE rows and their status,
as in `18 CLOSED-SAFE (carts endpoint only), 60 OPEN-PENDING`. Nothing checked
those numbers against the rows they name, so a status corrected in LIFECYCLE
could stay wrong in KNOWLEDGE - which is exactly how row 3 went on reading
"measured dead" after row 60 had measured the opposite.

This parses both tables and prints every claim that disagrees with the row it
cites. It cannot tell you which side is right: that is a read, and it is the
reason the output quotes both cells.

    python3 scripts/knowledge_join.py [--programme programmes/superdrug]
    python3 scripts/knowledge_join.py --quiet     # exit code only

Exit 1 on any disagreement, 0 when every claim matches, 2 on a parse error.
"""
import argparse
import re
import sys
from pathlib import Path

ROW = re.compile(r"^\|\s*(\d+)\s*\|")
CELL = re.compile(r"^(\d+(?:\s*,\s*\d+)*)\s+([A-Z][A-Z-]{3,})$")


def vocabulary(path):
    """The status names, read from LIFECYCLE's own vocabulary table."""
    names, inside = set(), False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line.startswith("## 1. Status vocabulary")
            continue
        if inside and line.startswith("| "):
            name = line.split("|")[1].strip()
            if name and name != "Status" and not name.startswith("---"):
                names.add(name)
    return names


def numbered_rows(path):
    """Every numbered row in sections 2 and 7, whether or not its status cell is in the vocabulary.

    The count `lifecycle_rows` returns is the rows that CARRY a vocabulary status, and a line that prints only that
    number reads as the programme's total. On 2026-12-15 aiven held 12 of those and 27 numbered rows: section 2b
    carries 9 more, and 6 of section 2's rows state no status from the vocabulary. The number was right and the label
    was not, so the denominator is printed beside it.
    """
    total, section = 0, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line
            continue
        if section is None or not re.match(r"## [27]\.", section):
            continue
        if ROW.match(line) and len([c for c in line.split("|")]) >= 5:
            total += 1
    return total


def lifecycle_rows(path, statuses):
    """row number -> status, from sections 2 and 7 only (the row tables)."""
    rows, section = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line
            continue
        if section is None or not re.match(r"## [27]\.", section):
            continue
        m = ROW.match(line)
        if not m:
            continue
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 5:
            continue
        cell = cells[3]
        status = next((s for s in statuses if cell.startswith(s)), None)
        if status:
            rows[int(m.group(1))] = status
    return rows


def claims(cell):
    """[(lifecycle row, status)] from one KNOWLEDGE status cell.

    A bare number group takes the status of the item that follows it:
    `36, 6 CLOSED-SAFE` claims CLOSED-SAFE for both rows. A bare group with no
    status after it (`10 CLOSED-SAFE, 24`) is a reference, not a claim.
    """
    out, pending = [], []
    # Parentheticals first: they contain semicolons of their own, and
    # `16 CLOSED-FALSE-POSITIVE (corrected; this cell said OPEN-BLOCKED)` is one
    # claim, not two. A claim written only inside a parenthetical is invisible
    # here, which is the limit to know about.
    cell = re.sub(r"\([^)]*\)", "", cell)
    for part in re.split(r"[,;]", cell):
        part = part.strip()
        if not part or part == "-":
            continue
        m = CELL.match(part)
        if m:
            numbers = [int(n) for n in m.group(1).split(",")]
            out.extend((n, m.group(2)) for n in numbers)
            out.extend((n, m.group(2)) for n in pending)
            pending = []
        elif re.fullmatch(r"\d+(?:\s*,\s*\d+)*", part):
            pending = [int(n) for n in part.split(",")]
        else:
            pending = []
    return out


# The line this program prints about counts is parsed by two callers - scripts/knowledge-join-gate.py and the
# programme selection in scripts/zt_selftest.py - so its shape is an interface. On 2026-12-15 it was reworded to print
# the denominator and one of the two parsers was left behind: the selection found no programme, the selftest exited
# without its document, and every gate that relies on the proof map read NOT-PROVEN. Change both with it.


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--programme", default="programmes/superdrug")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    root = Path(args.programme)
    life, know = root / "LIFECYCLE.md", root / "KNOWLEDGE.md"
    if not life.exists() or not know.exists():
        sys.exit(2)
    statuses = vocabulary(life)
    if not statuses:
        sys.exit(2)
    rows = lifecycle_rows(life, statuses)
    bad, checked = [], 0
    for line in know.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if not m:
            continue
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 6:
            continue
        for n, status in claims(cells[4]):
            checked += 1
            actual = rows.get(n)
            if actual is None:
                bad.append((m.group(1), n, status, "no such row in section 2 or 7"))
            elif actual != status:
                bad.append((m.group(1), n, status, actual))
    if not args.quiet:
        print(f"knowledge-join/1  {len(rows)} of {numbered_rows(life)} lifecycle row(s) carry a vocabulary status, "
              f"{checked} claim(s) checked")
        for k, n, claimed, actual in bad:
            print(f"  DISAGREE  KNOWLEDGE {k} cites LIFECYCLE {n}: says {claimed}, row says {actual}")
        print("CLEAN" if not bad else f"{len(bad)} disagreement(s) - read both cells, the row wins")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
