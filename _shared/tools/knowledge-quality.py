#!/usr/bin/env python3
"""Measure the quality of a knowledge row and refuse the rows that fail.

His row 59, in his words: the knowledge has to come from real reports, with a filter
that measures the quality. This is that filter. It asks five questions of every row,
and a row that fails any one of them is refused.

  Q1 NO-COMMAND-BEHIND-THE-NUMBER
     the row states a figure and names no command, no capture anchor and no file:line
     that produces it, so nobody can re-cut the number.
  Q2 NO-DATE
     nothing dates the row's evidence: no date in any cell and no date on any source
     key it cites in sources/SOURCES.md.
  Q3 NO-SOURCE
     no Source cell, an empty one, a `-` the row does not explain, a key that is not in
     the register, or a Provenance of F/D with no capture anchor in its Shape.
  Q4 CLAIM-STRONGER-THAN-ITS-EVIDENCE
     a capability is claimed (bypass, take over, exploitable, confirmed, proven) on
     evidence that carries no grade-V reading and nothing sendable; or the Result
     reports a success and names no control that could have contradicted it.
  Q5 CONTRADICTS-ANOTHER-ROW-WITH-NO-WINNER
     two rows make opposite claims about the same subject and neither names the other
     and neither says which one wins; and, under --counts, a figure the library states
     about itself that the cells do not support.

    python3 scripts/knowledge-quality.py --repo . --report     # counts per rule, exit 0
    python3 scripts/knowledge-quality.py --repo . --gate       # exit 1 on any refusal
    python3 scripts/knowledge-quality.py --repo . --json       # the refused rows
    python3 scripts/knowledge-quality.py --repo . --counts     # the count claims too

It writes nothing. A row is refused, never repaired, and a row whose cells do not line
up with its header is refused rather than guessed at.
"""
import argparse
import glob
import json
import os
import re
import sys

ROW_ID = re.compile(r"^\|\s*(\d+|C\d+)\s*\|")
DATE = re.compile(r"\b20\d\d-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b|\b20\d\d-(?:0[1-9]|1[0-2])\b")
MONTH_DATE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+20\d\d\b")
ANCHOR = re.compile(r"\[A:\s*[^\]]*\]")
KEY = re.compile(r"\b([SXE]\d{1,3})\b")
COMMAND = re.compile(r"(?:scripts/[a-z0-9-]+\.py|python3\s+\S+|grep\s+-|curl\s+|jq\s+)")
FILELINE = re.compile(r"\b[\w./-]+\.(?:md|py|json|yml|yaml|sh):\d+")
FIGURE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|x\b|times\b|rows?\b|requests?\b|accounts?\b|targets?\b|entries\b|files?\b|keys?\b|anchors?\b)\b"
                    r"|\b\d+\s+of\s+\d+\b", re.I)
CAPABILITY = re.compile(r"\b(bypass(?:es|ed)?|take[sn]? over|takeover|exploitable|confirmed|verified|proven|guaranteed)\b", re.I)
CONTROL = re.compile(r"\b(control|baseline|negative|unmeasured|intact|unchanged|refused|own account|same minutes|same session|403|401)\b", re.I)
POSITIVE = re.compile(r"\b(200|201|202|204|302)\b|\b(created|accepted|succeeded|bypassed|exposed|leaked)\b", re.I)
NEGATED = re.compile(r"\b(no|not|nothing|none|without|never|n't)\s+(?:\w+\s+){0,2}$", re.I)
WINNER = re.compile(r"\b(supersed\w*|replace[sd]?|correction|corrected|overrides?|wins?|retracted)\b", re.I)
NEGATIVE_RESULT = re.compile(r"\b(dead|fixed|refused|403|401|not reproducible|no longer|patched|blocked|unmeasured|negative)\b", re.I)
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
UNITS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
WORD_NUM = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
            "ninety": 90, "hundred": 100}


def number(word):
    word = word.strip().lower()
    if word.isdigit():
        return int(word)
    if word in WORD_NUM:
        return WORD_NUM[word]
    if "-" in word:
        a, _, b = word.partition("-")
        if a in TENS and b in UNITS:
            return TENS[a] + UNITS[b]
    return None


