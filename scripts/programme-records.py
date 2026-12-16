#!/usr/bin/env python3
"""programme-records - a programme with a scope has a record, and a ledger can be generated from it.

Found on 2026-12-09 by tracing OVHcloud: `scripts/scope-gate.py` printed `no programme record yet (no STATE.md, so no
ledger is generated; an open gap, not a pass): doit, ovhcloud`. The scope gate refuses a ledger row naming a host the
scope page excludes, and with no `STATE.md` there is no `LEDGER.json`, so the gate had nothing to judge on either
target. A gate that cannot read a target is not protecting it, and the line that said so was a note printed beside a
pass.

So: every `programmes/<slug>/` that holds a scope (`scope.json`, the object pinned from the page, or `SCOPE.md`) must
hold a `STATE.md`, because `scripts/zt_gate.py --write` compiles `LEDGER.json` and the three derived files from it and
takes only folders holding one. The record is a lane's to write; this gate refuses the folder that has none and names
it, and an allow file carries the reason where it cannot be written yet.

What it prints about the ledgers, because the difference matters: for each programme it says whether the ledger was
compiled from a pinned scope object (`scope.json`, the page read and the rows written down) or from a scope page only
(`SCOPE.md`, read but not pinned as an object), and which folders were left empty with a reason.

Exit: 0 every scope-holding programme has a record or a named reason, 1 one that has neither.
"""
import argparse
import os
import sys

ALLOW = os.path.join("scripts", "programme_records_allow.txt")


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
    ap = argparse.ArgumentParser(prog="programme-records")
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.abspath(args.repo)
    base = os.path.join(root, "programmes")
    allow = load_allow(root)
    if not os.path.isdir(base):
        print("programme-records/1  NOTHING TO CHECK  no programmes/ directory in %s" % root)
        return 2

    scoped, recorded, pinned, page_only, empty, refused, notes = 0, 0, 0, 0, [], [], []
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        if not os.path.isdir(d):
            continue
        has_object = os.path.isfile(os.path.join(d, "scope.json"))
        has_page = os.path.isfile(os.path.join(d, "SCOPE.md"))
        if not (has_object or has_page):
            continue
        scoped += 1
        state = os.path.join(d, "STATE.md")
        if not os.path.isfile(state):
            if slug in allow:
                empty.append((slug, allow[slug] or "no reason recorded"))
                continue
            refused.append(slug)
            continue
        recorded += 1
        if has_object:
            pinned += 1
        else:
            page_only += 1
        if not os.path.isfile(os.path.join(d, "LEDGER.json")):
            notes.append("%s holds a STATE.md and no LEDGER.json - run `python3 scripts/zt_gate.py --repo . --write`"
                         % slug)

    for slug in sorted(set(allow) - {s for s, _ in empty}):
        notes.append("%s is named in %s and no longer needs it (it has a STATE.md, or no scope): the line can go"
                     % (slug, ALLOW))

    if refused:
        print("programme-records/1  FAIL  %d programme(s) with a scope: %d recorded, %d refused"
              % (scoped, recorded, len(refused)))
        for slug in refused:
            print("  refused  programmes/%s  (holds a scope and no STATE.md, so zt_gate.py compiles no LEDGER.json "
                  "and scope-gate has nothing to judge)" % slug)
        print("  write programmes/<slug>/STATE.md from the programme's own files, or name it in %s with the reason "
              "the record cannot be written yet" % ALLOW)
        return 1

    print("programme-records/1  CLEAN  %d programme(s) with a scope: %d hold a STATE.md (%d with a pinned scope "
          "object, %d with a scope page only), %d left empty with a reason in %s"
          % (scoped, recorded, pinned, page_only, len(empty), ALLOW))
    for slug, why in empty:
        print("  empty  %s  (%s)" % (slug, why))
    for note in notes:
        print("  NOTE  %s" % note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
