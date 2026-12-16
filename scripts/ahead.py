#!/usr/bin/env python3
"""ahead.py - the AHEAD number, and the gate that stops it being spent.

Two jobs, both read-only:

1. AHEAD = 1 - (submissions a programme answered as duplicate, invalid, informative,
   out of scope or spam / submissions a programme answered at all).
   Computed from submissions/_SUBMITTED.md. Nothing in this repo can raise it: only a
   programme's verdict can, which is the whole point.

2. The exclusion gate. Reads every programmes/*/EXCLUSIONS.md and every row of
   submissions/_QUEUE.md, and refuses a `ready` row whose declared class is killed by a
   clause the programme itself published. Exit code 1 if any `ready` row is not PASS, or if a `ready` row's
  draft folder carries no duplicate check beside the report.

3. The claim gate, added 2026-12-10 after two submissions died in three days. A `ready` row must carry three
   declarations and is refused by name when it cannot make one: an `attacker_win` naming what the attacker
   obtains that they could not obtain otherwise and the measurement that shows it, a `control` showing the same
   actor refused through the sanctioned path, and a prior-art search in the draft folder's DUPECHECK.md covering
   the programme's published reports and its own prior answers. The section that implements it carries the two
   cases; `--prove` replays them.

Usage:  python3 scripts/ahead.py [--root REPO] [--json] [--fail-on-stale] [--prove]
        python3 scripts/ahead.py --prove     # the regression: the two dead submissions, and the one that lived
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date

FLOOR = 5  # answered submissions needed before the number is quoted without a provisional tag
TODAY = date.today()  # register ages are measured against the day the check runs, never a pinned date
STALE_DAYS = 30  # a register older than this is a rule a person remembers, not a rule a script applies

INVALID = {
    "duplicate": "duplicate",
    "reject": "rejected",
    "out of scope": "out_of_scope",
    "informative": "informative",
    "not a bug": "intentional_design",
    "spam": "spam",
    "below the payout floor": "below_floor",
    "not an issue": "not_an_issue",
    "not applicable": "not_applicable",
}

# The two registers share one id space and do not agree on it. _SUBMITTED.md runs S-001 to S-017;
# the filing record runs S-001 to S-034. Most ids name the same finding in both, and three do not:
# S-016 is the GitLab Maven registry in _SUBMITTED.md and HackerOne OKG #4184635 in the record;
# S-017 is spectra-blocks in _SUBMITTED.md and OKG #4221874 in the record; and spectra-blocks is
# S-025 in the record. The join below carries a verdict from one file onto a row of the other, so
# an id named here is held out of it rather than trusted. Named, not discovered: a silent
# cross-attachment is the whole risk, and a comment is cheaper than a wrong number.
ID_SPACE_DISAGREES = {
    "S-016": ("gitlab.com (h1-vr-registry, h1-vr-source)", "HackerOne / OKG #4184635"),
    "S-017": ("spectra-blocks 1.0.17", "HackerOne / OKG #4221874 (spectra-blocks is S-025 there)"),
}

# A cell that says the verdict is the record's and not something the mail or the programme showed
# is not a verdict. It is counted on its own line and stays out of the denominator.
UNVERIFIED = re.compile(r"\bunverified\b|\bnot verified\b|\bunconfirmed\b|\bnot confirmed\b|"
                        r"not per the mail|per the record, not|verdict text .{0,40}not (opened|read)", re.I)
VALID_WORDS = r"(reproduced|fixed|resolved|accepted|valid|awarded|paid)"
# a valid word the cell takes back: "not accepted", "never paid", "paid nothing", "paid $0"
NEGATED_VALID = re.compile(r"\b(not|never|no|un)[\s-]*(yet\s+|been\s+)?" + VALID_WORDS + r"\b|\bunpaid\b|"
                           r"\bpaid\s+(nothing|\$?0\b)|\bnothing\s+paid\b", re.I)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def table_rows(text, pattern):
    """Rows of a markdown table whose first cell matches the given regex."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        if not re.match(pattern, cells[0]):
            continue
        out.append(cells)
    return out


CLAUSE = r"^[A-Z]{2,3}-EX-\d+"
BAR = r"^[A-Z]{2,3}-BAR-\d+"


def ledger(root):
    """Ledger rows are pipe-delimited lines, not a markdown table: `S-001 | asset | ...`."""
    path = os.path.join(root, "submissions", "_SUBMITTED.md")
    rows = []
    for line in read(path).splitlines():
        line = line.strip()
        if not re.match(r"^S-\d+\s*\|", line):
            continue
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 7:
            continue
        rows.append({"id": cells[0], "asset": cells[1], "class": cells[2],
                     "date": cells[4], "status": cells[-1]})
    return rows


def record_rows(root):
    """Rows read from the filing record, which was reconciled against the mailboxes.

    The ledger is what someone remembered to type: it carried 15 rows and 3 known filings
    while the mail held 39 rows and 22 sends. AHEAD is a number about what a programme
    answered, so it is counted from the record of what was actually sent. Returns None when
    there is no record, and the caller falls back to the ledger.
    """
    import glob
    paths = sorted(glob.glob(os.path.join(root, "_shared", "FILING-RECORD*.md")))
    if not paths:
        return None
    text = read(paths[-1])
    if not text:
        return None
    rows, section = {}, ""
    for line in text.splitlines():
        low = line.lower()
        if low.startswith("#"):
            if "verdict received" in low or "filed and answered" in low:
                section = "answered"
            elif "unverified" in low and "verdict" in low:
                section = "unverified"
            elif "no verdict yet" in low or "no answer yet" in low:
                section = "pending"
            elif "bounced" in low or "not sent" in low or "dropped" in low or "never sent" in low:
                section = "not_filed"
            else:
                section = ""  # an unrecognised heading ends the section: rows under it carry no state
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rid = cells[0].strip("`").strip()
        if not re.match(r"^[A-Z]{1,2}-\d+$", rid):
            continue
        if section == "answered":
            # | Row | Programme | Id | Filed | Verdict | Mail |  - the verdict is cell 4.
            status = cells[4] if len(cells) > 4 else ""
        elif section == "unverified":
            # | Row | Programme | Id | Filed | Claimed verdict, not verified | Mail |
            status = cells[4] if len(cells) > 4 else "unverified"
        elif section == "pending":
            status = "sent, no answer"
        elif section == "not_filed":
            status = "not filed"
        else:
            continue
        # `programme` and `filed` are carried for scripts/scope_timeline.py: the same table, read
        # once, so the two measures can never disagree with AHEAD about what was filed. A not_filed
        # table has different columns (Row | Target | What happened) and carries neither.
        programme = cells[1] if section != "not_filed" and len(cells) > 1 else ""
        filed = cells[3] if section != "not_filed" and len(cells) > 3 else ""
        rows.setdefault(rid, {"id": rid, "status": status, "programme": programme, "filed": filed,
                              "pid": cells[2] if section != "not_filed" and len(cells) > 2 else ""})
    for rid, status in (("S-030", "not filed - bounced, never received"), ("S-012", "not filed - dropped on purpose")):
        if rid not in rows and re.search(rid, text):
            rows[rid] = {"id": rid, "status": status}
    return list(rows.values())


def classify(status):
    low = status.lower()
    if low.startswith("not filed") or low.startswith("not sent"):
        return "not_filed"
    # a cell that says the submission was never made is not a verdict, whatever else it says
    if "decided not to submit" in low:
        return "not_filed"
    if UNVERIFIED.search(low):
        return "unverified"
    positive = NEGATED_VALID.sub(" ", low)
    if re.search(r"\b" + VALID_WORDS + r"\b", positive):
        return "valid"
    for needle, verdict in INVALID.items():
        if needle in low:
            return verdict
    if "unknown" in low:
        return "unknown"
    if "sent, no answer" in low or "no answer yet" in low:
        return "pending"
    return "unparsed"


def split_row(line):
    """A pipe-separated row, with or without its leading and trailing pipes."""
    return [c.strip() for c in line.strip().strip("|").split("|")]


def submitted_ids(root):
    """Every row id in submissions/_SUBMITTED.md, whatever its status cell says."""
    path = os.path.join(root, "submissions", "_SUBMITTED.md")
    out = set()
    if not os.path.isfile(path):
        return out
    for line in read(path).splitlines():
        s = line.strip()
        if not s.startswith("S-") or "|" not in s:
            continue
        rid = split_row(s)[0].strip("*` ")
        if re.match(r"^S-\d+$", rid):
            out.add(rid)
    return out


def derived_verdicts(root):
    """Verdicts for rows whose filing-record status cell carries no verdict word.

    Two places hold them, and until 2026-12-09 this function read neither. The main rows of
    _SUBMITTED.md are pipe-separated without a leading pipe, and the verdict sits in the
    filing-status cell (index 6). The MISSING-TEXT table at the bottom is a real pipe table, and
    its middle cell describes the close. The old version read only pipe-table rows, so it saw the
    MISSING-TEXT table alone, and then classified the description column of a row whose first
    cell was the row id. It returned an empty map on every run, which is why the id collision in
    the join below never bit: there was nothing to attach.

    Returns {id: (verdict, asset)}, the asset carried so the join can refuse a cross-attachment.
    """
    path = os.path.join(root, "submissions", "_SUBMITTED.md")
    text = read(path)
    out = {}
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("S-") or "|" not in s:
            continue
        cells = split_row(s)
        if not re.match(r"^S-\d+$", cells[0]) or len(cells) < 7:
            continue
        v = classify(cells[6])
        if v not in ("unknown", "unparsed", "not_filed"):
            out[cells[0]] = (v, cells[1])
    for cells in table_rows(text, r"^S-\d+"):
        if len(cells) < 3:
            continue
        rid = cells[0].strip("*` ")
        if rid in out:
            continue
        v = classify(cells[1])
        if v not in ("unknown", "unparsed", "not_filed"):
            out[rid] = (v, "")
    return out


def ahead(rows):
    answered, unknown, not_filed, unparsed, pending, unverified = [], [], [], [], [], []
    for r in rows:
        v = classify(r["status"])
        if v == "unparsed" and r.get("derived"):
            v = r["derived"]
        if v == "unverified":
            unverified.append(r)
        elif v == "unknown":
            unknown.append(r)
        elif v == "pending":
            pending.append(r)
        elif v == "not_filed":
            not_filed.append(r)
        elif v == "unparsed":
            unparsed.append(r)
        else:
            answered.append((r, v))

    counts = {}
    for _, v in answered:
        counts[v] = counts.get(v, 0) + 1
    n = len(answered)
    invalid = sum(v for k, v in counts.items() if k != "valid")
    value = (1.0 - invalid / n) if n else None
    # The unverified rows are a hole, not a zero: counted at each extreme they put a range around
    # the figure. Generated from the rows, so a fourth unverified row or a settled verdict moves it.
    rng = None
    if n and unverified:
        m = n + len(unverified)
        rng = [round(1.0 - (invalid + len(unverified)) / m, 4), round(1.0 - invalid / m, 4)]
    return {
        "answered": n,
        "invalid": invalid,
        "by_verdict": counts,
        "ahead": value,
        "ahead_range": rng,
        "provisional": n < FLOOR,
        "floor": FLOOR,
        "unknown": len(unknown),
        "pending": len(pending),
        "not_filed": len(not_filed),
        "unparsed": len(unparsed),
        "unverified": len(unverified),
        "unverified_rows": [r["id"] for r in unverified],
        "rows": len(rows),
        "derived": sum(1 for r, _ in answered if classify(r["status"]) == "unparsed"),
        "answered_rows": [r["id"] for r, _ in answered],
    }


