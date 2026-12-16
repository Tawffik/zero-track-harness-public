#!/usr/bin/env python3
"""lifecycle-claims - a document that states enforcement, checked against the machine that enforces it.

`_shared/LIFECYCLE.md` is read by lanes for authority on what refuses a push. On 2026-12-10 it said the pack
stage's proof was refused by `measure`, and `measure` in `scripts/gate-loop.py` is `zt_measure.py` with blocking
`False` and the reason "advisory: it reports the three numbers, and nothing downstream reads it yet". So the stage
that decides whether he files a report was described as enforced by a check that only counts, and a lane reading
the map would have believed it.

The authority is the loop, not the document. This reads `scripts/gate-loop.py`'s `GATES` list and judges every
claim the document makes about it.

**The shape it reads.** A stage's line that begins `**Gate:**` or `**Gates:**` is a claim that those gates enforce
the stage. A line that begins `**Not a gate:**` is the opposite claim, and it is checked in the other direction: a
blocking gate named there is a defect too. Inside such a block, every backticked bare identifier - no `/`, no `.`,
no space - is read as a gate name, which is why a script is named with its extension (`zt_gate.py`) and a path with
its slashes. A name the loop does not carry is refused: it is a gate that does not exist. A name it carries with
`blocking: False` is refused: an advisory check cannot refuse a push, so it cannot be what a stage rests on.

**A stage with no Gate line is refused.** That is how a stage stops being asked the question at all: the eighth
stage of the lifecycle - money in hand - was absent from the document entirely on 2026-12-10, so nothing in it
said there was no guard where his outcome actually lands.

**What it does not read.** Prose outside those blocks. A sentence elsewhere claiming enforcement is not checked
here, and that limit is written down rather than discovered later. Inside a block, a single backticked word the loop
does not carry (`done`, `since`) is read as prose; a hyphenated lowercase name it does not carry is read as a claim,
so a gate that does not exist is caught wherever its name has the shape of one.

    python3 scripts/lifecycle-claims.py --repo .            # exit 1 on any defect
    python3 scripts/lifecycle-claims.py --repo . --prove    # four cases first, then the tree
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import shutil
import sys
import tempfile

DOC = os.path.join("_shared", "LIFECYCLE.md")
LOOP = os.path.join("scripts", "gate-loop.py")

BLOCK = re.compile(r"^\s*-\s+\*\*(Gate|Gates|Not a gate):", re.I)
STAGE = re.compile(r"^##\s+(.*)$", re.M)
TICK = re.compile(r"`([^`]+)`")
BULLET = re.compile(r"^\s*-\s+\*\*")
GATE_SHAPE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)+$")  # a new bold-labelled bullet ends the block


def load_gates(repo):
    """{gate name: blocking} read out of the loop's GATES literal, without importing it."""
    path = os.path.join(repo, LOOP)
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except (OSError, SyntaxError) as exc:
        return None, "cannot read %s (%s)" % (LOOP, exc)
    for node in tree.body:
        targets = getattr(node, "targets", [])
        if not isinstance(node, ast.Assign) or not any(getattr(t, "id", None) == "GATES" for t in targets):
            continue
        if not isinstance(node.value, (ast.List, ast.Tuple)):
            continue
        gates = {}
        for elt in node.value.elts:
            if not isinstance(elt, ast.Tuple) or len(elt.elts) < 3:
                continue
            name, blocking = elt.elts[0], elt.elts[2]
            if isinstance(name, ast.Constant) and isinstance(name.value, str):
                gates[name.value] = bool(getattr(blocking, "value", False))
        return gates, None
    return None, "no GATES list in %s" % LOOP


def blocks(text):
    """Yield (stage heading, kind, block text) for every Gate / Gates / Not a gate block."""
    lines = text.splitlines()
    stage, out, i = None, [], 0
    while i < len(lines):
        m = STAGE.match(lines[i])
        if m:
            stage = m.group(1).strip()
        if BLOCK.match(lines[i]):
            kind = "not" if "not a gate" in lines[i].lower() else "gate"
            chunk = [lines[i]]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not BLOCK.match(lines[j]) and not STAGE.match(lines[j]) \
                    and not lines[j].lstrip().startswith("#") and not BULLET.match(lines[j]):
                chunk.append(lines[j])
                j += 1
            out.append((stage, kind, "\n".join(chunk)))
            i = j
            continue
        i += 1
    return out


def gate_names(chunk, gates):
    """Gate names in a block: a name the loop carries, or a hyphenated lowercase name it does not.

    A single backticked word the loop does not carry (`done`, `since`) is prose inside a description, not a claim.
    That is the limit of this reader and it is stated here rather than left to be discovered: a claim about a
    nonexistent one-word gate would be read as prose.
    """
    names = []
    for tok in TICK.findall(chunk):
        tok = tok.strip()
        if "/" in tok or "." in tok or " " in tok:
            continue  # a path or a script with its extension, not a gate name
        if tok in gates or GATE_SHAPE.match(tok):
            names.append(tok)
    return names


