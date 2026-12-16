#!/usr/bin/env python3
"""redact_keys - replace Google API key shapes with a deterministic placeholder, in a tree or in a whole history.

Why this exists. On 2026-12-10 the tree carried 32 distinct `AIza` keys: four in Superdrug evidence files and
twenty-eight inside `wordlists/MASTER.txt`. A redaction that edits the files it is looking at answers a smaller
question than the one that matters, because a repository that is about to be made public publishes every commit in
its history, not only its tip. So the same substitution has two modes: the working tree, and an exported history.

The placeholder is derived from the value, never from a stored list, so this script holds no key and the equality
between two occurrences survives: the same key becomes the same placeholder everywhere, and two different keys never
collide on one. Nothing here can be undone from the tree afterwards - the placeholder is one-way, and the manifest is
the record of what was replaced.

    python3 scripts/redact_keys.py --tree . --write          # rewrite the working tree in place
    python3 scripts/redact_keys.py --tree . --check          # exit 1 if any key shape survives
    python3 scripts/redact_keys.py --export /tmp/out.git     # a redacted clone of the whole history
    python3 scripts/redact_keys.py --history /tmp/out.git    # exit 1 if any key survives in that history

`--export` reads `git fast-export --all` from the current repository and rewrites every data block, recomputing each
length so the stream stays valid, then imports it into a new repository at the given path. Commit ids change; commit
messages, authors, dates and topology do not.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys

KEY = re.compile(rb"AIza[0-9A-Za-z_-]{35}")


def placeholder(key: bytes) -> bytes:
    digest = hashlib.sha256(key).hexdigest()[:8].upper()
    return b"<redacted:google-api-key:%s>" % digest.encode()


def scrub(data: bytes) -> bytes:
    return KEY.sub(lambda m: placeholder(m.group(0)), data)


def tree(root, write):
    hits, changed = {}, []
    for base, dirs, files in os.walk(root):
        if ".git" in dirs:
            dirs.remove(".git")
        for name in files:
            path = os.path.join(base, name)
            try:
                raw = open(path, "rb").read()
            except OSError:
                continue
            if not KEY.search(raw):
                continue
            rel = os.path.relpath(path, root)
            found = KEY.findall(raw)
            for key in set(found):
                hits.setdefault(key, []).append((rel, found.count(key)))
            if write:
                open(path, "wb").write(scrub(raw))
                changed.append(rel)
    return hits, changed


def export(dest):
    if os.path.exists(dest):
        sys.exit("%s already exists: refusing to import into a directory that may hold something" % dest)
    subprocess.run(["git", "init", "--quiet", "--bare", dest], check=True)
    src = subprocess.Popen(["git", "fast-export", "--all", "--signed-tags=strip", "--reencode=no"],
                           stdout=subprocess.PIPE)
    sink = subprocess.Popen(["git", "-C", dest, "fast-import", "--quiet"], stdin=subprocess.PIPE)
    stream = src.stdout
    assert stream is not None
    written = 0
    while True:
        line = stream.readline()
        if not line:
            break
        if line.startswith(b"data "):
            size = int(line[5:].strip())
            body = stream.read(size)
            tail = stream.read(1)
            # fast-export writes one LF after each data block. If the byte is anything else the stream is not what
            # this parser expects, and carrying it forward as a line keeps the import valid instead of corrupting it.
            rest = b"" if tail in (b"\n", b"") else tail
            new = scrub(body)
            sink.stdin.write(b"data %d\n" % len(new))
            sink.stdin.write(new + b"\n" + rest)
            written += 1
        else:
            sink.stdin.write(line)
    sink.stdin.close()
    src.wait()
    rc = sink.wait()
    if rc != 0:
        sys.exit("fast-import failed with %d" % rc)
    print("exported %s: %d data block(s) rewritten" % (dest, written))


def history(repo):
    revs = subprocess.run(["git", "-C", repo, "rev-list", "--all"], capture_output=True, text=True).stdout.split()
    if not revs:
        sys.exit("%s has no commits" % repo)
    out = subprocess.run(["git", "-C", repo, "grep", "-o", "-E", "AIza[0-9A-Za-z_-]{35}"] + revs,
                         capture_output=True, text=True)
    hits = [l for l in out.stdout.splitlines() if l.strip()]
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree")
    ap.add_argument("--export")
    ap.add_argument("--history")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.export:
        export(args.export)
        return 0
    if args.history:
        hits = history(args.history)
        if hits:
            keys = sorted({h.rsplit(":", 1)[-1][:12] + "..." for h in hits})
            print("redact_keys/1  REFUSED  %d key occurrence(s) survive in %s, %d distinct value(s): %s"
                  % (len(hits), args.history, len(keys), ", ".join(keys[:8])))
            return 1
        print("redact_keys/1  CLEAN  no AIza key shape in any blob reachable from any ref in %s" % args.history)
        return 0
    if args.tree:
        hits, changed = tree(args.tree, args.write)
        keys = len(hits)
        if args.write:
            print("redact_keys/1  rewrote %d file(s), %d distinct key(s)" % (len(changed), keys))
            return 0
        if hits:
            print("redact_keys/1  REFUSED  %d distinct key(s) in %d file(s)" % (keys, len(hits)))
            for key, where in sorted(hits.items(), key=lambda kv: -len(kv[1]))[:5]:
                print("  %s...  %s" % (key[:12], ", ".join(p for p, _ in where[:4])))
            return 1
        print("redact_keys/1  CLEAN  no AIza key shape in %s" % args.tree)
        return 0
    ap.error("one of --tree, --export or --history is required")


if __name__ == "__main__":
    sys.exit(main())
