#!/usr/bin/env python3
"""report_gate.py - no report leaves this estate, or ARTEX, without a stored gate row.

Two arms, one enforcement point:

  the shape arm    the document a triager pays for: the nine mandatory sections ARTEX's
                   reporter prompt already demands (agent/promptcatalog.go, ReporterDefaultPrompt),
                   plus the things a triager rejects on sight - two findings pasted into one
                   report, an unfilled template, evidence that is not quoted, steps that are
                   not steps, a fix that is not a fix, an impact with no number.
  the dupe arm     the estate's own scripts/dupe_gate.py, called, never reimplemented. Two
                   duplicate checkers is how a guard ends up existing in two places and
                   enforcing in neither.

Every check is named. A refusal names the checks that failed, never a log line, and the
dupe arm quotes dupe_gate.py's own closing line rather than paraphrasing it.

The row. Every run stores one row per report in SQLite: the checks, each with its pass or
fail, the verdict, and dupe_gate.py's closing line. `--audit` re-reads a tree and fails if any
report on disk has no passing row for its current bytes - that is the "no report without a
row" arm, and it is checkable rather than asserted.

Rules are traceable or they are not rules. Each check below carries the line it comes from.
Nothing here is bound to the production standard (frames, holds, cards, narration); that
document governs video, not a bug report's quality.

Usage:
  python3 scripts/report_gate.py --root . --report programmes/a/findings/c/REPORT-1.md --check
  python3 scripts/report_gate.py --root . --check                 # every candidate folder
  python3 scripts/report_gate.py --root . --audit                 # every report has a passing row
  python3 scripts/report_gate.py --root . --report R --json       # machine-readable

Exit: 0 pass, 1 refused, 2 could not run.
"""

import argparse
import glob
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import datetime

import cvss as cvssmod

HERE = os.path.dirname(os.path.abspath(__file__))
DUPE_GATE = os.path.join(HERE, "dupe_gate.py")
DEFAULT_DB = os.path.join(os.path.dirname(HERE), "gate", "report_gate.sqlite3")

REPORT = re.compile(r"^(report|submission)", re.I)
REPORT_EXT = (".md", ".pdf")
CANDIDATE_GLOBS = ("programmes/*/findings/*", "programmes/*/reports/*")

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")

# The nine mandatory sections, in the order the reporter prompt lists them.
# Source: agent/promptcatalog.go, ReporterDefaultPrompt, "Report structure" (lines 117-125).
SECTIONS = [
    "Overview",
    "Impact",
    "Measured impact",
    "Affected scope",
    "Reproduction steps",
    "Evidence",
    "PoC",
    "Root cause analysis",
    "Remediation",
]

NOT_MEASURABLE = re.compile(
    r"(?i)(not measurable|not measured|could not be measured|cannot be measured|no number|"
    r"unmeasurable|not quantified|no measurement)")
NUMBER = re.compile(r"\d")
DENOMINATOR = re.compile(r"(?i)(\bof\b|\bout of\b|/|%)")
SEVERITY = re.compile(r"(?i)\b(critical|high|medium|low|informational|info|cvss)\b")
STEP = re.compile(r"^\s*(?:\d+[.)]|[-*+])\s+\S")
FENCE = re.compile(r"^\s*```")
PLACEHOLDER = re.compile(r"(?i)(\bTODO\b|\bTBD\b|\bFIXME\b|lorem ipsum|\[insert|<candidate>|<slug>|<programme>|<insert)")
STATED_SEVERITY = re.compile(r"(?i)\b(critical|high|medium|low|informational|info)\b")
STATED_SCORE = re.compile(r"\(\s*(\d{1,2}(?:\.\d)?)\s*\)")

