#!/usr/bin/env python3
"""operating-rules - every lane brief has to name `_shared/OPERATING-RULES.md`.

The owner said on 2026-12-09 that the rules have to live where a fresh session reads them, because when they
are forgotten the work goes random. A rule that is written down and read by nobody is the same failure, so
this is the refusal: a `programmes/*/LANE-BRIEF.md` that does not name the rules file is a brief a lane can
work from without ever meeting them.

    python3 scripts/operating-rules.py --repo .             # report, exit 0
    python3 scripts/operating-rules.py --repo . --strict    # exit 1 on a brief that does not name it

Exit: 0 every brief names it, 1 a brief does not (with --strict), 2 nothing to judge. The rules file being
absent is a defect in both modes: it is the subject of the check, not a coverage question.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

RULES = os.path.join("_shared", "OPERATING-RULES.md")
BRIEF_GLOB = os.path.join("programmes", "*", "LANE-BRIEF.md")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="operating-rules")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 on a lane brief that does not name the rules file")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    if not os.path.isfile(os.path.join(root, RULES)):
        print("operating-rules/1  RED  %s is not in this tree, so no brief can point at the rules it is judged by"
              % RULES)
        return 1
    briefs = sorted(glob.glob(os.path.join(root, BRIEF_GLOB)))
    if not briefs:
        print("operating-rules/1  NOT MEASURABLE  no %s to judge" % BRIEF_GLOB)
        return 2
    missing = []
    for path in briefs:
        text = open(path, encoding="utf-8", errors="replace").read()
        if "_shared/OPERATING-RULES.md" not in text:
            missing.append(os.path.relpath(path, root))
    if not missing:
        print("operating-rules/1  CLEAN  %d brief(s), every one names %s" % (len(briefs), RULES))
        return 0
    print("operating-rules/1  DEFECTS (%d of %d)" % (len(missing), len(briefs)))
    for rel in missing:
        print("  %s: does not name %s, so a lane works from it without meeting the rules" % (rel, RULES))
    return 1 if a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
