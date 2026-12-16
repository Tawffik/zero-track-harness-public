#!/usr/bin/env python3
"""repo-sync - is GitHub behind the work, for every repo we touch.

His rule, stated as a hard one on 2026-12-12: GitHub is never behind at all. Any problem, and every
repo, gets updated; nothing sits on a machine. This script is the check that rule needs, because a
promise cannot be verified and a number can.

For each repo in `_shared/REPOS.json` it reports:

  * the local HEAD and the remote HEAD at that branch;
  * how many commits local is ahead, the newest unpushed commit and how many minutes ago it was made;
  * the newest commit time on the remote.

A repo with no local checkout on this box is **unknown**, never clean: this box cannot see a lane's
working copy, and calling that clean is the same lie as not checking. A fetch that fails for want of
a credential is unknown too, with the reason.

It also checks the other half of the rule, which a status column cannot: whether each repo names a
route its work takes - push, routing, or redirect - and whether the fact behind that route is
recorded. A repo with none of the three is a **defect** the check names, because a lane's file for
that repo has nowhere to land and, until this ran, nothing said so.

    python3 scripts/repo-sync.py --repo . --write     # write _shared/REPO-SYNC.json and .md
    python3 scripts/repo-sync.py --repo . --check     # exit 1 when any repo is behind, stale, down or routeless
    python3 scripts/repo-sync.py --repo .             # print only the repos that are behind or unknown

Exit: 0 nothing behind and nothing stale (unknowns may still be listed), 1 a repo is behind, stale, down or
routeless, 2 the manifest cannot be read.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys

MANIFEST = os.path.join("_shared", "REPOS.json")
OUT_JSON = os.path.join("_shared", "REPO-SYNC.json")
OUT_MD = os.path.join("_shared", "REPO-SYNC.md")


def git(path: str, *args, timeout=60) -> tuple:
    try:
        p = subprocess.run(["git", "-C", path] + list(args), capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return 1, "", str(exc)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def inspect(entry: dict, now: dt.datetime) -> dict:
    name = entry.get("full_name") or "?"
    path = entry.get("local_path")
    branch = entry.get("branch") or "main"
    row = {"repo": name, "branch": branch, "local_path": path, "status": "unknown",
           "local_head": None, "remote_head": None, "ahead": None, "behind": None,
           "newest_unpushed": None, "minutes_ahead": None, "remote_newest": None, "why": None}
    if not path or not os.path.isdir(os.path.join(path, ".git")):
        row["why"] = "no local checkout on this box, so nothing here can say whether it is behind"
        return row
    rc, _, err = git(path, "fetch", "-q", "origin", branch)
    if rc != 0:
        row["why"] = "the fetch failed, so the remote head is unknown: %s" % (err.splitlines()[0] if err else "no reason given")
        return row
    rc, local, _ = git(path, "rev-parse", "HEAD")
    rc2, remote, _ = git(path, "rev-parse", "origin/%s" % branch)
    if rc or rc2:
        row["why"] = "the branch %s does not resolve on one side" % branch
        return row
    row["local_head"], row["remote_head"] = local[:9], remote[:9]
    rc, ahead, _ = git(path, "rev-list", "--count", "origin/%s..HEAD" % branch)
    row["ahead"] = int(ahead) if rc == 0 and ahead.isdigit() else None
    # The other direction, which this check did not look at until 2026-12-12 08:24: a checkout can be clean in the
    # rule-6 sense (nothing of ours is unpushed) and still be stale, sitting on commits GitHub has moved past. On
    # 2026-12-12 08:24 this repo's own checkout was 8 commits stale and the tool called it clean. A stale checkout is
    # how a lane reports a file missing that exists, so it is named rather than passed over.
    rc, behind, _ = git(path, "rev-list", "--count", "HEAD..origin/%s" % branch)
    row["behind"] = int(behind) if rc == 0 and behind.isdigit() else None
    rc, rtime, _ = git(path, "log", "-1", "--format=%ct", "origin/%s" % branch)
    if rc == 0 and rtime.isdigit():
        row["remote_newest"] = dt.datetime.fromtimestamp(int(rtime), dt.timezone.utc).astimezone().isoformat(timespec="seconds")
    if row["ahead"]:
        rc, sha, _ = git(path, "log", "-1", "--format=%h", "origin/%s..HEAD" % branch)
        rc2, ct, _ = git(path, "log", "-1", "--format=%ct", "origin/%s..HEAD" % branch)
        row["newest_unpushed"] = sha if rc == 0 else None
        if rc2 == 0 and ct.isdigit():
            row["minutes_ahead"] = int((now.timestamp() - int(ct)) // 60)
        row["status"] = "behind"
    elif row["behind"]:
        row["status"] = "stale"
    else:
        row["status"] = "clean"
    return row


ROUTES = ("push", "routing", "redirect")


def route_defects(entries) -> list:
    """His rule of 2026-12-12, made checkable: every repo a lane's file lands in names its route.

    Three routes, and each has one fact that can be measured:

      * push     - our token can write here, and the row carries the probe that showed it;
      * routing  - a lane sends its files to someone at the end of every run, and the row names who commits them;
      * redirect - the repo is not ours to push to, and the row names the repo that takes the work instead.

    A row with none of the three is the defect this check exists for: a file produced for that repo has nowhere to
    land, and until this check ran nothing said so. A row that claims a route without the fact behind it is the same
    defect wearing a label, so it fails the same way.
    """
    out = []
    for e in entries:
        name = e.get("full_name") or "?"
        route = e.get("route")
        if not route:
            out.append((name, "no push route and no routing contract: a file for this repo has nowhere to land"))
        elif route not in ROUTES:
            out.append((name, "route %r is not one of %s" % (route, ", ".join(ROUTES))))
        elif route == "push" and not e.get("route_probe"):
            out.append((name, "a push route with no probe: nothing shows our token can write here"))
        elif route == "routing" and not e.get("route_owner"):
            out.append((name, "a routing contract with no one named to commit the files"))
        elif route == "redirect" and not e.get("route_target"):
            out.append((name, "a redirect with no repo named to take the work"))
    return out


def check_endpoint(ep: dict, timeout: float = 20.0) -> dict:
    """One outside read of a deployed endpoint: status and seconds. The checker that watches the room."""
    import time
    import urllib.error
    import urllib.request
    row = {"name": ep.get("name"), "url": ep.get("url"), "expect": ep.get("expect", 200),
           "expect_body": ep.get("expect_body"), "status": None, "final_url": None, "redirected": None,
           "seconds": None, "ok": None, "why": None}
    t0 = time.time()
    try:
        req = urllib.request.Request(row["url"], headers={"User-Agent": "repo-sync/1"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            row["status"] = resp.status
            row["final_url"] = resp.geturl()
            row["redirected"] = resp.geturl().rstrip("/") != row["url"].rstrip("/")
            body = resp.read(512).decode("utf-8", "replace")
            if row["expect_body"] and row["expect_body"] not in body:
                row["why"] = "the body does not carry %r, so this is not the route that was asked for" % row["expect_body"]
    except urllib.error.HTTPError as exc:
        row["status"] = exc.code
    except Exception as exc:  # a hang, a reset, a DNS failure: all of them are the same answer here
        row["why"] = type(exc).__name__ + ": " + str(exc)[:120]
    row["seconds"] = round(time.time() - t0, 2)
    row["ok"] = (row["status"] == row["expect"] if row["status"] is not None else False) and not row["redirected"] and not row["why"]
    if row["redirected"] and not row["why"]:
        row["why"] = "redirected to %s, so the route asked for is not the one that answered" % row["final_url"]
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="is GitHub behind the work, for every repo we touch")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    man = args.manifest or os.path.join(args.repo, MANIFEST)
    try:
        doc = json.load(open(man, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print("repo-sync: cannot read %s: %s" % (man, exc))
        return 2
    now = dt.datetime.now().astimezone()
    rows = [inspect(e, now) for e in doc.get("repos") or []]
    eps = [check_endpoint(e) for e in doc.get("endpoints") or []]
    behind = [r for r in rows if r["status"] == "behind"]
    unknown = [r for r in rows if r["status"] == "unknown"]
    clean = [r for r in rows if r["status"] == "clean"]
    stale = [r for r in rows if r["status"] == "stale"]
    defects = route_defects(doc.get("repos") or [])
    out = {"what": doc.get("what"), "generated_at": now.replace(microsecond=0).isoformat(),
           "endpoints": eps,
           "counts": {"repos": len(rows), "clean": len(clean), "behind": len(behind), "stale": len(stale),
                      "unknown": len(unknown), "route_defects": len(defects)},
           "route_defects": [{"repo": n, "why": w} for n, w in defects],
           "repos": rows}
    if args.write:
        with open(os.path.join(args.repo, OUT_JSON), "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        lines = ["# Repo sync - is GitHub behind the work", "",
                 "**What this is.** His rule of 2026-12-12: GitHub is never behind at all, and nothing sits on a machine. "
                 "One row per repo, generated by `scripts/repo-sync.py` from `_shared/REPOS.json`; a repo with no "
                 "checkout on the box that ran it is **unknown**, never clean.", "",
                 "**Read at** %s · %d repos · %d clean · %d behind · %d stale · %d unknown · %d with no route" %
                 (out["generated_at"], len(rows), len(clean), len(behind), len(stale), len(unknown), len(defects)), "",
                 "| Repo | Branch | Status | Local HEAD | Remote HEAD | Ahead | Behind | Newest unpushed | Minutes ahead | Remote newest commit |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in rows:
            lines.append("| %s | %s | **%s** | %s | %s | %s | %s | %s | %s | %s |" % (
                r["repo"], r["branch"], r["status"], r["local_head"] or "-", r["remote_head"] or "-",
                "-" if r["ahead"] is None else r["ahead"], "-" if r["behind"] is None else r["behind"],
                r["newest_unpushed"] or "-",
                "-" if r["minutes_ahead"] is None else r["minutes_ahead"], r["remote_newest"] or "-"))
        lines.append("")
        for r in rows:
            if r["why"]:
                lines.append("- **%s** is unknown: %s" % (r["repo"], r["why"]))
        for r in stale:
            lines.append("- **%s** is stale: the checkout is on %s and GitHub is on %s, %d commit(s) further on"
                         % (r["repo"], r["local_head"], r["remote_head"], r["behind"]))
        for name, why in defects:
            lines.append("- **DEFECT %s**: %s" % (name, why))
        with open(os.path.join(args.repo, OUT_MD), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        print("repo-sync: wrote %s and %s - %d repos, %d clean, %d behind, %d stale, %d unknown, %d with no route"
              % (OUT_JSON, OUT_MD, len(rows), len(clean), len(behind), len(stale), len(unknown), len(defects)))
    for e in eps:
        print("%-8s %s: %s in %ss%s" % ("OK" if e["ok"] else "DOWN", e["name"],
                                        e["status"] if e["status"] is not None else "-", e["seconds"],
                                        "" if e["ok"] else " (%s)" % (e["why"] or "status != %s" % e["expect"])))
    for r in behind:
        print("BEHIND  %s %s: local %s, remote %s, %d commit(s) ahead, newest %s %d minutes old"
              % (r["repo"], r["branch"], r["local_head"], r["remote_head"], r["ahead"],
                 r["newest_unpushed"], r["minutes_ahead"]))
    for r in stale:
        print("STALE   %s %s: local %s, remote %s, %d commit(s) behind - a lane on this checkout reports against old code"
              % (r["repo"], r["branch"], r["local_head"], r["remote_head"], r["behind"]))
    for r in unknown:
        print("UNKNOWN %s: %s" % (r["repo"], r["why"]))
    for name, why in defects:
        print("DEFECT  %s: %s" % (name, why))
    down = [e for e in eps if not e["ok"]]
    if args.check:
        for e in down:
            print("ALERT   %s answered %s in %ss, expected %s%s" % (
                e["name"], e["status"] if e["status"] is not None else "nothing", e["seconds"], e["expect"],
                (" (%s)" % e["why"]) if e["why"] else ""))
        # A stale checkout is not clean either: it is how a lane reports a file missing that GitHub has, so --check
        # fails on it the same way it fails on unpushed work (2026-12-12 08:24).
        return 1 if (behind or stale or down or defects) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
