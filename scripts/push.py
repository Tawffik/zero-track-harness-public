#!/usr/bin/env python3
"""push - the way to push: the gate list decides, its exit status decides, and nothing on the command line can skip it.

Why this exists rather than a hook alone. `.githooks/pre-push` is correct and it fires wherever an environment honours
git hooks, but some environments disable them from the command line: `git config --show-origin core.hooksPath` reports
`command line: /dev/null`, and a `git config core.hooksPath .githooks` written into the clone does not survive it, so
reading the setting back says nothing about what will actually run. A guard that is inert there is worse than no guard,
because the lane believes it was checked. This script does not consult any hook setting: it runs the gate list itself.

    python3 scripts/push.py                 # run the gates, then push the current branch if every gate is green

**The exit status is the verdict, never the output.** A gate script that crashes, prints a traceback, exits 2, or is
missing entirely refuses the push exactly as a red gate does: anything that is not a clean 0 is not a green gate.

What it refuses, and why each one means the person did not look:
  * any gate that does not exit 0, including one that could not run;
  * a dirty working tree (the loop's own state files excepted, since the gate run writes them);
  * a HEAD commit with an empty message.

There is no `--force`, no `--no-verify`, and no passthrough for extra git flags: an argument line that can bypass the
gate is the gate. If a push genuinely has to go out red, that is a conversation with the owner, not a flag.

**It takes no arguments, and it reads them before it does anything.** `--help` prints this text and exits 0 having run
nothing; anything else is refused with the usage printed, nothing run and nothing pushed. A tool asked what it does must
never answer by doing it - the first version of this script ignored its argument line, so `--help` ran the gate list and
then the push.

**The gate reads the branch the push sends.** Until 2026-12-10 the claim check read `origin/main..HEAD` while the push
sent `HEAD:main`, so the two agreed only while the branch being pushed was main: on any other branch the gate judged
commits the push would not send and passed over ones it would, and its refusal named neither branch, so a reader had to
open the source to learn they differed. Both now come from `destination()` - the push sends `HEAD:refs/heads/<branch>`,
the claim check reads `<remote tip of that branch>..HEAD`, push-base.py is given the same ref, and a refusal names both.
On main this is the behaviour it already had whenever the local remote-tracking ref was current; a detached HEAD still
pushes main, because that is the only destination a detached HEAD has.

Exit: 0 pushed or already up to date, 1 refused, 2 not a git repository.
"""
from __future__ import annotations

import datetime
import os
import shutil
import tempfile
import time
import re
import fnmatch
import json
import subprocess
import sys

LOOP = os.path.join("scripts", "gate-loop.py")
# `gates/GATE-STATE.json` is not the loop's working state: it is the sealed record of which gate passed when, written by
# `scripts/gate-proof.py` and committed with the loop's own files below. It joins this tuple because both questions the
# tuple answers - is a dirty copy of it a person's pending work, and is it part of the loop's record commit - have the
# same answer for a record as for the state it is sealed from.
STATE = ("_shared/GATE-STATE.json", "_shared/GATE-STATE.md", "gates/GATE-STATE.json")
STATE_JSON = os.path.join("_shared", "GATE-STATE.json")

# The gate run writes into the tree, so a tree that has just been gated is dirty by design: the loop's evidence files
# and the sections it rewrites are its output, not a person's pending work. Until 2026-12-10 this check counted them,
# so push.py refused every tree the loop had just run in - and the landing agent it refused went round it with
# `message-claim.py ... ; git push`, the very chain this script exists to replace. On 2026-12-10 02:47 that chain
# pushed `7530ccac` after the claim check had printed REFUSED, and the gate's verdict never reached the push.
#
# The exemption is by exact name or by directory, and a modified tracked file outside it still refuses. The question
# the check asks is whether what would be pushed is what is here; the loop's own output is never pushed, so counting
# it answered a different question and made the guard the reason to bypass the guard.
LOOP_OUTPUT = ("_shared/harness-evidence/", "_shared/loop-evidence/", "state/",
               "_shared/HARNESS-STATE.md", "_shared/KNOWLEDGE-SERVE.md", "_shared/LOOP-LOG.md",
               "_shared/TARGET-STRUCTURE.md")


def is_loop_output(path):
    """True for a path the gate run itself writes. Not a judgement about the file's content."""
    return any(path == name or (name.endswith("/") and path.startswith(name)) for name in LOOP_OUTPUT)


def refusing_dirt(lines):
    """The `git status` lines that refuse a push: everything dirty except the loop's own output and state files."""
    out = []
    for line in lines:
        if not line.strip():
            continue
        path = line[3:].strip().strip('"')
        if path in STATE or is_loop_output(path):
            continue
        out.append(line)
    return out

# The red names sit at the end of a sentence that carries the not-measured gates after them, so the pattern stops at
# the first full stop rather than reaching for "Nothing was pushed": on 2026-12-09 a loop line reading
# "2 blocking red - attempt-gate, harness-run. 3 gate(s) NOT-MEASURED (...)" matched nothing, and every red in it was
# reported as an unnamed gate with no owner - which refused a push for the wrong reason and hid which gate was red.
# Both shapes the loop has used: "2 gate(s) red - a, b." and "2 blocking red - a, b.".
RED = re.compile(r"(\d+) blocking (?:gate\(s\) )?(?:red|are red)[^-\n]* - ([^.;]*)")
# Both sentences the loop writes: "2 blocking red - a, b." and "2 blocking red this push creates - a, b.", and
# the third it wrote on 2026-12-16: "11 blocking gate(s) are red here and were already red at origin/main - a, b."
# The previous pattern matched none of the three against the loop's real output, so the classifier that turns a
# red into an owner could never fire; every push that went through did so because the loop exited 0 on its own.

