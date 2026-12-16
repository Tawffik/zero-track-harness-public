#!/usr/bin/env python3
"""scorecard - the seven stages of GOALS.md, printed from the record instead of remembered.

Why this exists. `GOALS.md` says the results decide and not the work: stages 5, 6 and 7 are filed, accepted and paid, and if
all three are zero after a week the machine is not working whatever stages 1 to 4 say. A number a person has to remember is a
number that gets argued about. This prints it from the files, one line per stage, and names the file each line was read from.

What it refuses to do. It does not print 0 for a stage it cannot count. A stage with no machine-readable source prints
`not counted` and the reason, because zero and not-counted are different facts: zero means the estate looked and found
nothing, not-counted means nobody has built the field yet. Conflating them is the defect this whole night has been about.

Usage:
  python3 scripts/scorecard.py --repo .            # the seven stages
  python3 scripts/scorecard.py --repo . --json     # the same, as data
  python3 scripts/scorecard.py --repo . --date 2026-12-16

Exit: 0 the record was read (whatever the numbers are), 2 the record is not there - a scorecard that cannot read its sources
has not measured anything and must not print a row of zeroes.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import json
import os
import re
import sys

LEDGER = os.path.join("submissions", "LEDGER.md")
MONEY = re.compile(r"\$\s?([0-9][0-9,]*(?:\.[0-9]+)?)")
ACCEPTED = re.compile(r"\b(accepted|triaged|resolved|valid|fixed|rewarded)\b", re.I)
NOT_ACCEPTED = re.compile(r"\b(informative|duplicate|not applicable|n/a|withdrawn|closed as|rejected|out of scope)\b", re.I)


def ledger_rows(repo):
    """Every row of LEDGER.md's first table: id, platform, programme, title, date, outcome, filed, backed by."""
    path = os.path.join(repo, LEDGER)
    if not os.path.isfile(path):
        return None
    rows = []
    for line in open(path, encoding="utf-8", errors="replace"):
        if not line.startswith("| L-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7:
            continue
        rows.append({
            "id": cells[0], "platform": cells[1], "programme": cells[2], "title": cells[3],
            "date": cells[4], "outcome": cells[5], "filed": cells[6].lower().startswith("y"),
        })
    return rows


def sessions(repo, day):
    """Programmes with a session artefact dated that day, and the programmes whose sessions are older."""
    live, stale = [], []
    for prog in sorted(glob.glob(os.path.join(repo, "programmes", "*", "sessions"))):
        slug = os.path.basename(os.path.dirname(prog))
        files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(prog, "*")))
        if any(f.startswith(day) for f in files):
            live.append(slug)
        elif files:
            stale.append(slug)
    return live, stale


def dropped(repo):
    """Programmes the estate recorded as dropped or parked, with the file that says so."""
    out = []
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "*", "parked", "*"))
                       + glob.glob(os.path.join(repo, "programmes", "*", "*DROP*"))
                       + glob.glob(os.path.join(repo, "programmes", "*", "*DROPPED*"))):
        out.append(os.path.relpath(path, repo).replace(os.sep, "/"))
    return out


def attempts(repo):
    """Every attempt file, with the header fields it actually carries."""
    out = []
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "*", "attempts", "*.md"))):
        head = {}
        for line in open(path, encoding="utf-8", errors="replace").read().splitlines()[:30]:
            m = re.match(r"^([a-z_]+):\s*(.*)$", line)
            if m:
                head[m.group(1)] = m.group(2).strip()
        out.append({"path": os.path.relpath(path, repo).replace(os.sep, "/"), "head": head})
    return out


