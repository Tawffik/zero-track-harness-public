#!/usr/bin/env python3
"""
Encrypted snapshot of the tracked tree, and a restore test that has to pass.

GitHub is the source of truth and its history is the answer to "it got deleted", so this is not a second live copy: it
is a sealed archive of what was tracked at a commit, encrypted before it leaves the machine, so wherever it lands holds
only ciphertext.

Two subcommands:

  build   git archive HEAD -> tar.gz -> age-encrypt to one or more recipients -> print the plaintext sha256 and entries
  verify  decrypt with an identity, extract, and compare the tree against `git archive HEAD` of the same commit

The verify step exists because a backup nobody has restored is a hope. The workflow runs it against the archive it just
built, using an ephemeral identity that exists only inside that run; the long-lived identity is a second recipient, so
the archive stays readable afterwards.

Where the keys live: the recipient (public) half is committed in `_shared/snapshot-recipient.txt`, which is safe - it
can only encrypt. The identity (private) half is in the vault and with the owner. No secret is in this repo, and no
credential is needed in CI.

Usage:
  python3 scripts/snapshot.py build  --repo . --out /tmp --recipient-file _shared/snapshot-recipient.txt [--recipient age1...]
  python3 scripts/snapshot.py verify --repo . --archive /tmp/x.tar.gz.age --identity /tmp/eph.key [--expect-sha256 HEX]

Exit codes: 0 ok, 1 failure, 2 usage error.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def git(repo: str, *args):
    return run(["git", "-C", repo, *args])


def tree_digest(root: str):
    """One hash of the tree: every relative path and the sha256 of its bytes, sorted."""
    h = hashlib.sha256()
    count = 0
    for base, dirs, files in os.walk(root):
        dirs.sort()
        for name in sorted(files):
            full = os.path.join(base, name)
            rel = os.path.relpath(full, root)
            h.update(rel.encode() + b"\0")
            with open(full, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            h.update(b"\0")
            count += 1
    return h.hexdigest(), count


def recipients(a):
    out = list(a.recipient or [])
    for path in a.recipient_file or []:
        if not os.path.isfile(path):
            print(f"::error::no recipient file at {path}", file=sys.stderr)
            sys.exit(2)
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    if not out:
        print("::error::no recipients: nothing would be encrypted, so nothing is written", file=sys.stderr)
        sys.exit(2)
    return out


def build(a):
    head = git(a.repo, "rev-parse", "--short", "HEAD").stdout.strip()
    if not head:
        print(f"::error::not a git checkout: {a.repo}", file=sys.stderr)
        return 2
    recips = recipients(a)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    base = f"bounty-targets-{stamp}-{head}"
    os.makedirs(a.out, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, base + ".tar.gz")
        p = run(["git", "-C", a.repo, "archive", "--format=tgz", "--output", plain, "HEAD"])
        if p.returncode != 0 or not os.path.getsize(plain):
            print(f"::error::git archive failed: {p.stderr.strip()}", file=sys.stderr)
            return 1
        with open(plain, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        with tarfile.open(plain, "r:gz") as tf:
            entries = len(tf.getnames())

        out_path = os.path.join(a.out, base + ".tar.gz.age")
        cmd = [a.age_bin, "--encrypt", "--output", out_path]
        for r in recips:
            cmd += ["--recipient", r]
        cmd.append(plain)
        g = run(cmd)
        if g.returncode != 0:
            print(f"::error::age refused to encrypt: {g.stderr.strip()}", file=sys.stderr)
            return 1

    size = os.path.getsize(out_path)
    print(f"snapshot: {out_path}")
    print(f"  commit {head}")
    print(f"  plaintext sha256 {digest}")
    print(f"  entries {entries}, ciphertext {size} bytes, {len(recips)} recipient(s)")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"archive={out_path}\nsha256={digest}\ncommit={head}\nentries={entries}\n")
    return 0


def verify(a):
    if not os.path.isfile(a.identity):
        print(f"::error::no identity at {a.identity}: the restore test has nothing to open the archive with",
              file=sys.stderr)
        return 2
    if not os.path.isfile(a.archive):
        print(f"::error::no archive at {a.archive}: the restore test has nothing to open", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, "restored.tar.gz")
        d = run([a.age_bin, "--decrypt", "--identity", a.identity, "--output", plain, a.archive])
        if d.returncode != 0 or not os.path.isfile(plain):
            print(f"::error::the archive did not decrypt with this identity: {d.stderr.strip()}", file=sys.stderr)
            return 1
        with open(plain, "rb") as fh:
            got = hashlib.sha256(fh.read()).hexdigest()
        if a.expect_sha256 and got != a.expect_sha256:
            print(f"::error::restored bytes differ from what was sealed: expected {a.expect_sha256}, got {got}",
                  file=sys.stderr)
            return 1

        restored = os.path.join(tmp, "restored")
        os.makedirs(restored)
        with tarfile.open(plain, "r:gz") as tf:
            tf.extractall(restored)

        head_tree = os.path.join(tmp, "head")
        os.makedirs(head_tree)
        head_tar = os.path.join(tmp, "head.tar")
        with open(head_tar, "wb") as fh:
            subprocess.run(["git", "-C", a.repo, "archive", "--format=tar", "HEAD"], stdout=fh)
        with tarfile.open(head_tar, "r") as tf:
            tf.extractall(head_tree)

        rh, rc = tree_digest(restored)
        hh, hc = tree_digest(head_tree)
        if (rh, rc) != (hh, hc):
            print(f"::error::the restored tree does not match HEAD: restored {rc} files / {rh[:12]}, "
                  f"HEAD {hc} files / {hh[:12]}", file=sys.stderr)
            return 1

    print(f"RESTORE OK - decrypted, {rc} files, tree digest {rh[:16]} matches `git archive HEAD` at the same commit.")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="snapshot")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build")
    b.add_argument("--repo", default=".")
    b.add_argument("--out", default=".")
    b.add_argument("--recipient", action="append", help="age recipient string, repeatable")
    b.add_argument("--recipient-file", action="append", help="file of age recipients, one per line")
    b.add_argument("--age-bin", default="age")

    v = sub.add_parser("verify")
    v.add_argument("--repo", default=".")
    v.add_argument("--archive", required=True)
    v.add_argument("--identity", required=True)
    v.add_argument("--expect-sha256", default="")
    v.add_argument("--age-bin", default="age")

    a = ap.parse_args(argv)
    if a.cmd == "build" and not shutil.which(a.age_bin):
        print(f"::error::{a.age_bin} is not on PATH: nothing was encrypted and nothing was written", file=sys.stderr)
        return 2
    if a.cmd == "verify" and not shutil.which(a.age_bin):
        print(f"::error::{a.age_bin} is not on PATH: nothing can be restored", file=sys.stderr)
        return 2
    return build(a) if a.cmd == "build" else verify(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
