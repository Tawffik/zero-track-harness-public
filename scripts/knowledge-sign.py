#!/usr/bin/env python3
"""knowledge-sign - the return edge has to land the outcome in the row, not only in its evidence cell.

The defect this refuses, named by the self-improvement lane on 2026-12-15: a run finishes and its outcome is written
into the row's `Tested against` cell, which is the evidence column. The row's own `Result` cell, which is where a reader
looks and where a counter looks, is left empty or still asserts the primitive holds. The consumers count filled
cells - `scripts/knowledge-measure-gen.py` counts them and `scripts/knowledge-scoreboard.py` recounts them - and
neither reads the sign. So a class refuted five times reads as five measurements, with its reach and its shape
unchanged, and the library grows a number that says it knows more than it does.

The cells do carry the sign in prose today: "measured negative", "UNMEASURED (unreachable)", "Holds", "Nothing
proved". This gate reads that prose in the one place where two columns sit side by side and one of them is the outcome.

What it refuses, in a table that carries both a `Tested against` column and a `Result` column:

  S1  the evidence cell records a sign and the Result cell records none, so the row's outcome is not in its outcome
      column. The sign is in the file, and the row still reads as though nothing was concluded.
  S2  the evidence cell records a negative outcome and the Result cell asserts a positive one, so the row says two
      opposite things about the same run.
  S3  the evidence cell records a positive outcome and the Result cell records a negative one, the same contradiction
      the other way round.

Both cells are quoted in every refusal, because the repair is a judgement about what the run actually did and the
person making it needs to see the two sentences.

What it does not judge, said here so the blind spot is visible rather than assumed away:

  - A table with no `Result` column. The reach tables (`| Where the X lives | ... | Tested against |`) carry the
    evidence and no outcome column, so there is nothing for the sign to be carried into. The count of those tables
    is printed on every run.
  - A cell that carries both a negative and a positive marker. It is read as mixed and not judged, because the gate
    cannot say which the sentence means and a guess would refuse a correct row. The count of mixed cells is printed
    on every run.
  - Whether the sign is right. This gate reads whether the row carries the sign its evidence carries, not whether the
    run was judged correctly. That is the lane's job and the anchor's.

The vocabulary is written down rather than inferred, and it is the estate's own words, gathered from the cells that
already carry a sign. A new phrasing that means a negative is added here with the row that uses it, so the gate's
reading is one place and can be argued with.

    python3 scripts/knowledge-sign.py --repo .             # report only, exit 0
    python3 scripts/knowledge-sign.py --repo . --check      # the gate: exit 1 on any refusal
    python3 scripts/knowledge-sign.py --repo . --prove      # this gate's own seeded cases, in a temporary tree

Exit: 0 clean, 1 refused, 2 not measurable (no library to read).
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys
import tempfile

# Where the library's rows live: the class files, the class axis, and the stack files under the library.
ROW_GLOBS = [
    os.path.join("_knowledge", "classes", "knowledge", "*.md"),
    os.path.join("_knowledge", "classes", "PRIMITIVES.md"),
    os.path.join("_knowledge", "*", "PRIMITIVES.md"),
]
# Not rows: the index, the scoreboard, and the additions record that patches the scoreboard.
NOT_ROWS = {"INDEX.md", "MEASURE.md", "LOOKUP.md"}

# A negative outcome. Multi-word phrases first so a sentence that says "measured negative" is read as one phrase.
NEGATIVE = [
    "measured negative", "closed negative", "no crossing", "did not cross", "does not cross", "not proved",
    "nothing proved", "nothing created", "no breakout", "no execution", "no stored copy", "not reachable",
    "no route", "not observed", "not authenticated", "shut out", "no hit", "unmeasured", "unreachable",
    "refused", "refusal", "rejected", "blocked", "ignored", "dropped", "no effect", "not accepted",
    # Phrases a Result cell uses to say the row closed on a negative, added from the cells this gate reads rather
    # than guessed: "closes on that route", "Nothing positive, so nothing to report", "no arm produced".
    "closes on that route", "closes on this host", "closes on this surface", "nothing positive", "nothing to report",
    "no arm produced", "no link", "neither header",
]
# A positive outcome: the primitive held, or the run reproduced it.
POSITIVE = [
    "the crossing holds", "holds", "crossed", "crosses", "returns another", "returned another", "is returned",
    "leaked", "leaks", "reproduced", "confirmed", "accepted the", "was accepted", "answered 200 with",
]
# A cell that says nothing at all: blank, or the estate's dash for "no run".
EMPTY = {"", "-", "\u2014", "n/a", "none recorded"}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(path):
    """Every markdown table in the file, as (line number, header cells, [(line number, cells)])."""
    out, header, rows = [], None, []
    for no, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        if line.startswith("|"):
            c = cells(line)
            if header is None:
                header, rows = c, []
                out.append((no, c, rows))
                continue
            if all(set(x) <= set("-: ") for x in c):
                continue
            rows.append((no, c))
        else:
            header, rows = None, []
    return out


def sign(text):
    """(the sign a cell records, the markers that carried it), or (None, []) when it records none.

    A cell carrying both a negative and a positive marker is `mixed`: the sentence may be describing a control that
    passed beside a claim that failed, and a gate that picked one would be guessing.
    """
    t = (text or "").lower()
    neg = [w for w in NEGATIVE if w in t]
    pos = [w for w in POSITIVE if w in t]
    if neg and pos:
        return "mixed", neg + pos
    if neg:
        return "negative", neg
    if pos:
        return "positive", pos
    return None, []


def rows_in(repo):
    """Every file with rows in it, as paths, so the walk and the seeded cases read the same set."""
    out, seen = [], set()
    for pattern in ROW_GLOBS:
        for path in sorted(glob.glob(os.path.join(repo, pattern))):
            if os.path.basename(path) in NOT_ROWS:
                continue
            # The class axis is matched by two of the globs; one file read twice is one file judged twice.
            real = os.path.realpath(path)
            if real in seen:
                continue
            seen.add(real)
            out.append(path)
    return out


def scan(repo):
    """(refusals, counted) - refusals as dicts, counted as the numbers the report prints."""
    refusals = []
    counted = {"files": 0, "tables": 0, "judged_tables": 0, "no_result_tables": 0, "signed": 0, "mixed": 0,
               "unsigned": 0}
    for path in rows_in(repo):
        rel = os.path.relpath(path, repo)
        counted["files"] += 1
        for (_no, head, rows) in tables(path):
            if "Tested against" not in head:
                continue
            counted["tables"] += 1
            i_ev = head.index("Tested against")
            i_res = head.index("Result") if "Result" in head else None
            if i_res is None:
                counted["no_result_tables"] += 1
                continue
            counted["judged_tables"] += 1
            for (rno, c) in rows:
                if i_ev >= len(c) or i_res >= len(c):
                    continue
                evidence, result = c[i_ev], c[i_res]
                if evidence.strip().lower() in EMPTY:
                    continue
                ev, ev_words = sign(evidence)
                if ev is None:
                    # A filled evidence cell that names no sign: the outcome may be in the Result cell, which is the
                    # right place for it, or in neither. This gate cannot tell those apart, so it counts them and says
                    # the number rather than reading silence as a pass.
                    counted["unsigned"] += 1
                    continue
                if ev == "mixed":
                    counted["mixed"] += 1
                    continue
                counted["signed"] += 1
                res, _res_words = sign(result)
                if result.strip().lower() in EMPTY:
                    refusals.append({
                        "rule": "S1", "file": rel, "line": rno, "row": c[0][:40],
                        "why": "the evidence cell records a %s outcome and the Result cell records none, so the row's "
                               "outcome is not in its outcome column" % ev,
                        "evidence": evidence, "result": result,
                    })
                elif ev != res:
                    refusals.append({
                        "rule": "S2" if ev == "negative" else "S3", "file": rel, "line": rno, "row": c[0][:40],
                        "why": "the evidence cell records a %s outcome and the Result cell records a %s one, so the "
                               "row says two opposite things about the same run"
                               % (ev, res if res else "no"),
                        "evidence": evidence, "result": result,
                    })
    return refusals, counted


def show(text, width=320):
    one = " ".join((text or "").split())
    return one if len(one) <= width else one[:width] + "..."


def report(refusals, counted, stream=sys.stdout):
    print("knowledge-sign/1  %d row file(s), %d table(s) with a `Tested against` column, %d of them judged "
          "(they carry a `Result` column)" % (counted["files"], counted["tables"], counted["judged_tables"]),
          file=stream)
    print("  %d signed evidence cell(s) read, %d mixed cell(s) not judged, %d filled evidence cell(s) naming no "
          "sign, %d table(s) with no `Result` column and not judged"
          % (counted["signed"], counted["mixed"], counted["unsigned"], counted["no_result_tables"]), file=stream)
    for r in refusals:
        print("  %s %s:%d row %s - %s" % (r["rule"], r["file"], r["line"], r["row"], r["why"]), file=stream)
        print("      evidence: %s" % show(r["evidence"]), file=stream)
        print("      result  : %s" % show(r["result"]) if r["result"].strip() else "      result  : (empty)",
              file=stream)


def check(repo):
    refusals, counted = scan(repo)
    if counted["judged_tables"] == 0:
        print("knowledge-sign/1  NOT MEASURABLE  no table in this tree carries both a `Tested against` column and a "
              "`Result` column, so there was no row this rule could judge")
        return 2
    report(refusals, counted)
    if refusals:
        print("knowledge-sign/1  RED  %d row(s) carry a signed outcome in their evidence cell and not in their "
              "`Result` cell" % len(refusals))
        print("    the repair is the row's own sentence: write what the run did into `Result`, and change no other "
              "row's prose to make this pass")
        return 1
    print("knowledge-sign/1  CLEAN  every signed evidence cell is carried into its row's `Result` cell")
    return 0


def prove():
    """The gate's own refusal cases, in a temporary tree: a negative that never reached the outcome column, and the
    same row repaired. The control runs first, because a refusal that also fires on a clean row proves nothing."""
    here = os.path.dirname(os.path.abspath(__file__))
    script = os.path.join(here, "knowledge-sign.py")
    header = ("| ID | Primitive | Class | Precondition it needs | Shape, where the source gives one | Provenance | "
              "Source | Tested against | Result |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
    negative = ("| DEMO-1 | A route answers without a credential | authz / hidden route | a host with more routes "
                "than its storefront calls | The route taken from the bundle, sent with no cookie | D | a run record "
                "| demo, 2026-12-15: measured negative - three surfaces refused with `403` | ")
    cases = []

    def run(tmp):
        import subprocess
        p = subprocess.run([sys.executable, script, "--repo", tmp, "--check"], capture_output=True, text=True)
        return p.returncode, (p.stdout or "") + (p.stderr or "")

    def build(result_cell):
        tmp = tempfile.mkdtemp(prefix="knowledge-sign-")
        d = os.path.join(tmp, "_knowledge", "classes", "knowledge")
        os.makedirs(d)
        open(os.path.join(d, "DEMO.md"), "w", encoding="utf-8").write(
            "# a class file with one measured row\n\n" + header + negative + result_cell + " |\n")
        return tmp

    tmp = build("The primitive held on this host")
    rc, out = run(tmp)
    cases.append(("a row whose evidence is a negative and whose Result still asserts the primitive holds is refused, "
                  "with both cells quoted",
                  rc == 1 and "S2" in out and "measured negative" in out and "The primitive held" in out, out))

    tmp = build("Nothing proved. The route answered `403` at the edge on all three surfaces, so the row closes on "
                "this host")
    rc, out = run(tmp)
    cases.append(("the same row with its Result updated to the negative passes", rc == 0, out))

    tmp = build("-")
    rc, out = run(tmp)
    cases.append(("a row whose evidence is a negative and whose Result cell is the estate's dash is refused",
                  rc == 1 and "S1" in out, out))

    tmp = build("")
    d = os.path.join(tmp, "_knowledge", "classes", "knowledge")
    os.remove(os.path.join(d, "DEMO.md"))
    rc, out = run(tmp)
    cases.append(("a tree with no row carrying both columns is not measurable, never a pass",
                  rc == 2 and "NOT MEASURABLE" in out, out))

    bad = 0
    for (what, ok, out) in cases:
        print("%s  %s" % ("PASS" if ok else "FAIL", what))
        if not ok:
            bad += 1
            print("    gate said: " + " ".join(out.split())[:400])
    print("knowledge-sign/1  PROVEN  %d check(s) over %d seeded case(s)" % (len(cases), len(cases)))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="knowledge-sign")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true", help="exit 1 on a row whose outcome is in its evidence cell only")
    ap.add_argument("--prove", action="store_true", help="run this gate's own seeded cases in a temporary tree")
    a = ap.parse_args(argv)
    if a.prove:
        return prove()
    if a.check:
        return check(os.path.abspath(a.repo))
    refusals, counted = scan(os.path.abspath(a.repo))
    report(refusals, counted)
    return 0


if __name__ == "__main__":
    sys.exit(main())
