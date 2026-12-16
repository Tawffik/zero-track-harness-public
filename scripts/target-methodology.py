#!/usr/bin/env python3
"""target-methodology - the per-target methodology, generated from a profile, with two refusals that are structural.

His instruction, 2026-12-09 18:30 (telegram 85632506): a proper plan and methodology, custom for every target
according to the target's nature, with the knowledge, the harness and the tools wired into it. `scripts/target-plan.py`
answers the join for one file, `ATTACK-PLAN.md`. Tonight two lanes produced the rest of the shape by hand - SCOPE,
scope.json, TARGET-MODEL, PLAN, CLASS-FIT, attempts - and that hand output is the specification. This script emits the
same set from one profile file, so the next target starts from the estate instead of from a blank page.

What it generates, into `programmes/<slug>/`:

  SCOPE.md        the S0 record: the source lists with their dates and hashes, the programme's own numbers, the rules
                  it quotes, the gates, and any conflict named rather than resolved
  scope.json      the machine copy: entity and kind per asset, the hash of every source list it was cut from
  TARGET-MODEL.md the map: boundary, nodes, surfaces, edges, hypotheses, each edge recording what was measured
  PLAN.md         the work type, the one control, the chain register, the ordered steps
  CLASS-FIT.md    which library classes have a surface here and which do not, from the class axis, and the boundary the
                  programme pays at, which is the question that decides whether a surface is worth a day
  attempts/*.md   one stub per step, with its outcomes written before the request (`--attempts`)

**The two refusals, which are the reason this is a gate and not a template.**

  R1  a step cannot be written without its kill and its named outcomes. The generator refuses to emit a step whose
      `kill` is blank or whose `outcomes` names fewer than two results, and `--check` refuses an existing PLAN.md whose
      step block carries no `kill:` line or no `outcomes:` line. A plan without a kill is a list of requests with an
      owner's name on it.
  R2  a finding cannot be written without the response that produced it. `--finding` refuses to write a finding record
      with no `response:`, and `--check` refuses an existing finding whose `response:` is blank or names a file that is
      not in the tree.

Both refusals have a write side and a check side, because a rule that only refuses new writes lets the files already on
disk stay wrong, and a rule that only checks lets a lane write the bad file and find out at the gate.

**R3, added 2026-12-10: a step says what kind of evidence its ground is.** `ground_kind` takes one of four words -
response, record, published case, static reading - and a step whose ground is a mix is recorded at the weakest kind it
names, because a plan should understate its evidence rather than overstate it. A step that does not say is counted as
`unstated` and counts as nothing, and `--check` prints, per plan, how many of its steps rest on a static reading. The
field exists because one `ground` string held a response somebody read, a reading of a client bundle and a published
case with the same syntax, so an artefact read more certain than its evidence - the defect this estate keeps
re-committing, in its own files as well as in a lane's.

**R6, added 2026-12-10: a step passes the target-specific gate or it is refused, and the verdict is the matrix's.**
`gate:` is not a judgement the generator makes. Each step names its `rows:` in the class matrix and the generator reads
the `GATE:` line those rows already carry. There are three states, and the middle one is the point:

  `passes`     every row carries `GATE: passes` - the step is a **check** and may run as one.
  `fails`      a row carries `GATE: fails` - known pattern work that any scanner finds first. The step is **refused**
               and its matrix line printed, because this is the state that saves a request and a duplicate.
  unmeasured   the rows carry no verdict yet - the step is a **measurement**. It stays in the plan, is marked as a
               measurement, and says what it produces: a `GATE:` verdict on those rows, not a finding. A measurement
               step that has produced no verdict by the end of its run is not a submittable anything.

Treating unmeasured as a refusal was the first version of this rule and it was backwards: it emptied a plan of exactly
the steps that do the work which creates the verdicts, in the name of preventing duplicate effort. Lanes that cost no request
(`dupe-check`, `write-up`) are exempt and say so. A refused step is never dropped silently: it is printed in section 3b
with its lane, its request, the outcome it was going to establish, and the gate line that refused it, so the cut can be
argued row by row. R6 applies to a profile that sets `gate_required`, so it lands on one target at a time rather than
emptying every plan in the tree on the day it ships.

**R5, added 2026-12-10: a bare `--write` cannot delete a line the profile does not reproduce.** Before it writes, the
generator reads each file it would replace and collects the non-blank lines in the old body that the new body does not
carry. If there are any and `--force` is not passed, it refuses, names each file with its count and shows the first of
each, and writes nothing at all - not even the files that would have been lossless. The reason is a real one: swisscom's
SCOPE.md was generated, then a lane added a 133-row asset table and a paragraph under it, and a later `--write` deleted
172 lines with no message. The generator cannot tell stale generator output from a person's writing, so it asks. A
regeneration after a profile edit is exactly the moment a lane should see what is about to vanish, and one `--force`
after reading the list is the whole cost. An entry table a lane added by hand is better carried in the profile as
`lists[].rows`, which this generator emits back verbatim, and prose a lane wrote is carried as `scope_header` or
`assets_note`, which the emitter prints verbatim.

**That cost is deliberate and is not to be narrowed without the owner's decision.** The guard cannot tell stale
generator output from a hand edit, so it asks every time, and a change to the generator or to a profile therefore costs
one `--force`. Narrowing it would need a provenance stamp on every generated file and a rule for what a stamp does not
cover, which is a change of its own; the alternative - trusting a file that carries a generator's header to be all
generator output - is exactly the assumption that deleted swisscom's 172 lines.

A third refusal comes from the estate's own discipline and costs nothing: an edge that records a measurement must name a
file that exists. `measured: unmeasured` is the honest default and is what the generator writes when the profile says
nothing.

    python3 scripts/target-methodology.py --repo . --slug swisscom --write
    python3 scripts/target-methodology.py --repo . --slug swisscom --write --attempts
    python3 scripts/target-methodology.py --repo . --check              # R1 and R2 over the whole tree
    python3 scripts/target-methodology.py --repo . --slug swisscom --diff DIR   # generated vs what a lane wrote by hand
    python3 scripts/target-methodology.py --prove                        # both refusals, seeded, then the tree

Exit: 0 clean, 1 a refusal or a stale file, 2 no profile to read (which is not a pass).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import glob as glob_mod
import re
import shutil
import subprocess
import sys
import tempfile

PROFILE = os.path.join("_knowledge", "targets", "%s", "PROFILE.json")
OUT = os.path.join("programmes", "%s")
CLASS_INDEX = os.path.join("_knowledge", "classes", "knowledge", "INDEX.md")
AXIS = os.path.join("_knowledge", "classes", "PRIMITIVES.md")

STEP_RE = re.compile(r"^- \[[ x]\] \*\*(?:Step )?(\d+)\b")
TAG = r"`%s:`"
FINDING_FIELDS = ("statement", "response", "map_row", "primitive")

# Strongest first. A step whose ground is a mix is recorded at the weakest kind it names: a plan should understate its
# evidence and never overstate it. `unstated` is not a kind - it is the absence of an answer, and it counts as nothing.
GROUND_KINDS = ("response", "record", "published case", "static reading")
GROUND_RANK = {k: i for i, k in enumerate(GROUND_KINDS)}
GROUND_UNSTATED = "unstated"


def resolve_ground_kind(step):
    """The weakest ground kind a step names, or `unstated`. A word outside the vocabulary is a refusal."""
    raw = step.get("ground_kind")
    if raw in (None, "", []):
        return GROUND_UNSTATED, []
    vals = raw if isinstance(raw, (list, tuple)) else [raw]
    vals = [str(v).strip().lower() for v in vals if str(v).strip()]
    if not vals:
        return GROUND_UNSTATED, []
    bad = [v for v in vals if v not in GROUND_RANK]
    if bad:
        raise Refusal("PLAN: step %r names ground_kind %s - the vocabulary is closed (%s), and a ground that is a mix "
                      "is recorded at the weakest kind it names" % (
                          step.get("title") or step.get("id") or "?", ", ".join(repr(b) for b in bad),
                          ", ".join(GROUND_KINDS)))
    return max(vals, key=lambda v: GROUND_RANK[v]), vals


class Refusal(Exception):
    """A structural rule fired. Carries the named reason the CLI prints."""


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def die(msg, code=1):
    print(msg, file=sys.stderr)
    raise SystemExit(code)


# ------------------------------------------------------------------ profile

def load_profile(root, slug, path=None):
    path = path or os.path.join(root, PROFILE % slug)
    if not os.path.isfile(path):
        die("target-methodology: no profile at %s - a target with no profile is not a plan, it is a name" % (PROFILE % slug), 2)
    try:
        prof = json.loads(read(path))
    except json.JSONDecodeError as exc:
        die("target-methodology: %s is not JSON (%s)" % (PROFILE % slug, exc), 2)
    prof.setdefault("slug", slug)
    return prof


def require(prof, key, what):
    val = prof.get(key)
    if val in (None, "", [], {}):
        raise Refusal("profile carries no %s, and %s" % (key, what))
    return val


# ------------------------------------------------------------------ R1: a step carries its kill and its outcomes

def method_sections(root, rel):
    """Section ids the merged method actually carries, as {id: title}. R7: a step names one that exists."""
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        raise Refusal("R7: the method file %r does not exist in this tree, so no step's `method:` can be checked" % rel)
    out = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^##\s+(\d+)\.\s+(.*)$", line.strip())
        if m:
            out["\u00a7" + m.group(1)] = m.group(2).strip()
    if not out:
        raise Refusal("R7: %r carries no numbered `## N. Title` section, so a step cannot point at one" % rel)
    return out

def run_order(root, rel):
    """{row id: item number} from the method's `## N.` run-order section, ranges expanded. R8."""
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        return {}
    item, out, inside = None, {}, False
    for line in open(path, encoding="utf-8"):
        st = line.strip()
        if st.startswith("## "):
            inside = "run order" in st.lower()
            item = None
            continue
        if not inside:
            continue
        m = re.match(r"^(\d+)\.\s", st)
        if m:
            item = int(m.group(1))
        if item is None:
            continue
        for full, fam1, n1, fam2, n2 in re.findall(r"(SW-M-([A-Z]{2}))-(\d+)\s+to\s+SW-M-([A-Z]{2})-(\d+)", st):
            if fam1 == fam2:
                for i in range(int(n1), int(n2) + 1):
                    out["SW-M-%s-%02d" % (fam1, i)] = item
        for rid in re.findall(r"SW-M-[A-Z]{2}-\d{2}", st):
            out.setdefault(rid, item)
    return out

def model_units(root, rel):
    """{unit: title} for the target model's nodes and edges, and the model's own text. R9."""
    path = os.path.join(root, rel)
    if not os.path.exists(path) or not read(path).strip():
        raise Refusal("R9: the target model %r is absent or empty - a plan does not run against a target nobody has modelled" % rel)
    text = read(path)
    out = {}
    for m in re.finditer(r"^### (N\d+) - (.*)$", text, re.M):
        out[m.group(1)] = m.group(2).strip()
    for m in re.finditer(r"^\| (E\d+) \|", text, re.M):
        out[m.group(1)] = "edge %s" % m.group(1)
    if not out:
        raise Refusal("R9: %r carries no node (`### N1 - ...`) and no edge row, so a step cannot name a part of the target it depends on" % rel)
    return out, text


def model_newest_attempt(root, slug):
    d = os.path.join(root, "programmes", slug, "attempts")
    if not os.path.isdir(d):
        return None, None
    newest, name = 0.0, None
    for f in os.listdir(d):
        if not f.endswith(".md"):
            continue
        t = os.path.getmtime(os.path.join(d, f))
        if t > newest:
            newest, name = t, f
    return newest, name

def check_step(step, where, sections=None):
    name = step.get("title") or step.get("id") or "?"
    kill = (step.get("kill") or "").strip()
    outs = [o for o in (step.get("outcomes") or []) if str(o).strip()]
    if not kill:
        raise Refusal("%s: step %r has no kill - a step with no condition that stops it is a request with an owner's name on it" % (where, name))
    if len(outs) < 2:
        raise Refusal("%s: step %r names %d outcome(s) - a step names at least two results before it runs, or its result cannot be told from noise" % (where, name, len(outs)))
    resolve_ground_kind(step)  # R3: a kind outside the vocabulary refuses here, before anything is written
    m = (step.get("method") or "").strip()
    if sections is None:
        return outs  # R7 is opt-in: a profile that names no `method_file` is not held to a method it does not have
    if not m:
        raise Refusal("%s: step %r names no `method:` section - a step that cannot say which section of the method it "
                      "comes from is either new work the method does not cover or filler, and both are recorded, not guessed" % (where, name))
    if m.lower().startswith("none"):
        if not (step.get("method_gap") or "").strip():
            raise Refusal("%s: step %r says the method has no section for it but carries no `method_gap` saying why - "
                          "a gap is a finding about the method, and it is written down" % (where, name))
    elif sections is not None and m not in sections:
        raise Refusal("%s: step %r points at `%s`, which %s does not carry (it carries %s)" % (
            where, name, m, step.get("_method_file", "the method file"), ", ".join(sorted(sections))))
    return outs


