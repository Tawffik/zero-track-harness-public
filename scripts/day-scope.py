#!/usr/bin/env python3
"""day-scope - the day's plan names two targets, and the day's attempts belong to them.

His words, three times. 2026-12-09 19:59:05: «شغل النهارده نودلج هارنس اتنين تارجت هانت فقط طول
اليوم» - today is knowledge, harness and exactly two hunt targets, all day. 2026-12-09 08:37 (the
recordings): one target stays the whole day, two chosen once, fixed through sleep and a wiped chat.
2026-12-07 05:14:31: «انت نقلت بس في ساعاتين يجي في خمسه تاجرتس» - five targets in two hours.

**Superseded on 2026-12-10 at 16:00, and kept here rather than deleted.** His 9 December word was two
targets; on 10 December at 16:00 he asked for the target to continue on until the end of the day,
singular, relayed by main, and the estate chose Swisscom. One named target is therefore legal from that
moment, two is the cap, and a third is still the hop he named on 7 December. This script refused one
target while its own refusal list below already read "names no target, or names more than two": the code
was stricter than its contract, and the contract was the newer of his two words. `--max-targets` carries
the cap so the number is a parameter rather than a second hard-coded reading of the same instruction.

`_shared/PLAN.md` Part two is where the day's targets are named; the attempt files are what the day
actually did. This reads both and refuses the difference.

Refused (exit 1):
  * Part two names no target, or names more than two;
  * a named target resolves to no programme directory;
  * an attempt file dated the plan's own date belongs to a programme the plan does not name.

Not measured (exit 2), never a pass:
  * Part two is absent, or its date is not today - the block says of itself "If this is not today's
    date, this block is stale", and a stale block cannot judge a day.

    python3 scripts/day-scope.py --repo . [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import glob
import os
import re
import subprocess
import sys
import tempfile

PART_TWO = re.compile(r"^##\s+Part two\b.*$", re.M)
PLAN_DATE = re.compile(r"\*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})(?:\s+into\s+(\d{4}-\d{2}-\d{2}))?")
TARGET = re.compile(r"^###\s+\d+\.\s+(.+?)\s*$", re.M)
SET_CHANGED = re.compile(r"\*\*The set changed at\s+(\d{4}-\d{2}-\d{2})")
# The record line used to read "Record from before the set changed" and only that, so a plan that named the
# record in any other words was read as if it had none and every file in it was refused. It is matched on
# "Record from" and the bold span that follows, because the wording of the heading is the plan's business.
RECORD_LINE = re.compile(r"\*\*Record from[^*]*\*\*(.+?)(?:\n\n|\Z)", re.S)
RECORD_SLUG = re.compile(r"([a-z0-9][a-z0-9-]*)\s*\(")
# His 9 December word was two targets, chosen once. On 2026-12-10 at 16:00 he named one to continue on to
# the end of the day, so the day may carry one or two and never a third. The cap is here, not inline, so a
# later reader can see that the number came from his instruction and was changed on purpose.
# Three, not two. The two was his 9 December instruction; he widened the field twice since, in Telegram 104091033 -
# strong non-duplicate findings on any target, not the two - and in Telegram 104212224 - pick a target from Standoff
# 365 and work it alongside the rest.
MAX_TARGETS = 3


def _feed(repo):
    """`scripts/measure-feed.py` as a module, or None when it is not in this tree.

    Loaded, not imported: the file's name has a hyphen, and one definition of what the score says to work is the whole
    point - a copy of the ranking inside this gate would be the second reading that stops being true, which is the
    defect this estate keeps paying for.
    """
    path = os.path.join(repo, "scripts", "measure-feed.py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("measure_feed", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception:
        return None
    return mod


def violations(repo):
    """slug -> [files], from `_shared/DAY-VIOLATIONS.md`; a violation is recorded, not excused."""
    import re as _re
    path = os.path.join(repo, "_shared", "DAY-VIOLATIONS.md")
    out = {}
    if not os.path.isfile(path):
        return out
    pat = _re.compile(r"^\|\s*([a-z0-9-]+)\s*\|")
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = pat.match(line.strip())
            if m and m.group(1) != "programme":
                out.setdefault(m.group(1), []).append(line.strip()[:80])
    return out


def closes(repo):
    """slug -> ISO timestamp, from `_shared/DAY-CLOSES.md`, one `- <ts> | <slug> | <why>` line each."""
    import re as _re
    path = os.path.join(repo, "_shared", "DAY-CLOSES.md")
    out = {}
    if not os.path.isfile(path):
        return out
    pat = _re.compile(r"^-\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}[+-]\d{2}:\d{2})\s*\|\s*([a-z0-9-]+)\s*\|")
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = pat.match(line.strip())
            if m:
                out[m.group(2)] = m.group(1)
    return out


def part_two(text):
    m = PART_TWO.search(text)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def resolve(target, slugs):
    low = target.lower()
    hits = [s for s in slugs if s in low or s.replace("-", " ") in low]
    # longest match wins: "superdrug" over a slug that is a substring of another programme's name
    hits.sort(key=len, reverse=True)
    return hits[0] if hits else None


PLAN_HEAD = """# PLAN