# The two verdict lines the estate's own gate shape-checks, and the mark that says ARTEX wrote the
# file. dupe_gate.py only shape-checks a DUPECHECK.md when git can say when it was added; in a
# checkout it cannot read (no .git, a depth-1 clone) it prints a gap and moves on, which it says
# itself. So the same two lines are read here for the files this hook writes, where the answer is
# known, and the estate's own gate keeps owning every file a person wrote.
ARTEX_MARK = "written by: artex-report-gate"
DISCLOSED_LINE = re.compile(r"^\s*[-*]?\s*disclosed list:\s*(closed|open)\b", re.I | re.M)
OWN_LINE = re.compile(r"^\s*[-*]?\s*own record:\s*(clear|closed|open)\b", re.I | re.M)


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def sections(text):
    """Heading title (normalised) -> body. A section ends at the next heading of the same or higher level."""
    out, order = {}, []
    lines = text.splitlines()
    cur, level, buf = None, 0, []
    for line in lines:
        m = HEADING.match(line)
        if m:
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            level = len(m.group(1))
            cur = m.group(2).strip().strip(":").strip().lower()
            order.append(cur)
            buf = []
        else:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out, order


def check_sections(text):
    """One check per mandatory section. A missing heading is named by its own name."""
    body, _ = sections(text)
    out = []
    for name in SECTIONS:
        key = name.lower()
        if key not in body:
            out.append((f"section:{name}", False, f'missing section heading `## {name}`'))
        elif not body[key]:
            out.append((f"section:{name}", False, f'`## {name}` is present and empty'))
        else:
            out.append((f"section:{name}", True, ""))
    return out, body


def check_triager(text, body):
    """What a triager rejects on sight. Each rule names the prompt line it comes from."""
    out = []

    # "with a **severity** judgment and its rationale" (Impact)
    impact = body.get("impact", "")
    ok = bool(SEVERITY.search(impact))
    out.append(("impact:severity-named", ok,
                "" if ok else "`## Impact` names no severity (critical/high/medium/low or a CVSS value)"))

    # "a number with its denominator ... or state honestly what was attempted and why it was not measurable"
    measured = body.get("measured impact", "")
    ok = bool(NUMBER.search(measured) and DENOMINATOR.search(measured)) or bool(NOT_MEASURABLE.search(measured))
    out.append(("impact:measured-number", ok,
                "" if ok else "`## Measured impact` carries no number with its denominator and no "
                              "statement of what was attempted and why it was not measurable"))

    # "step-by-step operations that can be followed"
    repro = body.get("reproduction steps", "")
    steps = [l for l in repro.splitlines() if STEP.match(l)]
    ok = len(steps) >= 2
    out.append(("repro:numbered-steps", ok,
                "" if ok else f"`## Reproduction steps` has {len(steps)} step(s); a triager cannot follow a paragraph"))

    # "paste the originals in code blocks"
    ev = body.get("evidence", "")
    ok = any(FENCE.match(l) for l in ev.splitlines())
    out.append(("evidence:verbatim-block", ok,
                "" if ok else "`## Evidence` quotes nothing in a code block, so there is no original to check"))

    # "directly runnable/reusable exploit code ... or state 'the reproduction steps are the PoC'"
    poc = body.get("poc", "")
    ok = any(FENCE.match(l) for l in poc.splitlines()) or bool(
        re.search(r"(?i)reproduction steps are the PoC", poc))
    out.append(("poc:runnable", ok,
                "" if ok else "`## PoC` has neither a runnable block nor the sentence 'the reproduction steps are the PoC'"))

    # "concrete, actionable fixes (not empty words)"
    rem = body.get("remediation", "")
    concrete = len(rem.strip()) >= 40 and (any(FENCE.match(l) for l in rem.splitlines()) or
                                           any(STEP.match(l) for l in rem.splitlines()))
    out.append(("remediation:concrete", concrete,
                "" if concrete else "`## Remediation` is under 40 characters or has no item a developer can act on"))

    # "One finding per report, no collapsing" - a second Overview is a second report wearing one title
    n = sum(1 for h in sections(text)[1] if h == "overview")
    out.append(("single-finding", n == 1,
                "" if n == 1 else f"{n} `## Overview` sections; this is {n} findings in one report"))

    # "no boilerplate, no filler, no restating the template itself" - an unfilled field is what gets a
    # report sent back unanswered, and it is the one shape defect a triager reads as carelessness.
    m = PLACEHOLDER.search(text)
    out.append(("no-placeholder", not m,
                "" if not m else f"unfilled template text: {m.group(0)!r}"))

    return out


