#!/usr/bin/env python3
"""attempt-verdict - a surface or a target is not closed without a control arm and the row that named the test.

Why this exists. `METHOD.md` holds both rules already: "An identical response is not a negative until a control
proves the request was processed", and "A route closing is not a lead closing" (D-18). On 2026-12-09 the Hubstaff
attempt counted 169 pages from a sitemap it never opened, probed three paths, and closed with "nothing left here
that can be tested without an account - which is where this target's anonymous work ends". Nothing refused it. The
knowledge was in the tree and nothing enforced it at the point of writing, which is the failure this gate is for.

What it judges, and deliberately not more. Of the 87 attempts in this tree, 73 mention a closure or a negative
somewhere and 56 of those mention a control. A rule that demanded a control on every closed verdict would red about
65 files, and a gate that reds honest work is one lanes learn to route around. So this gate judges only the claim
that closes a *surface or a target* - the claim that says the anonymous work is over - and it asks two things of it:

  1. a control arm that fired, because without one the refusal may be the transport answering rather than the
     application refusing;
  2. the row the test belongs to (`primitive:` or `map_row:`), because a closure with no row is a closure nobody
     can re-run;
  3. the falsifier, written down: the observation that would have killed the conclusion. A control proves the
     request was processed; a falsifier is what the result had to survive. Eight of the 87 attempts name one, and
     that number is why a surface gets declared over from a sitemap count.

A route-level negative is not judged here. That is D-18's business, not this gate's.

    python3 scripts/attempt-verdict.py --repo . --strict
    python3 scripts/attempt-verdict.py --repo . --prove

Exit: 0 clean, 1 a closure with no control or no row and --strict, 2 no attempt files to read. --prove plants five
cases first, including the two shapes that must NOT be refused, so a rule change that starts crying wolf turns this
red on the case written to see it.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile

# The claim that closes a surface or a target. Each pattern is a phrase that only appears when a lane is saying the
# work here is over; a route-level "closed negative" does not match any of them.
CLAIM = re.compile(
    r"nothing left|nothing else to test|nothing more to test|anonymous work ends|"
    r"no surface left|the surface is exhausted|surface exhausted|no further (?:test|work)|"
    r"target is exhausted|no surface remains",
    re.I,
)
# "not presented as exhaustive" is the opposite of a closure claim, and an estate that refuses honesty is worse
# than one that misses a closure. The negation is read from the characters immediately before the phrase.
NEGATED = re.compile(r"(?:not|never|no claim of|cannot be called)\s+(?:\w+\s+){0,3}$", re.I)

CONTROL = re.compile(r"\bcontrol\b", re.I)
# A file that says it ran no control must not pass the control test. Found by writing the Hubstaff correction: the
# corrected verdict names the missing control arm in order to explain itself, and a bare word match would have read
# that sentence as the evidence it was apologising for.
CONTROL_NEGATED = re.compile(r"(?:no|without|never|not|none|absent)\s+(?:\w+\s+){0,3}control", re.I)
ROW = re.compile(r"^(?:primitive|map_row)\s*:\s*\S", re.M)
# A falsifier is written one of three ways in this tree: a `falsifier:` or `kill:` line in the header, or the word
# with a sentence after it. Any of them counts; none of them is a phrase a lane writes by accident.
FALSIFIER = re.compile(r"^\s*(?:falsifier|kill)\s*:\s*\S", re.M)
FALSIFIER_PROSE = re.compile(r"falsifier[^.\n]{20,}", re.I)


def claims_closure(text):
    for m in CLAIM.finditer(text):
        before = text[max(0, m.start() - 40):m.start()]
        if NEGATED.search(before):
            continue
        return m.group(0)
    return None


def judge(path):
    """(claim, problems) for one attempt file."""
    text = open(path, encoding="utf-8").read()
    claim = claims_closure(text)
    if not claim:
        return None, []
    problems = []
    mentions = list(CONTROL.finditer(text))
    live = [m for m in mentions
            if not CONTROL_NEGATED.search(text[max(0, m.start() - 40):m.end()])]
    if not live:
        problems.append("closes a surface with no control arm: nothing shows the request reached the application "
                        "rather than the edge")
    if not ROW.search(text):
        problems.append("closes a surface with no row: no `primitive:` or `map_row:` line, so the test it closed "
                        "cannot be traced to the library")
    if not (FALSIFIER.search(text) or FALSIFIER_PROSE.search(text)):
        problems.append("closes a surface with no falsifier: nothing in the file says what observation would have "
                        "killed the conclusion, so the closure cannot be told from a search that gave up")
    return claim, problems


def attempts(root):
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        return []
    out = []
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug, "attempts")
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.endswith(".md"):
                    out.append(os.path.join(d, name))
    return out


def run(root, strict):
    files = attempts(root)
    if not files:
        print("attempt-verdict/1  NOT MEASURABLE  there is no programmes/*/attempts/ in this tree")
        return 2
    red, judged = [], 0
    for path in files:
        claim, problems = judge(path)
        if claim is None:
            continue
        judged += 1
        for p in problems:
            red.append((os.path.relpath(path, root), p))
    for rel, why in red:
        print("attempt-verdict/1  RED  %s  %s" % (rel, why))
    status = "RED" if red else "CLEAN"
    print("attempt-verdict/1  %s  %d attempt(s) read, %d close a surface or a target, %d problem(s)"
          % (status, len(files), judged, len(red)))
    if status == "RED":
        return 1 if strict else 0
    return 0


# --------------------------------------------------------------------------------------------------- proof

CLOSED_NO_CONTROL = """map_row: S2
primitive: C68
date: 2026-12-09

