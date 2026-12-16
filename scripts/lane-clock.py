#!/usr/bin/env python3
"""lane-clock - the minutes a lane actually worked, because every measure the estate has divides by them.

His words, 2026-12-10 07:58:14 (`01M9F8FT62NF56WBNPZJCRZYJX`): two targets, 24 hours on each, recon and
everything else inside the day. That sentence cannot be checked and `_shared/MEASURE.md` says why in its
own words: "Lane minutes recorded: 0. Measure 1 cannot be computed until a lane writes minutes: in its
attempt header." So the pacing ask and the unmeasured measure are the same missing thing.

This is the clock, and it is deliberately the smallest one that makes the number real:

  * a session is a `start` and a `stop` for one lane on one target, each with an ISO timestamp;
  * a session's minutes are computed from the two stamps, never typed;
  * an attempt that already carries `minutes:` in its header is read too, so work recorded before the
    clock existed is not lost;
  * the check refuses a stop with no start, a start older than 24 hours with no stop (a lane that claimed
    the day and then went quiet), a session of zero minutes, a target past its 24-hour budget, and a tree
    with no clock file at all: a check that is green because the record was deleted is not a check.

    python3 scripts/lane-clock.py --repo . start --lane L01 --target zoho
    python3 scripts/lane-clock.py --repo . stop  --lane L01
    python3 scripts/lane-clock.py --repo . --write      # _shared/LANE-MINUTES.md
    python3 scripts/lane-clock.py --repo . --check      # exit 1 on any of the three defects
    python3 scripts/lane-clock.py --repo . --prove      # planted cases first
Exit: 0 ok, 1 a defect, 2 cannot run.
"""

import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

CLOCK = os.path.join("_shared", "LANE-CLOCK.jsonl")
PAGE = os.path.join("_shared", "LANE-MINUTES.md")
MAX_OPEN_HOURS = 24
MAX_TARGET_HOURS = 24      # his pacing: "two targets, 24 hours on each" - the budget, not just the session


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read(path):
    if not os.path.exists(path):
        return []
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            out.append({"event": "unreadable", "raw": line})
    return out


def sessions(events):
    open_by_lane, done = {}, []
    for e in events:
        if e.get("event") == "start":
            open_by_lane[e["lane"]] = e
        elif e.get("event") == "stop" and e["lane"] in open_by_lane:
            s = open_by_lane.pop(e["lane"])
            a = datetime.fromisoformat(s["at"])
            b = datetime.fromisoformat(e["at"])
            done.append({"lane": s["lane"], "target": s.get("target"), "start": s["at"],
                         "stop": e["at"], "minutes": round((b - a).total_seconds() / 60.0, 1)})
    return done, list(open_by_lane.values())


def attempt_minutes(repo):
    """Attempts that carry `minutes:` in their header are lane time too, and they predate this clock."""
    out = []
    for p in glob.glob(os.path.join(repo, "programmes", "*", "attempts", "*.md")):
        head = open(p, encoding="utf-8").read(2000)
        m = re.search(r"^\s*\**minutes\**:?\s*([0-9]+(?:\.[0-9]+)?)\s*$", head, re.M | re.I)
        if m:
            slug = p.split(os.sep)[-3]
            out.append({"lane": "attempt", "target": slug, "minutes": float(m.group(1)), "from": p})
    return out


def defects_for(done, still_open, attempts):
    d = []
    for target, mins in totals(done, attempts).items():
        if mins > MAX_TARGET_HOURS * 60:
            d.append("target %s has %.1f hours recorded, over the %d-hour budget: the day it was given is spent"
                     % (target, mins / 60.0, MAX_TARGET_HOURS))
    for s in still_open:
        a = datetime.fromisoformat(s["at"])
        hours = (datetime.now(timezone.utc) - a).total_seconds() / 3600.0
        if hours > MAX_OPEN_HOURS:
            d.append("lane %s started %s and has been open %.1f hours with no stop" % (s["lane"], s["at"], hours))
    for s in done:
        if s["minutes"] <= 0:
            d.append("lane %s session %s..%s is zero minutes" % (s["lane"], s["start"], s["stop"]))
    return d


def defects(repo, done, still_open, attempts):
    """Everything the check refuses, including the tree having no clock at all.

    An absent `_shared/LANE-CLOCK.jsonl` is not an empty clock: an empty file says no lane has recorded a
    minute yet, which is a measurement; a missing file says the record was deleted or never landed, which is
    the thing this check exists to catch. Deleting the file must not turn the check green.
    """
    d = []
    if not os.path.exists(os.path.join(repo, CLOCK)):
        d.append("no clock file at %s: the record of lane minutes is gone, and every measure divides by it"
                 % CLOCK)
    d.extend(defects_for(done, still_open, attempts))
    return d


def totals(done, attempts):
    t = {}
    for s in done:
        k = s["target"] or "unknown"
        t[k] = round(t.get(k, 0.0) + s["minutes"], 1)
    for a in attempts:
        k = a["target"]
        t[k] = round(t.get(k, 0.0) + a["minutes"], 1)
    return t