def check_cvss(text, body):
    """Severity as arithmetic, not as an adjective (plan item 2).

    Three named checks: the report carries a CVSS v3.1 base vector, that vector parses to eight base
    metrics, and the severity the report states is the band of the score those metrics produce. A
    report whose severity is a word and nothing else fails the first one by name; a report whose
    stated severity contradicts its own vector fails the third.
    """
    out = []
    vectors = cvssmod.find_vectors(text)
    out.append(("cvss:vector-present", bool(vectors),
                "" if vectors else "no CVSS v3.1 base vector anywhere in the report: the severity here "
                                   "is a word, not a score that recomputes"))
    score = None
    if not vectors:
        out.append(("cvss:vector-parses", False, "no vector to parse"))
        out.append(("cvss:severity-band", False, "no score to compare the stated severity against"))
        return out
    try:
        score = cvssmod.score(vectors[0])
        out.append(("cvss:vector-parses", True, ""))
    except cvssmod.VectorError as exc:
        out.append(("cvss:vector-parses", False, str(exc)))
        out.append(("cvss:severity-band", False, "the vector does not parse, so it derives no band"))
        return out

    want = cvssmod.band(score)
    m = STATED_SEVERITY.search(body.get("impact", "")) or STATED_SEVERITY.search(text)
    stated = (m.group(1).lower() if m else "")
    if stated in ("info", "informational"):
        stated = "none"
    detail = ""
    if not stated:
        detail = ("the report states no severity word, so nothing can be checked against the vector's "
                  "band %s (%.1f)" % (want, score))
    elif stated != want:
        detail = ("the report says %s and its own vector %s scores %.1f, which is %s"
                  % (stated, vectors[0], score, want))
    out.append(("cvss:severity-band", not detail, detail))

    # A score written beside the vector has to be the score the vector produces, or the document
    # carries two numbers and no way to tell which one a triager should believe.
    after = text.split(vectors[0], 1)[-1][:80]
    stated_score = STATED_SCORE.search(after)
    if stated_score:
        try:
            claimed = float(stated_score.group(1))
        except ValueError:
            claimed = None
        if claimed is not None and abs(claimed - score) > 1e-9:
            out.append(("cvss:stated-score", False,
                        "the report writes %.1f beside the vector and the vector scores %.1f" % (claimed, score)))
        else:
            out.append(("cvss:stated-score", True, ""))
    else:
        out.append(("cvss:stated-score", True, "no score written beside the vector"))
    return out


def columns_check(root, report_rel):
    """The two columns, for the DUPECHECK.md files ARTEX writes. Not a second duplicate checker:
    it reads the two verdict lines the estate's gate already defines, and only where that gate's
    own shape check cannot reach (it needs git to say when the file was added)."""
    folder = os.path.dirname(os.path.join(root, report_rel))
    marker = None
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder)):
            if f.lower() == "dupecheck.md" and os.path.isfile(os.path.join(folder, f)):
                marker = os.path.join(folder, f)
    if marker is None:
        return ("dupe:columns-answered", True, "no DUPECHECK.md in the folder: the dupe arm owns that refusal")
    text = read(marker)
    if ARTEX_MARK not in text:
        return ("dupe:columns-answered", True,
                "not written by ARTEX: the estate's own gate judges this file")
    d, o = DISCLOSED_LINE.search(text), OWN_LINE.search(text)
    if not d:
        return ("dupe:columns-answered", False, "no `disclosed list: closed|open` line in the DUPECHECK.md ARTEX wrote")
    if not o:
        return ("dupe:columns-answered", False, "no `own record: clear|closed|open` line in the DUPECHECK.md ARTEX wrote")
    if d.group(1).lower() == "open" or o.group(1).lower() == "open":
        return ("dupe:columns-answered", False,
                f"the DUPECHECK.md ARTEX wrote leaves a column open (disclosed list: {d.group(1).lower()}, "
                f"own record: {o.group(1).lower()}): the reporter answered neither what the programme published "
                f"nor what our own record holds")
    return ("dupe:columns-answered", True, "")


