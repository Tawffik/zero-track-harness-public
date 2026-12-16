#!/usr/bin/env python3
"""Build a branch-cleanup list that can prove what it is about.

The list this replaces carried no tip sha for 242 of its 304 rows, because it was
built from a surface that only reported shas for public repositories. A row without
a sha cannot show, a week later, whether the branch it names has moved since. That
is the same defect as a check that cannot fail, so this builder treats a missing
sha as a hard error: it exits non-zero and writes nothing rather than emit a list
that looks complete.

Every row it writes carries:
  tip_sha      the sha of the branch tip as read from the API at build time
  base         the branch the ancestry test is against (the repo's default branch)
  ahead_by     commits on the branch that are not on base
  proof        "ancestor" when ahead_by is 0 and the compare says behind/identical
  open_pr      "yes" when the branch is the head of an open pull request

A branch with open_pr=yes is never a deletion candidate. That check is not an
option: an earlier pass of this cleanup added it by hand and it was the only thing
that stopped a live pull request's head from being deleted.

Usage:
  GH_TOKEN=... python3 scripts/branch-cleanup-plan.py --owner Tawffik --out /tmp/plan.csv
  python3 scripts/branch-cleanup-plan.py --owner Tawffik --repo BugBountyCI --out /tmp/one.csv

Token: --token-env names the environment variable (default GH_TOKEN). If it is not
set, the token is read from `git credential fill`, so it never appears in argv.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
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


class Api:
    def __init__(self, token):
        self.token = token
        self.calls = 0

    def get(self, path, allow_404=False):
        url = path if path.startswith("http") else API + path
        req = urllib.request.Request(url, headers={
            "Authorization": "token " + self.token,
            "Accept": "application/vnd.github+json",
            "User-Agent": "branch-cleanup-plan",
        })
        self.calls += 1
        try:
            with urllib.request.urlopen(req) as r:
                return json.load(r), r.headers.get("Link", "")
        except urllib.error.HTTPError as e:
            if e.code == 404 and allow_404:
                return None, ""
            raise SystemExit("API %s failed: %s %s" % (url, e.code, e.read()[:200]))

    def paged(self, path):
        items, url = [], path
        while url:
            body, link = self.get(url)
            items.extend(body)
            url = ""
            for part in link.split(","):
                if 'rel="next"' in part:
                    url = part.split(";")[0].strip().strip("<>")
        return items


def repos_of(api, owner, only):
    if only:
        return only
    return [r["name"] for r in api.paged("/users/%s/repos?per_page=100&type=owner" % owner)
            if not r["fork"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", required=True)
    ap.add_argument("--repo", action="append", default=[], help="limit to these repos")
    ap.add_argument("--base", default="", help="base branch; default is each repo's default branch")
    ap.add_argument("--out", required=True)
    ap.add_argument("--token-env", default="GH_TOKEN")
    args = ap.parse_args()

    token = os.environ.get(args.token_env) or token_from_git()
    if not token:
        raise SystemExit("no token: set %s or configure a git credential helper" % args.token_env)
    api = Api(token)

    rows = []
    for repo in repos_of(api, args.owner, args.repo):
        meta, _ = api.get("/repos/%s/%s" % (args.owner, repo), allow_404=True)
        if meta is None:
            print("skip %s: not visible to this token" % repo, file=sys.stderr)
            continue
        if meta.get("archived"):
            print("skip %s: archived" % repo, file=sys.stderr)
            continue
        base = args.base or meta["default_branch"]
        open_heads = set()
        for pr in api.paged("/repos/%s/%s/pulls?state=open&per_page=100" % (args.owner, repo)):
            open_heads.add(pr["head"]["ref"])
        for br in api.paged("/repos/%s/%s/branches?per_page=100" % (args.owner, repo)):
            name = br["name"]
            if name == base:
                continue
            tip = (br.get("commit") or {}).get("sha") or ""
            if not tip:
                raise SystemExit("refusing to write a row without a tip sha: %s %s" % (repo, name))
            cmp, _ = api.get("/repos/%s/%s/compare/%s...%s" % (args.owner, repo, base, name),
                             allow_404=True)
            if cmp is None:
                ahead, status = "", "compare_failed"
            else:
                ahead = str(cmp.get("ahead_by", ""))
                status = cmp.get("status", "")
            ancestor = ahead == "0" and status in ("behind", "identical")
            rows.append({
                "repo": repo, "visibility": "private" if meta.get("private") else "public",
                "branch": name, "base": base, "tip_sha": tip, "ahead_by": ahead,
                "proof": "ancestor" if ancestor else "not-ancestor",
                "open_pr": "yes" if name in open_heads else "no",
                "decision": "DELETE" if (ancestor and name not in open_heads) else "KEEP",
            })

    for row in rows:
        if not row["tip_sha"]:
            raise SystemExit("refusing to write a row without a tip sha: %s %s"
                             % (row["repo"], row["branch"]))

    fields = ["repo", "visibility", "branch", "base", "tip_sha", "ahead_by", "proof",
              "open_pr", "decision"]
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    delete = sum(1 for r in rows if r["decision"] == "DELETE")
    openpr = sum(1 for r in rows if r["open_pr"] == "yes")
    print("%s: %d rows, %d DELETE, %d KEEP, %d kept because they are an open PR head, %d API calls"
          % (args.out, len(rows), delete, len(rows) - delete, openpr, api.calls))


if __name__ == "__main__":
    main()
