#!/usr/bin/env python3
"""dashboard-check - the dashboard is a page that exists, and the record says where and what it reads.

    python3 scripts/dashboard-check.py --repo . --check   # the record is complete and every file it names exists
    python3 scripts/dashboard-check.py --repo . --live    # also fetch the page and report its status code
    python3 scripts/dashboard-check.py --repo . --prove   # planted cases

Why. "Dashboard" was on the not-built list for a day after it was built, because nothing in the estate named
it: the page lived at a URL and the source in another repo, and a reader of this tree could not tell either.
The record is `_shared/DASHBOARD.md`; this check keeps it honest about four things - the URL, the commit, the
files it reads, and that each of those files is in the tree.

`--live` is opt-in: it opens a socket, so it is not part of a tree check on a box with no network.
Exit: 0 the record is complete, 1 it is not, 2 cannot run.
"""

import argparse
import os
import re
import sys

PAGE = os.path.join("_shared", "DASHBOARD.md")
URL_RE = re.compile(r"https://files\.instinct\.com/[A-Za-z0-9]+")
COMMIT_RE = re.compile(r"`([0-9a-f]{7,40})`")
FILE_RE = re.compile(r"`((?:zt:|bt:|room:)?(?:_shared|estate|radar|submissions)/[^`]+)`")


def roots():
    return {"zt": os.environ.get("ZT_HARNESS") or "/tmp/zth", "bt": os.environ.get("ZT_BT") or os.getcwd()}


def check(repo):
    path = os.path.join(repo, PAGE)
    if not os.path.isfile(path):
        return ["%s is missing: the dashboard exists and nothing in the tree says so" % PAGE]
    text = open(path, encoding="utf-8").read()
    defects = []
    if not URL_RE.search(text):
        defects.append("%s names no published URL" % PAGE)
    if not COMMIT_RE.search(text):
        defects.append("%s names no commit for the source repo" % PAGE)
    named = sorted(set(FILE_RE.findall(text)))
    if not named:
        defects.append("%s names no file it reads, so nothing ties the numbers to a source" % PAGE)
    unverified = []
    for rel in named:
        if ":" in rel:
            prefix, local = rel.split(":", 1)
            base = roots().get(prefix, "")
            if not base or not os.path.isdir(base):
                unverified.append("%s names %s; the %r checkout is not on this box, so this is unverified here"
                                  % (PAGE, rel, prefix))
                continue
            if not os.path.exists(os.path.join(base, local)):
                defects.append("%s names %s, which is not in %s" % (PAGE, rel, base))
            continue
        if not os.path.exists(os.path.join(repo, rel)):
            defects.append("%s names %s, which is not in the tree" % (PAGE, rel))
    for u in unverified:
        print("UNVERIFIED %s" % u)
    return defects


def live(repo):
    import urllib.request
    path = os.path.join(repo, PAGE)
    m = URL_RE.search(open(path, encoding="utf-8").read()) if os.path.isfile(path) else None
    if not m:
        print("no URL to fetch")
        return 1
    try:
        req = urllib.request.Request(m.group(0), headers={"User-Agent": "zt-dashboard-check/1"})
        with urllib.request.urlopen(req, timeout=20) as r:
            print("%s -> %s" % (m.group(0), r.status))
            return 0 if r.status == 200 else 1
    except Exception as exc:
        print("%s -> %s: %s" % (m.group(0), type(exc).__name__, exc))
        return 1


def prove():
    import shutil
    import tempfile
    root = tempfile.mkdtemp(prefix="dashboard-check-")
    os.makedirs(os.path.join(root, "_shared"))
    os.makedirs(os.path.join(root, "estate"))
    open(os.path.join(root, "estate", "LANES-STATUS.json"), "w").write("{}")
    good = ("# d\n\nhttps://files.instinct.com/abc123 and commit `8e783a8`, reads `estate/LANES-STATUS.json`\n")
    cases = []
    open(os.path.join(root, PAGE), "w").write(good)
    cases.append(("a complete record passes", check(root), []))
    open(os.path.join(root, PAGE), "w").write("# d\n\nno url and no commit\n")
    cases.append(("a record with no URL fails", any("URL" in d for d in check(root)), True))
    open(os.path.join(root, PAGE), "w").write("https://files.instinct.com/abc123 `8e783a8` `estate/GONE.json`\n")
    cases.append(("a file it names that is missing fails", any("GONE" in d for d in check(root)), True))
    os.remove(os.path.join(root, PAGE))
    cases.append(("a missing record fails", len(check(root)), 1))
    shutil.rmtree(root, ignore_errors=True)
    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += 0 if ok else 1
        print("%-45s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    return 0 if bad == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="the dashboard record")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(args.repo, "_shared")):
        print("no _shared/ under %s" % args.repo)
        return 2
    if args.prove:
        return prove()
    if args.live:
        return live(args.repo)
    defects = check(args.repo)
    for d in defects:
        print("DEFECT %s" % d)
    if defects:
        return 1
    print("ok: the dashboard record names its URL, its commit and every file it reads")
    return 0


if __name__ == "__main__":
    sys.exit(main())