def dupe_arm(root, report_rel):
    """Run the estate's own gate. Returns (check tuple, closing line, exit code).

    Text mode is used for the closing line because that is the line the DoD quotes; --json is
    used for structure, and to prove the folder was actually walked (a gate that reads nothing
    exits 0, and an exit 0 over zero candidates is the vacuous pass this arm must not accept).
    """
    if not os.path.isfile(DUPE_GATE):
        return ("dupe:dupe_gate.py", False, f"dupe_gate.py not found at {DUPE_GATE}"), "", 2

    text = subprocess.run([sys.executable, DUPE_GATE, "--root", root, "--check"],
                          capture_output=True, text=True)
    lines = [l for l in (text.stdout + text.stderr).splitlines() if l.strip()]
    closing = ""
    for line in reversed(lines):
        if line.startswith("dupe-gate:"):
            closing = line
            break

    js = subprocess.run([sys.executable, DUPE_GATE, "--root", root, "--json"],
                        capture_output=True, text=True)
    seen = []
    try:
        seen = [c["folder"] for c in json.loads(js.stdout)["candidates"]]
    except Exception:
        pass

    folder = os.path.dirname(report_rel)
    if folder not in seen:
        return ("dupe:dupe_gate.py", False,
                f"dupe_gate.py did not walk {folder} (it saw {len(seen)} candidate folder(s)); "
                f"an exit 0 over a tree it never read is not a pass"), closing, text.returncode

    if text.returncode == 0:
        return ("dupe:dupe_gate.py", True, ""), closing, 0
    first_error = next((l[len("::error::"):] for l in lines if l.startswith("::error::")), "")
    return ("dupe:dupe_gate.py", False,
            f"dupe_gate.py exited {text.returncode}: {closing or '(no closing line)'}"
            + (f" | {first_error}" if first_error else "")), closing, text.returncode


def store(db_path, row):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    con = sqlite3.connect(db_path)
    con.executescript("""
        CREATE TABLE IF NOT EXISTS report_gate (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            at            TEXT NOT NULL,
            report_path   TEXT NOT NULL,
            report_sha256 TEXT NOT NULL,
            programme     TEXT NOT NULL,
            candidate     TEXT NOT NULL,
            verdict       TEXT NOT NULL CHECK (verdict IN ('pass','refuse')),
            failed_checks TEXT NOT NULL,
            checks        TEXT NOT NULL,
            dupe_gate_line TEXT NOT NULL,
            dupe_gate_exit INTEGER NOT NULL
        );
        CREATE VIEW IF NOT EXISTS report_gate_check AS
            SELECT g.id AS gate_row_id, g.report_path, g.at, g.verdict,
                   json_extract(j.value,'$.name') AS check_name,
                   json_extract(j.value,'$.ok')   AS passed,
                   json_extract(j.value,'$.detail') AS detail
            FROM report_gate g, json_each(g.checks) j;
    """)
    cur = con.execute(
        "INSERT INTO report_gate (at, report_path, report_sha256, programme, candidate, verdict, "
        "failed_checks, checks, dupe_gate_line, dupe_gate_exit) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (row["at"], row["report_path"], row["report_sha256"], row["programme"], row["candidate"],
         row["verdict"], ",".join(row["failed_checks"]),
         json.dumps(row["checks"], ensure_ascii=False),
         row["dupe_gate_line"], row["dupe_gate_exit"]))
    rid = cur.lastrowid
    con.commit()
    con.close()
    return rid


def report_files(root, only=None):
    if only:
        # A relative path is read against --root, not against the shell's cwd: the caller is
        # usually ARTEX handing over "programmes/<slug>/findings/<candidate>/REPORT-<id>.md".
        p = only if os.path.isfile(only) else os.path.join(root, only)
        return [os.path.relpath(os.path.abspath(p), os.path.abspath(root))]
    out = []
    for pattern in CANDIDATE_GLOBS:
        for folder in sorted(glob.glob(os.path.join(root, pattern))):
            if not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                p = os.path.join(folder, name)
                if os.path.isfile(p) and REPORT.match(name) and name.lower().endswith(REPORT_EXT):
                    out.append(os.path.relpath(p, root))
    return out