def check(repo):
    gates, err = load_gates(repo)
    if gates is None:
        return ["cannot judge: " + err], 0, 0
    try:
        text = open(os.path.join(repo, DOC), encoding="utf-8").read()
    except OSError as exc:
        return ["cannot judge: cannot read %s (%s)" % (DOC, exc)], 0, 0

    defects, claims = [], 0
    seen = blocks(text)
    stages = [s for s in STAGE.findall(text) if not s.lower().startswith(("what this map", "the shape",
                                                                          "the estate"))]
    stated = {stage for stage, kind, _ in seen if kind == "gate"}
    for stage in stages:
        if stage not in stated:
            defects.append("%s: stage with no **Gate:** line - nothing says whether it is enforced, and a stage "
                           "nobody asks about is how the money stage was missing" % stage)

    for stage, kind, chunk in seen:
        for name in gate_names(chunk, gates):
            claims += 1
            where = "%s: `%s`" % (stage, name)
            if kind == "gate":
                if name not in gates:
                    defects.append(where + " - no such gate in the loop's GATES list")
                elif not gates[name]:
                    defects.append(where + " - in the loop with blocking: False, so it refuses nothing; an "
                                           "advisory check cannot be what a stage rests on")
            else:
                if name in gates and gates[name]:
                    defects.append(where + " - named as not a gate, but the loop carries it as blocking")
    return defects, claims, len(gates)


# ---------------------------------------------------------------- proof

CASES = [
    ("a true claim passes", True,
     'GATES = [("alpha-gate", ["python3", "a.py"], True, "why"), ("beta-gate", ["python3", "b.py"], False, "advisory")]\n',
     "# map\n\n## 1. Alpha - the first stage\n\n- **Gate:** `alpha-gate` (refuses a missing file).\n"
     "- **Not a gate:** `beta-gate` counts three numbers and refuses nothing.\n"),
    ("a claim about a gate the loop does not carry refuses", False,
     'GATES = [("alpha-gate", ["python3", "a.py"], True, "why")]\n',
     "# map\n\n## 1. Alpha - the first stage\n\n- **Gate:** `ghost-gate` (does not exist).\n"),
    ("a claim about an advisory gate refuses", False,
     'GATES = [("alpha-gate", ["python3", "a.py"], True, "why"), ("beta-gate", ["python3", "b.py"], False, "advisory")]\n',
     "# map\n\n## 1. Alpha - the first stage\n\n- **Gate:** `beta-gate` (advisory).\n"),
    ("a stage with no gate line refuses", False,
     'GATES = [("alpha-gate", ["python3", "a.py"], True, "why")]\n',
     "# map\n\n## 1. Alpha - the first stage\n\n- **Writes:** something.\n"),
]


def prove():
    held, passed = 0, 0
    for label, expect_clean, loop_src, doc_src in CASES:
        tmp = tempfile.mkdtemp(prefix="lifecycle-claims-")
        try:
            os.makedirs(os.path.join(tmp, "scripts"))
            os.makedirs(os.path.join(tmp, "_shared"))
            open(os.path.join(tmp, LOOP), "w", encoding="utf-8").write(loop_src)
            open(os.path.join(tmp, DOC), "w", encoding="utf-8").write(doc_src)
            defects, _, _ = check(tmp)
            held += 1
            ok = (not defects) if expect_clean else bool(defects)
            print("  case %d: %-46s %s" % (held, label, "held" if ok else "DID NOT HOLD"))
            if not ok:
                print("           defects: %s" % (defects or "none"))
            passed += 1 if ok else 0
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("lifecycle-claims  PROVEN  %d of %d case(s)" % (passed, held))
    return passed == held


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true", help="run the four planted cases first, then judge the tree")
    ap.add_argument("--prove-only", action="store_true", help="the cases only, nothing judged")
    args = ap.parse_args()

    if args.prove or args.prove_only:
        if not prove():
            print("lifecycle-claims  FAIL  a planted case did not hold")
            return 1
        if args.prove_only:
            return 0

    defects, claims, ngates = check(args.repo)
    if defects:
        for d in defects:
            print("  " + d)
        print("lifecycle-claims  FAIL  %d defect(s) in %d claim(s) over %d gate(s)" % (len(defects), claims, ngates))
        return 1
    print("lifecycle-claims  CLEAN  %d claim(s) over %d gate(s): every gate a stage rests on exists in the loop and "
          "is blocking, and every stage says what enforces it" % (claims, ngates))
    return 0


if __name__ == "__main__":
    sys.exit(main())
