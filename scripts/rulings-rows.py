#!/usr/bin/env python3
"""Every rule has a row in `_shared/HIS-RULINGS.md`, and every row points at a rule that exists.

`_shared/HIS-RULINGS.md` is the file that says, rule by rule, whether anything refuses a relapse. It is only
worth that if a rule cannot be added without a row: on 2026-12-09 four rules were written at 21:00 and the
counts line went on saying 21 rows, which is the drift this gate exists to make impossible.

What it refuses:
  - a rule in `_shared/OWNER-RULES.md` that no row of `_shared/HIS-RULINGS.md` names, unless the number is
    recorded debt in `scripts/rulings_rows_allow.txt`;
  - a row that names a rule number no heading defines, because a citation to a rule that does not exist reads
    as a covered rule;
  - a number in the allow-list that has since gained a row, because the list is debt and debt is paid down.

It does not judge the status a row claims. `enforced` is proved by a gate refusing a seeded defect in
`scripts/zt_selftest.py`, and nothing else.

    python3 scripts/rulings-rows.py --repo .
"""
import argparse
import os
import re
import sys

HEADING = re.compile(r"^\*\*(\d{1,2})\.\s*(.+?)\*\*\s*$")
ROW = re.compile(r"^\| \d+ \|")
CITE = re.compile(r"rule\s+(\d{1,2})((?:\s*(?:,|and)\s*\d{1,2})*)")
ALLOW = os.path.join("scripts", "rulings_rows_allow.txt")


def rules(path):
    out = []
    for line in open(path, encoding="utf-8"):
        m = HEADING.match(line.strip())
        if m:
            out.append(m.group(1))
    return out


def rows(path):
    """(row number, set of rule numbers it cites) for every table row."""
    out = []
    for line in open(path, encoding="utf-8"):
        if not ROW.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cited = set()
        for cell in cells[1:3]:
            for m in CITE.finditer(cell):
                cited.add(m.group(1))
                for n in re.findall(r"\d{1,2}", m.group(2) or ""):
                    cited.add(n)
        out.append((cells[0], cited))
    return out


def allow(path):
    if not os.path.exists(path):
        return []
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = args.repo
    rule_path = os.path.join(root, "_shared", "OWNER-RULES.md")
    row_path = os.path.join(root, "_shared", "HIS-RULINGS.md")
    for p in (rule_path, row_path):
        if not os.path.exists(p):
            print("rulings-rows/1  REFUSED  %s is not there" % p)
            return 1
    numbers = rules(rule_path)
    table = rows(row_path)
    covered = set()
    for _n, cited in table:
        covered |= cited
    debt = allow(os.path.join(root, ALLOW))
    defects = []

    for n in sorted(set(covered) - set(numbers), key=int):
        who = [r for r, cited in table if n in cited]
        defects.append("row %s cites rule %s, which no heading in `_shared/OWNER-RULES.md` defines"
                       % (",".join(who), n))

    for n in sorted(set(numbers) - covered, key=int):
        if n not in debt:
            defects.append("rule %s has no row in `_shared/HIS-RULINGS.md` and is not recorded debt: a rule "
                           "with no row is a rule nobody has asked whether anything refuses" % n)

    for n in sorted(debt, key=int):
        if n in covered:
            defects.append("rule %s is in %s and has a row now: remove it, the list only shrinks" % (n, ALLOW))
        if n not in numbers:
            defects.append("rule %s is in %s and is not a rule any more: remove it" % (n, ALLOW))

    if defects:
        print("rulings-rows/1  DEFECTS (%d)" % len(defects))
        for d in defects:
            print("  " + d)
        return 1
    print("rulings-rows/1  CLEAN  %d rule(s), %d row(s), every rule either has a row or is one of %d recorded "
          "debts, and every row points at a rule that exists" % (len(numbers), len(table), len(debt)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