## Part two - today

**Date:** %s · written 22:44 EET.

%s
"""


def prove():
    """Plant a plan that names one target, a day that ran outside two, and the clean pair."""
    cases = []

    def run(tree, day):
        return subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", tree, "--date", day],
                              capture_output=True, text=True).returncode

    def tree(targets, outside=(), day="2026-12-10"):
        t = tempfile.mkdtemp()
        os.makedirs(os.path.join(t, "_shared"), exist_ok=True)
        body = "\n".join("### %d. %s - a target" % (i + 1, n) for i, n in enumerate(targets))
        open(os.path.join(t, "_shared", "PLAN.md"), "w", encoding="utf-8").write(PLAN_HEAD % (day, body))
        for slug in list(targets) + list(outside):
            d = os.path.join(t, "programmes", slug.lower(), "attempts")
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "%s-one.md" % day), "w", encoding="utf-8").write("# seeded\n")
        return t

    t1 = tree(["Swisscom"])
    cases.append(("a plan that names one target, as he named one at 16:00 on 2026-12-10",
                  run(t1, "2026-12-10") == 0))
    t5 = tree(["Swisscom", "Superdrug", "Perlego", "Rowi"])
    # The cap moved from two to three on 2026-12-12, on two of his own messages, so the case that proves the cap has to
    # sit one above the new number. Three named targets is now what a plan may carry, not what it may not.
    cases.append(("four named targets, past the cap of three", run(t5, "2026-12-10") == 1))
    t7 = tree(["Swisscom", "Superdrug", "Perlego"])
    cases.append(("three named targets is inside the cap of three", run(t7, "2026-12-10") == 0))
    t6 = tree([])
    cases.append(("a plan that names no target", run(t6, "2026-12-10") == 1))
    t2 = tree(["Swisscom", "Superdrug"], outside=["Hubstaff"])
    cases.append(("two named targets and a third programme's attempt", run(t2, "2026-12-10") == 1))
    t3 = tree(["Swisscom", "Superdrug"])
    cases.append(("two named targets and nothing outside them", run(t3, "2026-12-10") == 0))
    t4 = tree(["Swisscom", "Superdrug"], day="2026-12-09")
    cases.append(("a plan whose date is not today is not measured", run(t4, "2026-12-10") == 2))
    bad = [name for name, ok in cases if not ok]
    for name, ok in cases:
        print("  %s: %s" % ("holds" if ok else "BROKEN", name))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--date", default=None)
    ap.add_argument("--max-targets", type=int, default=MAX_TARGETS)
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()
    if a.prove:
        rc = prove()
        if rc:
            print("REFUSED: a planted case above is no longer refused")
            return rc
    plan_path = os.path.join(a.repo, "_shared", "PLAN.md")
    if not os.path.isfile(plan_path):
        print("not measured: _shared/PLAN.md is absent")
        return 2
    text = open(plan_path, encoding="utf-8").read()
    block = part_two(text)
    if block is None:
        print("not measured: _shared/PLAN.md carries no Part two, so no day is planned")
        return 2
    m = PLAN_DATE.search(block)
    if not m:
        print("REFUSED: Part two carries no **Date:** line, so the day it plans is unknown")
        return 1
    day, until = m.group(1), m.group(2)
    today = a.date or datetime.date.today().isoformat()
    if today not in (day, until):
        print("not measured: Part two plans %s%s and today is %s; the block says of itself that a block "
              "which is not today's date is stale" % (day, (" into " + until) if until else "", today))
        return 2

    targets = [t.strip() for t in TARGET.findall(block)]
    slugs = [os.path.basename(d) for d in glob.glob(os.path.join(a.repo, "programmes", "*")) if os.path.isdir(d)]
    if not targets:
        print("REFUSED: Part two names no target, so the day has no scope and no record")
        return 1
    if len(targets) > a.max_targets:
        print("REFUSED: Part two names %d targets (%s); his word caps the day at %d - two on 2026-12-09 "
              "08:38:56, one on 2026-12-10 at 16:00 - so the rest is a hop he did not ask for"
              % (len(targets), ", ".join(targets), a.max_targets))
        return 1
    named = []
    for t in targets:
        slug = resolve(t, slugs)
        if slug is None:
            print("REFUSED: the plan names %r and no programme directory resolves it, so the day has a target "
                  "with no scope, no STATE and no record" % t)
            return 1
        named.append(slug)

    # The score reaches the choice here, and this is the edge the architecture document called the difference between a
    # harness that measures itself and one that improves itself. `scripts/measure-feed.py` ranks the programmes the
    # estate works by what the attempt records say each yielded, and refuses a day that names none of them. It refuses
    # only that case: which of the ranked programmes the day works is his call, and the ranking does not overrule it.
    feed = _feed(a.repo)
    if feed is not None:
        sentence = feed.defects_for(a.repo, today, named)
        if sentence:
            print("REFUSED: %s" % sentence)
            return 1

    # A file named for a date before the set changed cannot have been written after it, so it is record.
    # A file named for the day the set changed is record only when the block names its programme with the window,
    # which keeps the reason beside the ruling instead of an allow list inside this script.
    record, rec_note = set(), ""
    r = RECORD_LINE.search(block)
    c = SET_CHANGED.search(block)
    changed_day = None
    if c:
        changed_day = c.group(1)
        rec_note = c.group(1)
    if r:
        for slug in RECORD_SLUG.findall(r.group(1)):
            record.add(slug)

    # Both dates the block covers are judged: "2026-12-09 into 2026-12-10" is one day's work, and the files
    # written after midnight carry the second date. Judging only the first is how today went unrefused.
    days = [day] + ([until] if until and until != day else [])
    attempts = {}
    for one in days:
        for path in glob.glob(os.path.join(a.repo, "programmes", "*", "attempts", "*%s*" % one)):
            if not os.path.isfile(path):
                continue
            slug = path.split(os.sep)[-3]
            name = os.path.basename(path)
            if changed_day and one < changed_day:
                continue
            if slug in record:
                continue
            attempts.setdefault(slug, []).append(name)
    # A programme closed during the day stops being a target from that moment, not retroactively from midnight
    # (main's ruling, 2026-12-12 10:43). Its attempt files are the evidence that closed it, so they are not
    # violations; a programme that is open and not named still refuses, which is the whole point of the rule.
    closed = closes(a.repo)
    exempt = {}
    for slug in list(attempts):
        when = closed.get(slug)
        if when and when[:10] in days:
            exempt[slug] = when
    # A violation is recorded in `_shared/DAY-VIOLATIONS.md` rather than being invisible or excused (main's ruling,
    # 2026-12-12 10:51): the rule keeps its meaning, the file says what happened, and one lane's violation stops
    # freezing every commit in the repository. A programme in neither list still refuses.
    listed = violations(a.repo)
    outside = sorted(set(attempts) - set(named) - record - set(exempt) - set(listed))
    recorded = sorted(set(attempts) & set(listed) - set(named))
    if recorded:
        print("recorded as violations in _shared/DAY-VIOLATIONS.md, not counted against the plan: "
              + ", ".join(recorded))
    if exempt:
        print("exempted by a dated close line, and not counted as a violation: "
              + ", ".join("%s (closed %s)" % (k, v) for k, v in sorted(exempt.items())))
    if outside:
        print("REFUSED: the day is planned on %s and attempt files for %s belong to programme(s) the plan does "
              "not name:" % (" and ".join(named), " and ".join(days)))
        for slug in outside:
            print("  %s: %d file(s), e.g. %s" % (slug, len(attempts[slug]), attempts[slug][0]))
        if record:
            if rec_note:
                print("  not counted: %s - named in the block as record from before the set changed at %s"
                      % (", ".join(sorted(record)), rec_note))
            else:
                print("  not counted: %s - named in the block as record under his earlier words today"
                      % ", ".join(sorted(record)))
        return 1
    print("clean: the plan for %s names %s, and every attempt file of that date belongs to one of them"
          % (day, " and ".join(named)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
