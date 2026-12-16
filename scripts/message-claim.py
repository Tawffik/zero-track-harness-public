#!/usr/bin/env python3
"""message-claim - a commit message that says a line, a flag or a check was added names the file and the literal,
and this reads the diff for that literal before the push goes out.

Why. On 2026-12-09 commit `1a531d46` had a message saying it added the loop's `measured commit:` line. Its diff did
not carry the line: the edit's anchor missed, the python that should have written it failed, and the `git commit`
after it ran anyway. The message was read, believed, and repeated in a report. `8d5dac64` carries the line and says
so in its own message, which is honest and is not enough: the next message could do the same thing, and nothing
looked at it. A commit message that asserts a change is the one claim class nothing checked.

So the claim is written in the message in a form a program can read, and it is checked against the diff of the commit
that carries it:

Claims:
claim: scripts/gate-loop.py :: measured commit:
claim: scripts/push.py :: --prove
claim: none

The block starts at a line that is just `Claims:` and only lines under it are read as claims, because the first version
of this file read every `claim:` line in the message and refused its own commit for an example quoted in the prose -
a checker that cannot tell an illustration from a claim is a checker that teaches people to delete the illustration.
`claim: <path> :: <literal>` says: this commit added that literal to that path. `claim: none` says the message asserts
no addition at all. A message that uses an addition verb - adds, added, introduces, implements, wires, lands, or
"now prints" and its siblings - and carries no claim line is refused without any diff being read, because the point is
that the message names what it added. A claim whose literal is not in the added lines of the named path in that
commit's own diff is refused with the path and the literal printed.

It reads commits, not the working tree, so it can be run at any point before a push. The push calls it with the range
it is about to send; a refusal there stops the push and the message gets rewritten.

    python3 scripts/message-claim.py --repo .                    # judge origin/main..HEAD
    python3 scripts/message-claim.py --repo . --range a..b
    python3 scripts/message-claim.py --selftest                  # three planted messages, no repo touched

Exit: 0 every message's claims are in their diffs, 1 at least one is not, 3 CANNOT CHECK: not a repository, or the
range could not be resolved - a 3 is not a pass, and the push treats it as a refusal.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile

# A message that says one of these has said something was added, and the thing it added has a name.
ASSERT = re.compile(
    r"\b(adds|added|adding|introduces|introduced|implements|implemented|wires|wired|lands|landed)\b"
    r"|\bnow\s+[a-z]+",
    re.IGNORECASE,
)
CLAIM = re.compile(r"^\s*claim:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
HEADER = re.compile(r"^\s*claims:\s*$", re.IGNORECASE | re.MULTILINE)


def entries(message):
    """The claims under the last `Claims:` header, and nothing above it: prose may quote a claim line as an example."""
    heads = list(HEADER.finditer(message))
    if not heads:
        return []
    return [c.strip() for c in CLAIM.findall(message[heads[-1].end():])]


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)


def commits(root, rng):
    """[(sha, message)] oldest first, or None when the range cannot be resolved."""
    out = git(root, "log", "--reverse", "--format=%H%x1f%B%x1e", rng)
    if out.returncode != 0:
        return None
    rows = []
    for chunk in out.stdout.split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk.strip():
            continue
        sha, _, body = chunk.partition("\x1f")
        rows.append((sha.strip(), body.strip()))
    return rows


def added_lines(root, sha, path):
    """The added lines of `path` in this commit's own diff, or None when the commit does not touch the path."""
    out = git(root, "show", "--format=", "--unified=0", sha, "--", path)
    if out.returncode != 0:
        return None
    added = [ln[1:] for ln in out.stdout.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    if not added:
        return [] if out.stdout.strip() else None
    return added


def judge(root, rng):
    """[(sha, verdict, sentence)] where verdict is 'ok', 'refused' or 'cannot'."""
    rows = commits(root, rng)
    if rows is None:
        return [("", "cannot", f"the range {rng} does not resolve in this repository")]
    verdicts = []
    for sha, message in rows:
        if not message.strip():
            verdicts.append((sha, "refused", "the message is empty, so it claims nothing and says nothing"))
            continue
        found = entries(message)
        if not found:
            hit = ASSERT.search(message)
            if hit:
                verdicts.append((sha, "refused",
                                 f"the message says {hit.group(0)!r} and names no file and no literal: add a `Claims:` "
                                 f"line and `claim: <path> :: <literal>` for each addition, or `claim: none`"))
            else:
                verdicts.append((sha, "ok", "no addition asserted, so there is nothing to check"))
            continue
        bad = []
        for entry in found:
            if entry.lower() == "none":
                hit = ASSERT.search(message)
                if hit:
                    bad.append(f"`claim: none` but the message says {hit.group(0)!r}")
                continue
            path, sep, literal = entry.partition("::")
            path, literal = path.strip(), literal.strip()
            if not sep or not path or not literal:
                bad.append(f"`claim: {entry}` is not `<path> :: <literal>`")
                continue
            added = added_lines(root, sha, path)
            if added is None:
                bad.append(f"`{path}` is not in this commit's diff, so the claim has no diff to be in")
            elif not any(literal in ln for ln in added):
                bad.append(f"`{literal}` is not in the added lines of `{path}` in this commit")
        if bad:
            verdicts.append((sha, "refused", "; ".join(bad)))
        else:
            verdicts.append((sha, "ok", f"{len(found)} claim(s) found in the diff"))
    return verdicts


def report(verdicts):
    refused = 0
    for sha, verdict, sentence in verdicts:
        if verdict == "cannot":
            print(f"CANNOT CHECK: {sentence}")
            return 3
        if verdict == "refused":
            refused += 1
            print(f"  REFUSED  {sha[:8]}  {sentence}")
        else:
            print(f"  ok       {sha[:8]}  {sentence}")
    return 1 if refused else 0


def selftest():
    """Three planted messages in a throwaway repo: no claim, a claim the diff does not carry, a claim it does."""
    tmp = tempfile.mkdtemp(prefix="message-claim-")
    def run(*args):
        return subprocess.run(args, cwd=tmp, capture_output=True, text=True)
    run("git", "init", "-q", ".")
    run("git", "config", "user.email", "t@example.invalid")
    run("git", "config", "user.name", "t")
    cases = [
        ("now prints the measured line", "nothing relevant\n", None, 1),
        ("adds the measured line", "something else\n", "Claims:\nclaim: a.txt :: measured commit:\n", 1),
        ("adds the measured line", "measured commit: abc\n", "Claims:\nclaim: a.txt :: measured commit:\n", 0),
        ("adds the measured line", "measured commit: xyz\n",
         "an example quoted in prose, not a claim:\nclaim: a.txt :: NOWHERE\n", 1),
    ]
    failures = 0
    for i, (subject, content, claim, want) in enumerate(cases, 1):
        with open(os.path.join(tmp, "a.txt"), "w", encoding="utf-8") as fh:
            fh.write(content)
        run("git", "add", "a.txt")
        msg = subject if claim is None else f"{subject}\n\n{claim}"
        run("git", "commit", "-q", "-m", msg)
        rng = "HEAD" if i == 1 else "HEAD~1..HEAD"
        code = report(judge(tmp, rng))
        ok = code == want
        failures += 0 if ok else 1
        print(f"selftest {i}: want exit {want}, got {code} - {'pass' if ok else 'FAIL'}")
    print(f"selftest: {failures} failure(s)")
    return 1 if failures else 0


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--range", dest="rng", default=None)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    top = git(a.repo, "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        print("CANNOT CHECK: not a git repository, so no message and no diff were read")
        return 3
    root = top.stdout.strip()
    rng = a.rng
    if rng is None:
        has_origin = git(root, "rev-parse", "--verify", "-q", "origin/main").returncode == 0
        rng = "origin/main..HEAD" if has_origin else "HEAD"
    code = report(judge(root, rng))
    if code == 0:
        print(f"message-claim: every claim in {rng} is in the diff of the commit that makes it")
    elif code == 1:
        print("message-claim: a message claims something its diff does not carry. Rewrite the message or land the "
              "change; the claim is checked, not believed.")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