def model_stale_refusal(root, slug, mrel):
    """R9: the model must account for the newest attempt file, and the refusal names the file that made it stale.

    A refusal that says only "the model is older than the newest attempt" makes the reader go and find which one; the
    file it names is what has to be accounted for before the model can be rebuilt. Written 2026-12-10 at main's
    direction, on the principle the sweep's three sentences follow: a refusal should say which thing happened.
    """
    newest, newest_name = model_newest_attempt(root, slug)
    mpath = os.path.join(root, mrel)
    if not (newest and os.path.exists(mpath)) or newest <= os.path.getmtime(mpath) + 1:
        return None
    newest_rel = os.path.join("programmes", slug, "attempts", newest_name)
    age = int(newest - os.path.getmtime(mpath))
    return ("R9: %r is stale against %s - that attempt landed %s after the model was last written, so the model does "
            "not account for the newest thing this programme learned, and a stale model is worse than an absent one "
            "because it reads as current. Rebuild the model against that file, then regenerate."
            % (mrel, newest_rel, ("%d minute(s)" % (age // 60)) if age >= 60 else ("%d second(s)" % age)))


def check_hypothesis(h, where):
    hid = h.get("id", "?")
    if not (h.get("kill") or "").strip():
        raise Refusal("%s: hypothesis %s has no kill - it says what would confirm it and not what would close it" % (where, hid))
    outs = [o for o in (h.get("outcomes") or []) if str(o).strip()]
    if len(outs) < 2:
        raise Refusal("%s: hypothesis %s names %d outcome(s), and a hypothesis with one outcome is a belief" % (where, hid, len(outs)))
    return outs


# ------------------------------------------------------------------ R2: a finding carries its response

def check_finding_fields(fields, where):
    for key in FINDING_FIELDS:
        if not (fields.get(key) or "").strip():
            raise Refusal("%s: a finding carries no %s - %s" % (where, key, {
                "statement": "it is not a finding until it says what is wrong",
                "response": "a finding with no response behind it is a guess with a date on it",
                "map_row": "rule 61 binds a finding to the row it attacks",
                "primitive": "rule 61 binds a finding to the primitive it uses",
            }[key]))
    resp = fields["response"].strip()
    return resp


# ------------------------------------------------------------------ the emitted files

def h(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def emit_scope(prof):
    name = prof.get("name") or prof["slug"]
    lists = prof.get("lists") or []
    out = []
    out.append("# %s - the scope of record\n" % name)
    header = prof.get("scope_header")
    if header:
        out.extend(header)
        out.append("")
    else:
        out.append("**What this file is.** The S0 artefact for this target: the source lists quoted with the date read, the")
        out.append("programme's own numbers, the rules it quotes, and the gates. Generated by `scripts/target-methodology.py`")
        out.append("from `_knowledge/targets/%s/PROFILE.json`; do not edit, regenerate.\n" % prof["slug"])
    out.append("## 1. Where the programme lives\n")
    prog = prof.get("programme") or {}
    for key, label in (("page", "Programme page"), ("portal", "Portal or submission route"), ("rules", "Rules or terms"),
                       ("payout", "Payout route"), ("operator", "Who runs it")):
        out.append("- **%s:** %s" % (label, prog.get(key) or "**UNMEASURED** - the profile carries nothing for this"))
    out.append("")
    out.append("## 2. The scope line, in one line\n")
    out.append(prof.get("scope_line") or "**UNMEASURED** - the profile carries no scope line.")
    out.append("")
    if lists:
        out.append("### The lists this record was cut from\n")
        out.append("| List | Source | Date read | Entries | SHA-256 of the entries block |")
        out.append("| --- | --- | --- | --- | --- |")
        for lst in lists:
            entries, rows = lst.get("entries"), lst.get("rows")
            if entries is not None:
                count, digest = len(entries), "`%s`" % h("\n".join(entries))[:16]
            elif rows:
                count, digest = len(rows), "`%s`" % h("\n".join(rows))[:16]
            else:
                count, digest = lst.get("count", "?"), "not carried - the entries are in the source, not in the profile"
            out.append("| %s | %s | %s | %s | %s |" % (lst.get("name", "?"), lst.get("url", "?"), lst.get("date", "?"),
                                                       count, digest))
        out.append("")
    for lst in lists:
        rows = lst.get("rows")
        if not rows:
            continue
        cols = lst.get("row_columns") or ["Entry"]
        title = lst.get("rows_title") or "%s - the %d entries the profile carries" % (lst.get("name", "?"), len(rows))
        out.append("### %s\n" % title)
        note = lst.get("rows_note")
        if note:
            out.extend(note if isinstance(note, list) else [note])
            out.append("")
        out.append("| %s |" % " | ".join(cols))
        out.append("| %s |" % " | ".join("---" for _ in cols))
        out.extend(rows)
        out.append("")
    assets = prof.get("assets") or []
    if assets:
        out.append("### Assets, by entity and kind\n")
        out.append("| Entity | Kind | Count | Source |")
        out.append("| --- | --- | --- | --- |")
        for a in assets:
            out.append("| %s | %s | %s | %s |" % (a.get("entity", "?"), a.get("kind", "?"), a.get("count", "?"), a.get("source", "?")))
        out.append("")
        note = prof.get("assets_note")
        if note:
            out.extend(note)
            out.append("")
    out.append("## 3. The programme's own numbers, as published\n")
    nums = prof.get("numbers") or {}
    if not nums:
        out.append("**UNMEASURED** - the profile carries no published numbers. Nothing is inferred here: a programme that")
        out.append("publishes no per-class table has no per-class table, and a proxy is named as a proxy or not at all.")
    else:
        out.append("| Question | What the programme publishes |")
        out.append("| --- | --- |")
        for q, a in nums.items():
            out.append("| %s | %s |" % (q, a))
    out.append("")
    out.append("## 4. What the rules forbid, quoted\n")
    quoted = prof.get("rules_quoted") or []
    if quoted:
        for r in quoted:
            out.append("- %s *(source: %s)*" % (r.get("quote", "?"), r.get("source", "?")))
    else:
        out.append("**UNMEASURED** - no rule is quoted in the profile, so nothing is claimed about what is forbidden.")
    out.append("")
    gates = prof.get("gates") or []
    out.append("## 5. The gates this target has\n")
    if gates:
        for g in gates:
            out.append("- **%s:** %s *(source: %s)*" % (g.get("name", "?"), g.get("state", "?"), g.get("source", "?")))
    else:
        out.append("- **none recorded** - the profile names no gate, which is a statement a reader should check rather than trust.")
    out.append("")
    conflicts = prof.get("conflicts") or []
    out.append("## 6. Conflicts, named and not resolved here\n")
    if conflicts:
        for c in conflicts:
            out.append("- %s *(sides: %s)*" % (c.get("what", "?"), c.get("sides", "?")))
    else:
        out.append("- none recorded in the profile.")
    out.append("")
    readings = prof.get("contradiction_readings") or []
    for r in readings:
        out.append("## Contradictory rows, read conservatively (%s)\n" % r.get("date", "?"))
        if r.get("note"):
            out.append(str(r["note"]) + "\n")
        if r.get("hosts"):
            out.append("| Host | In-scope row | Out-of-scope row | The reading |")
            out.append("| --- | --- | --- | --- |")
            for row in r["hosts"]:
                out.append("| `%s` | scope/inscope.txt line %s | scope/outofscope.txt line %s | Treated as out of scope "
                           "until the programme resolves it |" % (row.get("host", "?"), row.get("in_line", "?"),
                                                                  row.get("out_line", "?")))
            out.append("")
    out.append("## 7. The dates this file carries\n")
    out.append("| What | When | Source |")
    out.append("| --- | --- | --- |")
    out.append("| Profile decided | %s | `_knowledge/targets/%s/PROFILE.json` |" % (prof.get("decided_on", "?"), prof["slug"]))
    for lst in lists:
        out.append("| List %s read | %s | %s |" % (lst.get("name", "?"), lst.get("date", "?"), lst.get("url", "?")))
    out.append("")
    return "\n".join(out) + "\n"


def _host_lists(prof):
    """The scope's host lists, when the profile carries the programme's own entries.

    A profile that carries only a count cannot fill these: the entries are in the source, and writing a list from a
    count would be inventing it. Where the entries are carried, they are the scope's in-scope and out-of-scope hosts,
    character for character, and `scope-gate` judges the ledger against them instead of against nothing - which on
    2026-12-12 flagged all 133 of swisscom's ledger rows as "not in scope" because the object held no list at all.
    """
    out = {}
    for lst in (prof.get("lists") or []):
        entries = lst.get("entries")
        if not entries:
            continue
        name = str(lst.get("name") or "").lower()
        if name.startswith("in-scope"):
            out["in_scope_hosts"] = list(entries)
            out["host_coverage"] = "hosts"
        elif name.startswith("out-of-scope"):
            out["out_of_scope_hosts"] = list(entries)
    return out


def emit_scope_json(prof):
    lists = prof.get("lists") or []
    return json.dumps({
        "schema": 1,
        "slug": prof["slug"],
        "generated_by": "scripts/target-methodology.py",
        "decided_on": prof.get("decided_on"),
        "type": prof.get("type"),
        "source_lists": [{"name": l.get("name"), "url": l.get("url"), "date": l.get("date"),
                          "entries": len(l["entries"]) if l.get("entries") is not None else l.get("count"),
                          "sha256": h("\n".join(l["entries"])) if l.get("entries") is not None else None}
                         for l in lists],
        "assets": [{"entity": a.get("entity"), "kind": a.get("kind"), "count": a.get("count"), "source": a.get("source")}
                   for a in (prof.get("assets") or [])],
        **_host_lists(prof),
    }, indent=2) + "\n"


def emit_model(prof, root):
    name = prof.get("name") or prof["slug"]
    out = ["# %s - the target model\n" % name]
    out.append("**What this file is.** The whole target on one page: the boundary the model is allowed to describe, the")
    out.append("nodes grouped by shape, the surfaces, the edges between them, and what could be wrong here. Generated by")
    out.append("`scripts/target-methodology.py` from the profile; a cell it cannot fill says `UNMEASURED`, and no cell is")
    out.append("inferred from another target.\n")
    out.append("## 1. The boundary the model is allowed to describe\n")
    out.append(prof.get("boundary") or "**UNMEASURED** - the profile names no boundary.")
    out.append("")
    out.append("## 2. Nodes, grouped by shape rather than listed\n")
    nodes = prof.get("nodes") or []
    if not nodes:
        out.append("**UNMEASURED** - the profile carries no nodes, so the target has no map yet.")
    for n in nodes:
        out.append("### %s - %s\n" % (n.get("id", "?"), n.get("what", "?")))
        out.append("- **Shape:** %s" % n.get("shape", "UNMEASURED"))
        out.append("- **Addresses:** %s" % n.get("addresses", "UNMEASURED"))
        out.append("- **Measured:** %s" % n.get("measured", "unmeasured"))
        out.append("")
    out.append("## 3. Edges\n")
    edges = prof.get("edges") or []
    if edges:
        out.append("| Edge | From -> To | What the edge is | Measured |")
        out.append("| --- | --- | --- | --- |")
        for e in edges:
            out.append("| %s | %s -> %s | %s | %s |" % (e.get("id", "?"), e.get("from", "?"), e.get("to", "?"),
                                                        e.get("what", "?"), e.get("measured", "unmeasured")))
    else:
        out.append("**UNMEASURED** - no edge is recorded.")
    out.append("")
    out.append("## 4. What could be wrong here, and the cheapest thing that tells them apart\n")
    hyps = prof.get("hypotheses") or []
    for hyp in hyps:
        outs = check_hypothesis(hyp, "TARGET-MODEL")
        out.append("### %s - %s\n" % (hyp.get("id", "?"), hyp.get("statement", "?")))
        out.append("- **Edge:** %s" % hyp.get("edge", "UNMEASURED"))
        out.append("- **Cheapest measurement:** %s" % hyp.get("cheapest", "UNMEASURED"))
        out.append("- **Kill:** %s" % hyp["kill"].strip())
        out.append("- **Outcomes:** " + "; ".join(outs))
        out.append("")
    if not hyps:
        out.append("**UNMEASURED** - the profile carries no hypothesis, so no step below it can exist.")
    out.append("## 5. What this model does not claim\n")
    out.append(prof.get("not_claimed") or "- Nothing recorded.")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ R6: the target-specific gate, read from the class matrix

PROCESS_LANES = ("dupe-check", "write-up", "verify")  # R6: verification costs no request either


def gate_quote(line):
    """The GATE sentence as it sits in the row, trimmed to something a reader can check against the matrix."""
    i = line.find("GATE:")
    if i < 0:
        return ""
    q = line[i:].rstrip().rstrip("|").strip().replace("**", "")
    q = re.sub(r"\s+", " ", q)
    return q if len(q) <= 400 else q[:397] + "..."


def matrix_gates(root, slug):
    """row id -> (verdict, gate line) from programmes/<slug>/CLASS-MATRIX.md.

    verdict is `passes`, `fails`, or empty when the row carries no GATE line. Empty is the absence of a measurement,
    not a quiet pass: an unmeasured row has not written the mechanism line that decides whether a submission would be
    a duplicate, so a step bound to one cannot be let through on the strength of the row.
    """
    path = os.path.join(root, OUT % slug, "CLASS-MATRIX.md")
    gates = {}
    if not os.path.exists(path):
        return gates
    for line in read(path).split("\n"):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rid = cells[0] if cells else ""
        if not re.match(r"^[A-Z]+-M-[A-Z]+-\d+$", rid):
            continue
        m = re.search(r"GATE:\s*(passes|fails)", line)
        gates[rid] = (m.group(1), gate_quote(line)) if m else ("", "")
    return gates


def step_gate(step, gates):
    """(verdict, detail) for one step. The verdict comes from the class matrix and from nothing else.

    `passes`     every row the step names carries `GATE: passes` - the step is a check, and it may run as one.
    `fails`      one of them carries `GATE: fails` - the row is known pattern work that any scanner finds first, so
                 the step is refused whatever it would prove. This is the state that saves a request.
    `unmeasured` the rows carry no GATE verdict yet - the step is a measurement: it exists to produce the verdict,
                 and it produces a row, not a finding.
    `process`    the lane costs no request (dupe-check, write-up), so the gate does not apply.

    Unmeasured is not a refusal and not a pass. A rule that refused it would empty a plan of exactly the steps that do
    the work that creates the verdicts, which is backwards: the gate exists to stop duplicate effort, not research.
    """
    lane = (step.get("lane") or "").strip()
    if lane in PROCESS_LANES:
        return "process", "lane `%s` costs no request, so the gate does not apply" % lane
    rows = step.get("rows") or []
    if isinstance(rows, str):
        rows = [r.strip() for r in rows.split(",") if r.strip()]
    if not rows:
        return "unmeasured", "it names no matrix row, so nothing says which row its measurement lands in"
    failed, unmeasured = [], []
    for rid in rows:
        if rid not in gates:
            unmeasured.append("%s is not a row in CLASS-MATRIX.md, so there is no verdict to read" % rid)
            continue
        verdict, line = gates[rid]
        if verdict == "fails":
            failed.append((rid, line))
        elif verdict == "":
            unmeasured.append("%s carries no GATE line yet" % rid)
    if failed:
        rid, line = failed[0]
        return "fails", "%s - %s" % (rid, line or "GATE: fails")
    if unmeasured:
        return "unmeasured", "; ".join(unmeasured)
    return "passes", "; ".join("%s: %s" % (r, gates[r][1]) for r in rows)


def gate_counts(prof, root):
    """(checks, measurements, refused) under R6, for the CLI summary. Same function the emitter uses, so the two
    cannot disagree."""
    if not prof.get("gate_required"):
        return None
    gates = matrix_gates(root, prof["slug"])
    checks = measurements = refused = 0
    for s in prof.get("steps") or []:
        verdict, _ = step_gate(s, gates)
        if verdict == "passes":
            checks += 1
        elif verdict == "unmeasured":
            measurements += 1
        elif verdict == "fails":
            refused += 1
    return checks, measurements, refused


def emit_plan(prof, root):
    name = prof.get("name") or prof["slug"]
    steps = prof.get("steps") or []
    sections = method_sections(root, prof["method_file"]) if prof.get("method_file") else None
    for s in steps:
        if sections is not None:
            s["_method_file"] = prof["method_file"]
        check_step(s, "PLAN", sections)
    gate_required = bool(prof.get("gate_required"))
    gates = matrix_gates(root, prof["slug"]) if gate_required else {}
    kept, refused = [], []
    checks = measurements = 0
    for s in steps:
        verdict, detail = step_gate(s, gates) if gate_required else ("not required", "the profile does not set gate_required")
        if verdict == "fails":
            refused.append((s, verdict, detail))
            continue
        kept.append((s, verdict, detail))
        if verdict == "passes":
            checks += 1
        elif verdict == "unmeasured":
            measurements += 1
    units, model_text = ({}, "")
    if prof.get("model_required"):
        mrel = prof.get("model_file") or os.path.join("programmes", prof["slug"], "TARGET-MODEL.md")
        # the model as it will be written from this same profile: the plan and the model are one artefact, and a plan
        # checked against a stale copy of its own model is how a model drifts behind the work it describes
        body = emit_model(prof, root)
        model_text = body if isinstance(body, str) else "\n".join(body)
        for m in re.finditer(r"^### (N\d+) - (.*)$", model_text, re.M):
            units[m.group(1)] = m.group(2).strip()
        for m in re.finditer(r"^\| (E\d+) \|", model_text, re.M):
            units[m.group(1)] = "edge %s" % m.group(1)
        if not units:
            raise Refusal("R9: the model this profile emits carries no node and no edge, so a step cannot name a part of "
                          "the target it depends on")
        stale = model_stale_refusal(root, prof["slug"], mrel)
        if stale:
            raise Refusal(stale)
        for st in [x for x, _, _ in kept]:  # a step the gate refuses never runs, so it owes the model nothing
            if st.get("runs") is False:
                continue
            mu = (st.get("model") or "").strip()
            if not mu:
                raise Refusal("R9: PLAN: step %r names no `model:` unit - a step that cannot say which part of the target "
                              "it depends on is work on something nobody has modelled" % st.get("title", "?"))
            if mu.lower().startswith("none"):
                if st.get("rows"):
                    raise Refusal("R9: PLAN: step %r works row %s and names no model node - a row step whose part of the "
                                  "target the model does not describe is refused, because it is work on something nobody "
                                  "has modelled. Extend the model first, then the step runs" % (
                                      st.get("title", "?"), st["rows"][0]))
                if not (st.get("model_gap") or "").strip():
                    raise Refusal("R9: PLAN: step %r says the model does not cover it and gives no `model_gap`" % st.get("title", "?"))
            elif mu.split(" - ")[0].strip() not in units:
                raise Refusal("R9: PLAN: step %r depends on `%s`, which the target model does not carry (it carries %s)" % (
                    st.get("title", "?"), mu.split(" - ")[0].strip(), ", ".join(sorted(units))))
            # a mailbox names an identity, not a host the step asks the target to answer on: strip addresses first
            if re.search(r"\bPATCH\b", st.get("where", "")) and mu.startswith("N1"):
                raise Refusal("R9: PLAN: step %r names a PATCH on MyLOCALINA, and the client sends no PATCH: 82 verb-and-path "
                              "pairs in the construction code carry GET, POST, PUT and DELETE only. A row that names a PATCH is "
                              "describing a verb this application never sends" % st.get("title", "?"))
            where_text = re.sub(r"[\w.+-]+@[\w.-]+", " ", st.get("where", ""))
            for h in set(re.findall(r"\b((?:[a-z0-9-]+\.)+(?:ch|shop|com|cloud|io|dev|local))\b", where_text)):
                if h not in model_text:
                    raise Refusal("R9: PLAN: step %r requests %s and the target model does not name that host - the model is "
                                  "incomplete for this step, and the step does not run until it is" % (st.get("title", "?"), h))
    order = run_order(root, prof["method_file"]) if prof.get("method_file") else {}
    for i, (st, _, _) in enumerate(kept):
        rid = (st.get("rows") or [None])[0]
        st["_s2"] = order.get(rid) if rid else None
    for i, (st, _, _) in enumerate(kept):
        mine = st.get("_s2")
        if mine is None:
            continue
        later = [o.get("_s2") for o2, _, _ in kept[i + 1:] for o in [o2] if o.get("_s2") is not None]
        if any(l < mine for l in later) and not (st.get("deviation") or "").strip():
            raise Refusal("R8: PLAN: step %r sits before a step the method's run order puts earlier (\u00a72 item %d against %d) "
                          "and carries no `deviation:` line - a plan may depart from the method's order, but it says why, and a "
                          "step that departs silently makes the run order per-target folklore" % (
                              st.get("title", "?"), mine, min(l for l in later if l < mine)))
    out = ["# %s - the plan\n" % name]
    out.append("**This file is the single source for what happens on this target.** A request that is not a step here does")
    out.append("not run. `TARGET-MODEL.md` beside it is the map; the attempt files are the rows. Generated by")
    out.append("`scripts/target-methodology.py` from the profile, and a step it cannot emit with its `kill:` and its")
    out.append("`outcomes:` is a step this generator refuses rather than writes.\n")
    if prof.get("authority"):
        out.append("**Authority files, by repo path.** This plan does not restate them; it sends you to them.\n")
        for a in prof["authority"]:
            out.append("- `%s` - %s" % (a.get("path", "?"), a.get("what", "")))
        out.append("")
    if prof.get("method_file"):
        out.append("**The method a step names.** Every step carries `method:`, and the section id it names must exist in "
                   "`%s`; the generator refuses a step whose section is not there, and refuses a step that says the method has "
                   "no section for it without saying why. %s\n" % (
                       prof["method_file"], (prof.get("method_note") or "").strip()))
    out.append("**Work type:** %s (%s)\n" % (prof.get("type", "UNMEASURED"), prof.get("type_source", "no source named")))
    kinds = [resolve_ground_kind(s)[0] for s, _, _ in kept]
    unstated = kinds.count(GROUND_UNSTATED)
    static = kinds.count("static reading")
    if unstated:
        out.append("**Runnable:** no - %d of %d step(s) carry no `ground_kind`; a plan is not runnable while a step rests "
                   "on nothing.\n" % (unstated, len(kept)))
    elif static:
        out.append("**Runnable:** yes, with %d of %d step(s) on a static reading - nothing on those has been seen by "
                   "anybody.\n" % (static, len(kept)))
    else:
        out.append("**Runnable:** yes - %d of %d step(s) name a ground kind, and none of them is a static reading.\n"
                   % (len(kept), len(kept)))
    if gate_required:
        out.append("**Gate:** %d check(s), %d measurement(s), %d refused. Every count is read from `CLASS-MATRIX.md` and "
                   "from nothing else: a **check** is a step whose rows all carry `GATE: passes`; a **measurement** is a "
                   "step whose rows carry no verdict yet, and it produces a verdict rather than a finding; a **refusal** "
                   "is a step whose rows carry `GATE: fails` - known pattern work, duplicate risk, listed in section 3b "
                   "with the matrix line that refused it.\n" % (checks, measurements, len(refused)))
    ran = sum(1 for st, _, _ in kept if st.get("runs") is not False)
    closed_n = len(kept) - ran
    if closed_n:
        out.append("**Steps that run:** %d of %d kept step(s). %d are closed rows, listed in section 3 for the record and "
                   "marked **CLOSED - DOES NOT RUN**: a step whose deciding request would spend a request on a row the matrix "
                   "already closed, with no open arm in the row's own cell, is filler and is not a request.\n" % (ran, len(kept), closed_n))
    else:
        out.append("**Steps that run:** all %d kept step(s).\n" % ran)
    if prof.get("header_note"):
        out.append(prof["header_note"].strip() + "\n")
    out.append("## 1. The one control, and what it decides\n")
    out.append(prof.get("control") or "**UNMEASURED** - the profile names no control, so the steps below are unordered.")
    out.append("")
    out.append("## 2. The chain register\n")
    chains = prof.get("chains") or []
    if chains:
        for c in chains:
            out.append("- **%s - %s.** %s *Status: %s.* Missing link: %s. Steps: %s" % (
                c.get("id", "?"), c.get("what", "?"), c.get("links", ""), c.get("status", "hypothesis"),
                c.get("missing", "?"), c.get("steps", "-")))
    else:
        out.append("- No chain is recorded, and a chain is not written into a report until every link is established.")
    out.append("")
    out.append("## 3. The ordered steps\n")
    out.append("One block per step. `kill:` is the condition that stops the step, written before it runs; `outcomes:` are the")
    out.append("results it can produce, named before it runs. A step without both is refused by the generator and by `--check`.")
    out.append("`ground_kind:` says what kind of evidence the ground is, in a closed vocabulary - response, record,")
    out.append("published case, static reading - and a step whose ground is a mix is recorded at the weakest kind it names.")
    out.append("A step that does not say is printed `unstated` and counted as nothing by `--check`, which prints per plan how")
    out.append("many of its steps rest on a static reading.\n")
    for s, verdict, detail in kept:
        outs = check_step(s, "PLAN")
        out.append("- [ ] **Step %s - %s.** `lane:` %s | `out:` %s" % (s.get("n", "?"), s.get("title", "?"),
                                                                     s.get("lane", "-"), s.get("out", "-")))
        kind, kinds = resolve_ground_kind(s)
        out.append("  `draws:` %s | `started:` %s | `ground:` %s" % (s.get("draws", "-"), s.get("started", "-"), s.get("ground", "-")))
        if len(kinds) > 1:
            out.append("  `ground_kind:` %s (weakest of: %s)" % (kind, ", ".join(kinds)))
        else:
            out.append("  `ground_kind:` %s" % kind)
        mu = (s.get("model") or "").strip()
        if mu.lower().startswith("none"):
            mline = "none - %s" % (s.get("model_gap") or "no gap given")
        elif units:
            mline = "%s - %s" % (mu.split(" - ")[0].strip(), units.get(mu.split(" - ")[0].strip(), "UNRESOLVED"))
        else:
            mline = mu or "UNSTATED"
        out.append("  `class:` %s | `model:` %s | `identity:` %s | `where:` %s" % (
            s.get("class", "-"), mline, s.get("identity") or "UNSTATED", s.get("where", "-")))
        if gate_required:
            rows = s.get("rows") or []
            rows = ", ".join(rows) if isinstance(rows, (list, tuple)) else str(rows)
            out.append("  `gate:` %s - %s | `rows:` %s" % (verdict, detail, rows or "-"))
            if verdict == "unmeasured":
                out.append("  **MEASUREMENT STEP.** It produces a `GATE:` verdict on %s, not a finding. A measurement step "
                           "that has produced no verdict by the end of its run is not a submittable anything." % (rows or "no named row"))
        mv = (s.get("method") or "").strip()
        if mv.lower().startswith("none"):
            out.append("  `method:` none - %s" % s["method_gap"].strip())
        else:
            s2 = s.get("_s2")
            out.append("  `method:` %s - %s | `\u00a72 item:` %s" % (
                mv, (sections or {}).get(mv, "UNRESOLVED"), s2 if s2 is not None else "not listed in the run order"))
        if (s.get("deviation") or "").strip():
            out.append("  **DEVIATION FROM \u00a72:** %s" % s["deviation"].strip())
        out.append("  `kill:` %s" % s["kill"].strip())
        out.append("  `outcomes:` " + "; ".join(outs))
        if s.get("arm"):
            out.append("  **OPEN ARM - the only thing this step may run:** %s" % s["arm"])
        if s.get("runs") is False:
            out.append("  **CLOSED - DOES NOT RUN:** %s" % (s.get("closed_reason") or "no open arm in the row's own cell"))
        if s.get("note"):
            out.append("  **NOTE:** %s" % s["note"])
        if s.get("blocked"):
            out.append("  **BLOCKED AS WRITTEN:** %s" % s["blocked"])
        out.append("")
    if not kept:
        out.append("**No step exists yet.** The profile carries no step with its kill and its outcomes, and this generator")
        out.append("does not invent one: a plan is what the profile can support, not what a template can fill.")
    out.append("## 3b. Refused by the gate, and what each would have cost\n")
    if not gate_required:
        out.append("Not applicable: this profile does not set `gate_required`, so no step was tested against the matrix.\n")
    elif refused:
        out.append("Each step below names a row whose `GATE:` line says `fails`: known pattern work, runnable unchanged")
        out.append("against another site, which on a mature programme comes back duplicate. The verdict is the matrix's, not")
        out.append("this generator's. The cost line is what the step would have spent and what it was going to establish, so")
        out.append("that a reader can disagree with a specific row rather than with the cut as a whole. A step aimed at an")
        out.append("unmeasured row is **not** here: it is a measurement and it stays in the plan, marked as one.\n")
        for s, verdict, detail in refused:
            outs = [o for o in (s.get("outcomes") or []) if str(o).strip()]
            out.append("- **Step %s - %s** - **REFUSED** (%s)." % (
                s.get("n", "?"), s.get("title", "?"), "gate fails" if verdict == "fails" else "no gate line to read"))
            rows = s.get("rows") or []
            rows = ", ".join(rows) if isinstance(rows, (list, tuple)) else str(rows)
            out.append("  `lane:` %s | `rows:` %s" % (s.get("lane", "-"), rows or "-"))
            out.append("  `request:` %s | `identity:` %s" % (s.get("where", "-"), s.get("identity") or "UNSTATED"))
            out.append("  `method:` %s" % ((s.get("method") or "none - no section named").strip()))
            out.append("  `would have proved:` %s" % (outs[0] if outs else "no outcome named"))
            out.append("  `gate:` %s" % detail)
            out.append("")
    else:
        out.append("No step was refused: no step that costs a request names a row whose `GATE:` line fails.\n")
    out.append("## 4. What shares what\n")
    out.append(prof.get("shares") or "- Nothing recorded: no fixture is shared, and each step builds its own.")
    out.append("")
    out.append("## 5. Appending to this file\n")
    out.append("A step is added by adding it to the profile with its `kill` and at least two `outcomes`, then regenerating.")
    out.append("A step is never renumbered. A closed step gains a `**Verdict.**` line; a step whose evidence cannot be")
    out.append("produced is marked `unmeasured` with the reason, which is a different statement from a negative.")
    nums = re.findall(r"^\s*- (?:\[ \] )?\*\*Step (\d+) - ", "\n".join(out), re.M)
    dup = sorted({n for n in nums if nums.count(n) > 1}, key=int)
    if dup:
        raise Refusal("R14: PLAN: step number(s) %s appear more than once - a plan three lanes cite by number cannot "
                      "carry two steps with the same number" % ", ".join(dup))
    return "\n".join(out) + "\n"


def emit_class_fit(prof, root):
    name = prof.get("name") or prof["slug"]
    rows = prof.get("class_fit") or []
    step_ids = {str(s.get("n")) for s in (prof.get("steps") or [])}
    out = ["# %s - class fit\n" % name]
    out.append("**What this file is.** One row per class in the library, asked against this target: does this target carry")
    out.append("that surface, does the programme's scope allow it, and what the class is expected to pay. Generated by")
    out.append("`scripts/target-methodology.py` from the profile; a class the profile does not answer is `unmeasured`, which")
    out.append("is not the same statement as `no surface`.\n")
    pb = prof.get("paying_boundary") or {}
    unk = "**UNKNOWN** - the profile carries nothing for this, and nothing is inferred here"
    out.append("## 1. The boundary this programme pays at\n")
    out.append("A class can carry a surface and still not pay. The rows in section 2 answer whether the programme's scope")
    out.append("allows a class; this section answers the question the table cannot ask, and the one that stopped two lanes on")
    out.append("2026-12-10 after a day each: which boundary the programme pays across, whether the far side of it can be")
    out.append("reached at all, and what a second one costs. A row that says `crosses` is only worth a day if this section")
    out.append("answers all three.\n")
    out.append("| Question | Answer |")
    out.append("| --- | --- |")
    out.append("| The boundary this programme pays at | %s |" % (pb.get("unit") or unk))
    out.append("| Can the far side be reached by someone who is not a business | %s |"
               % (pb.get("far_side_reachable") or unk))
    out.append("| What a second one costs | %s |" % (pb.get("second_costs") or unk))
    out.append("")
    out.append("Source: %s" % (pb.get("source") or unk))
    out.append("")
    out.append("## 2. The rows\n")
    out.append("| Class | Surface on this target | Scope allows | Boundary | Expected pay | Verdict |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for r in rows:
        verdict = (r.get("verdict") or "unmeasured").strip()
        low = verdict.lower()
        if low.startswith("run"):
            named = re.findall(r"step\s+(\d+)", verdict, re.I)
            missing = [n for n in named if n not in step_ids]
            if missing:
                raise Refusal("CLASS-FIT: class %r is marked run on step(s) %s, and the plan has no such step" % (r.get("class", "?"), ", ".join(missing)))
        elif not low.startswith(("excluded", "no surface", "unmeasured", "unreachable")):
            raise Refusal("CLASS-FIT: class %r has verdict %r - a verdict is run, excluded, no surface or unmeasured" % (r.get("class", "?"), verdict))
        boundary = (r.get("boundary") or "unmeasured").strip()
        if boundary.lower().startswith("crosses") and not (pb.get("unit") or "").strip():
            raise Refusal("CLASS-FIT: class %r crosses a boundary and the profile names no boundary this programme "
                          "pays at - a crossing with no far side named is the question, not the answer"
                          % r.get("class", "?"))
        out.append("| %s | %s | %s | %s | %s | **%s** |" % (r.get("class", "?"), r.get("surface", "UNMEASURED"),
                                                           r.get("scope", "UNMEASURED"), boundary,
                                                           r.get("pay", "not in the register"), verdict))
    if not rows:
        out.append("| **UNMEASURED** | the profile answers no class | - | - | **unmeasured** |")
    out.append("")
    out.append("## 3. Excluded, and where the exclusion comes from\n")
    ex = [r for r in rows if (r.get("verdict") or "").lower().startswith("excluded")]
    if ex:
        out.append("| Surface | Why it is excluded | Source |")
        out.append("| --- | --- | --- |")
        for r in ex:
            out.append("| %s | %s | %s |" % (r.get("class", "?"), r.get("why", "?"), r.get("source", "UNMEASURED")))
    else:
        out.append("- none recorded.")
    out.append("")
    out.append("## 4. What this file does not do\n")
    out.append("- It does not price a class for this programme. The pay column is the library's external market column and")
    out.append("  never evidence that this programme pays for that class.")
    out.append("- It does not add a step. A verdict of **run** names a step in `PLAN.md`, and a class with no step says so.")
    out.append("- It does not reopen an exclusion. An exclusion is lifted by the programme's own words.")
    out.append("- It does not answer section 1. Those three answers are the profile's, quoted; where the profile is")
    out.append("  silent this file says UNKNOWN and does not infer a boundary from a class or a programme's reputation.")
    return "\n".join(out) + "\n"


def emit_attempt(prof, step):
    outs = check_step(step, "attempts")
    title = "%s - step %s: %s" % (prof.get("name") or prof["slug"], step.get("n", "?"), step.get("title", "?"))
    out = ["# %s\n" % title]
    out.append("**Outcomes written before the request.** Generated by `scripts/target-methodology.py`; the outcomes below are")
    out.append("the step's own, copied from the profile, and the result section stays empty until the step has run.\n")
    out.append("| # | Outcome named before the request |")
    out.append("| --- | --- |")
    for i, o in enumerate(outs, 1):
        out.append("| O%d | %s |" % (i, o))
    out.append("")
    out.append("**Kill:** %s\n" % step["kill"].strip())
    out.append("**Where:** %s\n" % step.get("where", "UNMEASURED"))
    out.append("## Result\n")
    out.append("Not run. A result is written here after the requests, and it names one of the outcomes above or says")
    out.append("`unmeasured` with the reason.")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ the two refusals, over an existing tree

ALLOW = os.path.join("scripts", "target_methodology_allow.txt")


def read_allow(root):
    """path -> reason, from `path  reason...` lines. The debt is printed on every run, never silently excused."""
    path = os.path.join(root, ALLOW)
    if not os.path.isfile(path):
        return {}
    out = {}
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        bits = line.split(None, 1)
        out[bits[0]] = bits[1] if len(bits) > 1 else "(no reason given - a debt line with no reason is a hole)"
    return out


def check_tree(root):
    """Every problem R1 and R2 find, split into the debt a person has named and the rest."""
    problems = []
    for path in sorted(glob_md(os.path.join(root, "programmes"))):
        rel = os.path.relpath(path, root)
        # `programmes/_archive/` is the record of what was written before a programme was put down, not a plan a
        # lane runs today. R1 and R2 judge the plan a lane works from; a kill line cannot be retro-fitted into an
        # archived plan without falsifying the record, and on 2026-12-15 26 of this gate's 27 open problems were
        # one archived plan's thirteen steps. Judged here, the archive keeps this gate red forever over a document
        # nothing acts on, which is the red-everyone-learns-to-ignore shape this estate is trying to end.
        if os.sep + "_archive" + os.sep in path:
            continue
        base = os.path.basename(path)
        if base == "PLAN.md":
            problems.extend(check_plan_file(path, rel))
        if os.sep + "findings" + os.sep in path or os.sep + "attempts" + os.sep in path:
            problems.extend(check_finding_file(path, rel))
    allow = read_allow(root)
    debt, open_problems, seen = [], [], set()
    for p in problems:
        rel = p.split(":", 1)[0]
        seen.add(rel)
        if rel in allow:
            debt.append((rel, allow[rel]))
        else:
            open_problems.append(p)
    counts = {}
    for rel, why in debt:
        counts[rel] = counts.get(rel, 0) + 1
    debt = [(rel, why, counts[rel]) for rel, why in dict(debt).items()]
    stale = [rel for rel in allow if rel not in seen]
    return open_problems, debt, stale


def glob_md(top):
    for dirpath, _dirnames, filenames in os.walk(top):
        for fn in filenames:
            if fn.endswith(".md"):
                yield os.path.join(dirpath, fn)


def blocks(text):
    """A step block: its checkbox line and the lines indented under it."""
    out, cur = [], None
    for line in text.split("\n"):
        if STEP_RE.match(line):
            if cur:
                out.append(cur)
            cur = [line]
        elif cur is not None and (line.startswith("  ") or not line.strip()):
            cur.append(line)
        elif cur is not None:
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def check_plan_file(path, rel):
    problems = []
    text = read(path)
    claims_runnable = re.search(r"\*\*Runnable:\*\*\s*yes", text) is not None
    claims_method = "**The method a step names.**" in text  # R7 applies to a plan that opted in, not to a plan older than the rule
    for blk in blocks(text):
        head = blk[0]
        m = STEP_RE.match(head)
        body = "\n".join(blk)
        num = m.group(1) if m else "?"
        if not re.search(r"`kill:`\s*\S", body):
            problems.append("%s: step %s carries no `kill:` line - R1" % (rel, num))
        if not re.search(r"`outcomes:`\s*\S", body):
            problems.append("%s: step %s carries no `outcomes:` line - R1" % (rel, num))
        if claims_method and not re.search(r"`method:`\s*\S", body):
            problems.append("%s: step %s names no `method:` section - R7: a step that cannot say which section of the method "
                            "it comes from is new work or filler, and it is recorded rather than guessed" % (rel, num))
        elif claims_method and re.search(r"`method:`\s*none\s*$", body, re.M):
            problems.append("%s: step %s says the method has no section for it and gives no `method_gap` - R7" % (rel, num))
        if claims_runnable:
            if not re.search(r"`ground_kind:`\s*\S", body):
                problems.append("%s: step %s carries no `ground_kind:` line while the header claims Runnable: yes - R3"
                                % (rel, num))
            elif re.search(r"`ground_kind:`\s*unstated", body):
                problems.append("%s: step %s is unstated while the header claims Runnable: yes - R3" % (rel, num))
    return problems


def evidence_counts(path):
    """(steps, {kind: count}) for one PLAN.md, read off the emitted `ground_kind:` lines."""
    total, counts = 0, {}
    for blk in blocks(read(path)):
        total += 1
        m = re.search(r"`ground_kind:`\s*(.*)$", "\n".join(blk), re.M)
        val = (m.group(1) if m else "").strip().lower()
        kind = GROUND_UNSTATED
        for k in GROUND_KINDS:
            if val.startswith(k):
                kind = k
                break
        counts[kind] = counts.get(kind, 0) + 1
    return total, counts


def evidence_report(root):
    """The plans with no Runnable claim first, then one line per plan, then a total.

    A plan that carries no `Runnable:` line is not a failure - a gate that red-lines the whole tree on its first day is a
    gate people route around - but it is never invisible: the count and the names come first, so a stale plan is on screen
    at the moment somebody runs the gate and nobody has to remember that `unknown` is allowed.
    """
    lines, tot, agg, plans, unknown = [], 0, {}, 0, []
    for path in sorted(glob_md(os.path.join(root, "programmes"))):
        if os.path.basename(path) != "PLAN.md":
            continue
        total, counts = evidence_counts(path)
        if not total:
            continue
        plans += 1
        tot += total
        for k, v in counts.items():
            agg[k] = agg.get(k, 0) + v
        hdr = read(path)
        rel = os.path.relpath(path, root)
        if re.search(r"\*\*Runnable:\*\*\s*yes", hdr):
            state = "yes"
        elif re.search(r"\*\*Runnable:\*\*\s*no", hdr):
            state = "no"
        else:
            state = "unknown"
            unknown.append(rel)
        gaps = len(re.findall(r"`method:`\s*none\s*-", read(path)))
        lines.append("evidence %s: runnable %s; %d of %d step(s) rest on a static reading; %d carry no ground_kind; "
                     "%d name no method section "
                     "(response %d, record %d, published case %d, static reading %d)" % (
                         rel, state, counts.get("static reading", 0), total,
                         counts.get(GROUND_UNSTATED, 0), gaps,
                         counts.get("response", 0), counts.get("record", 0),
                         counts.get("published case", 0), counts.get("static reading", 0)))
    head = []
    if unknown:
        head.append("runnable: %d of %d plan(s) carry no Runnable claim - %s" % (len(unknown), plans, ", ".join(unknown)))
    else:
        head.append("runnable: every plan in the tree carries a Runnable claim (%d plan(s))" % plans)
    if plans > 1:
        lines.append("evidence total: %d of %d step(s) rest on a static reading; %d carry no ground_kind" % (
            agg.get("static reading", 0), tot, agg.get(GROUND_UNSTATED, 0)))
    return head + lines


def check_finding_file(path, rel):
    problems = []
    text = read(path)
    if "finding:" not in text:
        return problems
    for m in re.finditer(r"^finding:\s*(.*)$", text, re.M):
        stmt = m.group(1).strip()
        after = text[m.end():m.end() + 600]
        rm = re.search(r"^response:\s*(.*)$", after, re.M)
        if not stmt:
            problems.append("%s: a `finding:` line with no statement - R2" % rel)
        elif not rm or not rm.group(1).strip():
            problems.append("%s: finding %r has no `response:` line - R2" % (rel, stmt[:60]))
    return problems


# ------------------------------------------------------------------ modes

def lost_lines(old, body):
    """The non-blank lines in `old` that `body` does not carry, in the order the old file has them."""
    kept = set(body.splitlines())
    return [ln for ln in old.splitlines() if ln.strip() and ln not in kept]


def board_rewrite(old_board, block, slug):
    """(new board text or None, a note) - replace only the block this generator wrote.

    A block header names its writer. On 2026-12-12 this generator matched any `<!-- generated from ... -->` block in
    swisscom's BOARD.md and would have replaced the one `scripts/gen-swisscom-board.py` owns - 119 lines of the board's
    own rows - and R5 refused the write, which is the only reason it did not happen. A generated block that swallows
    another writer's rows is the same defect as a parser that swallows a bullet: the boundary is the marker, and a
    marker naming a different writer is a boundary, not an invitation.
    """
    mine = "generated from programmes/%s/CLASS-MATRIX.md" % slug
    m = re.search(r"<!-- generated from .*?<!-- /generated -->", old_board, re.S)
    if not m:
        return old_board.rstrip("\n") + "\n\n" + block + "\n", ""
    header = old_board[m.start():].splitlines()[0]
    # The header names its writer. A header naming another script is another writer's block, even when the text also
    # mentions CLASS-MATRIX - swisscom's board is generated from CLASS-MATRIX.md and board-state.json by
    # scripts/gen-swisscom-board.py, and matching on the CLASS-MATRIX phrase alone took that block for this one.
    foreign = [n for n in re.findall(r"scripts/([A-Za-z0-9_.-]+\.py)", header) if n != "target-methodology.py"]
    if foreign:
        return None, ("left alone - its generated block belongs to another writer (%s): %s"
                      % (", ".join(sorted(set(foreign))), header[:110]))
    if mine not in header:
        return None, ("left alone - its generated block does not name this programme's CLASS-MATRIX: %s" % header[:120])
    return old_board[:m.start()] + block + old_board[m.end():], ""


def write_files(root, slug, attempts=False, profile=None, only=None, force=False):
    prof = load_profile(root, slug, profile)
    outdir = os.path.join(root, OUT % slug)
    files = {
        "SCOPE.md": emit_scope(prof),
        "scope.json": emit_scope_json(prof),
        "TARGET-MODEL.md": emit_model(prof, root),
        "PLAN.md": emit_plan(prof, root),
        "CLASS-FIT.md": emit_class_fit(prof, root),
    }
    if only:
        if only not in files:
            raise Refusal("--only %r is not a file this generator emits: %s" % (only, ", ".join(sorted(files))))
        files = {only: files[only]}
    pending = [(os.path.join(outdir, fn), body) for fn, body in files.items()]
    # the board's row table is generated too: one generator, so a lane cannot append or drop a row by hand
    bpath = os.path.join(outdir, "BOARD.md")
    if os.path.exists(bpath):
        block = emit_board_rows(prof, root)
        new_board, note = board_rewrite(read(bpath), block, prof["slug"])
        if note:
            print("board: " + note)
        if new_board is not None:
            pending.append((bpath, new_board))
    if attempts and not only:
        adir = os.path.join(outdir, "attempts")
        for s in prof.get("steps") or []:
            slugbit = re.sub(r"[^a-z0-9]+", "-", (s.get("title") or "step").lower()).strip("-")[:48]
            p = os.path.join(adir, "%s-%s.md" % (prof.get("decided_on", "undated"), slugbit))
            pending.append((p, emit_attempt(prof, s)))
    # R5: a bare --write cannot delete a line the profile does not reproduce. Every file is read before any is
    # written, so a refusal leaves the tree exactly as it found it. Deliberately coarse: a line that changes wording
    # counts as lost, because telling stale generator output from a hand edit needs provenance this tree does not
    # carry. One --force per generator or profile change is the price, and it is cheaper than the silent deletion
    # this guard exists to prevent. Do not widen it without the owner's decision.
    losses = []
    for p, body in pending:
        if not os.path.exists(p):
            continue
        old = read(p)
        if old == body:
            continue
        gone = lost_lines(old, body)
        if gone:
            losses.append((os.path.relpath(p, root), gone))
    if losses and not force:
        raise Refusal(
            "R5: --write would delete %d line(s) that the profile does not reproduce, from %s. Nothing was written. "
            "First of each - %s. Read those, then re-run with --force if they are stale generator output rather than a "
            "lane's own writing; if they are hand-written, carry what they say in the profile first (an entry table "
            "belongs in lists[].rows, which this generator emits back verbatim)."
            % (sum(len(g) for _, g in losses),
               ", ".join("%s (%d line(s))" % (rel, len(g)) for rel, g in losses),
               "; ".join("%s: %s" % (rel, g[0].strip()[:90]) for rel, g in losses)))
    counts = gate_counts(prof, root)
    if counts and "PLAN.md" in files:
        print("gate: %d check(s), %d measurement(s), %d refused by CLASS-MATRIX.md" % counts)
    os.makedirs(outdir, exist_ok=True)
    written = []
    for p, body in pending:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(body)
        written.append(p)
    # The board has one writer: scripts/gen-swisscom-board.py, which reads each row's state off the matrix, refuses a
    # board-state.json that disagrees with it, and emits the `<!-- generated -->` block R12 reads. It is invoked here, on every regeneration, so the board cannot be stale
    # relative to the matrix. The failure this closes is not a wrong board: the board generator emitted no markers at
    # all and nothing ran it often enough for anyone to notice, so R12 could not pass on its own output for a night.
    if slug == "swisscom":
        board_gen = os.path.join(root, "scripts", "gen-swisscom-board.py")
        if os.path.exists(board_gen):
            subprocess.run([sys.executable, board_gen, "--repo", root, "--write"],
                           capture_output=True, check=False)
    return written


def diff_mode(root, slug, hand_dir, profile=None):
    tmp = tempfile.mkdtemp(prefix="methodology-")
    try:
        prof = load_profile(root, slug, profile)
        os.makedirs(os.path.join(tmp, "programmes", slug), exist_ok=True)
        files = {
            "SCOPE.md": emit_scope(prof),
            "scope.json": emit_scope_json(prof),
            "TARGET-MODEL.md": emit_model(prof, root),
            "PLAN.md": emit_plan(prof, root),
            "CLASS-FIT.md": emit_class_fit(prof, root),
        }
        report = []
        for fn, body in files.items():
            gen = os.path.join(tmp, fn)
            with open(gen, "w", encoding="utf-8") as fh:
                fh.write(body)
            hand = os.path.join(hand_dir, fn)
            if not os.path.isfile(hand):
                report.append("== %s: the hand output has no such file; the generator emits %d lines" % (fn, body.count("\n")))
                continue
            hb = read(hand)
            gs = set(re.findall(r"^#{2,3} .*$", body, re.M))
            hs = set(re.findall(r"^#{2,3} .*$", hb, re.M))
            only_hand = [s for s in hs if s not in gs]
            only_gen = [s for s in gs if s not in hs]
            report.append("== %s: generated %d lines / hand %d lines" % (fn, body.count("\n"), hb.count("\n")))
            report.append("   sections only in the hand file (%d): %s" % (len(only_hand), "; ".join(sorted(only_hand)) or "-"))
            report.append("   sections only in the generated file (%d): %s" % (len(only_gen), "; ".join(sorted(only_gen)) or "-"))
            if fn == "PLAN.md":
                gk = len(re.findall(r"`kill:`", body)); hk = len(re.findall(r"`kill:`", hb))
                go = len(re.findall(r"`outcomes:`", body)); ho = len(re.findall(r"`outcomes:`", hb))
                report.append("   steps with `kill:`: generated %d / hand %d; steps with `outcomes:`: generated %d / hand %d" % (gk, hk, go, ho))
                report.append("   step blocks: generated %d / hand %d" % (len(re.findall(r"^- \[[ x]\]", body, re.M)), len(re.findall(r"^- \[[ x]\]", hb, re.M))))
        return "\n".join(report)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def prove(root):
    ok = True
    tmp = tempfile.mkdtemp(prefix="methodology-prove-")
    try:
        base = {
            "slug": "prove", "name": "Prove", "type": "W1", "type_source": "x", "decided_on": "2026-12-09",
            "scope_line": "one line",
            "steps": [{"n": 1, "title": "a step", "kill": "if the control answers 200, the node closes",
                       "outcomes": ["the control answers 200", "the control answers 403"]}],
        }
        # S1: the scope object carries the host lists when, and only when, the profile carries the entries
        p = dict(base); p["lists"] = [{"name": "in-scope entries", "url": "u", "date": "d", "entries": ["a.example", "*.b.example"]},
                                      {"name": "out-of-scope entries", "url": "u", "date": "d", "entries": ["c.example"]}]
        obj = json.loads(emit_scope_json(p))
        if obj.get("in_scope_hosts") != ["a.example", "*.b.example"] or obj.get("out_of_scope_hosts") != ["c.example"] \
                or obj.get("host_coverage") != "hosts":
            ok = False; print("PROVE FAILED: a profile carrying the entries did not emit the host lists")
        else:
            print("prove S1 (entries carried): the host lists are in the scope object")
        p = dict(base); p["lists"] = [{"name": "in-scope entries", "url": "u", "date": "d", "count": 133}]
        obj = json.loads(emit_scope_json(p))
        if "in_scope_hosts" in obj or "host_coverage" in obj:
            ok = False; print("PROVE FAILED: a profile carrying only a count emitted a host list")
        else:
            print("prove S1 (count only): no host list is invented from a count")
        # B1: the board block this generator replaces is the one it wrote, and only that one
        other = "<!-- generated from CLASS-MATRIX.md and board-state.json by scripts/gen-swisscom-board.py -->\n| a |\n<!-- /generated -->\n"
        txt, note = board_rewrite("# board\n\n" + other + "hand-written line\n", "<!-- mine -->\n", "swisscom")
        if txt is not None or "another writer" not in note:
            ok = False; print("PROVE FAILED: another writer's generated block was replaced")
        else:
            print("prove B1 (another writer's block): left alone -", note[:60])
        mine = "<!-- generated from programmes/swisscom/CLASS-MATRIX.md - do not edit by hand -->\n| old |\n<!-- /generated -->\n"
        txt, note = board_rewrite("# board\n\n" + mine + "hand-written line\n", "<!-- new -->\n", "swisscom")
        if txt is None or "hand-written line" not in txt or "old" in txt:
            ok = False; print("PROVE FAILED: this generator's own block was not replaced, or a hand-written line was lost")
        else:
            print("prove B1 (this generator's block): replaced, and the hand-written line after it survives")
        # R1 write side: a step with no kill
        p = dict(base); p["steps"] = [{"n": 1, "title": "no kill", "outcomes": ["a", "b"]}]
        try:
            emit_plan(p, tmp); ok = False; print("PROVE FAILED: a step with no kill was emitted")
        except Refusal as exc:
            print("prove R1 (no kill): refused -", exc)
        # R1 write side: one outcome
        p = dict(base); p["steps"] = [{"n": 1, "title": "one outcome", "kill": "k", "outcomes": ["only one"]}]
        try:
            emit_plan(p, tmp); ok = False; print("PROVE FAILED: a step with one outcome was emitted")
        except Refusal as exc:
            print("prove R1 (one outcome): refused -", exc)
        # R1 check side: a plan on disk with no kill
        d = os.path.join(tmp, "programmes", "x"); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "PLAN.md"), "w", encoding="utf-8") as fh:
            fh.write("- [ ] **Step 1 - a step.** `lane:` x | `out:` y\n  `outcomes:` a; b\n")
        probs = check_plan_file(os.path.join(d, "PLAN.md"), "programmes/x/PLAN.md")
        if not probs:
            ok = False; print("PROVE FAILED: a PLAN.md step with no kill passed --check")
        else:
            print("prove R1 (check): refused -", probs[0])
        # R9 freshness: an attempt newer than the model must refuse, and the refusal must name that attempt file
        rd = os.path.join(tmp, "r9"); os.makedirs(os.path.join(rd, "programmes", "prove", "attempts"), exist_ok=True)
        with open(os.path.join(rd, "programmes", "prove", "TARGET-MODEL.md"), "w", encoding="utf-8") as fh:
            fh.write("### N1 - a node\n")
        newer = os.path.join(rd, "programmes", "prove", "attempts", "2026-12-10-newer.md")
        with open(newer, "w", encoding="utf-8") as fh:
            fh.write("map_row: S1\n")
        later = os.path.getmtime(os.path.join(rd, "programmes", "prove", "TARGET-MODEL.md")) + 120
        os.utime(newer, (later, later))
        msg = model_stale_refusal(rd, "prove", os.path.join("programmes", "prove", "TARGET-MODEL.md"))
        if not msg:
            ok = False; print("PROVE FAILED: a model older than an attempt file did not refuse")
        elif "2026-12-10-newer.md" not in msg:
            ok = False; print("PROVE FAILED: the R9 refusal did not name the attempt file that made the model stale")
        else:
            print("prove R9 (stale model): refused, and the refusal names the attempt file")
        # R2 write side
        try:
            check_finding_fields({"statement": "s", "response": "", "map_row": "S1", "primitive": "C1"}, "finding")
            ok = False; print("PROVE FAILED: a finding with no response was written")
        except Refusal as exc:
            print("prove R2 (no response): refused -", exc)
        # R2 check side
        fd = os.path.join(tmp, "programmes", "x", "findings"); os.makedirs(fd, exist_ok=True)
        with open(os.path.join(fd, "2026-12-09-1.md"), "w", encoding="utf-8") as fh:
            fh.write("finding: the tenant boundary does not hold\nmap_row: S2\nprimitive: C52\n")
        probs = check_finding_file(os.path.join(fd, "2026-12-09-1.md"), "programmes/x/findings/2026-12-09-1.md")
        if not probs:
            ok = False; print("PROVE FAILED: a finding with no response passed --check")
        else:
            print("prove R2 (check): refused -", probs[0])
        # R3: a kind outside the vocabulary refuses on the write side
        p = dict(base); p["steps"] = [{"n": 1, "title": "bad kind", "kill": "k", "outcomes": ["a", "b"],
                                       "ground": "g", "ground_kind": "measured-ish"}]
        try:
            emit_plan(p, tmp); ok = False; print("PROVE FAILED: an unknown ground_kind was emitted")
        except Refusal as exc:
            print("prove R3 (bad kind): refused -", exc)
        # R3: a mixed ground is recorded at the weakest kind it names
        kind, kinds = resolve_ground_kind({"title": "mixed", "ground_kind": ["response", "static reading"]})
        if kind != "static reading":
            ok = False; print("PROVE FAILED: a mixed ground resolved to %r instead of the weakest kind" % kind)
        else:
            print("prove R3 (mix): recorded at the weakest kind - %s of %s" % (kind, ", ".join(kinds)))
        # R3: a step that does not say counts as nothing
        kind, _ = resolve_ground_kind({"title": "silent"})
        if kind != GROUND_UNSTATED:
            ok = False; print("PROVE FAILED: a step with no ground_kind resolved to %r" % kind)
        else:
            print("prove R3 (unstated): a step that does not say what its ground is counts as nothing")
        # R3 gate side: a header that claims runnable over a step with no ground_kind
        with open(os.path.join(d, "PLAN.md"), "w", encoding="utf-8") as fh:
            fh.write("**Runnable:** yes - every step names a kind\n\n- [ ] **Step 1 - a step.** `lane:` x\n  `kill:` k\n  `outcomes:` a; b\n")
        probs = check_plan_file(os.path.join(d, "PLAN.md"), "programmes/x/PLAN.md")
        if not probs:
            ok = False; print("PROVE FAILED: a plan claiming Runnable: yes over an unstated step passed --check")
        else:
            print("prove R3 (runnable gate): refused -", probs[0])
        # and the same plan with the kind named passes
        with open(os.path.join(d, "PLAN.md"), "w", encoding="utf-8") as fh:
            fh.write("**Runnable:** yes - every step names a kind\n\n- [ ] **Step 1 - a step.** `lane:` x\n  `kill:` k\n  `ground_kind:` record\n  `outcomes:` a; b\n")
        probs = check_plan_file(os.path.join(d, "PLAN.md"), "programmes/x/PLAN.md")
        if probs:
            ok = False; print("PROVE FAILED: a plan claiming Runnable: yes with a named kind was refused -", probs)
        else:
            print("prove R3 (runnable gate): a step that names its kind passes under Runnable: yes")
        # R4: a class that crosses a boundary with no boundary named in the profile
        p = dict(base)
        p["class_fit"] = [{"class": "Authorisation: object-level, function-level, tenant isolation",
                           "surface": "a portal", "scope": "yes", "boundary": "crosses: tenant",
                           "verdict": "run - step 1"}]
        try:
            emit_class_fit(p, tmp)
            ok = False
            print("PROVE FAILED: a class crossing a boundary with no boundary named was emitted")
        except Refusal as exc:
            print("prove R4 (no boundary named): refused -", exc)
        p2 = dict(p)
        p2["paying_boundary"] = {"unit": "tenant", "far_side_reachable": "no", "second_costs": "a business",
                                 "source": "the programme's own words"}
        try:
            body = emit_class_fit(p2, tmp)
            if "## 1. The boundary this programme pays at" not in body or "| tenant |" not in body:
                ok = False
                print("PROVE FAILED: the boundary section was not emitted")
            else:
                print("prove R4 (boundary named): emitted with the boundary section and the column")
        except Refusal as exc:
            ok = False
            print("PROVE FAILED: a class crossing a named boundary was refused -", exc)
        # R5: a bare --write cannot delete a line the profile does not reproduce
        r5 = os.path.join(tmp, "r5")
        r5prof = os.path.join(tmp, "r5-profile.json")
        with open(r5prof, "w", encoding="utf-8") as fh:
            json.dump(dict(base, lists=[{"name": "a list", "url": "u", "date": "2026-12-10", "count": 1}]), fh)
        write_files(r5, "prove", profile=r5prof, only="SCOPE.md")
        scope = os.path.join(r5, "programmes", "prove", "SCOPE.md")
        with open(scope, "a", encoding="utf-8") as fh:
            fh.write("\nA line a lane wrote by hand.\n")
        try:
            write_files(r5, "prove", profile=r5prof, only="SCOPE.md")
            ok = False; print("PROVE FAILED: a --write that would delete a hand-written line was allowed")
        except Refusal as exc:
            print("prove R5 (a line the profile does not reproduce): refused -", str(exc)[:150])
        if "A line a lane wrote by hand." not in read(scope):
            ok = False; print("PROVE FAILED: the refusal wrote the file anyway")
        write_files(r5, "prove", profile=r5prof, only="SCOPE.md", force=True)
        if "A line a lane wrote by hand." in read(scope):
            ok = False; print("PROVE FAILED: --force did not write")
        write_files(r5, "prove", profile=r5prof, only="SCOPE.md")
        print("prove R5 (--force, then a quiet second run): --force writes, and a run over its own output is not refused")

        # the clean case passes both
        with open(os.path.join(d, "PLAN.md"), "w", encoding="utf-8") as fh:
            fh.write("- [ ] **Step 1 - a step.** `lane:` x\n  `kill:` k\n  `outcomes:` a; b\n")
        with open(os.path.join(fd, "2026-12-09-1.md"), "w", encoding="utf-8") as fh:
            fh.write("finding: a boundary does not hold\nresponse: attempts/2026-12-09-x.md 200\nmap_row: S2\nprimitive: C52\n")
        probs = check_plan_file(os.path.join(d, "PLAN.md"), "programmes/x/PLAN.md") + \
            check_finding_file(os.path.join(fd, "2026-12-09-1.md"), "programmes/x/findings/2026-12-09-1.md")
        if probs:
            ok = False; print("PROVE FAILED: a clean tree was refused -", probs)
        else:
            print("prove clean: a plan step with kill+outcomes and a finding with its response both pass")
        # R11: a row closed on a refusal whose body is empty
        d = os.path.join(tmp, "programmes", "x")
        os.makedirs(d, exist_ok=True)
        hdr = ("| id | class | variant | from | deciding request | a hit | a negative, and the control | prerequisite | "
               "lane family | status | why this variant exists |\n")
        def matrix(neg):
            with open(os.path.join(d, "CLASS-MATRIX.md"), "w") as fh:
                fh.write(hdr)
                fh.write("| SW-M-AZ-99 | c | v | E1 | r | h | %s | none | client | negative | w |\n" % neg)
        matrix("the route answers 500 with 0 bytes, and the control the same")
        probs = empty_body_problems(tmp)
        if probs:
            print("prove R11 (empty body): refused -", probs[0][:150])
        else:
            ok = False; print("PROVE FAILED: a row was closed on an empty-bodied refusal")
        matrix("the route answers 500 with 0 bytes; the response carries `server: Google Frontend` and a `vary` trio")
        probs = empty_body_problems(tmp)
        if probs:
            ok = False; print("PROVE FAILED: a named error body was read as an empty one")
        else:
            print("prove R11 (headers recorded): passes - an empty-body refusal that names its response headers closes")
        # R17: a cited path that is not in the tree is refused
        rd17 = os.path.join(tmp, "programmes", "r17")
        os.makedirs(rd17, exist_ok=True)
        with open(os.path.join(rd17, "CLASS-MATRIX.md"), "w", encoding="utf-8") as fh:
            fh.write(hdr)
            fh.write("| SW-M-AZ-94 | c | v | E1 | r | h | n | none | client | negative | attempts/2026-12-10-not-here.md |\n")
        probs = citation_problems(tmp)
        if not probs or "2026-12-10-not-here.md" not in probs[0]:
            ok = False; print("PROVE FAILED: a citation to a file that is not in the tree passed - R17")
        else:
            print("prove R17 (a cited path that is not there): refused -", probs[0][:140])
        os.makedirs(os.path.join(rd17, "attempts"), exist_ok=True)
        open(os.path.join(rd17, "attempts", "2026-12-10-not-here.md"), "w", encoding="utf-8").write("x\n")
        probs = citation_problems(tmp)
        if probs:
            ok = False; print("PROVE FAILED: a citation that resolves was refused - R17", probs[0][:160])
        else:
            print("prove R17 (a cited path that resolves): passes")
        shutil.rmtree(rd17, ignore_errors=True)
        # R16: a formatted status cell is refused, a bare one is not
        rd16 = os.path.join(tmp, "programmes", "r16")
        os.makedirs(rd16, exist_ok=True)
        with open(os.path.join(rd16, "CLASS-MATRIX.md"), "w", encoding="utf-8") as fh:
            fh.write(hdr)
            fh.write("| SW-M-AZ-96 | c | v | E1 | r | h | n | none | client | `blocked` | w |\n")
        probs = status_word_problems(tmp)
        if not probs or "SW-M-AZ-96" not in probs[0]:
            ok = False; print("PROVE FAILED: a backticked status cell passed - R16")
        else:
            print("prove R16 (a formatted status cell): refused -", probs[0][:140])
        with open(os.path.join(rd16, "CLASS-MATRIX.md"), "w", encoding="utf-8") as fh:
            fh.write(hdr)
            fh.write("| SW-M-AZ-96 | c | v | E1 | r | h | n | none | client | blocked | w |\n")
            fh.write("| SW-M-AZ-95 | c | v | E1 | r | h | n | none | client | unmeasured - filing gap | w |\n")
        probs = status_word_problems(tmp)
        if probs:
            ok = False; print("PROVE FAILED: a bare word or a deliberate suffix was refused - R16", probs[0][:160])
        else:
            print("prove R16 (a bare word and a deliberate suffix): passes")
        shutil.rmtree(rd16, ignore_errors=True)
        # R15: the checklist's row set is the matrix's, in both directions
        rd15 = os.path.join(tmp, "programmes", "r15")
        os.makedirs(rd15, exist_ok=True)
        with open(os.path.join(rd15, "CLASS-MATRIX.md"), "w", encoding="utf-8") as fh:
            fh.write(hdr)
            fh.write("| SW-M-AZ-98 | c | v | E1 | r | h | n | none | client | negative | w |\n")
            fh.write("| SW-M-AZ-99 | c | v | E1 | r | h | n | none | client | negative | w |\n")
        with open(os.path.join(rd15, "ATTACK-CHECKLIST.md"), "w", encoding="utf-8") as fh:
            fh.write("| SW-M-AZ-98 | c | v | E1 | r | h | n | none | client | passes | x.md |\n")
        probs = checklist_problems(tmp)
        if not probs or "SW-M-AZ-99" not in probs[0]:
            ok = False; print("PROVE FAILED: a matrix row with no checklist entry passed - R15")
        else:
            print("prove R15 (a matrix row with no checklist entry): refused -", probs[0][:140])
        with open(os.path.join(rd15, "ATTACK-CHECKLIST.md"), "a", encoding="utf-8") as fh:
            fh.write("| SW-M-AZ-99 | c | v | E1 | r | h | n | none | client | passes | x.md |\n")
            fh.write("| SW-M-AZ-97 | c | v | E1 | r | h | n | none | client | passes | x.md |\n")
        probs = checklist_problems(tmp)
        if not probs or "SW-M-AZ-97" not in probs[0] or "SW-M-AZ-99" in probs[0]:
            ok = False; print("PROVE FAILED: a checklist row the matrix does not carry was not named - R15")
        else:
            print("prove R15 (a checklist row with no matrix cell): refused -", probs[0][:140])
        os.remove(os.path.join(rd15, "ATTACK-CHECKLIST.md"))
        # R12 content: a board that carries every row but not the matrix's state is refused
        sd = os.path.join(tmp, "programmes", "swisscom"); os.makedirs(sd, exist_ok=True)
        gd = os.path.join(tmp, "scripts"); os.makedirs(gd, exist_ok=True)
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen-swisscom-board.py"),
                    os.path.join(gd, "gen-swisscom-board.py"))
        with open(os.path.join(sd, "CLASS-MATRIX.md"), "w", encoding="utf-8") as fh:
            fh.write(hdr)
            fh.write("| SW-M-AZ-01 | c | v | E1 | r | h | n | none | client | blocked | w |\n")
        with open(os.path.join(sd, "board-state.json"), "w", encoding="utf-8") as fh:
            fh.write("{}")
        subprocess.run([sys.executable, os.path.join(gd, "gen-swisscom-board.py"), "--repo", tmp, "--write"],
                       capture_output=True)
        probs = board_content_problems(tmp)
        if probs:
            ok = False; print("PROVE FAILED: a freshly generated board did not match its generator -", probs[0][:200])
        else:
            print("prove R12 (a freshly generated board): passes - the file is what the generator prints")
        bp = os.path.join(sd, "BOARD.md")
        body = read(bp).replace("| client | blocked |", "| client | unmeasured |")
        open(bp, "w", encoding="utf-8").write(body)
        probs = board_content_problems(tmp)
        if not probs:
            ok = False; print("PROVE FAILED: a board whose state disagreed with its cell passed - R12")
        else:
            print("prove R12 (a board state the cell does not say): refused -", probs[0][:140])
        shutil.rmtree(sd, ignore_errors=True)
        # The board generator's own cases run here. A --prove that nothing invokes is a check nobody sees fail, which is
        # the same shape as the generator nothing ran on 2026-12-10: the file existed, the refusal existed, and no run
        # ever reached either.
        board_gen = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen-swisscom-board.py")
        if os.path.exists(board_gen):
            rc = subprocess.run([sys.executable, board_gen, "--prove"], capture_output=True, text=True)
            if rc.returncode != 0:
                ok = False
                print("PROVE FAILED: scripts/gen-swisscom-board.py refused its own cases -")
                print(((rc.stdout or "") + (rc.stderr or "")).strip()[:400])
            else:
                n = len([l for l in (rc.stdout or "").splitlines() if l.startswith("prove ")])
                print("prove board generator: %d case(s) pass - a state that disagrees with the matrix is refused" % n)
        else:
            ok = False; print("PROVE FAILED: scripts/gen-swisscom-board.py is missing, so the board has no writer")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if ok else 1


def emit_board_rows(prof, root):
    """The board's row table, generated from CLASS-MATRIX so a lane cannot append or drop a row by hand.

    Written after a lane rewrote BOARD.md wholesale during a merge and four rows vanished - SW-M-AZ-07 and SW-M-AZ-15 are
    still missing. A stale board gets corrected; a board with holes reads as complete.
    """
    rel = os.path.join("programmes", prof["slug"], "CLASS-MATRIX.md")
    path = os.path.join(root, rel)
    rows = []
    if os.path.exists(path):
        for line in read(path).splitlines():
            if not line.startswith("| SW-M-"):
                continue
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) < 11:
                continue
            gate = re.search(r"GATE:\s*(passes|fails)", line)
            rows.append("| `%s` | %s | %s | %s |" % (c[0], c[8], c[9], ("GATE: " + gate.group(1)) if gate else "no GATE line"))
    out = ["<!-- generated from programmes/%s/CLASS-MATRIX.md - do not edit by hand; the generator rewrites this block -->" % prof["slug"],
           "",
           "| row | lane family | status | gate |",
           "| --- | --- | --- | --- |"]
    out += rows
    wd = prof.get("withdrawn") or []
    if wd:
        out.append("")
        out.append("**Withdrawn rows, and why.** A row whose subject does not exist is withdrawn rather than left unmeasured: "
                   "an unmeasured row for a route that does not exist reads as work still to do.")
        out.append("")
        out.append("| withdrawn row | reason |")
        out.append("| --- | --- |")
        for w in wd:
            out.append("| `%s` | %s |" % (w.get("id"), w.get("reason")))
    out.append("")
    out.append("<!-- /generated -->")
    return "\n".join(out)


def handler_ran_problems(root):
    """R13: a row closed on a framework-shaped refusal must say whether a handler ran.

    "The application answered" and "a handler ran" are two facts, and only the second one makes a refusal a measurement of
    the target. A zero-byte 400 with text/html is a deserialization failure in a filter; a Spring route-miss body is the
    dispatcher saying no route matched. Both are the application answering. Written after SW-M-AZ-14 was closed `negative`
    on 22 request shapes that never deserialized, and SW-M-AZ-01 on a route miss whose control was a different path.
    """
    probs = []
    for path in sorted(glob_md(os.path.join(root, "programmes"))):
        if os.path.basename(path) != "CLASS-MATRIX.md":
            continue
        rel = os.path.relpath(path, root)
        for line in read(path).splitlines():
            if not line.startswith("| SW-M-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 11 or cells[9].strip() not in ("negative", "hit"):
                continue
            framework = re.search(r"text/html|route miss|Spring error|CODE:404 MESSAGE:null|zero-byte 400", line, re.I)
            if framework and not re.search(r"\bhandler\b", line, re.I):
                probs.append("%s: row %s is closed `%s` on a framework-shaped refusal and does not say whether a handler ran - "
                             "the application answering is not the same fact as a handler running, and only one of them is a "
                             "measurement of the target - R13" % (rel, cells[0], cells[9]))
    return probs


def board_problems(root):
    """R12: every matrix row appears in the board's generated table, and no other row does."""
    probs = []
    for slug_dir in sorted(glob_mod.glob(os.path.join(root, "programmes", "*"))):
        matrix = os.path.join(slug_dir, "CLASS-MATRIX.md")
        board = os.path.join(slug_dir, "BOARD.md")
        if not (os.path.exists(matrix) and os.path.exists(board)):
            continue
        mids = [l.split("|")[1].strip() for l in read(matrix).splitlines() if l.startswith("| SW-M-")]
        b = read(board)
        m = re.search(r"<!-- generated from .*?<!-- /generated -->", b, re.S)
        if not m:
            probs.append("%s: the board carries no generated row table, so a row can be dropped by hand and nothing notices - R12" % os.path.relpath(board, root))
            continue
        body = m.group(0).split("**Withdrawn rows")[0]  # the withdrawal table is a record, not a live row
        bids = re.findall(r"^\| `(SW-M-[A-Z]+-\d+)`", body, re.M)
        missing = [i for i in mids if i not in bids]
        extra = [i for i in bids if i not in mids]
        if missing:
            probs.append("%s: %d matrix row(s) are absent from the board's generated table (%s) - a board with holes reads as complete - R12" % (
                os.path.relpath(board, root), len(missing), ", ".join(missing[:6])))
        if extra:
            probs.append("%s: the board lists %d row(s) the matrix does not carry (%s) - R12" % (
                os.path.relpath(board, root), len(extra), ", ".join(extra[:6])))
    return probs


CITATION = re.compile(r"(?:attempts|findings|lanes|raw|recon)/[A-Za-z0-9._-]+\.md")


def citation_problems(root):
    """R17: a path a matrix cell cites must exist at the tip.

    A row whose only named artefact does not exist is a verdict without a citation, and the estate's own rule says that
    verdict is wrong until it is proven. On 2026-12-10 two cells cited files nobody could open - one a wrong date on a file
    that was there, one a file that had never existed - and nothing noticed until a reader did.

    Only path-shaped citations are checked, because those are unambiguous: a bare `SYSTEM-MAP.md` resolves against three
    directories and is often a rule rather than an artefact. The date half of this rule was not built: an attempt file
    legitimately names several dates in its prose, so comparing the filename's date to the body would red on writing.
    """
    probs = []
    for slug_dir in sorted(glob_mod.glob(os.path.join(root, "programmes", "*"))):
        matrix = os.path.join(slug_dir, "CLASS-MATRIX.md")
        if not os.path.exists(matrix):
            continue
        for line in read(matrix).splitlines():
            if not re.match(r"\| [A-Z]+-M-[A-Z]+-\d+ ", line):
                continue
            rid = line.split("|")[1].strip()
            for cited in sorted(set(CITATION.findall(line))):
                if os.path.exists(os.path.join(slug_dir, cited)) or os.path.exists(os.path.join(root, cited)):
                    continue
                probs.append("%s: %s cites %s, which is not in the tree - a row resting on a file nobody can open is a "
                             "verdict without a citation - R17" % (os.path.relpath(matrix, root), rid, cited))
    return probs


STATUS_WORDS = ("unmeasured", "unverified", "negative", "hit", "unmeasurable-by-design", "blocked", "out-of-scope")


def status_word_problems(root):
    """R16: a status cell is a bare word from the matrix's vocabulary, never a formatted one.

    Three cells carried the word in backticks on 2026-12-10. The board printed them correctly because the generator strips
    the ticks, so nothing that read the generator saw a problem - but a reader or a counter comparing a raw cell to the
    vocabulary saw a sixth word that was not a word at all, just formatting, and the header's list of seven looked wrong.
    A word in a status column is a value; a suffix after ` - ` is deliberate and the first word is what is checked.
    """
    probs = []
    for slug_dir in sorted(glob_mod.glob(os.path.join(root, "programmes", "*"))):
        matrix = os.path.join(slug_dir, "CLASS-MATRIX.md")
        if not os.path.exists(matrix):
            continue
        for line in read(matrix).splitlines():
            if not re.match(r"\| [A-Z]+-M-[A-Z]+-\d+ ", line):
                continue
            cells = line.split("|")
            if len(cells) < 12:
                continue
            raw = cells[10]
            word = raw.strip().split(" - ")[0].strip()
            rid = cells[1].strip()
            if any(ch in raw for ch in ("`", "*", "\"")):
                probs.append("%s: %s has the status %r - a status cell is a bare word, and formatting around it reads as "
                             "a different word to anything that compares cells to the vocabulary - R16" % (
                                 os.path.relpath(matrix, root), rid, raw.strip()))
            elif word not in STATUS_WORDS:
                probs.append("%s: %s has the status %r, which is not one of the seven the matrix declares - R16" % (
                    os.path.relpath(matrix, root), rid, word))
    return probs


def checklist_problems(root):
    """R15: a programme's checklist carries exactly the matrix's rows, in both directions.

    `ATTACK-CHECKLIST.md` reads as the inventory - it names the request, the hit and the control for each row - so a
    matrix row it omits sends a reader to the wrong place, and a row it carries that the matrix does not is a ghost a
    lane will try to work. Neither is visible to a reader, and on 2026-12-10 it had both: fifteen live rows (AZ-12 to
    AZ-18 among them) were in the matrix and absent from the checklist, and nothing said so. A row added to one and not
    the other is the failure this rule exists to catch, so the sets are compared rather than the counts.
    """
    probs = []
    for slug_dir in sorted(glob_mod.glob(os.path.join(root, "programmes", "*"))):
        matrix = os.path.join(slug_dir, "CLASS-MATRIX.md")
        chk = os.path.join(slug_dir, "ATTACK-CHECKLIST.md")
        if not (os.path.exists(matrix) and os.path.exists(chk)):
            continue
        mids = [l.split("|")[1].strip() for l in read(matrix).splitlines() if l.startswith("| SW-M-")]
        cids = [l.split("|")[1].strip() for l in read(chk).splitlines() if l.startswith("| SW-M-")]
        missing = [r for r in mids if r not in cids]
        extra = [r for r in cids if r not in mids]
        rel = os.path.relpath(chk, root)
        if missing:
            probs.append("%s: %d matrix row(s) have no checklist entry (%s) - the checklist reads as the inventory, so a "
                         "row it omits sends a reader to the wrong place - R15" % (rel, len(missing), ", ".join(missing[:6])))
        if extra:
            probs.append("%s: %d row(s) here are not in CLASS-MATRIX.md (%s) - a ghost row a lane will try to work - R15" % (
                rel, len(extra), ", ".join(extra[:6])))
    return probs


def board_content_problems(root):
    """R12, second half: the board must be what the generator prints, not merely carry every row.

    The row-presence half passed a board whose line for a row said `unmeasured` while the cell said `blocked`: the row
    was there and its state was not the matrix's. That is what two lanes regenerating the same row from different trees
    produces - each board matches its own generator, and the merge keeps one - and it is also what a hand-merged
    BOARD.md conflict produces. `--check` on the generator compares the whole file; nothing in the gate list ran it, so
    this does. A board that cannot disagree with its own generator is the point; a board that cannot disagree with the
    tree it is committed on is the one a reader needs.
    """
    import importlib.util
    probs = []
    gen = os.path.join(root, "scripts", "gen-swisscom-board.py")
    if not os.path.exists(gen):
        return probs
    spec = importlib.util.spec_from_file_location("gen_swisscom_board", gen)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    board = os.path.join(root, "programmes", mod.SLUG, "BOARD.md")
    if not os.path.exists(board):
        return probs
    doc, err = mod.build(root)
    rel = os.path.relpath(board, root)
    if err:
        probs.append("%s: the generator refuses this tree - %s - R12" % (rel, err))
        return probs
    cur = read(board)
    if cur != doc:
        import difflib
        diff = [d for d in difflib.unified_diff(cur.splitlines(), doc.splitlines(), lineterm="", n=0)
                if d.startswith(("+", "-")) and not d.startswith(("+++", "---"))]
        probs.append("%s: the board is not what the generator prints for this tree (%d line(s) differ, first: %s) - a "
                     "board regenerated from another tree, or a hand-merged conflict, reads as current and is not - R12"
                     % (rel, len(diff), (diff[0][:120] if diff else "no line")))
    return probs


def empty_body_problems(root):
    """R11: an empty-body refusal must record the headers that say which layer answered.

    The first version of this rule refused the close outright. That was half right: an empty body alone cannot tell an edge
    rule from the application, but the response headers can - an application's own CORS filter and security-header writer
    emit a set no edge rule produces, and a trace header names the frontend. So the carrier for an empty-body refusal is the
    headers, and a row that closes on one without recording them has not shown which layer it measured. Written after
    SW-M-AZ-14 was filed `negative` on six zero-byte 400s and then settled by exactly those headers.
    """
    probs = []
    for path in sorted(glob_md(os.path.join(root, "programmes"))):
        if os.path.basename(path) != "CLASS-MATRIX.md":
            continue
        rel = os.path.relpath(path, root)
        for line in read(path).splitlines():
            if not line.startswith("| SW-M-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 10 or cells[9].strip() not in ("negative", "hit"):
                continue
            hit = None
            for pat in (r"\b(400|401|403|404|405|409|500)\b[^.|]{0,80}?(0 bytes|zero-byte|0-byte|empty body)",
                        r"(0 bytes|zero-byte|0-byte|empty body)[^.|]{0,80}?\b(400|401|403|404|405|409|500)\b"):
                m = re.search(pat, line, re.I)
                if m:
                    hit = m.group(0)
                    break
            # a row that records the empty body as excluded from its own verdict says so in the row: that is the discipline
            # this rule exists to force, so the exclusion is honoured only when the row names it
            excluded = re.search(r"ambiguous|cannot produce a negative|not the deciding response", line, re.I)
            carrier = re.search(r"header|`vary`|vary|nosniff|x-cloud-trace|server:|`set-cookie`|www-authenticate", line, re.I)
            if hit and not re.search(r"CODE:|MESSAGE:", hit, re.I) and not excluded and not carrier:
                probs.append("%s: row %s is closed `%s` on an empty-body refusal and records no response header - the body "
                             "cannot say which layer answered and the headers can, so the row has not shown which layer it "
                             "measured - R11" % (rel, cells[0], cells[9]))
    return probs


def verdict_citation_problems(root):
    """R10: an `unmeasurable-by-design` verdict cites an artefact and the line inside it, never another verdict.

    Written after SYSTEM-MAP A4 said MyLOCALINA signup did not exist and cited A3, another verdict, for a day while the
    shipped client carried `/register`, `useRegisterMutation` and `LocalAuthApi.register`. "Unmeasurable" reads as finished,
    so it is the one status that must carry its own evidence.
    """
    probs = []
    for path in sorted(glob_md(os.path.join(root, "programmes"))):
        if os.path.basename(path) != "CLASS-MATRIX.md":
            continue
        rel = os.path.relpath(path, root)
        for line in read(path).splitlines():
            if not line.startswith("| SW-M-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 10 or not cells[9].lower().startswith("unmeasurable"):
                continue
            toks = re.findall(r"`([^`]+)`", line)
            evidence = [t for t in toks if not re.fullmatch(r"[A-Z]{1,2}\d+", t) and not t.endswith(".md")]
            if not evidence:
                probs.append("%s: row %s is closed `unmeasurable-by-design` and cites another verdict rather than an "
                             "artefact%s - a verdict whose citation is a verdict is not a citation - R10" % (
                                 rel, cells[0],
                                 (" (it names " + ", ".join("`%s`" % t for t in toks) + ")") if toks else ""))
    return probs

def main(argv=None):
    ap = argparse.ArgumentParser(prog="target-methodology")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--slug")
    ap.add_argument("--profile", help="a profile outside _knowledge/targets/<slug>/, e.g. a worked example cut from a "
                                      "target the estate has not taken on as a programme directory")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--attempts", action="store_true")
    ap.add_argument("--only", help="with --write, emit only this file, for a profile that carries only the keys that "
                                   "file needs (e.g. CLASS-FIT.md from a profile with class_fit and paying_boundary)")
    ap.add_argument("--force", action="store_true",
                    help="with --write, write even though lines in the file on disk are not in the new body. Read the "
                         "lines R5 names first: they are either stale generator output or somebody's writing")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--diff")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)

    if a.prove:
        if prove(root):
            return 1
    if a.check or a.prove:
        probs, debt, stale = check_tree(root)
        probs = probs + verdict_citation_problems(root)
        probs = probs + empty_body_problems(root)
        probs = probs + board_problems(root)
        probs = probs + board_content_problems(root)
        probs = probs + checklist_problems(root)
        probs = probs + status_word_problems(root)
        probs = probs + citation_problems(root)
        probs = probs + handler_ran_problems(root)
        for rel, why, n in debt:
            print("DEBT %s  %d problem(s)  %s" % (rel, n, why))
        for rel in stale:
            print("target-methodology: %s is in %s and no longer carries the defect - remove the line, a debt that "
                  "is paid must not keep being excused" % (rel, ALLOW))
        for p in probs:
            print(p)
        for line in evidence_report(root):
            print(line)
        print("target-methodology: %d open problem(s), %d named debt line(s) under programmes/ "
              "(R1 kill+outcomes, R2 finding->response, R7 method, R9 model, R10 citations)" % (len(probs), len(debt)))
        return 1 if (probs or stale) else 0
    if a.diff:
        if not a.slug:
            die("target-methodology: --diff needs --slug", 2)
        print(diff_mode(root, a.slug, os.path.abspath(a.diff), a.profile))
        return 0
    if a.write:
        if not a.slug:
            die("target-methodology: --write needs --slug", 2)
        try:
            written = write_files(root, a.slug, a.attempts, a.profile, a.only, a.force)
        except Refusal as exc:
            print("target-methodology: REFUSED - %s" % exc, file=sys.stderr)
            print("Nothing was written.", file=sys.stderr)
            return 1
        for p in written:
            print("wrote %s" % os.path.relpath(p, root))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())