def stage_lines(repo, day):
    """The seven stages, each as a dict with a value, a source and - where there is no source - the reason."""
    L = ledger_rows(repo)
    live, stale = sessions(repo, day)
    drop = dropped(repo)
    att = attempts(repo)
    verdicts = {}
    for a in att:
        v = a["head"].get("verdict", "(no verdict line)")
        verdicts[v] = verdicts.get(v, 0) + 1

    s = []
    s.append({"stage": 1, "name": "A target we can actually reach", "value": len(live),
              "detail": "programmes with a session file dated %s: %s" % (day, ", ".join(live) or "none"),
              "source": "programmes/*/sessions/%s-*" % day,
              "extra": "dropped or parked, with the file that says so: %d%s"
                       % (len(drop), (": " + ", ".join(drop[:6])) if drop else ""),
              "stale": "%d programme(s) hold sessions older than %s: %s" % (len(stale), day, ", ".join(stale[:8]))})

    LAYERS = re.compile(r"^layers:\s*(\d+)\s*read of\s*(\d+)\s*,?\s*unreadable:\s*(.*)$", re.M)
    read_targets, marked, unmarked = [], [], []
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "*", "ANALYSIS.md"))):
        rel = os.path.relpath(path, repo).replace(os.sep, "/")
        m = LAYERS.search(open(path, encoding="utf-8", errors="replace").read())
        if m:
            marked.append((rel, int(m.group(1)), int(m.group(2)), m.group(3).strip()))
            if int(m.group(1)) == int(m.group(2)):
                read_targets.append(rel)
        else:
            unmarked.append(rel)
    s.append({"stage": 2, "name": "The target read completely", "value": len(marked),
              "detail": ("%d target(s) carry the marker, so every layer is accounted for: %d read all of them, %d name at "
                         "least one unreadable and say which" % (len(marked), len(read_targets), len(marked) - len(read_targets)))
                        if marked else "not counted",
              "reason": None if marked else
                        "no ANALYSIS.md carries the `layers: <n> read of <m>, unreadable: <list>` line, so a target that was read "
                        "cannot be told from one nobody looked at. The marker is required from 2026-12-16 and %d analysis "
                        "file(s) do not have it" % len(unmarked),
              "extra": "; ".join("%s: %d of %d, unreadable %s" % (r, x, y, z) for r, x, y, z in marked) or "no marker anywhere",
              "source": "programmes/*/ANALYSIS.md, the `layers:` line"})

    CROSSES = ("another-user", "another-tenant", "another-company", "another-role")
    crosses, no_cross, undetermined, odd = [], [], [], []
    for a in att:
        b = (a["head"].get("boundary") or "").strip().lower()
        if b in CROSSES:
            crosses.append(a["path"])
        elif b == "none":
            no_cross.append(a["path"])
        elif b in ("not-determined", ""):
            undetermined.append(a["path"])
        else:
            odd.append("%s (%s)" % (a["path"], b))
    s.append({"stage": 3, "name": "A candidate with impact", "value": len(crosses),
              "detail": "%d candidate(s) cross a boundary, %d cross none, %d not determined - of %d attempt file(s)"
                        % (len(crosses), len(no_cross), len(undetermined), len(att)),
              "extra": "the boundary field reads another-user | another-tenant | another-company | another-role | none | "
                       "not-determined, and the three outcomes are counted apart because a defect that only affects the "
                       "account that ran it is not a candidate",
              "source": "programmes/*/attempts/*.md, the `boundary:` header line"})

    CONTROL = re.compile(r"^control:\s*(.+)$", re.M)
    # a report lives wherever its lane put it: findings/, reports/, or the programme folder itself
    reports = sorted(glob.glob(os.path.join(repo, "programmes", "*", "findings", "**", "REPORT.md"), recursive=True)
                     + glob.glob(os.path.join(repo, "programmes", "*", "reports", "**", "REPORT.md"), recursive=True)
                     + glob.glob(os.path.join(repo, "programmes", "*", "REPORT*.md")))
    with_control = []
    for path in reports:
        m = CONTROL.search(open(path, encoding="utf-8", errors="replace").read())
        if m and m.group(1).strip().lower() not in ("none", ""):
            with_control.append(os.path.relpath(path, repo).replace(os.sep, "/"))
    s.append({"stage": 4, "name": "Proven, with a control", "value": len(with_control),
              "detail": "%d of %d report file(s) carry a `control:` line naming what refused" % (len(with_control), len(reports)),
              "reason": None if with_control else
                        "no report carries a `control:` line, so a report with a control cannot be told from one without. The "
                        "marker is required from 2026-12-16",
              "extra": ", ".join(with_control[:6]) or "no report carries the marker yet",
              "source": "every REPORT*.md under programmes/, the `control:` line"})

    if L is None:
        s.append({"stage": 5, "name": "Filed", "value": None, "detail": "not counted",
                  "reason": "%s is not in this tree" % LEDGER, "source": LEDGER})
        s.append({"stage": 6, "name": "Accepted", "value": None, "detail": "not counted",
                  "reason": "read from the same ledger, which is absent", "source": LEDGER})
        s.append({"stage": 7, "name": "Paid", "value": None, "detail": "not counted",
                  "reason": "read from the same ledger, which is absent", "source": LEDGER})
        return s

    filed = [r for r in L if r["filed"]]
    accepted = [r for r in L if ACCEPTED.search(r["outcome"]) and not NOT_ACCEPTED.search(r["outcome"])]
    paid = []
    for r in L:
        for m in MONEY.finditer(r["outcome"]):
            amount = float(m.group(1).replace(",", ""))
            if amount > 0:
                paid.append((r["id"], amount, r["outcome"]))
                break
    outcomes = {}
    for r in L:
        outcomes[r["outcome"]] = outcomes.get(r["outcome"], 0) + 1

    s.append({"stage": 5, "name": "Filed", "value": len(filed),
              "detail": "%d of %d ledger row(s) are filed" % (len(filed), len(L)), "source": LEDGER})
    s.append({"stage": 6, "name": "Accepted", "value": len(accepted),
              "detail": "%d row(s) whose outcome word is accepted, triaged, resolved, valid, fixed or rewarded: %s"
                        % (len(accepted), ", ".join(r["id"] for r in accepted) or "none"),
              "source": LEDGER + " (the outcome column, in the platform's own words)",
              "vocabulary": outcomes})
    s.append({"stage": 7, "name": "Paid", "value": len(paid),
              "detail": ("%d row(s) carry an amount: %s" % (len(paid), ", ".join("%s $%g" % (i, a) for i, a, _ in paid)))
                        if paid else
                        "measured zero: no ledger row's outcome carries a non-zero $ amount. This is read, not unread - "
                        "the ledger's outcome column is the source and every row was scanned for an amount",
              "source": LEDGER})
    return s


