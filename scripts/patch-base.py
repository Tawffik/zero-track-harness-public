#!/usr/bin/env python3
"""patch-base - a patch declares the tree it was cut against, and this refuses it when the tree has moved.

Why this exists. On 2026-12-09 a patch applied cleanly to a tree it had never been cut against and then died at
run time: `scripts/target-plan.py` had grown two parameters on `emit()` and a `recon_stage` function in the tree
it landed in, the patch had been cut against a copy without them, the hunks it touched never included the
signature, and the call sites it carried passed twelve positional arguments to a fourteen-parameter function. The
prover had reported 18/18 against the author's own tree, which is a true number about the wrong tree.

`git apply --check` passing is not evidence of that, and never was: it proves the context lines matched, and a
diff's context is exactly the part of a file that did not change. The part that did change is the part a stale
patch gets wrong.

So a patch carries, in its commit message, the base it was cut against and the pre-patch blob of every file it
rewrites:

    Base: e80b3836
    Base-blob: scripts/target-plan.py 8ded8076ac61576f55b8a4df76bbb6fe30bcb8e9
    Base-blob: programmes/hubstaff/ATTACK-PLAN.md 4b1c0e...

A receiver runs this before applying anything. It hashes its own copy of each named file, refuses when a hash
differs, and names the file and both hashes so the receiver can see whether its tree has moved or the patch was
cut somewhere else. The blob hash is git's own: `sha1("blob <len>\\0" + bytes)`, computed here without needing git,
so the number a receiver checks is the same number `git hash-object` prints.

What it refuses, each by name:
  * a message with no `Base:` line - the patch declares no tree, so nothing can be checked;
  * a file the patch rewrites with no `Base-blob:` line - the receiver cannot tell whether the patch was cut
    against its copy;
  * a declared hash that differs from the tree's - the case this exists for, and it prints both hashes;
  * a `Base-blob:` line for a file the patch does not rewrite - a stale declaration reads as a checked one;
  * a declaration that contradicts the patch's own `index <old>..<new>` line - the message and the patch are two
    statements about one file and they disagree, so neither is evidence.

    python3 scripts/patch-base.py --patch <file.patch>                       # message beside it, by name
    python3 scripts/patch-base.py --patch <file.patch> --message <file.txt>  # or named outright
    python3 scripts/patch-base.py --patch <file.patch> --repo .              # the tree to hash, default .
    python3 scripts/patch-base.py --prove                                    # the refusal cases, then nothing

Exit: 0 every declared blob matches the tree, 1 a refusal (each one named), 2 no patch to read.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile

DIFF = re.compile(r"^diff --git a/(\S+) b/(\S+)\s*$", re.M)
INDEX = re.compile(r"^index ([0-9a-f]{7,40})\.\.([0-9a-f]{7,40})(?:\s+\d+)?\s*$", re.M)
BASE = re.compile(r"^Base:\s*([0-9a-f]{7,40})\s*$", re.M)
BASE_BLOB = re.compile(r"^Base-blob:\s*(\S+)\s+([0-9a-f]{7,40})\s*$", re.M)
NEW_BLOB = "0" * 7


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def blob_hash(data):
    """git's own blob id, without git: sha1("blob <len>\\0" + bytes)."""
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def patch_files(text):
    """path -> the pre-patch blob the patch's own `index` line names, or None where it creates the file."""
    out, order = {}, []
    for m in DIFF.finditer(text):
        path = m.group(2)
        out[path] = None
        order.append(path)
    # `index` lines follow their `diff --git` line; walk the file in order so each one lands on its own path.
    pos = 0
    current = None
    for line in text.splitlines():
        dm = DIFF.match(line)
        if dm:
            current = dm.group(2)
            pos += 1
            continue
        im = INDEX.match(line)
        if im and current:
            out[current] = None if im.group(1).startswith(NEW_BLOB) else im.group(1)
    return out, order