def write(repo, done, still_open, attempts):
    os.makedirs(os.path.join(repo, "_shared"), exist_ok=True)
    t = totals(done, attempts)
    out = ["# LANE MINUTES - the denominator every measure divides by", ""]
    out.append("Generated by `scripts/lane-clock.py --write` from `_shared/LANE-CLOCK.jsonl` and from any attempt")
    out.append("that carries `minutes:` in its header. Never edited by hand.")
    out.append("")
    out.append("| target | minutes | hours |")
    out.append("| --- | --- | --- |")
    for k in sorted(t):
        out.append("| %s | %.1f | %.2f |" % (k, t[k], t[k] / 60.0))
    if not t:
        out.append("| - | 0.0 | 0.00 |")
    out.append("")
    out.append("Sessions recorded: **%d**. Sessions still open: **%d**. Attempts carrying minutes: **%d**."
               % (len(done), len(still_open), len(attempts)))
    out.append("")
    out.append("His pacing ask (2026-12-10 07:58:14, `01M9F8FT62NF56WBNPZJCRZYJX`) is two targets at 24 hours each.")
    out.append("The column above is the number that sentence needs: a target at 24.00 hours has had its day, and a")
    out.append("target at 0.00 has had none, whatever the record says about it.")
    out.append("")
    open(os.path.join(repo, PAGE), "w", encoding="utf-8").write("\n".join(out) + "\n")
    return t


def prove():
    import shutil
    import tempfile

    cases = [
        ("clean", [{"lane": "A", "target": "t", "start": "2026-12-12T00:00:00+00:00", "stop": "2026-12-12T01:00:00+00:00", "minutes": 60.0}], [], 0),
        ("zero-minute", [{"lane": "A", "target": "t", "start": "2026-12-12T00:00:00+00:00", "stop": "2026-12-12T00:00:00+00:00", "minutes": 0.0}], [], 1),
        ("open-too-long", [], [{"lane": "A", "at": "2026-12-10T00:00:00+00:00", "target": "t"}], 1),
        ("budget-spent", [{"lane": "A", "target": "t", "start": "2026-12-12T00:00:00+00:00", "stop": "2026-12-13T01:00:00+00:00", "minutes": 1500.0}], [], 1),
        ("budget-exact", [{"lane": "A", "target": "t", "start": "2026-12-12T00:00:00+00:00", "stop": "2026-12-13T00:00:00+00:00", "minutes": 1440.0}], [], 0),
    ]
    wrong = 0
    for label, done, still_open, want in cases:
        d = defects_for(done, still_open, [])
        got = 1 if d else 0
        ok = got == want
        wrong += 0 if ok else 1
        print("%-16s expected %d defect(s), got %d %s" % (label, want, len(d), "OK" if ok else "WRONG"))
        for x in d:
            print("    %s" % x)

    # the record cannot vanish: a missing clock file is a defect, an empty one is a measurement of zero
    root = tempfile.mkdtemp(prefix="lane-clock-")
    os.makedirs(os.path.join(root, "_shared"))
    cases2 = [("no clock file", 1 if defects(root, [], [], []) else 0, 1)]
    open(os.path.join(root, CLOCK), "w").write("")
    cases2.append(("an empty clock file", 1 if defects(root, [], [], []) else 0, 0))
    for label, got, want in cases2:
        ok = got == want
        wrong += 0 if ok else 1
        print("%-16s expected %d defect(s), got %d %s" % (label, want, got, "OK" if ok else "WRONG"))
    shutil.rmtree(root, ignore_errors=True)
    return wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("cmd", nargs="?", choices=["start", "stop"], help="record a session boundary")
    ap.add_argument("--lane")
    ap.add_argument("--target")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()

    if a.prove:
        wrong = prove()
        print("planted cases: %d wrong" % wrong)
        return 1 if wrong else 0

    path = os.path.join(a.repo, CLOCK)
    events = read(path)

    if a.cmd:
        if not a.lane:
            print("REFUSED: a session needs --lane")
            return 1
        if a.cmd == "stop" and not any(e.get("event") == "start" and e.get("lane") == a.lane for e in events):
            print("REFUSED: lane %s has no start to stop" % a.lane)
            return 1
        if a.cmd == "start" and a.target:
            done0, open0 = sessions(events)
            spent = totals(done0, attempt_minutes(a.repo)).get(a.target, 0.0)
            if spent >= MAX_TARGET_HOURS * 60:
                print("REFUSED: %s has %.1f hours recorded and its %d-hour budget is spent; a new session would "
                      "pass the budget, not fit inside it" % (a.target, spent / 60.0, MAX_TARGET_HOURS))
                return 1
        ev = {"event": a.cmd, "lane": a.lane, "at": now()}
        if a.cmd == "start":
            ev["target"] = a.target
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
        print("%s recorded for lane %s at %s" % (a.cmd, a.lane, ev["at"]))
        return 0

    done, still_open = sessions(events)
    attempts = attempt_minutes(a.repo)

    if a.write:
        t = write(a.repo, done, still_open, attempts)
        print("wrote %s: %d target(s), %.1f minutes" % (PAGE, len(t), sum(t.values())))
        return 0

    d = defects(a.repo, done, still_open, attempts)
    for x in d:
        print("DEFECT: %s" % x)
    print("%d session(s), %d open, %d attempt(s) with minutes, %d defect(s)" % (len(done), len(still_open), len(attempts), len(d)))
    return 1 if d else 0


if __name__ == "__main__":
    sys.exit(main())

