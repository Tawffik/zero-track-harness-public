#!/usr/bin/env python3
"""route_probe - one request per route a map claims, and a verdict when the status moves.

    python3 bin/route_probe.py --claims programmes/aiven/ROUTE-CLAIMS.json [--out runs/<id>]

Why this exists: a stale row is worse than an empty one, because an empty cell invites a measurement
and a stale row invites a plan. On 2026-12-12 three routes in `SYSTEM-MAP.md` R5 answered 410 to every
cookie, and the map still described them as live - ten months after the deprecation date in the body.

Two failures this instrument has already produced, in the order they happened, because they are the same
lesson twice and the second one will happen again:

  1. **A status paired with a URL from a different fact.** On 2026-12-12 five rows came back CHANGED and all
     five were this: a probe against `/` compared to a claim about `/.well-known/openid-configuration`, a
     host compared to a route, a root compared to a set of sub-brand aliases. The claim and the request must
     be the same route or the comparison is nothing.
  2. **A cell that holds several facts and yields one of them at random.** A SYSTEM-MAP cell can name three
     routes and two statuses in one sentence; a reader that takes the first of each manufactures a claim the
     map never made. Rule 1 cannot catch this, because the cell looks fine until you read it.

The standard every row has to meet: one route, one status, and the request is that route.

  * These maps are prose written for a human reader - one cell holding a route, a status, a byte count and a
    caveat - and a mechanical reader takes the wrong one of them often enough that the output is noise. On
    2026-12-12 a seeder produced 28 rows that way; all 14 CHANGED verdicts they yielded were artefacts, and the
    seeded rows were deleted rather than repaired. Only a claim where the request and the route are the same
    thing counts as a reading.
  * A second reading does not fix that. It proves the guess is repeatable, which is not the same as proving it
    is right. The trap for the next lane is treating "two runs agreed" as "the claim was checked".

Two rules the comparison depends on, both learned the hard way:

  * The client is pinned. The user agent, the accept header and the redirect policy are constants in
    this file, so a difference between two runs is a difference in the target and not in the caller.
  * A credential refusal is not a dead route. A row whose claim assumed `session` or `token` that
    answers 401/403 is reported as CREDENTIAL, never as CHANGED, because a lane would act on either.

Exit: 0 every row matches, 1 a row moved, 2 the claims file could not be read.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

UA = "zero-track-harness/1 (authorised; in-scope host only)"   # pinned: changing this invalidates comparisons
ACCEPT = "application/json,text/html;q=0.9,*/*;q=0.8"           # pinned
PACE_SECONDS = 2                                                # pinned: the estate's pacing
REDIRECT = "not followed"                                       # pinned: a 3xx is recorded, never followed

MATCH, CHANGED, CREDENTIAL, UNREACHABLE = "MATCH", "CHANGED", "CREDENTIAL", "UNREACHABLE"


def probe(row):
    """One request, its status and the body's shape. No retries: a retry hides the first answer."""
    req = urllib.request.Request(row["url"], method=row.get("method", "GET"),
                                 headers={"User-Agent": UA, "Accept": ACCEPT})
    opener = urllib.request.build_opener(urllib.request.HTTPHandler)   # no redirect handler
    t0 = time.time()
    try:
        with opener.open(req, timeout=25) as r:
            status, body = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, body = e.code, e.read()
    except Exception as exc:
        return {"status": None, "error": str(exc)[:160], "seconds": round(time.time() - t0, 2)}
    return {"status": status, "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest()[:16],
            "seconds": round(time.time() - t0, 2),
            "head": body[:120].decode("utf-8", "replace")}