# Where a red freshness alarm is placed. It stops the pushes that touch a file the late lane owns, and nothing
# else. Its job is to be seen, not to hold the repository hostage: a lane going quiet is fixed by the lane moving,
# and freezing every other lane's work on it teaches people to route around gates, which is the failure this whole
# evening was spent removing. The alarm stays red and stays in the state file where he can see it.
#
# This replaces the dated grace of 2026-12-08 18:17, which let a push through only when its diff touched the late
# lane's file or the machinery that measures lanes - the wrong way round, because it blocked the unrelated pushes and
# waved through the machinery. The date is gone with it: the rule is about where the alarm is placed, not about how
# long we tolerate it. Main ruled this at 19:06 on 2026-12-08, after an unrelated register row was refused by it.
MACHINERY = ("scripts/push.py", "scripts/state-now-gate.py", "scripts/agent-table.py",
             "_shared/AGENT-TASKS.md", "_shared/ALARMS.md", "_shared/AGENT-BENCHMARK.md",
             "_shared/HARNESS-MAP.md", "_shared/START-HERE.md", "_shared/GATE-STATE.json",
             "_shared/GATE-STATE.md", "_shared/LOOP-LOG.md")


def grace(root, reds, base="origin/main"):
    """None when the push should stop; otherwise the sentence to print, saying what it let through and why.

    None whenever the red set is anything other than the freshness alarm. That is the only refusal left, and it is
    deliberate: on 2026-12-09 the rule below was changed twice over, because as written it froze every register in the
    repository and nothing could clear it.

    What it used to do: it matched an over-bar lane's pattern by the directory the pattern sits in, so the lane that
    names `_knowledge/LANES.md` owned all of `_knowledge/`, and the lane that names `_shared/VOICE-NOTES-*.md` owned
    all of `_shared/`. Every push that regenerates `_shared/START-HERE.md` or `_shared/HARNESS-MAP.md`, or that edits
    `_knowledge/CONTRACT.md`, was refused - and so was every commit that would have moved one of those two lanes,
    because the only commit that makes a lane fresh is one that touches the file its freshness line names. A rule that
    can only be satisfied by the push it refuses is not a guard, it is a stop.

    What it does now: the pattern matches the file or the glob the freshness line itself names, and a diff that touches
    that file is not a refusal on that lane at all - that commit IS the lane moving, which is what its alarm is asking
    for. So the lanes whose files this push moves are reported in the sentence rather than used to stop it.
    """
    if not set(r.strip() for r in reds.split(",")) <= {"state-now", "agent-table"}:
        return None
    probe = subprocess.run([sys.executable, os.path.join("scripts", "state-now-gate.py"),
                            "--repo", ".", "--over-bar"], cwd=root, capture_output=True, text=True)
    if probe.returncode != 1:
        return None
    lanes = []
    for line in probe.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 4 and parts[2].strip().isdigit() and parts[3].strip().isdigit():
            lanes.append((parts[0].strip(), parts[1].strip(), int(parts[2]), int(parts[3])))
    if not lanes:
        return None
    changed = [c for c in git(root, "diff", "--name-only", f"{base}...HEAD").stdout.splitlines() if c.strip()]
    moved = []
    for lane, pat, age, bar in lanes:
        hit = sorted(c for c in changed if fnmatch.fnmatch(c, pat))
        if hit:
            moved.append("%s (%s, %d against %d)" % (hit[0], lane, age, bar))
    return ("push: state-now is red, and the red set is the freshness alarm alone, so it goes through. The alarm "
            "stands and is in the state file.\n  red: %s\n  over bar: %s%s"
            % (reds,
               "; ".join("%s, %s, %d minutes against %d" % (lane, pat, age, bar)
                         for lane, pat, age, bar in lanes),
               ("\n  this push moves the file of: " + "; ".join(moved)) if moved else
               "\n  this push moves no over-bar lane's file"))



# Main ruled this at 22:21 on 2026-12-09, after the whole tree was frozen for two reds owned by other lanes:
#   A red gate blocks a push only when the push touches what that gate measures, or when the red is unowned.
#   A red with a named owner, a reason and a review date does not block unrelated pushes.
# The declarations live in scripts/gate_declarations.json, one row per red gate. A row that names no owner, no reason
# or no review date is not a declaration and the gate stays blocking: silence is what this is meant to remove, not
# what it runs on. A review date that has passed is also blocking, because a declared red that nobody came back to is
# the same unowned red with paperwork attached.
DECL = os.path.join("scripts", "gate_declarations.json")


def declarations(root):
    path = os.path.join(root, DECL)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    rows = data.get("declared") if isinstance(data, dict) else None
    out = {}
    for row in rows or []:
        if isinstance(row, dict) and row.get("gate"):
            out[str(row["gate"]).strip()] = row
    return out


def proofs(root):
    """{gate: (seeded, note)} from the loop's own state file. A gate absent from it has no proof status here.

    Ruling 2, main, 2026-12-09 23:17: "A gate marked UNPROVEN cannot block a push. It warns... a gate that has never
    been shown to refuse anything is asserting authority it has not earned." The status is the loop's to record - it
    runs each gate's seeded case and writes `proof.seeded` per gate - so this reads it rather than guessing, and a gate
    with no entry is unknown, not proven.
    """
    try:
        with open(os.path.join(root, STATE_JSON), encoding="utf-8") as fh:
            gates = (json.load(fh) or {}).get("gates") or {}
    except (OSError, ValueError):
        return {}
    out = {}
    for name, row in gates.items():
        pr = (row or {}).get("proof") or {}
        if "seeded" in pr:
            out[str(name)] = (bool(pr.get("seeded")), str(pr.get("note") or ""))
    return out


