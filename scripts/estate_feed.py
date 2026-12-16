#!/usr/bin/env python3
"""estate_feed.py - build the resume feed from the GitHub API, with no agent in the loop.

This is the collector the workflow calls before resume.py. It produces the five
files resume.py and estate_ledger.py read:

  repos.json      full_name, private, language, updated_at, description
  workflows.json  repo -> workflow file names under .github/workflows
  roots.json      repo -> root entries
  cron.json       repo -> the on:/schedule lines of each workflow
  runs.json       repo -> the last workflow run (public repos, or any repo with a token)
  yt-prod.json    the content project's own last commit, which is the one thing resume.py needs and the
                  five above do not carry: it is not a workflow's activity but the repo's. Written only
                  when the API answers. A file with a placeholder commit in it would be a stub, and a
                  stub is how a chain reads green over a section nobody measured

Auth: reads GITHUB_TOKEN from the environment. Without one it still runs, on
public repos only, inside the 60 requests an hour an anonymous client gets, so
--limit exists for that case. With a token the whole estate fits in one run.

  python3 estate_feed.py --owner Tawffik --out feed --limit 12        # anonymous probe
  GITHUB_TOKEN=... python3 estate_feed.py --owner Tawffik --out feed  # the real run
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"


def call(path, token=None):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "estate-feed",
        "X-GitHub-Api-Version": "2022-11-28",
        **({"Authorization": "Bearer " + token} if token else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:  # network, timeout
        return None, str(e)[:120]


def api_count(path, token=None):
    """The number of items the API reports for a list endpoint, from the Link header's last page.

    A list call answers with one page and no complaint, so a feed built from it can carry half the estate while every
    number downstream looks real. This asks the API how many there are, and the caller refuses when the two disagree.
    """
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "estate-feed",
        **({"Authorization": "Bearer " + token} if token else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            link = r.headers.get("Link") or ""
    except Exception as e:
        return None, str(e)[:120]
    m = re.search(r'[?&]page=(\d+)>;\s*rel="last"', link)
    if m:
        return int(m.group(1)), None
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return len(json.load(r)), None
    except Exception as e:
        return None, str(e)[:120]


def tree_paths(full_name, token):
    """All paths on the default branch, one request instead of two per directory."""
    info, err = call(f"/repos/{full_name}", token)
    if err:
        return None, err
    branch = info.get("default_branch") or "main"
    t, err = call(f"/repos/{full_name}/git/trees/{branch}?recursive=1", token)
    if err:
        return None, err
    return [x["path"] for x in t.get("tree", [])], None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", default="Tawffik")
    ap.add_argument("--out", default="feed")
    ap.add_argument("--limit", type=int, default=0, help="stop after N repos, for an anonymous run")
    ap.add_argument("--token-env", default="GITHUB_TOKEN")
    ap.add_argument("--yt-repo", default="Tawffik/yt-prod",
                    help="the content project whose last commit resume.py's yt-prod row measures")
    a = ap.parse_args()
    token = os.environ.get(a.token_env) or None
    if not token:
        print("no token in " + a.token_env + ": public repos only, 60 requests an hour")

    repos, err = call(f"/user/repos?per_page=100&affiliation=owner&sort=updated", token)
    reported, cerr = api_count("/user/repos?per_page=1&affiliation=owner", token)
    if cerr is None and reported is not None and not a.limit and reported != len(repos):
        print(f"REFUSED: the API reports {reported} repositories for {a.owner} and this feed has {len(repos)}. "
              f"A feed that carries part of the estate makes every number downstream look real, so nothing was written.")
        return 1
    if cerr is not None:
        print(f"cannot confirm the repository count ({cerr}); the feed is written and this run does not claim it is complete")
    # `/users/<owner>/repos` answers with public repositories only, even when a token is sent: it gave 31 of the
    # owner's 79, and the missing half is where the load-bearing work is. `/user/repos` with affiliation=owner is the
    # authenticated list. Proven: 31 repos and no `learning` before, 79 repos and `learning` present after.
    if err:
        print("cannot list repos: " + err)
        return 2
    if a.limit:
        repos = repos[: a.limit]

    workflows, roots, cron, runs = {}, {}, {}, {}
    for r in repos:
        full = r["full_name"]
        name = full.split("/")[-1]
        paths, err = tree_paths(full, token)
        if err:
            print(f"  {name}: {err}")
            continue
        workflows[name] = sorted(os.path.basename(p) for p in paths
                                 if p.startswith(".github/workflows/") and p.count("/") == 2
                                 and p.endswith((".yml", ".yaml")))
        roots[name] = sorted({p.split("/")[0] for p in paths})
        # schedule lines need the workflow bodies, one request each, only for repos that have any
        lines = []
        for wf in workflows[name]:
            body, err = call(f"/repos/{full}/contents/.github/workflows/{wf}", token)
            if err or not body:
                continue
            import base64
            try:
                text = base64.b64decode(body["content"]).decode("utf-8", "replace")
            except Exception:
                continue
            for line in text.splitlines():
                s = line.strip()
                if s.startswith(("on:", "schedule:", "push:", "pull_request:", "workflow_dispatch:")) or s.startswith("- cron"):
                    lines.append(s)
        cron[name] = lines
        run, err = call(f"/repos/{full}/actions/runs?per_page=1", token)
        if not err and run and run.get("workflow_runs"):
            w = run["workflow_runs"][0]
            runs[name] = {"name": w["name"], "status": w["status"], "conclusion": w["conclusion"],
                          "created_at": w["created_at"], "branch": w["head_branch"]}
        print(f"  {name}: {len(workflows[name])} workflow(s), {len(roots[name])} root entries")

    # The sixth file. resume.py reads feed/yt-prod.json for last_commit_at, next_step and blocking; nothing
    # produced it, so the feed chain broke one step before section-parity was asked to compare it. This writes
    # what the API can measure - the project's last commit - and nothing it cannot: next_step and blocking stay
    # absent, and resume.py falls back to its class rule and says so, rather than reading a value we invented.
    os.makedirs(a.out, exist_ok=True)
    commits, cerr2 = call("/repos/%s/commits?per_page=1" % a.yt_repo, token)
    if cerr2 or not isinstance(commits, list) or not commits:
        print(f"  yt-prod: no yt-prod.json written ({cerr2 or 'the API returned no commit'}); resume.py falls back "
              f"to the class rule for that row and the fallback is visible in its step source")
    else:
        c = commits[0]
        yt = {"last_commit_at": (c.get("commit", {}).get("committer") or {}).get("date"),
              "last_commit_sha": c.get("sha"),
              "source": "api:/repos/%s/commits?per_page=1" % a.yt_repo}
        with open(os.path.join(a.out, "yt-prod.json"), "w") as f:
            json.dump(yt, f, indent=1, sort_keys=True)
        print(f"  yt-prod: last commit {yt['last_commit_at']} ({str(yt['last_commit_sha'])[:7]})")

    os.makedirs(a.out, exist_ok=True)
    for fname, obj in (("repos.json", repos), ("workflows.json", workflows), ("roots.json", roots),
                       ("cron.json", cron), ("runs.json", runs)):
        with open(os.path.join(a.out, fname), "w") as f:
            json.dump(obj, f, indent=1, sort_keys=True)
    print(f"wrote {a.out}/ with {len(repos)} repos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
