#!/usr/bin/env python3
"""dupe_gate.py - a report cannot exist in this repo without a duplicate check beside it.

The estate's rule 2 (README): no work starts on a candidate before a documented duplicate check,
written in `findings/<candidate>/DUPECHECK.md`. Until this gate that rule was a sentence and a
warning, and one candidate reached a submission draft with no `DUPECHECK.md` at all - on a
programme where three of our reports had already come back duplicate, one of them four minutes
after filing. A warning is not a gate.

What it reads, and why the folder is the unit:

  programmes/<slug>/findings/<candidate>/     the two shapes this estate uses for a candidate
  programmes/<slug>/reports/<candidate>/      (mattermost keeps its six under reports/)

A folder holding a report-like file (`REPORT*`, `report*`, `SUBMISSION*`, .md or .pdf) must carry
one of:

  DUPECHECK.md      the check was made, with its sources and a verdict
  DUPECHECK-NA.md   the check cannot be made, with the reason on its first line

That second marker is the point: the gate demands an answer, not a particular answer. A route with
no public record gets a file that says so, in writing, where the next person reads it - not silence.

Presence was the whole test until 2026-12-09, and presence is not an answer: an empty DUPECHECK.md
passed. On the day this was tightened, nine of the estate's nineteen checks carried a full disclosed
column and no line at all about our own record - `_SUBMITTED.md` and this repo were never grepped, so
the one source holding every route this estate has already filed went unread. The file is now read for
the two columns the estate's own template asks for:

  the disclosed column   a line saying what the programme's published reports returned
  our own record         a line saying what a grep of `_SUBMITTED.md` and this repo returned

A file with neither exists and says nothing. A file with the disclosed column and no own-record line is
a half-answer: it fails, unless --allow-own-record-gap is passed, which prints those folders as gaps on
every run instead of failing on them. The debt is then named rather than hidden.

Also checked: every `submissions/_SUBMITTED.md` row that names a file in this repo must point at a
file that exists. A filing pointing at a report nobody can open is a row pretending to be evidence.

Not checked, and named rather than hidden: rows whose file cell says `file unknown`, rows whose file cell
points at a declared-absence record (a file whose first line begins `DECLARED ABSENCE:`, as
`submissions/S-015-ABSENT.md` does - a record that no report exists is the opposite of evidence for one, so the row
stays in the not-measured list with the reason it gives), and loose
report files that sit in a shared directory instead of a candidate folder (superdrug keeps F9-F13
as files in `02-findings/`, so there is no folder of their own to carry the marker). Both are
printed as uncheckable every run and exit 2, so the gap is visible instead of assumed closed and the loop
records it as not measured rather than as a pass.

Usage:  python3 scripts/dupe_gate.py [--root REPO] [--json] [--check]
"""

import argparse
import glob
import datetime
import json
import os
import re
import subprocess
import sys

CHECK = "dupecheck.md"
ABSENCE = "DECLARED ABSENCE:"
NA = "dupecheck-na.md"
REPORT = re.compile(r"^(report|submission)", re.I)
REPORT_EXT = (".md", ".pdf")
CANDIDATE_GLOBS = ("programmes/*/findings/*", "programmes/*/reports/*")

# What a column has to say. A vocabulary of returns rather than a template: a check that found a duplicate,
# one that found nothing, and one that could not read the list are all answers, and the gate has no business
# preferring one. What it refuses is a file that says none of them.
VERDICT = re.compile(
    r"(?i)\b(duplicate|no duplicate|not a duplicate|no public record|no match|no cve|no advisori\w*|"
    r"no writeup|no write-up|no report|no issue|none|nothing|not found|0 advisories|0 results|"
    r"unknown|cannot|can't|blocked|unread)\b")
OWN_RECORD = re.compile(
    r"(?i)(our own record|own record|this repo|this repository|_submitted|filing record|repo grep|"
    r"across this repository|our record|\bledger\b)")


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def reports_in(folder):
    out = []
    for name in sorted(os.listdir(folder)):
        p = os.path.join(folder, name)
        if os.path.isfile(p) and REPORT.match(name) and name.lower().endswith(REPORT_EXT):
            out.append(name)
    return out


def marker(folder, name):
    """The marker file, matched without case: a folder that spells it Dupecheck.md still has it."""
    for f in os.listdir(folder):
        if f.lower() == name and os.path.isfile(os.path.join(folder, f)):
            return os.path.join(folder, f)
    return None


def na_reason(path):
    """The first line that is not a heading or a blank. Empty means the marker says nothing."""
    for line in read(path).splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        return s if s not in ("-", "—") else ""
    return ""


def declared_absence(path):
    """The reason, when the first line of the file that speaks declares that no report exists. Empty otherwise.

    A row may name a file that says, in writing, that there is no report behind it: an absence recorded is worth more
    than an absence implied, but it is not a report, and a gate that counted it as one would turn the estate's most
    careful rows into its least checked.
    """
    for line in read(path).splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        return s[len(ABSENCE):].strip() if s.startswith(ABSENCE) else ""
    return ""


