#!/usr/bin/env python3
"""
Census of the Hubstaff attempt files: how many requests the record can point at, per file.

Why this exists. On 2026-12-10 the Hubstaff no-finding report said the ten attempt files hold "about 160 requests over
roughly 60 named routes". Nobody could reproduce either figure: it was arithmetic on numbers the files state about
themselves, and three of the files state a total (11, 30, 17 requests) without itemising the requests anywhere in their
own text. A number in a filing that a reader cannot reproduce is the first thing a triager pulls, so this script counts
only what it can point at - a request written as an HTTP method beside a path - and prints the per-file table beside the
files' own self-statements so the gap is visible rather than argued about.

What it counts:
  - a "pointable request" is one method token followed within a few characters by a path or URL. Table rows, code
    blocks and prose all count the same way, because the record does not distinguish them.
  - "distinct paths" is the set of those paths with the scheme and host stripped and the query removed, so
    `https://api.hubstaff.com/v2/ping?x=1` and `/v2/ping` are one path. Id-specific paths are kept apart: the point is
    what a reader can point at, not a route-family count nobody wrote down.
  - "self-stated" is every `<n> requests|rows|surfaces|route shapes|bundles|paths` phrase in the file. It is printed so
    the difference between a claim and a count is on the page.

Usage:
  python3 scripts/hubstaff-census.py [--repo .] [--json]

Exit codes: 0 always. This is a measuring instrument, not a gate: nothing here refuses anything.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS")
REQUEST = re.compile(r"\b(" + "|".join(METHODS) + r")\b[\s`|]{1,6}"
                     r"((?:https?://[^\s`|)]+)|(?:/[A-Za-z0-9_\-{}/.:*?=&%]*))")
SELF = re.compile(r"(\d+)\s+(requests|request|rows|row|surfaces|surface|route shapes|bundles|paths|hosts)")


def normalise(path: str) -> str:
    path = re.sub(r"^https?://[^/]+", "", path)
    path = path.split("?")[0].split("#")[0]
    return path.rstrip(".,;:)`")


def census(repo: str) -> dict:
    files = sorted(glob.glob(os.path.join(repo, "programmes", "hubstaff", "attempts", "*.md")))
    rows = []
    every = set()
    total = 0
    for f in files:
        text = open(f, encoding="utf-8", errors="replace").read()
        pairs = [(m.group(1), normalise(m.group(2))) for m in REQUEST.finditer(text)]
        pairs = [(meth, p) for meth, p in pairs if p and p != "/"]
        stated = sorted({int(n) for n, _ in SELF.findall(text)}, reverse=True)
        rows.append({
            "file": os.path.basename(f),
            "requests": len(pairs),
            "distinct_paths": len({p for _, p in pairs}),
            "self_stated_numbers": stated,
        })
        total += len(pairs)
        every |= {p for _, p in pairs}
    return {"files": rows, "pointable_requests": total, "distinct_paths": len(every),
            "distinct_path_list": sorted(every),
            "files_with_no_pointable_request": [r["file"] for r in rows if r["requests"] == 0]}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Count what the Hubstaff attempt files can point at.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    result = census(os.path.abspath(args.repo))
    if args.json:
        print(json.dumps(result, indent=1))
        return 0

    print("%-58s %5s %6s  %s" % ("file", "req", "paths", "self-stated numbers"))
    for r in result["files"]:
        print("%-58s %5d %6d  %s" % (r["file"], r["requests"], r["distinct_paths"],
                                     r["self_stated_numbers"]))
    print()
    print("pointable requests: %d" % result["pointable_requests"])
    print("distinct paths:     %d" % result["distinct_paths"])
    if result["files_with_no_pointable_request"]:
        print("files that state a total and itemise nothing:")
        for name in result["files_with_no_pointable_request"]:
            print("  %s" % name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