def check(patch_path, message_path, repo):
    """Every refusal, in the order a receiver meets them. Returns (ok, lines)."""
    lines = []
    if not os.path.isfile(patch_path):
        return False, ["patch-base/1  NO PATCH  %s is not a file" % patch_path]
    text = read(patch_path).decode("utf-8", "replace")
    files, order = patch_files(text)
    if not files:
        return False, ["patch-base/1  NO FILES  %s carries no `diff --git` line, so there is nothing to check"
                       % patch_path]
    state_only = [p for p in order if p in ("_shared/GATE-STATE.json", "_shared/GATE-STATE.md")]
    if len(state_only) == len(order):
        return False, ["patch-base/1  REFUSED  %s carries nothing but %s - that is the loop's own state, not work, and a "
                       "diff of it can carry any message it likes" % (os.path.basename(patch_path),
                                                                     " and ".join(sorted(set(state_only))))]
    if message_path is None:
        guess = re.sub(r"\.patch$", ".commit-message.txt", patch_path)
        message_path = guess if os.path.isfile(guess) else None
    if message_path is None or not os.path.isfile(message_path):
        return False, ["patch-base/1  NO MESSAGE  no commit message beside %s: the patch declares no base and no "
                       "pre-patch blob, so a receiver cannot tell which tree it was cut against"
                       % os.path.basename(patch_path)]
    message = read(message_path).decode("utf-8", "replace")

    base = BASE.search(message)
    if not base:
        lines.append("no `Base:` line in %s: the patch declares no tree" % os.path.basename(message_path))
    else:
        _sha, why = resolve_commit(repo, base.group(1))
        if why:
            lines.append(why)
    declared = {p: h for p, h in BASE_BLOB.findall(message)}
    for path in declared:
        if path not in files:
            lines.append("%s is declared in the message and the patch does not rewrite it, so the declaration is "
                         "stale and reads as a checked one" % path)
    ok = True
    for path in order:
        want = files[path]
        if want is None:
            if path in declared:
                lines.append("%s is created by the patch and the message declares a pre-patch blob for it" % path)
            continue
        if path not in declared:
            lines.append("%s: the patch rewrites it and the message declares no `Base-blob:` for it, so a receiver "
                         "cannot tell whether the patch was cut against its copy" % path)
            continue
        have = declared[path]
        if not (want.startswith(have) or have.startswith(want)):
            lines.append("%s: the message declares %s and the patch's own index line says %s, so the message and the "
                         "patch disagree about the file they are both describing" % (path, have, want))
            continue
        local = os.path.join(repo, path)
        if not os.path.isfile(local):
            lines.append("%s: the tree has no such file" % path)
            continue
        tree_hash = blob_hash(read(local))
        if not (tree_hash.startswith(have) or have.startswith(tree_hash)):
            lines.append("%s: declared %s, tree has %s - the patch was cut against a different copy of this file"
                         % (path, have, tree_hash))
    if lines:
        ok = False
    if ok:
        lines.append("patch-base/1  OK  base %s  %d file(s) match the tree" % (base.group(1), len(order)))
    else:
        lines.insert(0, "patch-base/1  REFUSED  %s" % os.path.basename(patch_path))
    return ok, lines


# ------------------------------------------------------------------ the planted case

# The real numbers from `2026-12-09-plan-report-rules-3-states.patch`, the patch that applied clean and then died at
# run time in a tree it had never been cut against. The declared base is the commit it was cut at and the declared
# blob is the file that tree held; the fixture tree holds a later copy, which is exactly the condition a receiver
# met. A gate that passes this is decoration.
REAL_BASE = "e80b3836"
REAL_PRE_BLOB = "8ded8076ac61576f55b8a4df76bbb6fe30bcb8e9"
REAL_PATH = "scripts/target-plan.py"


def fixture(root, old, new, base_line, blob_lines):
    """A one-file patch and its message, written where a receiver would keep them."""
    os.makedirs(os.path.join(root, "scripts"), exist_ok=True)
    patch = os.path.join(root, "fixture.patch")
    with open(patch, "w", encoding="utf-8") as fh:
        fh.write("diff --git a/%s b/%s\nindex %s..%s 100644\n--- a/%s\n+++ b/%s\n@@ -1,1 +1,1 @@\n-%s\n+%s\n"
                 % (REAL_PATH, REAL_PATH, old, new, REAL_PATH, REAL_PATH, old, new))
    message = os.path.join(root, "fixture.commit-message.txt")
    with open(message, "w", encoding="utf-8") as fh:
        fh.write(base_line + "\n" + "\n".join(blob_lines) + "\n")
    return patch, message


