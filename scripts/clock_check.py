#!/usr/bin/env python3
"""clock_check - a derived file must not change because the date changed.

On 2026-12-08 at 00:00 the whole tree went red: ten of twenty-six programmes read "LEDGER.json is stale" and their
briefs said "2 days ago" where they had said "1 days ago", with every input hash unchanged. The generator had been
writing the age of each read as days measured from today, so the artifact moved with the clock. A day counter is
not an input, and a tree that changes at midnight is not a function of its inputs.

The property is cheap to check and expensive to remember, so it is a gate: regenerate a fixed sample with the clock
pushed forward, and require the bytes to be identical. A future date-derived field then breaks a test instead of a
midnight.

    python3 scripts/clock_check.py --repo .            # the gate
    python3 scripts/clock_check.py --repo . --days 30  # the same, further ahead

Two things are checked before the sample, so a green here means something:
  * the detector itself, on a ledger with a date-derived field injected into it, must report a difference;
  * the sample is the same set every run (the first programmes in sorted order that carry a ledger), not a
    hand-picked one that could drift with whoever edited it last.
"""

import argparse
import copy
import json
import os
import sys
import tempfile
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_harness as H                                              # noqa: E402

AHEAD_DAYS = 12
SAMPLE = 4


def shifted(days):
    """zt_harness.datetime with now() moved forward, so every clock read inside it moves."""
    real = H.datetime

    class Ahead(real):
        @classmethod
        def now(cls, tz=None):
            return real.now(tz) + timedelta(days=days)

        @classmethod
        def utcnow(cls):
            return real.utcnow() + timedelta(days=days)

    return Ahead


def build(root, slug, days=0):
    real = H.datetime
    H.datetime = shifted(days) if days else real
    try:
        ledger, _ = H.build(root, slug)
        with tempfile.TemporaryDirectory() as tmp:
            H.write_brief(ledger, tmp, root)
            brief = open(os.path.join(tmp, "LANE-BRIEF.md"), encoding="utf-8").read()
    finally:
        H.datetime = real
    return ledger, brief


def differing(a, b, path=""):
    """The paths at which two decoded ledgers differ, so a failure names the field and not just the file."""
    if type(a) is not type(b):
        return [path or "<root>"]
    if isinstance(a, dict):
        out = []
        for key in sorted(set(a) | set(b)):
            if key not in a or key not in b:
                out.append(f"{path}.{key}")
            else:
                out += differing(a[key], b[key], f"{path}.{key}")
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [f"{path} (length {len(a)} -> {len(b)})"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += differing(x, y, f"{path}[{i}]")
        return out
    return [] if a == b else [path]


def sample(root):
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        return []
    out = []
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        if os.path.isfile(os.path.join(d, "LEDGER.json")) and os.path.isfile(os.path.join(d, "STATE.md")):
            out.append(slug)
            if len(out) >= SAMPLE:
                break
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="clock_check")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--days", type=int, default=AHEAD_DAYS)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    slugs = sample(root)
    if not slugs:
        print("clock-check/1  NOT MEASURED - no programme under %s carries a LEDGER.json and a STATE.md, so there is "
              "nothing to regenerate. Nothing was judged in this run." % root)
        return 2

    # The detector first. A gate that cannot see a date-derived field is worse than no gate, because its green
    # reads like the property holds.
    ledger, brief = build(root, slugs[0])
    poisoned = copy.deepcopy(ledger)
    poisoned["generated_on"] = "2026-12-08"
    caught = differing(ledger, poisoned)
    if not caught:
        print("clock-check/1  DEFECT - the detector cannot see a field that differs between two ledgers, so its "
              "green would mean nothing. Nothing was judged in this run.")
        return 1

    bad = []
    for slug in slugs:
        now_ledger, now_brief = build(root, slug)
        ahead_ledger, ahead_brief = build(root, slug, a.days)
        moved = differing(now_ledger, ahead_ledger)
        if moved:
            bad.append(f"{slug}: LEDGER.json changes with the date at {', '.join(moved[:6])}")
        if now_brief != ahead_brief:
            line = next((l for l in ahead_brief.splitlines() if l not in now_brief.splitlines()), "")
            bad.append(f"{slug}: LANE-BRIEF.md changes with the date" + (f": {line[:120]}" if line else ""))
    if bad:
        for line in bad:
            print("  - " + line)
        print("clock-check/1  DEFECTS (%d) - a derived file moved when only the date moved. A field computed from "
              "today belongs in the gate that runs today, not in the file." % len(bad))
        return 1
    print("clock-check/1  CLEAN  %d programme(s) regenerated %d days ahead: identical LEDGER.json and LANE-BRIEF.md, "
          "and the detector refuses an injected date field" % (len(slugs), a.days))
    return 0


if __name__ == "__main__":
    sys.exit(main())
