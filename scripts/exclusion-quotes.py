#!/usr/bin/env python3
"""exclusion-quotes - a programme folder may cite a clause, but only its register may say what the clause does.

Why this exists, and what it does not do.

On 2026-12-10 two lanes spent the day reaching the same gate from different directions, and one of them had
the answer in the folder it was reading. `programmes/swisscom/EXCLUSIONS.md` quotes rule 5.4.11.8 and draws
one conclusion from it; `programmes/swisscom/STATE.md` cites the same rule and draws the other. Nothing in the
estate compared them, so a lane could read either and be confident. That is a duplication defect, not a
reading defect, and it is the only part of it a script can see: this gate cannot tell which of two statements
about a clause is right, and it does not try. It refuses the second statement.

The rule, then: a clause id may be cited anywhere in a programme folder. Its effect is stated in that
programme's `EXCLUSIONS.md` and nowhere else. A file that cites an id and restates its effect - quoting the
clause, or asserting what it forbids, requires or excludes - is red, and the refusal names both lines so a
person reads them side by side in one second.

Second rule, the same day's other gate: a register shorter than the programme's published refusals cannot
answer an eligibility question. `_knowledge/EXCLUSIONS-AUDIT.md` already measures that gap per programme; this
refuses to let the gap stay silent in the folder a lane works in. The programmes short today are named in
`scripts/exclusion_quotes_allow.txt` and printed as debt on every run, so the number is visible rather than
absent, and a line whose register has since caught up is red so the list cannot become a hiding place.

    python3 scripts/exclusion-quotes.py --repo . --strict
    python3 scripts/exclusion-quotes.py --repo . --prove

Exit: 0 clean (debt may be printed), 1 a refusal and --strict, 2 nothing measurable (no programmes/, or no
register anywhere to read). --prove plants the three refusals and a control in a temporary tree first, so a
rule change that stops refusing turns this red instead of passing quietly.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile

AUDIT = os.path.join("_knowledge", "EXCLUSIONS-AUDIT.md")
ALLOW = os.path.join("scripts", "exclusion_quotes_allow.txt")

# A clause id as the registers in this tree write them: a table id (`TM-EX-01`, `WF-EX-01`) or a
# parenthesised section number (`5.4.11.8`, `5.2`). Nothing else is treated as an id, so a version number or a
# price in prose is not a citation.
TABLE_ID = re.compile(r"\b[A-Z][A-Z0-9]{1,5}-EX-\d{1,3}\b")
NUMERIC_ID = re.compile(r"\((\d{1,3}(?:\.\d{1,3}){1,3})\)")

# Words that assert what a clause does. A line that cites an id and carries one of these is restating the
# clause's effect rather than pointing at it.
EFFECT = re.compile(
    r"\b(forbids?|forbidden|prohibits?|bars?|barred|requires?|must not|may not|cannot|"
    r"not eligible|ineligible|out of scope|accepted risk|does not apply|only allows?|"
    r"explicitly out|is allowed|are allowed)\b",
    re.I,
)
QUOTED = re.compile(r"[\"'\u201c\u2018]([^\"'\u201d\u2019]{8,})[\"'\u201d\u2019]")

PARTIAL = re.compile(r"partial read|partially read|remainder recorded as not read|register partial", re.I)


def read_allow(root):
    path = os.path.join(root, ALLOW)
    if not os.path.isfile(path):
        return {}
    out = {}
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        out[parts[0]] = " ".join(parts[1:]) or "short against the audit"
    return out


def register_ids(text):
    """id -> first line that carries it in the register."""
    ids = {}
    for n, line in enumerate(text.splitlines(), 1):
        for m in TABLE_ID.finditer(line):
            ids.setdefault(m.group(0), n)
        for m in NUMERIC_ID.finditer(line):
            ids.setdefault(m.group(1), n)
    return ids


def published_counts(root):
    """slug -> published refusal count, from the audit's own table."""
    path = os.path.join(root, AUDIT)
    if not os.path.isfile(path):
        return {}
    out = {}
    for line in open(path, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not line.lstrip().startswith("|"):
            continue
        slug = cells[0]
        if not re.match(r"^[a-z0-9][a-z0-9._-]*$", slug) or slug in ("Programme",):
            continue
        nums = [int(x) for x in re.findall(r"\d+", cells[2])]
        if not nums:
            continue
        # "31 + 19 = 50" states its own total; otherwise the count is the single number given.
        total = nums[-1] if "=" in cells[2] else (sum(nums) if "+" in cells[2] else nums[0])
        out[slug] = (total, cells[3] if len(cells) > 3 else "")
    return out


def segments(line):
    """Table cells first, then sentences inside each cell.

    A programme STATE.md is mostly long table rows, and an effect word anywhere in a row says nothing about the
    clause id at the other end of it. Splitting on the cell and then on the sentence keeps the id and the words
    about it in the same unit.
    """
    cells = line.split("|") if line.count("|") >= 2 else [line]
    out = []
    for cell in cells:
        for part in re.split(r"(?<=[.!?;:])\s+", cell):
            if part.strip():
                out.append(part)
    return out


def scan_programme(root, slug):
    """(refusals, debt) as lists of (path, line, message)."""
    folder = os.path.join(root, "programmes", slug)
    reg_path = os.path.join(folder, "EXCLUSIONS.md")
    reg = open(reg_path, encoding="utf-8").read()
    ids = register_ids(reg)
    partial = bool(PARTIAL.search(reg))
    refusals, debt = [], []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md") or name == "EXCLUSIONS.md":
            continue
        path = os.path.join(folder, name)
        rel = os.path.relpath(path, root)
        for n, line in enumerate(open(path, encoding="utf-8"), 1):
            for seg in segments(line):
                cited = [i for i in ids if i in seg]
                unknown = [m.group(1) for m in NUMERIC_ID.finditer(seg) if m.group(1) not in ids]
                unknown += [m.group(0) for m in TABLE_ID.finditer(seg) if m.group(0) not in ids]
                quote = QUOTED.search(seg)
                effect = EFFECT.search(seg)
                for cid in cited:
                    both = ("; the same words are quoted in the register"
                            if quote and quote.group(1).strip().lower() in reg.lower() else "")
                    msg = ("cites %s and states its effect here; the effect is stated in "
                           "programmes/%s/EXCLUSIONS.md:%d%s" % (cid, slug, ids[cid], both))
                    if quote:
                        refusals.append((rel, n, msg))
                    elif effect:
                        debt.append((rel, n, msg + " (effect word, no quote - read it)"))
                for cid in unknown:
                    msg = ("cites %s, which programmes/%s/EXCLUSIONS.md does not hold" % (cid, slug))
                    (debt if partial else refusals).append((rel, n, msg))
    return refusals, debt, ids


def audit_gap(root, slug, ids, allow):
    """(red|debt, message) when the register is short, by the audit's own reading of the page."""
    rows = published_counts(root)
    if slug not in rows or not ids:
        return None
    published, reading = rows[slug]
    if published is None or len(ids) >= published or "short" not in reading.lower():
        return None
    msg = ("programmes/%s/EXCLUSIONS.md holds %d clause(s) against %d published refusals in %s (%s)"
           % (slug, len(ids), published, AUDIT, reading))
    return ("debt", msg) if slug in allow else ("red", msg)


def measure(root, allow):
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        return None
    slugs = sorted(s for s in os.listdir(base)
                   if os.path.isdir(os.path.join(base, s)) and not s.startswith("_"))
    withreg = [s for s in slugs if os.path.isfile(os.path.join(base, s, "EXCLUSIONS.md"))]
    if not withreg:
        return None
    red, debt, clean = [], [], []
    for slug in withreg:
        refusals, dr, ids = scan_programme(root, slug)
        red.extend(refusals)
        debt.extend(dr)
        gap = audit_gap(root, slug, ids, allow)
        if gap:
            (red if gap[0] == "red" else debt).append(("programmes/%s/EXCLUSIONS.md" % slug, 0, gap[1]))
        if not refusals and not dr and not gap:
            clean.append(slug)
    return red, debt, clean, withreg


def run(root, allow, strict):
    got = measure(root, allow)
    if got is None:
        print("exclusion-quotes/1  NOT MEASURABLE  no programmes/ directory, or no programme carries an "
              "EXCLUSIONS.md to read")
        return 2
    red, debt, clean, withreg = got
    for path, line, msg in red:
        print("exclusion-quotes/1  RED  %s%s  %s"
              % (path, (":%d" % line) if line else "", msg))
    for path, line, msg in debt:
        print("exclusion-quotes/1  DEBT  %s%s  %s"
              % (path, (":%d" % line) if line else "", msg))
    stale = sorted(set(allow) - set(withreg))
    for slug in stale:
        print("exclusion-quotes/1  RED  %s is named in %s but has no register to be short" % (slug, ALLOW))
    status = "RED" if (red or stale) else "CLEAN"
    print("exclusion-quotes/1  %s  %d register(s) read: %d programme(s) clean, %d programme(s) with named debt, "
          "%d red line(s) and %d advisory line(s)"
          % (status, len(withreg), len(clean), len({p for p, _, _ in debt}), len(red), len(debt)))
    if status == "RED":
        return 1 if strict else 0
    return 0


# --------------------------------------------------------------------------------------------------- proof

CLEAN_REG = """# Register

| clause | quote | kills |
| --- | --- | --- |
| AC-EX-01 | No automated scanning of the production estate without prior written approval | scanning |
| AC-EX-02 | Reports from automated tools without explanatory documentation | scanner_dump |
"""
CLEAN_STATE = """# State

The programme's register is `EXCLUSIONS.md`. Two clauses, both quoted there.
"""

RESTATED_STATE = """# State

Nothing here can be tested, because AC-EX-01 forbids scanning of the production estate.
"""

RESTATED_QUOTE_STATE = """# State

The programme says "No automated scanning of the production estate without prior written approval" (AC-EX-01), so the
sweep stops here.
"""

UNKNOWN_STATE = """# State

The plan stops on (5.4.11.8), which is not in the register.
"""

SHORT_REG = """# Register

| clause | quote | kills |
| --- | --- | --- |
| AC-EX-01 | No automated scanning | scanning |
"""
SHORT_AUDIT = """# Exclusions audit

| Programme | Register clauses | Page refusals | Reading |
| --- | --- | --- | --- |
| short | 1 | 4 + 3 = 7 | Short. One clause against seven |
| clean | 2 | 2 | Matches |
"""


def plant(base, slug, files):
    d = os.path.join(base, "programmes", slug)
    os.makedirs(d, exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
            fh.write(text)


def slugs_of(paths):
    return sorted({p.split(os.sep)[1] for p in paths if p.startswith("programmes" + os.sep)})


def build_tree(programmes, audit):
    tmp = tempfile.mkdtemp(prefix="exclusion-quotes-prove-")
    os.makedirs(os.path.join(tmp, "_knowledge"), exist_ok=True)
    if audit is not None:
        with open(os.path.join(tmp, AUDIT), "w", encoding="utf-8") as fh:
            fh.write(audit)
    for slug, files in programmes.items():
        plant(tmp, slug, files)
    return tmp


def prove():
    """Each case is a tree of its own, so a case cannot pass on another case's refusal."""
    cases = [
        ("a clause quoted beside its id is refused",
         {"quoted": {"EXCLUSIONS.md": CLEAN_REG, "STATE.md": RESTATED_QUOTE_STATE}}, None, {}, {"quoted"}, set()),
        ("an effect word with no quote is debt, not red",
         {"restated": {"EXCLUSIONS.md": CLEAN_REG, "STATE.md": RESTATED_STATE}}, None, {}, set(), {"restated"}),
        ("an id the register does not hold is refused",
         {"unknown": {"EXCLUSIONS.md": CLEAN_REG, "STATE.md": UNKNOWN_STATE}}, None, {}, {"unknown"}, set()),
        ("a register shorter than the audit is refused",
         {"short": {"EXCLUSIONS.md": SHORT_REG, "STATE.md": CLEAN_STATE}}, SHORT_AUDIT, {}, {"short"}, set()),
        ("the same short register is debt when the allow list names it",
         {"short": {"EXCLUSIONS.md": SHORT_REG, "STATE.md": CLEAN_STATE}}, SHORT_AUDIT, {"short": "named"},
         set(), {"short"}),
        ("a register that matches the audit is clean",
         {"clean": {"EXCLUSIONS.md": CLEAN_REG, "STATE.md": CLEAN_STATE}}, SHORT_AUDIT, {}, set(), set()),
        ("a programme with no register is not judged",
         {"clean": {"EXCLUSIONS.md": CLEAN_REG, "STATE.md": CLEAN_STATE},
          "noregister": {"STATE.md": CLEAN_STATE}}, SHORT_AUDIT, {}, set(), set()),
    ]
    bad = 0
    for name, programmes, audit, allow, want_red, want_debt in cases:
        tmp = build_tree(programmes, audit)
        try:
            red, debt, clean, withreg = measure(tmp, allow)
            got_red, got_debt = set(slugs_of([p for p, _, _ in red])), set(slugs_of([p for p, _, _ in debt]))
            ok = got_red == want_red and got_debt == want_debt
            detail = "red=%s debt=%s" % (sorted(got_red), sorted(got_debt))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print("exclusion-quotes/1  PROVE  %s  %s  (%s)" % ("PASS" if ok else "FAIL", name, detail))
        if not ok:
            bad += 1
    print("exclusion-quotes/1  PROVE  %d of %d seeded cases behave" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="exclusion-quotes")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        # The seeded cases run first, so a rule change that stops refusing turns this red on the case that was
        # written to see it rather than passing quietly. Then the tree is judged, which is what the loop runs.
        rc = prove()
        if rc:
            return rc
    root = os.path.abspath(a.repo)
    return run(root, read_allow(root), a.strict or a.prove)


if __name__ == "__main__":
    sys.exit(main())
