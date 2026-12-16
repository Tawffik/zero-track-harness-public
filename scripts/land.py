#!/usr/bin/env python3
"""land - the gate list, the claim check and the push in one command, with no chain to compose by hand.

`scripts/push.py` is the route to a push. This is the same route with the one thing push.py cannot do: a red gate can be
declared red for this push, by name, with its reason, on the command line - so the bypass is per-gate, per-push and
printed in the output instead of being decided by whoever remembers.

    python3 scripts/land.py [--red 'gate :: reason']...

What it does, in order:

  1. refuses a dirty tree, so what is pushed is what was checked;
  2. reads the branch's tip from the remote (fetching that one ref if this checkout does not hold it) and refuses a push
     that is not a fast-forward of it;
  3. runs `scripts/gate-loop.py --pre-push`, the same list push.py runs, and classifies the reds with push.py's own rule:
     a red with a declared owner is declared, a red with none blocks. An undeclared red refuses the push unless
     `--red 'gate :: reason'` names it, and a `--red` naming a gate that is not blocking in this run is itself refused -
     a declaration for a gate that is not red is a claim about nothing;
  4. runs `scripts/message-claim.py --range <remote tip>..HEAD` and refuses on any exit but 0;
  5. pushes, then reads the remote again and fails unless the tip it reports is this HEAD.

On 2026-12-10 this chain was typed by hand as `message-claim.py ... ; git push` with `;` where `&&` belonged: the claim
check exited 1 and the commit went out anyway. A rule in a note did not stop that. A command that runs the checks itself,
and refuses, does. It is not cheaper than the gated route, which is the point: the habit it teaches is the one we want.
"""

import os
import re
import subprocess
import sys

REMOTE = "origin"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def refuse(why, detail=""):
    print(f"land refused: {why}")
    if detail:
        print(detail)
    print("Nothing was pushed.")
    return 1


def parse(argv):
    """({gate: reason}, None) or (None, refusal). Every --red is `gate :: reason` and both halves are required."""
    reds = {}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            return None, "help"
        if arg != "--red":
            return None, f"unrecognised argument(s): {arg} - the only flag is --red 'gate :: reason'"
        i += 1
        if i >= len(argv):
            return None, "--red with no value"
        value = argv[i]
        i += 1
        gate, sep, reason = value.partition("::")
        gate, reason = gate.strip(), reason.strip()
        if not sep or not gate or not reason:
            return None, f"--red needs 'gate :: reason' and got {value!r}; a declaration with no reason is a bypass"
        if gate in reds:
            return None, f"--red names {gate} twice"
        reds[gate] = reason
    return reds, None


