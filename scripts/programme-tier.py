#!/usr/bin/env python3
"""programme-tier - a programme's `tier:` line has to agree with the programme's own record.

His words, 2026-12-07 02:00:44: «فكك من الويب 3 اليومين دول» - drop web3 for now. The row that
contradicted him was not a decision anyone made on purpose. `programmes/okx/STATE.md` opened with
`tier: live` while section 0 of the same file said the target was closed NO-GO on 2026-12-07. The
header is what the index, the board and a lane read first, so a header that disagrees with the body
is a programme that reads as live and is not - which is the same failure as a number that was never
measured.

Two refusals:

  * a programme whose body records a dated close and whose `tier:` line does not say `closed`;
  * a programme on the web3 list whose `tier:` says `live` and whose record carries no dated line
    lifting the park he set on 2026-12-07 (`park lifted YYYY-MM-DD`).

    python3 scripts/programme-tier.py --repo .      # exit 0 clean, 1 refused, 2 nothing to judge
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile

TIER = re.compile(r"`tier:\s*([^`]+)`")
CLOSED_BODY = re.compile(r"(?im)^#{1,3}\s.*\bclosed\b\s+20\d\d-\d\d-\d\d")
PARK_LIFTED = re.compile(r"(?i)park lifted\s+20\d\d-\d\d-\d\d")

# Programmes whose target is a web3 protocol or a web3 programme's own surface. The list is written
# here rather than derived, because a protocol's tier is a fact about the target and not about a file.
WEB3 = {"okx", "ssv", "ankr"}


def tier_of(text):
    m = TIER.search(text)
    return m.group(1).strip() if m else None


def judge(root):
    files = sorted(glob.glob(os.path.join(root, "programmes", "*", "STATE.md")))
    refusals = []
    debt = []
    for path in files:
        slug = os.path.basename(os.path.dirname(path))
        text = open(path, encoding="utf-8").read()
        tier = tier_of(text)
        if tier is None:
            debt.append(slug)
            continue
        low = tier.lower()
        if CLOSED_BODY.search(text) and low != "closed":
            m = CLOSED_BODY.search(text)
            refusals.append((slug, "the body records `%s` and the header says `tier: %s`"
                             % (m.group(0).strip("# ").strip(), tier)))
        if slug in WEB3 and low.startswith("live") and not PARK_LIFTED.search(text):
            refusals.append((slug, "a web3 programme reads `tier: live` and no dated line in the record "
                                   "lifts his park of 2026-12-07 02:00:44 («فكك من الويب 3 اليومين دول»)"))
    return files, refusals, debt


def prove():
    """Plant each defect and require the refusal, then the control. Exit 1 if any case stops holding."""
    cases = []

    def run(tree):
        return subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", tree],
                              capture_output=True, text=True).returncode

    def write(tree, slug, body):
        d = os.path.join(tree, "programmes", slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "STATE.md"), "w", encoding="utf-8").write(body)

    with tempfile.TemporaryDirectory() as t1:
        write(t1, "okx", "`tier: live`\n\n## 0. Closed 2026-12-07 - NO-GO\n")
        cases.append(("a header that says live above a dated close", run(t1) == 1))
    with tempfile.TemporaryDirectory() as t2:
        write(t2, "okx", "`tier: closed`\n\n## 0. Closed 2026-12-07 - NO-GO\n")
        cases.append(("the corrected header", run(t2) == 0))
    with tempfile.TemporaryDirectory() as t3:
        write(t3, "ssv", "`tier: live`\n\n## IN FLIGHT\n")
        cases.append(("a web3 programme live with no dated park lift", run(t3) == 1))
    with tempfile.TemporaryDirectory() as t4:
        write(t4, "ssv", "`tier: live`\n\npark lifted 2026-12-09\n")
        cases.append(("a web3 programme live with a dated park lift", run(t4) == 0))
    bad = [name for name, ok in cases if not ok]
    for name, ok in cases:
        print("  %s: %s" % ("holds" if ok else "BROKEN", name))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()
    if a.prove:
        rc = prove()
        if rc:
            print("REFUSED: a planted case above is no longer refused")
            return rc
    files, refusals, debt = judge(a.repo)
    if not files:
        print("no programmes/*/STATE.md to judge")
        return 2
    if refusals:
        print("REFUSED: %d programme(s) whose tier line disagrees with the programme's own record" % len(refusals))
        for slug, why in refusals:
            print("  programmes/%s/STATE.md - %s" % (slug, why))
        return 1
    print("clean: %d programme(s), every tier line agrees with the record under it" % len(files))
    if debt:
        print("  %d with no tier line at all, counted and not refused (a missing line is a gap, not a "
              "contradiction): %s" % (len(debt), ", ".join(debt)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
