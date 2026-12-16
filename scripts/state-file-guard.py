#!/usr/bin/env python3
"""state-file-guard - the loop's own state files must not be committed, and its record must be sealed.

`_shared/GATE-STATE.json` and `_shared/GATE-STATE.md` are written by `scripts/gate-loop.py` on every run. They are the
loop talking to itself, and a commit that carries them is a diff of that conversation rather than a change to the estate.
On 2026-12-10 one landed by accident: a chained `git apply && git commit` ran the commit after the apply had failed, and the
commit carried nothing but these two files under a patch's message. It was reverted; this gate exists so the next one cannot
land at all.

Two paths, two rules, because on 2026-12-15 they turned out to be two different things:

  * the working state is a **cache**. It is rewritten on the next run, a fresh clone has neither file, and a commit that
    carries nothing but them is the loop talking to itself. Refused, unchanged.
  * `gates/GATE-STATE.json` is a **record**: which gate passed when, sealed with a digest and naming the run it came
    from. It cannot be regenerated later, because the question it answers is about a run that has already happened.
    So it lands - but only sealed. A commit that carries it must carry a proof `scripts/gate-proof.py --check` accepts,
    which is what stops this new path from becoming the hole the old one was: an unsealed, hand-edited or empty record
    is refused exactly as a commit of the working state is.

    python3 scripts/state-file-guard.py --repo .                 # the newest commit, and anything staged
    python3 scripts/state-file-guard.py --repo . --range A..B    # every commit in a range

Exit 0 when no commit in scope touches either path, 1 when one does and names it, 3 when it cannot tell (no git, no commit,
no proof tool to judge a record with).
"""
import argparse
import os
import subprocess
import sys
import tempfile

PATHS = ("_shared/GATE-STATE.json", "_shared/GATE-STATE.md")
PROOF = "gates/GATE-STATE.json"
PROOF_TOOL = os.path.join("scripts", "gate-proof.py")


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)


def proof_problem(root, sha):
    """(problem, None) for the record this commit carries: (None, None) when it verifies.

    The record is judged by the tool that writes it, not by a second reading of its shape here. Two readings of one
    schema drift, and the copy inside the guard would be the one that stopped being true.
    """
    tool = os.path.join(root, PROOF_TOOL)
    if not os.path.isfile(tool):
        return "CANNOT CHECK", None
    blob = git(root, "show", "%s:%s" % (sha, PROOF))
    if blob.returncode != 0:
        return "the commit names %s and git cannot produce it" % PROOF, None
    fd, tmp = tempfile.mkstemp(prefix="gate-state-proof-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(blob.stdout)
        run = subprocess.run([sys.executable, tool, "--repo", root, "--check", "--file", tmp],
                             capture_output=True, text=True)
        out = ((run.stdout or "") + (run.stderr or "")).strip()
        if run.returncode == 0:
            return None, out
        named = "; ".join(l.replace("gate-proof/1  RED  ", "") for l in out.splitlines() if l.strip())
        return named or "%s does not verify (gate-proof exit %d)" % (PROOF, run.returncode), None
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def main(argv=None):
    ap = argparse.ArgumentParser(prog="state-file-guard")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--range", default=None, help="a git range; default is the newest commit")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)

    if git(root, "rev-parse", "--git-dir").returncode != 0:
        print("state-file-guard/1  CANNOT CHECK  this is not a git checkout")
        return 3

    # What must never land is a commit whose whole content is the loop's state. A branch that ran the loop will differ
    # from its base in these files and that is normal; a commit that carries nothing else is the loop talking to itself,
    # which is what landed by accident on 2026-12-10 when a chained apply-and-commit ran the commit after the apply failed.
    if a.range:
        commits = git(root, "rev-list", a.range).stdout.split()
    else:
        head = git(root, "rev-list", "-1", "HEAD").stdout.strip()
        commits = [head] if head else []
    if not commits:
        print("state-file-guard/1  CANNOT CHECK  no commit to judge")
        return 3

    offenders = []
    unsealed = []
    checked = []
    for sha in commits:
        files = [f.strip() for f in git(root, "show", "--name-only", "--pretty=format:", sha).stdout.split("\n") if f.strip()]
        hit = sorted({f for f in files if f in PATHS})
        if hit and len(files) == len(hit):
            offenders.append((sha, hit))
        if PROOF in files:
            problem, clean = proof_problem(root, sha)
            if problem == "CANNOT CHECK":
                print("state-file-guard/1  CANNOT CHECK  %s carries %s and %s is not here, so the record cannot be "
                      "judged" % (sha[:9], PROOF, PROOF_TOOL))
                return 3
            if problem:
                unsealed.append((sha, problem))
            else:
                checked.append((sha, clean or ""))
    rng = a.range or "HEAD"

    staged = [l[3:].strip() for l in git(root, "status", "--porcelain").stdout.splitlines()
              if l[:2].strip() and l[3:].strip() in PATHS]

    if offenders or staged or unsealed:
        for sha, hit in offenders:
            print("state-file-guard/1  RED  %s carries nothing but the loop's own state: %s" % (sha[:9], ", ".join(hit)))
        for sha, problem in unsealed:
            print("state-file-guard/1  RED  %s carries an unsealed %s: %s" % (sha[:9], PROOF, problem))
        for f in staged:
            print("state-file-guard/1  RED  %s is staged; the loop writes it, not a commit" % f)
        print("state-file-guard/1  a commit whose only content is the gate loop's state is the loop talking to itself, "
              "and a record of which gate passed when is only worth its seal")
        return 1

    print("state-file-guard/1  CLEAN  %d commit(s) checked in %s, none carries only the loop's state%s"
          % (len(commits), rng,
             "" if not checked else "; %d record(s) sealed: %s" % (len(checked), checked[-1][1] or PROOF)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
