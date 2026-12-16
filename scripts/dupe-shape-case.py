#!/usr/bin/env python3
"""dupe-shape-case - the three fixture proofs for the dupecheck shape rule, as cases rather than a transcript.

A transcript is not a check. Each case builds a throwaway git repository with one candidate folder, commits it at a
chosen instant, runs `dupe_gate.py --check` against it and exits with the gate's own code. The commit instant is the
argument: one case commits inside the shape window with a `+00:00` offset, which is the case a text comparison against
a `+02:00` constant gets wrong.

    python3 scripts/dupe-shape-case.py --fixture _shared/dupe-shape-open.json
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def build(spec, root):
    folder = os.path.join(root, "programmes", "demo", "findings", "demo")
    os.makedirs(folder, exist_ok=True)
    os.makedirs(os.path.join(root, "submissions"), exist_ok=True)
    open(os.path.join(folder, "REPORT.md"), "w", encoding="utf-8").write("# report\n\nA finding.\n")
    open(os.path.join(folder, "DUPECHECK.md"), "w", encoding="utf-8").write(spec["dupecheck"])
    open(os.path.join(root, "submissions", "_SUBMITTED.md"), "w", encoding="utf-8").write(
        "| S-900 | demo | demo | x | 2026-12-11 | programmes/demo/findings/demo/REPORT.md | filed |\n")
    for cmd in (["git", "init", "-q", "."], ["git", "config", "user.email", "case@selftest"],
                ["git", "config", "user.name", "case"]):
        subprocess.run(cmd, cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    env = dict(os.environ, GIT_AUTHOR_DATE=spec["commit_date"], GIT_COMMITTER_DATE=spec["commit_date"])
    subprocess.run(["git", "commit", "-q", "-m", "a pack"], cwd=root, check=True, env=env)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dupe-shape-case")
    ap.add_argument("--fixture", required=True)
    a = ap.parse_args(argv)
    spec = json.load(open(a.fixture, encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="dupe-shape-") as tmp:
        build(spec, tmp)
        p = subprocess.run([sys.executable, os.path.join(HERE, "dupe_gate.py"), "--root", tmp,
                            "--check", "--allow-own-record-gap"], capture_output=True, text=True)
        lines = (p.stdout or p.stderr).strip().splitlines()
        for line in lines:
            print("     " + line[:200])
        print("     committed at %s; exit=%d" % (spec["commit_date"], p.returncode))
        return p.returncode


if __name__ == "__main__":
    sys.exit(main())