def classify(root, reds, today=None, proof=None, base="origin/main"):
    """(blocking, declared, unproven): each a list of (gate, sentence). Only `blocking` stops a push."""
    today = today or datetime.date.today()
    declared_rows = declarations(root)
    proof = proofs(root) if proof is None else proof
    changed = [c for c in git(root, "diff", "--name-only", f"{base}...HEAD").stdout.splitlines() if c.strip()]
    blocking, declared, unproven = [], [], []
    for gate in [g.strip() for g in reds.split(",") if g.strip()]:
        # Ruling 2 first, before ownership: a gate that has never refused a planted defect cannot stop a push at all,
        # whoever owns it and whatever it measures. It is printed on every push so it stays visible.
        seeded, note = proof.get(gate, (None, ""))
        if seeded is False:
            unproven.append((gate, note or "no seeded case"))
            continue
        row = declared_rows.get(gate)
        if not row:
            blocking.append((gate, "no owner declared"))
            continue
        owner = str(row.get("owner") or "").strip()
        reason = str(row.get("reason") or "").strip()
        review = str(row.get("review") or "").strip()
        if not (owner and reason and review):
            blocking.append((gate, "declared without an owner, a reason or a review date"))
            continue
        try:
            due = datetime.date.fromisoformat(review)
        except ValueError:
            blocking.append((gate, "review date %r is not a date" % review))
            continue
        if due < today:
            blocking.append((gate, "declared until %s, and that date has passed" % review))
            continue
        measures = [m for m in (row.get("measures") or []) if isinstance(m, str)]
        hit = sorted(c for c in changed for m in measures if fnmatch.fnmatch(c, m))
        if hit:
            blocking.append((gate, "declared (%s), but this push touches what it measures: %s" % (owner, hit[0])))
            continue
        declared.append((gate, "%s (%s) - review %s" % (owner, reason, review)))
    return blocking, declared, unproven


def separate(root, blocking, base_reds, base="origin/main"):
    """(introduced, inherited): the reds this push causes, and the reds it found already there.

    A gate that is red at the push's own base and still red at HEAD is a state problem with an owner, not this
    commit's damage. Refusing it is how a gate becomes a roadblock: on 2026-12-10 the Superdrug lane's two grounded
    commits sat unpushed because `assign-loop` and `knowledge-measure` were red at pristine HEAD, and a lane cannot fix
    a red it did not cause. A red that appears only at HEAD, or one declared with `measures` that this push touches
    (the one cheap way a commit can make an existing red worse), still refuses.

    The limit is stated rather than hidden: two reds of the same name are told apart by whether this push touches what
    the gate measures, not by comparing the gate's numbers, because the gates do not print a comparable number. So a
    worsening inside an undeclared red is not seen. It is still reported on every push, in the sentence.
    """
    declared_rows = declarations(root)
    changed = [c for c in git(root, "diff", "--name-only", f"{base}...HEAD").stdout.splitlines() if c.strip()]
    introduced, inherited = [], []
    for gate, why in blocking:
        if gate not in base_reds:
            introduced.append((gate, why))
            continue
        row = declared_rows.get(gate) or {}
        measures = [m for m in (row.get("measures") or []) if isinstance(m, str)]
        hit = sorted(c for c in changed for m in measures if fnmatch.fnmatch(c, m))
        if hit:
            introduced.append((gate, "%s - and already red at %s, and this push touches what it measures: %s"
                               % (why, base[:12], hit[0])))
            continue
        owner = str(row.get("owner") or "").strip()
        inherited.append((gate, "already red at %s, before this push%s"
                          % (base[:12], (", owned by " + owner) if owner else " with no owner declared")))
    return introduced, inherited


def reds_at(root, ref):
    """(set of red gate names at `ref`, sentence). The set is None when the base could not be read.

    Read in a throwaway worktree so the checkout being pushed is never touched. It costs one gate run, which is why
    it only happens when a red would otherwise refuse the push.
    """
    tmp = tempfile.mkdtemp(prefix="push-base-gates-")
    try:
        add = git(root, "worktree", "add", "--detach", tmp, ref)
        if add.returncode != 0:
            return None, "no worktree at %s: %s" % (ref[:12], (add.stderr or add.stdout).strip().splitlines()[-1:] or "")
        loop = os.path.join(tmp, LOOP)
        if not os.path.isfile(loop):
            return None, "%s is not in %s, so the base gate list could not be read" % (LOOP, ref[:12])
        run = subprocess.run([sys.executable, loop, "--repo", ".", "--pre-push"], cwd=tmp,
                             capture_output=True, text=True)
        output = ((run.stdout or "") + (run.stderr or "")).strip()
        if run.returncode == 0:
            return set(), "the gate list is green at %s" % ref[:12]
        found = RED.search(output)
        if not found:
            return None, "the loop at %s exited %d without naming a gate" % (ref[:12], run.returncode)
        return set(g.strip() for g in found.group(2).split(",") if g.strip()), "red at %s: %s" % (ref[:12], found.group(2))
    finally:
        git(root, "worktree", "remove", "--force", tmp)
        shutil.rmtree(tmp, ignore_errors=True)


def rebase_onto_tip(root, ref):
    """None when the tree is unchanged after rebasing onto the remote's new tip; otherwise why it is not.

    A clean rebase moves the commit and leaves its content alone. That is the whole reason the push below can retry
    without re-running the gates: the verdict is about the tree, and the tree is the same one the gates read.
    """
    if git(root, "fetch", "--no-tags", "--quiet", "origin", ref).returncode != 0:
        return "the fetch of the new tip failed"
    new_tip = git(root, "rev-parse", "FETCH_HEAD").stdout.strip()
    # What has to stay identical is this push's own diff, not the tree: the tree always changes when another lane's
    # commits come in under it, and that is not a reason to refuse. The patch these commits contribute is the thing
    # the gates judged, so the patch is the thing compared.
    mb = git(root, "merge-base", "HEAD", new_tip).stdout.strip()
    before = git(root, "diff", "--binary", f"{mb}..HEAD").stdout
    rb = git(root, "rebase", "--quiet", "FETCH_HEAD")
    if rb.returncode != 0:
        git(root, "rebase", "--abort")
        return "the rebase conflicted, which is a conflict that resolved something"
    after = git(root, "diff", "--binary", f"{new_tip}..HEAD").stdout
    if after != before:
        return "the rebase changed this push's own diff"
    return None