def gate_step(root, tip, declared_reds):
    """None when the gates allow this push, otherwise the refusal. Runs push.py's list and push.py's rule."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import push as pushmod
    except Exception as exc:  # noqa: BLE001 - any import failure refuses; it must never skip the gates
        return f"scripts/push.py could not be imported ({exc}), so the gate list was not classified and nothing is judged"
    loop = os.path.join(root, "scripts", "gate-loop.py")
    if not os.path.isfile(loop):
        return "scripts/gate-loop.py is not here, so no gate ran and nothing was checked"
    print("land: running python3 scripts/gate-loop.py --repo . --pre-push")
    run = subprocess.run([sys.executable, loop, "--repo", ".", "--pre-push"], cwd=root, capture_output=True, text=True)
    output = ((run.stdout or "") + (run.stderr or "")).strip()
    tail = "\n".join(output.splitlines()[-3:])
    if tail:
        print(tail)
    if run.returncode == 0:
        print("land: the gate list is green")
        if declared_reds:
            return (f"--red names {', '.join(sorted(declared_reds))} and every gate is green; a declaration for a gate "
                    "that is not red is a claim about nothing")
        return None
    found = pushmod.RED.search(output)
    if not found:
        return (f"the gate list is not green (exit {run.returncode}) and the loop named no gate in its output, so "
                f"nothing can be classified: {tail}")
    # The proof column has to be the one this run measured. `pushmod.classify` reads `_shared/GATE-STATE.json` by
    # default, and the pre-push path deliberately writes no state, so every push classified its reds against proof as
    # it stood at the last full run - on 2026-12-10 that was 05:40, six hours old, and seven gates read UNPROVEN in
    # `land` while the loop in the same run printed `[proven: ...]` beside them. A stale copy of a proof is the same
    # failure as a stale copy of a rule: the copy that drifts is the one being acted on.
    proof = {}
    for line in output.splitlines():
        m = re.match(r"^([a-z0-9][a-z0-9-]*)\s+(?:PASS|FAIL|NOT-PROVEN|NOT-MEASURED|FINDING)\s+[\d.]+s\s+\[(UN)?PROVEN:",
                     line)
        if m:
            proof[m.group(1)] = (not m.group(2), "")
    blocking, declared, unproven = pushmod.classify(root, found.group(2), base=tip, proof=proof or None)
    pushmod.report(blocking, declared, unproven)
    if unproven:
        print(f"land: {len(unproven)} red(s) are UNPROVEN and warn only ({', '.join(g for g, _ in unproven)}); an "
              "unproven gate asserts nothing")
    names = {g for g, _ in blocking}
    stray = sorted(set(declared_reds) - names)
    if stray:
        return (f"--red names {', '.join(stray)}, which is not a blocking red in this run; a declaration for a gate "
                "that is not red is a claim about nothing")
    missing = sorted(names - set(declared_reds))
    if missing:
        return (f"{len(missing)} blocking red(s) are undeclared for this push: {', '.join(missing)}. Declare each one "
                "with --red 'gate :: reason' or fix it")
    for gate in sorted(declared_reds):
        print(f"land: declared red for this push - {gate} :: {declared_reds[gate]}")
    return None


def main():
    declared_reds, why = parse(sys.argv[1:])
    if why == "help":
        print(__doc__.strip())
        return 0
    if why:
        print(f"land refused: {why}")
        return 1

    if git("rev-parse", "--show-toplevel").returncode != 0:
        return refuse("this is not a git repository, so there is nothing to push")

    head = git("symbolic-ref", "--quiet", "--short", "HEAD")
    if head.returncode != 0:
        return refuse("HEAD is detached, so the branch to push is not decided by this checkout")
    branch = head.stdout.strip()
    ref = f"refs/heads/{branch}"

    dirty = [line for line in git("status", "--porcelain").stdout.splitlines()
             if line[:2].strip() and not line.startswith("??")]
    if dirty:
        return refuse(f"the working tree is dirty ({len(dirty)} tracked path(s)), so what would be pushed is not "
                      "what was checked", "\n".join(dirty[:10]))

    sha = git("rev-parse", "HEAD").stdout.strip()
    ls = git("ls-remote", REMOTE, ref)
    if ls.returncode != 0:
        return refuse(f"could not read {ref} from {REMOTE}, so there is no base to read the checks against - a "
                      "missing credential reads exactly like a missing branch here, and both refuse",
                      ((ls.stdout or "") + (ls.stderr or "")).strip())
    tip = ls.stdout.split()
    tip = tip[0] if tip else ""
    if not tip:
        return refuse(f"{REMOTE} reports no {ref}, so there is no base to read the checks against")
    if git("cat-file", "-e", f"{tip}^{{commit}}").returncode != 0:
        git("fetch", "--no-tags", "--quiet", REMOTE, ref)
        if git("cat-file", "-e", f"{tip}^{{commit}}").returncode != 0:
            return refuse(f"{REMOTE} reports {tip[:12]} for {ref} and this checkout does not hold it")
    if tip == sha:
        print(f"land: nothing to push, {branch} is already at {sha[:12]}")
        return 0
    if git("merge-base", "--is-ancestor", tip, sha).returncode != 0:
        return refuse(f"this is not a fast-forward: {REMOTE} has {tip[:12]}, this checkout has {sha[:12]}. "
                      "Fetch and rebase, or say out loud that this is a rewrite")

    print(f"land: gating {tip[:12]}..{sha[:12]} and pushing {branch}")
    refused = gate_step(os.path.abspath("."), tip, declared_reds)
    if refused:
        return refuse(refused)

    chk = subprocess.run([sys.executable, "scripts/message-claim.py", "--repo", ".", "--range", f"{tip}..{sha}"],
                         capture_output=True, text=True)
    out = ((chk.stdout or "") + (chk.stderr or "")).strip()
    if out:
        print(out)
    if chk.returncode != 0:
        return refuse(f"a commit message claims something its diff does not carry (message-claim exit "
                      f"{chk.returncode}); the claim check read {tip[:12]}..{sha[:12]} and the push would send {ref}")

    push = git("push", "--quiet", REMOTE, f"HEAD:{ref}")
    if push.returncode != 0:
        return refuse("git push failed", ((push.stdout or "") + (push.stderr or "")).strip())

    after = git("ls-remote", REMOTE, ref).stdout.split()
    after = after[0] if after else ""
    if after != sha:
        print(f"land: pushed, and {REMOTE} reports {after[:12] or 'nothing'} for {ref} where this HEAD is {sha[:12]}")
        return 1
    print(f"land: {ref} is at {after}")
    print("land: pushed after the gate list, the claim check and the remote read; every red was declared above.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
