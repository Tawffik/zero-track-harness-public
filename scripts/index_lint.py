#!/usr/bin/env python3
"""
Schema check for programmes/_INDEX.md.

The index is the source of truth for every target, project, idea, report, dossier, tool and open decision, and the
Notion board is generated from it. Nothing checked its rows, so a dropped pipe, a missing state or an "in progress"
could sit in the source and be published to the board that he actually opens.

This lints the file itself, not the programmes: the coverage gate (scripts/zt_gate.py) only sees the 22 folders that
have a STATE.md, and most of the index is not one of those.

Usage:
  python3 scripts/index_lint.py --repo /path/to/bounty-targets

Exit codes: 0 clean, 1 defects found, 2 usage error.
"""

from __future__ import annotations

import argparse
import os
import re
import sys

# The six states, from section 1 of the index itself. "There is no 'in progress'."
STATES = {"live", "blocked", "parked", "quiet", "dead", "delivered"}
MOVES = {"his", "ours", "none"}
# Words that mean a row is describing activity instead of a state.
BANNED = ["in progress", "ongoing", "wip", "tbd", "to be decided", "on hold"]

SEP = re.compile(r"^:?-{3,}:?$")


COUNT_CLAIM = re.compile(
    r"\b\d+\s+(?:numbered\s+|operating\s+|total\s+|tracked\s+|live\s+)?"
    r"(?:rules|rows|files|candidates|primitives|projects|documents)\b",
    re.I)


def cells(line: str):
    """Split a markdown table row on pipes that are not escaped."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    out, cur, i = [], "", 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if ch == "|":
            out.append(cur.strip())
            cur = ""
            i += 1
            continue
        cur += ch
        i += 1
    out.append(cur.strip())
    return out


def tables(lines):
    """Yield (header_line_no, headers, [(line_no, cells), ...]) for every markdown table."""
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("|") and i + 1 < len(lines) and SEP.match(
                (cells(lines[i + 1])[0] if cells(lines[i + 1]) else "")):
            headers = cells(line)
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append((j + 1, cells(lines[j])))
                j += 1
            yield i + 1, headers, rows
            i = j
            continue
        i += 1


def col(headers, *names):
    for idx, h in enumerate(headers):
        hl = h.lower().strip("*` ")
        for n in names:
            if n == hl or n in hl:
                return idx
    return None


def norm(s: str) -> str:
    # Backticks are kept on purpose: `tiktok` the programme and "TikTok" the channel are two different entries.
    return re.sub(r"[*_ ]+", " ", s).strip().lower()


def main(argv):
    ap = argparse.ArgumentParser(prog="index_lint")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)

    path = os.path.join(a.repo, "programmes", "_INDEX.md")
    if not os.path.isfile(path):
        print(f"::error::no {path}: this checkout is not the estate", file=sys.stderr)
        return 2
    lines = open(path, encoding="utf-8").read().splitlines()
    print(f"index-lint/1  file:programmes/_INDEX.md  lines:{len(lines)}")

    defects, rows_checked, entry_tables = [], 0, 0
    seen_entries = {}

    for header_no, headers, rows in tables(lines):
        width = len(headers)
        si = col(headers, "state")
        ni = col(headers, "next action")
        mi = col(headers, "move")
        ei = col(headers, "evidence")
        mi_money = col(headers, "money")
        entry_i = col(headers, "entry")
        is_entry_table = si is not None
        if is_entry_table:
            entry_tables += 1

        for line_no, row in rows:
            if all(c in ("", "-") for c in row):
                continue
            rows_checked += 1
            where = f"line {line_no}"
            if len(row) != width:
                defects.append((where, "cells", f"{len(row)} cells in a {width}-column table "
                                               f"(header at line {header_no}): a pipe inside a code span shifts "
                                               f"every column after it"))
                continue
            if not is_entry_table:
                continue
            joined = " | ".join(row)
            for m in COUNT_CLAIM.finditer(joined):
                defects.append((where, "stale-count",
                                f'a hand-maintained count ("{m.group(0)}") in a description cell: it goes stale '
                                f'silently the moment the described file changes, and this row already said 17 '
                                f'operating rules when the file held 63. Derive it or drop it'))
            for bad in BANNED:
                if bad in joined.lower():
                    defects.append((where, "wording", f'"{bad}" is activity, not a state or a next action'))
            name = row[entry_i] if entry_i is not None else row[0]
            key = norm(name)
            if key and key not in ("entry",):
                if key in seen_entries:
                    defects.append((where, "duplicate", f"`{name}` already appears at line {seen_entries[key]}"))
                else:
                    seen_entries[key] = line_no
            state = row[si].strip("*` ").lower()
            if state not in STATES:
                defects.append((where, "state", f"`{name}` has state `{state}`, which is not one of the six"))
            if ni is not None:
                nxt = row[ni].strip()
                if not nxt or nxt in ("-", "—", "n/a"):
                    defects.append((where, "next action", f"`{name}` has no next action"))
            if mi is not None:
                mv = row[mi].strip("*` ").lower()
                if mv not in MOVES:
                    defects.append((where, "move", f"`{name}` has move `{mv}`, which is not his/ours/none"))
            if ei is not None and not row[ei].strip():
                defects.append((where, "evidence", f"`{name}` has no evidence link"))
            if mi_money is not None and not row[mi_money].strip():
                defects.append((where, "money", f"`{name}` has an empty money cell: write `not recorded` rather "
                                                f"than leaving it blank"))

    if defects:
        by_rule = {}
        for where, rule, why in defects:
            by_rule.setdefault(rule, []).append((where, why))
        print(f"\nDEFECTS in programmes/_INDEX.md ({len(defects)} across {len(by_rule)} rules)")
        for rule in sorted(by_rule):
            print(f"\n  [{rule}]")
            for where, why in by_rule[rule]:
                print(f"    {where}: {why}")
        print(f"\n{rows_checked} rows checked in {entry_tables} entry tables. "
              f"Fix the row, not the linter: this file is the source, and the board is generated from it.")
        return 1

    print(f"CLEAN - {rows_checked} rows checked in {entry_tables} entry tables: every row has one of the six states, "
          f"a next action, a move, evidence and a money cell, and no row is described as activity.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
