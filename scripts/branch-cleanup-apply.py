#!/usr/bin/env python3
"""Delete branches a plan lists, re-proving each one at the moment of deletion.

The rule this exists to enforce: a proof taken when the list was built is not a
proof at the moment of deletion. So every branch is re-checked here, from a fresh
clone, immediately before it is deleted:

  1. fresh `git clone --bare --filter=tree:0` of the repository
  2. the branch tip in that clone must equal the tip_sha the plan recorded; if the
     branch moved since the plan was written, it is skipped and named
  3. `git merge-base --is-ancestor <tip> refs/heads/<base>` must exit 0
  4. the branch must not be the head of an open pull request, checked live
  5. only then: `git push origin --delete <branch>`, one branch name at a time,
     no --force, no --all, no pattern

Anything that fails a step is reported and NOT deleted. Nothing here retries a
delete, and nothing here deletes a branch whose tip it could not read.

Usage:
  GH_TOKEN=... python3 scripts/branch-cleanup-apply.py --plan plan.csv --dry-run
  GH_TOKEN=... python3 scripts/branch-cleanup-apply.py --plan plan.csv --apply

--dry-run is the default behaviour; --apply is required to delete anything. The
output is a CSV of what happened to every row: repo,branch,tip_sha,result,detail.
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

API = "https://api.github.com"


def token_from_git():
    out = subprocess.run(
        ["git", "-c", "credential.helper=" + os.environ.get("GH_CRED_HELPER", "manager"),
         "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n", capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if line.startswith("password="):
            return line[len("password="):]
    return ""


def api_get(token, path, allow_404=False):
    req = urllib.request.Request(API + path, headers={
        "Authorization": "token " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "branch-cleanup-apply",
    })
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404 and allow_404:
            return None
        raise


def git(args, cwd, helper):
    return subprocess.run(["git", "-c", "credential.helper=" + helper] + args,
                          cwd=cwd, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--apply", action="store_true", help="actually delete; default is a dry run")
    ap.add_argument("--out", required=True)
    ap.add_argument("--helper", default=os.environ.get("GH_CRED_HELPER", "manager"))
    ap.add_argument("--token-env", default="GH_TOKEN")
    ap.add_argument("--workdir", default="")
    args = ap.parse_args()

    token = os.environ.get(args.token_env) or token_from_git()
    if not token:
        raise SystemExit("no token: set %s or configure a git credential helper" % args.token_env)

    with open(args.plan, newline="") as f:
        rows = [r for r in csv.DictReader(f)]
    bad = [r for r in rows if not (r.get("tip_sha") or "").strip()]
    if bad:
        raise SystemExit("refusing to run on a plan with rows that carry no tip sha: %s"
                         % ", ".join("%s %s" % (r["repo"], r["branch"]) for r in bad[:5]))

    workdir = args.workdir or tempfile.mkdtemp(prefix="branch-cleanup-")
    os.makedirs(workdir, exist_ok=True)
    clones = {}
    results = []

    def clone(repo):
        if repo in clones:
            return clones[repo]
        d = os.path.join(workdir, repo + ".git")
        if not os.path.isdir(d):
            rc = git(["clone", "-q", "--bare", "--filter=tree:0",
                      "https://github.com/%s/%s" % (args.owner, repo), d], workdir, args.helper)
            if rc.returncode != 0:
                clones[repo] = None
                return None
        clones[repo] = d
        return d

    for row in rows:
        repo, branch = row["repo"], row["branch"]
        tip = row["tip_sha"].strip()
        base = row.get("base") or "main"
        if row.get("decision") != "DELETE":
            results.append([repo, branch, tip, "SKIPPED", "plan says %s" % row.get("decision")])
            continue
        d = clone(repo)
        if d is None:
            results.append([repo, branch, tip, "SKIPPED", "clone failed"])
            continue
        live = git(["rev-parse", "refs/heads/" + branch], d, args.helper)
        live_tip = live.stdout.strip()
        if live.returncode != 0 or not live_tip:
            results.append([repo, branch, tip, "SKIPPED", "branch not present in fresh clone"])
            continue
        if live_tip != tip:
            results.append([repo, branch, tip, "SKIPPED",
                            "tip moved since the plan: now " + live_tip])
            continue
        anc = git(["merge-base", "--is-ancestor", tip, "refs/heads/" + base], d, args.helper)
        if anc.returncode != 0:
            results.append([repo, branch, tip, "SKIPPED",
                            "not an ancestor of %s in a fresh clone" % base])
            continue
        prs = api_get(token, "/repos/%s/%s/pulls?state=open&per_page=100" % (args.owner, repo))
        if any(p["head"]["ref"] == branch for p in prs):
            results.append([repo, branch, tip, "SKIPPED", "head of an open pull request"])
            continue
        if not args.apply:
            results.append([repo, branch, tip, "WOULD_DELETE", "proved; dry run"])
            continue
        push = git(["push", "-q", "origin", "--delete", branch], d, args.helper)
        if push.returncode == 0:
            results.append([repo, branch, tip, "DELETED", ""])
        else:
            results.append([repo, branch, tip, "FAILED", (push.stderr or push.stdout).strip()[-200:]])

    with open(args.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["repo", "branch", "tip_sha", "result", "detail"])
        w.writerows(results)

    counts = {}
    for r in results:
        counts[r[3]] = counts.get(r[3], 0) + 1
    print("%s: %s" % (args.out, ", ".join("%s=%d" % kv for kv in sorted(counts.items()))))
    if not args.apply:
        print("dry run: nothing was deleted. Re-run with --apply to delete.")
    if args.workdir == "":
        shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    main()
