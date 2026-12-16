#!/usr/bin/env python3
"""scope_timeline.py - the two measures the estate could not compute, and the ledger that makes them computable.

    measure 1  speed      days from a programme's scope change going live to our first valid report on it
    measure 2  duplicate  reports a programme closed as duplicate / reports we filed

Measure 1 needs a start and an end. The start is `scope_effective` in `_shared/SCOPE-TIMELINE.md`:
the date the programme itself says its scope changed, which is the one date no other file in this
repo holds. The end is the first `valid` verdict in `_shared/FILING-RECORD-*.md`. Measure 2 reads
only the filing record.

Nothing is estimated. A date the ledger does not hold prints `not recorded` with the ledger's own
reason, and a measure with no row where both sides exist prints `undefined` rather than a zero:
zero is a rate, undefined is a hole, and printing one as the other is how a hole survives.

The filing record is parsed by `ahead.record_rows`, not by a second parser here: one table, one
reader, so the two measures can never disagree with AHEAD about what was filed or how it ended.

Usage:  python3 scripts/scope_timeline.py [--root REPO] [--json] [--check]

`--check` is the gate: it exits 1 when a row is malformed, when a dated row names no source, when a
`not recorded` carries no reason, or when a programme appears in the filing record and not in the
timeline. That last rule is the whole point - a new filing cannot land without its scope row.
"""

import argparse
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ahead  # noqa: E402  the filing record's one parser

LEDGER = os.path.join("_shared", "SCOPE-TIMELINE.md")
NOT_RECORDED = "not recorded"
COLUMNS = ["slug", "record_name", "scope_effective", "scope_observed", "source", "basis"]
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PATH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:md|py|yml|yaml)")


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def ledger_rows(root):
    """Rows of the timeline table, as dicts keyed by COLUMNS. Order is the file's order."""
    text = read(os.path.join(root, LEDGER))
    if not text:
        return None
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) != len(COLUMNS):
            continue
        slug = cells[0].strip("`").strip()
        if slug == "slug" or set(cells[0]) <= set("-: "):
            continue  # the header and its separator are not rows
        if not re.match(r"^[a-z0-9][a-z0-9-]*$", slug):
            continue
        out.append(dict(zip(COLUMNS, [slug] + cells[1:])))
    return out


def parse_date(value):
    value = (value or "").strip()
    if not DATE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:  # a shape that looks like a date and is not one, e.g. 2026-13-01
        return None


def filed_date(row):
    """The filing date out of the record's `filed` cell: '2026-11-09 10:30:51Z', '2026-11-30 05:10:35 EET, resubmitted …'."""
    m = re.search(r"\d{4}-\d{2}-\d{2}", row.get("filed") or "")
    return date.fromisoformat(m.group(0)) if m else None


def slug_for(programme, rows):
    """The ledger row a filing record's programme cell belongs to, matched as a prefix and never guessed."""
    cell = (programme or "").strip()
    hits = [r for r in rows if cell.lower().startswith(r["record_name"].strip().lower())]
    if len(hits) > 1:
        hits = [r for r in hits if r["record_name"].strip().lower() == cell.lower()]
    return hits[0] if len(hits) == 1 else None


def filing(root):
    """Every row of the filing record with its verdict class and filing date, filed rows first."""
    raw = ahead.record_rows(root) or []
    derived = ahead.derived_verdicts(root)
    out = []
    for r in raw:
        verdict = ahead.classify(r["status"])
        if verdict == "unparsed" and r["id"] in derived and r["id"] not in ahead.ID_SPACE_DISAGREES:
            # derived_verdicts returns (verdict, asset) since 2026-12-09: the asset lets the caller
            # refuse a cross-attachment, and the id-space guard above is the same refusal.
            verdict = derived[r["id"]][0]
        out.append({"id": r["id"], "programme": r.get("programme", ""), "filed": filed_date(r),
                    "verdict": verdict})
    return out


def measures(rows, filings):
    filed = [f for f in filings if f["verdict"] != "not_filed" and f["filed"]]
    duplicates = [f for f in filed if f["verdict"] == "duplicate"]
    # not_applicable added 2026-12-09: it is the commonest adverse verdict Bugcrowd hands out, and
    # leaving it out of this tuple made the companion rate count one answer fewer than ahead.py
    # counts on the same tree - two places disagreeing about the same denominator.
    answered = [f for f in filed if f["verdict"] in
                ("valid", "duplicate", "rejected", "out_of_scope", "informative",
                 "intentional_design", "spam", "below_floor", "not_an_issue", "not_applicable")]
    by_slug = {}
    for f in filed:
        row = slug_for(f["programme"], rows)
        if row:
            by_slug.setdefault(row["slug"], []).append(f)

    speed = []
    for r in rows:
        start = parse_date(r["scope_effective"])
        mine = sorted(by_slug.get(r["slug"], []), key=lambda f: f["filed"])
        after = [f for f in mine if start and f["filed"] >= start]
        valid = [f for f in after if f["verdict"] == "valid"]
        speed.append({
            "slug": r["slug"],
            "scope_effective": r["scope_effective"],
            "scope_observed": r["scope_observed"],
            "first_report_on_programme": mine[0]["filed"].isoformat() if mine else None,
            "first_report": after[0]["filed"].isoformat() if after else None,
            "first_valid_report": valid[0]["filed"].isoformat() if valid else None,
            "days": (date.fromisoformat(valid[0]["filed"].isoformat()) - start).days if valid and start else None,
            "measured": bool(valid and start),
        })

    return {
        "speed": speed,
        "speed_measured": [s for s in speed if s["measured"]],
        "duplicate": {
            "filed": len(filed),
            "duplicates": len(duplicates),
            "answered": len(answered),
            "rate": round(len(duplicates) / len(filed), 4) if filed else None,
            "rate_over_answered": round(len(duplicates) / len(answered), 4) if answered else None,
            "duplicate_ids": [f["id"] for f in duplicates],
            "first_filed": min((f["filed"] for f in filed), default=None).isoformat() if filed else None,
            "last_filed": max((f["filed"] for f in filed), default=None).isoformat() if filed else None,
        },
    }


