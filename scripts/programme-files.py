#!/usr/bin/env python3
"""programme-files - a programme directory without its scope, exclusions and lifecycle files is red.

Found on 2026-12-09 by the external-programmes lane: `programmes/perlego/` carried no SCOPE.md, no
EXCLUSIONS.md and no LIFECYCLE.md, so a row could exist in the queue while the files it points at did not. The
consequence is not cosmetic - the queue's class cell has no vocabulary to draw from and the scope line has no
file behind it - and it is the same failure he named at 04:17: a thing that exists in the shape of a row and is
never actually read.

The refusal belongs on the directory, not on the row: a row that lacks a value is a formatting problem, and a
directory that lacks the file is a programme nobody can work from.

    python3 scripts/programme-files.py --repo . --strict

Exit: 0 every programme directory carries the three files (or the gap is named debt), 1 one does not, 2 there is
no programmes/ directory to judge. `scripts/programme_files_allow.txt` names, per programme, the files it owes
today: the debt is printed on every run so it is visible rather than silent, and a line whose file has since
been written is red so the list cannot quietly become a place where a programme hides.
"""
from __future__ import annotations

import argparse
import os
import sys

REQUIRED = ["SCOPE.md", "EXCLUSIONS.md", "LIFECYCLE.md"]
ALLOW = os.path.join("scripts", "programme_files_allow.txt")


def read_allow(root):
    """slug -> set of files excused, from `slug FILE FILE ...` lines."""
    path = os.path.join(root, ALLOW)
    if not os.path.isfile(path):
        return {}
    out = {}
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        out[parts[0]] = set(parts[1:])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="programme-files")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        print("programme-files/1  NOT MEASURABLE  there is no programmes/ in this tree")
        return 2
    allow = read_allow(root)
    slugs = sorted(s for s in os.listdir(base)
                   if os.path.isdir(os.path.join(base, s)) and not s.startswith("_"))
    if not slugs:
        print("programme-files/1  NOT MEASURABLE  programmes/ holds no programme directory")
        return 2
    bad, debt, clean = [], [], []
    for slug in slugs:
        d = os.path.join(base, slug)
        missing = [f for f in REQUIRED if not os.path.isfile(os.path.join(d, f))]
        excused = allow.get(slug, set())
        owed = [f for f in missing if f not in excused]
        stale = sorted(f for f in excused if f not in missing)
        if owed:
            bad.append((slug, owed))
        elif stale:
            bad.append((slug, ["%s (written, so drop it from %s)" % (", ".join(stale), ALLOW)]))
        elif missing:
            debt.append((slug, missing))
        else:
            clean.append(slug)
    for slug, owed in bad:
        print("programme-files/1  RED  programmes/%s is missing %s" % (slug, ", ".join(owed)))
    for slug in sorted(set(allow) - set(slugs)):
        print("programme-files/1  RED  %s is named in %s but has no programme directory" % (slug, ALLOW))
    status = "RED" if (bad or set(allow) - set(slugs)) else "CLEAN"
    print("programme-files/1  %s  %d of %d programme directories carry SCOPE.md, EXCLUSIONS.md and "
          "LIFECYCLE.md (%d with named debt)"
          % (status, len(clean), len(slugs), len(debt)))
    if debt:
        print("programme-files/1  DEBT  %s"
              % ", ".join("%s(%s)" % (s, "/".join(f.split(".")[0] for f in fs)) for s, fs in debt))
    if status != "RED":
        return 0
    return 1 if a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
