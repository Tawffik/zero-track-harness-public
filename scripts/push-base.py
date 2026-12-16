#!/usr/bin/env python3
"""push-base - the push is built on the tip that is on the remote now, or it does not go.

Three of the keeper lane's commits were reported landed on the evening of 2026-12-09 and were not on the remote; the
lane read a branch that did not have them, and they were put back by merging twice. Nothing was lost, and a report that
says "landed" while the remote does not carry the commit is the same failure as a wrong number in a report: the next
reader acts on a tree that does not exist.

What the estate had, and why none of it caught this:
  * git refuses a non-fast-forward push itself - but only after the gate list has run, and its refusal says nothing
    about which base the branch was built on;
  * `scripts/push.py` turns git's rejection into a sentence - again after the gates, and only when git rejects it;
  * `.githooks/pre-push` runs the gate list and never looks at the remote at all.

So nothing compared the local base with the remote tip before the push. That is this gate.

WHAT IT CHECKS
  The remote tip of the target ref, read with `git ls-remote`, and whether that commit is an ancestor of HEAD. If it
  is, the push is a fast-forward from the tip that is there now, and the gate passes. If it is not, the remote holds
  commits this branch does not, and the push either gets rejected or - worse - lands as a merge that buries the fact.
  The gate refuses, names both shas, and lists the commits the remote has and this base does not.

  When the tip `ls-remote` names is not in this checkout at all, the gate fetches that one ref (`git fetch --no-tags
  <remote> <ref>`, which moves FETCH_HEAD and nothing else) so the ancestry can be read and the refusal can list the
  commits. It never fetches anything else, and it never moves the branch it is judging: no rebase, no merge, no
  checkout, no push. A gate that repairs what it measures is a gate nobody can trust, and the remedy is the lane's:
  the refusal names the two commands to run.

EXIT
  0 the base is the remote tip, or HEAD already contains it (fast-forward)
  1 refused: the remote has commits this base does not
  6 NOT-MEASURED: the remote could not be read (no network, no credentials, no such remote). A push that was not
    checked is not a pass, so it is not a 0 either.

USAGE
  python3 scripts/push-base.py --repo . --check
  python3 scripts/push-base.py --repo . --check --remote origin --ref refs/heads/main
  # --ref defaults to this checkout's own branch, never to main; a detached HEAD is NOT-MEASURED, not a refusal
  python3 scripts/push-base.py --prove
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile

REMOTE = os.environ.get("ZT_PUSH_REMOTE", "origin")
REF = os.environ.get("ZT_PUSH_REF", "refs/heads/main")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)


def remote_tip(repo, remote, ref):
    p = git(repo, "ls-remote", remote, ref)
    if p.returncode != 0:
        why = (p.stderr or p.stdout or "").strip().splitlines()
        return None, (why[-1] if why else "ls-remote failed")
    for line in p.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] == ref:
            return parts[0], ""
    return None, "%s carries no %s" % (remote, ref)


def have(repo, sha):
    """Is this commit in the object store, so its ancestry can be read?"""
    return git(repo, "cat-file", "-e", sha + "^{commit}").returncode == 0


def fetch_tip(repo, remote, ref):
    """Bring the one ref whose sha we already hold, so the refusal can list the commits. FETCH_HEAD only."""
    p = git(repo, "fetch", "--no-tags", "--quiet", remote, ref)
    if p.returncode != 0:
        why = (p.stderr or p.stdout or "").strip().splitlines()
        return why[-1] if why else "git fetch failed"
    return ""


def current_ref(repo):
    """The ref this checkout would push to: its own branch, or None when HEAD is detached.

    The gate's precondition is a branch to compare against. It used to default to refs/heads/main, which on any other
    branch is a ref the caller never asked about: on 2026-12-10 this gate refused a correct push to
    harness/nightly-2026-12-10 because main was 29 commits ahead of its base, and with no credential it reported
    NOT-MEASURED instead - so the same command was red or not-measured depending on the environment, which is a report
    about the observer and not about the object.
    """
    head = git(repo, "symbolic-ref", "--quiet", "--short", "HEAD")
    name = head.stdout.strip() if head.returncode == 0 else ""
    return "refs/heads/%s" % name if name else None


def check(repo, remote, ref):
    """(exit code, lines). 0 clean, 1 refused, 6 not measured."""
    tip, why = remote_tip(repo, remote, ref)
    if tip is None:
        return 6, ["push-base: NOT-MEASURED - could not read %s from %s: %s" % (ref, remote, why),
                   "  a push that was not checked is not a pass; fix the remote access and run the gate again"]
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    branch = ref.rsplit("/", 1)[-1]
    fetch_why = ""
    if tip != head and not have(repo, tip):
        # The remote tip is not in this checkout, so its ancestry is unreadable and a refusal could not name the
        # commits. Fetch the one ref - FETCH_HEAD, no branch, no worktree - and read the sha again.
        fetch_why = fetch_tip(repo, remote, ref)
        again, why2 = remote_tip(repo, remote, ref)
        if again:
            tip = again
    if tip == head:
        return 0, ["push-base: CLEAN - HEAD %s is the remote tip of %s on %s; there is nothing to push" % (head[:12], ref, remote)]
    anc = git(repo, "merge-base", "--is-ancestor", tip, head)
    if anc.returncode == 0:
        ahead = git(repo, "rev-list", "--count", "%s..%s" % (tip, head)).stdout.strip()
        return 0, ["push-base: CLEAN - local base %s is the remote tip of %s on %s (HEAD %s is %s commit(s) ahead, a "
                   "fast-forward)" % (tip[:12], ref, remote, head[:12], ahead or "0")]
    if anc.returncode not in (0, 1):
        # The remote commit is still not in this checkout after the fetch, so its ancestry cannot be read: that is a
        # base mismatch too, and saying so is better than reporting a git error as a refusal to do with the branch.
        missing = ("push-base: REFUSED - the remote tip %s of %s on %s is not in this checkout%s, so the local base "
                   "cannot be compared with it"
                   % (tip[:12], ref, remote, " (fetching it failed: %s)" % fetch_why if fetch_why else ""))
        return 1, [missing, "  remote tip   %s" % tip, "  next: git fetch %s && git rebase %s/%s, then push again"
                   % (remote, remote, branch)]
    base = git(repo, "merge-base", "HEAD", tip).stdout.strip()
    behind = git(repo, "log", "--oneline", "--no-decorate", "%s..%s" % (base or head, tip)).stdout.strip().splitlines()
    lines = ["push-base: REFUSED - local base %s is not the remote tip %s at push time"
             % ((base or "unknown")[:12], tip[:12]),
             "  remote tip   %s  (%s on %s)" % (tip, ref, remote),
             "  local base   %s" % (base or "unknown"),
             "  HEAD         %s" % head,
             "  the remote has %d commit(s) this base does not:" % len(behind)]
    lines += ["    " + b for b in behind[:10]]
    if len(behind) > 10:
        lines.append("    ... and %d more" % (len(behind) - 10))
    lines.append("  next: git fetch %s && git rebase %s/%s   (or merge it), then run the push again - the gate is not "
                 "the thing to edit" % (remote, remote, branch))
    return 1, lines


def prove():
    """Cases on real repositories in a temp dir: a bare remote and a clone of it. No network."""
    cases, ok = [], True

    def sh(*args, cwd=None):
        p = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)
        if p.returncode != 0:
            raise SystemExit("prove: %s failed: %s" % (" ".join(args), (p.stderr or p.stdout).strip()[-200:]))
        return p.stdout.strip()

    def fresh():
        d = tempfile.mkdtemp(prefix="push-base-prove-")
        bare = os.path.join(d, "remote.git")
        work = os.path.join(d, "work")
        sh("git", "init", "--bare", "-q", bare)
        os.makedirs(work)
        sh("git", "init", "-q", work)
        sh("git", "-C", work, "config", "user.email", "prove@example.invalid")
        sh("git", "-C", work, "config", "user.name", "prove")
        with open(os.path.join(work, "f.txt"), "w") as fh:
            fh.write("one\n")
        sh("git", "-C", work, "add", "-A")
        sh("git", "-C", work, "commit", "-qm", "one")
        sh("git", "-C", work, "remote", "add", "origin", bare)
        sh("git", "-C", work, "push", "-q", "origin", "HEAD:refs/heads/main")
        # The bare repo's HEAD has to name the branch this case pushes, or a clone of it checks out nothing and the
        # second commit in `advance` is pushed from an unrelated branch, which fails as a non-fast-forward instead of
        # building the case.
        sh("git", "-C", bare, "symbolic-ref", "HEAD", "refs/heads/main")
        return work, bare

    def advance(bare, name):
        d = tempfile.mkdtemp(prefix="push-base-other-")
        sh("git", "clone", "-q", bare, d)
        sh("git", "-C", d, "checkout", "-q", "-B", "main", "origin/main")
        sh("git", "-C", d, "config", "user.email", "other@example.invalid")
        sh("git", "-C", d, "config", "user.name", "other")
        with open(os.path.join(d, name), "w") as fh:
            fh.write("the remote moved\n")
        sh("git", "-C", d, "add", "-A")
        sh("git", "-C", d, "commit", "-qm", "the remote moved")
        sh("git", "-C", d, "push", "-q", "origin", "HEAD:refs/heads/main")
        return sh("git", "-C", d, "rev-parse", "HEAD")

    def case(name, fn):
        nonlocal ok
        try:
            fn()
            cases.append((name, "PASS", ""))
        except AssertionError as e:
            cases.append((name, "FAIL", str(e)))
            ok = False
        except SystemExit as e:
            cases.append((name, "FAIL", str(e)))
            ok = False

    def at_the_tip():
        work, _ = fresh()
        rc, lines = check(work, "origin", "refs/heads/main")
        assert rc == 0, "a branch at the remote tip was not clean: %s" % lines

    def fast_forward():
        work, _ = fresh()
        with open(os.path.join(work, "g.txt"), "w") as fh:
            fh.write("local work\n")
        sh("git", "-C", work, "add", "-A")
        sh("git", "-C", work, "commit", "-qm", "local work")
        rc, lines = check(work, "origin", "refs/heads/main")
        assert rc == 0, "a fast-forward was refused: %s" % lines

    def behind_refused():
        work, bare = fresh()
        tip = advance(bare, "remote.txt")
        # A lane's clone has usually fetched: the remote tip is in the object store and its ancestry can be read, so
        # the refusal names the base and the tip rather than reporting an unreadable commit.
        sh("git", "-C", work, "fetch", "-q", "origin")
        rc, lines = check(work, "origin", "refs/heads/main")
        text = "\n".join(lines)
        assert rc == 1, "a branch behind the remote was not refused (exit %d): %s" % (rc, text)
        assert "is not the remote tip" in text, "the refusal does not say the base is not the remote tip: %s" % text
        assert tip[:12] in text, "the refusal does not name the remote tip %s: %s" % (tip[:12], text)
        assert "the remote has 1 commit(s) this base does not" in text, "the refusal does not list what it lacks: %s" % text

    def diverged_refused():
        work, bare = fresh()
        with open(os.path.join(work, "mine.txt"), "w") as fh:
            fh.write("local\n")
        sh("git", "-C", work, "add", "-A")
        sh("git", "-C", work, "commit", "-qm", "local")
        advance(bare, "theirs.txt")
        rc, lines = check(work, "origin", "refs/heads/main")
        assert rc == 1, "a diverged branch was not refused: %s" % lines

    def unfetched_tip_refused():
        work, bare = fresh()
        tip = advance(bare, "remote.txt")
        # the new commit exists in the bare repo only; the clone has no remote-tracking copy of it
        head_before = sh("git", "-C", work, "rev-parse", "HEAD")
        branch_before = sh("git", "-C", work, "rev-parse", "--abbrev-ref", "HEAD")
        rc, lines = check(work, "origin", "refs/heads/main")
        text = "\n".join(lines)
        assert rc == 1, "an unfetched remote tip was not refused (exit %d): %s" % (rc, text)
        assert "is not the remote tip" in text, \
            "the gate did not fetch the tip it was judging, so it could not name the base mismatch: %s" % text
        assert tip[:12] in text, "the refusal does not name the fetched remote tip %s: %s" % (tip[:12], text)
        assert "the remote has 1 commit(s) this base does not" in text, \
            "the refusal does not list the commit the fetch brought: %s" % text
        # the gate judges the branch; it must not move it
        head_after = sh("git", "-C", work, "rev-parse", "HEAD")
        assert head_before == head_after, "the gate moved HEAD from %s to %s" % (head_before, head_after)
        assert sh("git", "-C", work, "rev-parse", "--abbrev-ref", "HEAD") == branch_before, \
            "the gate left the checkout on a different branch"

    def unreadable_remote():
        work, _ = fresh()
        rc, lines = check(work, "nosuchremote", "refs/heads/main")
        text = "\n".join(lines)
        assert rc == 6, "an unreadable remote was not NOT-MEASURED (exit %d): %s" % (rc, text)
        assert "NOT-MEASURED" in text, "the not-measured line does not say so: %s" % text

    case("a branch at the remote tip is clean", at_the_tip)
    case("a fast-forward is clean", fast_forward)
    case("a base one commit behind the remote is refused, naming both shas", behind_refused)
    case("a diverged branch is refused", diverged_refused)
    case("a remote tip that is not in this checkout is fetched and refused, naming both shas", unfetched_tip_refused)
    case("an unreadable remote is NOT-MEASURED, not a pass", unreadable_remote)
    for name, verdict, why in cases:
        print("%-66s %s %s" % (name, verdict, why))
    print("prove: %d of %d case(s) behaved" % (sum(1 for c in cases if c[1] == "PASS"), len(cases)))
    return 0 if ok else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="push-base")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--remote", default=REMOTE)
    ap.add_argument("--ref", default=None,
                    help="the ref to compare against; default is this checkout's own branch, never refs/heads/main")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        return prove()
    if not a.check:
        ap.error("--check or --prove is required")
    repo = os.path.abspath(a.repo)
    ref = a.ref or os.environ.get("ZT_PUSH_REF") or current_ref(repo)
    if not ref:
        print("push-base: NOT-MEASURED - HEAD is detached, so there is no branch ref to read a base for")
        print("  a push that was not checked is not a pass; name the ref with --ref")
        return 6
    rc, lines = check(repo, a.remote, ref)
    for line in lines:
        print(line)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