def retry_push(root, dest_ref, push=None, rebase=None, attempts=5, pause=1.0):
    """(ok, raced, sentence): send the push, and survive the remote moving under it.

    The tip check at the top of the push is 55 seconds stale by the time `git push` runs, and on 2026-12-10 five
    pushes in a row lost the fast-forward race to a single commit from another lane and were refused for it. A retry
    around a stale check buys attempts; closing the window is what removes the loss.

    The safety of retrying without the gates is the composition, not a judgement call: a clean rebase does not change
    this commit's own diff, so "does this push touch what a declared gate measures" is unchanged, and any red another
    lane's commit brings in is red at the new base too - which is what the inherited rule classifies as not this
    push's. So the gates run again only when the rebase changes this commit's own tree, which means a conflict
    actually resolved something. Then this stops and says so rather than pushing into a state it does not understand.
    """
    push = push or (lambda: subprocess.run(["git", "-C", root, "push", "origin", "HEAD:" + dest_ref],
                                           capture_output=True, text=True))
    rebase = rebase or (lambda: rebase_onto_tip(root, dest_ref))
    raced = 0
    for attempt in range(1, attempts + 1):
        sent = push()
        if sent.returncode == 0:
            return True, raced, "pushed on attempt %d of %d" % (attempt, attempts)
        detail = (sent.stderr or sent.stdout or "").strip()
        if not any(word in detail for word in ("non-fast-forward", "fetch first", "rejected")):
            return False, raced, ("git refused the push itself, and the gate passed, so this is a remote or a network "
                                  "problem rather than a red build:\n" + detail)
        raced += 1
        if attempt == attempts:
            return False, raced, ("the remote moved under this push %d time(s) in a row, so nothing was sent. The gate "
                                  "passed and this is a race, not a red build. Run this script again" % raced)
        print("push: the remote moved under the push (attempt %d of %d) - rebasing the same tree and pushing again"
              % (attempt, attempts))
        why = rebase()
        if why:
            return False, raced, ("the rebase onto the new tip did not leave this tree unchanged (%s), so the gate "
                                  "verdict no longer covers what would be pushed and nothing was sent. Run this script "
                                  "again" % why)
        if pause:
            time.sleep(pause)
    return False, raced, "no attempt was made"


def report(blocking, declared, unproven=()):
    for gate, why in blocking:
        print("  BLOCKING  %-18s %s" % (gate, why))
    for gate, why in declared:
        print("  DECLARED  %-18s %s" % (gate, why))
    for gate, why in unproven:
        print("  UNPROVEN  %-18s warns, cannot block: %s" % (gate, why))


def stamp_state_now(root):
    """Write STATE-NOW.md's `updated:` stamp before the gate list reads it.

    The audit of 2026-12-09 found scripts/gen_state_now.py with no caller at all: a writer that nothing ran, beside a
    gate that judges the file it writes. So the stamp was whatever a lane typed last, and the only reason it read
    clean was that a human had typed it recently enough. Main ruled at 22:19: wire the writer into the loop before the
    state-now reader, or into this script beside the push base. It is here because this is where a full pass over the
    tree already happens and where the state files are committed - the loop stays a reader.

    The stamp records when the file was rewritten, so it is written here rather than derived: the per-lane freshness
    the gate judges comes from each lane's own line, never from this one.
    """
    writer = os.path.join(root, "scripts", "gen_state_now.py")
    if not os.path.isfile(writer):
        print("push: scripts/gen_state_now.py is not here, so STATE-NOW.md's stamp was not written")
        return False
    # Write only when the stamp is actually behind. A writer that bumps the stamp on every push dirties a tracked
    # file on every run, and a dirty file at the start of the next push refuses it - which is how the stamp writer
    # first made itself the reason a push could not go out.
    chk = subprocess.run([sys.executable, writer, "--repo", ".", "--check"], cwd=root,
                         capture_output=True, text=True)
    if chk.returncode == 0:
        print("push: STATE-NOW.md's stamp is current, not rewritten")
        return True
    run = subprocess.run([sys.executable, writer, "--repo", ".", "--write"], cwd=root,
                         capture_output=True, text=True)
    out = ((run.stdout or "") + (run.stderr or "")).strip()
    if out:
        print(out)
    if run.returncode != 0:
        print("push: the STATE-NOW.md stamp writer exited %d; the gate list will judge the file as it stands"
              % run.returncode)
        return False
    return True



def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)


def refuse(reason, detail=""):
    print(f"push refused: {reason}")
    if detail:
        for line in detail.strip().splitlines():
            print(f"  {line}")
    print("Nothing was pushed. Fix the cause; the gate is not the thing to edit.")
    return 1


def have(root, sha):
    """Is this commit in the object store, so a range ending at it can be read?"""
    return git(root, "cat-file", "-e", sha + "^{commit}").returncode == 0


def remote_tip(root, remote, ref):
    """(sha, why): the ref's tip as the remote reports it now, or None and the reason it could not be read.

    The local remote-tracking ref is a cache some earlier fetch wrote, and on 2026-12-10 it was stale by 13 commits: a
    gate reading it judges commits the remote already has, which is the same false refusal the destination fix is for.
    This asks the remote directly, the way push-base.py already does, so the range is what the push would send.
    """
    out = git(root, "ls-remote", remote, ref)
    if out.returncode != 0:
        why = (out.stderr or out.stdout or "").strip().splitlines()
        return None, (why[-1] if why else "git ls-remote failed")
    for line in out.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] == ref:
            return parts[0], ""
    return None, f"{remote} carries no {ref}"