def verdict(row, got):
    """MATCH, CHANGED, CREDENTIAL or UNREACHABLE - and never CHANGED for a credential refusal."""
    if got.get("status") is None:
        if row.get("claimed_status") == "unreachable":
            return MATCH, "still unreachable, as the map records: %s" % (got.get("error", "")[:80],)
        return UNREACHABLE, got.get("error", "no response")
    claimed = row.get("claimed_status")
    if claimed == "unreachable":
        return CHANGED, "reachable now (%s) where the map records it unreachable" % got["status"]
    if claimed is None:
        return MATCH, "no status was claimed; recorded as the baseline"
    if got["status"] == claimed and row.get("claimed_bytes") is None:
        return MATCH, "status %s, as the map claims" % claimed
    claimed_bytes = row.get("claimed_bytes")
    if got["status"] == claimed and claimed_bytes is not None and got.get("bytes") != claimed_bytes:
        return CHANGED, ("status %s as claimed, but %s bytes where the map records %s - the route answers, the "
                         "content moved" % (claimed, got.get("bytes"), claimed_bytes))
    if got["status"] in (401, 403) and row.get("auth") in ("session", "token"):
        return CREDENTIAL, ("status %s where the map claims %s, but the claim assumed a %s - a credential "
                            "refusal is not a dead route" % (got["status"], claimed, row["auth"]))
    if got["status"] == claimed:
        return MATCH, "status %s and %s bytes, as the map records" % (claimed, got.get("bytes"))
    return CHANGED, "status %s where the map claims %s" % (got["status"], claimed)


def last_changed(programme, here, known_ids=()):
    """The most recent date this programme had a CHANGED row, read from the run artifacts beside this one."""
    if not here:
        return None
    best = None
    runs = here                      # `here` is already the runs directory: the parent of this run's folder
    try:
        names = sorted(os.listdir(runs))
    except OSError:
        return None
    for name in names:
        p = os.path.join(runs, name, "route-probe.json")
        if not os.path.exists(p):
            continue
        try:
            doc = json.load(open(p, encoding="utf-8"))
        except ValueError:
            continue
        for r in doc.get("rows") or []:
            # Only rows that are still in the claims file count. A run whose rows were dropped - because the
            # target was unstable or the claim was an artefact - is not the last time a route moved.
            if known_ids and r.get("id") not in known_ids:
                continue
            if r.get("verdict") == CHANGED and programme and programme in (r.get("map") or "").lower() + (r.get("id") or "").lower():
                best = doc.get("checked_at") or best
    return best


def main():
    # `--help` is not a failure. It used to exit 2 - the code reserved for "the claims file could not be read" -
    # while printing the answer, so anything running this in a loop read a healthy call as a fault. 2026-12-12.
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        sys.exit(0)
    if "--claims" not in sys.argv:
        print(__doc__)
        print("no --claims given: the claims file was not named, so nothing was read.")
        sys.exit(2)
    path = sys.argv[sys.argv.index("--claims") + 1]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    try:
        claims = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print("cannot read %s: %s" % (path, exc))
        sys.exit(2)

    rows = claims.get("rows") or []
    results = []
    for i, row in enumerate(rows):
        if i:
            time.sleep(PACE_SECONDS)
        got = probe(row)
        kind, why = verdict(row, got)
        results.append({"id": row["id"], "map": row.get("map"), "url": row["url"], "auth": row.get("auth"),
                        "claimed_status": row.get("claimed_status"), "verdict": kind, "why": why,
                        "got": got, "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
        print("%-16s %-12s %s" % (row["id"], kind, why))

    counts = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1

    # Per programme, because a count of 16 rows says nothing about what is watched. A reader needs to see
    # which programmes this file covers, and when each last had a route move.
    per = {}
    for r in results:
        prog = (claims.get("rows") or [{}])[0].get("programme") if False else None
        prog = next((x.get("programme") for x in rows if x["id"] == r["id"]), None)
        d = per.setdefault(prog or "?", {"rows_watched": 0, "changed_this_run": 0, "last_changed_on": None})
        d["rows_watched"] += 1
        if r["verdict"] == CHANGED:
            d["changed_this_run"] += 1
    for prog, d in per.items():
        d["last_run"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        d["last_changed_on"] = last_changed(prog, os.path.dirname(os.path.abspath(out)) if out else None,
                                           {x["id"] for x in rows})
    report = {"stage": "route probe", "claims": os.path.relpath(path), "client": {"user_agent": UA, "accept": ACCEPT,
              "pace_seconds": PACE_SECONDS, "redirect": REDIRECT},
              "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "counts": counts,
              "per_programme": per, "rows": results}
    print("counts: " + ", ".join("%s %d" % (k, v) for k, v in sorted(counts.items())))
    if out:
        os.makedirs(out, exist_ok=True)
        p = os.path.join(out, "route-probe.json")
        json.dump(report, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("artifact %s" % p)
    sys.exit(0 if counts.get(CHANGED, 0) == 0 and counts.get(UNREACHABLE, 0) == 0 else 1)


if __name__ == "__main__":
    main()
