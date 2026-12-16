#!/usr/bin/env python3
"""gen_state_now - write STATE-NOW.md's `updated:` stamp as the moment of the rewrite, never by hand.

Until 2026-12-09 this derived the stamp from the newest commit under `programmes/`, because a typed stamp went
stale the moment anything landed. That made the stamp a file-wide freshness signal that any lane could advance
by running this script: a lane refreshing its own line moved the stamp forward over prose written by another
lane, and a green stamp could then vouch for content nobody had re-read.

The rule now: freshness is judged per lane, from each lane line's own stamp against that lane's own bar
(`scripts/state-now-check.py`). The `updated:` line records when the file was last rewritten, so this writes
the time of the run. It is a record, not a gate input.

    python3 scripts/gen_state_now.py --repo . --write    # stamp the file with now
    python3 scripts/gen_state_now.py --repo . --check    # exit 1 when the stamp is behind the commit carrying it

Exit: 0 the stamp agrees with the file's own last commit, 1 it does not or the line is missing, 2 there is no
commit carrying the file in the walk to compare against - which is not a pass.
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import subprocess
import sys

STATE = "STATE-NOW.md"
STAMP = re.compile(r"^updated:\s*(\S+)\s+(\S+)\s*$", re.M)
LAG_MINUTES = 30  # a rebase or a slow push moves the commit later; a gate that reds on a correct file is worse


def carried(root):
    """The committer time of the newest commit that carried STATE-NOW.md, or (None, why)."""
    try:
        out = subprocess.run(["git", "-C", root, "log", "-1", "--format=%cI", "--", STATE],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as error:
        return None, "git could not be run (%s)" % error
    text = out.stdout.strip()
    if not text:
        return None, "no commit in the walk carries %s" % STATE
    return datetime.datetime.fromisoformat(text), "the commit carrying %s" % STATE


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gen_state_now")
    ap.add_argument("--repo", default=".")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    path = os.path.join(root, STATE)
    if not os.path.isfile(path):
        print("state-now-stamp/1  RED  %s is not in this tree" % STATE)
        return 1
    text = open(path, encoding="utf-8").read()
    m = STAMP.search(text)
    if not m:
        print("state-now-stamp/1  RED  %s carries no `updated: <iso> <reason>` line" % STATE)
        return 1
    current, reason = m.group(1), m.group(2)
    if a.write:
        try:
            offset = datetime.datetime.fromisoformat(current).utcoffset()
        except ValueError:
            offset = None
        now = datetime.datetime.now(datetime.timezone(offset)) if offset is not None \
            else datetime.datetime.now().astimezone()
        stamp = now.replace(microsecond=0).isoformat()
        text = text[:m.start()] + "updated: %s %s\n" % (stamp, reason) + text[m.end():]
        open(path, "w", encoding="utf-8").write(text)
        print("state-now-stamp/1  WROTE  %s -> %s (the rewrite's own time; freshness is per lane)" % (current, stamp))
        return 0
    when, why = carried(root)
    if when is None:
        print("state-now-stamp/1  NOT MEASURABLE  %s" % why)
        return 2
    stamped = datetime.datetime.fromisoformat(current)
    if stamped.tzinfo is None:
        print("state-now-stamp/1  RED  the stamp has no timezone: %s" % current)
        return 1
    if stamped < when - datetime.timedelta(minutes=LAG_MINUTES):
        print("state-now-stamp/1  RED  %s is stamped %s, behind %s at %s; a rewrite that leaves the stamp "
              "behind makes a fresh file read stale. Run `python3 scripts/gen_state_now.py --repo . --write`."
              % (STATE, current, why, when.isoformat()))
        return 1
    print("state-now-stamp/1  CLEAN  stamp %s is not behind %s (%s)" % (current, why, when.isoformat()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
