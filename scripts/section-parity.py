#!/usr/bin/env python3
"""section-parity - refuse a generator swap that would drop a section from RESUME.md.

`RESUME.md` is written by `scripts/gen_resume.py`. `scripts/resume.py` is to take the path, and the swap is gated by this
check rather than by anyone's judgement that parity has arrived: it reads the sections gen_resume.py produces **from
gen_resume.py itself** (its `build()`, not a hardcoded list, so the list cannot drift from the file it protects), reads
the sections resume.py produces, and refuses when the new output is missing any of them by name.

    python3 scripts/section-parity.py --repo . --feed feed     # the gate for the swap commit
    python3 scripts/section-parity.py --repo . --feed feed --show

Exit codes:
  0  every section gen_resume.py produces is produced by resume.py, by name
  1  REFUSED: one or more sections would be lost - the names are printed
  3  CANNOT CHECK: no feed for resume.py, or one of the generators could not run. Not a verdict on parity.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

HEAD = re.compile(r"^##\s+(.+?)\s*$", re.M)


def headings(text):
    return [m.group(1) for m in HEAD.finditer(text)]


def old_output(repo):
    """gen_resume.py's own output, by calling its build(), so the parity list is the file's and not this script's."""
    scripts = os.path.join(repo, "scripts")
    sys.path.insert(0, scripts)
    try:
        import gen_resume  # noqa: E402
    except Exception as e:  # the generator is gone, which is the post-swap state
        return None, f"scripts/gen_resume.py cannot be imported ({e})"
    try:
        return gen_resume.build(repo), None
    except Exception as e:
        return None, f"scripts/gen_resume.py build() failed ({e})"


def new_output(repo, feed):
    if not os.path.isdir(feed):
        return None, f"no feed at {feed}, so resume.py cannot generate anything"
    out = os.path.join(tempfile.mkdtemp(prefix="parity-"), "RESUME.md")
    p = subprocess.run([sys.executable, os.path.join(repo, "scripts", "resume.py"),
                        "--feed", feed, "generate", "--out", out],
                       capture_output=True, text=True)
    if p.returncode != 0 or not os.path.isfile(out):
        return None, f"resume.py generate exited {p.returncode}: {(p.stderr or p.stdout).strip()[:200]}"
    return open(out).read(), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--feed", default="feed")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()

    old, err = old_output(a.repo)
    if err:
        print(f"CANNOT CHECK: {err}")
        print("Not a verdict on parity: one side of the comparison did not run.")
        return 3
    new, err = new_output(a.repo, a.feed)
    if err:
        print(f"CANNOT CHECK: {err}")
        print("Not a verdict on parity: one side of the comparison did not run.")
        return 3

    want, have = headings(old), headings(new)
    missing = [h for h in want if h not in have]
    if a.show:
        print(f"gen_resume.py sections ({len(want)}): " + " | ".join(want))
        print(f"resume.py sections    ({len(have)}): " + " | ".join(have))
    print(f"sections gen_resume.py produces: {len(want)}; resume.py produces: {len(have)}; missing from resume.py: {len(missing)}")
    if missing:
        for h in missing:
            print(f"REFUSED: resume.py produces no section named '{h}', so the swap would delete it from RESUME.md")
        return 1
    print("PASS: every section gen_resume.py produces is produced by resume.py, by name")
    return 0


if __name__ == "__main__":
    sys.exit(main())
