#!/usr/bin/env python3
"""Measure the estate: errors, problems, progress, proof, needs, and one number per week.

Every number is computed from this repository or from the CI history, never typed in.
A source that is missing prints `not measured` and the thing it would need, because a
guess is worse than a hole: a hole can be closed, a guess cannot be caught.

    python3 scripts/measure.py --repo .            # print the whole measurement
    python3 scripts/measure.py --repo . --write    # print it and write _shared/MEASURE.md

Deterministic by construction: the same tree and the same CI history give the same
bytes, so the workflow that regenerates the file on every push converges instead of
committing its own noise. Two things are excluded on purpose, and both are named in
the output: commits whose subject starts with `measure:`, and runs of the `measure`
workflow. Without that, the instrument would measure itself forever.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

OUT_PATH = "_shared/MEASURE.md"
SELF_COMMIT_PREFIX = "measure:"
SELF_WORKFLOW = "measure"

# ----------------------------------------------------------------------------- helpers


def not_measured(name, needs):
    return {"ok": False, "name": name, "needs": needs}


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def cells(line):
    """Split a markdown table row on pipes that are not inside a code span.

    The index linter exists because a raw pipe inside a code span shifted a whole
    row; the same trap would shift a measurement, so the splitter respects backticks.
    """
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    out, cur, tick = [], [], False
    for ch in s:
        if ch == "`":
            tick = not tick
            cur.append(ch)
        elif ch == "|" and not tick:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return [c.strip() for c in out]


def is_separator(line):
    return bool(re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", line.strip())) and "-" in line


def tables(text):
    """Yield (header_cells, [row_cells...]) for every markdown table in text."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            header = cells(lines[i])
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if not is_separator(lines[j]):
                    rows.append(cells(lines[j]))
                j += 1
            yield header, rows
            i = j
        else:
            i += 1


def col(header, *needles):
    for idx, name in enumerate(header):
        low = name.lower()
        if all(n in low for n in needles):
            return idx
    return None


def cell_at(row, idx, default=""):
    if idx is None or idx >= len(row):
        return default
    return row[idx].strip()


def empty(cell):
    return cell.strip().strip("`").strip() in ("", "-", "--", "—", "–", "n/a", "N/A", "none", "None")


def truncate(text, n=120):
    text = re.sub(r"\s+", " ", text.replace("`", "")).strip()
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def git(repo, *args):
    try:
        out = subprocess.run(
            ["git", "-C", repo] + list(args),
            capture_output=True, text=True, timeout=300,
        )
        if out.returncode != 0:
            return None
        return out.stdout
    except (OSError, subprocess.SubprocessError):
        return None


# ------------------------------------------------------------------- git history


def load_commits(repo):
    """Every commit except this instrument's own regenerations: (sha, date, subject, files)."""
    raw = git(repo, "log", "--reverse", "--name-only", "--pretty=format:@@%H\x1f%aI\x1f%s")
    if raw is None:
        return not_measured("git history", "a git checkout with history (`fetch-depth: 0`)")
    commits, cur = [], None
    for line in raw.splitlines():
        if line.startswith("@@"):
            sha, iso, subject = (line[2:].split("\x1f") + ["", ""])[:3]
            cur = {"sha": sha, "date": iso[:10], "subject": subject, "files": []}
            commits.append(cur)
        elif line.strip() and cur is not None:
            cur["files"].append(line.strip())
    return {"ok": True, "commits": [c for c in commits if not c["subject"].startswith(SELF_COMMIT_PREFIX)]}


def lane_of(subject):
    m = re.match(r"^([a-z][a-z0-9-]*)(?:\(([^)]+)\))?:\s", subject)
    if m:
        return (m.group(2) or m.group(1)).lower()
    return "unscoped"


# ------------------------------------------------------------------ 1. errors


def load_failure_log(repo):
    text = read(os.path.join(repo, "_shared/FAILURE-LOG.md"))
    if text is None:
        return not_measured("_shared/FAILURE-LOG.md", "the failure log at _shared/FAILURE-LOG.md")
    # Every table in the file that carries both columns, not the first one only: a lane that appends its block of
    # prose between two runs of rows splits the table, and the first version of this reader then counted 21 of 36
    # rows while the newest fourteen - including the day's - were invisible to the only thing that reads them. A
    # log whose consumer reads half of it is worse than an unread log, because the count it prints looks whole.
    rows = []
    for header, body in tables(text):
        if col(header, "failure") is None or col(header, "guard") is None:
            continue
        ci_failure, ci_guard, ci_status = col(header, "failure"), col(header, "guard"), col(header, "status")
        for row in body:
            failure = cell_at(row, ci_failure)
            if empty(failure):
                continue
            guard = cell_at(row, ci_guard)
            status = cell_at(row, ci_status).lower()
            if "no guard" in status:
                kind = "nothing"
            elif "partial" in status:
                kind = "partial"
            elif guard and ("scripts/" in guard or ".github/workflows" in guard):
                kind = "gate"
            else:
                kind = "rule"
            rows.append({"failure": truncate(failure, 80), "guard": guard, "status": status, "caught_by": kind})
    # Refuse rather than report a count over part of the file. A row line that sits outside any table carrying the
    # failure and guard columns is a row this reader cannot see, and on 2026-12-10 fourteen of them did: a lane's
    # prose block split the table and the newest rows became text with pipes in it. A number computed over the part
    # a reader happened to reach is worse than no number, because it reads as the whole.
    lines = text.splitlines()
    outside = []
    for i, line in enumerate(lines):
        s = line.lstrip()
        if not s.startswith("|") or is_separator(line):
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if is_separator(nxt):
            continue  # a header row
        outside.append(i + 1)
    if len(outside) != len(rows):
        return not_measured(
            "_shared/FAILURE-LOG.md",
            "%d row line(s) that sit outside any table carrying the failure and guard columns, the first at line %d - "
            "the log was read in part, and a count over part of a file reads as the whole" % (
                len(outside) - len(rows), outside[len(rows)] if len(outside) > len(rows) else outside[-1]))
    return {"ok": True, "rows": rows}


def load_corrections(repo):
    """His corrections: the errors that reached him, which is the 'after' number."""
    text = read(os.path.join(repo, "_shared/OWNER-CORRECTIONS.md"))
    if text is None:
        return not_measured("_shared/OWNER-CORRECTIONS.md", "the corrections log at _shared/OWNER-CORRECTIONS.md")
    parts, current = {}, "head"
    for line in text.splitlines():
        if line.startswith("# "):
            if "الجزء الأول" in line:
                current = "projects"
            elif "الجزء الثاني" in line:
                current = "machinery"
            elif "الجزء الثالث" in line:
                current = "wants"
            elif "الجزء الرابع" in line:
                current = "changed"
            elif "البلوكرات" in line:
                current = "blockers"
            elif "التغطية" in line:
                current = "coverage"
            else:
                current = "other"
            parts.setdefault(current, [])
        parts.setdefault(current, []).append(line)

    def count(name):
        return sum(1 for ln in parts.get(name, []) if re.match(r"^\s*[-*]\s*\*\*تصحيحه", ln))

    wants = [ln for ln in parts.get("wants", []) if ln.lstrip().startswith("|") and not is_separator(ln)]
    not_done = [ln for ln in wants if "مش لاقي" in ln]
    blockers = [ln for ln in parts.get("blockers", []) if re.match(r"^\s*\d+\.\s", ln)]
    return {
        "ok": True,
        "corrections": count("projects") + count("machinery"),
        "by_part": {"projects": count("projects"), "machinery": count("machinery")},
        "wants": max(0, len(wants) - 1),
        "wants_not_shown_done": len(not_done),
        "blockers": len(blockers),
        "blocker_lines": [truncate(b, 100) for b in blockers],
    }