def cells_of(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_rows(path):
    rows, header = [], None
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.startswith("|"):
            continue
        cells = cells_of(line)
        if cells and cells[0].lower() == "id":
            header = [c.lower() for c in cells]
            continue
        if ROW_ID.match(line) and header:
            rows.append((n, cells, header))
    return rows


def col(header, *names):
    for i, h in enumerate(header):
        for name in names:
            if h.startswith(name):
                return i
    return None


def load_register(repo):
    path = os.path.join(repo, "_knowledge", "sources", "SOURCES.md")
    reg = {}
    if not os.path.exists(path):
        return reg
    header = None
    for line in open(path, encoding="utf-8"):
        if not line.startswith("|"):
            continue
        cells = cells_of(line)
        if cells and cells[0].lower() == "key":
            header = [c.lower() for c in cells]
            continue
        if header and cells and re.fullmatch(r"[SXE]\d{1,3}", cells[0]):
            di, gi = col(header, "date"), col(header, "grade")
            date = cells[di] if di is not None and di < len(cells) else ""
            grade = cells[gi] if gi is not None and gi < len(cells) else ""
            reg[cells[0]] = (date, grade, bool(re.search(r"\bM\b", grade)))
    return reg


def strip_quotes(text):
    return re.sub(r"`[^`]*`", " ", ANCHOR.sub(" ", text))


def positive_result(result):
    """A success claimed in a Result cell, with negations dropped first."""
    if not result or result.strip() in ("-", ""):
        return None
    for m in POSITIVE.finditer(result):
        if not NEGATED.search(result[:m.start()]):
            return m.group(0)
    return None


def check_row(row, register, path):
    n, cells, header = row
    fails = []

    def get(*names):
        i = col(header, *names)
        return None if i is None or i >= len(cells) else cells[i]

    rid = cells[0]
    malformed = len(cells) != len(header)
    primitive, shape = get("primitive") or "", get("shape") or ""
    prov = (get("provenance") or "").strip().upper()[:1]
    source, result = get("source"), get("result") or ""
    cells_all = " ".join(cells)
    prose = strip_quotes(" ".join([primitive, get("precondition") or "", shape, result]))

    # Q1 -----------------------------------------------------------------------
    figures = [f.strip() for f in FIGURE.findall(prose)]
    if figures and not (COMMAND.search(cells_all) or FILELINE.search(cells_all) or ANCHOR.search(cells_all)):
        fails.append(("Q1", "states %s and names no command, anchor or file:line" % ", ".join(sorted(set(figures))[:3])))

    # Q3 -----------------------------------------------------------------------
    keys = []
    if malformed:
        fails.append(("Q3", "row has %d cells against a %d-column header, so no cell can be trusted as its Source" % (len(cells), len(header))))
    if source is None:
        if not malformed:
            fails.append(("Q3", "no Source column in the row"))
    else:
        s = source.strip()
        explained = bool(re.search(r"no public source|nothing public|no source exists|own run|our own run", s, re.I))
        if s == "":
            fails.append(("Q3", "Source cell is empty"))
        elif s.startswith("-") and not explained:
            fails.append(("Q3", "Source cell is `-` and the row does not say why no source exists"))
        elif not s.startswith("-"):
            keys = KEY.findall(s)
            missing = [k for k in keys if k not in register]
            if missing:
                fails.append(("Q3", "cites %s, which is not in sources/SOURCES.md" % ", ".join(missing)))
            if not keys and not re.search(r"\(lab\)|own run|our own|undated|no register key|recorded as debt|no URL", s, re.I):
                fails.append(("Q3", "Source cell `%s...` names no register key" % s[:50]))
    if prov in ("F", "D") and not malformed and not ANCHOR.search(shape):
        fails.append(("Q3", "Provenance %s but the Shape cell carries no capture anchor" % prov))

    # Q2 -----------------------------------------------------------------------
    dated = bool(DATE.search(cells_all) or MONTH_DATE.search(cells_all))
    if not dated:
        dated = any(k in register and DATE.search(register[k][0] or "") for k in keys)
    if not dated:
        fails.append(("Q2", "nothing in the row or in the sources it cites carries a date"))

    # Q4 -----------------------------------------------------------------------
    grades, mirror = set(), False
    for k in keys:
        if k in register:
            grade, mir = register[k][1], register[k][2]
            for g in ("V", "O", "J"):
                if re.search(r"\b%s\b" % g, grade or ""):
                    grades.add(g)
            mirror = mirror or mir
    weak = prov == "P" or "V" not in grades or (mirror and not grades - {"O", "J"})
    # a capability word the row attributes to its source is the source's claim, not the row's
    claim = None
    prim_text = strip_quotes(primitive)
    for m in CAPABILITY.finditer(prim_text):
        window = prim_text[max(0, m.start() - 70):m.end() + 70]
        if re.search(r"own claim|framed as|reported as|the source|writeup|advisory|describes it as", window, re.I):
            continue
        claim = m
        break
    if weak and claim:
        why = "Provenance P, nothing sendable" if prov == "P" else (
            "no grade-V source" if "V" not in grades else "mirror only")
        fails.append(("Q4", "claims `%s` on %s" % (claim.group(0), why)))
    pos = positive_result(result)
    if pos and not CONTROL.search(result):
        fails.append(("Q4", "Result reports `%s` and names no control" % pos))

    return {
        "id": rid,
        "prov": prov, "file": path, "line": n, "fails": fails, "malformed": malformed,
        "subject": subject_of(shape, primitive),
        "polarity": -1 if (result and NEGATIVE_RESULT.search(result)) else (1 if pos else 0),
        "names": set(re.findall(r"\bC?\d+\b", result + " " + primitive)),
        "winner": bool(WINNER.search(cells_all)),
    }


def subject_of(shape, primitive):
    m = re.search(r"`\s*([A-Z]{3,7})\s+(/\S+)", shape or "")
    if m:
        return (m.group(1) + " " + re.split(r"[?{]", m.group(2))[0]).rstrip("/")
    m = re.search(r"`(/\S+)", shape or "")
    if m:
        return re.split(r"[?{]", m.group(1))[0].rstrip("/")
    return re.sub(r"[^a-z ]", "", (primitive or "").lower())[:70]


def count_claims(repo, paths, checked):
    """Q5, the count half: a figure a file states about itself that its own cells do not support."""
    per_file = {}
    for r in checked:
        per_file.setdefault(r["file"], []).append(r)
    out = []
    for p in paths:
        rel = os.path.relpath(p, repo)
        rows = per_file.get(rel, [])
        prov = {}
        for r in rows:
            key = r.get("prov") or "?"
            prov[key] = prov.get(key, 0) + 1
        for n, line in head_lines(p):
            for m in re.finditer(r"\b(\d+|[A-Za-z]+)\s+rows?\b", line):
                word = m.group(1).lower()
                stated = int(word) if word.isdigit() else WORD_NUM.get(word)
                if stated and stated != len(rows):
                    out.append((rel, n, "says %s rows; the file holds %d" % (m.group(1), len(rows))))
            for m in re.finditer(r"\bF (\d+), D (\d+), P (\d+)\b", line):
                got = (prov.get("F", 0), prov.get("D", 0), prov.get("P", 0))
                if tuple(int(x) for x in m.groups()) != got:
                    out.append((rel, n, "states F %s, D %s, P %s; the cells read F %d, D %d, P %d"
                                % (m.group(1), m.group(2), m.group(3), got[0], got[1], got[2])))
    for path in sorted(glob.glob(os.path.join(repo, "_knowledge", "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, repo)
        lines = open(path, encoding="utf-8").read().split("\n")
        col_i, total, in_table = None, 0, False
        for n, line in enumerate(lines, 1):
            if not line.startswith("|"):
                in_table = False
                continue
            cells = cells_of(line)
            if not in_table:
                idx = next((i for i, c in enumerate(cells) if c.lower().startswith("measurement")), None)
                if idx is not None:
                    col_i, in_table, total = idx, True, 0
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            if col_i is not None and col_i < len(cells):
                # a summary row summarises other rows rather than being one of them
                file_cell = cells[1] if len(cells) > 1 else ""
                summary = not re.match(r"`[A-Z0-9_-]+\.md`", file_cell)
                m = re.match(r"(\d+)", cells[col_i])
                if m and not summary:
                    total += int(m.group(1))
        if col_i is None or not total:
            continue
        for n, line in enumerate(lines, 1):
            for m in re.finditer(r"([A-Za-z-]+|\d+)\s+across the\b", line):
                stated = number(m.group(1))
                if stated and stated != total:
                    out.append((rel, n, "says %s across the table; the column sums to %d" % (m.group(1), total)))

    # the README states the library's totals; a total that the cells do not support is
    # the same failure one level up, and it is the number a reader carries out of the page
    readme = os.path.join(repo, "_knowledge", "README.md")
    if os.path.exists(readme):
        total = len(checked)
        class_rows = [r for r in checked if re.fullmatch(r"C\d+", r["id"])]
        stack_rows = [r for r in checked if not re.fullmatch(r"C\d+", r["id"])]
        def trip(rows):
            c = {}
            for r in rows:
                c[r.get("prov") or "?"] = c.get(r.get("prov") or "?", 0) + 1
            return (c.get("F", 0), c.get("D", 0), c.get("P", 0))
        max_c = max([int(r["id"][1:]) for r in class_rows] or [0])
        in_section_9 = False
        for n, line in enumerate(open(readme, encoding="utf-8"), 1):
            if line.startswith("## 9."):
                in_section_9 = True
            elif line.startswith("## ") and in_section_9:
                in_section_9 = False
            declared = bool(re.search(r"was written at|previous revision|when the axis held|at \d+ rows|declared|conflict", line)) or in_section_9
            for m in re.finditer(r"(?:full library has|as one reading:|library holds)\s*(\d+)\s+rows", line):
                if int(m.group(1)) != total:
                    out.append(("_knowledge/README.md", n, "%ssays %s rows for the library; the cells hold %d"
                                % ("DECLARED: " if declared else "", m.group(1), total)))
            for m in re.finditer(r"`C1`-`C(\d+)`", line):
                if int(m.group(1)) != max_c:
                    out.append(("_knowledge/README.md", n, "%ssays the class axis runs to C%s; the highest class row is C%d"
                                % ("DECLARED: " if declared else "", m.group(1), max_c)))
    return out


def head_lines(path):
    """The preamble above the first section heading: where a file states what it holds.

    A claim inside a section is about that section's part, not about the file, so it is
    not compared here - the twenty-row sentence in the class file counts Part 1's rows.
    """
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if n > 1 and line.startswith("## "):
            return
        if ROW_ID.match(line):
            return
        yield n, line


def programme_lines(repo):
    """The per-programme KNOWLEDGE.md tables: today's measured lines, sorted three ways."""
    out = []
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "*", "KNOWLEDGE.md"))):
        rel = os.path.relpath(path, repo)
        header = None
        for n, line in enumerate(open(path, encoding="utf-8"), 1):
            if not line.startswith("|"):
                continue
            cells = cells_of(line)
            if header is None:
                if cells[0].lower() in ("class", "id"):
                    header = [c.lower() for c in cells]
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            what = " ".join(cells[1:-2]) if len(cells) > 3 else " ".join(cells[1:])
            ev = cells[-2] if len(cells) > 2 else ""
            when = cells[-1] if len(cells) > 1 else ""
            date = DATE.search(what + " " + when)
            if not date:
                continue
            if date.group(0) not in ("2026-12-12",) and "2026-12-12" not in what + when:
                continue
            has_path = bool(re.search(r"[\w./-]+\.(?:md|json|yml|yaml|txt)\b|programmes/", ev))
            guessed = (not has_path) or bool(re.search(r"candidate|not filed|hypothesis|no evidence|nothing filed", ev, re.I))
            key = re.sub(r"[^a-z0-9 ]", "", (cells[0] + " " + what).lower())[:90]
            out.append({"file": rel, "line": n, "what": cells[0], "ev": ev, "when": when,
                        "fact": bool(has_path and not guessed), "guessed": guessed, "key": key,
                        "paths": tuple(sorted(set(re.findall(r"[\w./-]+\.(?:md|json|yml|yaml|txt)\b", ev))))})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--programmes", action="store_true", help="today's per-programme knowledge lines, three lists")
    a = ap.parse_args()

    register = load_register(a.repo)
    paths = sorted(glob.glob(os.path.join(a.repo, "_knowledge", "**", "PRIMITIVES.md"), recursive=True))
    if a.only:
        paths = [p for p in paths if a.only in p]
    if not paths:
        print("no row files found under %s/_knowledge" % a.repo)
        return 2

    checked = []
    for p in paths:
        rel = os.path.relpath(p, a.repo)
        checked.extend(check_row(row, register, rel) for row in read_rows(p))

    by_subject = {}
    for r in checked:
        if r["polarity"]:
            by_subject.setdefault(r["subject"], []).append(r)
    for subject, group in by_subject.items():
        if len(group) < 2 or not ({r["polarity"] for r in group} >= {1, -1}):
            continue
        for r in group:
            others = [o["id"] for o in group if o is not r and o["polarity"] != r["polarity"]]
            if r["winner"] or any(o in r["names"] for o in others):
                continue
            r["fails"].append(("Q5", "contradicts %s on `%s` and names no winner" % (", ".join(others[:3]), subject)))

    failing = [r for r in checked if r["fails"]]
    passing = [r for r in checked if not r["fails"]]

    if a.json:
        print(json.dumps({"rows": len(checked), "pass": len(passing), "fail": len(failing),
                          "failing": [{"id": r["id"], "file": r["file"], "line": r["line"],
                                       "reasons": [{"rule": k, "why": w} for k, w in r["fails"]]}
                                      for r in failing]}, indent=1))
        return 1 if (a.gate and failing) else 0

    counts = {}
    for r in failing:
        for k, _ in r["fails"]:
            counts[k] = counts.get(k, 0) + 1
    print("knowledge-quality: %d rows read from %d files" % (len(checked), len(paths)))
    print("  pass %d   fail %d" % (len(passing), len(failing)))
    for k in sorted(counts):
        print("  %-3s %d row(s)" % (k, counts[k]))
    print()
    for r in sorted(failing, key=lambda r: (r["file"], r["id"])):
        for k, why in r["fails"]:
            print("%-42s %-4s line %-4d %s %s" % (r["file"], r["id"], r["line"], k, why))
    if a.programmes:
        lines = programme_lines(a.repo)
        facts = [l for l in lines if l["fact"]]
        guesses = [l for l in lines if not l["fact"]]
        STOP = set("the a an and or of to in on for with that this is are was were be been it its as at by from not no "
                   "which what who whom whose than then so such but if when where how all any each every some".split())
        def toks(t):
            return {w for w in re.findall(r"[a-z0-9]{4,}", t.lower()) if w not in STOP}
        dups = []
        for i, x in enumerate(lines):
            for y in lines[i + 1:]:
                ta, tb = toks(x["what"]), toks(y["what"])
                if not ta or not tb:
                    continue
                j = len(ta & tb) / len(ta | tb)
                same_ev = bool(set(x["paths"]) & set(y["paths"]))
                if j >= 0.6 or (same_ev and j >= 0.25):
                    dups.append((x, y, j))
        print("\ntoday's lines: %d fact(s) with a source, %d guess(es), %d duplicate(s)" % (len(facts), len(guesses), len(dups)))
        for tag, group in (("FACT", facts), ("GUESS", guesses)):
            print("\n%s" % tag)
            for l in group:
                print("  %-46s line %-4d %s | evidence: %s" % (l["file"], l["line"], l["what"][:60], (l["ev"] or "(none)")[:50]))
        print("\nDUPLICATE")
        for x, y, j in dups:
            print("  %s:%d  and  %s:%d  share %.0f%% of their claim words" % (x["file"], x["line"], y["file"], y["line"], j * 100))
    if a.counts:
        print("\ncount claims:")
        for rel, n, why in count_claims(a.repo, paths, checked):
            print("%-42s line %-4d %s" % (rel, n, why))
    return 1 if (a.gate and failing) else 0


if __name__ == "__main__":
    sys.exit(main())