def prove():
    ok, cases = 0, []

    def check_case(label, want, got):
        nonlocal ok
        good = want == got
        ok += good
        cases.append(label)
        print("%s  %s" % ("PASS" if good else "FAIL", label))

    with tempfile.TemporaryDirectory(prefix="patch-base-prove-") as tmp:
        repo = os.path.join(tmp, "tree")
        os.makedirs(os.path.join(repo, "scripts"))
        current = b"#!/usr/bin/env python3\ndef emit(root, slug, profile):\n    return slug\n"
        with open(os.path.join(repo, REAL_PATH), "wb") as fh:
            fh.write(current)
        good_hash = blob_hash(current)

        # Control: the message declares the blob the tree actually holds, and the gate has to let it through. A gate
        # that refuses everything is not strict, it is broken, and this case is what says which.
        p, m = fixture(os.path.join(tmp, "control"), good_hash, "1" * 40, "Base: " + REAL_BASE,
                       ["Base-blob: %s %s" % (REAL_PATH, good_hash)])
        good, lines = check(p, m, repo)
        check_case("a patch declaring the blob the tree holds passes", True, good)

        # The planted case, with the real patch's own declaration: base e80b3836 and the blob that tree held, against
        # a tree that holds a later copy. It must refuse, and name the file and both hashes.
        p, m = fixture(os.path.join(tmp, "planted"), REAL_PRE_BLOB, "1" * 40, "Base: " + REAL_BASE,
                       ["Base-blob: %s %s" % (REAL_PATH, REAL_PRE_BLOB)])
        good, lines = check(p, m, repo)
        said = " ".join(lines)
        check_case("the real 3-state report-rules declaration against a moved tree is refused, naming the file and "
                   "both hashes", True,
                   not good and REAL_PATH in said and REAL_PRE_BLOB[:12] in said and good_hash[:12] in said)

        # A rewrite with no declaration is the shape that reads as checked and is not.
        p, m = fixture(os.path.join(tmp, "undeclared"), good_hash, "1" * 40, "Base: " + REAL_BASE, [])
        good, lines = check(p, m, repo)
        check_case("a patch whose message declares no pre-patch blob for the file it rewrites is refused", True,
                   not good and "declares no `Base-blob:`" in " ".join(lines))

        # A declaration contradicting the patch's own index line: two statements, one file, and they disagree.
        p, m = fixture(os.path.join(tmp, "contradiction"), good_hash, "1" * 40, "Base: " + REAL_BASE,
                       ["Base-blob: %s %s" % (REAL_PATH, "2" * 40)])
        good, lines = check(p, m, repo)
        check_case("a declaration that contradicts the patch's own index line is refused", True,
                   not good and "disagree" in " ".join(lines))

        # No base at all.
        p, m = fixture(os.path.join(tmp, "nobase"), good_hash, "1" * 40, "no base line here",
                       ["Base-blob: %s %s" % (REAL_PATH, good_hash)])
        good, lines = check(p, m, repo)
        check_case("a message with no base commit is refused", True,
                   not good and "declares no tree" in " ".join(lines))

        # The prefix rule: the short form every lane quotes has to resolve, and one that does not has to be named.
        # It needs a real repository of its own. These two cases used to resolve against ".", the working directory,
        # so they measured whatever clone the prove happened to run inside instead of the thing under test: on
        # 2026-12-10 that made both of them fail on a tree they had nothing to do with, and the gate was red for a
        # reason that said nothing about any patch.
        gitrepo = os.path.join(tmp, "clone")
        os.makedirs(gitrepo)
        genv = dict(os.environ, GIT_AUTHOR_NAME="prove", GIT_AUTHOR_EMAIL="prove@example.invalid",
                    GIT_COMMITTER_NAME="prove", GIT_COMMITTER_EMAIL="prove@example.invalid",
                    GIT_CONFIG_NOSYSTEM="1", HOME=tmp)
        for cmd in (["git", "init", "-q"], ["git", "commit", "-qm", "one", "--allow-empty"]):
            subprocess.run(cmd, cwd=gitrepo, capture_output=True, text=True, env=genv)
        head = subprocess.run(["git", "-C", gitrepo, "rev-parse", "HEAD"],
                              capture_output=True, text=True, env=genv).stdout.strip()
        if head:
            sha, why = resolve_commit(gitrepo, head[:7])
            check_case("a 7-hex prefix of a commit in this clone resolves to it", head, sha or why)
        sha, why = resolve_commit(gitrepo, "ffffffffffffffffffffffffffffffffffffffff")
        check_case("a prefix that matches no commit is refused by name", True,
                   sha is None and why is not None and "does not resolve" in why)

    print("patch-base/1  prove  %d/%d cases hold" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


def resolve_commit(repo, prefix):
    """(sha, None) when the prefix names exactly one commit; (None, why) otherwise; (None, None) when not a git tree.

    Main ruled at 22:32 on 2026-12-09: accept any hex prefix of 7 or more that git resolves uniquely, and refuse an
    ambiguous or unresolvable one by name. Every lane in this estate quotes the short form, and a gate that demands a
    form nobody produces is a gate that gets worked around rather than used.
    """
    if not os.path.isdir(os.path.join(repo, ".git")):
        return None, None
    try:
        run = subprocess.run(["git", "-C", repo, "rev-parse", "--disambiguate=" + prefix],
                             capture_output=True, text=True)
    except OSError:
        return None, None
    hits = [h for h in run.stdout.split() if h]
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, ("`Base: %s` is ambiguous: %d commits in this clone start with it (%s)"
                      % (prefix, len(hits), ", ".join(h[:12] for h in hits[:3])))
    return None, "`Base: %s` does not resolve to a commit in this clone" % prefix



def main(argv=None):
    ap = argparse.ArgumentParser(prog="patch-base")
    ap.add_argument("--patch")
    ap.add_argument("--message")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        return prove()
    if not a.patch:
        print("patch-base/1  NO PATCH  --patch is required, or --prove for the refusal cases")
        return 2
    ok, lines = check(a.patch, a.message, a.repo)
    for line in lines:
        print(line)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
