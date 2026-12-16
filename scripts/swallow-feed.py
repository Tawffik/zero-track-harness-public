#!/usr/bin/env python3
"""swallow-feed - refresh the workflow snapshot swallow.py counts, so the gate reads a file and not the network.

    GITHUB_TOKEN=... python3 scripts/swallow-feed.py --write     # rewrites _shared/workflow-src.json
    GITHUB_TOKEN=... python3 scripts/swallow-feed.py --check     # exits 1 when the snapshot is older than --days

The snapshot is committed because a gate that needs the network is a gate that goes red when the network does. This
is the writer; the gate is `scripts/swallow.py --feed _shared --fail-on-guarded`.
"""
import argparse, json, os, sys, urllib.request, datetime

REPOS = ["BugBountyCI", "bounty-targets", "My-app-", "security-research-agent", "VulnRadar",
         "exposure-intelligence", "predeploy-security-checks"]
OUT = os.path.join("_shared", "workflow-src.json")


def get(url, tok, raw=False):
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + tok,
        "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
        "User-Agent": "swallow-feed"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if a.check:
        if not os.path.isfile(OUT):
            print("swallow-feed: no snapshot at %s" % OUT)
            return 1
        age = (datetime.datetime.now() - datetime.datetime.fromtimestamp(os.path.getmtime(OUT))).days
        print("swallow-feed: snapshot is %d day(s) old, bar %d" % (age, a.days))
        return 0 if age <= a.days else 1
    if not tok:
        print("swallow-feed: no GITHUB_TOKEN, so the snapshot cannot be refreshed")
        return 3
    src = {}
    for repo in REPOS:
        try:
            listing = json.loads(get("https://api.github.com/repos/Tawffik/%s/contents/.github/workflows" % repo, tok))
        except Exception as e:
            print("swallow-feed: cannot list %s (%s)" % (repo, e))
            return 3
        for f in listing:
            if not f["name"].endswith((".yml", ".yaml")):
                continue
            src["%s/%s" % (repo, f["name"])] = get(f["url"], tok, raw=True).decode("utf-8", "replace")
    if not a.write:
        print("swallow-feed: %d file(s) read; pass --write to replace %s" % (len(src), OUT))
        return 0
    json.dump(src, open(OUT, "w"), indent=0)
    print("swallow-feed: wrote %s with %d workflow file(s)" % (OUT, len(src)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
