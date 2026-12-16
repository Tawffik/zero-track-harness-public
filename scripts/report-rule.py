#!/usr/bin/env python3
"""report-rule - rule 90, checked: a lane reports the path, not the payment route.

His ruling, 2026-12-12 (`_shared/OWNER-RULES.md` rule 90), in two halves. Whether a programme pays is
a criterion for choosing a path and the figure belongs in the statement of the path. The payment route
is not lane work: payout rails, KYC steps, review times, report format and submission mechanics are not
what a lane reports, and a lane whose brief leads with them is off-rule.

What this checks. For every lane row in `_shared/AGENT-TASKS.md`, the first clause of the cell that
states what the lane produces, and the opening of `_shared/LANE-BRIEF.md`. A row that leads with
submission mechanics fails; a row that mentions them further in - where the evidence of a filed report
belongs - passes, because the rule is about what a lane leads with, not about what it may record.

    python3 scripts/report-rule.py --repo . --check
    python3 scripts/report-rule.py --repo . --prove

Exit: 0 clean, 1 a lane leads with the mechanics, 2 the files cannot be read.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile

TASKS = os.path.join("_shared", "AGENT-TASKS.md")
BRIEF = os.path.join("_shared", "LANE-BRIEF.md")

# The mechanics rule 90 keeps out of the lead. Matched on the first clause only.
OFF_RULE = [
    r"\bsubmi(t|ssion|ts|tted)\b", r"\bfil(e|es|ed|ing) (the|a) report\b", r"\breport format\b",
    # Rule 90 enumerates the mechanics it keeps out of a lead: payout rails, KYC steps, review times, report format,
    # submission. The bare word "payout" is not one of them - a ranked target list "with its payout per severity" is
    # the statement of a path, which the same rule allows - so the pattern names the mechanic and not the word.
    r"\bpayout (rail|route|method|process|setup|account)", r"\bkyc\b", r"\breview time", r"\btriag",
    r"\bthe zip\b", r"\bupload(ed|ing)? the report",
    r"\bmechanics\b",
]
FIRST_CLAUSE = re.compile(r"^(.{0,220}?)(?:\.|:|\s-\s|$)", re.S)


def first_clause(text: str) -> str:
    m = FIRST_CLAUSE.search(text or "")
    return (m.group(1) if m else (text or ""))[:220]


def offenders_in(text: str, where: str) -> list:
    lead = first_clause(text)
    hits = [p for p in OFF_RULE if re.search(p, lead, re.I)]
    if hits:
        return ["%s leads with the payment route: %r (matched %s)" % (where, lead.strip()[:120], ", ".join(hits))]
    return []


def lane_rows(repo: str) -> list:
    """(id, the cell that states what the lane produces) for every lane row."""
    p = os.path.join(repo, TASKS)
    if not os.path.exists(p):
        return []
    rows = []
    header = None
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("| id |") and "result" in line:
            header = [c.strip() for c in line.strip("|").split("|")]
            continue
        if header and line.startswith("| AT-"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            want = header.index("result") if "result" in header else min(3, len(cells) - 1)
            cells = (cells + [""] * (len(header) + 1))[: len(header) + 1]
            rows.append((cells[0], cells[want] if want < len(cells) else ""))
    return rows


def check(repo: str) -> list:
    problems = []
    rows = lane_rows(repo)
    if not rows:
        problems.append("%s carries no lane row this check can read" % TASKS)
    for rid, cell in rows:
        if not cell:
            continue
        problems.extend(offenders_in(cell, "lane %s" % rid))
    p = os.path.join(repo, BRIEF)
    if os.path.exists(p):
        head = " ".join(open(p, encoding="utf-8", errors="replace").read().splitlines()[:12])
        problems.extend(offenders_in(head, "the lane brief's opening"))
    return problems


def prove() -> int:
    cases = []

    def case(name, ok, detail=""):
        cases.append((name, ok, detail))

    tmp = tempfile.mkdtemp(prefix="report-rule-prove-")
    try:
        root = os.path.join(tmp, "repo")
        os.makedirs(os.path.join(root, "_shared"), exist_ok=True)

        def write(tasks_rows, brief_head="The five reads before work, and the one line after it."):
            with open(os.path.join(root, TASKS), "w", encoding="utf-8") as fh:
                fh.write("# AGENT-TASKS\n\n| id | lane | agent | task | result |\n| --- | --- | --- | --- | --- |\n")
                for r in tasks_rows:
                    fh.write(r + "\n")
            with open(os.path.join(root, BRIEF), "w", encoding="utf-8") as fh:
                fh.write(brief_head + "\n")

        write(["| AT-01 | Hunt | a | t | prove the path reached a real bug |"])
        case("a lane that leads with the path passes", not check(root), "; ".join(check(root)))

        write(["| AT-02 | Hunt | a | t | file the report and check the payout rails |"])
        problems = check(root)
        case("a lane that leads with submission mechanics is refused",
             any("AT-02" in p for p in problems), "; ".join(problems))

        write(["| AT-03 | Hunt | a | t | prove the path reached a real bug; the filed report is the evidence |"])
        case("mentioning the report further in passes, because the rule is about the lead",
             not check(root), "; ".join(check(root)))

        write(["| AT-04 | Hunt | a | t | prove the path reached a real bug |"],
              brief_head="Read the review times and KYC steps before you work.")
        case("a lane brief that opens on the payment route is refused",
             any("lane brief's opening" in p for p in check(root)), "; ".join(check(root)))

        write(["| AT-05 | Hunt | a | t | the path is chosen partly because the programme pays $4,000; the figure is in the statement of the path |"])
        case("half one passes: the figure belongs in the statement of the path",
             not check(root), "; ".join(check(root)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print(("PASS  " if ok else "FAIL  ") + name + (("  [%s]" % detail) if detail and not ok else ""))
    print()
    print("%d of %d planted cases behaved as declared." % (len(cases) - len(bad), len(cases)))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="rule 90: a lane reports the path, not the payment route")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if args.prove:
        rc = prove()
        if rc:
            return rc
        print("\nNow the real tree:")
    problems = check(args.repo)
    if problems:
        for p in problems:
            print("DEFECT: %s" % p)
        return 1
    print("CLEAN - no lane row and no lane brief leads with submission mechanics; rule 90 holds.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
