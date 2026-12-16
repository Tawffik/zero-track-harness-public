#!/usr/bin/env python3
"""one-entry - exactly one file in the estate may call itself the start.

Why this exists: on 2026-12-09 five files each told a cold run to open itself first. `AGENTS.md` said "read this
first, in every run"; `_shared/READ-FIRST.md` said "the one file a lane reads before it answers anything";
`BOOT.md` gave a read order that started at `_shared/NEXT.md`; `STATE-NOW.md` said "read this file before
answering anything about the work"; and `_shared/NEXT.md` said "this file is read first". A lane that opens the
wrong one is not wrong about a fact, it is working from a different record, and no gate noticed because every one
of those files was individually true to its own reader.

The rule is explicit rather than inferred. The entry point carries `entry-point: yes` in its first 30 lines, and it
is the only tracked markdown file allowed to carry that token. It is `AGENTS.md`, because that is the file the
estate's own standing instruction names first: "Before your first action in any run, read `AGENTS.md`, then this
file, then your row in `LANES.md`" (`_knowledge/CONTRACT.md`, section 0). Every other front-door file carries a
pointer to it in its first 25 lines.

The prose scan is the second net, for a lane that writes a new claim without the token. It reads the first 25 lines
of the front-door files only, and a line that names another file is a pointer rather than a claim, so
"read `AGENTS.md` first" passes and "read this file first" does not.

Usage, from the repository root:
  python3 scripts/one-entry.py --repo .

Exit codes: 0 clean, 1 a second claim or a missing pointer, 2 not measurable.
"""
import argparse
import datetime
import os
import re
import subprocess
import sys

# The token is a declaration, so it is read where a declaration lives: at the start of a line, bare. A document that
# discusses the token - an audit that quotes it in backticks, a table that lists the file that carries it - was being
# counted as claiming it, which made the gate refuse the record of its own rule.
TOKEN = "entry-point: yes"
TOKEN_DECLARED = re.compile(r"^entry-point:\s*yes\s*$", re.M)
ENTRY = "AGENTS.md"
HEAD_LINES = 25
TOKEN_LINES = 30
# The files a cold run can land on: the front door, the two pointer pages, the state, the next action, the rules.
FRONT_DOOR = [
    "AGENTS.md",
    "BOOT.md",
    "README.md",
    "FINISH-LINES.md",
    "STATE-NOW.md",
    "_shared/READ-FIRST.md",
    "_shared/NEXT.md",
    "_shared/START-HERE.md",
    "_knowledge/CONTRACT.md",
    "_knowledge/LANES.md",
    # The four below carry the chain sentence too, and they were the family the 2026-12-09 morning fix missed: the
    # fix was applied to this list rather than to the files that carry the sentence, and nothing watched these four.
    # On the list they are judged by the same two nets as the rest of the front door.
    "_registry.md",
    "WORKING-STANDARD.md",
    "ESTATE.md",
    "OWNER-CONTEXT.md",
]
# A claim that this file itself is the start. The Arabic line is the one `_shared/NEXT.md` carried.
CLAIM = re.compile(
    r"read this (?:file )?first"
    r"|read this before"
    r"|is the entry point"
    r"|the one file .{0,40}reads? before"
    r"|the first read\b"
    r"|read me first"
    r"|start here"
    r"|\u064a\u062a\u0642\u0631\u0623 \u0627\u0644\u0623\u0648\u0644",
    re.IGNORECASE,
)
NAMED_FILE = re.compile(r"[A-Za-z0-9_./-]+\.md")
# The read order START-HERE tells a lane to follow, parsed from that page rather than restated here: four documents,
# named as "**Document one: `path`**" and so on. The front-door list above guards the pages a cold run can land on;
# this guards the files a lane is told to read first, which nothing watched until 2026-12-11.
READ_ORDER_LINE = re.compile(r"^\*\*Document (?:one|two|three|four): `([^`]+\.md)`", re.M)
START_HERE = os.path.join("_shared", "START-HERE.md")


