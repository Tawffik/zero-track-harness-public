#!/usr/bin/env python3
"""edge-count.py - how many of the work files cite the knowledge base.

The question this answers, in the owner's words on 2026-12-09: everything we build should serve the
bug bounty, so how much of the work actually reads what we built. The first reading was taken by hand
on 2026-12-09 and is section 9 of `_knowledge/AUDIT/BENCHMARK-2026-12-09.md`; this script is that
reading, written down, so the second one is produced by the same code and the two are comparable.

A file cites the knowledge base when it carries any of:

  * a `primitive:` header line (the attempt binder's field);
  * a `_knowledge/` path;
  * an `[A: ...]` anchor;
  * a class row id such as `IDOR-5`;
  * a `C<n>` row id on a line that also says class, row, primitive or knowledge.

That is a deliberately generous test: it asks whether the file reaches into the knowledge base at all,
not whether the row it names is apt. Judging aptness is a reading task.

Usage:
    python3 scripts/edge-count.py --repo .        # the table
    python3 scripts/edge-count.py --repo . --json # the same numbers, machine-readable

Exit codes: 0 always, unless the tree cannot be read (2). This is a measurement, not a gate.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

GROUPS = {
    "attempts": ["programmes/*/attempts/**/*.md"],
    "findings": ["programmes/*/findings/**/*.md"],
    "reports": ["programmes/*/reports/**/*.md"],
    "submissions": ["submissions/*.md", "submissions/outcomes/**/*.md", "submissions/packages/**/*.md"],
    "writeups": ["writeups/**/*.md"],
}
PRIMITIVE = re.compile(r"^\s*primitive[s]?\s*:\s*\S+", re.M)
KPATH = re.compile(r"_knowledge/|\[A:")
CLASS_ID = re.compile(r"\b(?:IDOR|ADMIN|BL|MASS|MA|SSRF|SQLI|XSS|CSRF|CORS|SESS|CACHE|UPLOAD|RACE|SMUGGLE|INJECTION|OPEN)-[0-9]{1,2}\b")
C_ROW = re.compile(r"(?i)(?:class|row|primitive|knowledge)[^\n]{0,80}\bC[0-9]{1,3}\b|\bC[0-9]{1,3}\b[^\n]{0,80}(?:class|row|primitive|knowledge)")


def files(repo, patterns):
    out = []
    for pattern in patterns:
        out += [p for p in glob.glob(os.path.join(repo, pattern), recursive=True) if p.endswith(".md")]
    return sorted(set(out))


def cites(text):
    return bool(PRIMITIVE.search(text) or KPATH.search(text) or CLASS_ID.search(text) or C_ROW.search(text))


def main(argv):
    ap = argparse.ArgumentParser(prog="edge-count")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)
    rows, total, citing = [], 0, 0
    try:
        for group, patterns in GROUPS.items():
            fs = files(repo, patterns)
            n = 0
            for f in fs:
                with open(f, encoding="utf-8", errors="ignore") as fh:
                    if cites(fh.read()):
                        n += 1
            rows.append((group, len(fs), n, len(fs) - n))
            total += len(fs)
            citing += n
    except OSError as exc:
        print("edge-count: %s" % exc)
        return 2
    if a.json:
        print(json.dumps({"groups": [{"group": g, "files": f, "citing": c, "none": z} for g, f, c, z in rows],
                          "total": total, "citing": citing, "none": total - citing}, indent=1))
        return 0
    print("| Group | Files | Cite a knowledge row | Cite nothing |")
    print("| --- | --- | --- | --- |")
    for g, f, c, z in rows:
        print("| %s | %d | %d | %d |" % (g, f, c, z))
    print("| **Total** | **%d** | **%d (%.1f%%)** | **%d** |" % (total, citing, 100.0 * citing / total if total else 0, total - citing))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
