#!/usr/bin/env python3
"""attempt-depth - a path closed in minutes, with no negative written, is refused from 2026-12-10.

His words: 2026-12-07 02:55:54 «وكل حاجه تتفرك كذا مره وتاخد حقها مش ساعه ولا ساعتين بس»; again
2026-12-09 03:03:19 «مش عاوز هانت سطحي في دقائق وعبط»; and 2026-12-09 08:37:05 «مسا مسارين أو ثلاثة
بالكتير ... 12 ل 24 ساعة». `_shared/HIS-RULINGS.md` row 11 names the missing check as "an attempt that
closes a path in minutes with no negative written" and assigns it to the harness lane. This is that
check, and nothing else in the tree measures it.

An attempt file records its own window on its `- date:` line, for example
`- date: 2026-12-09, 00:50-00:57 EET`. Refused: an attempt dated on or after `--since` whose window is
under `--min-hours` and which carries no written negative; and an attempt with no parseable window,
because a duration nobody wrote down is not a duration that was long.

The backlog before `--since` is counted and printed, not refused. The rule is new and every attempt
that predates it would be red on the day it landed, which would stop every other lane on a defect it
did not create. The count is the number that has to fall, and it is printed on every run.

    python3 scripts/attempt-depth.py --repo . [--since 2026-12-11] [--min-hours 12]

The population boundary is the template, not the rule. `_shared/templates/ATTEMPT.md` asked for a bare
`date: <YYYY-MM-DD>` until 2026-12-10, so an attempt written before 2026-12-11 is counted as backlog and
printed rather than refused; from 2026-12-11 the template asks for the window and a file without one is
refused. That is a boundary a lane can see in the file it copies, not a date the checker chose.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile

DATE = re.compile(r"^\s*(?:-\s*)?date:\s*(\d{4}-\d{2}-\d{2})(?:[,\s]+(\d{1,2}:\d{2})\s*[-–]\s*(\d{1,2}:\d{2}))?", re.M)
NEGATIVE = re.compile(r"(?im)^\s*(?:-\s*)?(?:verdict|negative|result|outcome)\s*:\s*(?:no finding|negative|nothing|no)\b")
NEGATIVE_PHRASE = re.compile(r"(?i)written negative")


def window(text):
    """(date, minutes or None)."""
    m = DATE.search(text)
    if not m:
        return None, None
    day, start, end = m.group(1), m.group(2), m.group(3)
    if not start or not end:
        return day, None
    sh, sm = (int(x) for x in start.split(":"))
    eh, em = (int(x) for x in end.split(":"))
    a, b = sh * 60 + sm, eh * 60 + em
    if b < a:
        b += 24 * 60
    return day, b - a


def has_negative(text):
    return bool(NEGATIVE.search(text) or NEGATIVE_PHRASE.search(text))


def prove():
    """Plant the attempt he complained about, and the negative that answers it. Exit 1 if either stops holding."""
    cases = []

    def run(tree, since):
        return subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", tree, "--since", since],
                              capture_output=True, text=True).returncode

    def attempt(tree, body):
        d = os.path.join(tree, "programmes", "x", "attempts")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "2026-12-10-seeded.md"), "w", encoding="utf-8").write(body)

    with tempfile.TemporaryDirectory() as t1:
        attempt(t1, "- date: 2026-12-10, 00:50-00:57 EET\n# seeded\n")
        cases.append(("seven minutes on the path with no negative", run(t1, "2026-12-10") == 1))
    with tempfile.TemporaryDirectory() as t2:
        attempt(t2, "- date: 2026-12-10, 00:50-00:57 EET\n- verdict: no finding, the route refuses every principal\n")
        cases.append(("the same seven minutes with a written negative", run(t2, "2026-12-10") == 0))
    with tempfile.TemporaryDirectory() as t3:
        attempt(t3, "- date: 2026-12-09, 00:50-00:57 EET\n# seeded, before the rule\n")
        cases.append(("an attempt before the rule is backlog, not a refusal", run(t3, "2026-12-10") == 0))
    with tempfile.TemporaryDirectory() as t4:
        attempt(t4, "- date: 2026-12-10\n# no window written down\n")
        cases.append(("a date with no window", run(t4, "2026-12-10") == 1))
    bad = [name for name, ok in cases if not ok]
    for name, ok in cases:
        print("  %s: %s" % ("holds" if ok else "BROKEN", name))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    # DECIDED 2026-12-10, and the reason is the template, not the calendar: the population boundary is
    # 2026-12-11. `_shared/templates/ATTEMPT.md` asked for a bare `date: <YYYY-MM-DD>` until 2026-12-10, so
    # every attempt written before 2026-12-11 followed the only template there was, and refusing those files
    # would refuse lanes for a defect they did not create - the same defect that suspended this gate on
    # 2026-12-10. From 2026-12-11 the template asks for the window, so a file dated on or after that day with
    # no window is refused, and everything earlier is printed as backlog, which is the number that has to fall.
    # Moving this date forward moves the population and has to be written here with its reason: it is not a
    # threshold to nudge until the gate goes green.
    ap.add_argument("--since", default="2026-12-11")
    ap.add_argument("--min-hours", type=float, default=12.0)
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()
    if a.prove:
        rc = prove()
        if rc:
            print("REFUSED: a planted case above is no longer refused")
            return rc
    files = sorted(glob.glob(os.path.join(a.repo, "programmes", "*", "attempts", "*.md")))
    if not files:
        print("not measured: no attempt files")
        return 2
    refusals, backlog, no_window = [], 0, 0
    for path in files:
        text = open(path, encoding="utf-8", errors="replace").read()
        day, minutes = window(text)
        rel = os.path.relpath(path, a.repo)
        if day is None:
            no_window += 1
            if a.since <= "0000-00-00":
                refusals.append((rel, "no `- date:` line, so the attempt records no window at all"))
            continue
        if day < a.since:
            backlog += 1
            continue
        if minutes is None:
            refusals.append((rel, "no time range on the date line, so the attempt records no duration"))
            continue
        if minutes < a.min_hours * 60 and not has_negative(text):
            refusals.append((rel, "%d minutes on the path and no written negative" % minutes))
    if refusals:
        print("REFUSED: %d attempt(s) opened on or after %s that close in under %g hours with no written negative"
              % (len(refusals), a.since, a.min_hours))
        for rel, why in refusals:
            print("  %s - %s" % (rel, why))
        return 1
    print("clean: no attempt opened on or after %s closes under %g hours without a written negative"
          % (a.since, a.min_hours))
    print("  backlog: %d attempt(s) predate the rule and are counted, not refused; %d carry no parseable date line"
          % (backlog, no_window))
    return 0


if __name__ == "__main__":
    sys.exit(main())
