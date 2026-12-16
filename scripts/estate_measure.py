#!/usr/bin/env python3
"""estate_measure.py - one automation's own record of what it changed.

Runs after a project's check and answers the only question that separates
automation from a log: did this run change anything, and how many runs in a row
have changed nothing?

  estate_measure.py --repo-dir . --automation vulnradar-monitor \
      --ledger _ledger/runs.jsonl --window-hours 24

Delta is measured from git, not from a claim: the files touched by commits in
the window plus files added under the output directories. A run whose last
--fail-after records are all zero exits 1, so the next run of the schedule is a
red one instead of another green line nobody reads.
"""

import argparse
import datetime as dt
import json
import os
import subprocess
import sys

OUTPUT_DIRS = ("output", "data", "reports", "results", "findings", "evidence")


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def commits_in_window(repo, hours):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)).isoformat()
    code, out, err = git(repo, "log", "--since", since, "--name-only", "--pretty=format:%H %cI")
    if code != 0:
        return None, [], err
    commits, files = 0, set()
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(line.split()) == 2 and line.split()[0].isalnum():
            commits += 1
        else:
            files.add(line)
    return commits, sorted(files), None


def output_files(repo):
    found = []
    for d in OUTPUT_DIRS:
        p = os.path.join(repo, d)
        if not os.path.isdir(p):
            continue
        for root, _dirs, names in os.walk(p):
            for n in names:
                found.append(os.path.relpath(os.path.join(root, n), repo))
    return sorted(found)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", default=".")
    ap.add_argument("--automation", required=True)
    ap.add_argument("--ledger", default="_ledger/runs.jsonl")
    ap.add_argument("--window-hours", type=float, default=24)
    ap.add_argument("--fail-after", type=int, default=3)
    ap.add_argument("--kind", choices=["produce", "verify"], default="produce",
                    help="verify runs are never counted as dead at zero delta")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    project = os.path.basename(os.path.abspath(a.repo_dir))
    commits, files, err = commits_in_window(a.repo_dir, a.window_hours)
    if commits is None:
        print(f"cannot read git history: {err}")
        return 2
    outs = output_files(a.repo_dir)
    delta = len(files) + len(outs)
    rec = {
        "at": dt.datetime.now().astimezone().isoformat(),
        "project": project,
        "automation": a.automation,
        "window_hours": a.window_hours,
        "commits": commits,
        "files_changed": len(files),
        "output_files": len(outs),
        "delta": delta,
        "kind": a.kind,
    }
    print(json.dumps(rec, indent=1))
    if a.dry_run:
        print("dry run, nothing written")
        return 0

    os.makedirs(os.path.dirname(os.path.abspath(a.ledger)) or ".", exist_ok=True)
    history = []
    if os.path.exists(a.ledger):
        with open(a.ledger) as f:
            history = [json.loads(l) for l in f if l.strip()]
    history.append(rec)
    with open(a.ledger, "w") as f:
        for r in history:
            f.write(json.dumps(r) + "\n")

    mine = [r for r in history if r["automation"] == a.automation][-a.fail_after:]
    if a.kind == "verify":
        print(f"ok: verify run recorded for {a.automation}")
        return 0
    if len(mine) >= a.fail_after and all(r["delta"] == 0 for r in mine):
        print(f"FAIL: {len(mine)} runs of {a.automation} in a row changed nothing")
        return 1
    print(f"ok: {len(mine)} run(s) on record for {a.automation}, delta {delta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