# --- submissions/OUTCOMES.md: the register of what a programme answered ----------------
#
# Until 2026-12-09 the denominator came from _shared/FILING-RECORD*.md alone, and that file is
# edited by hand. An answer recorded in OUTCOMES.md - the file whose own header calls itself one
# row per submission a platform received - reached the denominator only when somebody also wrote
# it into the filing record. That is a number that depends on a second manual edit, and it is the
# number that says whether the month is on track.
#
# A row both files hold is counted once. Matching is by platform id where both carry one
# (#4184635, ASWATSON-M9P25ZSJ, ZVE-2026-18328, 60b38122-...), and otherwise by the same platform
# and the same verdict class, counted as many times as the record already holds that pair - so
# three OKX duplicates on HackerOne do not become six. An OUTCOMES row whose state or reason says
# the verdict was never read is counted as unverified, never as answered.

PLATFORM_WORDS = ("bugcrowd", "intigriti", "hackerone", "patchstack", "zoho", "direct")
PLATFORM_ID = re.compile(r"#\d{5,}|ASWATSON-[A-Z0-9]+|ZVE-\d{4}-\d+|"
                         r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
UNREAD = re.compile(r"verdict unread|never read|not read|\bunread\b", re.I)


def platform_of(text):
    low = (text or "").lower()
    for word in PLATFORM_WORDS:
        if word in low:
            return word
    return "other"


def platform_id(text):
    m = PLATFORM_ID.search(text or "")
    return m.group(0) if m else ""


def verdict_class(status):
    """The verdict word in a cell, whether or not the cell says the verdict was read."""
    low = status.lower()
    positive = NEGATED_VALID.sub(" ", low)
    if re.search(r"\b" + VALID_WORDS + r"\b", positive):
        return "valid"
    for needle, verdict in INVALID.items():
        if needle in low:
            return verdict
    return "unparsed"


def outcomes_rows(root, rows):
    """Rows from submissions/OUTCOMES.md that the filing record does not already answer."""
    path = os.path.join(root, "submissions", "OUTCOMES.md")
    if not os.path.isfile(path):
        return rows, 0
    text = read(path)
    held_ids, held_pairs = set(), {}
    for r in rows:
        if r.get("pid"):
            held_ids.add(platform_id(r["pid"]))
        key = (platform_of(r.get("programme", "") + " " + r.get("status", "")), verdict_class(r["status"]))
        held_pairs[key] = held_pairs.get(key, 0) + 1
    section, extra = "", []
    for line in text.splitlines():
        low = line.lower()
        if low.startswith("## "):
            section = "answered" if ("answered" in low and "verdict" in low) else ""
            continue
        if section != "answered" or "|" not in line:
            continue
        cells = split_row(line)
        if not re.match(r"^O-\d+$", cells[0]) or len(cells) < 9:
            continue
        state = cells[8]
        reason = cells[9] if len(cells) > 9 else ""
        if classify(state) in ("not_filed", "pending"):
            continue
        pid = platform_id(cells[10]) if len(cells) > 10 else ""
        if pid and pid in held_ids:
            continue
        key = (platform_of(cells[6] + " " + cells[7]), verdict_class(state))
        if held_pairs.get(key, 0) > 0:
            held_pairs[key] -= 1
            continue
        status = ("unverified - " + state) if UNREAD.search(state + " " + reason) else state
        extra.append({"id": cells[0], "status": status, "programme": cells[6] + " / " + cells[7],
                      "filed": cells[4], "pid": pid})
    return rows + extra, len(extra)


def registers(root):
    reg = {}
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        return reg
    for slug in sorted(os.listdir(base)):
        path = os.path.join(base, slug, "EXCLUSIONS.md")
        if not os.path.isfile(path):
            continue
        text = read(path)
        kills = {}
        for cells in table_rows(text, CLAUSE):
            if len(cells) < 3:
                continue
            clause = cells[0]
            for token in [t.strip() for t in cells[-1].split(",") if t.strip()]:
                kills.setdefault(token, []).append(clause)
        bars = [c[0] for c in table_rows(text, BAR)]
        m = re.search(r"^\- Read: (\d{4}-\d{2}-\d{2})", text, re.M)
        read_on = m.group(1) if m else None
        reg[slug] = {"kills": kills, "bars": bars, "read": read_on}
    return reg


def queue_columns(text):
    """(lane, kind, control, basis index) from the queue's own header, so a new column shifts nothing.

    `control` and `basis` are read by name for the same reason `lane` is: they sit at the end of the table
    today, and a column added after them must not turn the gate into a reader of the wrong cell. A row written
    before a column existed is shorter than the header, reads as empty, and is named as debt rather than guessed.
    """
    hdr = next((l for l in text.splitlines()
                if l.startswith("|") and "class" in l and "state" in l), "")
    h = [c.strip().strip("`* ") for c in hdr.strip().strip("|").split("|")]
    return (h.index("lane") if "lane" in h else None,
            h.index("kind") if "kind" in h else None,
            h.index("control") if "control" in h else None,
            h.index("basis") if "basis" in h else None)


def one_target(queue, has_lane):
    """The one-target rule: at most one active row per lane, and every active row has a lane.

    A lane carries one target until it is filed or closed with a reason. This returns
    (problems, enforceable): while the queue has no `lane` column the rule cannot be checked, and
    saying so by name is the honest report - a silent pass would be a rule nobody checks.
    """
    # Active means the lane is working it now: `ready`, or `gated` on a measurement - the one kind of
    # gate that closes by measuring rather than by waiting on a person or a programme. Everything else
    # that is neither filed nor closed is `queued`: proven, waiting behind its lane's one target.
    # Without that state the only way a lane could comply was to close proven findings, which is the
    # rule forcing the estate to throw work away.
    active = [r for r in queue
              if r["state"] == "ready" or (r["state"] == "gated" and (r.get("kind") or "").lower() == "measurement")]
    if not has_lane:
        return (["no `lane` column in submissions/_QUEUE.md, so the one-target rule cannot be checked "
                 "(patch 2026-12-07 section 2, owner: Chain runner)"] if active else []), False
    # The queue header's rule, exactly: at most one `ready` row per lane, and at most one `gated` row
    # with `kind: measurement` per lane. They are counted separately because the header states them
    # separately - a lane may hold one of each, and a second row in either state is a refusal.
    problems, ready_by_lane, measurement_by_lane = [], {}, {}
    for r in active:
        lane = (r.get("lane") or "").strip().strip("`* ")
        if not lane:
            problems.append(f"row {r['id']} is {r['state']} with no lane: a row nobody's lane owns is a "
                            f"candidate nobody is carrying")
            continue
        bucket = ready_by_lane if r["state"] == "ready" else measurement_by_lane
        bucket.setdefault(lane, []).append(r["id"])
    for label, bucket in (("ready", ready_by_lane), ("gated with kind: measurement", measurement_by_lane)):
        for lane, ids in sorted(bucket.items()):
            if len(ids) > 1:
                problems.append(f"lane {lane} carries {len(ids)} {label} rows at once: {', '.join(ids)} - "
                                f"the queue header allows one; the others are filed, closed or queued")
    return problems, True


def state_token(cell):
    """The state is the leading word; the rest of the cell is the reason it is in that state.

    The queue's own vocabulary writes `gated - kind: exclusion - SD-EX-16 ...` and `closed - SD-EX-16`,
    so an equality test against `ready` matches no row, and every check that reads the state reads an
    empty set while reporting green. That is what this returns: the token, never the prose.
    """
    return re.split(r"\s+[-\u2013:]\s+", (cell or "").strip(), 1)[0].strip("`* ").lower()


def reason_kind(cell):
    """The `kind:` named inside a state cell's reason, or '' - the queue carries it in the prose."""
    m = re.search(r"kind:\s*([A-Za-z_]+)", cell or "")
    return m.group(1).lower() if m else ""


def gate(root, reg, control_i=None, basis_i=None):
    path = os.path.join(root, "submissions", "_QUEUE.md")
    if not os.path.isfile(path):
        return None
    text = read(path)
    lane_i, kind_i, _ci, _bi = queue_columns(text)
    out = []
    for cells in table_rows(text, r"^[A-Z]{1,5}-?\d+$"):
        if len(cells) < 8:
            continue
        row = {"id": cells[0], "programme": cells[1], "asset": cells[2], "class": cells[3],
               "impact": cells[4], "bar": cells[5], "attacker_win": cells[6], "state": state_token(cells[7]), "state_reason": cells[7],
               "lane": cells[lane_i] if lane_i is not None and lane_i < len(cells) else "",
               "kind": (cells[kind_i] if kind_i is not None and kind_i < len(cells) else "")
                       or reason_kind(cells[7]),
               # The draft folder is where a report and its duplicate check live, so it is the one cell that
               # can answer whether a `ready` row has a check beside it. Read here rather than re-parsed later.
               "draft": (cells[9] if len(cells) > 9 else "").strip().strip("`").rstrip("/"),
               # The control declaration, read by header name so a column added after it shifts nothing.
               "control": (cells[control_i] if control_i is not None and control_i < len(cells) else "").strip(),
               # The basis declaration, read the same way.
               "basis": (cells[basis_i] if basis_i is not None and basis_i < len(cells) else "").strip()}
        r = reg.get(row["programme"], {"kills": {}, "bars": []})
        verdict, why = "PASS", ""
        if "*" in r["kills"]:
            verdict = "REFUSE"
            why = "clause " + ", ".join(r["kills"]["*"]) + " (kills every class)"
        elif row["class"] in r["kills"]:
            verdict = "REFUSE"
            why = "clause " + ", ".join(r["kills"][row["class"]])
        elif row["attacker_win"].lower().startswith("no"):
            verdict = "HOLD"
            why = "no attacker win"
            if "theoretical_no_exploit" in r["kills"]:
                why += "; clause " + ", ".join(r["kills"]["theoretical_no_exploit"])
        elif row["bar"].lower().startswith("no") and r["bars"]:
            verdict = "HOLD"
            why = "bar not met: " + ", ".join(r["bars"])
        elif row["programme"] not in reg:
            verdict = "HOLD"
            why = "no exclusion register for this programme"
        row.update({"verdict": verdict, "why": why})
        out.append(row)
    return out


READY_CLAIM = re.compile(
    r"(?i)^\s*(?:[-*]\s*)?\**\s*(?:status|state)\s*\**\s*:\s*\**\s*(submission-ready|ready[- ]to[- ]file)\b"
    r"|\|\s*\**\s*(submission-ready|ready[- ]to[- ]file)\b")


def prose_ready(root, qpath):
    """A candidate that says it is staged for submission in prose, with no `ready` row behind it.

    The queue's `state` column is the only place that answers "do we mean to file it". On 2026-12-09 a reader
    asked what was supposed to go out that day and got four answers for one candidate: a SUBMISSION.md saying
    "submission-ready, not filed", a _SUBMITTED.md cell saying filed, a filing record saying not sent, and no
    queue row at all. A claim of readiness in prose is a claim about the queue, so it is checked against it.

    Only a declaration counts - a `Status:`/`State:` line or a table cell whose value begins with the phrase -
    because a sentence that records or quotes a retired claim is not a claim. A file that is quoted in a
    correction still has to be corrected, which is why this reads the line rather than the file.
    """
    drafts = []
    if os.path.isfile(qpath):
        text = read(qpath)
        for cells in table_rows(text, r"^[A-Z]{1,5}-?\d+$"):
            if len(cells) < 10 or state_token(cells[7]) != "ready":
                continue
            d = (cells[9] or "").strip().strip("`").rstrip("/")
            if d:
                drafts.append(os.path.normpath(d))
    hits = []
    # The estate's two live candidate registers: every programme folder, and the root STATE.md table.
    files = [os.path.join(root, "STATE.md")]
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, "programmes")):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            files.append(os.path.join(dirpath, fn))
    for path in files:
        if True:
            rel = os.path.normpath(os.path.relpath(path, root))
            try:
                text = read(path)
            except OSError:
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if "Corrected 2026-12-09" in line or "corrected 2026-12-09" in line:
                    continue
                if not READY_CLAIM.search(line):
                    continue
                if any(d and (d == os.path.dirname(rel) or d in rel) for d in drafts):
                    continue
                hits.append((rel, n, line.strip()[:120]))
    return hits


