#!/usr/bin/env python3
"""target-analysis - a target that has no written map is red, the same way a finding without a citation is red.

His instruction on 2026-12-09 (04:15:53, `audio-1fb91a3c.ogg`): no testing work on a target without a written
map for it, and the map has an order - structure, data flow, objects and identities, the classes the target
supports, advanced techniques per class, then the attack plan ordered by what the programme pays for, with a
search of the disclosed-report corpus for the same bug before any attack is built.

His instruction at 04:17:19 (Telegram voice `82399221`, `audio-044d4dde.ogg`) adds the recon layer under it:
hidden endpoints, assets, fuzzing, the data layer, OSINT, and the join - each with its artifact, and the join is
the artifact the other five feed. A phase with no artifact does not pass, and the join is not a summary.

This is the mechanical half of both. `_shared/TARGET-ANALYSIS.md` is the method; the convention is
`programmes/<slug>/TARGET-ANALYSIS.md`, and this refuses a programme that has started work (it has an attempt
file) and has no analysis file, an analysis file that lacks any of the thirteen sections, a section with a
heading and nothing under it, a phase section that does not name its artifact, or a duplicate check with no
dated line.

    python3 scripts/target-analysis.py --repo . --strict

Exit: 0 every programme with attempts has a complete analysis file, 1 one does not (or a debt line names a
programme that no longer owes one), 2 nothing to judge - no programme has an attempt file, which is not a pass.
A programme listed in `scripts/target_analysis_allow.txt` is counted as debt and named in the output, so the
gap is visible without stopping every other lane on the same day the rule was written.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

# The seven steps of the analysis, then the six recon phases that feed it. Both in his order.
STEPS = [
    "## Structure",
    "## Data flow",
    "## Objects and identities",
    "## Classes the target supports",
    "## Advanced techniques",
    "## Duplicate check",
    "## Attack plan",
]
PHASES = [
    "## Hidden endpoints",
    "## Assets",
    "## Fuzzing",
    "## Data layer",
    "## OSINT",
    "## The join",
]
SECTIONS = STEPS + PHASES
DATE = re.compile(r"20\d\d-\d\d-\d\d")
ALLOW = os.path.join("scripts", "target_analysis_allow.txt")


def read_allow(root):
    path = os.path.join(root, ALLOW)
    if not os.path.isfile(path):
        return set(), []
    lines = []
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line.split()[0])
    return set(lines), lines


def section_body(text, heading):
    """What sits under `heading`, or None when the heading is absent."""
    m = re.search(r"^" + re.escape(heading) + r"\s*$", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def judge(text):
    """The one thing wrong with this analysis file, in the words of the method, or None."""
    gaps = [s for s in SECTIONS if section_body(text, s) is None]
    if gaps:
        return "is missing %s" % ", ".join(gaps)
    for s in SECTIONS:
        if not section_body(text, s).strip():
            return "has a `%s` heading with nothing under it, and a section with a heading and no content is " \
                   "not a section" % s.lstrip("# ").strip()
    for s in PHASES:
        if "artifact" not in section_body(text, s).lower():
            return "has a `%s` phase with no artifact line, and a phase with no artifact does not pass" \
                   % s.lstrip("# ").strip()
    dup = section_body(text, "## Duplicate check")
    if not DATE.search(dup):
        return "has a `## Duplicate check` with no dated line, so nobody can tell when it was searched or what " \
               "it found"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="target-analysis")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        print("target-analysis/1  NOT MEASURABLE  there is no programmes/ in this tree")
        return 2
    allow, _ = read_allow(root)
    owing, done, debt, bad = [], [], [], []
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        if not os.path.isdir(d):
            continue
        attempts = glob.glob(os.path.join(d, "attempts", "*.md"))
        if not attempts:
            continue
        owing.append(slug)
        if slug in allow:
            debt.append(slug)
            continue
        path = os.path.join(d, "TARGET-ANALYSIS.md")
        if not os.path.isfile(path):
            bad.append((slug, "has %d attempt file(s) and no TARGET-ANALYSIS.md" % len(attempts)))
            continue
        why = judge(open(path, encoding="utf-8", errors="replace").read())
        if why:
            bad.append((slug, "TARGET-ANALYSIS.md " + why))
        else:
            done.append(slug)
    if not owing:
        print("target-analysis/1  NOT MEASURABLE  no programme in this tree has an attempt file, so no target "
              "owes a map")
        return 2
    stale = sorted(allow - set(owing))
    for slug, why in bad:
        print("target-analysis/1  RED  %s %s" % (slug, why))
    for slug in stale:
        print("target-analysis/1  RED  %s is listed in %s but has no attempt file, so it no longer owes an "
              "analysis; drop the line rather than leaving debt nobody can pay" % (slug, ALLOW))
    status = "RED" if (bad or stale) else "CLEAN"
    print("target-analysis/1  %s  %d of %d programme(s) with attempts carry a complete analysis file, "
          "%d section(s) each (%d in debt)"
          % (status, len(done), len(owing), len(SECTIONS), len(debt)))
    if debt:
        print("target-analysis/1  DEBT  %s - analysis file owed, listed in %s" % (", ".join(debt), ALLOW))
    if status != "RED":
        return 0
    return 1 if a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