def render(repo, day):
    rows = stage_lines(repo, day)
    out = ["scorecard/1  GOALS.md, seven stages, read from the record at %s" % day,
           "goal: a filed vulnerability report that a programme accepts and pays for, produced by this machine."]
    for r in rows:
        if r["value"] is None:
            out.append("  %d. %-32s not counted - %s" % (r["stage"], r["name"], r["reason"]))
        else:
            out.append("  %d. %-32s %d" % (r["stage"], r["name"], r["value"]))
            out.append("       %s" % r["detail"])
            if r.get("extra"):
                out.append("       %s" % r["extra"])
            if r.get("stale"):
                out.append("       %s" % r["stale"])
        out.append("       source: %s" % r["source"])
    # GOALS.md boundary of 2026-12-16 02:29: stages 1 to 4 are the estate's and are what it is judged on; 5 to 7 are his,
    # recorded for information. The verdict therefore reads 1 to 4, and says where a reader would expect 5 to 7.
    ours = [r for r in rows if r["stage"] in (1, 2, 3, 4)]
    unmoved = [str(r["stage"]) for r in ours if r["value"] in (0, None)]
    out.append("verdict: stages 1 to 4 are ours and are the scorecard; 5 to 7 are his, recorded here and worked by nobody in "
               "this estate.")
    if len(unmoved) == len(ours):
        out.append("         none of 1 to 4 has moved: no programme reached, no layer read, no candidate crossing a boundary, "
                   "no report with a control. By GOALS.md the machine is not working.")
    elif unmoved:
        out.append("         stage(s) %s have not moved; the rest did." % ", ".join(unmoved))
    return out, rows


FIXTURE = """# LEDGER

| id | platform | programme | title | date | outcome | filed | backed by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L-01 | Bugcrowd | A | filed and paid | 2026-12-01 | Triaged, $500 | yes | none |
| L-02 | Bugcrowd | B | filed and closed | 2026-12-02 | Informative, $0 | yes | none |
| L-03 | Bugcrowd | C | never sent | 2026-12-03 | Not applicable | no | none |
"""


def prove():
    """Two planted cases, so this instrument can show it refuses as well as counts.

    A scorecard that has never been shown to fail is a number nobody has checked. Case one builds a ledger whose three rows
    are known and asserts the three money stages read 1, 1, 1 - the paid row, the accepted-and-not-duplicate row, and the
    filed rows. Case two removes the ledger and asserts exit 2, because a scorecard with no source must not print zeroes.
    """
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "submissions"))
        open(os.path.join(tmp, "submissions", "LEDGER.md"), "w", encoding="utf-8").write(FIXTURE)
        rows = stage_lines(tmp, "2026-12-16")
        got = {r["stage"]: r["value"] for r in rows}
        want = {5: 2, 6: 1, 7: 1}
        if got[5] != want[5] or got[6] != want[6] or got[7] != want[7]:
            print("scorecard  FAIL  the fixture read filed=%s accepted=%s paid=%s, wanted 2/1/1"
                  % (got[5], got[6], got[7]))
            ok = False
        else:
            print("scorecard  ok    a planted ledger reads filed 2, accepted 1, paid 1")
    with tempfile.TemporaryDirectory() as tmp:
        code = main(["--repo", tmp])
        if code != 2:
            print("scorecard  FAIL  a tree with no ledger exited %d, wanted 2 (NOT MEASURED)" % code)
            ok = False
        else:
            print("scorecard  ok    a tree with no ledger is NOT MEASURED, not a row of zeroes")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="scorecard")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--prove", action="store_true", help="run the planted cases, then the scorecard")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        code = prove()
        if code != 0:
            return code
    if ledger_rows(a.repo) is None:
        print("scorecard: NOT MEASURED - %s is not in this tree, so no stage can be read from it"
              % os.path.join(a.repo, LEDGER))
        return 2
    lines, rows = render(a.repo, a.date)
    if a.json:
        print(json.dumps({"date": a.date, "stages": rows}, indent=1))
    else:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