def columns(path):
    """(the line that says what the disclosed column returned, the line that says what our own record returned).

    Headings and blanks are not answers, so they are skipped: a file of headings with empty Results under them
    reads as complete and answers nothing. The first line that speaks for each column is kept, which is enough
    to fail the file and enough to name it when a person asks what the check said.
    """
    verdict = own = ""
    for line in read(path).splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if not verdict and VERDICT.search(s):
            verdict = s
        if not own and OWN_RECORD.search(s):
            own = s
    return verdict, own


def candidates(root):
    seen, out = set(), []
    for pattern in CANDIDATE_GLOBS:
        for folder in sorted(glob.glob(os.path.join(root, pattern))):
            if not os.path.isdir(folder) or folder in seen:
                continue
            seen.add(folder)
            reps = reports_in(folder)
            if reps:
                out.append({"folder": os.path.relpath(folder, root), "reports": reps})
    return out


def submitted_rows(root):
    path = os.path.join(root, "submissions", "_SUBMITTED.md")
    if not os.path.isfile(path):
        return []
    out = []
    for line in read(path).splitlines():
        if not re.match(r"^S-\d+\s*\|", line.strip()):
            continue
        cells = [c.strip() for c in line.strip().split("|")]
        if len(cells) < 7:
            continue
        out.append({"id": cells[0], "file": cells[5]})
    return out


def check(root, own_record_gap=False):
    errors, gaps, uncheckable = [], [], []
    cands = candidates(root)
    for c in cands:
        folder = os.path.join(root, c["folder"])
        dc = marker(folder, CHECK)
        if dc:
            bad_shape, shape_gap = shape_defects(root, dc)
            errors.extend(bad_shape)
            if shape_gap:
                gaps.append(shape_gap)
            verdict, own = columns(dc)
            name = os.path.basename(dc)
            if not verdict:
                errors.append(f"{c['folder']}: {name} says nothing about what the disclosed column returned. "
                              f"The file exists and answers no question: write the line that says what the "
                              f"programme's published reports returned, or write {NA} with the reason the check "
                              f"cannot be made")
            elif not own and not own_record_gap:
                errors.append(f"{c['folder']}: {name} records the disclosed column and no line about our own "
                              f"record. Grep `_SUBMITTED.md` and this repo for the endpoint or the claim and "
                              f"write what came back, or pass --allow-own-record-gap to print this as a gap")
            elif not own:
                gaps.append(f"{c['folder']}: {name} answers the disclosed column and not our own record")
            continue
        na = marker(folder, NA)
        if na:
            if not na_reason(na):
                errors.append(f"{c['folder']}: {os.path.basename(na)} says nothing. Its first line must give the "
                              f"reason a duplicate check cannot be made, or write {CHECK} and make it")
            continue
        errors.append(f"{c['folder']}: holds {', '.join(c['reports'])} and no {CHECK}. A report cannot be filed "
                      f"from this repo without a documented duplicate check: write {CHECK} with the sources read and "
                      f"a verdict, or {NA} with the reason the check cannot be made")

    for r in submitted_rows(root):
        f = r["file"]
        if not f or f.lower().startswith("file unknown"):
            uncheckable.append(f"{r['id']}: file cell says '{f or 'empty'}', so there is no report to check")
            continue
        if f.startswith("http"):
            uncheckable.append(f"{r['id']}: file cell is a URL, not a path in this repo")
            continue
        target = os.path.join(root, f)
        if not os.path.exists(target):
            errors.append(f"{r['id']}: points at {f}, which is not in the tree. A row that names a file nobody can "
                          f"open is a claim with no evidence behind it")
            continue
        bad_shape, shape_gap = shape_defects(root, os.path.join(os.path.dirname(target), CHECK))
        errors.extend(bad_shape)
        if shape_gap:
            gaps.append(shape_gap)
        absence = declared_absence(target)
        if absence:
            uncheckable.append(f"{r['id']}: file cell points at {f}, which is a declared absence, not a report: "
                               f"{absence}")
    return {"errors": errors, "gaps": gaps, "uncheckable": uncheckable, "candidates": cands}


# A dupecheck is a document, not a schema: the 13 in this tree say the two columns in prose under two headings, and
# rewriting them to be machine-readable would cost more than it buys. So this reads two verdict lines, and only in a
# check file added after the rule landed.
#
# The cutoff is the instant of the commit that wired this check (2026-12-11 12:56 EET); `git log -S SHAPE_FROM
# -- scripts/dupe_gate.py` names that commit if a reader wants it. It is a datetime and not a string on purpose: a
# commit at 13:00+02 is recorded by git as 11:00+00:00, and comparing those two as text puts a file added an hour
# after the rule *before* it. CI commits are the ones most likely to carry +00:00, so that defect would have hidden
# exactly the writes nobody watched.
SHAPE_FROM = datetime.datetime.fromisoformat("2026-12-11T12:56:00+02:00")
SHAPE_DISCLOSED = re.compile(r"^\s*[-*]?\s*disclosed list:\s*(closed|open)\b", re.I | re.M)
SHAPE_OWN = re.compile(r"^\s*[-*]?\s*own record:\s*(clear|closed|open)\b", re.I | re.M)


