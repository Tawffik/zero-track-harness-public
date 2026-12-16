#!/usr/bin/env python3
"""Two checks about a commit's author and its instruction, run on the range a push is about to send.

**One: a lane does not push a commit authored as him.** The git tooling defaults to his name, so a lane that forgets
`-c user.name` writes a commit he never saw and cannot reconstruct later - authorship is the one field that cannot be
corrected after the fact. On 2026-12-16 the tree held 253 commits authored Tawffik in the last 400, and 147 of those named
nobody in the message. This check refuses any commit in the push range authored as him. It does not touch that history: a
guard that rewrites history to look clean is worse than the defect, and those commits are the evidence of how it happened.

**Two: a commit that touches a programme or a decision-bearing file says who asked for it.** A lane name says who typed
it; an instruction id says who asked. The failure it answers is `e02a215`, which asserted a decision nobody made, and the
related one in the failure log: nobody could tell what the instruction was. The line is `Instruction: <id>`, where the id
is a Telegram message id, an 01M ULID, or an agent message id.

    python3 scripts/author-check.py --repo . --range origin/main..HEAD
    python3 scripts/author-check.py --selftest

Exit 0 both checks pass, 1 a commit fails one, 3 CANNOT CHECK: not a repository, or the range could not be read.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

# His authorship, in the three forms the tree carries it. A lane's own name is anything else.
HIS_NAME = re.compile(r"tawf?fik", re.IGNORECASE)
HIS_EMAIL = re.compile(r"(tawfiksoleman77@gmail\.com|150173255\+Tawffik@users\.noreply\.github\.com|"
                       r"agent@instinct\.local|tawffik@)", re.IGNORECASE)

# Where a commit changes what a programme may do, or what the estate has settled.
DECISION_PATHS = ("programmes/", "_shared/DAILY/", "_shared/OWNER-RULES.md", "_shared/OWNER-DIRECTIVES.md",
                  "_knowledge/targets/", "_shared/STATE.md", "_shared/FAILURE-LOG.md")
INSTRUCTION = re.compile(r"(?im)^\s*instruction\s*:\s*(\S.*)$")
INSTRUCTION_ID = re.compile(r"(\d{6,}|01M[0-9A-Z]{20,}|agentmsg-[0-9A-Z]{20,}|audio-[0-9a-f]{8})")


def is_his(name, email):
    return bool(HIS_NAME.search(name or "") or HIS_EMAIL.search(email or ""))


def touches_decision(paths):
    return any(p.startswith(DECISION_PATHS) for p in paths)


def judge(commits):
    """(failures) for a list of dicts: sha, author, email, subject, body, files."""
    failures = []
    for c in commits:
        if is_his(c["author"], c["email"]):
            failures.append((c["sha"], "authored as him - a lane that pushes this writes his name onto a commit he "
                                       "never saw; set -c user.name and -c user.email on the commit"))
            continue
        if not touches_decision(c["files"]):
            continue
        found = INSTRUCTION.search(c["body"] or "")
        if not found:
            failures.append((c["sha"], "touches a programme or a decision-bearing file and carries no "
                                       "`Instruction: <id>` line saying who asked for it"))
            continue
        if not INSTRUCTION_ID.search(found.group(1)):
            failures.append((c["sha"], "carries an `Instruction:` line with no id in it (%r)" % found.group(1)[:60]))
    return failures


def read_range(root, rng):
    """Commits in the range, with the files each one touches. None when the range cannot be read."""
    fmt = "%H%x1f%an%x1f%ae%x1f%s%x1f%b%x1e"
    p = subprocess.run(["git", "-C", root, "log", "--format=" + fmt, rng], capture_output=True, text=True)
    if p.returncode != 0:
        return None
    out = []
    for rec in p.stdout.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        parts = rec.split("\x1f")
        if len(parts) < 5:
            continue
        sha, author, email, subject, body = parts[0], parts[1], parts[2], parts[3], parts[4]
        files = subprocess.run(["git", "-C", root, "show", "--name-only", "--pretty=format:", sha],
                               capture_output=True, text=True).stdout.split()
        out.append({"sha": sha[:8], "author": author, "email": email, "subject": subject, "body": body,
                    "files": files})
    return out


def selftest():
    bad = []
    cases = [
        ("a commit authored as him is refused",
         {"sha": "a1", "author": "Tawffik", "email": "tawfiksoleman77@gmail.com", "subject": "x", "body": "",
          "files": ["README.md"]}, 1),
        ("a lane commit touching a programme with no instruction is refused",
         {"sha": "a2", "author": "bounty lane", "email": "lane@localhost", "subject": "x", "body": "why",
          "files": ["programmes/aiven/scope.json"]}, 1),
        ("the same commit with an instruction id passes",
         {"sha": "a3", "author": "bounty lane", "email": "lane@localhost", "subject": "x",
          "body": "Instruction: 143010037\nwhy", "files": ["programmes/aiven/scope.json"]}, 0),
        ("an instruction line with no id is refused",
         {"sha": "a4", "author": "bounty lane", "email": "lane@localhost", "subject": "x",
          "body": "Instruction: main said so", "files": ["programmes/aiven/scope.json"]}, 1),
        ("a lane commit touching only a script needs no instruction",
         {"sha": "a5", "author": "bounty lane", "email": "lane@localhost", "subject": "x", "body": "why",
          "files": ["scripts/x.py"]}, 0),
    ]
    for label, commit, want in cases:
        got = 1 if judge([commit]) else 0
        print("selftest %-58s want exit %d, got %d" % (label[:58], want, got))
        if got != want:
            bad.append(label)
    if bad:
        print("author-check selftest: %d case(s) failed" % len(bad))
        return 1
    print("author-check selftest: %d case(s), 0 failed" % len(cases))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--range", default="origin/main..HEAD")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)

    if args.selftest and selftest() != 0:
        return 1

    root = os.path.abspath(args.repo)
    commits = read_range(root, args.range)
    if commits is None:
        print("author-check/1  CANNOT CHECK  the range %r could not be read in %s" % (args.range, root))
        return 3
    failures = judge(commits)
    if failures:
        print("author-check/1  REFUSED  %d of %d commit(s) in %s:" % (len(failures), len(commits), args.range))
        for sha, why in failures:
            print("  %s  %s" % (sha, why))
        return 1
    print("author-check/1  ok  %d commit(s) in %s, none authored as him, and every one touching a programme or a "
          "decision-bearing file names its instruction" % (len(commits), args.range))
    return 0


if __name__ == "__main__":
    sys.exit(main())
