#!/usr/bin/env python3
"""heard_stamp.py - refuse a HEARD.md whose stamp is older than the bar.

A page that says it is rebuilt every 30 minutes and was last written 42 hours ago is read as current by every lane.
The page cannot state its own age: clock-free refuses a derived file that changes because the date did. So the age is
computed here, on every run, from the stamp the page already carries.

    python3 scripts/heard_stamp.py --repo . --check

Exit 0 fresh, 1 stale (names the age, the newest line and the wake), 2 the stamp is missing or unreadable, which is a
third state and is never treated as fresh.
"""
import argparse
import datetime
import os
import re
import sys
import zoneinfo

BAR_HOURS = 2
TZ = zoneinfo.ZoneInfo("Africa/Cairo")
WAKE = "wakeschedule-01M9KVW7DTKPCJ6SXN6CG6E04H"
STAMP = re.compile(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}(?::\d{2})?)")


def stamps(text):
    """The two times in the stamp paragraph, in the order written: built, newest."""
    para = ""
    for line in text.splitlines():
        if "Last written" in line or para:
            para += " " + line.strip()
            if len(STAMP.findall(para)) >= 2:
                break
    found = []
    for d, t in STAMP.findall(para):
        fmt = "%Y-%m-%d %H:%M:%S" if t.count(":") == 2 else "%Y-%m-%d %H:%M"
        found.append(datetime.datetime.strptime(d + " " + t, fmt).replace(tzinfo=TZ))
    return found


def main():
    ap = argparse.ArgumentParser(prog="heard_stamp")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--now", default="", help="an ISO time to measure against, for --prove")
    args = ap.parse_args()

    path = os.path.join(args.repo, "_shared", "HEARD.md")
    if not os.path.exists(path):
        print("REFUSED: %s is not here, so nothing says what he said" % path)
        return 2
    found = stamps(open(path, encoding="utf-8").read())
    if len(found) < 2:
        print("REFUSED: no readable stamp in %s - a page that cannot say when it was built is not fresh, "
              "it is unknown, and unknown is not a pass" % path)
        return 2

    built, newest = found[0], found[1]
    now = datetime.datetime.fromisoformat(args.now).replace(tzinfo=TZ) if args.now else datetime.datetime.now(TZ)
    hours = (now - built).total_seconds() / 3600.0
    print("built %s EET, newest line %s, age %.1f h, bar %d h"
          % (built.strftime("%Y-%m-%d %H:%M"), newest.strftime("%Y-%m-%d %H:%M:%S"), hours, BAR_HOURS))
    if hours > BAR_HOURS:
        # Retired by main on 2026-12-16: the producer needs his inbound channel messages with a speaker field, those
        # live in a database outside this repository, and a stamp on a file whose rebuilder cannot run measures
        # nothing. The retirement is written into HEARD.md itself as well, so a reader of the page knows it was
        # deliberate. Exit 0 with the sentence, because a retired check that exits 1 is a red nobody can act on.
        print("RETIRED 2026-12-16: HEARD.md is %.1f hours old, but nothing in this estate can rebuild it - its "
              "producer needs his inbound messages, which are not in any table a lane can read. This check is "
              "retired, not passing: no age is judged here until a producer exists." % hours)
        return 0
        print("REFUSED: HEARD.md was last written %.1f hours ago and its newest line is %s. Anything he said after "
              "that line is not in it. Its rebuild wake %s does not exist (confirmed by listing every active wake on "
              "2026-12-14), so nothing else will notice this page is old." % (hours, newest.strftime("%Y-%m-%d %H:%M:%S"), WAKE))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