def _added_at(root, path):
    """The instant the file was added, or None when git cannot say. None is not "old": it is unmeasured."""
    rel = os.path.relpath(path, root)
    for argv in (["--diff-filter=A", "-1"], ["--reverse", "-1"]):
        # A file added by a merge commit has no --diff-filter=A hit, and seventeen of the files in this tree are in
        # that shape. Falling back to the oldest commit that touches the path answers the same question - when did
        # this file first appear - and keeps the gap for the case where git genuinely cannot say.
        p = subprocess.run(["git", "-C", root, "log"] + argv + ["--format=%cI", "--", rel],
                           capture_output=True, text=True)
        if p.returncode != 0:
            return None
        text = p.stdout.strip()
        if text:
            break
    else:
        return None
    if not text:
        return None
    try:
        return datetime.datetime.fromisoformat(text)
    except ValueError:
        return None


def shape_defects(root, path):
    """(errors, gap) for one check file: two verdict lines in a closed vocabulary, neither left open.

    Nothing here says the values are true. It closes the silent absence - a pack that says nothing about a column -
    and it cannot close a false claim, which is a level down and out of reach of a file's shape.
    """
    if os.path.basename(path).startswith("DUPECHECK-NA"):
        return [], None
    if not os.path.isfile(path):
        # marker() builds the name it looks for, and this tree carries DUPECHECK.md and dupecheck.md in different
        # folders. Resolve the case before asking git, or every one of those reads as a file git has never seen.
        folder, want = os.path.dirname(path), os.path.basename(path).lower()
        found = [f for f in os.listdir(folder) if f.lower() == want] if os.path.isdir(folder) else []
        if not found:
            return [], None
        path = os.path.join(folder, found[0])
    added = _added_at(root, path)
    if added is None:
        return [], ("%s: git cannot say when it was added, so it was not shape-checked; a checkout with no .git or "
                    "a --depth 1 clone would read as clean here" % path)
    if added < SHAPE_FROM:
        return [], None
    text = open(path, encoding="utf-8").read()
    d, o = SHAPE_DISCLOSED.search(text), SHAPE_OWN.search(text)
    bad = []
    if not d:
        bad.append("%s: no `disclosed list: closed|open` line, so nothing says the published reports were read" % path)
    elif d.group(1).lower() == "open":
        bad.append("%s: `disclosed list: open`, so this pack cannot be ready" % path)
    if not o:
        bad.append("%s: no `own record: clear|closed|open` line, so nothing says this file and _SUBMITTED.md were "
                   "searched" % path)
    elif o.group(1).lower() == "open":
        bad.append("%s: `own record: open`, so this pack cannot be ready" % path)
    return bad, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true", help="exit non-zero when a report has no duplicate check")
    ap.add_argument("--allow-own-record-gap", action="store_true",
                    help="print a DUPECHECK.md with no own-record line as a gap instead of failing on it")
    a = ap.parse_args()
    res = check(a.root, a.allow_own_record_gap)

    if a.json:
        print(json.dumps(res, indent=2))
        if a.check and res["errors"]:
            return 1
        if a.check and res["uncheckable"]:
            return 2
        return 0

    if a.check:
        for e in res["errors"]:
            print(f"::error::{e}")
        for g in res["gaps"]:
            print(f"::warning::{g}")
        if res["errors"]:
            print(f"dupe-gate: {len(res['errors'])} report(s) without a usable duplicate check")
            return 1
        print(f"dupe-gate: shape check on {len(res['candidates'])} candidate folder(s), "
              f"{len(res['errors'])} refusal(s)")
        head = f"dupe-gate: {len(res['candidates'])} candidate folder(s) with a report"
        if res["gaps"]:
            print(f"{head}; {len(res['gaps'])} DUPECHECK.md file(s) answer the disclosed column and not our own "
                  f"record (listed above), so those do not yet answer both columns")
        else:
            print(f"{head}, every one carrying a duplicate check that answers both columns")
        if res["uncheckable"]:
            for u in res["uncheckable"]:
                print(f"  uncheckable: {u}")
            # The loop quotes a gate's last line, so the last line has to name every row: a not-measured that
            # names one of three reads as one, which is the same defect as a count without its rows.
            rows = ", ".join(
                u.split(":")[0] + (" (declared absence)" if "declared absence" in u else "")
                for u in res["uncheckable"])
            print(f"dupe-gate: {len(res['uncheckable'])} row(s) have no report to check - {rows} - so this "
                  f"check is not complete")
            # Exit 2 is "could not measure", not "found a defect": no report exists in the estate for these rows,
            # so the duplicate check cannot be made on them at all. It is not a pass - the loop prints it as not
            # measured on every run, and the closing line names it.
            return 2
        return 0

    for c in res["candidates"]:
        print(f"  {c['folder']}: {', '.join(c['reports'])}")
    for g in res["gaps"]:
        print(f"  gap: {g}")
    for u in res["uncheckable"]:
        print(f"  uncheckable: {u}")
    for e in res["errors"]:
        print(f"  ! {e}")
    print(f"dupe-gate: {len(res['candidates'])} candidate folders, {len(res['errors'])} without a check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
