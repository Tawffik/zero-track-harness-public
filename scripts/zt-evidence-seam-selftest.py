#!/usr/bin/env python3
"""zt-evidence-seam-selftest - the report link reads the hunt link's verdict, and an unknown shape refuses.

Seam 7 in `AUDIT-SEAMS.md`, in its own words: "`report` never reads `hunt.json`. A candidate folder is admissible
without ever passing the admissibility gate, and the check runs one way only: `ready` rows need folders, folders
need no row."

The fix is a consumer in `scripts/zt_evidence.py`, and a consumer is only as good as its reader. `link_verdict.py`
writes four statuses; every other shape - an absent file, a list, a status nobody writes, another link's verdict -
is not a verdict this reader knows. Each case below is a tree, the exit code `zt_evidence.py` must return on it, and
a sentence its output must carry. The last two cases are the same defect one table over: a queue row the reader
cannot classify used to be dropped by a `continue`, so a queue written in another shape read as "no ready row".

    python3 scripts/zt-evidence-seam-selftest.py [--evidence PATH]

Exit 0 only when every case holds. Cases A, B, C, E, G, H and I fail on `zt_evidence.py` as it stood before
2026-12-15; D and F are the controls that must not change.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

PROOF = {"verdict": "proven", "candidate": "C-1"}
VALIDATION = "# Validation\n\n**Verdict: survived**\n"
CANDIDATE = "# C-1\n\nA candidate.\n"
HEADER = ("| id | programme | asset | class | impact | bar | attacker_win | state | title |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
PASS = {"schema": 1, "link": "hunt", "status": "PASS", "summary": "CLEAN - no candidate is unguarded."}


def tree(tmp, candidate=True, verdict=None, queue=None):
    """A minimal estate: programmes/p/findings/C-1, an optional hunt verdict, an optional queue table."""
    repo = os.path.join(tmp, "repo")
    d = os.path.join(repo, "programmes", "p")
    os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(repo, "submissions"), exist_ok=True)
    os.makedirs(os.path.join(repo, "_shared", "harness-verdicts"), exist_ok=True)
    if candidate:
        f = os.path.join(d, "findings", "C-1")
        os.makedirs(f, exist_ok=True)
        with open(os.path.join(f, "CANDIDATE.md"), "w", encoding="utf-8") as fh:
            fh.write(CANDIDATE)
        with open(os.path.join(f, "PROOF.json"), "w", encoding="utf-8") as fh:
            json.dump(PROOF, fh)
        with open(os.path.join(f, "VALIDATION.md"), "w", encoding="utf-8") as fh:
            fh.write(VALIDATION)
    if verdict is not None:
        with open(os.path.join(repo, "_shared", "harness-verdicts", "hunt.json"), "w", encoding="utf-8") as fh:
            if isinstance(verdict, str):
                fh.write(verdict)
            else:
                json.dump(verdict, fh)
    # The queue file always exists: a missing queue is its own refusal, and a fixture that omits it would be
    # testing that refusal instead of the one the case names.
    with open(os.path.join(repo, "submissions", "_QUEUE.md"), "w", encoding="utf-8") as fh:
        fh.write(HEADER if queue is None else queue)
    return repo


def row(rid, cells=9, state="gated"):
    body = [rid, "p", "asset", "class", "impact", "yes", "yes", state, "title"][:cells]
    return "| " + " | ".join(body) + " |\n"


CASES = [
    ("A", "no hunt verdict, a candidate present",
     dict(candidate=True, verdict=None), 1, "no hunt verdict exists"),
    ("B", "a status this reader does not know is not a pass",
     dict(candidate=True, verdict={"schema": 1, "link": "hunt", "status": "OK", "summary": "fine"}), 1,
     "which is not one of PASS, FAIL, NOT-MEASURED, BLOCKED"),
    ("C", "a verdict that is a list is not a verdict",
     dict(candidate=True, verdict=[{"link": "hunt", "status": "PASS"}]), 1, "not a verdict object"),
    ("D", "a PASS verdict backs the candidate (control)",
     dict(candidate=True, verdict=PASS), 0, "hunt: PASS"),
    ("E", "a FAIL verdict refuses the candidate",
     dict(candidate=True, verdict={"schema": 1, "link": "hunt", "status": "FAIL", "summary": "unguarded"}), 1,
     "hunt verdict FAIL"),
    ("F", "no candidate, no verdict: nothing to write up is not a refusal (control)",
     dict(candidate=False, verdict=None), 0, "hunt: MISSING"),
    ("G", "a queue row this reader cannot classify is refused, not skipped",
     dict(candidate=False, verdict=PASS, queue=HEADER + row("MM_1")), 1,
     "is not an id this gate can read"),
    ("H", "a queue row too short to carry the claim cells is refused",
     dict(candidate=False, verdict=PASS, queue=HEADER + row("F10", cells=7)), 1, "has 7 cells"),
    ("I", "another link's verdict is not the hunt verdict",
     dict(candidate=True, verdict={"schema": 1, "link": "dupe", "status": "PASS", "summary": "x"}), 1,
     "names link 'dupe'"),
]


def main(argv):
    ap = argparse.ArgumentParser(prog="zt-evidence-seam-selftest")
    ap.add_argument("--evidence", default=os.path.join(HERE, "zt_evidence.py"))
    a = ap.parse_args(argv)
    if not os.path.isfile(a.evidence):
        print(f"::error::no such program: {a.evidence}", file=sys.stderr)
        return 2
    bad = 0
    for name, what, kwargs, want_rc, want_text in CASES:
        with tempfile.TemporaryDirectory() as tmp:
            repo = tree(tmp, **kwargs)
            p = subprocess.run([sys.executable, a.evidence, "--repo", repo], capture_output=True, text=True)
        out = (p.stdout or "") + (p.stderr or "")
        ok = p.returncode == want_rc and want_text in out
        if not ok:
            bad += 1
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {what}")
        if not ok:
            print(f"      expected exit {want_rc} and {want_text!r}")
            print(f"      got      exit {p.returncode} and: {' | '.join(out.strip().splitlines()[-3:])[:400]}")
    print(f"\n{len(CASES) - bad}/{len(CASES)} cases hold")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