def load_ci(repo):
    """CI history from the Actions API. Needs a token: in Actions it is github.token."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    slug = os.environ.get("GITHUB_REPOSITORY")
    if not token or not slug:
        return not_measured(
            "CI history",
            "GITHUB_TOKEN and GITHUB_REPOSITORY in the environment, and `actions: read` on the job "
            "(the workflow supplies both; running locally without them reads nothing)",
        )
    api = "https://api.github.com/repos/%s" % slug
    head = {
        "Authorization": "Bearer %s" % token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "measure.py",
    }

    def get(url):
        req = urllib.request.Request(url, headers=head)
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))

    try:
        runs = get(api + "/actions/runs?per_page=100")["workflow_runs"]
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError, KeyError) as exc:
        return not_measured("CI history", "a successful call to the Actions API (%s)" % exc)
    runs = [r for r in runs if r.get("name") != SELF_WORKFLOW]
    # a run triggered by a measure commit is not evidence about the estate, and
    # counting it would make every regeneration change the next one.
    runs = [r for r in runs
            if not (r.get('head_commit') or {}).get('message', '').startswith(SELF_COMMIT_PREFIX)]
    red = [r for r in runs if r.get("conclusion") in ("failure", "timed_out")]
    per_workflow = {}
    for r in runs:
        name = r.get("name") or "?"
        per_workflow.setdefault(name, {"total": 0, "red": 0})
        per_workflow[name]["total"] += 1
        if r.get("conclusion") in ("failure", "timed_out"):
            per_workflow[name]["red"] += 1
    steps = {}
    for r in red[:15]:
        try:
            jobs = get(api + "/actions/runs/%s/jobs?per_page=20" % r["id"])["jobs"]
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, KeyError):
            continue
        for job in jobs:
            if job.get("conclusion") not in ("failure", "timed_out"):
                continue
            for step in job.get("steps") or []:
                if step.get("conclusion") in ("failure", "timed_out"):
                    name = step.get("name") or "?"
                    steps[name] = steps.get(name, 0) + 1
    return {"ok": True, "window": len(runs), "red": len(red), "per_workflow": per_workflow,
            "steps": steps, "read_jobs_for": min(len(red), 15)}


# ------------------------------------------------------------------ 2. problems


def load_index(repo):
    text = read(os.path.join(repo, "programmes/_INDEX.md"))
    if text is None:
        return not_measured("programmes/_INDEX.md", "the master index at programmes/_INDEX.md")
    rows = []
    for header, body in tables(text):
        ci_state = col(header, "state")
        ci_blocked = col(header, "blocked")
        if ci_state is None or ci_blocked is None:
            continue
        ci_entry, ci_move = col(header, "entry"), col(header, "move")
        for row in body:
            state = cell_at(row, ci_state).strip("`").lower()
            if state not in ("live", "blocked", "parked", "quiet", "dead", "delivered"):
                continue
            rows.append({"entry": truncate(cell_at(row, ci_entry), 70), "state": state,
                         "reason": cell_at(row, ci_blocked),
                         "move": cell_at(row, ci_move).strip("`").lower()})
    return {"ok": True, "rows": rows}


def load_lane_gaps(repo):
    """Lane-gap material: LANE-GAP files plus the 'weakest point / still open' sections
    other lanes keep in their own file. Found by heading, so a new lane's file is
    picked up without editing this script."""
    base = os.path.join(repo, "_shared")
    if not os.path.isdir(base):
        return not_measured("lane-gap files", "_shared/ with the lane-gap files in it")
    found = []
    for name in sorted(os.listdir(base)):
        if not name.endswith(".md"):
            continue
        text = read(os.path.join(base, name))
        if text is None:
            continue
        heading, items = None, []
        for line in text.splitlines():
            if re.match(r"^#{2,4}\s", line) or re.match(r"^\*\*.{0,90}(still open|not yet closed|blocked).{0,90}\*\*", line, re.I):
                if re.search(r"gap|weakest|still open|not yet closed|blocked|next gap", line, re.I):
                    heading = truncate(line.strip("#* ").strip(), 90)
                    continue
            if heading and re.match(r"^\s*[-*]\s+\S", line):
                body = line.strip()[1:].strip()
                if re.search(r"\bneed|\brequire|\bblocked\b|\bmust\b|waiting|cannot|can't|\bfix\b|\bmissing\b|\bwithout\b|\bopen\b", body, re.I):
                    items.append(truncate(body, 170))
        if name.startswith("LANE-GAP") or items:
            found.append({"file": "_shared/" + name, "heading": heading, "items": items})
    return {"ok": True, "files": found}


def load_build(repo):
    text = read(os.path.join(repo, "_shared/BUILD.md"))
    if text is None:
        return not_measured("_shared/BUILD.md", "the build page at _shared/BUILD.md")
    out = []
    for header, body in tables(text):
        ci_link, ci_state = col(header, "link"), col(header, "state")
        if ci_link is None or ci_state is None:
            continue
        for row in body:
            out.append({"link": cell_at(row, ci_link), "state": cell_at(row, ci_state)})
    return {"ok": True, "links": out}


# ------------------------------------------------------------------ 3. progress


def load_ledgers(repo):
    base = os.path.join(repo, "programmes")
    if not os.path.isdir(base):
        return not_measured("programmes/*/LEDGER.json", "the compiled ledgers")
    out = {}
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name, "LEDGER.json")
        if not os.path.isfile(path):
            continue
        try:
            data = json.loads(read(path) or "{}")
        except ValueError:
            out[name] = {"error": "LEDGER.json is not valid JSON"}
            continue
        cov = data.get("coverage") or {}
        exh = data.get("exhaustion") or {}
        out[name] = {"cells": cov.get("cells"), "terminal": cov.get("terminal"),
                     "percent": cov.get("percent_terminal"), "grid": cov.get("grid"),
                     "verdict": exh.get("verdict") if isinstance(exh, dict) else None}
    return {"ok": True, "programmes": out}


def verdict_history(repo):
    """Terminal cells at each commit that touched a ledger, so 'verdicts reached' is a
    state change and not a commit count."""
    raw = git(repo, "log", "--reverse", "--name-only", "--pretty=format:@@%H\x1f%aI",
              "--", "programmes/*LEDGER.json")
    if raw is None:
        return not_measured("verdict history", "git history that includes programmes/*/LEDGER.json")
    per_day, state, last = {}, {}, 0
    sha, day, touched = None, None, []

    def flush(sha, day, touched):
        nonlocal last
        if not sha or not touched:
            return
        for path in touched:
            blob = git(repo, "show", "%s:%s" % (sha, path))
            if not blob:
                continue
            try:
                cov = json.loads(blob).get("coverage") or {}
            except ValueError:
                continue
            state[path] = cov.get("terminal") or 0
        total = sum(state.values())
        if total != last:
            per_day[day] = per_day.get(day, 0) + (total - last)
            last = total

    for line in raw.splitlines():
        if line.startswith("@@"):
            flush(sha, day, touched)
            head = (line[2:].split("\x1f") + ["", ""])[:2]
            sha, day, touched = head[0], head[1][:10], []
        elif line.strip():
            touched.append(line.strip())
    flush(sha, day, touched)
    return {"ok": True, "per_day": per_day, "total_now": last}


# The programme's own published bands, as read from programmes/mattermost/STATE.md on
# 2026-12-06. Kept here as a constant with its source, not inferred from anything.
BAND_AMOUNTS = {"P1": 2000, "P2": 750, "P3": 300, "P4": 150}


def load_state_bands(repo, slug):
    """The band a lane records for a package, from its own STATE.md IN FLIGHT table.

    This is the only band source. Reading prose for a P-token priced a chart's first row as a
    finding's band: finding-3's filing brief quotes the programme's whole published table
    (P1 $2000 ...), so the reader took P1 and the total read $2600 instead of $900.
    """
    text = read(os.path.join(repo, "programmes", slug, "STATE.md"))
    bands = {}
    if text is None:
        return bands
    for line in text.splitlines():
        mf = re.search(r"reports/([A-Za-z0-9._-]+)", line)
        mb = re.search(r"\bP([1-4])\b", line)
        if mf and mb:
            bands.setdefault(mf.group(1).strip("/."), "P" + mb.group(1))
    return bands


def load_findings(repo):
    """Candidate folders: what exists on disk, and whether a report file is in them."""
    base = os.path.join(repo, "programmes")
    if not os.path.isdir(base):
        return not_measured("finding folders", "programmes/<slug>/findings/ or programmes/<slug>/reports/")
    folders, seen = [], set()
    # Two shapes exist in the tree and both are real: <slug>/findings/<candidate>/ and
    # <slug>/reports/<candidate>/. Reading only the first hid four Mattermost reports that
    # are on disk, so the count said four produced when the tree held eight.
    for slug in sorted(os.listdir(base)):
      state_bands = load_state_bands(repo, slug)
      for sub in ("findings", "reports"):
        fdir = os.path.join(base, slug, sub)
        if not os.path.isdir(fdir):
            continue
        for name in sorted(os.listdir(fdir)):
            path = os.path.join(fdir, name)
            if not os.path.isdir(path):
                continue
            if (slug, name) in seen:
                continue
            seen.add((slug, name))
            try:
                files = sorted(os.listdir(path))
            except OSError:
                continue
            report = [f for f in files
                      if re.match(r"^(report|submission|draft)", f, re.I) and f.lower().endswith((".md", ".txt"))]
            # A proof replays when there is a script that repeats it and a recording that is one
            # continuous take. A folder of screenshots, or an mp4 whose own name says it is a
            # screenshot sequence, is not a replay: the estate ruled that shape out, and counting
            # it here certified an aiven candidate that cannot be replayed.
            band = state_bands.get(name, "")
            argued = ""
            fp = os.path.join(path, "REPORT.md")
            if os.path.isfile(fp):
                try:
                    with open(fp, encoding="utf-8", errors="replace") as fh:
                        rep_head = fh.read(60000)
                except OSError:
                    rep_head = ""
                ma = re.search(r"(?<!not )argue[sd]?[^.]{0,40}?\bP([1-4])\b", rep_head, re.I)
                if ma:
                    argued = "P" + ma.group(1)
            # A proof has two halves and each is reported separately, because they fail for
            # different reasons and a lane can fix one without the other. A recording is either
            # a media file in the folder or a reference to one - VIDEO.md names a Drive-hosted
            # mp4 with its sha256, and this repo records video by reference, not by copy. A name
            # that says screenshot, sequence, stills or slideshow is not a recording of a run.
            media = [f for f in files if f.lower().endswith((".mp4", ".webm", ".mov"))]
            refs = []
            for f in files:
                if not f.lower().endswith((".md", ".txt")):
                    continue
                try:
                    with open(os.path.join(path, f), encoding="utf-8", errors="replace") as fh:
                        body = fh.read(20000)
                except OSError:
                    continue
                if re.search(r"\.(mp4|webm|mov)\b|drive\.google\.com/file/", body, re.I):
                    refs.append(f)
            recording = media or refs
            stitched = [f for f in recording
                        if re.search(r"screenshot|sequence|stills|slideshow", f, re.I)]
            clean_replay = [f for f in recording if f not in stitched]
            repro = [f for f in files if re.match(r"^(repro|poc)\.(sh|py|js|ts|rb)$", f, re.I)]
            if not repro and not clean_replay:
                why = "no repro script and no recording"
            elif not repro:
                why = "a recording but no repro script"
            elif not clean_replay:
                why = ("the recording is a screenshot sequence, not a run" if stitched
                       else "a repro script but no recording of the run")
            else:
                why = ""
            folders.append({"programme": slug, "candidate": name, "report_files": report,
                            "replays": bool(repro and clean_replay),
                            "why_not": why,
                            "band": band,
                            "argued": argued,
                            "dupecheck": any(f.upper().startswith("DUPECHECK") for f in files),
                            "not_a_candidate": any(f.upper().startswith("NOT-A-CANDIDATE") for f in files),
                            "files": len(files)})
    return {"ok": True, "folders": folders}


FILING_RECORD = "_shared/FILING-RECORD-2026-12-06.md"
BOUNCED_RE = re.compile(r"bounced|never received|returned the message|refused the .{0,20}attachment", re.I)
VALID_WORDS = r"(reproduced|fixed|resolved|accepted|valid|awarded|paid)"
# a valid word the row takes back or only hopes for: "not accepted", "never paid",
# "paid nothing", "$5,000 to $15,000 if accepted"
NEGATED_VALID = re.compile(r"\b(not|never|no|un)[\s-]*(yet\s+|been\s+)?" + VALID_WORDS + r"\b|\bunpaid\b|"
                           r"\bpaid\s+(nothing|\$?0\b)|\bnothing\s+paid\b|\bif\s+" + VALID_WORDS + r"\b", re.I)
# a verdict the record states but the mail does not show is not a verdict (register evidence boundary)
UNVERIFIED_RE = re.compile(r"\bunverified\b|\bnot verified\b|not per the mail|per the record, not", re.I)
ACCEPTED_RE = re.compile(r"\b" + VALID_WORDS + r"\b", re.I)
# A payment is a currency amount beside the word. "paid nothing", "$0 as drafted" and
# "no payment recorded" are not payments, and the record has none of either kind.
PAID_RE = re.compile(r"\b(paid|reward(?:ed)?|awarded|bounty)\b[^.|]{0,24}\$\s?\d", re.I)
REPRODUCED_RE = re.compile(r"\breproduc|\bfix(?:ed)?\b|\bverified\b", re.I)


def load_filing(repo):
    """Every report that was actually sent, once, at its first send.

    Read from the filing record, which was reconciled against the mailboxes, not from the
    ledger's filing-date cell: the ledger carried 3 filings while the mail held 16, because
    the ledger only ever recorded what someone remembered to type. A row counts once, at its
    earliest send. A bounced send is not a filing - the programme never received it - and it
    is printed on its own line rather than folded into a week.
    """
    text = read(os.path.join(repo, FILING_RECORD))
    if text is None:
        return not_measured("the filing record", "`%s`, reconciled against the mailboxes" % FILING_RECORD)
    rows = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3:
            continue
        rid = cells[0].strip("`").strip()
        if not re.match(r"^[A-Z]{1,2}-\d+$", rid):
            continue
        joined = " ".join(cells)
        row = rows.setdefault(rid, {"id": rid, "filed": "", "accepted": False, "bounced": False,
                                  "unverified": False, "paid": False, "reproduced": False})
        for cell in cells[1:5]:
            m = re.match(r"(\d{4}-\d{2}-\d{2})", cell)
            if m and (not row["filed"] or m.group(1) < row["filed"]):
                row["filed"] = m.group(1)
                break
        if UNVERIFIED_RE.search(joined):
            row["unverified"] = True
        positive = NEGATED_VALID.sub(" ", joined)
        if ACCEPTED_RE.search(positive) and not row["unverified"]:
            row["accepted"] = True
            row["paid"] = bool(PAID_RE.search(joined))
            row["reproduced"] = bool(REPRODUCED_RE.search(joined))
        if BOUNCED_RE.search(joined):
            row["bounced"] = True
    return {"ok": True, "rows": list(rows.values())}


def is_filed(status):
    """A row counts as filed only when its own text says it was filed and does not
    take it back. `filed? no - decided not to submit` is not a filing."""
    low = status.lower()
    if re.search(r"filed\?\s*no|not (yet )?filed|decided not to submit|never (been )?sent|not sent", low):
        return False
    return bool(re.search(r"\bfiled\b", low))


def load_submitted(repo):
    text = read(os.path.join(repo, "submissions/_SUBMITTED.md"))
    if text is None:
        return not_measured("submissions/_SUBMITTED.md", "the submitted ledger at submissions/_SUBMITTED.md")
    rows, seen = [], set()
    for line in text.splitlines():
        if line.count("|") < 5 or is_separator(line):
            continue
        c = cells(line)
        row_id = c[0].strip().strip("`")
        if not re.match(r"^[A-Z]{1,3}-\d+$", row_id):
            continue
        if row_id in seen:
            continue
        seen.add(row_id)
        wide = len(c) > 11
        status = c[6] if wide else c[-1]
        m = re.search(r"(\d{4}-\d{2}-\d{2})", status)
        if wide:
            # The 12-column shape: a filing is a date on the row, and an acceptance is
            # what the programme said, not what we hope it said. Neither is read from a
            # phrase in the status cell any more, so a row cannot claim either by wording.
            filing_date = c[7].strip()
            answer = c[9].strip()
            filed_row = bool(re.match(r"^\d{4}-\d{2}-\d{2}$", filing_date))
            accepted_row = (bool(answer) and answer != "-"
                            and bool(re.search(r"accept|triaged|paid|resolved|reward", answer, re.I))
                            and not re.search(r"not accepted|out of scope|informative|"
                                              r"closed, outcome not stated", answer, re.I))
        else:
            filing_date = answer = ""
            filed_row, accepted_row = is_filed(status), False
        rows.append({"id": row_id, "asset": c[1] if len(c) > 1 else "",
                     "what": c[3] if len(c) > 3 else "", "status": status,
                     "filed": filed_row, "accepted": accepted_row,
                     "filing_date": filing_date,
                     "programme": c[8].strip() if wide else "",
                     "answer": answer,
                     "assigned": c[10].strip() if wide else "",
                     "date": m.group(1) if m else ""})
    return {"ok": True, "rows": rows}


# --------------------------------------------------------------------- 5. needs


NEED_RULES = [
    ("a decision only he can make",
     r"\bhis (read|call|file decision|decision|go-ahead|approval|own|review)\b|\bneeds? his\b|gated on his|with main\b"),
    ("a licence or paid tier we do not hold", r"licen[cs]e|enterprise advanced|paid tier|subscription"),
    ("a date that has to pass", r"until 20\d\d-|restricted until|wait until|opens on"),
    ("a policy or terms question answered",
     r"blocked_by_program_terms|program terms|safe harbour|policy page|out of scope|scope class"),
    ("an account, a connection or a standing we do not have",
     r"\baccount\b|signup|sign-up|registration|tenant|not registered|own connection|signal is|karma"),
    ("a credential or token", r"credential|\btoken\b|secret|vault|api key"),
    ("a reproduction fixture or lab", r"fixture|\blab\b|reproduc|proof of concept|\bpoc\b|declined"),
    ("a duplicate record to check against", r"duplicate|dupecheck|dup-check|dup plan"),
    ("a scope page read before work", r"scope page|scope read|read the scope|scope\.md"),
    ("a route that pays something", r"no money|pays nothing|advisory|\$0|only return"),
    ("something that has to be built or written first",
     r"does not exist|do not exist|never deployed|no tests|not yet in the repo|still in production|missing"),
    ("a person to file it", r"\bfile it\b|\bfiling\b|\bsubmit\b"),
    ("a coverage number that does not exist yet", r"coverage|grid|cells|not enumerated"),
    ("a link that is still a person doing it by hand", r"\bmanual\b|by hand|moved by hand"),
    ("a live or authorised environment", r"live environment|authori[sz]ed environment"),
    ("a store or a launch step", r"delivered to a store|app store|\blaunch\b"),
]


def bucket(text):
    low = text.lower()
    for name, pattern in NEED_RULES:
        if re.search(pattern, low):
            return name
    return "named, but not in a shape this measure can group"


# ---------------------------------------------------------------------- report


def fmt(value):
    return "not measured" if value is None else str(value)


def build(repo):
    commits = load_commits(repo)
    failures = load_failure_log(repo)
    corrections = load_corrections(repo)
    ci = load_ci(repo)
    index = load_index(repo)
    gaps = load_lane_gaps(repo)
    build_page = load_build(repo)
    ledgers = load_ledgers(repo)
    verdicts = verdict_history(repo)
    findings = load_findings(repo)
    submitted = load_submitted(repo)

    folders = findings.get("folders", []) if findings.get("ok") else []
    sub_rows = submitted.get("rows", []) if submitted.get("ok") else []
    idx_rows = index.get("rows", []) if index.get("ok") else []

    ready = [f for f in folders if f["report_files"] and not f["not_a_candidate"]]
    ready_gated = [f for f in ready if f["dupecheck"]]
    filing = load_filing(repo)
    filing_rows = filing.get("rows", []) if filing.get("ok") else []
    sent = [r for r in filing_rows if r["filed"] and not r["bounced"]]
    bounced = [r for r in filing_rows if r["bounced"]]  # a bounced send is not a filing, but it did happen
    unverified_ids = {r["id"] for r in filing_rows if r.get("unverified")}
    filed = sent
    accepted = [r for r in sent if r["accepted"]]
    accepted_paid = [r for r in accepted if r.get("paid")]
    accepted_detail = []
    for r in accepted:
        if r.get("paid"):
            accepted_detail.append("%s, paid" % r["id"])
        elif r.get("reproduced"):
            accepted_detail.append("%s, a vendor-confirmed reproduction and fix that paid nothing" % r["id"])
        else:
            accepted_detail.append("%s, accepted with no payment recorded" % r["id"])
    if not accepted:
        accepted_tail = "Nothing is accepted yet."
    elif accepted_paid:
        accepted_tail = ("%d of the %d record a payment: %s."
                         % (len(accepted_paid), len(accepted), ", ".join(r["id"] for r in accepted_paid)))
    else:
        accepted_tail = ("No programme has accepted a report for a bounty, and no accepted row records a"
                         " payment: the word here means a programme's yes, never money.")

    L = []
    add = L.append

    head_sha, head_date = "unknown", "unknown"
    if commits.get("ok") and commits["commits"]:
        head_sha = commits["commits"][-1]["sha"][:10]
        head_date = commits["commits"][-1]["date"]

    add("# The measurement")
    add("")
    add("Generated by `scripts/measure.py` on every push to `main`. Never edited by hand: a hand edit is")
    add("overwritten by the next run, and the next run is the only thing allowed to say what the numbers are.")
    add("")
    add("Measured at commit `%s` (%s), the newest commit that is not one of this file's own regenerations."
        % (head_sha, head_date))
    add("Where a source is missing the line reads `not measured` and names what it would need. That is a")
    add("result: a hole can be closed, a guess cannot be caught.")
    add("")
    add("One trap, written here because it cost a night: `measure.yml` skips any push whose commit subject")
    add("starts with `measure:`, so that its own regeneration commit cannot start another run. A real change")
    add("to this instrument committed under that prefix therefore stops this file from updating, silently -")
    add("the script moves and the numbers do not. Commit instrument changes with any other prefix")
    add("(`scripts:` and `measure-instrument:` both work) and check the `Measured at commit` line above")
    add("moved before believing any number here.")
    add("")

    import datetime
    by_week = {}
    filed_week = {}
    accepted_week = {}
    for c in (commits.get("commits", []) if commits.get("ok") else []):
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", c["date"]):
            continue
        y, m, d = c["date"].split("-")
        iso = datetime.date(int(y), int(m), int(d)).isocalendar()
        key = "%d-W%02d" % (iso[0], iso[1])
        by_week[key] = by_week.get(key, 0) + 1
    # A week with a filing and no commit still exists: the record of what was sent is the
    # filing record, and a week the estate was quiet is exactly the week worth showing.
    for r in sent:
        y, m, d = r["filed"].split("-")
        iso = datetime.date(int(y), int(m), int(d)).isocalendar()
        key = "%d-W%02d" % (iso[0], iso[1])
        filed_week[key] = filed_week.get(key, 0) + 1
        by_week.setdefault(key, 0)
        if r["accepted"]:
            accepted_week[key] = accepted_week.get(key, 0) + 1

    add("## The number that matters: converted")
    add("")
    add("**CONVERTED = reports filed + reports accepted.** One number per week. It moves only when a person")
    add("files or a programme answers, which is why nothing else in this file can substitute for it.")
    add("")
    add("| week | commits | produced | ready to file | filed | accepted | CONVERTED |")
    add("| --- | --- | --- | --- | --- | --- | --- |")
    for w in (sorted(by_week) or ["no history"]):
        add("| %s | %d | %d | %d | %d | %d | **%d** |" % (
            w, by_week.get(w, 0), len(ready), len(ready_gated),
            filed_week.get(w, 0), accepted_week.get(w, 0),
            filed_week.get(w, 0) + accepted_week.get(w, 0)))
    add("")
    add("**Why this number and not another.** Every other number in this file can be produced without anyone")
    add("outside the estate agreeing with us: cells can be marked terminal, reports can be written, commits can be")
    add("made, and none of it needs a person to decide our work was right. A filed report needed him to act on it,")
    add("and an accepted report needs a programme to agree, so `filed + accepted` is the only count here that")
    add("another party has to ratify. It cannot be inflated from inside the estate, and it is the only number that")
    add("moves when the thing he actually asked for happens. It can only be wrong downwards, when a filing happens")
    add("and nobody writes it into `_SUBMITTED.md`; that is why the wedge line sits under it. He set the standard")
    add("himself, rule 2 in `_shared/OWNER-RULES.md`: money is the only measure of the work, and activity is not")
    add("output. This is the closest thing to money that the record can carry without a payment in it.")
    add("")
    add("`produced` and `ready to file` are states today, not per-week deltas, because the record has one")
    add("week of work in it. `filed` and `accepted` are that week's own filings, not a running total, and a")
    add("week appears when a commit or a filing falls in it, so a quiet week still shows as a row with zeros.")
    add("`filed` counts each report once, at its first send, read from the filing record - the ledger carried")
    add("what someone remembered to type, and the mail carried what was actually sent. A send is not a verified")
    add("filing: some sends still wait for a verdict, and some carry a verdict the mail does not show. "
        + ("One send bounced and is" if len(bounced) == 1
           else "%d sends bounced and are" % len(bounced))
        + " in no week at all: the programme never received it. This is not a claim that")
    add("anything was filed this week. Once the history is longer than the record they become deltas.")
    add("`accepted` in the week table is the same word as in the proof table below. " + accepted_tail)
    add("")
    add("The wedge, which is the whole story today. Reports that exist: **%d**. Passed the estate's own duplicate"
        " gate: **%d**. Rows with a send behind them: **%d**." % (len(ready), len(ready_gated), len(filed)))
    add("")

    # ----------------------------------------------------------------- errors
    add("## 1. Errors")
    add("")
    if failures.get("ok"):
        rows = failures["rows"]
        by = {}
        for r in rows:
            by[r["caught_by"]] = by.get(r["caught_by"], 0) + 1
        add("`_shared/FAILURE-LOG.md` records **%d failures**. How each one is caught now:" % len(rows))
        add("")
        add("| how it is caught now | failures | what that means |")
        add("| --- | --- | --- |")
        add("| a gate that refuses the push | %d | caught before it left the building: a script in CI fails the run |" % by.get("gate", 0))
        add("| a rule a person has to apply | %d | caught after the mistake exists, by someone reading |" % by.get("rule", 0))
        add("| a warning only | %d | a warning is not a gate |" % by.get("partial", 0))
        add("| nothing | %d | nothing fails, so it can happen again |" % by.get("nothing", 0))
        add("")
        add("| failure | caught by |")
        add("| --- | --- |")
        for r in rows:
            label = {"gate": "a gate in CI", "rule": "a written rule",
                     "partial": "a warning", "nothing": "nothing"}[r["caught_by"]]
            add("| %s | %s |" % (r["failure"].replace("|", "\\|"), label))
        add("")
    else:
        add("- the failure log: not measured. Needs %s." % failures["needs"])
        add("")

    if corrections.get("ok"):
        add("**The number that is not about us: %d corrections he had to make** (%d on the projects, %d on the"
            " machinery). Each one is an error that got past the estate and reached him." % (
                corrections["corrections"], corrections["by_part"]["projects"], corrections["by_part"]["machinery"]))
        add("")
    else:
        add("- corrections that reached him: not measured. Needs %s." % corrections["needs"])
        add("")

    if ci.get("ok"):
        add("**CI, this workflow excluded: %d red runs.** The API hands back up to 100 runs, and"
            " this counts what it handed back, not a total: a number that moved every"
            " time a green run finished would make this file commit itself forever." % ci["red"])
        if ci["steps"]:
            add("")
            add("| step that failed | runs |")
            add("| --- | --- |")
            for name, n in sorted(ci["steps"].items(), key=lambda kv: -kv[1]):
                add("| %s | %d |" % (name.replace("|", "\\|"), n))
            add("")
            add("**Sampled, not a census.** The step name is whatever GitHub marked failed, read from at most"
                " %d of the red runs the API returned. It is a clue, not a work queue: the two newest"
                " failures opened by hand failed in the step that commits generated files back to main, on a"
                " rebase conflict, while every guard step in those jobs passed." % ci["read_jobs_for"])
        add("")
    else:
        add("- CI gate and lint failures: not measured. Needs %s." % ci["needs"])
        add("")

    if commits.get("ok"):
        fixes = [c for c in commits["commits"] if re.match(r"^(fix|revert)\b", c["subject"], re.I)]
        seen, repeated = {}, 0
        for c in commits["commits"]:
            key = (c["date"], c["subject"])
            seen[key] = seen.get(key, 0) + 1
            if seen[key] == 2:
                repeated += 1
        add("**%d commits are a correction or a revert** (subject starting `fix` or `revert`)." % len(fixes))
        add("")
        add("**%d subjects are repeated on the same day** by the CI retry loop, which re-commits the same message"
            " when a push is rejected. That is why a commit count is never a progress number here." % repeated)
        add("")

    # --------------------------------------------------------------- problems
    add("## 2. Problems")
    add("")
    if index.get("ok"):
        blocked = [r for r in idx_rows if r["state"] == "blocked"]
        named = [r for r in blocked if not empty(r["reason"])]
        unnamed = [r for r in blocked if empty(r["reason"])]
        his = [r for r in blocked if r["move"] == "his"]
        add("`programmes/_INDEX.md` carries **%d rows**, **%d of them blocked**." % (len(idx_rows), len(blocked)))
        add("")
        add("| | count | what it is |")
        add("| --- | --- | --- |")
        add("| blocked, with a named reason | %d | a fact: the barrier is written down |" % len(named))
        add("| blocked, with nobody's reason | %d | the dangerous kind |" % len(unnamed))
        add("| of the blocked, waiting on him | %d | nothing moves until he decides |" % len(his))
        add("")
        if unnamed:
            add("Blocked with no reason recorded, which is the list to fix first:")
            add("")
            for r in unnamed:
                add("- %s" % r["entry"])
            add("")
        add("| blocked item | named reason | whose move |")
        add("| --- | --- | --- |")
        for r in blocked:
            add("| %s | %s | %s |" % (r["entry"],
                                      truncate(r["reason"], 110) if not empty(r["reason"]) else "**nobody named it**",
                                      r["move"] or "?"))
        add("")
        states = {}
        for r in idx_rows:
            states[r["state"]] = states.get(r["state"], 0) + 1
        add("Every state in the index: " + ", ".join("`%s` %d" % (k, states[k]) for k in sorted(states)) + ".")
        add("")
    else:
        add("- blocked items: not measured. Needs %s." % index["needs"])
        add("")

    if corrections.get("ok") and corrections["blockers"]:
        add("**%d blockers belong to him**: places where the record holds two instructions that cannot both be"
            " obeyed, so the answer is his and nobody chose silently." % corrections["blockers"])
        add("")
        for line in corrections["blocker_lines"]:
            add("- %s" % line)
        add("")

    if ci.get("ok"):
        add("**%d red CI runs** in the window, named by step above: those are the problems CI found by itself." % ci["red"])
        add("")

    # --------------------------------------------------------------- progress
    add("## 3. Progress")
    add("")
    if commits.get("ok"):
        per_day, per_lane = {}, {}
        for c in commits["commits"]:
            d = per_day.setdefault(c["date"], {"commits": 0, "candidates": 0, "reports": 0})
            d["commits"] += 1
            for path in c["files"]:
                if re.search(r"^programmes/[^/]+/findings/.+", path):
                    d["candidates"] += 1
                if re.search(r"^programmes/[^/]+/findings/.+/(report|submission|draft)[^/]*\.(md|txt)$", path, re.I):
                    d["reports"] += 1
            lane = lane_of(c["subject"])
            entry = per_lane.setdefault(lane, {"commits": 0, "candidates": 0, "reports": 0})
            entry["commits"] += 1
            for path in c["files"]:
                if re.search(r"^programmes/[^/]+/findings/.+", path):
                    entry["candidates"] += 1
                if re.search(r"^programmes/[^/]+/findings/.+/(report|submission|draft)[^/]*\.(md|txt)$", path, re.I):
                    entry["reports"] += 1
        vd = verdicts.get("per_day", {}) if verdicts.get("ok") else {}
        add("State changes, not activity. `candidate files` counts files touched under `programmes/*/findings/`;")
        add("`report files` counts report, submission and draft files; `verdicts` is the change in terminal")
        add("coverage cells across every ledger, at the commits that touched one.")
        add("")
        add("| day | commits | candidate files | report files | verdicts (cells) |")
        add("| --- | --- | --- | --- | --- |")
        for day in sorted(per_day):
            d = per_day[day]
            add("| %s | %d | %d | %d | %s |" % (day, d["commits"], d["candidates"], d["reports"], vd.get(day, 0)))
        add("")
        add("| lane | commits | candidate files | report files |")
        add("| --- | --- | --- | --- |")
        for lane, d in sorted(per_lane.items(), key=lambda kv: -kv[1]["commits"])[:20]:
            add("| `%s` | %d | %d | %d |" % (lane, d["commits"], d["candidates"], d["reports"]))
        add("")
        add("A lane is the scope in the commit subject (`docs(shared)` is `shared`, `harness:` is `harness`).")
        add("`unscoped` is a subject that names no lane: %d of %d commits. The subject is the only lane record a"
            " commit carries; there is no agent id in one." % (
                per_lane.get("unscoped", {}).get("commits", 0),
                sum(d["commits"] for d in per_lane.values())))
        add("")
    else:
        add("- commits: not measured. Needs %s." % commits["needs"])
        add("")

    if ledgers.get("ok"):
        add("Coverage today, per programme, read from `LEDGER.json`: a state, not a rate.")
        add("")
        add("| programme | cells | terminal | percent | verdict |")
        add("| --- | --- | --- | --- | --- |")
        for name, d in sorted(ledgers["programmes"].items()):
            if d.get("error"):
                add("| `%s` | — | — | — | %s |" % (name, d["error"]))
            else:
                add("| `%s` | %s | %s | %s | %s |" % (
                    name, fmt(d["cells"]), fmt(d["terminal"]),
                    "not measured" if d["percent"] is None else "%s%%" % d["percent"], d["verdict"] or "—"))
        add("")
        add("A null cell count is not zero: the grid could not be enumerated, and the ledger says so.")
        add("")
    else:
        add("- coverage: not measured. Needs %s." % ledgers["needs"])
        add("")

    # ------------------------------------------------------------------ proof
    add("## 4. Proof of results")
    add("")
    if findings.get("ok"):
        add("| what | count | how it was counted |")
        add("| --- | --- | --- |")
        add("| report files produced | %d | a finding folder holding a report, submission or draft file |" % len(ready))
        add("| duplicate check closed | %d | the same folder also holds `DUPECHECK.md`, the estate's own duplicate gate - necessary, and not his filing bar on its own |" % len(ready_gated))
        add("| of those, the proof replays without us | %d | two halves, and a folder needs both: a script that repeats it (`repro.sh` or similar) and a recording of the run, either a media file in the folder or a reference to one (this repo keeps video in Drive and records the link and hash). A folder of stills is not a replay, and an mp4 whose own name says `screenshot-sequence` is a sequence of stills. A mechanical stand-in for rule 17, not rule 17 itself: a person still has to watch it |" % len([f for f in ready_gated if f["replays"]]))
        add("| ready to file | %d | all three: a report, a closed duplicate check, and a proof that replays without us. A perfect duplicate check and a proof that cannot be re-run is not ready, and this line is the one that decides |" % len([f for f in ready_gated if f["replays"]]))
        add("| rows with a send behind them | %d | a report the owner actually sent, counted once at its first send, read from the filing record reconciled against the mail. A send is not a verified filing: an unanswered send is unread, and a verdict the mail does not show is unverified. A send that bounced is not counted: the programme never received it. The estate sends nothing - this counts his sends, never one made by an agent |" % len(filed))
        add("| accepted | %d | a filing a programme answered as accepted, valid, reproduced, fixed or paid, read from a sent row whose verdict the evidence shows. A verdict the record states but the mail does not show is not counted; a row nobody has answered is unread, not refused. %s %s |"
            % (len(accepted),
               ("Accepted, in full: " + "; ".join(accepted_detail) + ".") if accepted_detail else "",
               accepted_tail))
        add("| CVE assigned to us | 0 | no source in this repo records an ID assigned to us |")
        add("| GHSA assigned to us | 0 | no source in this repo records an ID assigned to us |")
        add("")
        add("`ready to file` needs the replay, not only the duplicate check: rule 17 in")
        add("`_shared/OWNER-RULES.md` wants the proof to replay without us, recorded live in a real browser,")
        add("and the replay column above is a stand-in for that, not a substitute - a person still has to watch")
        add("the recording. A candidate that clears the duplicate check and cannot replay is not counted here.")
        add("")
        add("A zero here is a reading, not a broken instrument: the fields exist and the rows say what the")
        add("evidence shows. `filed` counts a row with a filing date; `accepted` counts a sent row whose")
        add("answer cell records an acceptance. A row nobody has answered is unread, not worthless, and it is")
        add("never added to a row a programme has closed at nothing.")
        add("")
        add("| programme | candidate | report file | duplicate check | state |")
        add("| --- | --- | --- | --- | --- |")
        for f in folders:
            if f["not_a_candidate"]:
                state = "not a candidate"
            elif f["report_files"] and f["dupecheck"]:
                state = "**ready to file**" if f["replays"] else "duplicate check closed, proof does not replay - not ready"
            elif f["report_files"]:
                state = "produced, no duplicate check"
            else:
                state = "candidate, no report"
            add("| `%s` | `%s` | %s | %s | %s |" % (
                f["programme"], f["candidate"], truncate(", ".join(f["report_files"]), 60) or "—",
                "yes" if f["dupecheck"] else "**no**", state))
        add("")
        ready_now = [f for f in ready_gated if f["replays"]]
        if ready_now:
            add("### What the ready reports are worth")
            add("")
            add("| candidate | band `STATE.md` records | published amount | its own report argues |")
            add("| --- | --- | --- | --- |")
            total = 0
            disagreements = []
            for f in ready_now:
                band = f.get("band") or ""
                argued = f.get("argued") or ""
                price_band = band
                if band and argued and argued != band:
                    # The lower-paying band goes in the total: never the average, never the higher.
                    if BAND_AMOUNTS.get(argued, 0) < BAND_AMOUNTS.get(band, 0):
                        price_band = argued
                    disagreements.append((f, argued, price_band))
                amt = BAND_AMOUNTS.get(price_band, None)
                if amt is not None:
                    total += amt
                add("| `%s` / `%s` | %s | %s | %s |" % (
                    f["programme"], f["candidate"], band or "band not stated",
                    "$%d" % amt if amt is not None else "not priced",
                    ("%s, priced %s" % (argued, price_band)) if argued and argued != band else (argued or "-")))
            add("")
            add("**Total if every ready report is accepted: $%d.**" % total)
            add("")
            unproven = [f for f in ready if f["dupecheck"] and not f["replays"]]
            for f, argued, price_band in disagreements:
                add("`%s` is priced at **%s, $%d** - the lower of the two figures in play. `programmes/%s/STATE.md`"
                    % (f["candidate"], price_band, BAND_AMOUNTS.get(price_band, 0), f["programme"]))
                add("records %s for it and its own REPORT argues %s. The total takes the lower band, never the average"
                    % (f.get("band"), argued))
                add("and never the higher one, because a total built on the flattering figure does not survive the first")
                add("question a triager asks. The disagreement is left standing here rather than resolved: the owner")
                add("decides which band his report argues, and this instrument only refuses to price the argument up.")
                add("")
            add("**%d of the %d reports in this table have a proof that replays; %d lack one.**" % (
                len([f for f in ready_now if f["replays"]]), len(ready_now),
                len([f for f in ready_now if not f["replays"]])))
            add("None can be inside it: this table is built from the same three gates as the `ready to file` line,")
            add("so an unproven report never reaches it and the total cannot be inflated by one. %d further report" % len(unproven))
            add("files carry a duplicate check and no replaying proof. They sit outside the total:")
            add("")
            if unproven:
                add("| candidate | band it names | what the proof is missing |")
                add("| --- | --- | --- |")
                for f in unproven:
                    add("| `%s` / `%s` | %s | %s |" % (
                        f["programme"], f["candidate"], f.get("band") or "band not stated",
                        f.get("why_not") or "the proof does not replay without us"))
                add("")
            else:
                add("none: every duplicate-checked report has a proof that replays.")
                add("")
            add("Bands are the programme's own published table (P1 $2,000, P2 $750, P3 $300, P4 $150, read from")
            add("`programmes/mattermost/STATE.md` on 2026-12-06). The band for each candidate is the one its lane")
            add("records in `programmes/<slug>/STATE.md`, keyed by folder - the only band source, because prose in a")
            add("package quotes the published chart itself and a reader that searched for a `P` token priced the")
            add("chart's first row as a finding. A candidate the lane has not banded prints `band not stated` and adds")
            add("nothing, so the")
            add("total can only be too low, never too high. This is what the ready reports are worth if they are")
            add("accepted, and only then: an unaccepted report is worth nothing, and a report nobody files is worth")
            add("nothing twice. It is not a forecast of acceptance.")
            add("")
        lane_value = {}
        for f in folders:
            d = lane_value.setdefault(f["programme"], {"reports": 0, "ready": 0, "unproven": 0, "value": 0, "unpriced": 0})
            if f["report_files"] and not f["not_a_candidate"]:
                d["reports"] += 1
                if f["dupecheck"] and f["replays"]:
                    d["ready"] += 1
                    amt = BAND_AMOUNTS.get(f.get("band") or "", None)
                    if amt is None:
                        d["unpriced"] += 1
                    else:
                        d["value"] += amt
                elif f["dupecheck"]:
                    d["unproven"] += 1
        lane_days = {}
        if commits.get("ok"):
            for c in commits["commits"]:
                for path in c["files"]:
                    m = re.match(r"^programmes/([^/]+)/", path)
                    if m:
                        lane_days.setdefault(m.group(1), set()).add(c["date"])
        if lane_value:
            add("### What each lane is worth, and what it cost")
            add("")
            add("| lane | reports produced | ready to file | no replaying proof | priced value | days with a commit | agent-hours |")
            add("| --- | --- | --- | --- | --- | --- | --- |")
            for slug, d in sorted(lane_value.items(), key=lambda kv: (-kv[1]["value"], -kv[1]["reports"])):
                add("| `%s` | %d | %d | %d | %s | %s | not measured |" % (
                    slug, d["reports"], d["ready"], d["unproven"],
                    "$%d%s" % (d["value"], " + %d unpriced" % d["unpriced"] if d["unpriced"] else ""),
                    len(lane_days.get(slug, ())) or "0"))
            add("")
            add("**Value per agent-hour: not measured.** The value half is read from the tree, the hours half is")
            add("not recorded anywhere in it. Git dates say when a commit landed, not how long anyone worked; the")
            add("instrument will not divide by a number it made up. What it would need: a per-lane time record at")
            add("`programmes/<slug>/TIME.md`, one line per agent session with a start and an end timestamp, written")
            add("when the session opens and closes. With that, this table answers the question that decides where")
            add("tomorrow goes - priced value per hour worked, per lane - instead of only which lane produced reports.")
            add("Until then `days with a commit` is the only cost-side number that is measured, and it is a calendar")
            add("count, not effort: a lane worked for one long night and a lane touched once a week look the same")
            add("in it, so it is a floor on the spread, never a rate.")
            add("")
    else:
        add("- finding folders: not measured. Needs %s." % findings["needs"])
        add("")

    if submitted.get("ok"):
        unknown = [r for r in sub_rows if re.search(r"unknown", r["status"], re.I)]
        add("`submissions/_SUBMITTED.md` holds **%d rows; %d carry filing status `unknown`**: nobody has confirmed"
            " what was actually sent. `unknown` is not a pass and it is not a price either: a row nobody has"
            " answered is unread, not worthless, so it is never counted as money and never counted as nothing."
            % (len(sub_rows), len(unknown)))
        add("")
        add("| id | asset | filing date on record | filing status |")
        add("| --- | --- | --- | --- |")
        for r in sub_rows:
            status = truncate(r["status"], 70)
            if r["id"] in unverified_ids:
                status = ("sent; the record's claimed verdict is unverified (the mail does not show it) - "
                          "outside the answered count, not a close")
            add("| %s | %s | %s | %s |" % (r["id"], truncate(r["asset"], 40),
                                           "yes" if r["filed"] else "no", status))
        add("")
    else:
        add("- submissions: not measured. Needs %s." % submitted["needs"])
        add("")

    if corrections.get("ok"):
        add("**Of his own stated outcomes, %d are listed and %d are ones the record cannot show done.**"
            % (corrections["wants"], corrections["wants_not_shown_done"]))
        add("")

    # ------------------------------------------------------------------ needs
    add("## 5. Needs")
    add("")
    needs = {}

    def note(text, source, lane):
        if empty(text):
            return
        b = bucket(text)
        entry = needs.setdefault(b, {"count": 0, "examples": [], "lanes": set()})
        entry["count"] += 1
        if len(entry["examples"]) < 2:
            entry["examples"].append(truncate(text, 130))
        entry["lanes"].add(lane)

    for r in idx_rows:
        if r["state"] == "blocked" and not empty(r["reason"]):
            note(r["reason"], "programmes/_INDEX.md", r["entry"])
    for f in (gaps.get("files") or []):
        for item in f["items"]:
            note(item, f["file"], os.path.basename(f["file"]).replace(".md", ""))
    for link in (build_page.get("links") or []):
        if re.search(r"missing|manual|half|not ", link["state"], re.I):
            note("%s: %s" % (link["link"], link["state"]), "_shared/BUILD.md", "build")

    if needs:
        add("Grouped, so a need named by three lanes reads as one thing. The grouping is the fixed keyword map in")
        add("`scripts/measure.py`, printed here so a wrong bucket can be seen and argued with.")
        add("")
        add("| need | named | lanes | one example |")
        add("| --- | --- | --- | --- |")
        for name, d in sorted(needs.items(), key=lambda kv: -kv[1]["count"]):
            add("| %s | %d | %s | %s |" % (name, d["count"], truncate(", ".join(sorted(d["lanes"])), 60),
                                           (d["examples"][0] if d["examples"] else "").replace("|", "\\|")))
        add("")
        residue = needs.get("named, but not in a shape this measure can group")
        if residue:
            add("The %d named needs that fit no bucket are listed rather than dropped (%d shown): a"
                " grouping that hides what it cannot read is worse than no grouping."
                % (residue["count"], len(residue["examples"])))
            add("")
            for ex in residue["examples"]:
                add("- %s" % ex.replace("|", "\\|"))
            add("")
    else:
        add("No need is recorded in a shape this measure can read. That is not the same as no need: it means")
        add("the lanes have not written one down where the instrument looks.")
        add("")

    # ------------------------------------------------------------ definitions
    add("## What each number means, and what would make it wrong")
    add("")
    add("| number | what it means | what would make it wrong |")
    add("| --- | --- | --- |")
    add("| CONVERTED | reports filed plus reports accepted, per week | nothing can inflate it, which is the point; it can only be wrong downwards, when a filing happens and nobody writes it into `_SUBMITTED.md` |")
    add("| caught by a gate | a failure the log records where a script in CI now refuses the push | a log that stops being written makes the count fall and look like improvement |")
    add("| corrections he had to make | errors that got past the estate and reached him | one correction counted twice, or a correction that was a preference and not a mistake |")
    add("| blocked, no reason | an index row in state `blocked` whose reason cell is empty | a reason written as `—` when the reason is really unknown |")
    add("| verdicts (cells) | the change in terminal coverage cells across all ledgers | a cell marked terminal with no verdict behind it: the gate accepts any verdict, including `dead` |")
    add("| commits | commits whose subject does not start `measure:` | reading commits as progress; see the repeated-subject line |")
    add("| ready to file | a finding folder with a report file, a `DUPECHECK.md`, a repro script and a recording that is not a screenshot sequence | a duplicate check closed on a package with no repro script, or with a stitched sequence standing in for a recording: the check can be perfect and the proof still cannot run without us |")
    add("| filed / accepted / CVE / GHSA | a `_SUBMITTED.md` row that records it: a filing date, or a programme answer. An accepted report prints its payout beside it, because accepted and paid are different words | a row carrying a filing date with no receipt behind it: the row is a claim, the receipt is the proof |")
    add("")
    add("Two things are excluded so this file converges instead of measuring itself: commits whose subject")
    add("starts `measure:` and runs of the `measure` workflow. Both are named here rather than dropped")
    add("silently, because an exclusion nobody can see is the same as a wrong number.")
    add("")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Measure the estate from the repo and the CI history.")
    ap.add_argument("--repo", default=".", help="path to the repository root")
    ap.add_argument("--write", action="store_true", help="write %s" % OUT_PATH)
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    if not os.path.isdir(os.path.join(repo, "programmes")):
        sys.stderr.write("not a bounty-targets checkout: no programmes/ under %s\n" % repo)
        return 2
    text = build(repo)
    sys.stdout.write(text)
    if args.write:
        path = os.path.join(repo, OUT_PATH)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

