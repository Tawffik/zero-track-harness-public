#!/usr/bin/env python3
"""table-fragment - a markdown table row that is not inside a table.

Why this exists. On 2026-12-08 the system map lane landed an index row one blank line below the table it belonged to, so
the row became a one-line block with no header and no separator: to a reader it looks like a table, to every parser it is
a paragraph. It was caught by rendering the changed region, which is a careful eye, and a careful eye does not run on the
next commit. This check is that eye as a program.

The rule, and nothing beyond it. Markdown is scanned line by line, fenced code blocks are skipped (a patch note quotes
tables inside ``` fences and those are text, not tables), and a block of consecutive lines beginning with `|` is a table
only when one of its first two lines is a separator row: cells of dashes with optional colons. A block with no separator
is a row that has lost its table, and that is the defect.

    python3 scripts/table-fragment.py --repo .                 # exit 1 on any fragment
    python3 scripts/table-fragment.py --repo . --prove        # the refusal cases first, then the tree

Exit: 0 every table row sits inside a table, 1 a fragment, 2 the tree could not be read.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile

# The files a lane writes by hand. A capture under sources/ is a transcript of someone else's page, and the `|` lines
# in it are that page's text, not our tables: judging those would bury the real fragments in noise, which is how a check
# stops being read.
SCOPE = ("programmes/", "_shared/", "_knowledge/classes/", "_knowledge/AUDIT/")
ALLOW = "scripts/table_fragment_allow.txt"

FENCE = re.compile(r"^\s*(```+|~~~+)")
SEPARATOR = re.compile(r"^\s*\|?[\s:|-]*-[\s:|-]*\|?\s*$")
# A row of ours starts at column 0 and ends with a trailing pipe. The trailing pipe is what separates a table row
# from a shell pipeline that begins with `|` in a code block, which is the false positive that made the first
# version of this check useless on the install notes.
ROW = re.compile(r"^\|.*\|\s*$")


def is_separator(line):
    return bool(SEPARATOR.match(line)) and "-" in line


def tracked_markdown(repo):
    out = subprocess.run(["git", "-C", repo, "ls-files", "*.md"], capture_output=True, text=True)
    if out.returncode != 0:
        raise OSError("git ls-files failed: %s" % (out.stderr or "").strip())
    return [p for p in out.stdout.splitlines() if p.strip() and p.startswith(SCOPE)]


def load_allow(repo):
    """path -> set of signatures already recorded as debt. Keyed on the row's own first characters, not its line
    number, so a fragment that moves is still the same debt and a new one in the same file is not covered by it."""
    allow = {}
    path = os.path.join(repo, ALLOW)
    if not os.path.isfile(path):
        return allow
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            rel, _, signature = line.partition("  ")
            allow.setdefault(rel.strip(), set()).add(signature.strip())
    return allow


def signature(first):
    # Cut, then strip again: the cut can land on a space, and a trailing space in the allow file would make an
    # entry that never matches the row it was written for.
    return first.strip()[:60].strip()


def _is_patch(path):
    """A patch file quotes rows for insertion into another file's table, so a row there has no header of its own
    by design. The estate's patches live under _shared/patches/, and a row quoted in one is an instruction, not a
    fragment that drifted out of a table. Narrow on purpose: nothing else is exempt."""
    return os.sep + "patches" + os.sep in os.path.abspath(path)


def scan(path):
    """Every block of `|` lines outside a fence whose first two lines carry no separator row."""
    if _is_patch(path):
        return []
    defects, block, start, fenced = [], [], 0, False
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return defects
    for number, line in enumerate(lines + [""], 1):
        if FENCE.match(line):
            fenced = not fenced
            if block and not any(is_separator(b) for b in block[:2]):
                defects.append((start, block[0]))
            block = []
            continue
        if fenced:
            continue
        if ROW.match(line):
            if not block:
                start = number
            block.append(line)
            continue
        if block:
            if not any(is_separator(b) for b in block[:2]):
                defects.append((start, block[0]))
            block = []
    return defects


CASES = [
    ("a table with a header and a separator", "| a | b |\n| --- | --- |\n| 1 | 2 |\n", 0),
    ("the defect: a row one blank line below its table",
     "| a | b |\n| --- | --- |\n| 1 | 2 |\n\n| 3 | 4 |\n", 1),
    ("the defect: a row block with no header at all", "| 3 | 4 |\n", 1),
    # The table above the prose keeps its separator, so only the rows below the prose are a defect. That is the
    # shape the lane hit: the header stayed put and the row that was appended landed on the far side of a blank line.
    ("a row appended below a paragraph that splits the table",
     "| a | b |\n| --- | --- |\n| 1 | 2 |\n\nprose\n\n| 3 | 4 |\n", 1),
    ("a shell pipeline beginning with `|` inside a fence", "```\nls | grep x\n  | jq -r '.y' | sort -u\n```\n", 0),
    ("a separator on the block's second line, which is a table",
     "| a | b |\n| :--- | ---: |\n| 1 | 2 |\n", 0),
]


def prove():
    """The refusal cases, each on a file of its own in a throwaway directory. A check that has never been shown a
    defect is only a check nobody has contradicted, and the defect this one exists for is one blank line."""
    held = 0
    with tempfile.TemporaryDirectory(prefix="table-fragment-prove-") as tmp:
        for name, text, want in CASES:
            path = os.path.join(tmp, "case.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            got = len(scan(path))
            ok = got == want
            held += ok
            print("  %s  %-58s %d defect(s), wanted %d" % ("held" if ok else "MISSED", name, got, want))
    if held != len(CASES):
        print("table-fragment/1  prove  FAILED  %d of %d cases held: this check cannot be trusted on the tree until "
              "they do." % (held, len(CASES)))
        return 1
    print("table-fragment/1  prove  CLEAN  %d of %d cases held, including the defect it was written for"
          % (held, len(CASES)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="table-fragment")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true",
                    help="run the refusal cases on a throwaway file first, then the tree")
    a = ap.parse_args(argv)
    if a.prove:
        rc = prove()
        if rc:
            return rc
    repo = os.path.abspath(a.repo)
    try:
        files = tracked_markdown(repo)
    except OSError as exc:
        print("table-fragment  NOT MEASURABLE  %s" % exc)
        return 2

    allow = load_allow(repo)
    found, checked, grandfathered = [], 0, 0
    for rel in files:
        path = os.path.join(repo, rel)
        if not os.path.isfile(path):
            continue
        checked += 1
        for number, first in scan(path):
            if signature(first) in allow.get(rel, set()):
                grandfathered += 1
                continue
            found.append((rel, number, first.strip()[:110]))

    debt = "" if not grandfathered else ("; %d grandfathered in %s, recorded debt and not a pass"
                                         % (grandfathered, ALLOW))
    if found:
        print("table-fragment/1  DEFECTS (%d in %d file(s)%s)" % (len(found), checked, debt))
        for rel, number, first in found[:40]:
            print("  %s:%d  %s" % (rel, number, first))
        if len(found) > 40:
            print("  ... and %d more" % (len(found) - 40))
        print("  A row with no header and no separator above it is a paragraph to every parser. Put it back in its "
              "table, or give it the header it needs.")
        return 1
    print("table-fragment/1  CLEAN  %d hand-written markdown file(s): every row beginning with `|` outside a code "
          "fence sits in a block with a header and a separator%s" % (checked, debt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