def gate_one(root, rel, db, as_json):
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        return {"ok": False, "exit": 2, "report": rel, "error": f"no such report: {path}"}
    text = read(path)

    checks, body = check_sections(text)
    checks += check_triager(text, body)
    checks += check_cvss(text, body)
    checks.append(columns_check(root, rel))
    dupe_check, closing, dupe_exit = dupe_arm(root, rel)
    checks.append(dupe_check)

    failed = [(n, d) for n, ok, d in checks if not ok]
    parts = rel.split(os.sep)
    programme = parts[1] if len(parts) > 2 and parts[0] == "programmes" else ""
    candidate = parts[3] if len(parts) > 4 and parts[0] == "programmes" else os.path.basename(os.path.dirname(rel))

    vectors = cvssmod.find_vectors(text)
    cvss_info = None
    if vectors:
        try:
            sc = cvssmod.score(vectors[0])
            cvss_info = {"vector": vectors[0], "score": sc, "band": cvssmod.band(sc)}
        except cvssmod.VectorError:
            cvss_info = None

    row = {
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "report_path": rel,
        "report_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "programme": programme,
        "candidate": candidate,
        "verdict": "pass" if not failed else "refuse",
        "failed_checks": [n for n, _ in failed],
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
        "dupe_gate_line": closing,
        "dupe_gate_exit": dupe_exit,
        "cvss": cvss_info,
    }
    row_id = store(db, row)
    row["id"] = row_id
    row["ok"] = not failed
    row["exit"] = 0 if not failed else 1
    return row


def audit(root, db):
    """Every report on disk must have a passing row for its current bytes."""
    if not os.path.isfile(db):
        return 2, [f"no gate store at {db}: nothing has been gated"]
    con = sqlite3.connect(db)
    missing = []
    for rel in report_files(root):
        digest = hashlib.sha256(read(os.path.join(root, rel)).encode("utf-8")).hexdigest()
        hit = con.execute("SELECT id FROM report_gate WHERE report_path=? AND report_sha256=? AND verdict='pass' "
                          "ORDER BY id DESC LIMIT 1", (rel, digest)).fetchone()
        if not hit:
            missing.append(rel)
    con.close()
    return (1 if missing else 0), missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(HERE))
    ap.add_argument("--report", default="", help="one report path (absolute, or relative to --root)")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--check", action="store_true", help="exit 1 when a report is refused")
    ap.add_argument("--audit", action="store_true", help="exit 1 when a report on disk has no passing row")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    root = os.path.abspath(a.root)
    db = os.path.abspath(a.db)

    if a.audit:
        code, missing = audit(root, db)
        if a.json:
            print(json.dumps({"audit": "pass" if code == 0 else "fail", "ungated": missing}, ensure_ascii=False))
        else:
            if code == 0:
                print(f"report-gate audit: {len(report_files(root))} report(s) on disk, every one with a passing "
                      f"gate row for its current bytes")
            else:
                for m in missing:
                    print(f"report-gate audit: {m} has no passing gate row for its current bytes")
                print(f"report-gate audit: {len(missing)} report(s) on disk were never gated")
        return code

    rels = report_files(root, a.report or None)
    if not rels:
        msg = f"report-gate: no report found under {root} (looked for programmes/*/findings|reports/*/REPORT*)"
        print(json.dumps({"error": msg}) if a.json else msg)
        return 2

    rows = [gate_one(root, rel, db, a.json) for rel in rels]
    refused = [r for r in rows if not r.get("ok")]

    if a.json:
        print(json.dumps({"rows": rows, "refused": len(refused)}, ensure_ascii=False, indent=2))
    else:
        for r in rows:
            if r.get("error"):
                print(f"report-gate: could not run: {r['error']}")
                continue
            if r["ok"]:
                print(f"report-gate: PASS {r['report_path']} - {len(r['checks'])} checks, 0 failed; gate row #{r['id']}")
                continue
            print(f"report-gate: REFUSED {r['report_path']} - {len(r['failed_checks'])} check(s) failed; gate row #{r['id']}")
            for c in r["checks"]:
                if not c["ok"]:
                    print(f"  FAIL {c['name']} - {c['detail']}")
            if r["dupe_gate_line"] and any(c["name"] == "dupe:dupe_gate.py" and not c["ok"] for c in r["checks"]):
                print(f"  dupe_gate.py said: {r['dupe_gate_line']}")
        if len(rows) > 1:
            print(f"report-gate: {len(rows)} report(s), {len(refused)} refused")

    if any(r.get("error") for r in rows):
        return 2
    if refused and a.check:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