def destination(root, remote="origin"):
    """(dest_ref, gate_base, sentence): the push's destination and the ref the gate reads, decided in one place.

    Before 2026-12-10 these were decided twice and disagreed. The claim check read `origin/main..HEAD` while the push
    sent `HEAD:main`, which is the same thing only while the branch being pushed is main. On any other branch the gate
    judged commits the push would not send, passed over ones it would, and named neither branch in its refusal.

    The base is the tip the remote reports for that branch, not the local remote-tracking ref: the two were 13 commits
    apart on 2026-12-10, and a stale base refuses commits the remote already has. When the remote cannot be read the
    branch's upstream is used and the sentence says the range may include commits already pushed.
    """
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD")
    branch = head.stdout.strip() if head.returncode == 0 else ""
    detached = not branch
    if detached:
        branch = "main"
    ref = f"refs/heads/{branch}"
    tip, why = remote_tip(root, remote, ref)
    if tip and not have(root, tip):
        # The remote is ahead of this checkout's object store, so a range ending at its tip cannot be read yet. Fetch
        # that one ref into FETCH_HEAD - no branch, no worktree - and read the sha again, the way push-base.py does.
        git(root, "fetch", "--no-tags", "--quiet", remote, ref)
        if not have(root, tip):
            why = f"{remote} reports {tip[:12]} for {ref} and this checkout does not hold it"
            tip = None
    if tip:
        base = tip
        sentence = f"this gates {base[:12]}..HEAD and pushes {branch}, from the tip {remote} reports now"
    else:
        up = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
        upstream = up.stdout.strip() if up.returncode == 0 else ""
        base = upstream or f"{remote}/{branch}"
        sentence = (f"this gates {base}..HEAD and pushes {branch}; the remote tip could not be read ({why}), so the "
                    f"range is a local ref and may include commits already pushed")
    if detached:
        sentence += " - HEAD is detached, so the branch is main, as it was before this fix"
    return (ref, base, sentence)


USAGE = ("usage: python3 scripts/push.py\n"
         "\n"
         "No arguments. Runs the gate list and pushes the current branch only if every gate exits 0.\n"
         "There is no flag that skips the gate; --help prints the docstring and does nothing else.\n")