DUPECHECK = "dupecheck.md"
DUPECHECK_NA = "dupecheck-na.md"


def marker_in(folder, name):
    """The marker file, matched without case: a folder that spells it Dupecheck.md still has it."""
    try:
        names = os.listdir(folder)
    except OSError:
        return None
    for f in names:
        if f.lower() == name and os.path.isfile(os.path.join(folder, f)):
            return os.path.join(folder, f)
    return None


def first_line(path):
    """The first line that is not a heading or a blank: the reason a DUPECHECK-NA.md gives, or ''."""
    for line in read(path).splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            # A bare dash is a placeholder, not a reason: dupe_gate.py reads DUPECHECK-NA.md the same way,
            # so one gate cannot pass a file the other refuses.
            return "" if s in ("-", "\u2014") else s
    return ""


def dupe_ready(root, queue):
    """A `ready` row whose draft folder carries no duplicate check.

    The queue header defines `ready` as "its gate has passed, its duplicate check is written", and until
    2026-12-09 nothing read that clause. `scripts/dupe_gate.py` walks the folders that hold a report; this
    script walked the rows that mean to file one, and neither looked at the other's end, so a row whose draft
    folder held a report and no DUPECHECK.md was ready by the header's words and passed by both gates. The two
    read the same fact from opposite ends on purpose: the folder gate catches a report nobody meant to file
    today, and this one catches a row that means to file it today.

    A `DUPECHECK-NA.md` with a reason on its first line is an answer and passes, exactly as it does in
    `dupe_gate.py`: a route with no public record gets a written reason, not silence.
    """
    problems = []
    for r in queue or []:
        if r["state"] != "ready":
            continue
        draft = r.get("draft") or ""
        if not draft:
            problems.append(f"{r['id']}: ready with an empty draft cell, so no folder carries its duplicate check")
            continue
        folder = os.path.join(root, draft)
        if not os.path.isdir(folder):
            problems.append(f"{r['id']}: ready, and its draft folder {draft} is not in the tree")
            continue
        if marker_in(folder, DUPECHECK):
            continue
        na = marker_in(folder, DUPECHECK_NA)
        if na and first_line(na):
            continue
        problems.append(f"{r['id']}: ready with no duplicate check in {draft} - write {DUPECHECK} beside the "
                        f"report, or {DUPECHECK_NA} with the reason the check cannot be made")
    return problems


# --- the three claims a row has to carry before it can be `ready` ---------------------------------
#
# Two submissions died in three days for reasons no cell on the row could state, and both were written and
# filed by lanes that believed the row was complete:
#
#   MM-1, Mattermost, filed 2026-12-05 on his friend's Bugcrowd account (submissions/OUTCOMES.md O-16). The
#   VRT was set to BAC > IDOR > Modify/View Sensitive Information, the state went to Not applicable, and the
#   report was marked a duplicate of a published one, "IDOR in Playbooks Plugin allows unauthorized access to
#   Private Channel status updates via getStatusUpdates API" (O-17). The claim was a team member posting into
#   a private channel they cannot read: an action inside a boundary, nothing obtained across it, and the
#   prior report was public before our pack was written.
#
#   F10, Superdrug loyalty search, filed 2026-12-06 on Intigriti, closed Informative (O-15). The programme's
#   own words: the endpoint "has already been reviewed by the program team, who confirmed that this is
#   intended functionality by design". The claim was the endpoint's own response, described.
#
# The estate's own verdict table is what the two had in common. Of seventeen answered submissions one was
# valid (O-14, spectra-blocks), and what separated it: a Contributor reading other users' private drafts, and
# core's own REST API returning nothing to the same Contributor as the control. A loss, proven, with the
# sanctioned path refusing the same actor.
#
# So four declarations are required of every row that can reach `ready`, and a row that cannot make them is
# refused here by name instead of being filed:
#
#   attacker_win  one sentence naming what the attacker obtains that they could not obtain otherwise, and the
#                 measurement that shows they obtain it: `yes - <obtained>; measured: <evidence>`. A sentence
#                 that restates the surface's behaviour, or that names an action inside a boundary and
#                 nothing obtained across it, fails.
#   control       the same actor, the same intent, through the sanctioned path, returning nothing, named with
#                 the request that produced it: `same actor <X>; <sanctioned path>; <request>; returned
#                 nothing`. This is the cell that turns "a difference exists" into "a difference the design
#                 does not permit", which is what F10 was missing.
#   prior art     a recorded search of the programme's published reports and the programme's own prior answers
#                 for the same endpoint or feature, with what was searched and what was found, and, where
#                 something was found, how this candidate differs from it. It is written in the draft
#                 folder's DUPECHECK.md beside the disclosed and own-record columns, because it is the same
#                 check asked one question further: not "has anyone published this" but "has this programme
#                 already answered it".
#   basis         the `_knowledge` row the candidate is built on - a file under `_knowledge/` and the row in
#                 it, from the primitive library, the playbook or the class index - and the lesson from
#                 submissions/OUTCOMES.md it is not repeating: an O-id, named, and how this candidate differs
#                 where the same class on the same programme is already there. A lane that starts from a blank
#                 page is the failure this refuses: a row that cannot say what it is building on is a guess
#                 with a report attached.
#
# What this cannot do is decide whether a named loss is worth a programme's time. O-08 was rejected for
# reading customers' names and towns, which is a real loss and not a significant one, and no pattern over a
# sentence separates it from O-14's private drafts. That judgement stays with `bar` and with a person. What
# is refused here is the row that cannot state a loss at all.

TERMINAL = {"submitted", "closed", "dropped"}

# The surface restating itself: the verb is what the endpoint does when asked. This is F10's shape and the
# commonest way a behaviour gets written down as a win.
BEHAVIOUR_VERB = re.compile(
    r"(?i)\b(returns|returned|returning|responds|responded|serves|served|exposes|exposed|accepts|accepted|"
    r"allows|allowed|permits|permitted|reflects|reflected|echoes|yields|yielded|emits|exhibits)\b")
# The request shape that makes a sentence a description of the surface rather than a claim about a loss.
REQUEST_SHAPE = re.compile(
    r"(?i)\b(when|if|on) (queried|called|requested|supplied|given|sent|passed|submitted)\b|"
    r"\bfor any\b|\bby (sending|supplying|passing)\b|\bwith (a|any|the) (name|id|identifier|email|postcode|"
    r"parameter|query|slug|token)\b")
# Something obtained rather than something done: the verb has to name a possession the attacker ends up with.
GAIN_VERB = re.compile(
    r"(?i)\b(reads?|reading|obtains?|obtained|receives?|received|downloads?|exfiltrat\w+|accesses|accessed|"
    r"retrieves?|retrieved|harvests?|copies|copied|dumps?|dumped|sees|learns?|learned|impersonat\w+|"
    r"steals?|stole|gains?|spends?|transfers?|withdraws?)\b")
# Whose data it is: a boundary the attacker is on the wrong side of. A win with no boundary named is the
# attacker's own account, which is a QA note and not a finding.
BOUNDARY = re.compile(
    r"(?i)\b(another|other (users?|customers?|members?|tenants?|accounts?|people|organi[sz]ations?|sites?)|"
    r"someone else|third part\w+|victim|private|unpublished|not (his|hers|theirs)|without "
    r"(permission|authori[sz]ation|consent)|unauthori[sz]ed|lower.privileged|below.admin|not an admin|"
    r"non-?admin)\b")
MEASURED = re.compile(r"(?i)\bmeasured\s*:")
# The measurement has to be a thing that happened: a request, a path, a status line, a replay, a count.
EVIDENCE = re.compile(
    r"(?i)(`[^`]+`|\b(GET|POST|PUT|PATCH|DELETE|HEAD)\s+/|\bcurl\b|https?://|\b\d{3}\b|\breproduced\b|"
    r"\breplay(ed)?\b|\bobserved\b|\bcaptured\b|\bcounted\b|\bmeasured on\b|"
    r"[\w./-]+\.(?:md|json|txt|har|http|py|sh|log|png|jpg)\b)")
# The control cell: same actor, sanctioned path, a request, and the nothing it returned.
CONTROL_SAME_ACTOR = re.compile(
    r"(?i)\b(same (actor|account|user|identity|role|session|privilege\w*)|the same contributor|"
    r"same credentials|same token)\b")
CONTROL_REQUEST = re.compile(
    r"(?i)(\b(GET|POST|PUT|PATCH|DELETE|HEAD)\s+/|\bcurl\b|https?://|/api/|/wp-json|`[^`]+`)")
CONTROL_NOTHING = re.compile(
    r"(?i)\b(returned nothing|nothing|empty|no rows?|no data|no (?:post|draft|record)s?|zero|"
    r"40[134]|403|denied|refused|not (?:returned|shown|visible|served))\b")
# The prior-art record, written in the draft folder's DUPECHECK.md beside the other two columns.
PRIOR_ART = re.compile(r"(?im)^.*?\bprior art\s*:\s*")
PRIOR_SEARCHED = re.compile(r"(?i)\bsearched\s*:\s*(.+?)(?=\bfound\s*:|$)")
PRIOR_FOUND = re.compile(r"(?i)\bfound\s*:\s*(.+?)(?=\bdiffers?\s*:|$)")
PRIOR_DIFFERS = re.compile(r"(?i)\bdiffers?\s*:\s*(.+)$")
PUBLISHED = re.compile(
    r"(?i)\b(published|public|disclosed|hacktivity|the programme'?s reports|the platform'?s reports|"
    r"published reports|advisories|changelog|release notes|the disclosed list)\b")
OWN_ANSWERS = re.compile(
    r"(?i)\b(outcomes|_submitted|submitted\.md|our own record|own record|prior answer|already "
    r"(?:reviewed|answered|reported)|programme'?s own (?:answers?|record|words)|filing record|this repo|"
    r"the queue)\b")
# A row that says out loud it does not differ from what it found has found its own duplicate.
SAME_AS_PRIOR = re.compile(r"(?i)^\W*(none|nothing|no difference|n/?a|same|identical|unchanged)\b")
NOTHING_FOUND = re.compile(
    r"(?i)\b(nothing|none|no (?:match|matches|prior|record|result|results|report|reports)|not found|"
    r"clear|no public record)\b")


def win_clause(cell):
    """The part of an `attacker_win` cell before `measured:`, with the `yes - ` prefix removed."""
    body = re.split(r"(?i)\bmeasured\s*:", cell or "", maxsplit=1)[0]
    return re.sub(r"(?i)^\s*yes\s*[-\u2013\u2014:]\s*", "", body).strip()


