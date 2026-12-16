#!/usr/bin/env python3
"""zt_cve - the CVE link: GitHub Security Advisories into the estate's ledger.

The CVE link in `_shared/BUILD.md` section 1 has been "missing: no holder, no feed, nothing
refreshed" since the estate started. This is the feed. It reads the public GitHub Advisory
database over REST through the box's credential helper, and writes
`_shared/CVE-LEDGER.md`.

What it deliberately does not do: it does not decide whether an advisory matters, and it
does not touch a target. It records what a CNA published, with the date it was read, so a
lane can look. An advisory in this ledger is not a finding, a candidate or a queue row.

Exit codes: 0 ledger written, 2 the API answered nothing usable (loud, because a feed that
silently writes an empty ledger looks exactly like a quiet week).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

API = "https://api.github.com/advisories"
UA = "bounty-targets-cve-link/1.0 (public advisory read; authenticated)"
# The credential routes this box can use, in the order they are tried. The same tuple and the same wiring as
# `scripts/knowledge-sync-check.py`: the helper is named explicitly instead of being hoped for in the
# environment, because a subprocess does not inherit what the shell had. Until 2026-12-09 this link called
# the API anonymously, and six harness runs at two calls each spent the 60-an-hour shared budget until the
# API answered 403 with `x-ratelimit-remaining: 0` - a gate reddened by nothing but how often it ran.
CRED_HELPERS = ("/home/sandbox/ghcred.sh", "/tmp/askpass.sh")
ROUTE_ENV = "CVE_CRED_HELPER"
RATE_HEADERS = ("x-ratelimit-limit", "x-ratelimit-remaining")
SEVERITIES = ("critical", "high")
PER_PAGE = 30

HEAD = """# CVE-LEDGER

Written by `scripts/zt_cve.py` on every loop run. Never hand-edited: the next run rewrites it.

Source: the public GitHub Advisory database over REST (`api.github.com/advisories`), read with the
box's credential helper so the call spends the account's budget rather than the 60-an-hour anonymous one
the whole estate shares. Read at the timestamp below. The ledger is a record of what a CNA
published, nothing more: an advisory here is not a finding, not a candidate and not a queue row,
and nothing in this file authorises work on any target.