def read_order(root):
    try:
        text = open(os.path.join(root, START_HERE), encoding="utf-8").read()
    except OSError:
        return []
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime("%Y-%m-%d")
    # The page names the day's file as `<today>`, which is right for a reader and useless to a checker.
    return [rel.replace("<today>", today) for rel in READ_ORDER_LINE.findall(text)]



def tracked(root):
    p = subprocess.run(["git", "-C", root, "ls-files", "*.md"], capture_output=True, text=True)
    if p.returncode != 0:
        return None
    return [l for l in p.stdout.splitlines() if l.strip()]


def head(path, n):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return [next(handle, "") for _ in range(n)]
    except OSError:
        return []


def main(argv=None):
    ap = argparse.ArgumentParser(prog="one-entry")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    files = tracked(root)
    if files is None:
        print("one-entry  NOT MEASURABLE  not a git checkout, so the tracked markdown files are unknown")
        return 2
    files = [f for f in files if os.path.isfile(os.path.join(root, f))]
    if ENTRY not in files:
        print("one-entry  FAIL  %s is not a tracked markdown file, so the estate has no entry point" % ENTRY)
        return 1

    failures = []
    notes = []

    # 1. The token: exactly one file carries it, and it is the entry point.
    token_holders = [f for f in files if TOKEN_DECLARED.search("".join(head(os.path.join(root, f), TOKEN_LINES)))]
    if len(token_holders) != 1:
        failures.append("%d file(s) carry `%s`: %s - exactly one may, and it is %s"
                        % (len(token_holders), TOKEN, ", ".join(sorted(token_holders)) or "none", ENTRY))
    elif token_holders[0] != ENTRY:
        failures.append("`%s` is carried by %s, not by %s: the entry point is fixed at %s"
                        % (TOKEN, token_holders[0], ENTRY, ENTRY))

    # 1b. The four documents a lane is told to read first must send it to the entry point.
    for rel in read_order(root):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            failures.append("`%s` is in the read order and is not in the tree, so a lane told to read it finds nothing"
                            % rel)
            continue
        if not any(ENTRY in line for line in head(path, HEAD_LINES)):
            failures.append("`%s` is in the read order and does not name %s in its first %d lines, so a lane that "
                            "starts there is not sent to the entry point" % (rel, ENTRY, HEAD_LINES))

    # 2. The prose scan, over the front-door files only.
    claimants = []
    for f in FRONT_DOOR:
        if f not in files:
            notes.append("%s is not in the tree, so it was not judged" % f)
            continue
        own = os.path.basename(f)
        for i, line in enumerate(head(os.path.join(root, f), HEAD_LINES), 1):
            if not CLAIM.search(line):
                continue
            named = [n for n in NAMED_FILE.findall(line) if os.path.basename(n) != own]
            if named:
                continue  # a pointer at another file, not a claim to be the start
            claimants.append("%s:%d: %s" % (f, i, line.strip()[:110]))
            break
    extra = [c for c in claimants if not c.startswith(ENTRY + ":")]
    if len(claimants) > 1:
        failures.append("%d file(s) in the first %d lines call themselves the start: %s"
                        % (len(claimants), HEAD_LINES, " | ".join(claimants)))
    elif extra:
        failures.append("the only file calling itself the start is %s, and the entry point is %s"
                        % (extra[0], ENTRY))

    # 3. Every other front-door file points at the entry point.
    for f in FRONT_DOOR:
        if f == ENTRY or f not in files:
            continue
        text = "\n".join(head(os.path.join(root, f), HEAD_LINES))
        if os.path.basename(ENTRY) not in text:
            failures.append("%s does not name %s in its first %d lines, so a lane landing there is not sent on"
                            % (f, ENTRY, HEAD_LINES))

    if failures:
        print("one-entry  FAIL  %d defect(s)" % len(failures))
        for line in failures:
            print("  - " + line)
        return 1
    print("one-entry  CLEAN  one entry point (%s, `%s`), %d front-door file(s) pointing at it, "
          "%d tracked markdown file(s) scanned" % (ENTRY, TOKEN, len(FRONT_DOOR) - 1, len(files)))
    for line in notes:
        print("  note: " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
