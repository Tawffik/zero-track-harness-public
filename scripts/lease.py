#!/usr/bin/env python3
"""lease - one place to record that a lane is holding something another lane needs.

A cloud browser is the thing that gets lost. LANES.md says a lane holding a saving browser says so in its
report and how long it will hold it, and that an idle lease is released after 30 minutes - but a report is a
sentence in a transcript, and the next lane cannot read it. On 2026-12-07 two lanes lost time to a browser
held by a lane that had finished its target work and was writing up.

This is a register, not a lock: it records who holds what, and the gate loop prints the count at the end of
every run so the number is in the output instead of in someone's memory. Nothing here can take a browser away
from a lane; it only makes a held one visible.

    python3 scripts/lease.py --repo . --take --holder "aswatson lane 3" --what browser
    python3 scripts/lease.py --repo . --list
    python3 scripts/lease.py --repo . --release --id lease-3f2a1b
    python3 scripts/lease.py --repo . --release --holder "aswatson lane 3"

The 30-minute idle expiry is a rule, not a timer: nothing runs in the background. --list reports a lease as
stale once it has been idle that long, and --expire drops the stale ones. A stale lease still counts until it
is dropped, because a lease that quietly disappears is worse than one that is visibly overdue.
"""
import argparse
import json
import os
import secrets
import sys
import time
from datetime import datetime, timezone

IDLE_MINUTES = 30
PATH = os.path.join("_shared", "LEASES.json")


def now_iso():
    return datetime.now(timezone.utc).astimezone().replace(microsecond=0).isoformat()


def load(repo):
    p = os.path.join(repo, PATH)
    if not os.path.isfile(p):
        return {"lease_version": 1, "leases": []}
    with open(p, encoding="utf-8") as fh:
        doc = json.load(fh)
    doc.setdefault("leases", [])
    return doc


def save(repo, doc):
    p = os.path.join(repo, PATH)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, p)


def age_minutes(lease):
    try:
        t = datetime.fromisoformat(lease["taken_at"])
    except (KeyError, ValueError):
        return None
    return int((datetime.now(timezone.utc) - t).total_seconds() // 60)


def describe(lease):
    mins = age_minutes(lease)
    when = "unknown age" if mins is None else f"{mins}m"
    stale = mins is not None and mins >= IDLE_MINUTES
    return (f"{lease.get('what', 'something')} held by {lease.get('holder', '?')} "
            f"since {lease.get('taken_at', '?')} ({when}{', stale - release it' if stale else ''})")


def main(argv):
    ap = argparse.ArgumentParser(prog="lease")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--take", action="store_true")
    ap.add_argument("--release", action="store_true")
    ap.add_argument("--expire", action="store_true", help="drop leases idle for %d minutes" % IDLE_MINUTES)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--holder", help="who holds it, e.g. \"aswatson lane 3\"")
    ap.add_argument("--what", default="browser", help="what is held; one lease per thing")
    ap.add_argument("--id")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    doc = load(a.repo)

    if a.take:
        if not a.holder:
            print("lease: --take needs --holder", file=sys.stderr)
            return 2
        for other in doc["leases"]:
            if other.get("what") == a.what:
                print(f"lease: refused - {describe(other)}. One holder at a time: release it, or take a "
                      f"different --what", file=sys.stderr)
                return 1
        lease = {"id": "lease-" + secrets.token_hex(3), "holder": a.holder, "what": a.what,
                 "taken_at": now_iso()}
        doc["leases"].append(lease)
        save(a.repo, doc)
        print(f"lease: taken {lease['id']} - {describe(lease)}")
        return 0

    if a.release:
        keep, dropped = [], []
        for lease in doc["leases"]:
            if (a.id and lease.get("id") == a.id) or (a.holder and lease.get("holder") == a.holder):
                dropped.append(lease)
            else:
                keep.append(lease)
        if not dropped:
            print("lease: nothing matched, so nothing was released", file=sys.stderr)
            return 1
        doc["leases"] = keep
        save(a.repo, doc)
        for lease in dropped:
            print(f"lease: released {lease['id']} - {describe(lease)}")
        return 0

    if a.expire:
        stale = [l for l in doc["leases"] if (age_minutes(l) or 0) >= IDLE_MINUTES]
        doc["leases"] = [l for l in doc["leases"] if l not in stale]
        save(a.repo, doc)
        print(f"lease: dropped {len(stale)} lease(s) idle for {IDLE_MINUTES} minutes or more")
        return 0

    leases = doc["leases"]
    if a.json:
        print(json.dumps({"count": len(leases), "idle_minutes": IDLE_MINUTES, "leases": leases}, indent=2))
        return 0
    if not leases:
        print(f"leases: 0 held ({IDLE_MINUTES}-minute idle rule, nothing registered)")
        return 0
    print(f"leases: {len(leases)} held")
    for lease in leases:
        print("  - " + describe(lease))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