# Attempt: a public map

The map is 169 marketing pages and three path probes. No candidate, and nothing left here that can be tested
without an account, which is where this target's anonymous work ends.
"""

CLOSED_WITH_CONTROL = """map_row: S2
primitive: C68
date: 2026-12-09

# Attempt: a public map

Control: the same request with a known-live path answered 200 in the same session, so the 404s above are the
application refusing and not the edge dropping the request.

Falsifier: a path outside the sitemap answering 200 to an anonymous GET would have shown the inventory was
incomplete and the surface not closed. Nothing left here that can be tested without an account.
"""

CLOSED_NO_FALSIFIER = """map_row: S2
primitive: C68
date: 2026-12-09

# Attempt: a public map

Control: a known-live path answered 200 in the same session. Nothing left here that can be tested without an
account.
"""

CLOSED_NAMES_ITS_OWN_MISSING_CONTROL = """map_row: S2
primitive: C68
date: 2026-12-09

# Attempt: a public map

No control arm was run on any path, and the inventory is a sitemap. Nothing left here that can be tested without
an account.
"""

CLOSED_NO_ROW = """date: 2026-12-09

# Attempt: a public map

Control: a known-live path answered 200 in the same session. The surface is exhausted as far as anonymous work
goes.
"""

NEGATED_CASE = """map_row: S2
primitive: C68
date: 2026-12-09

# Attempt: a sorted API namespace

7 of 14 answered 200 with reference data. The list is not presented as exhaustive.
"""

ROUTE_NEGATIVE = """map_row: S5
primitive: C52
date: 2026-12-09

# Attempt: one object read

The foreign id answered 404. Closed as a negative for this route.
"""


def prove():
    tmp = tempfile.mkdtemp(prefix="attempt-verdict-prove-")
    cases = [
        ("a surface closed with no control arm is refused", CLOSED_NO_CONTROL, True),
        ("a surface closed with a control arm and a row passes", CLOSED_WITH_CONTROL, False),
        ("a surface closed with no row is refused", CLOSED_NO_ROW, True),
        ("a file that says it ran no control does not pass the control test",
         CLOSED_NAMES_ITS_OWN_MISSING_CONTROL, True),
        ("a surface closed with a control and a row but no falsifier is refused", CLOSED_NO_FALSIFIER, True),
        ("'not presented as exhaustive' is not a closure claim", NEGATED_CASE, False),
        ("a route-level negative is not judged here", ROUTE_NEGATIVE, False),
    ]
    bad = 0
    try:
        d = os.path.join(tmp, "programmes", "x", "attempts")
        os.makedirs(d)
        for name, body, want_red in cases:
            p = os.path.join(d, "2026-12-09-case.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)
            claim, problems = judge(p)
            got = bool(problems)
            ok = got == want_red
            print("attempt-verdict/1  PROVE  %s  %s%s"
                  % ("PASS" if ok else "FAIL", name, ("  (%s)" % problems[0][:60]) if problems else ""))
            if not ok:
                bad += 1
        os.remove(os.path.join(d, "2026-12-09-case.md"))
        empty = os.path.join(tmp, "programmes", "y")
        os.makedirs(empty)
        rc = run(tmp, True)
        print("attempt-verdict/1  PROVE  %s  a tree with no attempts is not measurable (exit %d)"
              % ("PASS" if rc == 2 else "FAIL", rc))
        if rc != 2:
            bad += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("attempt-verdict/1  PROVE  %d of %d seeded cases behave" % (len(cases) + 1 - bad, len(cases) + 1))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="attempt-verdict")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        rc = prove()
        if rc:
            return rc
    root = os.path.abspath(a.repo)
    return run(root, a.strict or a.prove)


if __name__ == "__main__":
    sys.exit(main())