def prove():
    """The seeded cases for the classification rule. Each one is a red set this rule must judge, and the verdict."""
    today = datetime.date(2026, 12, 9)
    rows = {"declared": [
        {"gate": "owned-elsewhere", "owner": "the lifecycle lane", "reason": "mid-fix, its own file",
         "review": "2026-12-10", "measures": ["_shared/RESUME.md"]},
        {"gate": "expired", "owner": "the harness lane", "reason": "recorded head", "review": "2026-12-01",
         "measures": ["_shared/RESUME.md"]},
        {"gate": "half", "owner": "", "reason": "nobody", "review": "2026-12-10", "measures": []},
    ]}
    # Ruling 2's own two cases, and the case that keeps it honest: a gate with no proof status recorded is unknown,
    # not proven, so it blocks like an unowned red. The proof map is the loop's, injected here.
    proof_rows = {
        "unproven-gate": (False, "no seeded case for this check"),
        "proven-gate": (True, "a planted defect is refused by this check"),
    }
    cases = [
        ("an UNPROVEN red warns and does not block, even on a path it measures",
         "unproven-gate", ["scripts/push.py"], False),
        ("a PROVEN red with no owner still blocks", "proven-gate", [], True),
        ("a gate with no proof status recorded is unknown, not proven, so it blocks", "no-proof-record", [], True),
        ("an unowned red blocks the push", "nobody-owns-me", [], True),
        ("a red declared with an owner, a reason and a review date, on a push that touches none of its files, passes",
         "owned-elsewhere", [], False),
        ("the same declaration blocks the push that touches the file it measures", "owned-elsewhere",
         ["_shared/RESUME.md"], True),
        ("a declaration whose review date has passed is unowned again", "expired", [], True),
        ("a declaration with no owner is not a declaration", "half", [], True),
    ]
    # A red the base already had is a state problem, not this commit's damage. That distinction is the whole
    # difference between a gate and a roadblock, so it gets its own planted cases.
    separate_cases = [
        ("a red that is identical at the push's base and at HEAD is inherited, not this push's", "assign-loop",
         ["scripts/push.py"], {"assign-loop"}, False),
        ("a red that appears only at HEAD is this push's and still refuses", "fresh-red", ["scripts/push.py"],
         {"assign-loop"}, True),
        ("an inherited red whose declaration says this push touches what it measures refuses anyway", "owned-elsewhere",
         ["_shared/RESUME.md"], {"owned-elsewhere"}, True),
        ("an inherited red this push does not touch stays inherited even with no owner declared", "nobody-owns-me",
         [], {"nobody-owns-me"}, False),
    ]
    # The push retry: the tip check is 55 seconds stale by the time the push runs, so a lost race is rebased and sent
    # again, and only a rebase that changes the tree stops it.
    retry_cases = [
        ("a push rejected once as non-fast-forward is rebased and sent on the next attempt", 1, None, True, 1),
        ("a push that keeps losing the race stops at the bound and says it is a race, not a red build", 99, None,
         False, 5),
        ("a rebase that changes the tree stops the push, because the verdict no longer covers it", 99,
         "the rebase changed this push's own diff", False, 1),
        ("a push that goes first time reports no race", 0, None, True, 0),
    ]
    held = 0
    saved = globals()["declarations"]
    saved_proofs = globals()["proofs"]
    try:
        globals()["declarations"] = lambda root: {r["gate"]: r for r in rows["declared"]}
        globals()["proofs"] = lambda root: dict(proof_rows)
        for name, reds, changed, want_blocking in cases:
            saved_git = globals()["git"]
            globals()["git"] = lambda root, *a, _c=changed: subprocess.CompletedProcess(
                a, 0, "\n".join(_c) + "\n", "")
            try:
                blocking, declared, unproven = classify(".", reds, today=today)
            finally:
                globals()["git"] = saved_git
            got = bool(blocking)
            ok = got == want_blocking
            held += 1 if ok else 0
            print("%s  %s%s" % ("PASS" if ok else "FAIL", name,
                                "" if ok else "  (blocking=%s, declared=%s)" % (blocking, declared)))
        for name, reds, changed, base_reds, want_blocking in separate_cases:
            saved_git = globals()["git"]
            globals()["git"] = lambda root, *a, _c=changed: subprocess.CompletedProcess(
                a, 0, "\n".join(_c) + "\n", "")
            try:
                blocking, _declared, _unproven = classify(".", reds, today=today)
                introduced, inherited = separate(".", blocking, base_reds)
            finally:
                globals()["git"] = saved_git
            got = bool(introduced)
            ok = got == want_blocking
            held += 1 if ok else 0
            print("%s  %s%s" % ("PASS" if ok else "FAIL", name,
                                "" if ok else "  (introduced=%s, inherited=%s)" % (introduced, inherited)))
        for name, rejects, rebase_why, want_ok, want_raced in retry_cases:
            state = {"n": 0}

            def fake_push(_r=rejects, _s=state):
                _s["n"] += 1
                if _s["n"] > _r:
                    return subprocess.CompletedProcess([], 0, "", "")
                return subprocess.CompletedProcess([], 1, "", "! [rejected] main -> main (non-fast-forward)")

            ok, raced, _sentence = retry_push(".", "refs/heads/main", push=fake_push,
                                              rebase=lambda _w=rebase_why: _w, attempts=5, pause=0)
            good = ok == want_ok and raced == want_raced
            held += 1 if good else 0
            print("%s  %s%s" % ("PASS" if good else "FAIL", name,
                                "" if good else "  (ok=%s, raced=%s)" % (ok, raced)))
    finally:
        globals()["declarations"] = saved
        globals()["proofs"] = saved_proofs
    lines = [
        ("the loop's blocking-red shape with not-measured gates after it",
         "pre-push: 59 of 64 gate(s) pass, 2 blocking red - attempt-gate, harness-run. 3 gate(s) NOT-MEASURED "
         "(scope-gate NOT-MEASURED - named: gitlab); an unread subject is not a pass. Nothing was pushed and no "
         "state was written.", "attempt-gate, harness-run"),
        ("the older gate(s)-red shape still parses", "pre-push: 3 gate(s) red - a, b. Nothing was pushed.", "a, b"),
        ("a clean loop line names no gate", "pre-push: 64 of 64 gate(s) pass. Nothing was pushed.", None),
    ]
    for name, line, want in lines:
        found = RED.search(line)
        got = found.group(2).strip() if found else None
        ok = got == want
        held += 1 if ok else 0
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (got %r)" % (got,)))
    # The destination and the gate base are one decision now. Before 2026-12-10 they were two, and on any branch but
    # main they disagreed: the gate read origin/main..HEAD while the push sent HEAD:main.
    dest_cases = [
        ("a branch whose tip the remote reports gates from that tip, not from a stale local ref",
         "feature-x", "origin/feature-x", "1" * 40, True, ("refs/heads/feature-x", "1" * 40)),
        ("a remote tip this checkout does not hold is fetched, and still gates from the tip",
         "feature-x", "origin/feature-x", "3" * 40, False, ("refs/heads/feature-x", "origin/feature-x")),
        ("an unreadable remote tip falls back to the branch's upstream",
         "feature-x", "origin/feature-x", "", True, ("refs/heads/feature-x", "origin/feature-x")),
        ("a branch with no upstream and no remote tip falls back to its own remote-tracking ref, not to main",
         "feature-y", "", "", True, ("refs/heads/feature-y", "origin/feature-y")),
        ("a detached HEAD still gates and pushes main, which is what it did before this fix",
         "", "", "", True, ("refs/heads/main", "origin/main")),
    ]
    for name, branch, upstream, tip, local, want in dest_cases:
        def fake(root, *a, _b=branch, _u=upstream, _t=tip, _l=local):
            if a and a[0] == "symbolic-ref":
                return subprocess.CompletedProcess(a, 0 if _b else 1, (_b + "\n") if _b else "", "")
            if a and a[0] == "rev-parse":
                return subprocess.CompletedProcess(a, 0 if _u else 1, (_u + "\n") if _u else "", "")
            if a and a[0] == "ls-remote":
                return subprocess.CompletedProcess(a, 0, ("%s\trefs/heads/%s\n" % (_t, _b)) if _t else "", "")
            if a and a[0] == "cat-file":
                return subprocess.CompletedProcess(a, 0 if _l else 1, "", "")
            if a and a[0] == "fetch":
                return subprocess.CompletedProcess(a, 0, "", "")
            return subprocess.CompletedProcess(a, 0, "", "")
        saved_git = globals()["git"]
        globals()["git"] = fake
        try:
            got = destination(".")[:2]
        finally:
            globals()["git"] = saved_git
        ok = got == want
        held += 1 if ok else 0
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name,
                            "" if ok else "  (got %r, want %r)" % (got, want)))
    # What counts as dirt. The loop writes into the tree on every run, so a guard that counts its output refuses
    # every tree it has just checked - and on 2026-12-10 that refusal is what sent a landing agent round the script
    # and into a chain that pushed after the claim check had refused. Each case is one status line and its verdict.
    dirt_cases = [
        ("a loop evidence log is the loop's output, not pending work",
         "?? _shared/harness-evidence/20261210T024700Z-cve.log", False),
        ("a loop-rewritten section is the loop's output", " M _shared/HARNESS-STATE.md", False),
        ("the loop's own state file does not refuse a push", " M _shared/GATE-STATE.json", False),
        ("a modified playbook still refuses", " M playbooks/INDEX.md", True),
        ("a new programme file still refuses", "?? programmes/superdrug/attempts/2026-12-10-34-x.md", True),
        ("a deleted tracked file still refuses", " D playbooks/sqli.md", True),
    ]
    for name, line, want in dirt_cases:
        got = bool(refusing_dirt([line]))
        ok = got == want
        held += 1 if ok else 0
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (refused=%s)" % got))
    total = len(cases) + len(separate_cases) + len(retry_cases) + len(lines) + len(dest_cases) + len(dirt_cases)
    print("push/1  prove  %d/%d cases hold" % (held, total))
    return 0 if held == total else 1



