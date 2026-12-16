#!/usr/bin/env python3
"""knowledge-join - every KNOWLEDGE status claim has to agree with the LIFECYCLE row it cites.

`programmes/<programme>/KNOWLEDGE.md` is the file a lane reads to decide what is already dead. Each
status cell names LIFECYCLE rows and their status, as in `18 CLOSED-SAFE, 60 OPEN-PENDING`. Nothing
checked those names against the rows they cite, so a status corrected in LIFECYCLE could stay wrong in
KNOWLEDGE - which is how row 3 went on reading "measured dead" after row 60 had measured the opposite,
and a lane stopped on a dead end that was not dead.

The join is `scripts/knowledge_join.py`, the lifecycle lane's own tool. This wrapper runs it over every
programme that holds both tables and maps its answer onto the loop's statuses. It does not re-implement
the comparison and it never repairs a disagreement: a gate that edits the thing it judges stops being a
gate.

Two limits the join states about itself, kept visible here rather than papered over:

  * it strips parentheticals, so a claim made only inside brackets is invisible to it;
  * it cannot say which side is right. It prints both cells, and the row wins: a disagreement is
    corrected in KNOWLEDGE.md, never by editing LIFECYCLE to match the claim.

A programme with a KNOWLEDGE.md and no LIFECYCLE.md is named as not joinable. There are no rows to join
onto and the join exits 2 on it, so silence there would read as a pass over a table nobody compared.

    python3 scripts/knowledge-join-gate.py --repo .      # the loop's call

Exit: 0 every claim in every joinable programme matches, 1 any disagreement or a table that will not
parse, 2 nothing to join at all - which is not a pass.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
JOIN = os.path.join(HERE, "knowledge_join.py")
COUNTED = re.compile(r"(\d+) of (\d+) lifecycle row\(s\) carry a vocabulary status, "
                    r"(\d+) claim\(s\) checked")


def programmes(repo):
    """(joinable, unjoinable) slugs: those with both tables, and those with only KNOWLEDGE.md."""
    base = os.path.join(repo, "programmes")
    joined, unjoinable = [], []
    if not os.path.isdir(base):
        return joined, unjoinable
    for slug in sorted(os.listdir(base)):
        folder = os.path.join(base, slug)
        if not os.path.isdir(folder):
            continue
        know = os.path.isfile(os.path.join(folder, "KNOWLEDGE.md"))
        life = os.path.isfile(os.path.join(folder, "LIFECYCLE.md"))
        if know and life:
            joined.append(slug)
        elif know:
            unjoinable.append(slug)
    return joined, unjoinable


def magnitude():
    """The counts, from a fixture whose answers are stated by hand before the gate runs.

    Two numbered rows in section 2, one carrying a status from the vocabulary and one not; one KNOWLEDGE claim citing
    the first with the status its row states. Counted from that description: "1 of 2 lifecycle row(s) carry a
    vocabulary status, 1 claim(s) checked", and the join is clean. The denominator is what this gate printed without
    until 2026-12-15 - it said "1 lifecycle row(s)" and read as the programme's total. Then the claim's status is
    changed, and the same fixture must produce one disagreement.
    """
    want_clean = "1 of 2 lifecycle row(s) carry a vocabulary status, 1 claim(s) checked"
    tmp = tempfile.mkdtemp(prefix="knowledge-join-magnitude-")
    defects = []
    try:
        demo = os.path.join(tmp, "programmes", "demo")
        os.makedirs(demo, exist_ok=True)
        with open(os.path.join(demo, "LIFECYCLE.md"), "w", encoding="utf-8") as fh:
            fh.write("# LIFECYCLE\n\n## 1. Status vocabulary\n\n"
                     "| Status | What it means here |\n| --- | --- |\n"
                     "| CLOSED-SAFE | measured, and the boundary holds |\n"
                     "| OPEN-PENDING | not measured yet |\n\n"
                     "## 2. Rows\n\n"
                     "| # | What | Status | Evidence | Note |\n| --- | --- | --- | --- | --- |\n"
                     "| 1 | the first row | CLOSED-SAFE 2026-12-15 | a.md | - |\n"
                     "| 2 | the second row | not measured | b.md | - |\n")
        know = os.path.join(demo, "KNOWLEDGE.md")

        def write_knowledge(status):
            with open(know, "w", encoding="utf-8") as fh:
                fh.write("# KNOWLEDGE\n\n| # | What | Have it | Claim | Cites | Why |\n"
                         "| --- | --- | --- | --- | --- | --- |\n"
                         "| 1 | the first row | yes | 1 %s | a | the fixture's own row |\n" % status)

        write_knowledge("CLOSED-SAFE")
        me = os.path.abspath(__file__)
        p = subprocess.run([sys.executable, me, "--repo", tmp], capture_output=True, text=True)
        out = (p.stdout or "") + (p.stderr or "")
        if p.returncode != 0:
            defects.append("the gate refused a fixture whose one claim matches its row: %s" % out.strip()[:200])
        elif want_clean not in out:
            defects.append("it printed %r where the fixture states %r" % (out.strip()[:200], want_clean))
        write_knowledge("OPEN-PENDING")
        p = subprocess.run([sys.executable, me, "--repo", tmp], capture_output=True, text=True)
        out = (p.stdout or "") + (p.stderr or "")
        if p.returncode == 0:
            defects.append("a claim contradicting its row was not refused: %s" % out.strip()[:200])
        elif "DISAGREE" not in out:
            defects.append("the refusal does not name the disagreement: %s" % out.strip()[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return defects


def main(argv=None):
    ap = argparse.ArgumentParser(prog="knowledge-join-gate")
    ap.add_argument("--repo", default=".", help="the estate to join")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        mag = magnitude()
        print("%s %-45s %s" % ("PASS" if not mag else "FAIL", "magnitude: 1 of 2 rows carry a status, 1 claim",
                               "the counts and the disagreement are the fixture's own" if not mag else mag[0]))
        if mag:
            return 1
    repo = os.path.abspath(a.repo)

    if not os.path.isfile(JOIN):
        print("knowledge-join  NOT MEASURABLE  scripts/knowledge_join.py is not here, so no status claim "
              "was compared with the row it cites")
        return 2

    joined, unjoinable = programmes(repo)
    if not joined:
        named = ", ".join(unjoinable) if unjoinable else "no programme at all"
        print(f"knowledge-join  NOT MEASURABLE  no programme holds both KNOWLEDGE.md and LIFECYCLE.md "
              f"({named}), so there was no claim to join onto a row. Nothing here says the claims agree")
        return 2

    rows = claims = total = 0
    disagreements = []
    for slug in joined:
        p = subprocess.run([sys.executable, JOIN, "--programme", os.path.join(repo, "programmes", slug)],
                           capture_output=True, text=True, cwd=repo)
        out = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
        m = next((COUNTED.search(line) for line in out if COUNTED.search(line)), None)
        if m:
            rows += int(m.group(1))
            total += int(m.group(2))
            claims += int(m.group(3))
        if p.returncode == 0:
            print(f"  {slug}: {m.group(1)} of {m.group(2)} row(s), {m.group(3)} claim(s), every claim matches" if m
                  else f"  {slug}: clean, but the join printed no count")
        elif p.returncode == 1:
            disagreements.append(slug)
            for line in out:
                print(f"  {slug}: {line.strip()}")
        else:
            # Exit 2 is the join saying it could not parse a table. That is a defect in the document,
            # not an unreadable input: both files are here and it still could not read them.
            disagreements.append(slug)
            for line in out:
                print(f"  {slug}: {line.strip()}")
            print(f"  {slug}: the join exited {p.returncode} - it could not parse this programme's tables")

    if disagreements:
        print(f"knowledge-join/1  {len(disagreements)} of {len(joined)} programme(s) disagree "
              f"({', '.join(disagreements)}): read both cells, the row wins and KNOWLEDGE.md is the file "
              f"to correct. A claim inside brackets was not seen")
        return 1

    note = ""
    if unjoinable:
        note = f"; not joinable, no LIFECYCLE.md: {', '.join(unjoinable)}"
    print(f"knowledge-join/1  CLEAN  {len(joined)} programme(s), {rows} of {total} lifecycle row(s) carry a "
          f"vocabulary status, {claims} claim(s) "
          f"checked against the rows they cite{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
