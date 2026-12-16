#!/usr/bin/env python3
"""ahead-case - the drift check's seeded cases, run against a page this builds.

The gate compares section 0 of the page with the number the instrument computes. The number comes from the whole tree,
but the thing under test is the checker, so the case writes a page with `--write`, breaks it in the way the fixture
names, and runs `--check` against that page.

    python3 scripts/ahead-case.py --fixture _shared/ahead-case-stale.json
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ahead-case")
    ap.add_argument("--fixture", required=True)
    a = ap.parse_args(argv)
    spec = json.load(open(a.fixture, encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="ahead-case-") as tmp:
        page = os.path.join(tmp, "AHEAD.md")
        open(page, "w", encoding="utf-8").write("# AHEAD\n\n## 0. The number\n\n**AHEAD = 0.00**\n")
        w = subprocess.run([sys.executable, os.path.join(HERE, "ahead.py"), "--write", "--page", page],
                           capture_output=True, text=True)
        if w.returncode != 0:
            print("     the write half failed: " + ((w.stdout or w.stderr).strip().splitlines() or [""])[-1][:160])
            return 2
        text = open(page, encoding="utf-8").read()
        mode = spec.get("mode", "clean")
        if mode == "stale":
            text = re.sub(r"\*\*AHEAD = [0-9.]+\*\*", "**AHEAD = 0.99**", text, count=1)
        elif mode == "missing":
            text = re.sub(r"\*\*AHEAD = [0-9.]+\*\*", "no number line", text, count=1)
        open(page, "w", encoding="utf-8").write(text)
        p = subprocess.run([sys.executable, os.path.join(HERE, "ahead.py"), "--check", "--page", page],
                           capture_output=True, text=True)
        for line in (p.stdout or p.stderr).strip().splitlines()[-2:]:
            print("     " + line[:180])
        print("     mode=%s exit=%d" % (mode, p.returncode))
        return p.returncode


if __name__ == "__main__":
    sys.exit(main())
