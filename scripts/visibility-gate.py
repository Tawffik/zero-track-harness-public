#!/usr/bin/env python3
"""
Visibility gate: refuse to make a repository public while its history carries a credential shape.

Why this exists, in one paragraph. On 2026-12-10 the estate learned that `Tawffik/bounty-targets` had been public from
2026-12-08T22:03Z to 2026-12-09T05:57:25Z - seven hours and fifty-four minutes - and that a redaction manifest written
the same morning had denied the window, dismissed the manifest line that recorded it as a misread, and concluded that
nothing had been disclosed. The repository carried Google API key shapes in twenty-one files at the tip that pass ran on.
The estate also has a standing wish to make its repositories public again. Those two facts together are the whole
argument for this file: a visibility change is the one action that republishes every credential the history still
carries, and it is a single API call that anyone can make by accident. So it is refused, not noted.

The rule, as a check rather than a warning:

  - `secret_scan.py --history` must exit 0. A non-zero exit means a credential shape sits in the commit record on a
    tracked path, and a public repository publishes its commit record.
  - An exit of 2 is a refusal too. That is the scanner saying it could not read the history (a shallow checkout), and a
    scan that cannot answer the question has not answered it.
  - The count of adjudicated occurrences in `scripts/secret_scan_history_allow.txt` prints on every run, because it has
    to reach zero. A flip that goes ahead with a non-zero count must say so on the command line with
    `--accept-adjudicated`, so the decision is visible in the record rather than implied by a file that already existed.

Nothing here flips anything on its own. Without `--apply` it prints what it would do and stops; with `--apply` and a
clean scan it makes one `PATCH` and reads the answer back. `--to private` is never blocked - making a repository less
visible is the safe direction, and a gate that refuses safety is a gate somebody turns off.

Usage:
  python3 scripts/visibility-gate.py --repo . --slug Tawffik/bounty-targets --to public [--accept-adjudicated] [--apply]

Exit codes: 0 allowed (or already in the requested state), 2 refused, 3 not measurable.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"


def history_scan(repo: str) -> tuple[int, str]:
    """Run the scanner's history mode. Its exit code is the verdict; its output is the evidence."""
    script = os.path.join(repo, "scripts", "secret_scan.py")
    if not os.path.isfile(script):
        return 2, f"no scanner at {script}, so the history question was not asked"
    proc = subprocess.run([sys.executable, script, "--repo", repo, "--history"],
                          capture_output=True, text=True, timeout=1800)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def adjudicated_count(output: str) -> int:
    """The count the scanner prints, from the sentence that states it.

    The line reads `history: 3918 commit(s) reachable from HEAD, 1868057 added line(s), 104 hit(s), 68 covered by
    scripts/secret_scan_allow.txt, 36 adjudicated in scripts/secret_scan_history_allow.txt`, and a second line repeats it
    as history debt. Anchoring on "adjudicated in" is what makes the number the number: an earlier version joined every
    digit it found before the word "hit" and read a commit count as the debt.
    """
    m = re.search(r"(\d+)\s+adjudicated in\s+\S*secret_scan_history_allow\.txt", output)
    if m:
        return int(m.group(1))
    m = re.search(r"history debt[^:]*:\s*(\d+)\s+credential shape", output)
    if m:
        return int(m.group(1))
    return 0


def token(repo: str) -> str | None:
    """The estate credential, from a checkout's own credential helper - never from a file this script wrote.

    Tried in the scanned checkout first, then in the working directory, because `--repo` may point at a throwaway tree
    standing in for the real one and the helper lives in the estate checkout's config.
    """
    for args in (["git", "-C", repo, "credential", "fill"], ["git", "credential", "fill"]):
        proc = subprocess.run(args, capture_output=True, text=True,
                              input="protocol=https\nhost=github.com\n\n")
        for line in proc.stdout.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1]
    return None


def visibility(slug: str, tok: str) -> tuple[str | None, str]:
    req = urllib.request.Request(f"{API}/repos/{slug}", headers={
        "Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = json.load(r)
        return ("private" if body.get("private") else "public"), ""
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code} reading {slug}"


def patch_visibility(slug: str, tok: str, private: bool) -> tuple[bool, str]:
    data = json.dumps({"private": private}).encode()
    req = urllib.request.Request(f"{API}/repos/{slug}", data=data, method="PATCH", headers={
        "Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json",
        "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = json.load(r)
        return True, "private" if body.get("private") else "public"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--repo", default=".", help="the checkout whose history is scanned")
    ap.add_argument("--slug", required=True, help="owner/name, the repository the PATCH would address")
    ap.add_argument("--to", required=True, choices=["public", "private"])
    ap.add_argument("--accept-adjudicated", action="store_true",
                    help="go ahead with a non-zero adjudicated history count; the reason belongs in the run's record")
    ap.add_argument("--apply", action="store_true", help="make the PATCH; without it the gate only decides")
    args = ap.parse_args(argv)

    repo = os.path.abspath(args.repo)
    tok = token(repo)
    if not tok:
        print("visibility-gate  NOT MEASURABLE  no credential from the checkout's helper, so the current state and the "
              "history both go unread")
        return 3

    current, err = visibility(args.slug, tok)
    if current is None:
        print(f"visibility-gate  NOT MEASURABLE  {err}")
        return 3

    if args.to == "private":
        print(f"visibility-gate  ALLOWED  {args.slug} is {current}, and private is the safe direction - no scan stands "
              "between a repository and being made less visible")
        if current == "private":
            print(f"visibility-gate  {args.slug} is already private; nothing to do")
            return 0
        if not args.apply:
            print("visibility-gate  dry run: pass --apply to make the PATCH")
            return 0
        ok, note = patch_visibility(args.slug, tok, True)
        print(f"visibility-gate  {'PATCHED' if ok else 'PATCH FAILED'}  {note}")
        return 0 if ok else 2

    if current == "public":
        print(f"visibility-gate  {args.slug} is already public; nothing to do")
        return 0

    code, output = history_scan(repo)
    count = adjudicated_count(output)
    tail = "\n".join(output.splitlines()[-6:])
    if code != 0:
        verdict = "REFUSED" if code == 1 else "NOT MEASURABLE"
        print(f"visibility-gate  {verdict}  {args.slug} stays private: secret_scan --history exited {code}, and a "
              "public repository publishes its commit record, not only its tip. Scrub the history first - a rewrite "
              "planned as its own operation with every lane told, not folded into a run.")
        print(tail)
        return 2 if code == 1 else 3

    if count and not args.accept_adjudicated:
        print(f"visibility-gate  REFUSED  {args.slug} stays private: {count} adjudicated credential occurrence(s) remain "
              "in the history. Each is dated in scripts/secret_scan_history_allow.txt with a reason, and the count has "
              "to reach zero; pass --accept-adjudicated to overrule that with the decision written where the run's "
              "record can read it.")
        print(tail)
        return 2

    print(f"visibility-gate  ALLOWED  {args.slug} history scan is clean (exit 0, {count} adjudicated occurrence(s))")
    if not args.apply:
        print(f"visibility-gate  dry run: pass --apply to PATCH {args.slug} to public")
        return 0
    ok, note = patch_visibility(args.slug, tok, False)
    if not ok:
        print(f"visibility-gate  PATCH FAILED  {note}")
        return 2
    after, err = visibility(args.slug, tok)
    print(f"visibility-gate  PATCHED  read back: {after}{(' (' + err + ')') if err else ''}")
    return 0 if after == "public" else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
