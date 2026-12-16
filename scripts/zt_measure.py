#!/usr/bin/env python3
"""zt_measure - the three numbers that decide whether any of this is worth doing.

He asked where the measure is. It is here, and it is written where the day's delta already
goes, so a bad number cannot hide behind a good story.

  1. Chains resolved per hour of lane time. Resolved is a verdict: holds, dead, or blocked
     with a named reason. A chain left open is not resolved and is counted as open.
  2. Conversion: resolved chains that produced a live lead, over resolved chains. A live lead
     changes a severity, opens a filing, or closes a class with evidence.
  3. Accepted over submitted. The only one that decides whether the work is worth doing.
     Baseline when this was written: 10 of 11 adverse.

Instrumented separately, because it is the honest test of the library: time from first contact
with a target to the first chain written against it. If the map and the library work, that
number falls on the next programme. If it does not fall, the library is overhead.

The input is the attempt record (see `scripts/zt_bind.py`), extended with four optional header
fields a lane fills as it works:

    verdict: holds | dead | blocked
    blocked_on: <what it waits for>      (required for blocked)
    lead: yes | no
    minutes: <lane minutes spent>

A field that is missing is reported as missing rather than assumed. A number invented here
would be worse than no number, because it would be read as a measurement. A field that is
present and unreadable is worse again, and that is what `--strict` refuses: `hold` for
`holds` is counted as an attempt still open, so the resolved count reads lower than the
lane's own record and nothing in the output says why.

    python3 scripts/zt_measure.py --repo . --write      # refresh _shared/MEASURE-SCOREBOARD.md
    python3 scripts/zt_measure.py --repo . --json
    python3 scripts/zt_measure.py --repo . --strict     # exit 1 on a field it cannot read
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import shutil
import os
import re
import subprocess
import tempfile
import sys

VERDICTS = {"holds", "dead", "blocked"}
# `unmeasured` is the fourth state a lane actually writes, and it is not a typo for `blocked`. It says the
# question was put and never answered - no second principal, no credential, no lane - so the attempt exists
# and its answer does not. Counting it resolved would put an attempt nobody ran into the resolution number;
# dropping it would lose it. It is counted open, and the count is printed so it cannot hide there.
UNMEASURED = {"unmeasured"}
TARGET_DATE = "2026-12-14"
TARGET = {"resolved": 30, "leads": 3, "accepted": 1}


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def header(path):
    fields = {}
    for line in read(path).splitlines():
        if not line.strip():
            break
        m = re.match(r"^([a-z_]+)\s*:\s*(.*)$", line.strip())
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields


def attempts(root):
    out = []
    for p in sorted(glob.glob(os.path.join(root, "programmes", "*", "attempts", "*.md"))):
        f = header(p)
        slug = p.split(os.sep)[-3]
        out.append({"file": os.path.relpath(p, root), "slug": slug, **f})
    return out


def first_commit(root, slug):
    try:
        out = subprocess.run(["git", "-C", root, "log", "--reverse", "--format=%ad", "--date=short",
                              "--diff-filter=A", "--", f"programmes/{slug}"],
                             capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
        return out[0] if out else None
    except Exception:
        return None


def submitted_and_accepted(root):
    """Submitted rows from the register; accepted rows wherever the record says so."""
    sub = 0
    p = os.path.join(root, "submissions", "_SUBMITTED.md")
    if os.path.exists(p):
        sub = len([l for l in read(p).splitlines() if l.startswith("| S-")])
    accepted = 0
    for path in sorted(glob.glob(os.path.join(root, "submissions", "FILING-RECORD-*.md"))):
        for line in read(path).splitlines():
            low = line.lower()
            if line.startswith("|") and re.search(r"\b(accepted|triaged|valid)\b", low) \
                    and not re.search(r"\b(rejected|invalid|duplicate|adverse|n/a|not accepted)\b", low):
                accepted += 1
    return sub, accepted


def unreadable(rows):
    """Fields a lane wrote that this counter cannot read, one entry each.

    The vocabulary is the one `programmes/*/LANE-BRIEF.md` gives every lane: `verdict:` holds, dead, or blocked
    with `blocked_on:` naming what it waits for; `lead:` yes or no; `minutes:` spent. A field that is absent is
    not a finding - most attempts carry no verdict yet and the report says so. A field that is present and does
    not fit is: it is counted as an attempt still open, or dropped from the hours, and the number that comes out
    is lower than the record without anything saying why.
    """
    out = []
    for r in rows:
        verdict = (r.get("verdict") or "").strip().lower()
        if verdict and verdict not in VERDICTS | UNMEASURED:
            out.append((r["file"], f"verdict `{r['verdict']}` is not one of holds, dead, blocked, unmeasured"))
        elif verdict == "blocked" and not (r.get("blocked_on") or "").strip():
            out.append((r["file"], "verdict blocked with no `blocked_on:` naming what it waits for"))
        lead = (r.get("lead") or "").strip().lower()
        # A lane that writes `lead: hold - <why>` is answering "no" with its reason attached, which is the most
        # useful form of the answer. The counter read it as unreadable and dropped the attempt.
        if lead and lead not in ("yes", "no") and not lead.startswith("hold"):
            out.append((r["file"], f"lead `{r['lead']}` is neither yes nor no"))
        minutes = (r.get("minutes") or "").strip()
        if minutes and not minutes.isdigit():
            out.append((r["file"], f"minutes `{r['minutes']}` is not a whole number of minutes"))
    return out


def measure(root):
    rows = attempts(root)
    resolved = [r for r in rows if (r.get("verdict") or "").lower() in VERDICTS
                and not ((r.get("verdict") or "").lower() == "blocked" and not r.get("blocked_on"))]
    open_ = [r for r in rows if r not in resolved]
    minutes = [int(r["minutes"]) for r in rows if (r.get("minutes") or "").isdigit()]
    hours = round(sum(minutes) / 60.0, 2) if minutes else 0.0
    leads = [r for r in resolved if (r.get("lead") or "").lower() == "yes"]
    unmeasured = [r for r in rows if (r.get("verdict") or "").strip().lower() in UNMEASURED]
    sub, accepted = submitted_and_accepted(root)

    per_prog = {}
    for r in rows:
        per_prog.setdefault(r["slug"], []).append(r)
    ttfc = []
    for slug, rs in sorted(per_prog.items()):
        # `_shared/templates/ATTEMPT.md` asks the date line to carry the window - "2026-12-13, 01:44-01:48 EET" -
        # and this counter read the whole field as an ISO date, so the first attempt in a programme written to the
        # current template crashed the instrument rather than being counted. Split at the comma; the day is the part
        # that fromisoformat can read, and the window is attempt-depth's to judge. Fixed 2026-12-13.
        dates = sorted((r.get("date") or "").split(",")[0].strip() for r in rs if r.get("date"))
        fc = first_commit(root, slug)
        if dates and fc:
            d = (dt.date.fromisoformat(dates[0]) - dt.date.fromisoformat(fc)).days
            ttfc.append((slug, fc, dates[0], d))

    return {
        "generated": dt.date.today().isoformat(),
        "attempts": len(rows),
        "resolved": len(resolved),
        "open": len(open_),
        "unmeasured": len(unmeasured),
        "unmeasured_files": sorted(r["file"] for r in unmeasured),
        "minutes_recorded": sum(minutes),
        "hours": hours,
        "chains_per_hour": round(len(resolved) / hours, 2) if hours else None,
        "leads": len(leads),
        "conversion": round(len(leads) / len(resolved), 3) if resolved else None,
        "submitted": sub,
        "accepted": accepted,
        "accepted_over_submitted": round(accepted / sub, 3) if sub else None,
        "time_to_first_chain": [{"programme": s, "first_commit": c, "first_chain": d, "days": n}
                                for s, c, d, n in ttfc],
        "target": TARGET,
        "target_date": TARGET_DATE,
    }


def render(m):
    def num(v, fmt="{:.2f}"):
        return fmt.format(v) if v is not None else "not measurable yet"

    lines = [
        "# MEASURE - scoreboard",
        "",
        "The three numbers, written where the day's delta goes so a bad number cannot hide behind a",
        "good story. Generated by `scripts/zt_measure.py --write`; never edited by hand.",
        "",
        "This file is not `_shared/MEASURE.md`. Until 2026-12-12 both generators wrote that one path, so the",
        "last writer won and the committed copy sat six days stale. `scripts/measure.py` owns `MEASURE.md`",
        "because CI runs it on every push; this page owns its own name and nothing else writes it.",
        "",
        f"**{m['generated']} - target by {m['target_date']}: {m['target']['resolved']} chains resolved, "
        f"{m['target']['leads']} live leads, {m['target']['accepted']} accepted.**",
        "",
        "| # | Measure | Now | Target | How it is counted |",
        "| --- | --- | --- | --- | --- |",
        f"| 1 | Chains resolved per hour of lane time | {num(m['chains_per_hour'])} | rises | "
        f"{m['resolved']} resolved over {m['hours']} recorded hour(s) |",
        f"| 2 | Conversion: live leads over resolved chains | {num(m['conversion'])} | {m['target']['leads']} of "
        f"{m['target']['resolved']} = {round(m['target']['leads'] / m['target']['resolved'], 2)} | "
        f"{m['leads']} lead(s) over {m['resolved']} resolved |",
        f"| 3 | Accepted over submitted | {num(m['accepted_over_submitted'])} | {m['target']['accepted']} accepted | "
        f"{m['accepted']} accepted over {m['submitted']} submitted row(s); the baseline was 10 of 11 adverse |",
        "",
        "## Resolved, open, and what a lane still has to record",
        "",
        f"- Attempts written: **{m['attempts']}**; resolved: **{m['resolved']}**; open: **{m['open']}**.",
        f"- Lane minutes recorded: **{m['minutes_recorded']}**. "
        + ("Measure 1 cannot be computed until a lane writes `minutes:` in its attempt header."
           if not m['minutes_recorded'] else "Measure 1 is computed from those minutes."),
        (f"- Of the open attempts, **{m['unmeasured']}** say `verdict: unmeasured`: the question was put and "
         f"never answered, so they are counted open and not resolved - "
         + ", ".join(f"`{f}`" for f in m["unmeasured_files"]) + ".")
        if m["unmeasured"] else "- No attempt carries `verdict: unmeasured`.",
        "",
        "## Time from first contact to the first chain, per programme",
        "",
        "The honest test of the map and the library: if they work, this falls on the next programme.",
        "",
    ]
    if m["time_to_first_chain"]:
        lines += ["| Programme | First commit | First chain | Days |", "| --- | --- | --- | --- |"]
        for r in m["time_to_first_chain"]:
            lines.append(f"| `{r['programme']}` | {r['first_commit']} | {r['first_chain']} | {r['days']} |")
    else:
        lines.append("No programme has a first chain yet, so there is nothing to compare. That is the "
                     "state, not a zero.")
    lines += ["", "## The sentence that has to be written when it is bad", "",
              "If accepted is zero at the end of the week, the line reads `accepted 0 of N submitted` and "
              "nothing softens it.", ""]
    return "\n".join(lines)


def magnitude():
    """The three numbers, on a fixture whose answer is counted by hand and written here before the counter runs.

    The seeded case proves the counter refuses a verdict it cannot read. It does not prove the arithmetic: a counter
    that dropped the blocked-with-a-reason row, or divided leads by attempts instead of by resolved chains, would pass
    that case and print a wrong submission line. The fixture below is five attempts - holds, holds, dead, blocked with
    a reason, blocked with none - 30 minutes each, one lead, three submitted rows and two accepted, and every number in
    `want` was counted from that description, not read off the counter's output.
    """
    want = {"attempts": 5, "resolved": 4, "open": 1, "unmeasured": 0, "minutes_recorded": 150, "hours": 2.5,
            "chains_per_hour": 1.6, "leads": 1, "conversion": 0.25, "submitted": 3, "accepted": 2,
            "accepted_over_submitted": 0.667}
    tmp = tempfile.mkdtemp(prefix="zt-measure-magnitude-")
    defects = []
    try:
        os.makedirs(os.path.join(tmp, "programmes", "demo", "attempts"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "submissions"), exist_ok=True)
        rows = [("a1", "holds", "no", ""), ("a2", "holds", "yes", ""), ("a3", "dead", "no", ""),
                ("a4", "blocked", "no", "blocked_on: the fixture's own reason"),
                ("a5", "blocked", "no", "")]
        for name, verdict, lead, extra in rows:
            body = "verdict: %s\nminutes: 30\nlead: %s\ndate: 2026-12-01\n" % (verdict, lead)
            if extra:
                body += extra + "\n"
            open(os.path.join(tmp, "programmes", "demo", "attempts", name + ".md"), "w",
                 encoding="utf-8").write(body + "\n# attempt\n")
        open(os.path.join(tmp, "submissions", "_SUBMITTED.md"), "w", encoding="utf-8").write(
            "| id | programme |\n| --- | --- |\n| S-001 | demo |\n| S-002 | demo |\n| S-003 | demo |\n")
        open(os.path.join(tmp, "submissions", "FILING-RECORD-demo.md"), "w", encoding="utf-8").write(
            "| id | state |\n| --- | --- |\n| S-001 | accepted |\n| S-002 | triaged |\n| S-003 | pending |\n")
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", tmp, "--json"],
                           capture_output=True, text=True)
        try:
            # The document is printed first and the counter's own diagnosis may follow it, so read the document and
            # ignore the tail rather than requiring stdout to be one value.
            got, _ = json.JSONDecoder().raw_decode((p.stdout or "").lstrip())
        except ValueError:
            got = None
            defects.append("the counter printed no JSON document: %s" % ((p.stdout or "") + (p.stderr or ""))[:200])
        if got is not None:
            for k, v in want.items():
                if got.get(k) != v:
                    defects.append("%s is %r where the fixture says %r" % (k, got.get(k), v))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return defects


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--prove", action="store_true")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 when an attempt header carries a field this counter cannot read")
    a = ap.parse_args(argv)
    if a.prove:
        mag = magnitude()
        print("%s %-45s %s" % ("PASS" if not mag else "FAIL", "magnitude: 5 attempts, 4 resolved, 2 of 3 accepted",
                               "every number is the one the fixture states" if not mag else mag[0]))
        if mag:
            return 1
    m = measure(a.repo)
    bad = unreadable(attempts(a.repo))
    if a.json:
        print(json.dumps({**m, "unreadable": [{"file": f, "why": w} for f, w in bad]}, indent=1))
    if a.write:
        p = os.path.join(a.repo, "_shared", "MEASURE-SCOREBOARD.md")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(render(m))
        print(f"wrote {p}")
    if not a.json and not a.write:
        print(render(m))
    for rel, why in bad:
        print(f"  UNREADABLE  {rel}  {why}")
    if bad:
        print(f"zt_measure: {len(bad)} field(s) in the attempt record this counter cannot read; each one is counted "
              f"as an attempt still open or dropped from the hours, so the numbers above are lower than the record")
    return 1 if (a.strict and bad) else 0


if __name__ == "__main__":
    sys.exit(main())
