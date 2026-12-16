#!/usr/bin/env python3
"""asset_alert.py - one message per run, built from the record the door wrote.

The reader rule is PLAN.md 5.5: a row in `graph/<target>/admitted.jsonl` with `verdict: admitted`
and `event.stage_entered` non-null is an asset that entered a stage. Every other row in that file is
a name that did not, and its `reason` is the answer to "why was I not told about this one".

Where the message is rendered: in the rail, `Tawffik/estate-health`, not here. Every Arabic sentence
in the estate then lives in one file, and there is one place to argue with the wording.

Why the run posts to the rail instead of the rail reading the record: the record is in a private
repository, and a repo-read token on a public edge surface that also serves a status page is a worse
thing to own than one POST per run. The collector already holds the all-repos token; the rail holds
the Telegram bot and the KV record of what he has already been told. So the run posts, and the rail
renders, dedupes and sends. The rail's KV is the only answer to "has he been told", which is why
this file keeps no state of its own.

Baseline. A target whose every admitted row carries this run's id has never been seen before, so its
names are a baseline and not news: on the first run of a wildcard-scoped programme every name is
"new", and a wall of them is a backlog wearing an alert's clothes. They are still sent, so the rail
records their ids and never announces them later, but the message carries one line instead of the
list.

Usage:
  python3 scripts/asset_alert.py --repo . --endpoint https://estate-health.x.workers.dev/ingest/assets
  python3 scripts/asset_alert.py --repo . --endpoint ... --send
  python3 scripts/asset_alert.py --repo . --print-payload          # no network at all
  python3 scripts/asset_alert.py --repo . --reasons                # why each suppressed row was silent

Exit codes: 0 ran; 2 usage; 3 nothing to read; 4 the rail refused the post.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime

TOKEN_ENV = "ESTATE_INGEST_TOKEN"
UA = "bounty-estate/asset-alert (posts to the estate-health rail)"


def now_id():
    return datetime.now().astimezone().strftime("%Y%m%dT%H%M%S")


def read_jsonl(path):
    rows = []
    if not os.path.isfile(path):
        return rows
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def targets_in(repo, only):
    gdir = os.path.join(repo, "graph")
    if only:
        return [only]
    if not os.path.isdir(gdir):
        return []
    return sorted(d for d in os.listdir(gdir) if os.path.isfile(os.path.join(gdir, d, "admitted.jsonl")))


def newest_ref(rows):
    """The ref of the newest run in this target's record: rows are appended in run order, so the
    last row's ref is the run being reported. Counting refusals across the whole file instead would
    tell him "1247 refused" every run, which is the record total and not this run's work."""
    ref = None
    for r in rows:
        ref = ((r.get("event") or {}).get("source") or {}).get("ref") or ref
    return ref


def collect(repo, only, run_id, limit):
    """(events, baseline targets, suppressed counts, reasons) for the newest run per target."""
    events, baseline, suppressed, reasons = [], [], {}, {}
    for t in targets_in(repo, only):
        rows = read_jsonl(os.path.join(repo, "graph", t, "admitted.jsonl"))
        latest = newest_ref(rows)
        admitted = [r for r in rows if r.get("verdict") == "admitted"
                    and (r.get("event") or {}).get("stage_entered")]
        for r in admitted[-limit:]:
            ev = r["event"]
            events.append({"event_id": ev["event_id"], "target": t,
                           "value": ev["asset"]["value"], "stage": ev["stage_entered"],
                           "scope_rule": (ev.get("scope") or {}).get("rule", "")})
        # A target with exactly one run in its record has never been seen before: the record
        # started with that run, so every name in it is a baseline and not news. Computed from the
        # file, not from this run's id, so it does not depend on who is running the reader.
        refs = {(r["event"].get("source") or {}).get("ref") for r in admitted}
        if len(refs) == 1:
            baseline.append(t)
        for r in rows:
            if r.get("verdict") == "admitted":
                continue
            if ((r.get("event") or {}).get("source") or {}).get("ref") != latest:
                continue  # an older run's refusal, already counted the night it happened
            reason = (r.get("reason") or "").split(":")[0] or "unknown"
            key = {"scope_unknown": "unknown_scope"}.get(reason, reason)
            suppressed.setdefault(t, {})
            suppressed[t][key] = suppressed[t].get(key, 0) + 1
            reasons.setdefault(reason, {"count": 0, "example": (r.get("event") or {}).get("asset", {}).get("value", "")})
            reasons[reason]["count"] += 1
    return events, baseline, suppressed, reasons


def build_payload(repo, only, run_id, limit):
    events, baseline, suppressed, reasons = collect(repo, only, run_id, limit)
    return {"run_id": run_id, "events": events, "baseline_targets": baseline,
            "suppressed_by_target": suppressed}, reasons


def post(endpoint, token, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(endpoint, data=body, method="POST",
                                 headers={"content-type": "application/json",
                                          "authorization": "Bearer " + token,
                                          "user-agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return {"error": "HTTP %s" % exc.code, "body": exc.read().decode("utf-8", "replace")[:300]}
    except Exception as exc:
        return {"error": type(exc).__name__ + ": " + str(exc)}


def main(argv):
    ap = argparse.ArgumentParser(prog="asset_alert")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--target", default="", help="one programme; default every graph/ directory")
    ap.add_argument("--run-id", default="")
    ap.add_argument("--limit-per-target", type=int, default=50,
                    help="payload bound only; the rail's KV decides what has been told")
    ap.add_argument("--endpoint", default="", help="the rail's /ingest/assets URL")
    ap.add_argument("--send", action="store_true", help="actually send; without it the rail renders and returns the text")
    ap.add_argument("--print-payload", action="store_true", help="no network: print the JSON it would post")
    ap.add_argument("--reasons", action="store_true", help="print why each suppressed row stayed silent")
    a = ap.parse_args(argv)

    run_id = a.run_id or now_id()
    payload, reasons = build_payload(a.repo, a.target, run_id, a.limit_per_target)
    if a.reasons:
        for reason in sorted(reasons):
            print("%-28s %5d   e.g. %s" % (reason, reasons[reason]["count"], reasons[reason]["example"]))
        if not a.print_payload and not a.endpoint:
            return 0
    if a.print_payload:
        print(json.dumps(payload, indent=1, sort_keys=True))
        return 0
    if not payload["events"]:
        print("no admitted event in the record: nothing to say, and that is a result")
        return 3
    if not a.endpoint:
        print("no --endpoint: the rail is the only sender, and there is nothing to post to")
        return 2
    token = os.environ.get(TOKEN_ENV, "")
    if not token:
        print("no %s in the environment: the rail will refuse the post" % TOKEN_ENV)
        return 2
    payload["dry_run"] = not a.send
    res = post(a.endpoint, token, payload)
    if res.get("error"):
        print("rail refused: " + str(res.get("error")) + " " + str(res.get("body", "")))
        return 4
    print("%d event(s) in the payload · %d new to him · %s"
          % (len(payload["events"]), len(res.get("new_ids") or []), res.get("why") or ""))
    if res.get("text"):
        print("--- the message ---")
        print(res["text"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
