#!/usr/bin/env python3
"""read-order - the order a lane is told to read, resolved from the ref that is actually published.

Main's instruction, 2026-12-15: every lane that had the repo disagreed about where the reading list lives. One read
`_shared/OWNER-RULES.ADDITIONS.md`; another reported `OWNER-RULES.ADDITIONS.md`, `START-HERE.md` and `BUILD.md` as
missing at the root; a third found them under `_shared/`. One lane got a tarball of `programmes/` only. So the order
either names paths that do not resolve or names them ambiguously, and a lane that cannot find the first document
cannot follow the order.

A check cannot prove a lane read something. It can prove the thing it was told to read is there, at the path it was
given, on the ref it will actually get. That is what this does, and it stops there.

Three refusals, each by name:

  1. A path the order names that does not exist at the ref. A lane following the order hits a 404 and has to guess
     whether the document moved, was renamed, or never existed.
  2. A templated path (`_knowledge/targets/<target>/PIPELINE.md`) with nothing behind it, because a template that
     matches nothing reads as a path and is not one.
  3. A document that says of itself `entry-point: yes` and that the order does not name. That is the "exists in the
     tree but is not in the order" half: a lane arriving cold has to find it by accident.

The entry-point half is the same fact `one-entry` already owns (`scripts/one-entry.py`: exactly one tracked markdown
file may carry `entry-point: yes`). This check does not re-derive that rule; it reads the same anchored line and asks
the different question - whether the order names the document that carries it - so the two cannot disagree about what
an entry point is.

The order is read from `AGENTS.md`, which is the file a lane is handed first, and every path is resolved against
`origin/main` - the ref a clone gets - not against the working tree, because a path that resolves only in the lane's
own box is the defect being measured.

Scope, stated because a check that does not say what it skipped reads as complete: the entry-point half reads the
markdown at the tree root and in `_shared/` only, not every document in the tree. A document deeper in the tree that
claims to be an entry point is not judged here.

    python3 scripts/read-order.py --repo . --check     # exit 1 on any refusal
    python3 scripts/read-order.py --repo . --prove     # planted cases, then the check
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile

AGENTS = "AGENTS.md"
SECTION = "## The read order is in"
NEXT_SECTION = "\n## "
PATH_TOKEN = re.compile(r"`([A-Za-z0-9_.<>/-]+\.md|[A-Za-z0-9_.<>/-]+/[*A-Za-z0-9_.<>/-]*)`")
ENTRY_POINT = re.compile(r"^entry-point:\s*yes\s*$", re.M)


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def ref_or_main(repo, ref):
    """origin/main when it exists, else the tip. Named in the output either way."""
    rc, out, _ = git(repo, "rev-parse", "--verify", "--quiet", "%s^{commit}" % ref)
    if rc == 0:
        return ref
    rc, out, _ = git(repo, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    return "HEAD" if rc == 0 else None


def order_section(text):
    """The read-order section of AGENTS.md, from its heading to the next one."""
    i = text.find(SECTION)
    if i < 0:
        return None
    j = text.find(NEXT_SECTION, i + len(SECTION))
    return text[i:] if j < 0 else text[i:j]


def named_paths(section):
    """Every backticked path-shaped token in the section, in order, de-duplicated."""
    seen, out = set(), []
    for m in PATH_TOKEN.finditer(section):
        p = m.group(1).rstrip("/")
        if p.startswith("http") or p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def resolve(repo, ref, path):
    """(state, detail) for one path at the ref: exists with its line count, a template with its match count, or absent."""
    if "<" in path or "*" in path:
        # A git pathspec's `*` does not cross a directory separator, so the match is done here with fnmatch over the
        # whole tree. A template that matched nothing through git and matched files through fnmatch is the reason.
        import fnmatch
        pattern = path.replace("<target>", "*")
        rc, out, _ = git(repo, "ls-tree", "-r", "--name-only", ref)
        hits = [l for l in out.splitlines() if l and fnmatch.fnmatch(l, pattern)]
        if not hits:
            return "template-empty", "matches no file at %s" % ref
        return "template", "%d file(s), e.g. %s" % (len(hits), hits[0])
    rc, out, _ = git(repo, "cat-file", "-s", "%s:%s" % (ref, path))
    if rc != 0:
        return "absent", "does not exist at %s" % ref
    rc2, blob, _ = git(repo, "show", "%s:%s" % (ref, path))
    lines = blob.count("\n") if rc2 == 0 else 0
    return "file", "%d line(s)" % lines


def entry_points(repo, ref):
    """Markdown at the root and in _shared/ that says of itself `entry-point: yes`."""
    rc, out, _ = git(repo, "ls-tree", "-r", "--name-only", ref)
    if rc != 0:
        return []
    found = []
    for name in out.splitlines():
        if not name.endswith(".md"):
            continue
        if "/" in name and not name.startswith("_shared/"):
            continue
        if name.count("/") > 1:
            continue
        rc2, blob, _ = git(repo, "show", "%s:%s" % (ref, name))
        if rc2 == 0 and ENTRY_POINT.search(blob):
            found.append(name)
    return found


def check(repo, ref=None):
    ref = ref or ref_or_main(repo, "origin/main")
    if not ref:
        return None, ["no git ref to read: this is not a checkout"], [], ref
    rc, text, _ = git(repo, "show", "%s:%s" % (ref, AGENTS))
    if rc != 0:
        return None, ["%s does not exist at %s" % (AGENTS, ref)], [], ref
    section = order_section(text)
    if section is None:
        return None, ["%s carries no read-order section (looked for %r)" % (AGENTS, SECTION)], [], ref
    paths = named_paths(section)
    if not paths:
        return None, ["the read-order section names no path at all"], [], ref
    problems, resolved = [], []
    for path in paths:
        state, detail = resolve(repo, ref, path)
        resolved.append((path, state, detail))
        if state == "absent":
            problems.append("%s: named in the read order and %s" % (path, detail))
        elif state == "template-empty":
            problems.append("%s: the order names a template and it %s" % (path, detail))
    named = {p for p in paths}
    for name in entry_points(repo, ref):
        # The file the order is read from is the order's own entry, not a document the order has to name: a page
        # cannot be inside the list it defines. Every other document that calls itself an entry point must be named.
        if name == AGENTS:
            continue
        if name not in named:
            problems.append("%s: says `entry-point: yes` of itself and the read order does not name it" % name)
    return section, problems, resolved, ref


def prove():
    """Three planted cases in a throwaway repo, then the tree."""
    cases = []

    def case(name, ok, detail=""):
        cases.append((name, ok, detail))

    with tempfile.TemporaryDirectory() as d:
        repo = os.path.join(d, "repo")
        os.makedirs(os.path.join(repo, "_shared"))
        os.makedirs(os.path.join(repo, "_knowledge", "targets", "one"))
        files = {
            "_shared/STATE.md": "# state\n",
            "_shared/AGENT-TASKS.md": "# tasks\n",
            "_shared/START-HERE.md": "# index\n",
            "BOOT.md": "# boot\n",
            "_knowledge/targets/one/PIPELINE.md": "# pipeline\n",
        }
        for rel, body in files.items():
            full = os.path.join(repo, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            open(full, "w", encoding="utf-8").write(body)
        agents = ("# AGENTS\n\n" + SECTION + " `_shared/START-HERE.md`\n\n"
                  "0. `_shared/STATE.md`\n1. `BOOT.md`\n6. `_knowledge/targets/<target>/PIPELINE.md`\n\n## Next\n")
        open(os.path.join(repo, AGENTS), "w", encoding="utf-8").write(agents)
        git(repo, "init", "-q")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "one")
        _, problems, resolved, _ = check(repo, "HEAD")
        case("an order whose paths all resolve is clean", not problems, "; ".join(problems))
        case("every resolved path carries its line count",
             all(s in ("file", "template") for _, s, _ in resolved), str(resolved))

        open(os.path.join(repo, "_shared", "STATE.md"), "w", encoding="utf-8").write("# state\n")
        os.remove(os.path.join(repo, "_shared", "AGENT-TASKS.md"))
        open(os.path.join(repo, AGENTS), "w", encoding="utf-8").write(
            agents.replace("`_shared/STATE.md`", "`_shared/STATE.md` and `_shared/AGENT-TASKS.md`"))
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "two")
        _, problems, _, _ = check(repo, "HEAD")
        case("a path the order names that does not exist is refused by name",
             any("_shared/AGENT-TASKS.md" in p and "does not exist" in p for p in problems), "; ".join(problems))

        open(os.path.join(repo, "EXTRA.md"), "w", encoding="utf-8").write("# extra\n\nentry-point: yes\n")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "three")
        _, problems, _, _ = check(repo, "HEAD")
        case("an entry-point document the order does not name is refused",
             any("EXTRA.md" in p and "entry-point: yes" in p for p in problems), "; ".join(problems))

        open(os.path.join(repo, "EMPTY.md"), "w", encoding="utf-8").write("# empty\n")
        open(os.path.join(repo, AGENTS), "w", encoding="utf-8").write(
            agents.replace("\n## Next", "\n9. `_knowledge/targets/<target>/NOTHING.md`\n\n## Next"))
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "four")
        _, problems, _, _ = check(repo, "HEAD")
        case("a template that matches nothing is refused",
             any("NOTHING.md" in p and "matches no file" in p for p in problems), "; ".join(problems))

    held = sum(1 for _, ok, _ in cases if ok)
    for name, ok, detail in cases:
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (" + detail + ")"))
    print("read-order/prove  %d/%d cases hold" % (held, len(cases)))
    return 0 if held == len(cases) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="read-order")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", default=None)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        rc = prove()
        if rc != 0:
            return rc
    section, problems, resolved, ref = check(a.repo, a.ref)
    if ref is None:
        # Nothing to compare against is not a pass and not a red: exit 2, the estate's "could not measure" mode.
        print("CANNOT CHECK: %s" % "; ".join(problems))
        return 2
    print("READ ORDER - every path %s names, resolved at %s" % (AGENTS, ref))
    print("=" * 78)
    if section is None:
        for p in problems:
            print("  DEFECT  " + p)
        return 1
    for path, state, detail in resolved:
        print("  %-8s %-52s %s" % ("OK" if state in ("file", "template") else "MISSING", path, detail))
    total = sum(int(re.match(r"(\d+) line", d).group(1)) for _, s, d in resolved if s == "file")
    print("\n  %d path(s) named, %d resolved, %d line(s) of reading named concretely"
          % (len(resolved), sum(1 for _, s, _ in resolved if s in ("file", "template")), total))
    if problems:
        print("\nDEFECTS (%d)" % len(problems))
        for p in problems:
            print("  - " + p)
        return 1
    print("\nCLEAN - every path the order names resolves at %s, and every entry-point document is named." % ref)
    return 0


if __name__ == "__main__":
    sys.exit(main())
