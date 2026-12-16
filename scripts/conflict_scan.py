#!/usr/bin/env python3
"""
Conflict scan: refuse a tree that carries a conflict marker, or a commit made while a rebase is in flight.

Why this exists. On 2026-12-07 a `git pull --rebase` stopped on `_knowledge/README.md`, the conflict was resolved in
the working copy but the rebase was never continued, and the next `git add -A && git commit` wrote the unresolved
`<<<<<<<`, `=======`, `>>>>>>>` lines into the pushed tree. Nothing failed: the marker lines are ordinary text to
every other script in the repo, so a document with two contradictory halves sat in `main` until a reader noticed.

Two checks, because the defect had two halves:
  1. The tree. A marker line anywhere in a tracked file fails the run. This is the check that would have caught it.
  2. The working state. A `.git` directory holding `rebase-merge`, `rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`,
     `REVERT_HEAD` or `BISECT_LOG` means an operation is half-done; committing now records that half-done state.
     This one is a no-op in CI, where the checkout is never mid-rebase. It is here for the run before the push.

What counts as a marker. `<<<<<<<`, `>>>>>>>` and `|||||||` are unambiguous, so any line starting with them fails.
`=======` is not: a markdown setext heading underlines a title with exactly that, and this repo is mostly markdown. So a
`=======` line is only a marker when a `<<<<<<<` line opened above it and no `>>>>>>>` has closed it. That keeps a
heading underline out of the result without weakening the check that matters.

Usage:
  python3 scripts/conflict_scan.py --repo /path/to/bounty-targets [--quiet]

Exit codes: 0 clean, 1 a marker or an operation in flight, 2 usage error.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys

IN_FLIGHT = (
    ("rebase-merge", "a rebase"),
    ("rebase-apply", "a rebase"),
    ("MERGE_HEAD", "a merge"),
    ("CHERRY_PICK_HEAD", "a cherry-pick"),
    ("REVERT_HEAD", "a revert"),
    ("BISECT_LOG", "a bisect"),
)

OPEN_MARKERS = (("<<<<<<<", "start"), (">>>>>>>", "end"), ("|||||||", "base"))


def git(repo: str, *args: str) -> str:
    out = subprocess.run(
        ["git", "-C", repo, *args], capture_output=True, text=True, check=True
    )
    return out.stdout


def is_marker(line: str, token: str) -> bool:
    """A marker token stands alone: seven characters, then a space, a tab, or the end of the line."""
    return line.startswith(token) and (len(line) == len(token) or line[len(token)] in " \t")


def in_flight(git_dir: str) -> list[str]:
    found = []
    for name, what in IN_FLIGHT:
        if os.path.exists(os.path.join(git_dir, name)):
            found.append(what)
    return found


def scan_file(path: str) -> list[tuple[int, str, str]]:
    """Return (line number, kind, label) for every marker in one file."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return []
    if b"\x00" in raw[:8192]:
        return []
    text = raw.decode("utf-8", errors="replace")
    hits: list[tuple[int, str, str]] = []
    open_start = False
    for number, line in enumerate(text.split("\n"), start=1):
        for token, kind in OPEN_MARKERS:
            if is_marker(line, token):
                hits.append((number, kind, line[len(token):].strip()[:60]))
                if kind == "start":
                    open_start = True
                elif kind == "end":
                    open_start = False
                break
        else:
            if open_start and line.rstrip() == "=======":
                hits.append((number, "separator", ""))
    return hits


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Refuse conflict markers and half-done git operations.")
    ap.add_argument("--repo", default=".", help="repository root")
    ap.add_argument("--quiet", action="store_true", help="print nothing when clean")
    args = ap.parse_args(argv)

    repo = os.path.abspath(args.repo)
    if not os.path.isdir(repo):
        print(f"conflict_scan: {repo} is not a directory", file=sys.stderr)
        return 2

    try:
        git_dir = git(repo, "rev-parse", "--git-dir").strip()
    except subprocess.CalledProcessError:
        print(f"conflict_scan: {repo} is not a git work tree", file=sys.stderr)
        return 2
    if not os.path.isabs(git_dir):
        git_dir = os.path.join(repo, git_dir)

    failed = False

    pending = in_flight(git_dir)
    if pending:
        failed = True
        print(
            "conflict_scan: refusing to call this tree committable - "
            + " and ".join(sorted(set(pending)))
            + " is in flight in "
            + git_dir
        )
        print("  finish it (git rebase --continue / git merge --continue) or abandon it (--abort) before committing.")

    try:
        tracked = [p for p in git(repo, "ls-files", "-z").split("\0") if p]
    except subprocess.CalledProcessError:
        print("conflict_scan: git ls-files failed", file=sys.stderr)
        return 2

    total = 0
    for rel in tracked:
        for number, kind, label in scan_file(os.path.join(repo, rel)):
            total += 1
            failed = True
            where = f"{rel}:{number}"
            note = f" ({label})" if label else ""
            print(f"conflict_scan: {where}: {kind} marker{note}")

    if total:
        print(f"conflict_scan: {total} marker line(s) in {len(tracked)} tracked files. Resolve the conflict, do not commit it.")
    if not failed and not args.quiet:
        print(f"conflict_scan: clean - {len(tracked)} tracked files, no marker, nothing in flight")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
