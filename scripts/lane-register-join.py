#!/usr/bin/env python3
"""lane-register-join - a lane file must not say an item is blocked, open or unmeasured once the register has closed it.

The shape this catches, five times in one day: a lane file keeps a line reading "still open" or "blocked on" for an item
whose closing measurement landed somewhere else - another file, often another programme - so nothing contradicted it and
the next lane started work on a dead end. K5, K6, C14, the sibling passive pass and SAV-34 were all this.

**It works on codes, never on prose.** A gate that greps for the words "blocked on" fires on every honest sentence and is
switched off within a day, and a gate that gets switched off is worse than no gate: the next person believes it ran. So
the unit is an identifier - K5, K6, C14, SAV-34 - matched whole, and the words are only used to decide whether the line
is claiming the item is still live.

What counts as a claim: a line in a lane file (`programmes/*/lanes/*.md`, `programmes/*/*-lanes/*.md`, never an archive)
that carries a code and one of blocked / open / unmeasured / not held / pending. "open redirect" is a class name, not a
claim, so it is excluded by name. A line with no code is not this gate's business.

Where the status comes from - the registers, in this order, all read as tables:
  1. `_knowledge/targets/*/MEASUREMENTS.md`   rows whose first cell is `**CODE**`
  2. `programmes/*/SYSTEM-MAP.md`, `MAP.md`   rows whose first cell is the bare code
  3. `programmes/*/LANES.md`                  rows whose first cell is the bare code
A row closes an item when its text says closed, answered, measured dead, dead, not a finding, disproven or settled.

**A code identifies an item only inside the report that named it.** The namespace is local: `F2` is a staging
Swagger disclosure in `dead-classes.md` and "section F2" of a static review in `live-leads.md`, and `R1` is a cart
row in one lane, a reachability question in another and a control in a third. So a code-keyed join across reports
will eventually join two different things, and the day it does it reports a contradiction that is not there. The
gate therefore compares the item, not just the code: when the register row only mentions the code in passing (it does
not open with it) **and** the two lines share no content word, it prints a COLLISION and passes. Both signs are
required: a row that opens with the code is that item's own row, and treating it as a collision swallowed the seeded
case the first time this was written. Collisions are counted and named, never treated as debt, because debt says "we
cannot resolve this code" and a collision says "this code names two things" - the second is a fact about the
namespace, and the fix is a distinct id, not a register row.

The blind spot that buys: two lines about the same item written in wholly different words are a collision too, and
the real contradiction between them passes. That is the trade the conservative reading makes everywhere else.

**A false pass on an ambiguous line is cheaper than a false failure on a correct one**, so the gate only fails on a
contradiction it can date: the register's date is later than the claim's date. The claim's date is the date on the line,
or failing that the date of the last commit that touched the file. When either side has no date the pair is reported as
ambiguous and passes. A code with no register row at all is debt, reported the way the map-debt count is, never a failure.

    python3 scripts/lane-register-join.py --repo .          # exit 1 on a dated contradiction
    python3 scripts/lane-register-join.py --repo . --json

Exit: 0 no dated contradiction, 1 at least one, 2 no lane file to read (not measured).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

CODE = re.compile(r"(?<![A-Za-z0-9-])([A-Z]{1,4}-?\d{1,3})(?![0-9A-Za-z])")
OPEN = re.compile(r"\b(blocked|unmeasured|pending)\b|\bopen\b(?!\s+redirect)", re.I)
# "not blocked here" and "nothing is blocked" are the opposite of a claim, and the first two lines the gate read
# were exactly that: honest sentences saying the item had been answered elsewhere. Negations are removed before
# the word match, so a lane is never punished for writing the true sentence.
NEGATED = re.compile(r"\b(?:not|no longer|nothing is|none is)\s+blocked\b", re.I)
CLOSED = re.compile(r"\b(closed|answered|measured dead|dead|not a finding|disproven|settled)\b", re.I)
# The same lesson as the open words, in the other direction: "unproven, not disproven" is a row saying the item is
# still open, and a plain word match read it as a closure. Both of the strict run's contradictions were that.
NEG_CLOSED = re.compile(r"\b(?:not|never)\s+(?:disproven|closed|dead|refused)\b|\bunproven\b", re.I)
DATE = re.compile(r"(20\d\d-\d\d-\d\d)")
# Words that say how a line is written rather than what it is about. Kept short on purpose: the collision test is
# "do these two lines share a word that names a thing", and a long stop list would make every pair a collision.
ITEM_STOP = set("""about above after again against also been before below between both could does each from have into
lane lanes line lines more most only other over same should some such than that their them then there these they this
those very were what when where which while will with would your blocked open closed pending unmeasured measured still
item items row rows file files report reports section""".split())


def item_tokens(text):
    """The words in a line that could name the thing it is about."""
    return {w for w in re.findall(r"[a-z][a-z0-9]{3,}", text.lower()) if w not in ITEM_STOP}
ROW = re.compile(r"^\|\s*(.+?)\s*\|")
BOLD = re.compile(r"^\*\*(.+?)\*\*$")


def lane_files(repo):
    out = []
    base = os.path.join(repo, "programmes")
    for slug in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        folder = os.path.join(base, slug)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            sub = os.path.join(folder, name)
            if not os.path.isdir(sub) or "archive" in name:
                continue
            if not (name == "lanes" or name.endswith("-lanes")):
                continue
            for f in sorted(os.listdir(sub)):
                if f.endswith(".md"):
                    out.append(os.path.join(sub, f))
    return out


def register_files(repo):
    """Every file that can carry a status row: the library's measurements, a programme's maps and lanes, and the lane
    files themselves - superdrug keeps each lane's items in a table inside the lane file, so its register is the same
    file the claim is in and leaving it out made 15 of 21 claims look unresolvable."""
    out = []
    targets = os.path.join(repo, "_knowledge", "targets")
    if os.path.isdir(targets):
        for target in sorted(os.listdir(targets)):
            p = os.path.join(targets, target, "MEASUREMENTS.md")
            if os.path.isfile(p):
                out.append(p)
    base = os.path.join(repo, "programmes")
    if os.path.isdir(base):
        for slug in sorted(os.listdir(base)):
            folder = os.path.join(base, slug)
            if not os.path.isdir(folder):
                continue
            for name in ("SYSTEM-MAP.md", "MAP.md", "LANES.md"):
                p = os.path.join(folder, name)
                if os.path.isfile(p):
                    out.append(p)
    return out + lane_files(repo)


def registers(repo):
    """code -> [(status_is_closed, date, where)] from every register row that starts with a code."""
    found = {}
    for path in register_files(repo):
        for n, line in enumerate(open(path, encoding="utf-8", errors="replace").read().splitlines(), 1):
            m = ROW.match(line)
            if not m:
                continue
            cells = [c.strip() for c in line.split("|")]
            head = cells[1] if len(cells) > 1 else ""
            bold = BOLD.match(head)
            if bold:
                head = bold.group(1).strip()
            # A row registers every code in its first TWO cells, not only a bare one in the first: `SYSTEM-MAP.md`
            # leads with the code, `dead-classes.md` writes it mid-cell as `(F2)`, and neither is rewritten to suit a
            # parser. The second cell is read because the lanes put the id beside the thing rather than first.
            codes = set(CODE.findall(" | ".join(cells[1:3])))
            if not codes:
                continue
            date = DATE.search(line)
            for code in codes:
                found.setdefault(code, []).append({
                    "closed": bool(CLOSED.search(NEG_CLOSED.sub("", line))),
                    "date": date.group(1) if date else None,
                    "where": "%s:%d" % (os.path.relpath(path, repo), n),
                    "text": " ".join(cells[1:4]),
                    # A row that opens with the code is that item's own register row. A row that mentions the code in
                    # passing - inside parentheses, after other words - is a cross-reference, and may be pointing at
                    # a different namespace.
                    "leads": bool(re.match(r"^[\s`*_]*" + re.escape(code), head)),
                })
    return found


def committed(repo, path):
    p = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cs", "--", path],
                       capture_output=True, text=True)
    out = p.stdout.strip()
    return out if DATE.fullmatch(out) else None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lane-register-join")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true",
                    help="treat an undated claim line as present tense, so any dated closure contradicts it. Not wired "
                         "into the loop: on the tree of 2026-12-08 it reports one line, and that line is a collision - "
                         "two different items sharing the code F2 - so the strict reading has nothing to say here")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)

    lanes = lane_files(repo)
    if not lanes:
        print("lane-register-join  NOT MEASURABLE  no lane file under programmes/*/lanes or programmes/*/*-lanes, so no "
              "claim was read. Nothing here says the lane files agree with the register")
        return 2

    reg = registers(repo)
    claims, unresolved, ambiguous, contradictions, collisions = 0, set(), [], [], []
    for path in lanes:
        rel = os.path.relpath(path, repo)
        fallback = None
        for n, line in enumerate(open(path, encoding="utf-8", errors="replace").read().splitlines(), 1):
            if not OPEN.search(NEGATED.sub("", line)):
                continue
            codes = sorted(set(CODE.findall(line)))
            if not codes:
                continue
            date = DATE.search(line)
            if date:
                claim_date = date.group(1)
            else:
                if fallback is None:
                    fallback = committed(repo, rel) or ""
                claim_date = fallback or None
            for code in codes:
                claims += 1
                rows = reg.get(code)
                if not rows:
                    unresolved.add(code)
                    continue
                closing = [r for r in rows if r["closed"] and r["date"]]
                if not closing:
                    ambiguous.append({"code": code, "where": "%s:%d" % (rel, n), "why": "no dated closing row"})
                    continue
                # A code that names two different things. Judged against the row the join would have used, and only
                # when both signs agree: the row does not open with the code (so it is a cross-reference, not the
                # item's own row), and the two lines share no word that could name an item. Either test alone would
                # swallow the seeded case - a row that leads with the code is the item's own row whatever the words.
                candidate = closing[0]
                if not candidate["leads"] and not (item_tokens(line) & item_tokens(candidate["text"])):
                    collisions.append({"code": code, "where": "%s:%d" % (rel, n),
                                       "register": candidate["where"],
                                       "why": "no shared content word: the claim and the register row name different items"})
                    continue
                if a.strict:
                    # Strict reading: a line with no date of its own reads as present tense, so a dated closure
                    # contradicts it. A line that dates itself before the closure is a historical note and passes.
                    own = DATE.search(line)
                    # The claim contradicts the register when it asserts liveness at or after the closure. A
                    # line dated before the closure is a historical note and passes.
                    contradicts = (not own) or own.group(1) >= closing[0]["date"]
                    later = [closing[0]] if contradicts else []
                else:
                    later = [r for r in closing if claim_date and r["date"] > claim_date]
                if later:
                    contradictions.append({
                        "code": code, "where": "%s:%d" % (rel, n), "claim_date": claim_date,
                        "register": later[0]["where"], "register_date": later[0]["date"],
                        "line": line.strip()[:200],
                    })
                else:
                    ambiguous.append({"code": code, "where": "%s:%d" % (rel, n),
                                      "why": "closing row is not later than the claim (%s vs %s)"
                                             % (claim_date or "no date", closing[0]["date"])})

    if a.json:
        print(json.dumps({"lane_files": len(lanes), "claims": claims, "registers": len(reg),
                          "unresolved": sorted(unresolved), "ambiguous": ambiguous,
                          "collisions": collisions, "contradictions": contradictions}, indent=2))
        return 1 if contradictions else 0
    else:
        print("lane-register-join/1  %d lane file(s), %d code(s) claimed live, %d code(s) in the registers"
              % (len(lanes), claims, len(reg)))
        for c in contradictions:
            print("  CONTRADICTION  %s claims %s is live; %s closes it %s (claim dated %s)"
                  % (c["where"], c["code"], c["register"], c["register_date"], c["claim_date"]))
        for c in collisions:
            print("  COLLISION  %s and %s both carry %s; the register row does not open with the code and the two "
                  "lines share no word naming an item, so they are two different things: the code is local to the "
                  "report that named it and the join resolved the wrong row, so it passes"
                  % (c["where"], c["register"], c["code"]))
        if unresolved:
            print("  unresolved, debt rather than a failure: %s" % ", ".join(sorted(unresolved)))
        if ambiguous:
            print("  ambiguous, passed: %s" % ", ".join(sorted({a["code"] for a in ambiguous})))

    if contradictions:
        print("lane-register-join/1  %d contradiction(s): the lane file claims live an item the register closes later. "
              "Correct the lane file, or date the claim and the register row if the order is genuinely the other way"
              % len(contradictions))
        return 1
    print("lane-register-join/1  CLEAN  %d claim(s) checked, %d unresolved code(s) counted as debt, %d ambiguous "
          "passed, %d collision(s) named - no lane line claims live an item the register closes later"
          % (claims, len(unresolved), len(ambiguous), len(collisions)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