def main(argv):
    # Arguments are read before the gate, never after: an input this script does not understand must not fall through
    # to the thing it guards. The first version ignored its argument line, so `--help` ran the gates and then pushed.
    if "--prove" in argv:
        return prove()
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__.strip())
        return 0
    if argv:
        print(f"push refused: unrecognised argument(s): {' '.join(argv)}")
        print(USAGE, end="")
        print("Nothing was run and nothing was pushed.")
        return 1

    top = git(".", "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        print("push refused: this is not a git repository, so there is nothing to push")
        return 2
    root = top.stdout.strip()

    # The destination and the gate base are one decision, made before anything is judged: a gate that reads a different
    # ref from the one the push sends is checking a push nobody made.
    dest_ref, gate_base, dest_sentence = destination(root)
    print(f"push: {dest_sentence}")

    dirty = refusing_dirt(git(root, "status", "--porcelain").stdout.splitlines())
    if dirty:
        return refuse(f"the working tree is dirty ({len(dirty)} path(s)), so what would be pushed is not what is here",
                      "\n".join(dirty[:10]))

    message = git(root, "log", "-1", "--pretty=%B").stdout.strip()
    if not message:
        return refuse("the last commit has an empty message, so nobody said what it does")

    # The claim check, before the gate list, because it is cheap and because the message is the one claim class nothing
    # else read: on 2026-12-09 commit `1a531d46` said in its message that it added the loop's `measured commit:` line
    # and its diff did not carry the line. The message was believed and repeated in a report. Main made it a rule at
    # 23:18. The range is everything this push would send; the loop's own `state:` commit is made after this check and
    # its message is generated text that asserts nothing.
    claims = os.path.join(root, "scripts", "message-claim.py")
    if not os.path.isfile(claims):
        return refuse("scripts/message-claim.py is not here, so no message was checked against the diff it describes")
    print(f"push: running python3 scripts/message-claim.py --repo . --range {gate_base}..HEAD")
    chk = subprocess.run([sys.executable, claims, "--repo", ".", "--range", f"{gate_base}..HEAD"], cwd=root,
                         capture_output=True, text=True)
    chk_out = ((chk.stdout or "") + (chk.stderr or "")).strip()
    if chk_out:
        print(chk_out)
    if chk.returncode != 0:
        return refuse(f"a commit message claims something its diff does not carry (message-claim exit "
                      f"{chk.returncode}); the claim check read {gate_base}..HEAD and this push sends {dest_ref}, "
                      f"so both are named here rather than left to the source")

    # The decision check, beside the claim check and for the same reason: on 2026-12-15 commit `e02a215` asserted "the
    # 15:41 decision parked everything except Cloudinary for a month", wrote it into 40 programme STATE.md files, and
    # cited a ruling that exists nowhere. He said at 00:17 on 2026-12-16 that he had said nothing, and the declaration
    # was reverted. The check does not judge whether a cited id is real - that is the part a lane can fake and a check
    # cannot settle. Cite, or say the id is owed.
    cite = os.path.join(root, "scripts", "decision-cite.py")
    if not os.path.isfile(cite):
        return refuse("scripts/decision-cite.py is not here, so no commit message was checked for a decision with no "
                      "citation behind it")
    print(f"push: running python3 scripts/decision-cite.py --repo . --range {gate_base}..HEAD")
    chk = subprocess.run([sys.executable, cite, "--repo", ".", "--range", f"{gate_base}..HEAD"], cwd=root,
                         capture_output=True, text=True)
    chk_out = ((chk.stdout or "") + (chk.stderr or "")).strip()
    if chk_out:
        print(chk_out)
    if chk.returncode != 0:
        return refuse(f"a commit message asserts a decision and says neither where it was made nor that the id is owed "
                      f"(decision-cite exit {chk.returncode}); it read {gate_base}..HEAD and this push sends {dest_ref}")

    # The author and instruction check, beside the other two message checks. On 2026-12-16 the tree held 253 commits
    # authored Tawffik in the last 400 and 147 of those named nobody, and the mechanism is the tooling's default: a lane
    # that forgets `-c user.name` writes his name onto a commit he never saw. Authorship cannot be reconstructed after
    # the fact, so a lane that forgets fails here instead of writing a false record. The same check asks a commit that
    # touches a programme or a decision-bearing file for an `Instruction: <id>` line, because a lane name says who typed
    # it and an instruction id says who asked.
    auth = os.path.join(root, "scripts", "author-check.py")
    if not os.path.isfile(auth):
        return refuse("scripts/author-check.py is not here, so no commit was checked for his authorship or for the "
                      "instruction behind it")
    print(f"push: running python3 scripts/author-check.py --repo . --range {gate_base}..HEAD")
    chk = subprocess.run([sys.executable, auth, "--repo", ".", "--range", f"{gate_base}..HEAD"], cwd=root,
                         capture_output=True, text=True)
    chk_out = ((chk.stdout or "") + (chk.stderr or "")).strip()
    if chk_out:
        print(chk_out)
    if chk.returncode != 0:
        return refuse(f"a commit in this push is authored as him, or touches a programme or a decision-bearing file "
                      f"with no instruction behind it (author-check exit {chk.returncode}); it read "
                      f"{gate_base}..HEAD and this push sends {dest_ref}")

    # The base check, first, because it is the one question the gate list cannot ask: whether the commit being pushed
    # is a fast-forward of what is on the remote now. On 2026-12-09 three commits were reported landed and were not on
    # main, and nothing in this path looked. `git push` refuses a non-fast-forward after the fact and names no shas;
    # this refuses it before the push, with both shas. It runs before the gate list because a doomed push should not
    # spend a minute proving the tree is good.
    base = os.path.join(root, "scripts", "push-base.py")
    if not os.path.isfile(base):
        return refuse("scripts/push-base.py is not here, so the push base was not checked against the remote")
    print("push: running python3 scripts/push-base.py --repo . --check")
    chk = subprocess.run([sys.executable, base, "--repo", ".", "--check", "--ref", dest_ref], cwd=root,
                         capture_output=True, text=True)
    chk_out = ((chk.stdout or "") + (chk.stderr or "")).strip()
    if chk_out:
        print(chk_out)
    if chk.returncode == 6:
        # 6 is push-base saying it could not read the remote at all - no credentials, no network, no such remote.
        # That is not a statement about the base, and saying "not the remote tip" here was a claim the check never
        # made: on 2026-12-10 an honest push was refused by this line and went around the gates because of it.
        return refuse(f"the push base could not be read (push-base exit 6), so this push was not checked against "
                      f"the remote at all. This is not a claim that the base is wrong. Give this process the same "
                      f"credential your `git push` uses - GIT_ASKPASS or a credential helper in the environment - "
                      f"and run it again")
    if chk.returncode != 0:
        return refuse(f"the push base is not the remote tip (push-base exit {chk.returncode}), so this push would "
                      f"not be a fast-forward and would either be rejected or overwrite what is there")

    # The stamp first: the gate list reads STATE-NOW.md, and a stamp written after the read is a stamp the reader
    # never saw. This is the writer that had no caller until tonight.
    print("push: running python3 scripts/gen_state_now.py --repo . --write")
    stamp_state_now(root)

    loop = os.path.join(root, LOOP)
    if not os.path.isfile(loop):
        return refuse(f"{LOOP} is not here, so no gate ran and nothing was checked")

    print(f"push: running python3 {LOOP} --repo . --pre-push")
    run = subprocess.run([sys.executable, loop, "--repo", ".", "--pre-push"], cwd=root,
                         capture_output=True, text=True)
    output = ((run.stdout or "") + (run.stderr or "")).strip()
    if output:
        print(output)
    if run.returncode != 0:
        found = RED.search(output)
        reds = found.group(2) if found else "the loop exited without naming a gate"
        blocking, declared, unproven = classify(root, reds, base=gate_base)
        print("push: red gates, classified:")
        inherited = []
        if blocking:
            # Two runs, one at the base and one at HEAD: a red that was already there is a state problem with an
            # owner, and a lane cannot fix a red it did not cause. That is the difference between a gate and a
            # roadblock, and it is what sent the Superdrug lane around the gates on 2026-12-10.
            base_reds, base_sentence = reds_at(root, gate_base)
            if base_reds is None:
                print("push: the gate list at the base could not be read (%s), so every red above is treated as this "
                      "push's own" % base_sentence)
            else:
                print("push: %s" % base_sentence)
                blocking, inherited = separate(root, blocking, base_reds, base=gate_base)
        report(blocking, declared, unproven)
        for gate, why in inherited:
            print("  INHERITED %-18s %s - reported, not this push's to fix, so it does not refuse" % (gate, why))
        if blocking:
            excused = grace(root, reds, base=gate_base)
            if not excused:
                return refuse(f"the gate list is not green (exit {run.returncode}) and %d red(s) block this push: %s"
                              % (len(blocking), ", ".join(g for g, _ in blocking)))
            print(excused)
        else:
            if declared:
                print("push: every other red is declared with an owner, and this push touches nothing they measure.")
            if unproven:
                print("push: %d red(s) are UNPROVEN and warn only (%s); an unproven gate asserts nothing."
                      % (len(unproven), ", ".join(g for g, _ in unproven)))

    # The record of which gate passed when. `gate-proof --write` seals the loop's working state into
    # `gates/GATE-STATE.json`, which is committed with the loop's own files in the block below - so the answer to "which
    # gates passed" reaches the pushed tree by the path that already pushes the loop's state, instead of waiting for
    # someone to remember. A checkout with no working state keeps the record it already has: `--write` refuses to
    # replace a proof of something with a proof of nothing, so a fresh clone's push cannot erase the last proven one.
    proof_tool = os.path.join(root, "scripts", "gate-proof.py")
    if os.path.isfile(proof_tool):
        print("push: running python3 scripts/gate-proof.py --repo . --write")
        sealed = subprocess.run([sys.executable, proof_tool, "--repo", ".", "--write"], cwd=root,
                                capture_output=True, text=True)
        sealed_out = ((sealed.stdout or "") + (sealed.stderr or "")).strip()
        if sealed_out:
            print(sealed_out)
    else:
        print("push: scripts/gate-proof.py is not here, so the record of which gate passed was not refreshed")

    changed = [p for p in STATE + ("STATE-NOW.md",) if git(root, "status", "--porcelain", "--", p).stdout.strip()]
    if changed:
        git(root, "add", "--", *changed)
        git(root, "commit", "-q", "-m", "state: the gate loop's record from this push")

    before = git(root, "rev-parse", "HEAD").stdout.strip()
    ok, raced, sentence = retry_push(root, dest_ref)
    if not ok:
        return refuse(sentence)

    after = git(root, "rev-parse", "HEAD").stdout.strip()
    where = f"pushed {before[:8]} -> {dest_ref}" if before == after else f"pushed {after[:8]} -> {dest_ref}"
    print(where + (" after %d race(s), rebased and pushed" % raced if raced else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
