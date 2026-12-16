#!/usr/bin/env python3
"""row-prose-claims - a terminal row whose next action describes live work.

Three witnesses from 2026-12-10, all the same shape: a sentence that was true when written, still printed in the
present tense after the thing it described had ended.

  1. A security document reasoned from "never public" about a repository that had been public for 7h54m.
  2. `_shared/LIFECYCLE.md` said the pack stage's proof was refused by `measure`, which the loop carries advisory.
  3. `scripts/gen-swisscom-board.py` printed, on every regeneration, that SW-M-AZ-01 "was closed ... and reopened at
     16:25 ... a board that lists it as closed is the defect this line exists to prevent" - after the row had been
     legitimately closed negative on a matched-path control. The generator was instructing the next reader to treat
     the correct state as the defect.

The first is checked by `state-source` (a state names its evidence class). The second by `lifecycle-claims` (a stage's
enforcement is checked against the loop). This is the third: a row's state word and the prose beside it must agree
about whether the row is still being worked.

**The rule.** A row whose state is terminal - `negative`, `out-of-scope`, `unmeasurable-by-design` - may not carry a
next action that describes work in progress. The vocabulary is listed rather than inferred: "measuring it now", "is
measuring", "re-measuring", "a lane is", "re-read:", "re-open", and a next action that opens with "run:".

**What it does not do.** It does not judge whether a next action is any good, and it says nothing about a row that is
open with prose saying it is closed - the matrix owns the state word, and a row's own cell disagreeing with its lane's
prose is a reading, not a rule.

    python3 scripts/row-prose-claims.py --repo .                 # exit 1 on any defect
    python3 scripts/row-prose-claims.py --repo . --prove         # four cases first, then the board
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile

BOARD = os.path.join("programmes", "swisscom", "BOARD.md")
TERMINAL = ("negative", "out-of-scope", "unmeasurable-by-design")
# "re-open" is deliberately absent: "recorded so it is not re-opened" is a correct sentence about a closed row, and a
# gate that reds on a correct sentence is the defect it was built to catch. The markers below cannot be negated.
LIVE = ("measuring it now", "is measuring", "re-measuring", "a lane is", "re-read:")
LIVE_PREFIX = ("run:",)


def rows_of(text):
    """(row id, lane, state, next action) for every row of the board's Rows table."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip().lower().startswith("| row | lane | state |") and "next action" in line.lower():
            start = i + 2
            break
    if start is None:
        return None
    out = []
    for line in lines[start:]:
        if not line.strip().startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        out.append((cells[0].strip("`"), cells[1], cells[2], cells[4]))
    return out


def defects_in(text):
    rows = rows_of(text)
    if rows is None:
        return None
    bad = []
    for row, lane, state, nxt in rows:
        word = state.split(" - ")[0].strip().lower()
        if word not in TERMINAL:
            continue
        low = nxt.lower()
        hit = next((m for m in LIVE if m in low), None)
        if hit is None and low.strip().startswith(LIVE_PREFIX):
            hit = "run:"
        if hit:
            bad.append("`%s` (%s, %s): the state is terminal and the next action says work is in progress - %r in %r"
                       % (row, lane, word, hit, nxt[:90]))
    return bad, len(rows)


# ---------------------------------------------------------------- proof

CASES = [
    ("a terminal row whose prose says a lane is measuring it refuses", False,
     "| row | lane | state | gate | next action |\n| --- | --- | --- | --- | --- |\n"
     "| `SW-M-AZ-01` | object-access | negative | GATE: passes | re-read: the verdict was withdrawn at 16:25 and a lane "
     "is measuring it now |\n"),
    ("a terminal row whose prose opens with run: refuses", False,
     "| row | lane | state | gate | next action |\n| --- | --- | --- | --- | --- |\n"
     "| `SW-M-AS-01` | identity-session | negative | GATE: passes | run: Authentication: session lifecycle |\n"),
    ("a terminal row held with its verdict landed passes", True,
     "| row | lane | state | gate | next action |\n| --- | --- | --- | --- | --- |\n"
     "| `SW-M-IF-03` | infra | negative | GATE: passes | held: Object storage - basic (verdict landed, do not re-run) |\n"),
    ("an open row whose prose says run: passes", True,
     "| row | lane | state | gate | next action |\n| --- | --- | --- | --- | --- |\n"
     "| `SW-M-AS-01` | identity-session | unmeasured | no GATE line | run: Authentication: session lifecycle |\n"),
]


def prove():
    held = passed = 0
    for label, expect_clean, board in CASES:
        tmp = tempfile.mkdtemp(prefix="row-prose-claims-")
        try:
            os.makedirs(os.path.join(tmp, os.path.dirname(BOARD)))
            open(os.path.join(tmp, BOARD), "w", encoding="utf-8").write(board)
            got = defects_in(open(os.path.join(tmp, BOARD), encoding="utf-8").read())
            assert got is not None, "the case's board did not parse"
            bad, _ = got
            held += 1
            ok = (not bad) if expect_clean else bool(bad)
            print("  case %d: %-58s %s" % (held, label, "held" if ok else "DID NOT HOLD"))
            if not ok:
                print("           defects: %s" % (bad or "none"))
            passed += 1 if ok else 0
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("row-prose-claims  PROVEN  %d of %d case(s)" % (passed, held))
    return passed == held


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true")
    ap.add_argument("--prove-only", action="store_true")
    args = ap.parse_args()
    if args.prove or args.prove_only:
        if not prove():
            print("row-prose-claims  FAIL  a planted case did not hold")
            return 1
        if args.prove_only:
            return 0
    path = os.path.join(args.repo, BOARD)
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as exc:
        print("row-prose-claims  NOT MEASURED  cannot read %s (%s)" % (BOARD, exc))
        return 3
    got = defects_in(text)
    if got is None:
        print("row-prose-claims  NOT MEASURED  no Rows table in %s - the board was not parsed, so nothing was judged"
              % BOARD)
        return 3
    bad, n = got
    if bad:
        for d in bad:
            print("  " + d)
        print("row-prose-claims  FAIL  %d row(s) of %d" % (len(bad), n))
        return 1
    print("row-prose-claims  CLEAN  %d row(s): no terminal row describes work in progress" % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