def evidence(cell):
    """The part of the cell after `measured:`: the measurement the declaration rests on, or ''."""
    parts = re.split(r"(?i)\bmeasured\s*:", cell or "", maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""


def gain_hits(clause):
    """The obtain verbs in a win clause that are not negated: `cannot read` obtains nothing."""
    out = []
    for m in GAIN_VERB.finditer(clause):
        before = clause[max(0, m.start() - 26):m.start()]
        if re.search(r"(?i)\b(cannot|can't|can not|not|no longer|without|never|unable to|fails? to)\s+$", before):
            continue
        out.append(m.group(0))
    return out


def attacker_win_problems(row):
    """The `attacker_win` refusals for one `ready` row."""
    cell = (row.get("attacker_win") or "").strip()
    rid = row["id"]
    if not cell:
        return [f"{rid} attacker_win.missing: a ready row carries no attacker_win declaration - one sentence naming "
                f"what the attacker obtains that they could not obtain otherwise, and the measurement that shows "
                f"they obtain it"]
    if not re.match(r"(?i)^\s*(yes|no)\s*[-\u2013\u2014:]", cell):
        return [f"{rid} attacker_win.shape: the cell must begin `yes - ` or `no - `, and it begins {cell[:40]!r}"]
    if re.match(r"(?i)^\s*no\b", cell):
        return [f"{rid} attacker_win.not_yes: the row is ready to file and declares no attacker win "
                f"({cell[:90]!r}) - a candidate with no win is a note, not a ready row"]
    clause, ev = win_clause(cell), evidence(cell)
    gains = gain_hits(clause)
    problems = []
    if BEHAVIOUR_VERB.search(clause) and (REQUEST_SHAPE.search(clause) or not gains):
        problems.append(
            f"{rid} attacker_win.restatement: the declaration restates what the surface does ({clause!r}) - state "
            f"what the attacker obtains that they could not obtain otherwise, and the measurement that shows they "
            f"obtain it")
    elif not gains:
        problems.append(
            f"{rid} attacker_win.no_loss: the win names an action inside the boundary and nothing obtained across "
            f"it ({clause!r}) - name what the attacker ends up holding, or what the other party loses, that they "
            f"did not have before")
    elif not BOUNDARY.search(clause):
        problems.append(
            f"{rid} attacker_win.no_loss: the win names no other party, so it describes the attacker's own account "
            f"({clause!r}) - name whose data or capability is taken")
    if not ev:
        problems.append(f"{rid} attacker_win.measurement: no `measured:` clause - the declaration must name the "
                        f"measurement that shows the attacker obtains it")
    elif not EVIDENCE.search(ev):
        problems.append(f"{rid} attacker_win.measurement: the measurement names no request, path, status line, "
                        f"replay or count ({ev[:80]!r})")
    return problems


def control_problems(row):
    """The `control` refusals for one `ready` row: same actor, sanctioned path, a request, and the nothing."""
    cell = (row.get("control") or "").strip()
    rid = row["id"]
    if not cell:
        return [f"{rid} control.missing: a ready row carries no control declaration - the same actor, the same "
                f"intent, through the sanctioned path, returning nothing, named with the request that produced it"]
    problems = []
    if not CONTROL_SAME_ACTOR.search(cell):
        problems.append(f"{rid} control.same_actor: the control does not say the same actor ran it ({cell[:90]!r}) "
                        f"- a control measured with a different account measures a different thing")
    if not CONTROL_REQUEST.search(cell):
        problems.append(f"{rid} control.request: the control names no request ({cell[:90]!r}) - name the request "
                        f"that produced the nothing")
    if not CONTROL_NOTHING.search(cell):
        problems.append(f"{rid} control.nothing: the control does not record that the sanctioned path returned "
                        f"nothing ({cell[:90]!r}) - a difference the design allows is not a finding")
    return problems


def prior_art_record(text):
    """The prior-art paragraph, joined: a DUPECHECK.md is wrapped, so a search is not one line long."""
    m = PRIOR_ART.search(text)
    if not m:
        return ""
    out = []
    for line in text[m.end():].splitlines():
        s = line.strip()
        if not s or re.match(r"(?i)^(disclosed list|own record|prior art)\s*:", s):
            break
        out.append(s)
    return " ".join(out)


def prior_art_problems(root, row):
    """The prior-art refusals for one `ready` row, read from the DUPECHECK.md beside its report."""
    rid = row["id"]
    draft = (row.get("draft") or "").strip()
    if not draft:
        return [f"{rid} prior_art.missing: ready with no draft folder, so nothing records the prior-art search"]
    folder = os.path.join(root, draft)
    path = marker_in(folder, DUPECHECK) or marker_in(folder, DUPECHECK_NA)
    if not path:
        return [f"{rid} prior_art.missing: no DUPECHECK.md in {draft} to carry the prior-art search"]
    text = read(path)
    name = os.path.relpath(path, root)
    if not PRIOR_ART.search(text):
        return [f"{rid} prior_art.missing: {name} records no prior-art search - a ready row has to say what was "
                f"searched for this endpoint or feature and what was found"]
    value = prior_art_record(text)
    searched = PRIOR_SEARCHED.search(value)
    found = PRIOR_FOUND.search(value)
    differs = PRIOR_DIFFERS.search(value)
    problems = []
    if not searched or len(searched.group(1).strip()) < 3:
        problems.append(f"{rid} prior_art.searched: the record does not say what was searched ({value[:90]!r})")
    else:
        s = searched.group(1)
        missing = []
        if not PUBLISHED.search(s):
            missing.append("the programme's published reports")
        if not OWN_ANSWERS.search(s):
            missing.append("the programme's own prior answers")
        if missing:
            problems.append(f"{rid} prior_art.searched: the search names no source for " + " and ".join(missing) +
                            f" ({s.strip()[:90]!r}) - both have to be read before a row is ready")
    if not found or len(found.group(1).strip()) < 3:
        problems.append(f"{rid} prior_art.found: the record does not say what was found ({value[:90]!r})")
    elif not NOTHING_FOUND.search(found.group(1)):
        said = differs.group(1).strip() if differs else ""
        if not said:
            problems.append(f"{rid} prior_art.differs: prior art was found and the row does not say how this "
                            f"candidate differs from it ({found.group(1).strip()[:90]!r})")
        elif SAME_AS_PRIOR.match(said):
            problems.append(f"{rid} prior_art.no_difference: the record says prior art exists and this candidate does "
                            f"not differ from it ({said[:90]!r}) - that is the duplicate, found before it was filed")
    return problems


# The basis declaration: the `_knowledge` row a candidate is built on, and the dead submission it is not
# repeating. Both halves are checkable in the tree - the file is there or it is not, the row is in it or it is
# not, the O-id is in submissions/OUTCOMES.md - so what is refused here is the row that cannot say what it is
# building on at all. Whether the lesson it names really covers the new candidate is a person's reading, and
# that one stays with `bar`, the way the significance of a loss does.
KNOWLEDGE = re.compile(r"(?i)\bknowledge\s*:\s*(\S+?)\s+row\s+([A-Za-z0-9][\w.\-]*)")
LESSON = re.compile(r"(?i)\blesson\s*:\s*(O-\d{2})\b(.*)$")
# A lesson that says it is the same shape is the row telling the gate it is the repeat.
SAME_LESSON = re.compile(r"(?i)^\W*(none|nothing|same|identical|n/?a|no difference|this is|repeats?\b)")
DIFFERS = re.compile(r"(?i)\b(differs?|different|unlike|not the same|whereas)\b")
# Words too common to tie a dead submission's asset to a queue row's programme.
GENERIC = {"cloud", "instance", "the", "api", "www", "com", "net", "org", "portal", "bugcrowd", "hackerone",
           "plugin", "plugins"}


def tokens(text):
    """The words long enough and rare enough to tie two rows to the same surface."""
    return {t for t in re.split(r"[^a-z0-9]+", (text or "").lower()) if len(t) >= 4 and t not in GENERIC}


def dead_rows(root):
    """Every O row in submissions/OUTCOMES.md: the id, the asset, the class, the programme."""
    path = os.path.join(root, "submissions", "OUTCOMES.md")
    out = []
    if not os.path.isfile(path):
        return out
    for line in read(path).splitlines():
        if "|" not in line:
            continue
        cells = split_row(line)
        if not re.match(r"^O-\d{2}$", cells[0]) or len(cells) < 8:
            continue
        out.append({"id": cells[0], "asset": cells[1], "class": cells[2].strip().lower(),
                    "programme": cells[7]})
    return out


def basis_problems(root, row):
    """The `basis` refusals for one `ready` row: the knowledge row behind it, and the lesson it is not repeating."""
    cell = (row.get("basis") or "").strip()
    rid = row["id"]
    if not cell:
        return [f"{rid} basis.missing: a ready row carries no basis declaration - the `_knowledge` row it is "
                f"built on, named by file and row, and the lesson from submissions/OUTCOMES.md it is not "
                f"repeating"]
    problems = []
    m = KNOWLEDGE.search(cell)
    if not m:
        problems.append(f"{rid} basis.no_row: the cell names no knowledge row ({cell[:90]!r}) - write "
                        f"`knowledge: <path under _knowledge/> row <row id>`, so the class is opened from the "
                        f"row rather than from a blank lane")
    else:
        path, token = m.group(1), m.group(2)
        if not path.startswith("_knowledge/"):
            problems.append(f"{rid} basis.no_row: {path!r} is not a row of the knowledge library - the basis "
                            f"has to name a file under _knowledge/, in the primitive library, the playbook or "
                            f"the class index")
        elif not os.path.isfile(os.path.join(root, path)):
            problems.append(f"{rid} basis.unreadable: {path} does not resolve in this tree, so the row this "
                            f"candidate says it is built on cannot be read")
        elif token.lower() not in read(os.path.join(root, path)).lower():
            problems.append(f"{rid} basis.no_row: {path} holds no row {token}, so the class this candidate "
                            f"opens has no knowledge row behind it")
    lesson = LESSON.search(cell)
    dead = dead_rows(root)
    mine = tokens((row.get("programme") or "") + " " + (row.get("asset") or ""))
    same = [d for d in dead if d["class"] == (row.get("class") or "").strip().lower()
            and tokens(d["asset"] + " " + d["programme"]) & mine]
    if not lesson:
        problems.append(f"{rid} basis.repeat: the cell names no lesson from submissions/OUTCOMES.md "
                        f"({cell[:90]!r}) - name the O-id this candidate is not repeating, and how it differs")
    else:
        oid, said = lesson.group(1), lesson.group(2).strip(" -\u2013\u2014:;,")
        near = ", ".join(d["id"] for d in same[:4])
        if not said:
            problems.append(f"{rid} basis.repeat: the lesson names {oid} and says nothing about how this "
                            f"candidate differs from it - a named lesson with no difference is the repeat")
        elif SAME_LESSON.match(said):
            problems.append(f"{rid} basis.repeat: the lesson says this candidate is {oid}, not a different "
                            f"shape ({said[:90]!r}) - that is the dead submission, found before it is filed again")
        elif same and oid not in [d["id"] for d in same]:
            problems.append(f"{rid} basis.repeat: this class on this surface was already answered ({near}) and "
                            f"the lesson names {oid} instead - name the dead submission this row is closest to")
        elif same and not DIFFERS.search(said):
            problems.append(f"{rid} basis.repeat: this class on this surface was already answered ({near}) and "
                            f"the lesson does not say how this candidate differs ({said[:90]!r})")
    return problems


def claims_ready(root, queue):
    """Every refusal the three claims produce on the rows that mean to file."""
    problems = []
    for row in queue or []:
        if row["state"] != "ready":
            continue
        problems += attacker_win_problems(row)
        problems += control_problems(row)
        problems += prior_art_problems(root, row)
        problems += basis_problems(root, row)
    return problems


def claims_debt(root, queue):
    """Rows that can reach `ready` and cannot yet make the declarations, named rather than failed.

    The rule is new and the estate's rows predate it. Failing every one of them tonight would be a red that says
    nothing about the row about to be filed, and rewriting another lane's row is not this gate's work: they are
    named here so a lane knows what it owes before it moves its row to ready.
    """
    out = []
    for row in queue or []:
        if row["state"] == "ready" or row["state"] in TERMINAL:
            continue
        owed = []
        cell = (row.get("attacker_win") or "").strip()
        if not cell or not evidence(cell):
            owed.append("attacker_win")
        if not (row.get("control") or "").strip():
            owed.append("control")
        if prior_art_problems(root, row):
            owed.append("prior art")
        if basis_problems(root, row):
            owed.append("basis")
        if owed:
            out.append(f"{row['id']} ({', '.join(owed)})")
    return out


PROOF = (
    dict(
        name='MM-1, Mattermost, as filed',
        why="""filed 2026-12-05 on his friend's Bugcrowd account. The VRT was set to BAC > IDOR > Modify/View Sensitive Information, the state went to Not applicable, and the report was marked a duplicate of a published report on the same route (OUTCOMES.md O-16, O-17).""",
        refused={"attacker_win.no_loss", "basis.repeat", "control.missing", "prior_art.missing"},
        row=dict(
            id='MM-1',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-16 - this is O-16 as filed: a team member posting into a private channel they cannot read, and the programme called it a configuration option',
            programme='mattermost',
            asset='cloud instance',
            cls='authorization',
            impact="the status-updates endpoint fetches a private channel's posts with the plugin's own privileges",
            bar='yes - private channel content',
            attacker_win='yes - a team member can post a status update into a private channel they cannot read; measured: reproduced on 12.1.1 with Playbooks 2.12.1, POST /plugins/playbooks/api/v0/runs/{run_id}/status-updates returned 200',
            state='ready',
            title='Team member posts into a private channel they cannot read',
            draft='programmes/mattermost/findings/MM-1-private-channel-status-update',
            lane='Chain runner',
        ),
        dupecheck="""# DUPECHECK - MM-1

disclosed list: open - the programme's published reports were not read: the signed-in session was the one browser
per config that keeps cookies and another task held it, so the list was never seen. This column stays open.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for status-updates and
getStatusUpdates before the pack was written, and neither held a row.""",
    ),
    dict(
        name='MM-1 with the prior-art search written down',
        why="""the same row with the search recorded: it finds the published report on the same route and the row has nothing to say about how it differs. The duplicate, found before filing instead of after.""",
        refused={"attacker_win.no_loss", "basis.repeat", "control.missing", "prior_art.no_difference"},
        row=dict(
            id='MM-1',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-16 - this is O-16 as filed: a team member posting into a private channel they cannot read, and the programme called it a configuration option',
            programme='mattermost',
            asset='cloud instance',
            cls='authorization',
            impact="the status-updates endpoint fetches a private channel's posts with the plugin's own privileges",
            bar='yes - private channel content',
            attacker_win='yes - a team member can post a status update into a private channel they cannot read; measured: reproduced on 12.1.1 with Playbooks 2.12.1, POST /plugins/playbooks/api/v0/runs/{run_id}/status-updates returned 200',
            state='ready',
            title='Team member posts into a private channel they cannot read',
            draft='programmes/mattermost/findings/MM-1-private-channel-status-update',
            lane='Chain runner',
        ),
        dupecheck="""# DUPECHECK - MM-1

disclosed list: closed - the programme's published reports read for status-updates and getStatusUpdates; one
published report returned, "IDOR in Playbooks Plugin allows unauthorized access to Private Channel status updates
via getStatusUpdates API".
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for the same terms, no row.
prior art: searched: the programme's published reports (the Bugcrowd engagement's disclosed reports for the
Playbooks plugin) and the programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for
status-updates, getStatusUpdates and the run status-update route; found: a published report on the same route and
the same private-channel object; differs: none - same route, same object, same missing channel check""",
    ),
    dict(
        name='F10, Superdrug loyalty search, as filed',
        why="""filed 2026-12-06 on Intigriti, closed Informative: the programme's own words were that the behaviour had already been reviewed and is intended by design (O-15).""",
        refused={"attacker_win.restatement", "basis.repeat", "control.missing", "prior_art.missing"},
        row=dict(
            id='F10',
            basis='knowledge: _knowledge/classes/knowledge/ANON-READ.md row ANON-1; lesson: O-15 - this is O-15: the loyalty search behaviour the programme had already reviewed and called intended by design',
            programme='superdrug',
            asset='api.superdrug.com',
            cls='authorization',
            impact='the loyalty search endpoint returns card numbers and member email addresses for a name, date of birth and postcode',
            bar="no - the behaviour is the programme's stated design",
            attacker_win="yes - the endpoint returns card numbers and email addresses when queried with last name, date of birth and postcode; measured: POST /api/v2/sd/customers/loyalty/search returned 200 with three members' card numbers",
            state='ready',
            title='Loyalty search returns card numbers and email addresses',
            draft='programmes/superdrug/02-findings/F10-loyalty-search',
            lane='Superdrug fixture lane',
        ),
        dupecheck="""# DUPECHECK - F10

disclosed list: closed - the programme's published reports read for the loyalty search path; nothing on the
endpoint itself.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for loyalty, card number and
api.superdrug.com; no row on this path.""",
    ),
    dict(
        name="F10 with the programme's own answer found",
        why="""the same row with the programme's own answer recorded as prior art. It is the same behaviour the programme already reviewed.""",
        refused={"attacker_win.restatement", "basis.repeat", "control.missing", "prior_art.no_difference"},
        row=dict(
            id='F10',
            basis='knowledge: _knowledge/classes/knowledge/ANON-READ.md row ANON-1; lesson: O-15 - this is O-15: the loyalty search behaviour the programme had already reviewed and called intended by design',
            programme='superdrug',
            asset='api.superdrug.com',
            cls='authorization',
            impact='the loyalty search endpoint returns card numbers and member email addresses for a name, date of birth and postcode',
            bar="no - the behaviour is the programme's stated design",
            attacker_win="yes - the endpoint returns card numbers and email addresses when queried with last name, date of birth and postcode; measured: POST /api/v2/sd/customers/loyalty/search returned 200 with three members' card numbers",
            state='ready',
            title='Loyalty search returns card numbers and email addresses',
            draft='programmes/superdrug/02-findings/F10-loyalty-search',
            lane='Superdrug fixture lane',
        ),
        dupecheck="""# DUPECHECK - F10

disclosed list: closed - the programme's published reports read for the loyalty search path; nothing published on
the endpoint itself.
own record: closed - the programme's own answer is in submissions/OUTCOMES.md O-15: the behaviour "has already been
reviewed by the program team, who confirmed that this is intended functionality by design".
prior art: searched: the programme's published reports (the Intigriti programme's disclosed reports) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for loyalty, card number and
the search path; found: the programme's own answer that this behaviour was already reviewed and is intended by
design; differs: none - the candidate is the same behaviour the programme reviewed""",
    ),
    dict(
        name='F10, seeded: only the win is wrong',
        why="""a control written and the prior-art search clear, so the declaration is the only thing left wrong. If the attacker-win check is removed this case goes green and the proof fails.""",
        refused={"attacker_win.restatement"},
        row=dict(
            id='F10',
            basis="knowledge: _knowledge/classes/knowledge/ANON-READ.md row ANON-1; lesson: O-15 - unlike O-15's signed-in member read, this row is the same search re-measured from an unauthenticated caller after the 2026-12-09 change",
            programme='superdrug',
            asset='api.superdrug.com',
            cls='authorization',
            impact='the loyalty search endpoint returns card numbers and member email addresses for a name, date of birth and postcode',
            bar="no - the behaviour is the programme's stated design",
            attacker_win="yes - the endpoint returns card numbers and email addresses when queried with last name, date of birth and postcode; measured: POST /api/v2/sd/customers/loyalty/search returned 200 with three members' card numbers",
            state='ready',
            title='Loyalty search returns card numbers and email addresses',
            draft='programmes/superdrug/02-findings/F10-loyalty-search',
            lane='Superdrug fixture lane',
            control="same actor: the same unauthenticated caller; the programme's own member search in the app; GET /api/v2/sd/customers/loyalty/search?member_id=own; returned nothing for a member the caller does not own",
        ),
        dupecheck="""# DUPECHECK - F10

disclosed list: closed - the programme's published reports read for the loyalty search path; nothing published.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for loyalty and card number; no row.
prior art: searched: the programme's published reports (the Intigriti programme's disclosed reports) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for loyalty and the search
path; found: nothing on this endpoint""",
    ),
    dict(
        name='O-10, HitPay: a status change and no loss',
        why="""another customer's unpaid order cancelled through the public return URL, rejected under rule 3.9 (O-10): 'only changes an order status, which is not sensitive enough to be accepted'. The win, the control and the prior-art search are all present and all well formed.""",
        refused={"attacker_win.no_loss"},
        row=dict(
            id='O10',
            basis="knowledge: _knowledge/classes/knowledge/BUSINESS-LOGIC.md row BL-7; lesson: O-10 - unlike O-10's unpaid-order cancellation, this row flips the status of an order the caller has paid for",
            programme='wordpress-plugins',
            asset='hitpay',
            cls='business_logic',
            impact="cancelling other customers' unpaid orders through the public return URL",
            bar='no - a status change only, nothing obtained',
            attacker_win="yes - the attacker cancels another customer's unpaid order through the public return URL; measured: POST /?wc-api=hitpay_return with a second account's order key returned 200 and the order status moved to cancelled",
            state='ready',
            title="Other customers' unpaid orders cancelled through the public return URL",
            draft='programmes/wordpress-plugins/findings/O10-hitpay-cancel',
            lane='Patchstack lane',
            control="same actor: the same unauthenticated visitor; the plugin's own documented return URL path; POST /?wc-api=hitpay_return for the attacker's own order; returned the order page and changed nothing on the second account's order",
        ),
        dupecheck="""# DUPECHECK - O10

disclosed list: closed - the programme's published reports read for the HitPay return URL; nothing published.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for hitpay and return URL; no row.
prior art: searched: the programme's published reports (Patchstack's published reports for the plugin) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for hitpay and the return
URL; found: nothing""",
    ),
    dict(
        name='O-14, spectra-blocks: the one valid answer in seventeen',
        why="""reported 2026-12-03, reproduced and fixed in 1.0.18 (O-14). Every declaration is made, so this is the case that has to pass: a gate that refuses this one is not a gate, it is a wall.""",
        refused=set(),
        row=dict(
            id='O14',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-14 - unlike the sixteen dead rows around it, O-14 is the one answer a programme accepted, and this row is that answer rather than a repeat of it',
            programme='spectra-blocks',
            asset='spectra-blocks 1.0.17',
            cls='authorization',
            impact='the Abilities API ability search-posts-by-block is registered readonly, so its only gate is edit_posts and the query has no per-post authorization check, returning private, draft, pending and scheduled posts to a Contributor',
            bar="yes - other users' unpublished content",
            attacker_win="yes - a Contributor reads other users' private drafts and pending posts through the Abilities API ability; measured: POST /wp-json/wp-abilities/v1/abilities/spectra-blocks/search-posts-by-block/run with a Contributor cookie returned 200 with six draft posts authored by other users",
            state='ready',
            title="Contributor reads other users' private drafts through the Abilities API",
            draft='programmes/wordpress-plugins/findings/spectra-blocks-search-posts-by-block',
            lane='WordPress lane',
            control="same actor: the same Contributor account; core's own REST API, GET /wp-json/wp/v2/posts?status=draft&context=edit; returned 403 rest_cannot_read_status_draft and no posts",
        ),
        dupecheck="""# DUPECHECK - O14

disclosed list: closed - the programme's published reports read for search-posts-by-block and the Abilities API;
nothing published on either.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for spectra-blocks, abilities and
search-posts-by-block; no row.
prior art: searched: the programme's published reports (the plugin directory's changelog and the
programme's published reports) and the programme's own prior answers in submissions/OUTCOMES.md and
submissions/_SUBMITTED.md for search-posts-by-block and the Abilities API; found: nothing on the ability or the
endpoint""",
    ),
    dict(
        name='O-14, seeded: the prior-art search was never recorded',
        why="""the passing row with the prior-art line struck out, so nothing shows the programme had not already answered it.""",
        refused={"prior_art.missing"},
        row=dict(
            id='O14',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-14 - unlike the sixteen dead rows around it, O-14 is the one answer a programme accepted, and this row is that answer rather than a repeat of it',
            programme='spectra-blocks',
            asset='spectra-blocks 1.0.17',
            cls='authorization',
            impact='the Abilities API ability search-posts-by-block is registered readonly, so its only gate is edit_posts and the query has no per-post authorization check, returning private, draft, pending and scheduled posts to a Contributor',
            bar="yes - other users' unpublished content",
            attacker_win="yes - a Contributor reads other users' private drafts and pending posts through the Abilities API ability; measured: POST /wp-json/wp-abilities/v1/abilities/spectra-blocks/search-posts-by-block/run with a Contributor cookie returned 200 with six draft posts authored by other users",
            state='ready',
            title="Contributor reads other users' private drafts through the Abilities API",
            draft='programmes/wordpress-plugins/findings/spectra-blocks-search-posts-by-block',
            lane='WordPress lane',
            control="same actor: the same Contributor account; core's own REST API, GET /wp-json/wp/v2/posts?status=draft&context=edit; returned 403 rest_cannot_read_status_draft and no posts",
        ),
        dupecheck="""# DUPECHECK - O14

disclosed list: closed - the programme's published reports read for search-posts-by-block and the Abilities API;
nothing published on either.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for spectra-blocks, abilities and
search-posts-by-block; no row.""",
    ),
    dict(
        name='O-14, seeded: the control was never measured',
        why="""the passing row with the control cell emptied, so nothing shows the sanctioned path refusing the same actor.""",
        refused={"control.missing"},
        row=dict(
            id='O14',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-14 - unlike the sixteen dead rows around it, O-14 is the one answer a programme accepted, and this row is that answer rather than a repeat of it',
            programme='spectra-blocks',
            asset='spectra-blocks 1.0.17',
            cls='authorization',
            impact='the Abilities API ability search-posts-by-block is registered readonly, so its only gate is edit_posts and the query has no per-post authorization check, returning private, draft, pending and scheduled posts to a Contributor',
            bar="yes - other users' unpublished content",
            attacker_win="yes - a Contributor reads other users' private drafts and pending posts through the Abilities API ability; measured: POST /wp-json/wp-abilities/v1/abilities/spectra-blocks/search-posts-by-block/run with a Contributor cookie returned 200 with six draft posts authored by other users",
            state='ready',
            title="Contributor reads other users' private drafts through the Abilities API",
            draft='programmes/wordpress-plugins/findings/spectra-blocks-search-posts-by-block',
            lane='WordPress lane',
        ),
        dupecheck="""# DUPECHECK - O14

disclosed list: closed - the programme's published reports read for search-posts-by-block and the Abilities API;
nothing published on either.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for spectra-blocks, abilities and
search-posts-by-block; no row.
prior art: searched: the programme's published reports (the plugin directory's changelog and the
programme's published reports) and the programme's own prior answers in submissions/OUTCOMES.md and
submissions/_SUBMITTED.md for search-posts-by-block and the Abilities API; found: nothing on the ability or the
endpoint""",
    ),
    dict(
        name='O-14, seeded: the control was run as a different actor',
        why="""the passing row with the control measured from a second, unprivileged account. That proves something about that account, not about the actor whose access is in question.""",
        refused={"control.same_actor"},
        row=dict(
            id='O14',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-14 - unlike the sixteen dead rows around it, O-14 is the one answer a programme accepted, and this row is that answer rather than a repeat of it',
            programme='spectra-blocks',
            asset='spectra-blocks 1.0.17',
            cls='authorization',
            impact='the Abilities API ability search-posts-by-block is registered readonly, so its only gate is edit_posts and the query has no per-post authorization check, returning private, draft, pending and scheduled posts to a Contributor',
            bar="yes - other users' unpublished content",
            attacker_win="yes - a Contributor reads other users' private drafts and pending posts through the Abilities API ability; measured: POST /wp-json/wp-abilities/v1/abilities/spectra-blocks/search-posts-by-block/run with a Contributor cookie returned 200 with six draft posts authored by other users",
            state='ready',
            title="Contributor reads other users' private drafts through the Abilities API",
            draft='programmes/wordpress-plugins/findings/spectra-blocks-search-posts-by-block',
            lane='WordPress lane',
            control="a second, unprivileged account; core's own REST API, GET /wp-json/wp/v2/posts?status=draft&context=edit; returned nothing",
        ),
        dupecheck="""# DUPECHECK - O14

disclosed list: closed - the programme's published reports read for search-posts-by-block and the Abilities API;
nothing published on either.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for spectra-blocks, abilities and
search-posts-by-block; no row.
prior art: searched: the programme's published reports (the plugin directory's changelog and the
programme's published reports) and the programme's own prior answers in submissions/OUTCOMES.md and
submissions/_SUBMITTED.md for search-posts-by-block and the Abilities API; found: nothing on the ability or the
endpoint""",
    ),
    dict(
        name='O-14, seeded: prior art found, no difference stated',
        why="""the passing row with a published advisory on the same ability recorded as found and no `differs:` clause.""",
        refused={"prior_art.differs"},
        row=dict(
            id='O14',
            basis='knowledge: _knowledge/classes/knowledge/IDOR-ADMIN.md row IDOR-5; lesson: O-14 - unlike the sixteen dead rows around it, O-14 is the one answer a programme accepted, and this row is that answer rather than a repeat of it',
            programme='spectra-blocks',
            asset='spectra-blocks 1.0.17',
            cls='authorization',
            impact='the Abilities API ability search-posts-by-block is registered readonly, so its only gate is edit_posts and the query has no per-post authorization check, returning private, draft, pending and scheduled posts to a Contributor',
            bar="yes - other users' unpublished content",
            attacker_win="yes - a Contributor reads other users' private drafts and pending posts through the Abilities API ability; measured: POST /wp-json/wp-abilities/v1/abilities/spectra-blocks/search-posts-by-block/run with a Contributor cookie returned 200 with six draft posts authored by other users",
            state='ready',
            title="Contributor reads other users' private drafts through the Abilities API",
            draft='programmes/wordpress-plugins/findings/spectra-blocks-search-posts-by-block',
            lane='WordPress lane',
            control="same actor: the same Contributor account; core's own REST API, GET /wp-json/wp/v2/posts?status=draft&context=edit; returned 403 rest_cannot_read_status_draft and no posts",
        ),
        dupecheck="""# DUPECHECK - O14

disclosed list: closed - the programme's published reports read for search-posts-by-block and the Abilities API;
nothing published on either.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for spectra-blocks, abilities and
search-posts-by-block; no row.
prior art: searched: the programme's published reports (the plugin directory's changelog) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for search-posts-by-block and
the Abilities API; found: a published advisory naming the same ability, dated 2026-11-30""",
    ),
    dict(
        name='O-10, HitPay re-filed: the lesson names the dead row and no difference',
        why="""the same class on the same programme as O-08, O-10 and O-11, with a knowledge row behind it and a lesson that names O-10 without one word about how this candidate differs. The win, the control and the prior-art search are all sound, so the basis is the only thing refused - and this is the row that would have been filed a second time.""",
        refused={"basis.repeat"},
        row=dict(
            id='WP-10',
            programme='wordpress-plugins',
            asset='hitpay-payment-gateway',
            cls='authorization',
            impact="another customer's unpaid order cancelled through the public return URL",
            bar="yes - the programme pays for a loss, not for a status",
            attacker_win="yes - the attacker obtains another customer's order state and cancels the order before the merchant ships; measured: GET /?wc-api=hitpay&cancel_order=ORDER-1042 with no cookie answered 200, and the order then read cancelled for an order the caller does not own",
            state='ready',
            title="Cancelling other customers' unpaid orders through the public return URL",
            draft='programmes/wordpress-plugins/findings/WP-10-hitpay-cancel',
            lane='WordPress lane',
            control="same actor: the same unauthenticated caller; the order's own return URL, opened from the merchant's account; GET /?wc-api=hitpay&cancel_order=OWN-1042; returned nothing for an order the caller does own",
            basis="knowledge: _knowledge/classes/knowledge/BUSINESS-LOGIC.md row BL-7; lesson: O-10 - cancelling another customer's unpaid order through the public return URL, as filed",
        ),
        dupecheck="""# DUPECHECK - WP-10

disclosed list: closed - the programme's published reports read for the HitPay return URL; nothing published on
the parameter.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for hitpay and cancel_order; no
row on this parameter.
prior art: searched: the programme's published reports (the patchstack programme's published reports) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for hitpay and the return
URL; found: nothing on the cancel_order parameter""",
    ),
    dict(
        name='WP-11, the knowledge row it names is not in the file',
        why="""every other declaration sound, the knowledge path resolving, and the row it names absent from that file: the class is opened from a blank page with a citation in front of it.""",
        refused={"basis.no_row"},
        row=dict(
            id='WP-11',
            programme='wordpress-plugins',
            asset='hitpay-payment-gateway',
            cls='authorization',
            impact="another customer's unpaid order cancelled through the public return URL",
            bar="yes - the programme pays for a loss, not for a status",
            attacker_win="yes - the attacker obtains another customer's order state and cancels the order before the merchant ships; measured: GET /?wc-api=hitpay&cancel_order=ORDER-1042 with no cookie answered 200, and the order then read cancelled for an order the caller does not own",
            state='ready',
            title="Cancelling other customers' unpaid orders through the public return URL",
            draft='programmes/wordpress-plugins/findings/WP-11-hitpay-cancel',
            lane='WordPress lane',
            control="same actor: the same unauthenticated caller; the order's own return URL, opened from the merchant's account; GET /?wc-api=hitpay&cancel_order=OWN-1042; returned nothing for an order the caller does own",
            basis="knowledge: _knowledge/classes/knowledge/BUSINESS-LOGIC.md row BL-99; lesson: O-10 - unlike O-10's unpaid-order cancellation, this row cancels an order the caller has paid for",
        ),
        knowledge_files={"_knowledge/classes/knowledge/BUSINESS-LOGIC.md": "| Row | First test |\n| --- | --- |\n| BL-7 | The legitimate run, recorded as a number |\n"},
        dupecheck="""# DUPECHECK - WP-11

disclosed list: closed - the programme's published reports read for the HitPay return URL; nothing published.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for hitpay and cancel_order.
prior art: searched: the programme's published reports (the patchstack programme's published reports) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for hitpay and the return
URL; found: nothing on the cancel_order parameter""",
    ),
    dict(
        name='WP-12, the knowledge path does not resolve',
        why="""a citation to a file that is not in the tree: the basis cannot be checked, and a row whose basis cannot be read is not a row that is built on anything.""",
        refused={"basis.unreadable"},
        row=dict(
            id='WP-12',
            programme='wordpress-plugins',
            asset='hitpay-payment-gateway',
            cls='authorization',
            impact="another customer's unpaid order cancelled through the public return URL",
            bar="yes - the programme pays for a loss, not for a status",
            attacker_win="yes - the attacker obtains another customer's order state and cancels the order before the merchant ships; measured: GET /?wc-api=hitpay&cancel_order=ORDER-1042 with no cookie answered 200, and the order then read cancelled for an order the caller does not own",
            state='ready',
            title="Cancelling other customers' unpaid orders through the public return URL",
            draft='programmes/wordpress-plugins/findings/WP-12-hitpay-cancel',
            lane='WordPress lane',
            control="same actor: the same unauthenticated caller; the order's own return URL, opened from the merchant's account; GET /?wc-api=hitpay&cancel_order=OWN-1042; returned nothing for an order the caller does own",
            basis="knowledge: _knowledge/classes/knowledge/AUTHORIZATION.md row BL-7; lesson: O-10 - unlike O-10's unpaid-order cancellation, this row cancels an order the caller has paid for",
        ),
        knowledge_files={},
        dupecheck="""# DUPECHECK - WP-12

disclosed list: closed - the programme's published reports read for the HitPay return URL; nothing published.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for hitpay and cancel_order.
prior art: searched: the programme's published reports (the patchstack programme's published reports) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for hitpay and the return
URL; found: nothing on the cancel_order parameter""",
    ),
    dict(
        name='WP-13, no basis cell at all',
        why="""the row a lane writes when it starts from a blank page: three declarations made and nothing behind the class. The gate refuses it by name rather than letting it file.""",
        refused={"basis.missing"},
        row=dict(
            id='WP-13',
            programme='wordpress-plugins',
            asset='hitpay-payment-gateway',
            cls='authorization',
            impact="another customer's unpaid order cancelled through the public return URL",
            bar="yes - the programme pays for a loss, not for a status",
            attacker_win="yes - the attacker obtains another customer's order state and cancels the order before the merchant ships; measured: GET /?wc-api=hitpay&cancel_order=ORDER-1042 with no cookie answered 200, and the order then read cancelled for an order the caller does not own",
            state='ready',
            title="Cancelling other customers' unpaid orders through the public return URL",
            draft='programmes/wordpress-plugins/findings/WP-13-hitpay-cancel',
            lane='WordPress lane',
            control="same actor: the same unauthenticated caller; the order's own return URL, opened from the merchant's account; GET /?wc-api=hitpay&cancel_order=OWN-1042; returned nothing for an order the caller does own",
        ),
        dupecheck="""# DUPECHECK - WP-13

disclosed list: closed - the programme's published reports read for the HitPay return URL; nothing published.
own record: clear - submissions/_SUBMITTED.md and submissions/OUTCOMES.md grepped for hitpay and cancel_order.
prior art: searched: the programme's published reports (the patchstack programme's published reports) and the
programme's own prior answers in submissions/OUTCOMES.md and submissions/_SUBMITTED.md for hitpay and the return
URL; found: nothing on the cancel_order parameter""",
    ),

    dict(
        name='no ready row at all: the gate has no subject, and says so',
        why="""on 2026-12-16 submissions/_QUEUE.md carried 34 rows and not one of them was `ready`. The gate printed
`DUPE-GATE: every ready row carries a duplicate check beside its draft` and `CLAIMS: 0 ready row(s), each carrying an
attacker win with its measurement, ...` - two universals over an empty set, in the voice of a pass, on a run that
exited 0. A reader summarising either line reports the report gate as green on a night it judged nothing. This case
fails while those sentences are printed without naming their subject, which is what makes the fix a fix.""",
        refused=set(),
        row=dict(
            id='F1',
            basis='',
            programme='superdrug',
            asset='videogp-api.superdrug.com',
            cls='authorization',
            impact="the live appointment schedule served to anonymous callers",
            bar='no - slots and internal ids, no customer data',
            attacker_win='yes - plain curl, no cookie, token or session',
            state='gated - unpark on: a customer field returned to an anonymous caller',
            title='Video GP appointment schedule served to anonymous callers',
            draft='programmes/superdrug/findings/videogp-unauth-schedule',
            lane='Superdrug fixture lane',
        ),
        expect='NO SUBJECT',
        reject='every ready row carries a duplicate check',
    ),
)

# The refusals a case has to be able to produce. A check that no case raises is a check nobody is testing, so this is
# asserted rather than assumed: remove one from this file and `--prove` fails instead of going quietly green.
PROVEN_BY_CASES = {
    "attacker_win.restatement", "attacker_win.no_loss",
    "control.missing", "control.same_actor",
    "prior_art.missing", "prior_art.differs", "prior_art.no_difference",
    "basis.missing", "basis.no_row", "basis.repeat", "basis.unreadable",
}
ROW_ORDER = ["id", "programme", "asset", "cls", "impact", "bar", "attacker_win", "state", "title", "draft", "date",
             "lane", "control", "basis"]
# The dead submissions a fixture tree carries: enough of submissions/OUTCOMES.md for the basis check to read the
# class and the surface it was answered on, and nothing that a verdict count would pick up.
FIXTURE_OUTCOMES = """# OUTCOMES - fixture rows, for the basis check

O-08 | wordpress-plugins | authorization | broken access control reading customers' order details | 2026-12-02 | unknown | patchstack | wordpress-plugins | rejected, rule 3.9 | not significant enough | 60b38122 | do not retry | fixture | fixture
O-10 | wordpress-plugins | authorization | cancelling other customers' unpaid orders through the public return URL | 2026-12-02 | unknown | patchstack | wordpress-plugins | rejected, rule 3.9 | only changes an order status | 49dacb33 | do not retry | fixture | fixture
O-11 | wordpress-plugins | authorization | publishing other users' draft listings | 2026-12-02 | unknown | patchstack | wordpress-plugins | rejected, rule 3.9 | only changes a post's status | e1020c23 | do not retry | fixture | fixture
O-14 | spectra-blocks 1.0.17 | authorization | private, draft, pending and scheduled posts returned to a Contributor | 2026-12-03 | unknown | patchstack | wordpress-plugins | fixed in 1.0.18 | valid, no payout | S-025 | do not retry | fixture | fixture
O-15 | api.superdrug.com | authorization | unauthenticated disclosure of full loyalty member records | 2026-12-06 | unknown | intigriti | superdrug | informative | intended functionality by design | ASWATSON-1 | do not retry | fixture | fixture
O-16 | bugcrowd-tawfik-2026.cloud.mattermost.com | authorization | a team member can post into a private channel they cannot read | 2026-12-05 | unknown | bugcrowd | mattermost | Not applicable | no security impact | S-001 | do not retry | fixture | fixture
O-17 | bugcrowd-tawfik-2026.cloud.mattermost.com | authorization | the Playbooks status-updates read of a private channel | 2026-12-07 | unknown | bugcrowd | mattermost | Not applicable, duplicate | already known | S-002 | do not retry | fixture | fixture"""
REFUSAL_LINE = re.compile(r"(?m)^\s+CLAIMS (\S+) (\S+):\s*(.*)$")


def proof_row(cells):
    """One queue row, in the column order the queue header declares."""
    return "| " + " | ".join(str(cells.get(k, "")) for k in ROW_ORDER) + " |"


def proof_tree(tmp, header, row, dupecheck, knowledge_files=None):
    """A tree just large enough to judge one row: the queue, a ledger, a register, a draft folder and the
    knowledge row its basis names."""
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    slug, draft = cells[1], cells[9].strip("`").rstrip("/")
    os.makedirs(os.path.join(tmp, "submissions"), exist_ok=True)
    with open(os.path.join(tmp, "submissions", "_QUEUE.md"), "w", encoding="utf-8") as fh:
        fh.write(header + "\n" + row + "\n")
    with open(os.path.join(tmp, "submissions", "_SUBMITTED.md"), "w", encoding="utf-8") as fh:
        fh.write("# no rows: this tree exists to judge one queue row\n")
    with open(os.path.join(tmp, "submissions", "OUTCOMES.md"), "w", encoding="utf-8") as fh:
        fh.write(FIXTURE_OUTCOMES + "\n")
    if knowledge_files is None:
        # The file the basis names, carrying the row it names: a case that wants a missing file or a missing
        # row passes `knowledge_files` itself, so the fixture never invents the row a case is testing.
        m = KNOWLEDGE.search(cells[ROW_ORDER.index("basis")] if len(cells) > ROW_ORDER.index("basis") else "")
        knowledge_files = ({m.group(1): f"| Row | First test |\n| --- | --- |\n| {m.group(2)} | fixture row |\n"}
                           if m else {})
    for rel, body in knowledge_files.items():
        full = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(body)
    programme = os.path.join(tmp, "programmes", slug)
    os.makedirs(programme, exist_ok=True)
    with open(os.path.join(programme, "EXCLUSIONS.md"), "w", encoding="utf-8") as fh:
        fh.write("# exclusions - none published in this fixture\n\n- Read: 2026-12-10\n")
    folder = os.path.join(tmp, draft)
    os.makedirs(folder, exist_ok=True)
    if dupecheck:
        with open(os.path.join(folder, "DUPECHECK.md"), "w", encoding="utf-8") as fh:
            fh.write(dupecheck + "\n")


def prove(repo):
    """Replay the two dead submissions and the one that lived, and check the gate says what each case says.

    Three properties, not just an exit code: the refusals are exactly the set the case names, an extra refusal
    failing a case as loudly as a missing one; the passing case still passes, so the gate is not a wall; and every
    check the cases claim to exercise is actually raised, so deleting a check fails the proof rather than a case.
    """
    qpath = os.path.join(repo, "submissions", "_QUEUE.md")
    text = read(qpath) if os.path.isfile(qpath) else ""
    lines = text.splitlines()
    header = ""
    for i, line in enumerate(lines):
        if re.match(r"^\|\s*id\s*\|", line):
            header = "\n".join(lines[i:i + 2])
            break
    if not header or "control" not in header or "basis" not in header:
        print("::error::submissions/_QUEUE.md carries no `control` or no `basis` column, so the proof cannot read "
              "the declaration")
        return 2
    failures, raised = [], set()
    for case in PROOF:
        with tempfile.TemporaryDirectory() as tmp:
            proof_tree(tmp, header, proof_row(case["row"]), case.get("dupecheck"),
                       case["knowledge_files"] if "knowledge_files" in case else None)
            proc = subprocess.run([sys.executable, os.path.abspath(__file__), "--root", tmp],
                                  capture_output=True, text=True)
        got = {check for _rid, check, _msg in REFUSAL_LINE.findall(proc.stdout)}
        raised |= got
        problems = []
        if got != case["refused"]:
            problems.append(f"the case says {sorted(case['refused']) or 'no refusal'} and the gate said "
                            f"{sorted(got) or 'no refusal'}")
        if case["refused"] and proc.returncode != 1:
            problems.append(f"refused by the gate but exit code {proc.returncode}, not 1")
        if not case["refused"] and proc.returncode != 0:
            tail = (proc.stdout.strip().splitlines() or proc.stderr.strip().splitlines() or [""])[-1]
            problems.append(f"this row should pass and the gate exited {proc.returncode}: {tail}")
        # A case can assert what the gate prints, not only which refusals it raises: the refusal set cannot see a
        # line that reads as a pass over an empty set, because that line raises nothing at all.
        if "expect" in case and case["expect"] not in proc.stdout:
            problems.append(f"the case requires the gate to print {case['expect']!r} and it printed no such line")
        if "reject" in case and case["reject"] in proc.stdout:
            problems.append(f"the case requires the gate not to print {case['reject']!r} and it printed it")
        print(f"  {'FAIL' if problems else 'ok  '}  {case['name']}: refused by {', '.join(sorted(got)) or 'nothing'}")
        failures += [f"{case['name']}: {p}" for p in problems]
    missing = PROVEN_BY_CASES - raised
    if missing:
        failures.append("no case produced these refusals, so the check behind them is gone or no longer fires: "
                        + ", ".join(sorted(missing)))
    print(f"\n{len(PROOF)} case(s), {len(failures)} failure(s), {len(raised)} distinct refusal(s) produced")
    for problem in failures:
        print(f"FAIL: {problem}")
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--write", action="store_true",
                    help="Regenerate section 0 of _shared/AHEAD.md from the value this run computed")
    ap.add_argument("--page", default="",
                    help="The page --write/--check reads (default _shared/AHEAD.md); a fixture path for the cases")
    ap.add_argument("--check", action="store_true",
                    help="Compare section 0 of _shared/AHEAD.md with this run's value; exit 1 when they disagree")
    ap.add_argument("--fail-on-stale", action="store_true",
                    help="exit non-zero when any register is older than the staleness window")
    ap.add_argument("--prove", action="store_true",
                    help="replay the claim-gate proof cases (the two dead submissions and the one that lived) and exit")
    a = ap.parse_args()
    if a.prove:
        return prove(a.root)

    rows = record_rows(a.root) or ledger(a.root)
    rows, added = outcomes_rows(a.root, rows)
    dv = derived_verdicts(a.root)
    held, shared = [], []
    rec_ids = {r["id"] for r in rows}
    sub_ids = submitted_ids(a.root)
    for r in rows:
        if r["id"] not in dv:
            continue
        if r["id"] in ID_SPACE_DISAGREES:
            held.append(r["id"])
            continue
        r["derived"] = dv[r["id"]][0]
    for rid in sorted(ID_SPACE_DISAGREES):
        if rid in rec_ids and rid in sub_ids:
            shared.append(rid)
    num = ahead(rows)
    reg = registers(a.root)
    today = TODAY
    for slug, r in reg.items():
        r["age"] = None
        if r["read"]:
            y, m, d = (int(x) for x in r["read"].split("-"))
            r["age"] = (today - date(y, m, d)).days
    stale = sorted((slug, r["age"]) for slug, r in reg.items()
                   if r["age"] is not None and r["age"] > STALE_DAYS)
    qpath = os.path.join(a.root, "submissions", "_QUEUE.md")
    lane_i, _kind_i, control_i, basis_i = (queue_columns(read(qpath)) if os.path.isfile(qpath)
                                           else (None, None, None, None))
    queue = gate(a.root, reg, control_i, basis_i)
    dupe = dupe_ready(a.root, queue)
    # Named `refused` rather than `claims`: `claims` is prose_ready's result further down this function, and two
    # meanings under one name is how a gate reports green on a row it refused.
    refused = claims_ready(a.root, queue)
    owed = claims_debt(a.root, queue)
    active = [r for r in (queue or [])
              if r["state"] == "ready" or (r["state"] == "gated" and (r.get("kind") or "").lower() == "measurement")]
    queued = [r for r in (queue or []) if r["state"] == "queued"]

    if a.json:
        print(json.dumps({"ahead": num, "registers": {k: v["bars"] and len(v["kills"]) for k, v in reg.items()},
                          "queue": queue}, indent=2))
    else:
        v = num["ahead"]
        shown = "n/a" if v is None else f"{v:.2f}"
        tag = f"  provisional, n={num['answered']} < floor {num['floor']}" if num["provisional"] else ""
        print(f"AHEAD = {shown}{tag}")
        if a.write or a.check:
            # Section 0 is the estate's headline number and until now nothing wrote it: the page carried a
            # hand-copied value and said so. A stale headline is worse than no headline, so this is the only writer
            # and `--check` is the drift gate the loop runs.
            path = a.page or os.path.join(a.root, "_shared", "AHEAD.md")
            try:
                text = open(path, encoding="utf-8").read()
            except OSError:
                print("ahead: %s is missing, so there is no section 0 to write or check" % path)
                return 3
            new_text, hits = re.subn(r"\*\*AHEAD = [0-9.]+\*\*", "**AHEAD = %s**" % shown, text, count=1)
            if not hits:
                print("ahead: section 0 carries no `**AHEAD = <number>**` line, so nothing could be written - a "
                      "page without the line is a page this cannot keep true")
                return 3
            if a.check:
                if new_text != text:
                    now = re.search(r"\*\*AHEAD = ([0-9.]+)\*\*", text).group(1)
                    print("ahead: _shared/AHEAD.md says %s and this run computed %s - the headline is stale; run "
                          "`python3 scripts/ahead.py --write`" % (now, shown))
                    return 1
                print("ahead: _shared/AHEAD.md section 0 matches this run (%s)" % shown)
                return 0
            if new_text != text:
                open(path, "w", encoding="utf-8").write(new_text)
                print("ahead: wrote section 0 to _shared/AHEAD.md (%s)" % shown)
            else:
                print("ahead: _shared/AHEAD.md section 0 already says %s" % shown)
            return 0
        print(f"  answered by a programme: {num['answered']} of {num['rows']} rows "
              f"({num['pending']} sent and not answered, {num['not_filed']} not sent, "
              f"{num['unknown']} unknown, {num['unparsed']} unparsed, {num['unverified']} unverified)")
        if num["unverified"]:
            print(f"  unverified, outside the denominator: {', '.join(num['unverified_rows'])} "
                  f"(a verdict the record states and the mail does not show)")
            if num["ahead_range"]:
                lo, hi = num["ahead_range"]
                which = "that" if num["unverified"] == 1 else "those"
                print(f"  with {which} {num['unverified']} counted at each extreme the figure runs {lo:.2f} to {hi:.2f}: "
                      f"a range over a hole,")
                print(f"  not a rate. The {num['pending']} rows sent with no verdict put a floor under the sample as well.")
        if num["derived"]:
            print(f"  of the answered, {num['derived']} carry no verdict word in the status cell: "
                  f"read from the MISSING-TEXT table, and that is a gap in the ledger, not in this script")
        if shared:
            carried = f"{len(held)} of them carried a verdict this run and was held out" if held else "none carried a verdict this run"
            print(f"  id space: {', '.join(shared)} name different findings in _SUBMITTED.md and the filing "
                  f"record (spectra-blocks is S-025 in the record); {carried}")
        if added:
            print(f"  {added} answered row(s) came from submissions/OUTCOMES.md alone: the filing record does "
                  f"not hold them, and they count")
        if num["by_verdict"]:
            parts = ", ".join(f"{k} {v}" for k, v in sorted(num["by_verdict"].items()))
            print(f"  verdicts: {parts}")
        print()
        print("REGISTERS")
        if not reg:
            print("  none: no programme has a machine-readable exclusion register")
        for slug, r in reg.items():
            age = ""
            if r["read"]:
                age = f", read {r['age']}d ago"
            print(f"  {slug:<20} {len(r['kills']):>3} classes killed, {len(r['bars'])} bars{age}")
        if stale:
            print(f"  STALE (older than {STALE_DAYS}d): " + ", ".join(f"{k} ({v}d)" for k, v in stale))
        print()
        print("QUEUE")
        tri = os.path.join(a.root, "submissions", "_QUEUE-TRIAGE.md")
        tri_rows = [l for l in read(tri).splitlines() if l.startswith("| TRI-")] if os.path.isfile(tri) else []
        print(f"  loop staging: {len(tri_rows)} gated row(s) in submissions/_QUEUE-TRIAGE.md; that file is"
              f" staging, not the queue of record, and nothing is filed from it")
        if queue is None:
            print("  no submissions/_QUEUE.md")
        else:
            tally = {}
            for row in queue:
                tally[row["verdict"]] = tally.get(row["verdict"], 0) + 1
                print(f"  {row['id']:<4} {row['state']:<8} {row['verdict']:<6} {row['class']:<26} {row['why']}")
            print()
            print("  tally: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
            ready = [r for r in queue if r["state"] == "ready"]
            claims = prose_ready(a.root, qpath)
            if claims:
                print(f"  PROSE-READY: {len(claims)} claim(s) of readiness in a file with no `ready` row - "
                      f"a claim in prose is not a tracked candidate:")
                for rel, n, line in claims:
                    print(f"    {rel}:{n}  {line}")
            else:
                print("  PROSE-READY: 0 - every file that says it is staged has a `ready` row behind it")
            passing = [r for r in ready if r["verdict"] == "PASS"]
            print(f"  ready to file: {len(ready)} -> {len(passing)} after the gate")
            problems, enforceable = one_target(queue, lane_i is not None)
            for prob in problems:
                print(f"  {'ONE-TARGET' if enforceable else 'ONE-TARGET, NOT CHECKED'}: {prob}")
            if dupe:
                print(f"  DUPE-GATE: {len(dupe)} ready row(s) with no duplicate check beside the draft:")
                for prob in dupe:
                    print(f"    {prob}")
            elif ready:
                print("  DUPE-GATE: every ready row carries a duplicate check beside its draft")
            else:
                # A universal over an empty set is not a pass. On 2026-12-16 the queue carried 34 rows and none
                # was `ready`, and this line said "every ready row carries a duplicate check beside its draft" -
                # true, unmeasured, and read as green by anyone summarising the run. A zero has to say which zero.
                print(f"  DUPE-GATE: NO SUBJECT - 0 ready rows among {len(queue)} queue rows, so no duplicate check "
                      f"was judged. This is not a pass")
            if refused:
                print(f"  CLAIMS: {len(refused)} refusal(s) on ready row(s) - the four declarations a row has to "
                      f"carry before it can be filed:")
                for prob in refused:
                    print(f"    CLAIMS {prob}")
            elif ready:
                print(f"  CLAIMS: {len(ready)} ready row(s), each carrying an attacker win with its measurement, a "
                      f"control through the sanctioned path, a prior-art search, and the knowledge row it is "
                      f"built on with the dead submission it is not repeating")
            else:
                # Same defect as the DUPE-GATE line above, same night: "0 ready row(s), each carrying ..." is a
                # universal that held because it ranged over nothing.
                print(f"  CLAIMS: NO SUBJECT - 0 ready rows among {len(queue)} queue rows, so no claim was judged. "
                      f"This is not a pass")
            if owed:
                print(f"  CLAIMS, owed before a row moves to ready: {len(owed)} row(s) - " + "; ".join(owed))
            if queued:
                # A `queued` row is defined as waiting behind its lane's one target, so a row with no lane is
                # not that. Printed apart, because a line that calls an unassigned row "behind a lane" is how a
                # real queue item gets ignored: on 2026-12-07 two mattermost rows were counted behind a lane
                # that had stopped carrying them.
                behind = [r for r in queued if (r.get('lane') or '').strip().lower() not in ('', 'unassigned')]
                nolane = [r for r in queued if r not in behind]
                if behind:
                    print(f"  queued behind a lane's one target: {len(behind)} - " + "; ".join(
                        f"{r['id']} ({(r.get('lane') or 'none').strip() or 'none'}, "
                        f"{(r.get('programme') or '?')})" for r in behind))
                if nolane:
                    print(f"  queued with no lane to carry them: {len(nolane)} - " + "; ".join(
                        f"{r['id']} ({(r.get('programme') or '?')})" for r in nolane))
            if active:
                print("  active targets: " + "; ".join(
                    f"{r['id']} ({r['state']}" + (f", {r['kind']}" if r.get('kind') else "") +
                    f", lane {(r.get('lane') or 'none').strip() or 'none'})" for r in active))

    failing = [r for r in (queue or []) if r["state"] == "ready" and r["verdict"] != "PASS"]
    prose = prose_ready(a.root, qpath) if queue is not None else []
    if queue:
        problems, enforceable = one_target(queue, lane_i is not None)
        if enforceable and problems:
            print(f"FAIL: {len(problems)} one-target violation(s): " + "; ".join(problems))
            return 1
    if dupe:
        print(f"FAIL: {len(dupe)} ready row(s) with no duplicate check: " + "; ".join(dupe))
        return 1
    if refused:
        print(f"FAIL: {len(refused)} claim refusal(s) on ready row(s): " + "; ".join(refused))
        return 1
    if a.fail_on_stale and stale:
        if a.json:
            print(json.dumps({"stale": [{"programme": k, "days": v} for k, v in stale]}))
        print(f"FAIL: {len(stale)} register(s) older than {STALE_DAYS} days: "
              + ", ".join(f"{k} ({v}d)" for k, v in stale))
        return 2
    if prose:
        print(f"FAIL: {len(prose)} candidate(s) claim to be staged for submission with no `ready` row: "
              + "; ".join(f"{rel}:{n}" for rel, n, _l in prose))
        return 1
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())



