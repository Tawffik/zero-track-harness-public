#!/usr/bin/env python3
"""stage-knowledge - what knowledge each of the seven stages must have, what exists, and what is missing.

Why this exists. The plan defines seven stages and the gate each one has to pass. It does not say what a lane must
have READ before it can pass that gate, so a lane opens a stage with whatever it happens to know and the gap is
discovered mid-work. This file declares the requirement per stage, measures it against the tree, and writes the gap
list - so the list exists before a lane works the stage rather than after.

Nothing here is a second opinion about what the estate knows: every requirement is a path in this repo. A stage whose
requirement is missing is printed as a gap, and the gap list is written into `_knowledge/STAGE-KNOWLEDGE.md`, which
`scripts/lane-brief.py` prints when a lane opens that stage.

Usage:
  python3 scripts/stage-knowledge.py --repo .            # print the table, write _knowledge/STAGE-KNOWLEDGE.md
  python3 scripts/stage-knowledge.py --repo . --check    # fail when the committed file no longer matches the tree
  python3 scripts/stage-knowledge.py --repo . --stage S3 # one stage, for the lane brief

Exit: 0 ok, 1 stale (check), 2 usage.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

OUT = os.path.join("_knowledge", "STAGE-KNOWLEDGE.md")

# One row per requirement: (stage, what the stage needs it for, [candidate paths - the first that exists wins]).
REQUIREMENTS = [
    ("S0", "how to read a scope page: the two quotes, the wildcard answer, the exclusion list that is the real scope",
     ["_knowledge/SCOPE-READING.md"]),
    ("S0", "the stage definitions and the gate each one passes", ["_knowledge/METHOD.md"]),
    ("S0", "every exclusion clause the estate has collected, across programmes", ["_knowledge/EXCLUSIONS-AUDIT.md"]),
    ("S0", "where two sources disagree about a programme's scope", ["_knowledge/SCOPE-DISAGREEMENTS-2026-12-10.md"]),

    ("S1", "the duplicate gate: which sources, in what order, and what a search has to record",
     ["programmes/DUP-PLAN.md"]),
    ("S1", "the duplicate check as a procedure, from the paid-report side",
     ["_knowledge/from-finding-to-paid/DUPLICATE-CHECK.md"]),
    ("S1", "the source register the check reads", ["_knowledge/sources/SOURCES.md"]),

    ("S2", "the structure questions every asset row has to answer", ["_shared/TARGET-STRUCTURE.md"]),
    ("S2", "the primitive library recon is looking for evidence of", ["_knowledge/classes/PRIMITIVES.md"]),
    ("S2", "what is already known about the estate's stacks", ["_knowledge/scenarios/CVES.md"]),
    ("S2", "a stack file for the plan's chosen target (Zoho), which is a research job and not a file to invent",
     ["_knowledge/zoho/PRIMITIVES.md"]),
    ("S2", "a stack file for the target's own stack",
     ["_knowledge/asm/PRIMITIVES.md", "_knowledge/hybris-occ/PRIMITIVES.md",
      "_knowledge/hybris-platform/PRIMITIVES.md", "_knowledge/spartacus/PRIMITIVES.md",
      "_knowledge/mattermost/PRIMITIVES.md", "_knowledge/wordpress/PRIMITIVES.md"]),

    ("S3", "one row per class, with its first test", ["_knowledge/classes/knowledge/INDEX.md"]),
    ("S3", "how to look a class up from a surface", ["_knowledge/classes/LOOKUP.md"]),
    ("S3", "the OAuth and object-authorisation families that paid, with what each paid",
     ["_knowledge/classes/knowledge/OAUTH-AUTHORIZATION-REQUEST.md"]),

    ("S4", "how to build an identity and permission map: roles, objects, and the two-account control",
     ["_knowledge/IDENTITY-AND-PERMISSIONS.md"]),
    ("S4", "how to make a second identity that can be tested with", [
        "_knowledge/capabilities/privilege-escalation-test-identity.md"]),

    ("S5", "the primitives a sweep tests against", ["_knowledge/classes/PRIMITIVES.md"]),
    ("S5", "the hypotheses a sweep is checking", ["_knowledge/scenarios/HYPOTHESES.md"]),
    ("S5", "the primitives that have no public writeup, ranked", ["_knowledge/GAPS.md"]),

    ("S6", "what turns a chain into a paid report", ["_knowledge/from-finding-to-paid/README.md"]),
    ("S6", "how to choose the programme a report goes to",
     ["_knowledge/from-finding-to-paid/CHOOSING-THE-PROGRAMME.md"]),
    ("S6", "what the public record already shows about this class of chain", ["_knowledge/prior-art"]),
]

STAGES = ("S0", "S1", "S2", "S3", "S4", "S5", "S6")


def signs(repo: str) -> dict:
    """What this estate's own record says about each class: refuted, unmeasured, or measured with no negative.

    Why this is here and not in the brief. A stage opened with a class our own cells have already refuted costs the lane
    the hour the class takes and teaches it nothing the record did not already say. The measurement belongs with the
    stage's other knowledge coverage, which is what this file is; the printing belongs in the brief, and the brief reads
    this file.

    The vocabulary that reads a cell's sign is imported from `scripts/knowledge-sign.py` rather than restated. A second
    copy of a word list drifts, and the copy that drifts is the one a lane acts on.

    The join from a stage to a class is not declared anywhere in this tree: `_knowledge/METHOD.md` has seven stages,
    `_knowledge/classes/knowledge/CLASS-LIFECYCLE.md` places classes on eleven steps, and no file maps one to the
    other. So this answers for the whole library and says so, rather than inventing an assignment.
    """
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("knowledge_sign", os.path.join(here, "knowledge-sign.py"))
    ks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ks)
    refuted, unmeasured, clear = [], [], []
    for path in ks.rows_in(repo):
        rel = os.path.relpath(path, repo)
        neg, evidenced, total = [], 0, 0
        for (_no, head, rows) in ks.tables(path):
            if "Tested against" not in head:
                continue
            i_ev = head.index("Tested against")
            for (rno, c) in rows:
                if i_ev >= len(c):
                    continue
                total += 1
                ev = c[i_ev].strip()
                if ev.lower() in ks.EMPTY:
                    continue
                evidenced += 1
                if ks.sign(ev)[0] == "negative":
                    neg.append((c[0][:44], rno, " ".join(ev.split())[:260]))
        if total == 0:
            # A file with no `Tested against` table at all is a record, not a row file, and a record has no outcome
            # to be refuted or unmeasured.
            continue
        if neg:
            refuted.append((rel, neg))
        elif evidenced == 0:
            unmeasured.append((rel, total))
        else:
            clear.append((rel, evidenced))
    return {"refuted": refuted, "unmeasured": unmeasured, "clear": clear}


def render_signs(s: dict) -> list[str]:
    """The three lists, short, for a lane that is about to pick a class up."""
    out = ["KNOWLEDGE SIGNS - what our own record says, measured now, before a class is picked up:"]
    if s["refuted"]:
        out.append("  REFUTED ON AT LEAST ONE SURFACE - our cells record a negative here, so read the cell before "
                   "spending the hour:")
        for (rel, rows) in s["refuted"]:
            for (row, rno, ev) in rows:
                out.append("    %s row %s (line %d): %s" % (rel, row, rno, ev))
    else:
        out.append("  REFUTED ON AT LEAST ONE SURFACE - none: no class cell records a negative outcome in this tree.")
    if s["unmeasured"]:
        out.append("  UNMEASURED HERE - no run behind any row, so nothing is known either way: %s"
                   % ", ".join("%s (%d row(s))" % (rel, n) for (rel, n) in s["unmeasured"]))
    if s["clear"]:
        out.append("  MEASURED, NO NEGATIVE ON RECORD - still suggested: %s"
                   % ", ".join("%s (%d row(s))" % (rel, n) for (rel, n) in s["clear"]))
    out.append("  The stage-to-class join is not declared in this tree, so this list is the whole library's, not "
               "this stage's: `_knowledge/METHOD.md` has seven stages and `CLASS-LIFECYCLE.md` places classes on "
               "eleven steps, and no file maps one to the other.")
    return out



def measure(repo: str) -> list[dict]:
    rows = []
    for stage, need, paths in REQUIREMENTS:
        found = next((p for p in paths if os.path.exists(os.path.join(repo, p))), None)
        rows.append({"stage": stage, "need": need, "paths": paths, "found": found, "present": found is not None})
    return rows


def gaps(rows: list[dict]) -> list[dict]:
    return [r for r in rows if not r["present"]]


def render(rows: list[dict], repo: str) -> str:
    today = dt.date.today().isoformat()
    out = [
        "# STAGE-KNOWLEDGE - what each stage must have read, and what is missing",
        "",
        "Generated by `scripts/stage-knowledge.py` on %s. Do not edit by hand: the gate `stage-knowledge` fails when "
        "this file stops matching the tree." % today,
        "",
        "**How to read it.** One row per requirement. `present` names the file that satisfies it; `MISSING` is a gap, "
        "and the gap list at the end is the list a lane reads before it works that stage. A gap is not permission to "
        "skip the reading: it is the work that has to be written first.",
        "",
    ]
    for stage in STAGES:
        rows_s = [r for r in rows if r["stage"] == stage]
        have = sum(1 for r in rows_s if r["present"])
        out.append("## %s - %d of %d requirements present" % (stage, have, len(rows_s)))
        out.append("")
        out.append("| what the stage needs | where it is | state |")
        out.append("| --- | --- | --- |")
        for r in rows_s:
            where = "`%s`" % r["found"] if r["found"] else " or ".join("`%s`" % p for p in r["paths"])
            out.append("| %s | %s | %s |" % (r["need"], where, "present" if r["present"] else "**MISSING**"))
        out.append("")
    g = gaps(rows)
    out.append("## The gap list, %d of %d" % (len(g), len(rows)))
    out.append("")
    if not g:
        out.append("No gaps: every requirement is a file in the tree.")
    for r in g:
        out.append("- **%s** - %s. Expected at %s." % (r["stage"], r["need"], " or ".join("`%s`" % p for p in r["paths"])))
    out.append("")
    out.append("## What this audit does not claim")
    out.append("")
    out.append("- A present file is not a complete file. This measures that the knowledge exists where a lane looks "
               "for it, not that every class or stack in the world is covered.")
    out.append("- `_knowledge/GAPS.md` and `_knowledge/classes/PRIMITIVE-GAPS.md` remain the registers of *primitive* "
               "gaps - things worth trying that nobody has written up. This file is about *coverage*: does the "
               "reading a stage requires exist at all. They answer different questions and neither replaces the other.")
    out.append("")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--stage", default=None, help="print one stage's rows and gaps only")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    rows = measure(a.repo)
    if a.stage:
        rows = [r for r in rows if r["stage"] == a.stage.upper()]
        if not rows:
            sys.exit("no requirements declared for stage %s" % a.stage)
    if a.json:
        print(json.dumps({"rows": rows, "gaps": gaps(rows), "signs": signs(a.repo)}, indent=2))
        return 0

    if a.stage:
        # The lane-brief path: the stage's requirements, then what the record says about the classes it may pick up.
        for line in render_signs(signs(a.repo)):
            print(line)
        print("")

    text = render(measure(a.repo), a.repo)
    path = os.path.join(a.repo, OUT)

    if a.check:
        if not os.path.isfile(path):
            print("stage-knowledge/1  RED  %s is missing; run without --check to write it" % OUT)
            return 1
        have = open(path, encoding="utf-8").read()
        # The date line moves with the calendar; compare everything else.
        strip = lambda t: "\n".join(l for l in t.splitlines() if not l.startswith("Generated by "))
        if strip(have) != strip(text):
            print("stage-knowledge/1  RED  %s no longer matches the tree; the gap list a lane reads is stale" % OUT)
            return 1
        g = gaps(measure(a.repo))
        print("stage-knowledge/1  CLEAN  %d requirement(s), %d gap(s)" % (len(REQUIREMENTS), len(g)))
        return 0

    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    for stage in STAGES:
        rs = [r for r in rows if r["stage"] == stage]
        if not rs:
            continue
        have = sum(1 for r in rs if r["present"])
        print("%s  %d/%d present%s" % (stage, have, len(rs),
              "" if have == len(rs) else "   MISSING: " + "; ".join(r["need"][:60] for r in rs if not r["present"])))
    print("wrote %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