"""


def cred_route():
    """The credential helper this run will use, named rather than assumed. None when the box has none."""
    wanted = os.environ.get(ROUTE_ENV, "").strip()
    if wanted:
        return wanted
    for path in CRED_HELPERS:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def cred_from_helper(path):
    """Ask the helper the way git does: `<helper> get`, with the request on stdin, and read the answer back.

    Returns ((username, password), None) or (None, why). The value is never printed, logged or written.
    """
    try:
        p = subprocess.run([path, "get"], input="protocol=https\nhost=github.com\n\n",
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, "the helper %s could not be run (%s)" % (path, type(exc).__name__)
    if p.returncode != 0:
        return None, "the helper %s exited %d (%s)" % (path, p.returncode, (p.stderr or "").strip()[:200])
    fields = {}
    for line in (p.stdout or "").splitlines():
        key, _, value = line.partition("=")
        if key.strip():
            fields[key.strip()] = value.strip()
    if not fields.get("password"):
        return None, "the helper %s printed no password= line" % path
    return (fields.get("username") or "x-access-token", fields["password"]), None


GIT_REMOTE = "https://github.com/Tawffik/bounty-targets.git"


def prove_route(path):
    """The helper has to authenticate, not merely print a password= line.

    Until 2026-12-10 this link accepted any helper whose output parsed as `username=` and `password=`: the rebuilt
    helper printed those two lines for every caller, so git took "username=x-access-token" as the answer to its
    password prompt and refused every push, while this link passed and the chain read 10 of 10. A check on the shape
    of the artifact is not a check on the thing. So the route is proved by an authenticated read of the remote, with
    the helper wired the way git wires it, and a route that cannot authenticate is named as a credential this box
    does not hold rather than passed.

    Returns None when the remote answered, or the sentence saying what the route did instead.
    """
    try:
        p = subprocess.run(["git", "-c", "credential.helper=", "-c", "credential.helper=" + path,
                            "ls-remote", GIT_REMOTE, "HEAD"],
                           capture_output=True, text=True, timeout=90,
                           env=dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="",
                                    GIT_CONFIG_NOSYSTEM="1"))
    except (OSError, subprocess.SubprocessError) as exc:
        return "the helper %s could not be proved against %s (%s)" % (path, GIT_REMOTE, type(exc).__name__)
    if p.returncode != 0:
        tail = ((p.stderr or "") + (p.stdout or "")).strip().splitlines()
        return "the helper %s did not authenticate to %s (%s)" % (
            path, GIT_REMOTE, (tail[-1] if tail else "exit %d" % p.returncode)[:200])
    if not (p.stdout or "").strip():
        return "the helper %s authenticated to %s but the read returned no ref" % (path, GIT_REMOTE)
    return None


def get(severity, auth):
    """One advisory read, and the status and rate-limit headers it came back with."""
    url = "%s?per_page=%d&severity=%s&direction=desc" % (API, PER_PAGE, severity)
    headers = {"Accept": "application/vnd.github+json", "User-Agent": UA}
    basic = base64.b64encode(("%s:%s" % auth).encode()).decode()
    headers["Authorization"] = "Basic " + basic
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        seen = {k: r.headers.get(k) for k in RATE_HEADERS}
        return json.loads(r.read().decode("utf-8")), r.status, seen


def cell(text, limit=110):
    text = (text or "").replace("|", "/").replace("\n", " ").strip()
    return text[:limit] + ("..." if len(text) > limit else "")


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_cve")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", "local"))
    a = ap.parse_args(argv)

    os.chdir(a.repo)

    # The route is settled before the first request. Without a helper this link stops here rather than
    # falling back to the anonymous budget: an unauthenticated retry spends a budget every other run shares
    # and turns a credential problem into a rate-limit red somewhere else, hours later.
    route = cred_route()
    if route is None:
        print("::blocked::credential absent: no credential helper on this box (%s, or %s); refusing to call the "
              "advisory API anonymously, because that budget is 60 requests an hour shared by every run"
              % (CRED_HELPERS[0], ROUTE_ENV))
        return 4

    # Settled is not proved. The route has to authenticate against the remote before any advisory read spends it.
    why = prove_route(route)
    if why:
        print("::blocked::credential absent: %s" % why)
        return 4
    auth, why = cred_from_helper(route)
    if auth is None:
        print("::blocked::credential absent: the credential route %s gave no token (%s); refusing to fall back "
              "to the anonymous budget" % (route, why))
        return 4
    print("cve: credential route %s (authenticated)" % route)

    read_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rows, failed, attempts, external = [], [], 0, []
    for sev in SEVERITIES:
        try:
            attempts += 1
            got, status, seen = get(sev, auth)
            print("cve: %s: HTTP %d, %s" % (sev, status, ", ".join("%s %s" % (k, seen.get(k)) for k in RATE_HEADERS)))
            for adv in got:
                rows.append(adv)
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, TimeoutError) as exc:
            detail = type(exc).__name__
            if isinstance(exc, urllib.error.HTTPError):
                detail = "HTTP %d (%s)" % (exc.code, exc.headers.get("x-ratelimit-remaining"))
                # A status the API returns about the caller rather than about advisories: a rate limit, a
                # blocked route, a server-side fault. None of them is a CVE failure and none of them is a pass.
                if exc.code in (403, 429) or exc.code >= 500:
                    external.append(detail)
            elif isinstance(exc, (urllib.error.URLError, TimeoutError)):
                external.append(detail)
            failed.append("%s: %s" % (sev, detail))

    if not rows:
        if external and len(external) == attempts:
            # The API did not answer. That is not a CVE failure and it is not a pass: it is a measurement that
            # did not happen, said out loud with the status and the attempt count, and it does not block a push
            # on its own. What it must never become is silence.
            print("::notice::not measured, external: the advisory API did not answer (%s), %d attempt(s)"
                  % ("; ".join(failed) or "no error reported", attempts))
            return 3
        print("::error::the advisory API returned nothing usable (%s)" % ("; ".join(failed) or "no error reported"))
        return 2

    seen, uniq = set(), []
    for adv in rows:
        key = adv.get("ghsa_id") or adv.get("cve_id") or ""
        if key and key not in seen:
            seen.add(key)
            uniq.append(adv)
    uniq.sort(key=lambda x: (x.get("published_at") or ""), reverse=True)

    body = [HEAD, "Read at %s by run %s. %d advisories: %d critical, %d high.\n" % (
        read_at, a.run_id, len(uniq),
        sum(1 for x in uniq if x.get("severity") == "critical"),
        sum(1 for x in uniq if x.get("severity") == "high")),
        "| published | severity | ghsa | cve | summary |",
        "| --- | --- | --- | --- | --- |"]
    for adv in uniq:
        body.append("| %s | %s | %s | %s | %s |" % (
            (adv.get("published_at") or "")[:10],
            adv.get("severity") or "",
            adv.get("ghsa_id") or "",
            adv.get("cve_id") or "",
            cell(adv.get("summary"))))
    text = "\n".join(body) + "\n"
    with open(os.path.join("_shared", "CVE-LEDGER.md"), "w", encoding="utf-8") as f:
        f.write(text)

    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print("cve: %d advisories written to _shared/CVE-LEDGER.md sha256:%s" % (len(uniq), digest[:16]))
    if failed:
        print("cve: sources that failed: %s" % "; ".join(failed))
    print("cve-ledger-sha256=%s" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
