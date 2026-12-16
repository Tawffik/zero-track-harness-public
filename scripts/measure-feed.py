#!/usr/bin/env python3
"""measure-feed - the consumer that makes a measured score change which target is worked.

The gap this closes. `scripts/zt_measure.py` produces three numbers and writes them to `_shared/MEASURE-SCOREBOARD.md`,
and nothing downstream read them: the score layer was advisory, so a measured score never changed what was worked. A
harness that measures itself and a harness that improves itself differ by exactly one edge - the number reaching the
choice - and this file is that edge.

What it does. It ranks the programmes the estate actually works, using the same attempt headers `zt_measure.py` counts
(`verdict:`, `lead:`, `minutes:`), by what each has yielded: live leads first, then resolved chains, then recorded lane
minutes, then the slug, so the order is total and the same tree gives the same order twice. The top of that list is
`Work next:`. `--write` puts the ranking, the three numbers and the pick in `_shared/MEASURE-FEED.md`, and
`scripts/day-scope.py` reads that page: a day whose plan names no programme in the queue is refused, because that day is
not reading the measurement at all.

What it deliberately does not do:

  * it does not pick between programmes the day already names. The day's own two or three targets are the owner's call
    and the ranking does not overrule them; it says what the score would add, and refuses only the case where the day
    ignores the whole queue;
  * it does not invent a number for a programme with no attempt record. A programme with nothing recorded is not ranked
    last with a zero, it is left out and named as unranked - an absence is not a score;
  * it does not judge a stale page. A feed dated before the plan's date is not a feed for that day: `--check` exits 2,
    and `day-scope.py` treats it as absent rather than as cover.

    python3 scripts/measure-feed.py --repo . --write     # rank, and write _shared/MEASURE-FEED.md
    python3 scripts/measure-feed.py --repo . --check     # the page is current and the day reads it
    python3 scripts/measure-feed.py --repo . --prove     # planted cases

Exit 0 ranked or the page is current and read; 1 the day ignores the queue; 2 nothing to measure; 3 could not run.
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile

FEED = os.path.join("_shared", "MEASURE-FEED.md")
MEASURE = os.path.join("scripts", "zt_measure.py")
PLAN = os.path.join("_shared", "PLAN.md")
PLAN_DATE = re.compile(r"\*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})")
TARGET = re.compile(r"^###\s+\d+\.\s+(.+?)\s*$", re.M)
PART_TWO = re.compile(r"^##\s+Part two\b.*$", re.M)


def measure_module(repo):
    """`zt_measure` itself, loaded rather than copied: one definition of what a resolved chain is."""
    path = os.path.join(repo, MEASURE)
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("zt_measure", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception:
        return None
    return mod


def ranked(repo):
    """(rows, unranked, numbers) - every programme with an attempt record, ordered by what it yielded."""
    mod = measure_module(repo)
    if mod is None:
        return None, None, None
    rows = mod.attempts(repo)
    numbers = mod.measure(repo)
    per = {}
    for r in rows:
        slug = r.get("slug") or ""
        if not slug:
            continue
        verdict = (r.get("verdict") or "").strip().lower()
        resolved = verdict in mod.VERDICTS and not (verdict == "blocked" and not (r.get("blocked_on") or "").strip())
        lead = (r.get("lead") or "").strip().lower() == "yes"
        minutes = int(r["minutes"]) if (r.get("minutes") or "").strip().isdigit() else 0
        cell = per.setdefault(slug, {"programme": slug, "attempts": 0, "resolved": 0, "leads": 0, "minutes": 0})
        cell["attempts"] += 1
        cell["resolved"] += 1 if resolved else 0
        cell["leads"] += 1 if (resolved and lead) else 0
        cell["minutes"] += minutes
    out = []
    for slug, cell in per.items():
        if cell["resolved"] == 0 and cell["minutes"] == 0:
            continue                      # nothing measured and nothing spent: not a score of zero, no score
        hours = cell["minutes"] / 60.0
        cell["leads_per_hour"] = round(cell["leads"] / hours, 2) if hours else None
        cell["conversion"] = round(cell["leads"] / cell["resolved"], 3) if cell["resolved"] else None
        out.append(cell)
    out.sort(key=lambda c: (-c["leads"], -c["resolved"], -c["minutes"], c["programme"]))
    for i, cell in enumerate(out):
        cell["rank"] = i + 1
    unranked = sorted({(r.get("slug") or "") for r in rows} - {c["programme"] for c in out} - {""})
    return out, unranked, numbers


def render(rows, unranked, numbers, day):
    pick = rows[0]["programme"] if rows else None
    lines = [
        "# MEASURE-FEED - what the measurement says to work next",
        "",
        "Generated by `scripts/measure-feed.py --write` from the attempt headers and `scripts/zt_measure.py`; never",
        "edited by hand. `scripts/day-scope.py` reads this page: a day whose plan names no programme in the queue below",
        "is refused, because a score nothing reads is a score that changes nothing.",
        "",
        "**date:** %s" % day,
        "**work next:** %s" % (("`%s`" % pick) if pick else "nothing ranked: no attempt carries a verdict or a minute"),
        "",
        "## The three numbers, from `zt_measure.py`",
        "",
        "| # | Measure | Now |",
        "| --- | --- | --- |",
        "| 1 | Chains resolved per hour of lane time | %s |" % (numbers.get("chains_per_hour")
                                                                 if numbers.get("chains_per_hour") is not None
                                                                 else "not measurable yet"),
        "| 2 | Conversion: live leads over resolved chains | %s |" % (numbers.get("conversion")
                                                                      if numbers.get("conversion") is not None
                                                                      else "not measurable yet"),
        "| 3 | Accepted over submitted | %s |" % (numbers.get("accepted_over_submitted")
                                                  if numbers.get("accepted_over_submitted") is not None
                                                  else "not measurable yet"),
        "",
        "## The queue, ordered by what each programme yielded",
        "",
        "| # | programme | attempts | resolved | live leads | minutes | leads/hour | conversion |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in rows:
        lines.append("| %d | `%s` | %d | %d | %d | %d | %s | %s |"
                     % (c["rank"], c["programme"], c["attempts"], c["resolved"], c["leads"], c["minutes"],
                        c["leads_per_hour"] if c["leads_per_hour"] is not None else "-",
                        c["conversion"] if c["conversion"] is not None else "-"))
    if not rows:
        lines.append("| - | nothing ranked | - | - | - | - | - | - |")
    lines += ["",
              "Unranked, and not scored at zero: %s" % (", ".join("`%s`" % s for s in unranked) if unranked
                                                         else "none - every programme with an attempt record has a"
                                                              " resolved chain or recorded minutes"),
              ""]
    return "\n".join(lines)


def plan_slugs(repo, day):
    """The programmes a plan for `day` names, read the way `day-scope.py` reads them."""
    path = os.path.join(repo, PLAN)
    if not os.path.isfile(path):
        return None
    text = open(path, encoding="utf-8").read()
    m = PART_TWO.search(text)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    block = rest[:nxt.start()] if nxt else rest
    d = PLAN_DATE.search(block)
    if not d or d.group(1) != day:
        return None
    slugs = [os.path.basename(p) for p in
             __import__("glob").glob(os.path.join(repo, "programmes", "*")) if os.path.isdir(p)]
    named = []
    for target in TARGET.findall(block):
        low = target.lower()
        hits = sorted([s for s in slugs if s in low or s.replace("-", " ") in low], key=len, reverse=True)
        if hits:
            named.append(hits[0])
    return named


def read_feed(repo):
    """(day, pick) from the committed page, or (None, None)."""
    path = os.path.join(repo, FEED)
    if not os.path.isfile(path):
        return None, None
    day = pick = None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\*\*date:\*\*\s*(\d{4}-\d{2}-\d{2})", line.strip())
        if m:
            day = m.group(1)
        m = re.match(r"^\*\*work next:\*\*\s*`?([a-z0-9][a-z0-9-]*)`?", line.strip())
        if m:
            pick = m.group(1)
    return day, pick


def defects_for(repo, day, named):
    """The sentence that refuses this day, or "" when the day reads the queue. Imported by `scripts/day-scope.py`."""
    feed_day, pick = read_feed(repo)
    if feed_day is None or feed_day != day:
        return ""                                     # no page for this day: nothing to hold the day to
    rows, _unranked, _numbers = ranked(repo)
    if not rows:
        return ""
    queue = {c["programme"] for c in rows}
    if set(named) & queue:
        return ""
    return ("the day names %s and none of them is a programme the measurement ranks (%s); the score says work next "
            "`%s`, and a day that names nothing in the queue is the measurement being ignored rather than followed"
            % (", ".join("`%s`" % s for s in named) or "nothing", ", ".join("`%s`" % s for s in sorted(queue)), pick))


def write(repo):
    rows, unranked, numbers = ranked(repo)
    if rows is None:
        print("measure-feed/1  NOT MEASURED  %s is not here, so there is no measurement to feed" % MEASURE)
        return 2
    if not rows and not unranked:
        print("measure-feed/1  NOT MEASURED  no programme carries an attempt record, so there is nothing to rank")
        return 2
    day = datetime.date.today().isoformat()
    os.makedirs(os.path.join(repo, "_shared"), exist_ok=True)
    with open(os.path.join(repo, FEED), "w", encoding="utf-8") as fh:
        fh.write(render(rows, unranked, numbers, day) + "\n")
    print("measure-feed/1  WROTE  %s  %d ranked, work next %s"
          % (FEED, len(rows), "`%s`" % rows[0]["programme"] if rows else "nothing"))
    return 0


def check(repo, day=None):
    today = day or datetime.date.today().isoformat()
    feed_day, pick = read_feed(repo)
    if feed_day is None:
        print("measure-feed/1  NOT MEASURED  %s is absent; run --write" % FEED)
        return 2
    if feed_day != today:
        print("measure-feed/1  NOT MEASURED  %s is dated %s and today is %s, so it is not a feed for this day and "
              "cannot be read as one" % (FEED, feed_day, today))
        return 2
    named = plan_slugs(repo, today)
    if named is None:
        print("measure-feed/1  CLEAN  the page is current for %s and no plan names a day to hold to it" % today)
        return 0
    sentence = defects_for(repo, today, named)
    if sentence:
        print("measure-feed/1  REFUSED  %s" % sentence)
        return 1
    print("measure-feed/1  CLEAN  the page is current for %s, work next `%s`, and the day names a ranked programme"
          % (today, pick or "nothing"))
    return 0


# ------------------------------------------------------------------ planted cases


def tree(tmp, attempts, plan=None, feed=None):
    os.makedirs(os.path.join(tmp, "scripts"))
    os.makedirs(os.path.join(tmp, "_shared"))
    shutil.copy(str(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zt_measure.py")),
                os.path.join(tmp, "scripts", "zt_measure.py"))
    for slug, headers in attempts.items():
        d = os.path.join(tmp, "programmes", slug, "attempts")
        os.makedirs(d)
        with open(os.path.join(d, "2026-12-15-one.md"), "w", encoding="utf-8") as fh:
            fh.write("".join("%s: %s\n" % (k, v) for k, v in headers.items()) + "\nbody\n")
        os.makedirs(os.path.join(tmp, "programmes", slug), exist_ok=True)
    if plan is not None:
        with open(os.path.join(tmp, "_shared", "PLAN.md"), "w", encoding="utf-8") as fh:
            fh.write("## Part two - today\n\n**Date:** 2026-12-15 (Tuesday).\n\n"
                     + "".join("### %d. %s\n\nwork\n\n" % (i + 1, t) for i, t in enumerate(plan)))
    if feed is not None:
        with open(os.path.join(tmp, "_shared", "MEASURE-FEED.md"), "w", encoding="utf-8") as fh:
            fh.write("# MEASURE-FEED\n\n**date:** %s\n**work next:** `%s`\n" % feed)


def c_the_score_orders_the_queue(tmp):
    tree(tmp, {"alpha": {"verdict": "holds", "lead": "yes", "minutes": "30"},
               "beta": {"verdict": "holds", "lead": "no", "minutes": "90"}})
    rows, unranked, numbers = ranked(tmp)
    if not rows:
        return False, "nothing ranked"
    return rows[0]["programme"] == "alpha" and rows[1]["programme"] == "beta", json.dumps(rows)


def c_an_unmeasured_programme_is_not_a_zero(tmp):
    tree(tmp, {"alpha": {"verdict": "holds", "lead": "yes", "minutes": "10"}, "gamma": {"verdict": "unmeasured"}})
    rows, unranked, _ = ranked(tmp)
    return ("gamma" in unranked and all(r["programme"] != "gamma" for r in rows)), json.dumps(unranked)


def c_a_day_that_ignores_the_queue_is_refused(tmp):
    tree(tmp, {"alpha": {"verdict": "holds", "lead": "yes", "minutes": "10"}}, plan=["vinted"], feed=("2026-12-15", "alpha"))
    rc = check(tmp, "2026-12-15")
    return rc == 1, "rc=%s" % rc


def c_a_day_that_names_a_ranked_programme_is_clean(tmp):
    tree(tmp, {"alpha": {"verdict": "holds", "lead": "yes", "minutes": "10"}}, plan=["alpha"], feed=("2026-12-15", "alpha"))
    rc = check(tmp, "2026-12-15")
    return rc == 0, "rc=%s" % rc


def c_a_stale_page_is_not_a_feed(tmp):
    tree(tmp, {"alpha": {"verdict": "holds", "lead": "yes", "minutes": "10"}}, plan=["vinted"], feed=("2026-12-14", "alpha"))
    rc = check(tmp, "2026-12-15")
    return rc == 2, "rc=%s" % rc


def c_no_page_refuses_nothing(tmp):
    tree(tmp, {"alpha": {"verdict": "holds", "lead": "yes", "minutes": "10"}}, plan=["vinted"])
    return defects_for(tmp, "2026-12-15", ["vinted"]) == "", "a missing page held the day to nothing"


def prove():
    cases = [("the score orders the queue by what each programme yielded", c_the_score_orders_the_queue),
             ("a programme with nothing measured is unranked, not scored zero", c_an_unmeasured_programme_is_not_a_zero),
             ("a day that names nothing in the queue is refused", c_a_day_that_ignores_the_queue_is_refused),
             ("a day that names a ranked programme is clean", c_a_day_that_names_a_ranked_programme_is_clean),
             ("a page dated before the day is not a feed for it", c_a_stale_page_is_not_a_feed),
             ("with no page the day is held to nothing", c_no_page_refuses_nothing)]
    results = []
    for name, fn in cases:
        tmp = tempfile.mkdtemp(prefix="measure-feed-case-")
        try:
            ok, detail = fn(tmp)
        except Exception as exc:
            ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + str(detail).replace("\n", "\n      ")))
        results.append(ok)
    print("\n%d/%d cases behaved" % (sum(results), len(results)))
    return 0 if all(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="measure-feed")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--date", default=None)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    if a.prove:
        rc = prove()
        if rc:
            return rc
        if not (a.write or a.check):
            return 0
    if a.write:
        return write(root)
    if a.check:
        return check(root, a.date)
    rows, unranked, numbers = ranked(root)
    if rows is None:
        print("measure-feed/1  NOT MEASURED  %s is not here" % MEASURE)
        return 2
    for c in rows:
        print("%2d  %-24s resolved %d  leads %d  minutes %d" % (c["rank"], c["programme"], c["resolved"],
                                                                c["leads"], c["minutes"]))
    print("work next: %s" % ("`%s`" % rows[0]["programme"] if rows else "nothing ranked"))
    if unranked:
        print("unranked (no verdict, no minutes): %s" % ", ".join(unranked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
