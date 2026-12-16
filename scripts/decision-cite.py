#!/usr/bin/env python3
"""decision-cite - a commit message that says a decision was made cites where it was made, or says the citation is owed.

Why. On 2026-12-15 commit `e02a215` said "The 15:41 decision parked everything except Cloudinary for a month",
wrote a `tier: dormant` line into 40 programme STATE.md files, and cited a ruling that exists nowhere in the tree:
no daily entry, no directive row, no message id. At 00:17 on 2026-12-16 he said "احا مقولتش حاجه" - he did not say
anything - and the declaration was reverted in `066ca7e2`. The decision was asserted inside the commit that
implemented it, so the only surviving evidence of the ruling was the thing acting on it.

Rule 81 names the milder version of this: a decision that exists only in a chat has not been recorded. This is the
worse one, a decision invented and then recorded as his. Rule 85 says a rule with no gate is a defect, and this one
had already cost 41 files.

What it checks, and only this. A message that asserts a decision - "decision", "ruling", "he decided", "his word",
"per his", "he said", "he asked", or the Arabic equivalents - must carry one of three things:
  * a message id: six or more digits, or an `01M...` ULID, which is the id space the owner record uses;
  * a path to a directive or rule row: OWNER-DIRECTIVES.md, OWNER-RULES.md, OWNER-WORDS, OWNER-CORRECTIONS.md,
    OWNER-CONTEXT.md or _shared/DAILY/;
  * an explicit statement that the id is owed or absent, within a line of the words "message id".
The third is deliberate. A lane that has the decision second-hand and says so is honest, and a guard that refused
it would teach people to drop the honest sentence. The defect is asserting a decision silently, not admitting a
gap. What the check does NOT do is judge whether a cited id is real: that is the part a lane can fake and a check
cannot settle. Cite, or say it is owed.

It reads commits, not the working tree. `push.py` calls it with the range it is about to send.

    python3 scripts/decision-cite.py --repo .                        # judge origin/main..HEAD
    python3 scripts/decision-cite.py --repo . --range a..b
    python3 scripts/decision-cite.py --selftest                      # planted messages, no repo touched

Exit: 0 every decision asserted in the range carries a citation or an owed declaration, 1 one does not,
3 CANNOT CHECK: not a repository, or the range could not be resolved - a 3 is not a pass.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

# A cue must be a standalone phrase, not part of a compound: "invented-decision" and "decision-cite.py" are names, not
# assertions, and the first version of this list refused an honest commit over the hyphen in "invented-decision". A
# guard that cries wolf gets switched off, so the boundary is spelled out rather than left to \b, which treats a
# hyphen as a word edge.
_EN = ("decision", "ruling", "he decided", "his word", "per his", "he said", "he asked", "his instruction",
       "his ruling")
CUES = [r"(?<![\w-])" + re.escape(c) + r"(?![\w-])" for c in _EN] + ["قرار", "حكم", "كلامه", "قال "]
CUE_RE = re.compile("|".join(CUES), re.IGNORECASE)

# What counts as a citation. The id space the owner record uses: six-plus digits (Telegram message ids) or an 01M ULID.
ID_RE = re.compile(r"(?<![0-9a-f])(?:[0-9]{6,}|01M[0-9A-Z]{20,})(?![0-9a-f])")
DIRECTIVE_RE = re.compile(r"(OWNER-DIRECTIVES\.md|OWNER-RULES\.md|OWNER-WORDS|OWNER-CORRECTIONS\.md|"
                          r"OWNER-CONTEXT\.md|_shared/DAILY/|DAILY/[0-9]{4}-[0-9]{2}-[0-9]{2}\.md)")
# "message id ... owed" on one line, either order, within a line. The admission is what makes an honest second-hand
# commit passable; it is also the sentence a reader can act on.
OWED_RE = re.compile(r"(message[- ]id[^\n]{0,120}(owed|not in|absent|none|unavailable|unknown))|"
                     r"((owed|no message[- ]id|id is owed)[^\n]{0,60}message[- ]id)", re.IGNORECASE)

# A sentence that says no decision was made is not an assertion. Kept narrow on purpose: it must negate in the same
# line as the cue.
NEGATION_RE = re.compile(r"(no decision|not a decision|did not (decide|say)|never (decided|said)|"
                         r"no ruling|not his|dormant NOT applied)", re.IGNORECASE)


def git(root: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def judge(message: str) -> tuple[bool, str]:
    """(passes, reason). A message passes unless it asserts a decision with none of the three citations."""
    lines = message.splitlines()
    asserted = [ln for ln in lines if CUE_RE.search(ln) and not NEGATION_RE.search(ln)]
    if not asserted:
        return True, "no decision is asserted"
    # The citation is looked for on the flattened message, because a message wraps: "His message" / "id for that line
    # is owed" is one sentence to a reader and two lines to a line-wise regex, and a guard that refuses an honest
    # commit because of a newline is a guard people switch off.
    flat = " ".join(message.split())
    if ID_RE.search(flat):
        return True, "cites a message id"
    if DIRECTIVE_RE.search(flat):
        return True, "cites a directive or rule path"
    if OWED_RE.search(flat):
        return True, "says the message id is owed"
    return False, ("asserts a decision and cites no message id, no directive row, and does not say the id is owed: "
                   + asserted[0].strip()[:160])


def main() -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--range", default="origin/main..HEAD")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        cases = [
            ("the planted failure: a decision with no citation",
             'dormant pass: 43 programmes declared dormant\n\nThe 15:41 decision parked everything except Cloudinary '
             'for a month.\n', False),
            ("a decision citing a message id", 'rules: the 15:41 decision parked everything\n\nid 142976211\n', True),
            ("a decision citing a directive row", 'rules: the 15:41 decision is recorded in OWNER-DIRECTIVES.md\n',
             True),
            ("a decision whose id is owed", 'record: he said work a couple of targets to the end\n\nHis message id for '
             'that line is not in the relay and is owed.\n', True),
            ("an Arabic assertion with no citation", 'قرار: التارجت متوقف\n', False),
            ("a negation is not an assertion", 'revert: the 15:41 decision was not his and no decision was made\n', True),
            ("no decision at all", 'lane-brief: a measured model with no twin is not "none"\n', True),
            ("a compound is not an assertion", 'failure log: the invented-decision row moves from NO GUARD to guarded, '
             'and decision-cite.py is the guard\n', True),
        ]
        bad = 0
        for name, msg, want in cases:
            got, why = judge(msg)
            ok = got == want
            print(f"  {'PASS' if ok else 'FAIL'} {name}: {why}")
            bad += 0 if ok else 1
        print(f"decision-cite selftest: {len(cases)} case(s), {bad} failed")
        return 0 if bad == 0 else 1

    if git(a.repo, "rev-parse", "--git-dir").returncode != 0:
        print("CANNOT CHECK: not a git repository", file=sys.stderr)
        return 3
    revs = git(a.repo, "rev-list", a.range)
    if revs.returncode != 0:
        print(f"CANNOT CHECK: the range {a.range} did not resolve: {revs.stderr.strip()[:200]}", file=sys.stderr)
        return 3
    shas = revs.stdout.split()
    if not shas:
        print(f"decision-cite: no commit in {a.range}, nothing to judge")
        return 0
    bad = []
    for sha in shas:
        msg = git(a.repo, "log", "-1", "--pretty=%B", sha).stdout
        ok, why = judge(msg)
        if not ok:
            bad.append((sha[:8], why))
        else:
            print(f"  ok       {sha[:8]}  {why}")
    if bad:
        for sha, why in bad:
            print(f"REFUSED  {sha}  {why}")
        print("decision-cite: a commit asserts a decision and does not say where it was made. Cite the message id or "
              "the directive row, or say the id is owed; the check does not judge whether a cited id is real.")
        return 1
    print(f"decision-cite: every decision asserted in {a.range} says where it was made")
    return 0


if __name__ == "__main__":
    sys.exit(main())
