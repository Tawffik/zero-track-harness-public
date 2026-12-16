#!/usr/bin/env python3
"""lifecycle-rows - every attempt is named in its programme's LIFECYCLE.md.

Found on 2026-12-09 by tracing the OVHcloud redirect attempt end to end. The attempt carried a verdict, a map row, a
primitive row, a run-register line and a row in the primitive table, and its programme's `LIFECYCLE.md` - the file
whose job is to say what is dead - did not name it. That file had been written at 15:53 and the attempt landed at 16:48,
and nothing in the estate could tell: `scripts/programme-files.py` checks the file exists, and `scripts/knowledge-join-gate.py`
compares a LIFECYCLE row against a `KNOWLEDGE.md` claim only where a programme holds both files.

So the rule is the smallest one that closes the hop: for every `programmes/<slug>/attempts/*.md`, the programme's
`LIFECYCLE.md` has to name the file. A row is the record of a state; an attempt the table does not name is work whose
state nobody can read.

What this does not do, on purpose: it does not read the status cell and judge it true. The status is a lane's verdict
about its own measurement, and a gate that graded it would be guessing at evidence it did not take. This gate refuses
the attempt with no row at all, and names both files.

Debt. Attempts that were in the tree before this gate landed are listed in `scripts/lifecycle_rows_allow.txt` with a
reason, the same shape as `scripts/evidence_header_allow.txt`: an exception is written down with its reason or it is not
an exception. They are printed as debt on every run, not as a pass. A line whose attempt now has a row, or whose file is
gone, is a NOTE and never a refusal - a gate that reds on a record somebody has since fixed punishes the fix.

Usage:
    python3 scripts/lifecycle-rows.py --repo .

Exit: 0 every attempt named or grandfathered, 1 an attempt with no row.
"""
import argparse
import os
import sys

ALLOW = os.path.join("scripts", "lifecycle_rows_allow.txt")
SKIP = {"README.md", "INDEX.md"}


def attempts(root):
    """Every attempt file in the tree, as a repo-relative path, in a stable order."""
    base = os.path.join(root, "programmes")
    out = []
    if not os.path.isdir(base):
        return out
    for slug in sorted(os.listdir(base)):
        adir = os.path.join(base, slug, "attempts")
        if not os.path.isdir(adir):
            continue
        for name in sorted(os.listdir(adir)):
            if not name.endswith(".md") or name in SKIP:
                continue
            out.append("programmes/%s/attempts/%s" % (slug, name))
    return out


def load_allow(root):
    allow = {}
    path = os.path.join(root, ALLOW)
    if not os.path.isfile(path):
        return allow
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(None, 1)
            allow[parts[0]] = parts[1] if len(parts) > 1 else ""
    return allow


def main():
    ap = argparse.ArgumentParser(prog="lifecycle-rows")
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.abspath(args.repo)

    allow = load_allow(root)
    rows = attempts(root)
    named, refused, grandfathered, notes = [], [], [], []
    no_lifecycle = {}
    for rel in rows:
        slug = rel.split("/")[1]
        life_rel = "programmes/%s/LIFECYCLE.md" % slug
        life = os.path.join(root, life_rel)
        if rel in allow:
            grandfathered.append(rel)
            if not os.path.isfile(life):
                no_lifecycle.setdefault(slug, []).append(rel)
                continue
            if os.path.basename(rel) in open(life, encoding="utf-8", errors="replace").read():
                notes.append("%s now has a row in %s, so its line in %s is spent and can go"
                             % (rel, life_rel, ALLOW))
            continue
        if not os.path.isfile(life):
            refused.append((rel, "%s does not exist" % life_rel))
            continue
        text = open(life, encoding="utf-8", errors="replace").read()
        if os.path.basename(rel) in text:
            named.append(rel)
        else:
            refused.append((rel, "%s does not name it" % life_rel))

    for rel in sorted(set(allow) - set(rows)):
        notes.append("%s is named in %s and is not an attempt file in the tree" % (rel, ALLOW))
    for slug, rels in sorted(no_lifecycle.items()):
        notes.append("%s: %d grandfathered attempt(s) and no programmes/%s/LIFECYCLE.md at all - the row cannot "
                     "be written until the file exists, which scripts/programme-files.py names as debt"
                     % (slug, len(rels), slug))

    if refused:
        print("lifecycle-rows/1  FAIL  %d attempt(s): %d named, %d grandfathered, %d refused"
              % (len(rows), len(named), len(grandfathered), len(refused)))
        for rel, why in refused:
            print("  refused  %s  (%s)" % (rel, why))
        print("  a row is the record of a state: add the row to the programme's LIFECYCLE.md from the attempt's own"
              " verdict, or list the file in %s with the reason it cannot be stated yet" % ALLOW)
        return 1

    print("lifecycle-rows/1  CLEAN  %d attempt(s), %d named in their programme's LIFECYCLE.md, 0 refused, "
          "%d grandfathered in %s (debt, printed every run)"
          % (len(rows), len(named), len(grandfathered), ALLOW))
    for note in notes:
        print("  NOTE  %s" % note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