def check(root, rows, filings):
    """Every way this instrument can be wrong, named. Returns a list of errors."""
    errs = []
    if rows is None:
        return [f"{LEDGER} is missing or empty: the two measures have no start clock without it"]
    if not rows:
        return [f"{LEDGER} holds no rows: the table did not parse"]
    seen = set()
    for r in rows:
        tag = r["slug"]
        if tag in seen:
            errs.append(f"{tag}: two rows share a slug; a programme's change is a new row, not a second table entry")
        seen.add(tag)
        if not r["record_name"].strip():
            errs.append(f"{tag}: record_name is empty, so no filing can be matched to this row")
        eff, obs = parse_date(r["scope_effective"]), parse_date(r["scope_observed"])
        for name, value in (("scope_effective", r["scope_effective"]), ("scope_observed", r["scope_observed"])):
            if value != NOT_RECORDED and not parse_date(value):
                errs.append(f"{tag}: {name} is '{value}'; it must be YYYY-MM-DD or '{NOT_RECORDED}'")
        if eff and obs and obs < eff:
            errs.append(f"{tag}: scope_observed {obs} is before scope_effective {eff}; we cannot read a change before it happened")
        if eff or obs:
            if not r["source"].strip() or r["source"].strip() == "-":
                errs.append(f"{tag}: a date is recorded with no source; a date nobody can point at is a guess")
            for path in PATH.findall(r["source"]):
                if not os.path.exists(os.path.join(root, path)):
                    errs.append(f"{tag}: source names {path}, which is not in the tree")
        if not (eff and obs):
            basis = r["basis"].strip()
            if not basis or basis == "-":
                errs.append(f"{tag}: '{NOT_RECORDED}' with no reason; write why it is missing and what would fill it")
    for f in filings:
        if f["verdict"] == "not_filed":
            continue
        if not slug_for(f["programme"], rows):
            errs.append(f"{f['id']}: filed on '{f['programme']}', which matches no row in {LEDGER}. "
                        f"Add the programme's row (scope dates, or '{NOT_RECORDED}' with the reason) in the same push as the filing")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true",
                    help="exit non-zero when the ledger or the filing record breaks the instrument's rules")
    a = ap.parse_args()

    rows = ledger_rows(a.root)
    filings = filing(a.root)
    errs = check(a.root, rows, filings)
    num = measures(rows or [], filings)

    if a.check:
        for e in errs:
            print(f"::error::{e}")
        if errs:
            print(f"scope timeline: {len(errs)} problem(s); the two measures cannot be computed from this tree")
            return 1
        print(f"scope timeline: {len(rows)} rows, {num['duplicate']['filed']} filed rows, all matched")
        return 0

    if a.json:
        print(json.dumps({"measures": num, "errors": errs}, indent=2, default=str))
        return 0

    d = num["duplicate"]
    print("MEASURE 1 - scope change to first valid report")
    if num["speed_measured"]:
        for s in num["speed_measured"]:
            print(f"  {s['slug']}: {s['scope_effective']} -> {s['first_valid_report']}  {s['days']} days")
    else:
        print("  undefined: no programme holds both a scope-change date and a valid report")
    for s in num["speed"]:
        if s["measured"]:
            continue
        if s["scope_effective"] == NOT_RECORDED:
            print(f"  {s['slug']}: scope date not recorded; first report on it {s['first_report_on_programme'] or 'none'}")
        else:
            print(f"  {s['slug']}: scope {s['scope_effective']} (observed {s['scope_observed']}); "
                  f"first report after it {s['first_report'] or 'none'}, first valid report none")
    print()
    print("MEASURE 2 - duplicate rate")
    if d["filed"]:
        print(f"  {d['duplicates']} duplicate / {d['filed']} filed = {d['rate']:.4f}  "
              f"({d['first_filed']} to {d['last_filed']})")
        print(f"  companion, over the {d['answered']} answered: {d['duplicates']}/{d['answered']} = {d['rate_over_answered']:.4f}")
        print(f"  duplicates: {', '.join(d['duplicate_ids']) or 'none'}")
    else:
        print("  undefined: nothing has been filed in the period the record covers")
    if errs:
        print()
        for e in errs:
            print(f"  ! {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
