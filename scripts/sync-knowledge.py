#!/usr/bin/env python3
"""sync-knowledge - mirror the primitive library into the method repo, one way, and export a dated copy.

The library at ``_knowledge/`` is the source of truth: the harness gate reads it and rule 61 validates
an attempt's primitive against it. It is mirrored, whole and at the same relative path, into
``Tawffik/hunt-method-layer``, which is the copy that outlives any one programme. This script is the
only writer of that copy.

**The owner record is mirrored with it**, because a fresh agent that has only the method repo still has to
know how he works before it can use any of it: ``OWNER-CONTEXT.md``, ``WORKING-STANDARD.md`` and the five
``_shared/OWNER-*.md`` files listed in ``OWNER`` below. They keep their own paths in the mirror, so the
cross-references between them still resolve. A missing one is reported rather than skipped, because the
set is fixed and a gap in it is the gap this mirror exists to close.

**What is deliberately not mirrored, and why.** ``programmes/`` - it carries credentials-adjacent
material, session records and other people's data, and none of it teaches a method. ``_shared/ACCOUNTS.md``
and every other file that holds a credential, an account, a key or a mailbox. The dossiers, the estate
map and the lifecycle tables, which are per-target records rather than method. The rule is the one the
programme-leak check enforces in the other direction: this copy is general, and anything that is only
true of one target, or that would be damaging if the repository were ever opened, stays in the primary.

What it does, in order:

  1. **Reads the primary** and checks its shape: ``README.md``, ``DESIGN-ERRORS.md``, ``GAPS.md``,
     ``sources/SOURCES.md`` and at least one ``<stack>/PRIMITIVES.md``. A library missing its index or
     its register is not mirrored, because a mirror of half a library is worse than none.
  2. **Compares the two trees by relative path.** A file in the primary and not in the mirror is an
     addition. A file in both with different content is an update. **A file in the mirror and not in
     the primary is a fork**: an edit made in the mirror, and the run stops rather than deleting it.
  3. **Refuses a mirror-side edit to a shared file.** ``.sync-state.json`` at the mirror root records the
     bytes of every file as the last sync left them. A file whose mirror bytes are neither the primary's
     nor the recorded bytes was edited in the mirror, and a sync would overwrite that edit as an "update"
     and lose it without a word. The run stops and names the file with all three hashes.
  4. **Refuses a dirty mirror.** If the mirror is a git work tree with uncommitted changes under
     ``_knowledge/``, the run stops: those changes are either a fork or a sync that was never committed.
  5. **Writes the mirror** (unless ``--check``), then **writes a dated export**: a tar.gz of the primary
     tree plus a manifest of every file's sha256 and the commit it came from. The two repositories are
     the redundancy; the export lands on temporary storage and is a convenience for the session, not a
     backup.

The direction is one way on purpose. A change that belongs in the library is made in the primary and
synced; a change made in the mirror is brought back deliberately, by a person, and then synced over.
There is no merge, and nothing here ever writes to the primary.

Usage:
  python3 scripts/sync-knowledge.py --primary . --mirror ../hunt-method-layer
  python3 scripts/sync-knowledge.py --primary . --mirror ../hunt-method-layer --check
  python3 scripts/sync-knowledge.py --primary . --mirror ../hunt-method-layer --export-dir /tmp/exports

Exit codes: 0 in sync or clean / 1 drift found under --check / 2 refused (fork, dirty mirror, bad shape).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import tarfile

LIB = "_knowledge"
REQUIRED = ["README.md", "DESIGN-ERRORS.md", "GAPS.md", "sources/SOURCES.md"]
FORBIDDEN = ("SYSTEM-MAP", "LIFECYCLE", "07-dossier", "05-lanes", "06-catalogue", "programmes/")
SCANNED = ("DESIGN-ERRORS.md", "GAPS.md")  # plus every <stack>/PRIMITIVES.md
STATE = ".sync-state.json"  # at the mirror repo root, beside _knowledge/
# Owner-record files, primary-relative, mirrored at their own paths. A fresh agent with only the method
# repo reads these to learn how he works; without them the mirror teaches technique and not the man.
OWNER = [
    "OWNER-CONTEXT.md",
    "WORKING-STANDARD.md",
    "_shared/OWNER-RULES.md",
    "_shared/OWNER-DIRECTIVES.md",
    "_shared/OWNER-RULES.ADDITIONS.md",
    "_shared/OWNER-CORRECTIONS.md",
    "_shared/OWNER-HISTORY-REVIEW.md",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def load_state(mirror):
    """The bytes the last sync left in the mirror, or None when no run has recorded them."""
    try:
        with open(os.path.join(mirror, STATE), encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError):
        return None
    files = doc.get("files")
    return files if isinstance(files, dict) else None


def save_state(mirror, files, commit):
    """Record what the mirror now holds, so the next run can tell a stale mirror from an edited one."""
    doc = {
        "generated_by": "scripts/sync-knowledge.py",
        "primary_commit": commit,
        "files": {rel: sha256(path) for rel, path in sorted(files.items())},
    }
    with open(os.path.join(mirror, STATE), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return os.path.join(mirror, STATE)


def tree(root):
    """Every file under root, as relative paths with forward slashes."""
    out = {}
    for dirpath, _, files in os.walk(root):
        for f in files:
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if rel == "SYNC.md" and dirpath == root:
                continue  # the record of the mirror is not mirrored: it would refresh itself forever
            out[rel] = p
    return out


def owner_files(primary):
    """The owner-record files as {repo-relative path: path}, and the ones the primary does not hold."""
    out, missing = {}, []
    for rel in OWNER:
        p = os.path.join(primary, rel)
        if os.path.isfile(p):
            out[rel] = p
        else:
            missing.append(rel)
    return out, missing


def shape_errors(lib):
    errs = []
    for rel in REQUIRED:
        if not os.path.isfile(os.path.join(lib, rel)):
            errs.append(f"missing {rel}")
    stacks = []
    for d in sorted(os.listdir(lib)):
        if os.path.isfile(os.path.join(lib, d, "PRIMITIVES.md")):
            stacks.append(d)
            continue
        # a group directory, such as clinical/, holds one directory per vendor; a stack is
        # still a directory with a PRIMITIVES.md in it, one level further down.
        sub = os.path.join(lib, d)
        if os.path.isdir(sub):
            stacks += [d + "/" + s for s in sorted(os.listdir(sub))
                       if os.path.isfile(os.path.join(sub, s, "PRIMITIVES.md"))]
    if not stacks:
        errs.append("no <stack>/PRIMITIVES.md")
    return errs, stacks


def programme_leak(lib, files):
    """A stack file that carries a programme's own record pointers is not general. Warn, do not block."""
    leaks = []
    for rel, p in files.items():
        if rel not in SCANNED and not (rel.endswith("/PRIMITIVES.md") and rel.count("/") <= 2):
            continue
        try:
            text = open(p, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        for token in FORBIDDEN:
            if token in text:
                leaks.append(f"{rel}: {token}")
    return leaks


def git_dirty(path, pathspecs=None):
    """Uncommitted changes under the mirrored paths, when the mirror is a git work tree."""
    try:
        r = subprocess.run(["git", "-C", path, "status", "--porcelain", "--"] + (pathspecs or [LIB]),
                           capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return []
    if r.returncode != 0:
        return []
    return [l for l in r.stdout.splitlines() if l.strip()]


def git_head(path):
    try:
        r = subprocess.run(["git", "-C", path, "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, check=False)
        return r.stdout.strip() if r.returncode == 0 else "-"
    except FileNotFoundError:
        return "-"


def write_export(lib, export_dir, files, commit):
    os.makedirs(export_dir, exist_ok=True)
    stamp = dt.date.today().isoformat()
    out = os.path.join(export_dir, f"knowledge-export-{stamp}.tar.gz")
    manifest = [f"# _knowledge export {stamp}", f"# primary commit {commit}", ""]
    manifest += [f"{sha256(p)}  {rel}" for rel, p in sorted(files.items())]
    mpath = os.path.join(export_dir, ".MANIFEST.md")
    with open(mpath, "w", encoding="utf-8") as fh:
        fh.write("\n".join(manifest) + "\n")
    with tarfile.open(out, "w:gz") as tar:
        tar.add(lib, arcname=LIB)
        tar.add(mpath, arcname=f"{LIB}/MANIFEST-EXPORT.md")
    os.remove(mpath)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--primary", default=".", help="repo that holds _knowledge/ (the source of truth)")
    ap.add_argument("--mirror", required=True, help="checkout of the method repo to write _knowledge/ into")
    ap.add_argument("--export-dir", default=os.path.join(os.path.expanduser("~"), "knowledge-exports"),
                    help="where the dated tar.gz goes (temporary storage: the two repos are the redundancy)")
    ap.add_argument("--check", action="store_true", help="report drift and write nothing")
    ap.add_argument("--adopt", action="store_true",
                    help="first run without a state file: take the mirror as it stands as the baseline, "
                         "after reading the drift by hand")
    ap.add_argument("--allow-leak", action="store_true",
                    help="sync even though a stack file carries programme-specific pointers")
    a = ap.parse_args(argv)

    primary_lib = os.path.join(a.primary, LIB)
    mirror_lib = os.path.join(a.mirror, LIB)

    if not os.path.isdir(primary_lib):
        print(f"REFUSED: no library at {primary_lib}", file=sys.stderr)
        return 2
    if not os.path.isdir(a.mirror):
        print(f"REFUSED: no mirror checkout at {a.mirror}", file=sys.stderr)
        return 2

    errs, stacks = shape_errors(primary_lib)
    if errs:
        print("REFUSED: the primary library is not whole: " + "; ".join(errs), file=sys.stderr)
        return 2

    src = tree(primary_lib)
    dst = tree(mirror_lib) if os.path.isdir(mirror_lib) else {}
    src_lib = dict(src)  # the library alone, for the export tarball; the owner record is not part of it

    src_owner, missing_owner = owner_files(a.primary)
    if missing_owner:
        print("REFUSED: the owner record is not whole; the mirror would teach the method without the man:",
              file=sys.stderr)
        for rel in missing_owner:
            print(f"  missing {rel}", file=sys.stderr)
        return 2
    dst_owner = {rel: os.path.join(a.mirror, rel) for rel in src_owner
                 if os.path.isfile(os.path.join(a.mirror, rel))}
    src.update(src_owner)
    dst.update(dst_owner)

    only_src = sorted(set(src) - set(dst))
    only_dst = sorted(set(dst) - set(src))
    changed = sorted(rel for rel in set(src) & set(dst) if sha256(src[rel]) != sha256(dst[rel]))

    print(f"library  {len(src) - len(src_owner)} file(s) across {len(stacks)} stack(s): {', '.join(stacks)}")
    print(f"owner    {len(src_owner)} record file(s): {', '.join(sorted(src_owner))}")
    print(f"mirror   {len(dst)} file(s): {len(dst) - len(dst_owner)} under {LIB}/, {len(dst_owner)} owner record")

    if only_dst:
        print(f"REFUSED: {len(only_dst)} file(s) exist in the mirror and not in the primary. That is an edit made "
              f"in the mirror, and a mirror that can be edited is a fork. Bring each one back to the primary "
              f"deliberately, or revert it, then run again:", file=sys.stderr)
        for rel in only_dst:
            print(f"  {rel}", file=sys.stderr)
        return 2

    base = load_state(a.mirror)
    if base is not None:
        edited = sorted(rel for rel in changed if rel in base and sha256(dst[rel]) != base[rel])
        if edited:
            print(f"REFUSED: {len(edited)} file(s) in the mirror hold bytes that are neither the primary's nor the "
                  f"bytes the last sync recorded. That is an edit made in the mirror, and a sync would overwrite it "
                  f"as an update and lose it without a word:", file=sys.stderr)
            for rel in edited:
                print(f"  {rel}", file=sys.stderr)
                print(f"    mirror {sha256(dst[rel])[:12]}  primary {sha256(src[rel])[:12]}  last sync {base[rel][:12]}",
                      file=sys.stderr)
            print("  Bring the change back to the primary deliberately, or revert it. If the mirror's bytes are only a "
                  "sync whose state file was never committed, re-run with --adopt after reading the diff.",
                  file=sys.stderr)
            return 2
    elif changed and not a.adopt:
        print(f"REFUSED: no {STATE} at the mirror root, so a mirror-side edit cannot be told from an update. "
              f"Read the drift below, confirm the mirror holds nothing the primary lacks, then run once with "
              f"--adopt to record the baseline.", file=sys.stderr)
        for rel in changed:
            print(f"  {rel}", file=sys.stderr)
        return 2

    dirty = git_dirty(a.mirror, [LIB] + sorted(src_owner))
    if dirty and not a.check:
        print(f"REFUSED: the mirror has uncommitted changes under {LIB}/. Commit or revert them first; a sync "
              f"that lands on top of them hides whether they came from here:", file=sys.stderr)
        for l in dirty[:10]:
            print(f"  {l}", file=sys.stderr)
        return 2

    leaks = programme_leak(primary_lib, src)
    if leaks:
        msg = ("a stack file carries programme-specific pointers; the mirror is meant to be general "
               "(target + date + result only, no programme row ids or paths)")
        if a.check or not a.allow_leak:
            print(f"REFUSED: {msg}:", file=sys.stderr)
            for l in leaks[:12]:
                print(f"  {l}", file=sys.stderr)
            print("  fix the primary, or pass --allow-leak to sync anyway", file=sys.stderr)
            return 2

    if not only_src and not changed:
        print("clean: the mirror matches the primary")
        if a.check:
            return 0
    else:
        print(f"drift: {len(only_src)} to add, {len(changed)} to update")
        for rel in only_src:
            print(f"  add     {rel}")
        for rel in changed:
            print(f"  update  {rel}")
        if a.check:
            return 1

    if not a.check:
        for rel in only_src + changed:
            # library files land under _knowledge/; owner-record files keep their repo-relative path
            target = os.path.join(mirror_lib if rel in src_lib else a.mirror, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(src[rel], "rb") as fh_in, open(target, "wb") as fh_out:
                fh_out.write(fh_in.read())
        print(f"wrote {len(only_src) + len(changed)} file(s) into {a.mirror} "
              f"({len(src_lib)} under {LIB}/, {len(src_owner)} owner record)")
        commit = git_head(a.primary)
        state_path = save_state(a.mirror, src, commit)
        print(f"state    {state_path}")
        print("         commit it with the mirror change: without it the next run cannot tell a stale mirror "
              "from an edited one, and will refuse")

    commit = git_head(a.primary)
    export = write_export(primary_lib, a.export_dir, src_lib, commit)
    print(f"export   {export} ({os.path.getsize(export)} bytes, primary commit {commit})")
    print("         two durable copies are the two repos; this export is a session convenience, not a backup")
    return 0


if __name__ == "__main__":
    sys.exit(main())
