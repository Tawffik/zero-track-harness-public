#!/usr/bin/env python3
"""target-plan - the plan for one target, assembled from the tree instead of started from a blank page.

His instruction, 2026-12-09 18:30: a proper plan and a proper methodology, custom for every target according to the
target's nature, with the knowledge, the harness and the tools wired into it. The complaint behind it is the one every
lane repeats: the work starts from nothing each time, because the library, the chain and the tools each sit in their own
folder and nothing joins them per target.

This is the join, as a generator. It reads five things and writes the sixth:

  * the type's budget from `_shared/METHOD-LAYER.md` - which phase gets the hours on this kind of surface, what each
    phase buys, what the type skips, the abandon numbers, the class focus it names, and the first day it prescribes;
  * the rows that bear on each surface, from `_knowledge/CAPABILITIES.md`, the index that groups every row in the tree by
    the surface a lane is looking at, joined to a phase through the table below;
  * what the estate already holds on this target: `programmes/<slug>/scope.json`, the six structure parts in
    `_shared/TARGET-STRUCTURE.md`, the attempts already written, and the ledger stage in
    `_knowledge/targets/<slug>/PIPELINE.md`;
  * the harness links that apply, with the command each one runs and the artifact it must produce, from
    `_shared/harness-links.json`;
  * the tools each phase uses, from the table below, and whether the path each one lives at exists in this tree;
  * the two stages that come before the first path - recon, from `playbooks/recon.md`, and OSINT, from
    `_shared/RECON-OSINT.md` - both chosen by the profile's type and, for the recon order, by whether the scope's own
    host list is a wildcard or a named list. A hunt path on a target with no recon record is a habit, so the recon
    stage opens by stating whether this target has one.

**Two or three paths, not three hundred rows.** The whole library is not a plan. The type's budget says which phase the
hours go to; the profile says which surfaces this target actually puts in front of a lane; this script takes the phase
that decides the money, and the next phases by budget, picks the surfaces this target has from those, and under each
surface names three rows: the ones the type's class focus points at first, then the ones whose shape is a request, then
the rest by id. Everything else stays in the index, and the plan says how much it did not take, because a lane that is
handed 330 rows will read none of them.

**The one judgement it needs from a person** is the target's type and its surfaces, and it takes neither on trust. The
profile must quote the sentence from the scope page that decided the type, and the quote is checked byte for byte
against the source named beside it; every surface name must be one the index actually groups. A type with no sentence
behind it, and a surface nobody has rows for, are the guesses this script refuses.

    _knowledge/targets/<slug>/PROFILE.json
    {
      "schema": 1,
      "slug": "hubstaff",
      "type": "W2",
      "type_question": 2,
      "type_source": "programmes/hubstaff/scope.md",
      "type_reason": "<the sentence, byte-verbatim from that file>",
      "type_note": "<one line: why that sentence puts the money in this type>",
      "surfaces": ["authorisation rules and permissions", "object ownership", "..."],
      "surfaces_note": "<one line: where in the target's own scope each surface comes from>",
      "decided_on": "2026-12-09",
      "report_rules": {
        "ai_disclosure":         {"value": "<the sentence, byte-verbatim from its source>", "source": "<file>"},
        "own_words":             {"value": "...", "source": "<file>"},
        "confidentiality_window": {"silent": "<the sentence that shows the page states no such rule>",
                                   "source": "<file>", "read_on": "2026-12-09"},
        "nda":                   {"value": "...", "source": "<file>"},
        "licence":               {}
      }
    }

**The report rules are the programme's, not the plan's.** A programme can refuse a report on its form before it reads
the finding: a report that does not say an agent or a model was used, one written in generated prose where the
programme asks for the finder's own words, one filed inside a confidentiality window, or one whose submitter has not
signed what the programme requires signed. Those rules bind the write-up rather than the work, so they are carried in
the generated plan as section 6, one row each, with the sentence quoted and the file it was read in. The quote is
checked byte for byte against that file, the same way the type's sentence is: a rule typed from memory refuses the
plan. A rule takes one of three forms, and the three never print the same word:
  * a rule the programme states: `{"value": <the sentence>, "source": <the file>}`, quoted in the plan;
  * a page that was read and states nothing: `{"silent": <the sentence that shows the silence>, "source": <the file>,
    "read_on": <the day it was read>}`, printed as silent with that date. This is a reading of the page, and the date
    is what makes it one - without it the row cannot be told from a rule nobody has looked for;
  * a rule nobody has read: no entry, or `{}`, printed as UNMEASURED.
A rule and a silence are two different facts about a programme, so a spec carrying both refuses.

    python3 scripts/target-plan.py --repo . --report          # what it would write, one line per target
    python3 scripts/target-plan.py --repo . --write           # write programmes/<slug>/ATTACK-PLAN.md
    python3 scripts/target-plan.py --repo . --check           # exit 1 if any plan is stale against the tree
    python3 scripts/target-plan.py --repo . --prove           # the refusals first, then the tree

Exit: 0 every plan matches the tree (or was written), 1 a plan is stale or a refusal fired, 2 no profile to read, which is
not a pass. Two targets whose plans pick the same rows in the same order are refused: a plan that would read the same for
two different targets is a template with the name swapped, which is the thing this script exists to replace.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

BASE = os.path.join("_shared", "METHOD-LAYER.md")
CAPABILITIES = os.path.join("_knowledge", "CAPABILITIES.md")
STRUCTURE = os.path.join("_shared", "TARGET-STRUCTURE.md")
LINKS = os.path.join("_shared", "harness-links.json")
CLASS_AXIS = os.path.join("_knowledge", "classes", "PRIMITIVES.md")
CLASS_FILES = os.path.join("_knowledge", "classes", "knowledge", "*.md")
PROFILE = os.path.join("_knowledge", "targets", "%s", "PROFILE.json")
OUT = os.path.join("programmes", "%s", "ATTACK-PLAN.md")

RECON = os.path.join("playbooks", "recon.md")
OSINT = os.path.join("_shared", "RECON-OSINT.md")
RECON_DIR = os.path.join("programmes", "%s", "recon")
RUN_PAGE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$")

MAX_PATHS = 3          # two or three paths at most: the owner's own number, voice note 82943546
ROWS_PER_PATH = 3
HOURS = 20             # "the budget for the first twenty hours of real work on that target", METHOD-LAYER section 2

TYPE_HEAD = re.compile(r"^### (W\d): (.+?)\s*$")
DECIDER = re.compile(r"\*\*The decider:\s*(P\d)")
PHASE_ROW = re.compile(r"^\|\s*(P\d[^|]*?)\s*\|\s*\*{0,2}(\d+)%\*{0,2}\s*\|\s*(.+?)\s*\|\s*$")
BOLD_FIELD = r"\*\*%s\.?\*\*\s*(.+?)(?=\n\s*\n|\n\*\*|\Z)"
CAP_HEAD = re.compile(r"^## (.+?) \((\d+) rows?\)\s*$")
CAP_ROW = re.compile(r"^- `([^`]+)` - (.+?)\s*$")
TABLE_ROW = re.compile(r"^\|")
REQUEST = re.compile(r"\b(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b|https?://")
STOP = {"the", "and", "then", "with", "that", "this", "from", "into", "their", "every", "what", "when", "where",
        "which", "not", "for", "are", "its", "has", "have", "one", "two", "all", "any", "but", "out", "over", "under",
        "after", "before", "than", "them", "they", "more", "most", "first", "last", "only", "does", "each", "some",
        "ships", "shipped", "code", "where", "there", "these", "those", "will", "must", "also", "both", "make"}

# The join between a phase and the surfaces the capability index groups rows by. The phase names and their meanings are
# METHOD-LAYER's (P0 gate, P1 surface, P2 contract, P3 duplicate, P4 access and logic, P5 server-side, P6 code and diff,
# P7 proof); the surface names are the index's own vocabulary. Every name is checked against the index at run time, so a
# rename in the index refuses this script instead of silently emptying a phase.
PHASE_CAPABILITIES = {
    "P1": ["recon and estate mapping", "unauthenticated reach and anonymous endpoints", "admin and operator surfaces"],
    "P2": [],
    "P3": [],
    "P4": ["authorisation rules and permissions", "object ownership", "auth flows and sessions",
           "admin and operator surfaces", "business arithmetic and flows", "mass assignment and field binding",
           "race conditions and timing", "email, invitations and notifications", "identity provider and SSO chains"],
    "P5": ["server-side fetch and egress", "query languages and statement injection", "expression and template evaluation",
           "file reads and path handling", "upload and file writes", "file parsing and document formats",
           "transport and desync", "header injection and response splitting", "caching", "edge and gateway routing",
           "rendering and injection", "open redirect and URL handling", "search, sort and listing parameters"],
    "P6": ["CI pipelines and the build supply chain", "agent and model surfaces", "token handling"],
    "P7": [],
}

# One type needs one exception, and the base says why in its own words. W4's decider is P6, "the read": on a plugin or a
# package the sink classes are found by reading the code, which is P6's 55%, and P5's 15% is only where they are proven
# locally. So on W4 the sink surfaces are P6 surfaces as well, and without this the decider phase would carry no surface at
# all and the plan would hand a plugin target a P5 plan.
TYPE_PHASE_OVERRIDES = {
    "W4": {"P6": ["upload and file writes", "query languages and statement injection", "rendering and injection",
                  "file reads and path handling", "expression and template evaluation",
                  "file parsing and document formats"]},
}

# The tools, by phase, with the path each one lives at. The path is checked on every run: a plan naming a tool the tree
# does not hold is the same failure as a citation that points at no row, so a missing path refuses the plan.
TOOLS = {
    "P1": [("zt_fetch", "scripts/zt_fetch.py", "the estate's own subdomain and endpoint fetch, link 1"),
           ("recon playbook", "playbooks/recon.md", "which technique wins on this surface, and on what source"),
           ("recon-osint", "_shared/RECON-OSINT.md", "the vector catalogue the playbook defers to")],
    "P2": [("cve ledger", "_shared/CVE-LEDGER.md", "what the product has already shipped and fixed"),
           ("cve fetch", "scripts/zt_cve.py", "rewrites the ledger from a live read, link 3")],
    "P3": [("dupe gate", "scripts/dupe_gate.py", "the lexical backstop; the five-source screen is DUP-PLAN.md"),
           ("dup plan", "programmes/DUP-PLAN.md", "the human screen, before the first hour of testing")],
    "P4": [("video harness", "tools/video-harness/README.md", "a signed-in session, recorded and replayed"),
           ("oauthlab", "tools/oauthlab", "OAuth and redirect chains"),
           ("accounts", "_shared/ACCOUNTS.md", "which identities we hold, and on which programme")],
    "P5": [("video harness", "tools/video-harness/README.md", "a recorded reproduction for anything server-side"),
           ("casa pack", "tools/casa-pack", "the request/response pack a report needs")],
    "P6": [("cve ledger", "_shared/CVE-LEDGER.md", "release deltas and advisories"),
           ("cve fetch", "scripts/zt_cve.py", "the live read behind the ledger")],
    "P7": [("evidence", "scripts/zt_evidence.py", "every candidate carries a replayable proof, link 8"),
           ("video harness", "tools/video-harness/README.md", "the recording that goes in the report")],
}


# The report-time rules a programme can bind, in the order a report meets them. They are not the work: they decide
# whether the write-up can be submitted at all, and a plan that cannot carry them produces work whose output the
# programme refuses on its form rather than on its finding. The keys are the profile's; the labels are what the
# generated section prints; the question is what an empty value means, and the answer is that the tree has not read
# the rule - never that the programme has none.
REPORT_RULES = [
    ("ai_disclosure", "disclosure that the work was assisted by AI",
     "whether the programme requires a report to say an agent or a model was used in producing it"),
    ("own_words", "the report written in the finder's own words",
     "whether the programme requires the write-up in the submitter's own words rather than generated prose"),
    ("confidentiality_window", "a confidentiality window before the finding may be disclosed",
     "whether the programme holds the finding quiet for a period after it is filed"),
    ("nda", "an agreement signed before the programme reads a report",
     "whether an NDA or similar agreement has to be in place before a report is read"),
    ("licence", "the licence the programme takes over a submission",
     "what the programme's own terms grant it over what is submitted"),
]
REPORT_KEYS = {k for k, _label, _q in REPORT_RULES}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def first_sentence(text, cap=200):
    text = re.sub(r"\s+", " ", text or "").strip()
    m = re.search(r"(?<=[a-z0-9`)\]])\.[\s]", text)
    cut = text[:m.end()].strip() if m else text
    return cut if len(cut) <= cap else cut[: cap - 3].rstrip() + "..."


def clip(text, cap=420):
    """A paragraph cut at a word boundary. For a quote whose substance is in its second sentence, first_sentence is the
    wrong instrument: it returns the heading and drops the point."""
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= cap:
        return text
    return text[:cap].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) >= 4 and w not in STOP}


class Refused(Exception):
    """A plan that would be a guess, or would name something the tree does not hold."""


# ---------------------------------------------------------------- the type, from METHOD-LAYER

def read_types(root):
    text = read(os.path.join(root, BASE))
    types, current = {}, None
    for line in text.splitlines():
        m = TYPE_HEAD.match(line)
        if m:
            current = m.group(1)
            types[current] = {"title": m.group(2), "phases": [], "decider": None}
            continue
        if line.startswith("## ") or line.startswith("# "):
            current = None
        if not current:
            continue
        t = types[current]
        d = DECIDER.search(line)
        if d and not t["decider"]:
            t["decider"] = d.group(1)
        p = PHASE_ROW.match(line)
        if p:
            t["phases"].append((p.group(1), int(p.group(2)), p.group(3)))
    for wid, t in types.items():
        section = re.search(r"^### %s:.*?(?=^### W|^## )" % wid, text, re.S | re.M)
        if not section:
            continue
        chunk = section.group(0)
        for field in ("Class focus", "Skipped on purpose", "Abandon numbers", "Evidence gates", "Floor rule"):
            m = re.search(BOLD_FIELD % re.escape(field), chunk, re.S)
            t[field] = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
        day = re.search(r"\*\*First day\.\*\*(.*?)(?=\n\*\*|\Z)", chunk, re.S)
        t["First day"] = [re.sub(r"^\d+\.\s*", "", re.sub(r"\s+", " ", ln).strip())
                          for ln in (day.group(1).splitlines() if day else []) if re.match(r"^\d+\.", ln.strip())]
    return types


# ---------------------------------------------------------------- the rows, by the surface a lane is looking at

def read_capabilities(root):
    caps, current = {}, None
    for line in read(os.path.join(root, CAPABILITIES)).splitlines():
        m = CAP_HEAD.match(line)
        if m:
            current = m.group(1).strip()
            caps[current] = []
            continue
        if line.startswith("## "):
            current = None
        if current:
            r = CAP_ROW.match(line)
            if r:
                caps[current].append((r.group(1), r.group(2)))
    return caps


def read_rows(root):
    """Every row in the tree, keyed as the capability index names it: `C68` on the class axis, `wordpress 47` on a stack,
    `IDOR-1 (IDOR-ADMIN)` in a class file. The cells are the row's own words; nothing here composes a sentence."""
    rows = {}
    stacks = (glob.glob(os.path.join(root, "_knowledge", "*", "PRIMITIVES.md"))
              + glob.glob(os.path.join(root, "_knowledge", "clinical", "*", "PRIMITIVES.md")))
    for path in sorted(stacks):
        stack = os.path.basename(os.path.dirname(path))
        for line in read(path).splitlines():
            if not TABLE_ROW.match(line):
                continue
            c = cells(line)
            if len(c) < 6 or not re.match(r"^[A-Z0-9-]+$", c[0]):
                continue
            if c[0].lower() in ("id",) or set(c[0]) == {"-"}:
                continue
            key = c[0] if stack == "classes" else "%s %s" % (stack, c[0])
            rows[key] = {"id": key, "primitive": c[1], "family": c[2], "precondition": c[3], "shape": c[4],
                         "provenance": c[5], "tested": c[7] if len(c) > 7 else "",
                         "result": c[8] if len(c) > 8 else "", "file": os.path.relpath(path, root)}
    for path in sorted(glob.glob(os.path.join(root, CLASS_FILES))):
        stem = os.path.splitext(os.path.basename(path))[0]
        for line in read(path).splitlines():
            if not TABLE_ROW.match(line):
                continue
            c = cells(line)
            if len(c) < 6 or not re.match(r"^[A-Z][A-Z0-9]*-[0-9]+$", c[0]):
                continue
            key = "%s (%s)" % (c[0], stem)
            rows[key] = {"id": key, "primitive": c[1], "family": c[2], "precondition": c[3], "shape": c[4],
                         "provenance": c[5], "tested": c[7] if len(c) > 7 else "",
                         "result": c[8] if len(c) > 8 else "", "file": os.path.relpath(path, root)}
    return rows


def read_falsifiers(root):
    """The class files' reach tables, keyed by the C id each reach row names: the sentence that says what an answer has to
    look like for the row to hold. A plan without it is a list of things to try."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, CLASS_FILES))):
        head, col = None, None
        for line in read(path).splitlines():
            if not TABLE_ROW.match(line):
                head, col = None, None
                continue
            c = cells(line)
            if head is None:
                head = c
                for i, h in enumerate(c):
                    if "answer tells you" in h.lower():
                        col = i
                continue
            if col is None or col >= len(c):
                continue
            for cid in re.findall(r"\bC\d+\b", " ".join(c[:2])):
                out.setdefault(cid, c[col])
    return out


# ---------------------------------------------------------------- the target, from its own files

def read_profile(root, slug):
    path = os.path.join(root, PROFILE % slug)
    if not os.path.exists(path):
        raise Refused("%s has no PROFILE.json at %s: a target with no type has no budget, and a plan built on a guessed "
                      "type is the guess this script refuses" % (slug, PROFILE % slug))
    p = json.loads(read(path))
    for field in ("type", "type_source", "type_reason", "surfaces"):
        if not p.get(field):
            raise Refused("%s: PROFILE.json has no %s" % (slug, field))
    source = os.path.join(root, p["type_source"])
    if not os.path.exists(source):
        raise Refused("%s: PROFILE.json names %s as the source of its type, and that file is not in the tree"
                      % (slug, p["type_source"]))
    if p["type_reason"] not in read(source):
        raise Refused("%s: the sentence PROFILE.json says decided the type is not in %s byte for byte, so the type is "
                      "not grounded: %r" % (slug, p["type_source"], p["type_reason"][:80]))
    # The target's own vocabulary, which is what makes the plan about this target and not about its type. Every word
    # must appear in the file the profile names, so a word nobody wrote there is refused rather than ranked on.
    if p.get("focus"):
        fsrc = os.path.join(root, p.get("focus_source") or p["type_source"])
        if not os.path.exists(fsrc):
            raise Refused("%s: PROFILE.json names %s as the source of its focus words, and that file is not in the tree"
                          % (slug, p.get("focus_source")))
        text = read(fsrc).lower()
        missing = [w for w in p["focus"] if w.lower() not in text]
        if missing:
            raise Refused("%s: PROFILE.json lists focus word(s) %s that %s does not use, so they are a guess about the "
                          "target rather than the target's own vocabulary"
                          % (slug, ", ".join(repr(w) for w in missing), p.get("focus_source") or p["type_source"]))
    # The report-time rules, grounded the way the type is: a value that is not in the file it names is a rule somebody
    # typed from memory, and a report written to it can be refused on its form with the work already done. An empty
    # value is not an error - it is this tree's copy of the programme's pages stating no such rule, which the plan
    # prints as UNMEASURED so the reader sees an unread rule rather than a blank line that reads as "none".
    rules = p.get("report_rules") or {}
    if not isinstance(rules, dict):
        raise Refused("%s: PROFILE.json has a report_rules that is not an object of rule -> {value, source}" % slug)
    unknown = sorted(set(rules) - REPORT_KEYS)
    if unknown:
        raise Refused("%s: PROFILE.json carries report rule(s) %s, which this script does not know. The keys are %s, "
                      "and an unknown key would print as unmeasured while reading as a rule somebody filled in"
                      % (slug, ", ".join(repr(u) for u in unknown), ", ".join(sorted(REPORT_KEYS))))
    for key, spec in sorted(rules.items()):
        if not isinstance(spec, dict):
            raise Refused("%s: report rule %r is not an object carrying a value or a silence, and the source it was "
                          "read in" % (slug, key))
        value = (spec.get("value") or "").strip()
        silent = (spec.get("silent") or "").strip()
        if value and silent:
            raise Refused("%s: report rule %r carries both a value and a silent sentence. A rule the programme states "
                          "and the programme's silence on it are two different facts, and one row cannot be both"
                          % (slug, key))
        quote = value or silent
        if not quote:
            continue
        src = spec.get("source")
        if not src:
            raise Refused("%s: report rule %r quotes the programme without naming the file it came from, so the quote "
                          "cannot be checked against anything" % (slug, key))
        path = os.path.join(root, src)
        if not os.path.exists(path):
            raise Refused("%s: report rule %r names %s as its source, and that file is not in the tree"
                          % (slug, key, src))
        if quote not in read(path):
            raise Refused("%s: report rule %r is not in %s byte for byte, so it is a rule typed from memory rather "
                          "than read: %r" % (slug, key, src, quote[:80]))
        # A silence is a reading of the page, so it carries the day it was read. Without the date it is indistinguishable
        # from a rule nobody has looked for, which is the state this third form exists to keep separate.
        if silent:
            read_on = str(spec.get("read_on") or "").strip()
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", read_on):
                raise Refused("%s: report rule %r records the programme's silence without the date the page was read, "
                              "so it cannot be told from a rule nobody has looked for" % (slug, key))
    return p


def read_scope(root, slug):
    path = os.path.join(root, "programmes", slug, "scope.json")
    return json.loads(read(path)) if os.path.exists(path) else None


def read_structure(root, slug):
    """The six parts the estate holds for a target, from the file `scripts/target-structure.py` writes."""
    path = os.path.join(root, STRUCTURE)
    if not os.path.exists(path):
        return None
    block = re.search(r"^## `%s`.*?(?=^## `|\Z)" % re.escape(slug), read(path), re.S | re.M)
    if not block:
        return None
    parts = {}
    for line in block.group(0).splitlines():
        if not TABLE_ROW.match(line):
            continue
        c = cells(line)
        if len(c) >= 3 and c[0].startswith("`"):
            parts[c[0].strip("`")] = (c[2].replace("*", "").strip(), c[3] if len(c) > 3 else "")
    return parts


def read_attempts(root, slug):
    out = []
    for path in sorted(glob.glob(os.path.join(root, "programmes", slug, "attempts", "*.md"))):
        text = read(path)
        m = re.search(r"^primitive:\s*(\S+)", text, re.M)
        gap = re.search(r"^primitive_gap:\s*(G\d+)", text, re.M)
        out.append({"file": os.path.relpath(path, root), "name": os.path.basename(path),
                    "row": m.group(1) if m else None, "gap": gap.group(1) if gap else None})
    return out


def read_stage(root, slug):
    path = os.path.join(root, "_knowledge", "targets", slug, "PIPELINE.md")
    if not os.path.exists(path):
        return None
    for line in read(path).splitlines():
        m = re.match(r"^\s*(?:[-*]\s*)?\*\*?[Ss]tage\*\*?:?\s*(.+)$", line)
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
    return None


def read_links(root):
    path = os.path.join(root, LINKS)
    if not os.path.exists(path):
        return []
    links = []
    for name, spec in json.loads(read(path)).items():
        if name.startswith("_") or not isinstance(spec, dict):
            continue
        art = spec.get("artifacts") or spec.get("artifact")
        links.append((name, spec.get("command") or spec.get("run") or "",
                      art if isinstance(art, str) else ", ".join(art or [])))
    return links


# ---------------------------------------------------------------- the paths

def score_row(row, focus, slug="", target=()):
    """Why one row is picked before another, in four numbers and no taste: whether the row belongs to the target's own
    stack or to the class axis (a technique, not a product), the type's class focus words the row's own cells carry,
    whether its shape is a request, and whether its provenance is documented rather than a judgement."""
    text = "%s %s %s" % (row["family"], row["primitive"], row["precondition"])
    hits = len(focus & words(text))
    parts = row["file"].split(os.sep)
    stack = parts[1] if len(parts) > 2 and parts[0] == "_knowledge" else ""
    # The target's own stack rows come first, then the class axis: `wordpress 47` is what a plugin plan should open with,
    # and a row about another product's chat attachments is the same technique, not the same target.
    home = 2 if (stack and stack in slug) else (1 if stack == "classes" else 0)
    # The target's own words come before the type's: a timesheet row outranks a gift-card row on Hubstaff, and the same
    # two rows swap on Perlego, which is the difference between a plan and a template.
    mine = len(set(target) & words(text))
    return (home, mine, hits, 1 if REQUEST.search(row["shape"]) else 0, 1 if row["provenance"][:1] in "DFV" else 0)


def choose_paths(types, caps, rows, falsifiers, slug, profile):
    wid = profile["type"]
    if wid not in types:
        raise Refused("%s: PROFILE.json says type %r, and METHOD-LAYER.md has %s"
                      % (slug, wid, ", ".join(sorted(types))))
    t = types[wid]
    focus = words(t.get("Class focus", ""))
    target_words = [w.lower() for w in profile.get("focus") or []]
    wanted = list(profile["surfaces"])
    for name in wanted:
        if name not in caps:
            raise Refused("%s: PROFILE.json names the surface %r, and `_knowledge/CAPABILITIES.md` groups no rows under "
                          "it, so the plan would carry a surface with nothing behind it" % (slug, name))
    # A capability names a row by id, and an id no row file holds is a plan carrying a row the tree does not have.
    # The proof case for this rule was written before the rule was: it read "a capability naming a row no row file
    # holds refuses" and failed on every run, because nothing here ever looked at the ids. The rule is here now, and
    # on 2026-12-10 every one of the 28 grouped surfaces named only ids the 235 row files hold, so this refuses
    # nothing that was already true.
    for name in wanted:
        for rid, _word in caps[name]:
            if rid not in rows:
                raise Refused("%s: `_knowledge/CAPABILITIES.md` groups %s under the surface %r, and no row file holds "
                              "that id, so the plan would carry a row the tree does not have" % (slug, rid, name))

    order = sorted(t["phases"], key=lambda p: (-p[1], p[0]))
    # A surface that appears in more than one phase's list has one home: the phase where the type puts the most hours on
    # it. Listing it twice would let a low-budget phase claim an access question and label it as surface mapping.
    overrides = TYPE_PHASE_OVERRIDES.get(wid, {})
    table = {}
    for phase, budget, _buys in order:
        for name in PHASE_CAPABILITIES.get(phase[:2], []) + overrides.get(phase[:2], []):
            table.setdefault(name, []).append((budget, phase))
    home = {}
    for name, places in table.items():
        home[name] = max(places)[1]
    cands = []
    for phase, budget, buys in order:
        for name in PHASE_CAPABILITIES.get(phase[:2], []) + overrides.get(phase[:2], []):
            if home.get(name) != phase:
                continue
            if name not in caps:
                raise Refused("the phase table names the surface %r and the capability index does not group it: the "
                              "index's vocabulary moved and this join would silently empty %s" % (name, phase))
            if name not in wanted:
                continue
            fresh, closed = [], []
            for rid, word in caps[name]:
                row = rows.get(rid)
                if row is None:
                    raise Refused("the capability index names row %r under %r, and no row in the tree holds it: a plan "
                                  "built on it would cite a row the library cannot resolve" % (rid, name))
                measured = slug in (row["tested"] or "") or slug in (row["result"] or "")
                entry = {"row": row, "capability": name, "word": word, "measured": measured,
                         "falsifier": falsifiers.get(rid) or row["precondition"]}
                (closed if measured else fresh).append(entry)
            if not fresh:
                continue
            fresh.sort(key=lambda c: (tuple(-x for x in score_row(c["row"], focus, slug, target_words)), c["row"]["id"]))
            cands.append({"phase": phase, "budget": budget, "buys": buys, "surface": name,
                          "decider": bool(t["decider"]) and phase.startswith(t["decider"]),
                          "rows": fresh[:ROWS_PER_PATH], "closed": closed, "open": len(fresh),
                          "surface_hits": len(focus & words(name)),
                          "top": score_row(fresh[0]["row"], focus, slug, target_words)})

    # The type's class focus decides which of a phase's surfaces comes first: a surface the focus names is where the money
    # the base describes actually sits, and only then the rows under it.
    cands.sort(key=lambda c: (not c["decider"], -c["budget"], -c["surface_hits"],
                              tuple(-x for x in c["top"]), c["surface"]))
    chosen, per_phase = [], {}
    for c in cands:
        if len(chosen) >= MAX_PATHS:
            break
        if per_phase.get(c["phase"], 0) >= 2:
            continue
        per_phase[c["phase"]] = per_phase.get(c["phase"], 0) + 1
        chosen.append(c)
    return chosen, cands, t


def fingerprint(plan):
    return tuple((p["phase"], p["surface"], tuple(c["row"]["id"] for c in p["rows"])) for p in plan["paths"])


# ---------------------------------------------------------------- recon and OSINT, from the estate's own catalogues

def read_recon(root):
    """`playbooks/recon.md` is the estate's decision document for surface building: four techniques with what each one
    produces and what it does not prove, the order to run them in, the control case, the oracle, and where each type's
    surface comes from. The plan quotes it rather than restating it, so a change to the playbook changes every plan at
    the next `--write` instead of drifting away from it."""
    text = read(os.path.join(root, RECON))
    out = {"techniques": {}, "pays": {}, "order": "", "control": "", "oracle": "", "discriminator": ""}
    for line in text.splitlines():
        m = re.match(r"^\|\s*\*\*(T-[a-d]) ([^:*]+)\*\*:\s*(.*)$", line)
        if not m:
            continue
        c = [x.strip() for x in m.group(3).split("|")]
        out["techniques"][m.group(1)] = {"name": m.group(2).strip(), "what": c[0] if c else "",
                                         "cost": c[1] if len(c) > 1 else "",
                                         "evidence": c[2] if len(c) > 2 else "", "fp": c[3] if len(c) > 3 else ""}
    for m in re.finditer(r"\b(W\d) P\d[^.]*?\.", text):
        out["pays"].setdefault(m.group(1), re.sub(r"\s+", " ", m.group(0)).strip())
    for field, key in (("6. Order", "order"), ("7. Control case", "control"), ("8. Oracle", "oracle")):
        m = re.search(BOLD_FIELD % re.escape(field), text, re.S)
        if m:
            out[key] = re.sub(r"\s+", " ", m.group(1)).strip()
    m = re.search(r"(The discriminator is the scope's own wording.+?the first hour\.)", text, re.S)
    if m:
        out["discriminator"] = re.sub(r"\s+", " ", m.group(1)).replace("**", "").strip()
    return out


def read_osint(root):
    """`_shared/RECON-OSINT.md`: the vector table (reach, cost, FP, legal, and the types and phases each one serves),
    the sheets' own `Yields` line, and section 5's table, which names the decider and the floor vectors per type. That
    table is the reason this stage can be per-target at all: it is the catalogue's own statement of which vector decides
    on which type, not a second opinion invented here."""
    text = read(os.path.join(root, OSINT))
    out = {"vectors": {}, "yields": {}, "by_type": {}, "never": ""}
    # Two tables in this file start a row with an R id: the vector table in section 2 and the sources list in section 9.
    # Only the first one is the catalogue; reading the whole file let the sources list overwrite the vectors' own titles.
    def section(head, nxt):
        m = re.search(r"^%s.*?(?=^%s|\Z)" % (re.escape(head), re.escape(nxt)), text, re.S | re.M)
        return m.group(0) if m else ""
    vectors_block = section("## 2. The vector table", "## 3. The vector sheets")
    types_block = section("## 5. How a lane runs this file", "## 6. What a vector must never produce")
    for line in vectors_block.splitlines():
        m = re.match(r"^\|\s*(R\d+)\s*\|(.*)$", line)
        if m:
            c = [x.strip() for x in m.group(2).split("|")]
            out["vectors"][m.group(1)] = {"title": c[0], "reach": c[1] if len(c) > 1 else "",
                                          "cost": c[2] if len(c) > 2 else "", "fp": c[3] if len(c) > 3 else "",
                                          "legal": c[4] if len(c) > 4 else "", "types": c[5] if len(c) > 5 else ""}
    for line in types_block.splitlines():
        m = re.match(r"^\|\s*(W\d)\s*\|(.*)$", line)
        if m:
            c = [x.strip() for x in m.group(2).split("|")]
            out["by_type"][m.group(1)] = {"decider": re.findall(r"R\d+", c[0]) if c else [],
                                          "floors": re.findall(r"R\d+", c[1]) if len(c) > 1 else [],
                                          "why": c[2] if len(c) > 2 else ""}
    for block in re.split(r"(?m)^### ", text)[1:]:
        m = re.match(r"(R\d+): (.+)", block)
        if not m:
            continue
        y = re.search(r"\*\*Yields\.\*\*\s*(.+?)(?=\s*\*\*Cost)", block, re.S)
        if y:
            out["yields"][m.group(1)] = re.sub(r"\s+", " ", y.group(1)).strip()
    m = re.search(r"\*\*Never:\*\*\s*(.+?)(?=\n)", text)
    if m:
        out["never"] = re.sub(r"\s+", " ", m.group(1)).strip()
    return out


def recon_record(root, slug):
    """What the target's own recon folder holds, in the shape the stage writes: one page per source, dated."""
    d = os.path.join(root, RECON_DIR % slug)
    if not os.path.isdir(d):
        return {"files": 0, "top": 0, "pages": []}
    names = [n for n in os.listdir(d) if os.path.isfile(os.path.join(d, n))]
    deep = sum(len(f) for _r, _d, f in os.walk(d))
    return {"files": deep, "top": len(names), "pages": sorted(n for n in names if RUN_PAGE.match(n))}


def slug_words(text, n=4):
    return "-".join(re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).split()[:n])


def parked_banner(profile):
    """A target the owner has closed reads as closed at the top of its plan. The plan and the profile stay in the tree,
    because the next lane's question is why it went quiet, and the answer belongs where the plan is."""
    p = profile.get("parked") or {}
    if not p:
        return []
    who = "Parked on %s" % p.get("on", "a date nobody recorded")
    if p.get("by"):
        who += ", by %s" % p["by"]
    if p.get("source"):
        who += "; source: %s" % p["source"]
    return ["**PARKED - do not open this target.** %s" % re.sub(r"\s+", " ", p.get("reason", "")).strip(), "",
            who + ". The profile and this plan stay so that the reason is in the tree rather than in someone's memory, "
                  "and nothing below is to be run."]


def recon_stage(root, slug, profile, types, recon, scope, structure):
    """The stage before the first path: what to enumerate, from which source, what the output is worth, and where the
    page lands. The order is the playbook's own, and which technique leads is the playbook's own discriminator applied
    to this target's host list, not to its type."""
    wid = profile["type"]
    t = types.get(wid, {})
    record = recon_record(root, slug)
    hosts = list((scope or {}).get("in_scope_hosts") or [])
    wildcard = [h for h in hosts if h.startswith("*.")]
    L = []
    L.append("## 1. Recon, before the first path")
    L.append("")
    if record["pages"]:
        L.append("**Readiness: READY.** `%s` holds %d file(s) and %d run page(s) in the shape this stage writes."
                 % (RECON_DIR % slug, record["files"], len(record["pages"])))
    else:
        L.append("**Readiness: NOT READY.** `%s` holds %d file(s) (%d at its top level) and not one run page in the shape "
                 "this stage writes, `<date>-<source>.md`. `scripts/target-recon.py` is the gate that reads this line: it "
                 "reds a programme that holds a plan and no run page, and `scripts/target_recon_allow.txt` carries "
                 "the ones counted as debt on the day the rule was written. The paths below are a plan, not a hunt."
                 % (RECON_DIR % slug, record["files"], record["top"]))
    L.append("")
    if recon["pays"].get(wid):
        L.append("**Where recon pays on this type (`%s` section 3):** %s" % (RECON, recon["pays"][wid]))
    else:
        buys = ["%s - %s" % (p[0], p[2]) for p in sorted(t.get("phases", [])) if p[0].startswith(("P1", "P2"))]
        L.append("**Where recon pays on this type:** `%s` section 3 does not name %s, so this comes from "
                 "`_shared/METHOD-LAYER.md`'s own rows for the type: %s." % (RECON, wid, "; ".join(buys) or "no P1/P2 row"))
    L.append("")
    if recon["discriminator"]:
        L.append("**Which technique leads, by the playbook's own discriminator:** %s This target: `programmes/%s/scope.json` "
                 "lists %d host(s), %d of them wildcard%s%s, so the lead is **%s**."
                 % (recon["discriminator"], slug, len(hosts), len(wildcard), "" if len(wildcard) == 1 else "s",
                    (" (" + ", ".join(wildcard[:4]) + ")") if wildcard else "",
                    "T-a, the passive aggregation" if wildcard else "T-b and T-d, the archive and the third-party mentions"))
        L.append("")
    pages = {"T-a": "certspotter", "T-b": "archived-js", "T-c": "active-crawl", "T-d": "code-search"}
    tools = {"T-a": "certspotter (the estate's CT source) and subdomain enumeration (subfinder: 621 names in 43 seconds, "
                     "`programmes/CAPABILITY-GAPS.md` row 10)",
             "T-b": "`gau` and `waybackurls`, plus the app's own bundles and `.map` files",
             "T-c": "`katana` or `amass`, only inside the programme's rate rules",
             "T-d": "GitHub code search, public API workspaces, CI logs, package registries"}
    L.append("| technique | the sources, and the estate's tool | what it produces | what it does not prove | the run page |")
    L.append("| --- | --- | --- | --- | --- |")
    # The playbook's own order is section 6's (T-a to the dated snapshot, then T-b, then T-d, then T-c last), and its
    # own discriminator in section 5 makes T-b and T-d the first hour when the scope is a named list rather than a
    # wildcard. So the table is in the order this target runs them, and the line above says which rule set it.
    order = ("T-a", "T-b", "T-d", "T-c") if wildcard else ("T-b", "T-d", "T-a", "T-c")
    for tid in order:
        tech = recon["techniques"].get(tid)
        if not tech:
            continue
        L.append("| **%s %s** - %s | %s | %s (%s) | %s | `%s` |"
                 % (tid, tech["name"], tech["what"], tools.get(tid, ""), clip(tech["evidence"], 240), tech["cost"],
                    clip(tech["fp"], 240), os.path.join(RECON_DIR % slug, "<date>-%s.md" % pages[tid])))
    L.append("| **app-js** (1h) | the application's own JavaScript, read as it is served, plus every route it calls | "
             "the endpoints, operations and identifiers the app itself uses, one row each | that a route is reachable "
             "without a session, or that the role behind it is the one you hold | `%s` |"
             % os.path.join(RECON_DIR % slug, "<date>-app-js.md"))
    L.append("| **structure** (`scripts/target-structure.py --write`) | the six parts the estate holds for a target | "
             "`_shared/TARGET-STRUCTURE.md` rows for scope, endpoints, js, services, flows, attempts | that any of the "
             "parts is complete: it counts what is on disk, not what the target has | `_shared/TARGET-STRUCTURE.md` |")
    L.append("")
    if structure:
        have = [k for k, v in structure.items() if v[0] == "yes"]
        miss = [k for k, v in structure.items() if v[0] != "yes"]
        L.append("This target holds %d of the six parts (held: %s; missing: %s), and a missing part is a run this stage "
                 "has not done, not a hole in the plan." % (len(have), ", ".join(have) or "none", ", ".join(miss) or "none"))
        L.append("")
    if recon["order"]:
        order = recon["order"].split("This order is METHOD-LAYER")[0].strip()
        L.append("**The order, from the playbook (%s section 6):** %s%s"
                 % (RECON, order, "" if wid == "W1" else " On this type the discriminator above moves the first hour, and "
                    "the table is already in the order this target runs it."))
        L.append("")
    if recon["control"]:
        L.append("**Two answers before any list is trusted (section 7):** %s" % clip(recon["control"], 460))
        L.append("")
    if recon["oracle"]:
        L.append("**What counts as evidence (section 8):** %s" % clip(recon["oracle"], 460))
        L.append("")
    if t.get("Skipped on purpose"):
        L.append("**What the type does not recon:** %s" % t["Skipped on purpose"])
        L.append("")
    return L


def osint_stage(root, slug, profile, osint):
    """The stage outside the product: the vectors the catalogue assigns to this type, then the items the owner named
    that the catalogue does not carry, each with what it would change about the hunt and the file it lands in."""
    wid = profile["type"]
    by = osint["by_type"].get(wid) or {}
    L = []
    L.append("## 2. OSINT, outside the product")
    L.append("")
    if by:
        L.append("**Decider and floors on this type (`%s` section 5):** decider %s; floors %s. Why that one: %s"
                 % (OSINT, ", ".join("`%s`" % i for i in by["decider"]) or "none named",
                    ", ".join("`%s`" % i for i in by["floors"]) or "none named", by["why"]))
    else:
        L.append("**`%s` section 5 names no vectors for %s**, so nothing here is grounded and the stage is empty on "
                 "purpose." % (OSINT, wid))
    L.append("")
    ids = list(dict.fromkeys(list(by.get("decider") or []) + list(by.get("floors") or [])))
    if ids:
        L.append("| vector | what it yields | cost | FP | legal | the run page |")
        L.append("| --- | --- | --- | --- | --- | --- |")
        for rid in ids:
            v = osint["vectors"].get(rid)
            if not v:
                continue
            L.append("| **%s** %s | %s | %s | %s | %s | `%s` |"
                     % (rid, v["title"], clip(osint["yields"].get(rid, ""), 240), v["cost"], v["fp"], v["legal"],
                        os.path.join(RECON_DIR % slug, "<date>-%s-%s.md" % (rid.lower(), slug_words(v["title"], 3)))))
        L.append("")
    L.append("**Named by the owner on 2026-12-09, and not carried by the catalogue.** Three of the five have no vector "
             "in `%s`, and this plan says so instead of dressing them as one:" % OSINT)
    L.append("")
    L.append("- **The programme's own disclosed reports and hacktivity.** No vector owns it. What it would change: the "
             "class a lane can still claim and the shape the programme's own triagers already accept, which is the "
             "duplicate screen's first source. Lands in `%s`."
             % os.path.join(RECON_DIR % slug, "<date>-hacktivity.md"))
    L.append("- **The vendor's changelog and advisories.** No vector owns it, because it is P2's contract rather than "
             "recon; the estate holds `_shared/CVE-LEDGER.md` and `scripts/zt_cve.py` for it. What it would change: "
             "which versions are already fixed and which advisory the target has not shipped. Lands in `%s`."
             % os.path.join(RECON_DIR % slug, "<date>-changelog.md"))
    L.append("- **The framework and the version in use.** No vector owns it; on a code-reading type it comes from the "
             "bundles R1 collects, and on a package or plugin type from the version the registry serves. What it would "
             "change: every row whose precondition names a version. Lands in `%s`."
             % os.path.join(RECON_DIR % slug, "<date>-stack.md"))
    L.append("- **Public repos and job posts that name the stack.** `R5` and `R17` own it, and it is in the table above "
             "wherever the type takes them. What it would change: internal hostnames, the SDK's real base paths, and "
             "which framework the build prints.")
    L.append("- **Staff and support surfaces.** `R12` owns the public trackers and help centres, `R17` the staff. What "
             "it would change: the vocabulary the internal systems use, and which team owns the surface being tested.")
    L.append("")
    if osint["never"]:
        L.append("**Never (section 5):** %s" % osint["never"])
        L.append("")
    return L


# ---------------------------------------------------------------- the assembly

def emit(root, slug, profile, types, caps, rows, falsifiers, attempts, stage, structure, scope, links,
         recon, osint):
    paths, cands, t = choose_paths(types, caps, rows, falsifiers, slug, profile)
    wid = profile["type"]
    plan = {"slug": slug, "type": wid, "title": t["title"], "paths": paths, "parked": bool(profile.get("parked"))}
    by_row = {}
    for a in attempts:
        if a["row"]:
            by_row.setdefault(a["row"], a)

    hours_by_phase = {}
    for p in paths:
        hours_by_phase[p["phase"]] = hours_by_phase.get(p["phase"], 0) + 1
    path_hours = {}
    for p in paths:
        path_hours[id(p)] = round(p["budget"] / 100.0 * HOURS / hours_by_phase[p["phase"]], 1)

    L = []
    L.append("# Attack plan - `%s`, assembled from the tree" % slug)
    L.append("")
    L.append("**Generated by `scripts/target-plan.py` from `_knowledge/targets/%s/PROFILE.json` and the files named "
             "below. Do not edit: `python3 scripts/target-plan.py --check` proves this file still matches the tree, and "
             "`--write` regenerates it.**" % slug)
    L.append("")
    L.append("**Where this sits:** it is the machine half of `_shared/PLAN.md` step 5 and of the `## Attack plan` "
             "section of `programmes/%s/TARGET-ANALYSIS.md`. The lifecycle, the day's target and the seven steps are "
             "that file's; this one says which paths the library, the chain and the tools point at for this target, "
             "and it is regenerated rather than written." % slug)
    L.append("")
    L.append("**Type: %s - %s.** Decided by `%s`%s."
             % (wid, t["title"], profile["type_source"],
                " (question %s of METHOD-LAYER section 1)" % profile["type_question"] if profile.get("type_question") else ""))
    L.append("")
    L.append("> %s" % re.sub(r"\s+", " ", profile["type_reason"]).strip())
    L.append("")
    if profile.get("type_note"):
        L.append("%s" % re.sub(r"\s+", " ", profile["type_note"]).strip())
        L.append("")
    banner = parked_banner(profile)
    if banner:
        L.extend(banner)
        L.append("")
    if scope:
        hosts = ", ".join(scope.get("in_scope_hosts") or []) or "(no host list)"
        L.append("**Scope, from `programmes/%s/scope.json`:** %d asset row(s), read %s. In scope: %s."
                 % (slug, len(scope.get("assets") or []), scope.get("read_on") or "undated", hosts))
    else:
        L.append("**Scope:** `programmes/%s/scope.json` is not in the tree, so this plan cannot say what the programme "
                 "pays for. That is P0 unread." % slug)
    L.append("")
    if structure:
        have = [k for k, v in structure.items() if v[0] == "yes"]
        miss = [k for k, v in structure.items() if v[0] != "yes"]
        L.append("**Structure held:** %d of %d parts. Held: %s. Missing: %s."
                 % (len(have), len(structure), ", ".join(have) or "none", ", ".join(miss) or "none"))
    else:
        L.append("**Structure held:** `_shared/TARGET-STRUCTURE.md` has no block for `%s`, so nothing here is known "
                 "about what the estate holds on it." % slug)
    L.append("")
    L.append("**Ledger stage:** %s" % (stage or "no `_knowledge/targets/%s/PIPELINE.md`, so the target has not entered "
                                         "the pipeline and this plan is a reading, not a hunt" % slug))
    L.append("")
    L.append("**Attempts already written:** %d." % len(attempts))
    L.append("")
    L.append("**Surfaces this target's profile names:** %s." % ", ".join("`%s`" % s for s in profile["surfaces"]))
    if profile.get("surfaces_note"):
        L.append("")
        L.append("%s" % re.sub(r"\s+", " ", profile["surfaces_note"]).strip())
    L.append("")

    L.extend(recon_stage(root, slug, profile, types, recon, scope, structure))
    L.extend(osint_stage(root, slug, profile, osint))

    L.append("## 3. The paths, in order")
    L.append("")
    L.append("Two or three paths at most (`82943546`: \"هيختاروا بقى مسار مسارين أو ثلاثة بالكتير\", two or three paths and "
             "work them to the end), because a lane handed the whole library reads none of it. The order is the type's "
             "own: %s takes %d%% of the first %d hours, and the paths under it are the surfaces this target has from "
             "that phase. Each row carries the sentence that closes it."
             % (t["decider"] or "the decider phase",
                next((b for ph, b, _x in t["phases"] if (t["decider"] or "") and ph.startswith(t["decider"])), 0),
                HOURS))
    L.append("")
    for i, p in enumerate(paths, 1):
        L.append("### Path %d - %s: %s (%s of the first %d hours)" % (i, p["phase"], p["surface"], path_hours[id(p)], HOURS))
        L.append("")
        why = ["the type puts %d%% of the budget in %s" % (p["budget"], p["phase"])]
        if p["decider"]:
            why.append("and %s is the phase that decides the money on this type" % p["phase"])
        why.append("%d of this surface's %d row(s) are unmeasured on `%s`" % (p["open"], p["open"] + len(p["closed"]), slug))
        if p["top"][0]:
            why.append("the first rows are the ones the type's class focus names")
        L.append("*Why this path:* %s." % "; ".join(why))
        L.append("")
        L.append("*What the hours buy:* %s" % p["buys"])
        L.append("")
        for c in p["rows"]:
            r = c["row"]
            L.append("- **`%s`** - %s" % (r["id"], first_sentence(r["primitive"], 240)))
            L.append("  - falsifier: %s" % first_sentence(c["falsifier"], 300))
            L.append("  - shape: %s" % first_sentence(r["shape"], 220))
            L.append("  - row `%s`, class `%s`, provenance `%s`%s"
                     % (r["file"], r["family"], r["provenance"],
                        "; attempt on file: `%s`" % by_row[r["id"]]["file"] if r["id"] in by_row else ""))
        if p["open"] > len(p["rows"]):
            L.append("")
            L.append("*%d more row(s) sit under this surface in the index and are not named here: the three above are "
                     "the first by the type's class focus, then by whether the row's shape is a request.*"
                     % (p["open"] - len(p["rows"])))
        if p["closed"]:
            L.append("")
            L.append("*Closed on this target, do not re-run without a reason:* " +
                     "; ".join("`%s` - %s" % (c["row"]["id"], first_sentence(c["row"]["result"] or c["row"]["tested"], 120))
                               for c in p["closed"][:6]))
        L.append("")
        tools = TOOLS.get(p["phase"][:2], [])
        if tools:
            L.append("*Tools:* " + "; ".join("`%s` (%s, `%s`)" % (n, w, path) for n, path, w in tools))
            L.append("")

    L.append("## 4. What was not taken, and why")
    L.append("")
    taken = {(p["phase"], p["surface"]) for p in paths}
    left = [c for c in cands if (c["phase"], c["surface"]) not in taken]
    L.append("The other surfaces this target's profile names, by the rows they would add. They are in the index and one "
             "of them is the next path when a path above closes:")
    L.append("")
    if left:
        L.append("| phase | surface | rows open on this target | the first row it would start with |")
        L.append("| --- | --- | --- | --- |")
        for c in left[:12]:
            L.append("| %s | %s | %d | `%s` |" % (c["phase"], c["surface"], c["open"], c["rows"][0]["row"]["id"]))
    else:
        L.append("Nothing: every surface the profile names is in the paths above.")
    L.append("")
    L.append("The rows in the library this plan does not name at all are the ones under surfaces the profile does not "
             "list for this target. They are not missing and they are not closed; the index is where they live, and a "
             "surface gets added to `PROFILE.json` when the target's own scope puts it in front of a lane.")
    L.append("")

    L.append("## 5. The harness links that apply")
    L.append("")
    L.append("From `_shared/harness-links.json`, the chain as data. A link passes only when it produced its artifact; an "
             "exit zero that wrote nothing is the failure the chain records as `EMPTY`.")
    L.append("")
    if links:
        L.append("| link | command | passes when |")
        L.append("| --- | --- | --- |")
        for name, command, artifact in links:
            L.append("| %s | `%s` | %s |" % (name, command or "no command", artifact or "no artifact named"))
    else:
        L.append("`_shared/harness-links.json` is not in the tree, so no link can be named here.")
    L.append("")
    L.append("Before an attempt file is written, the gates that judge it: `python3 scripts/zt_bind.py --strict` (every "
             "attempt bound to a primitive and a surface), `python3 scripts/knowledge-return.py --write` (its verdict "
             "landed in the row it cites), `python3 scripts/knowledge-lint.py --gate`, "
             "`python3 scripts/finding-cite.py --gate`, and `python3 scripts/target-analysis.py --strict`.")
    L.append("")

    L.append("## 6. What this plan will not guess")
    L.append("")
    guesses = []
    if structure:
        for part in ("endpoints", "js", "services", "flows"):
            if structure.get(part, ("no",))[0] != "yes":
                guesses.append("**%s is missing from the estate.** %s" % (part, {
                    "endpoints": "P1 has nothing to check a fetch against, and a P5 path has no request to mutate "
                                 "until one lands (`scripts/zt_fetch.py`, link 1).",
                    "js": "a P6 path cannot read a bundle the estate has not fetched; on this type that is the "
                          "decider's own input.",
                    "services": "there is no system map, so nothing here says which service talks to which.",
                    "flows": "there are no flow pairs, so no call-then-read-back pair is named for P4.",
                }.get(part, "the estate holds no file for it.")))
    if not scope:
        guesses.append("**P0 is unread:** there is no `scope.json`, so the exclusions that kill a class before the code "
                       "is read are not in this plan.")
    if not stage:
        guesses.append("**No ledger:** `_knowledge/targets/%s/PIPELINE.md` does not exist, so which stage this target "
                       "is in is unknown and the plan cannot say what has to be true before it moves." % slug)
    if wid == "W2":
        guesses.append("**The second identity is the blocker on this type, not the browser** (METHOD-LAYER W2, fix 1): "
                       "a cross-tenant read needs two sessions in one verified run. `_shared/ACCOUNTS.md` is where the "
                       "estate records which identities it holds; a path above that needs two is a manual replay until "
                       "that pair exists, and the attempt file has to say so.")
    if t.get("Skipped on purpose"):
        guesses.append("**Skipped by the type, not by this target:** %s" % t["Skipped on purpose"])
    if t.get("Abandon numbers"):
        guesses.append("**Abandon numbers, from the base:** %s" % t["Abandon numbers"])
    if t.get("Evidence gates"):
        guesses.append("**Evidence the type requires before a path can close:** %s" % t["Evidence gates"])
    guesses.append("**What is this target's here, and what is the library's.** The rows under a surface are techniques, "
                   "and the technique set is the same for every target of a type: two W2 targets can be handed the same "
                   "three rows under the same surface. What changes per target, and what this plan therefore carries, is "
                   "which surfaces the profile puts in scope, which phase owns them, which rows are already closed on "
                   "this target, what the estate holds for it, and which identities exist to prove it. A plan that "
                   "claimed more than that would be dressing the library up as a target analysis.")
    if not guesses:
        guesses.append("Nothing is missing that this script can see; every part it reads is in the tree.")
    for g in guesses:
        L.append("- %s" % g)
    L.append("")

    if t.get("First day"):
        L.append("## 7. The type's first day, from the base")
        L.append("")
        L.append("The base's own order for the first day on this type. Where it names a phase, this plan's path for "
                 "that phase is above it.")
        L.append("")
        for i, step in enumerate(t["First day"], 1):
            L.append("%d. %s" % (i, step))
        L.append("")

    # The report rules. Last, because they bind the write-up rather than the work: a lane reads the paths first and
    # this section is what stops it writing a report the programme will not read.
    rules = profile.get("report_rules") or {}
    n = 6 if t.get("First day") else 5
    L.append("## %d. The report this programme accepts" % n)
    L.append("")
    L.append("These bind the write-up, not the work. A finding the programme will not read is a finding that cannot be "
             "filed, whatever the evidence behind it, and the form is refused before the finding is judged. Each value "
             "below is quoted from the programme's own pages by `_knowledge/targets/%s/PROFILE.json`, and the source "
             "beside it is the file the quote is in, checked byte for byte by `--check`. A row reading UNMEASURED is a "
             "rule this tree has not read; a row reading silent is a page that was read and states nothing, dated. "
             "Neither is a rule the programme does not have." % slug)
    L.append("")
    L.append("| what the programme requires | what its pages say | where it says so |")
    L.append("| --- | --- | --- |")
    read_rules, silent_rules, unread = [], [], []
    for key, label, _question in REPORT_RULES:
        spec = rules.get(key) or {}
        value = re.sub(r"\s+", " ", (spec.get("value") or "")).strip()
        silent = re.sub(r"\s+", " ", (spec.get("silent") or "")).strip()
        esc = lambda t: t.replace("|", "\\|")
        if value:
            read_rules.append(label)
            L.append("| %s | \"%s\" | `%s` |" % (label, esc(value), spec.get("source")))
        elif silent:
            silent_rules.append(label)
            L.append("| %s | *silent, read %s:* \"%s\" | `%s` |"
                     % (label, spec.get("read_on"), esc(silent), spec.get("source")))
        else:
            unread.append(label)
            L.append("| %s | UNMEASURED | - |" % label)
    L.append("")
    if profile.get("report_rules_note"):
        L.append("")
        L.append("%s" % re.sub(r"\s+", " ", profile["report_rules_note"]).strip())
    L.append("")
    L.append("*Of the five: %d read from the programme's own pages, %d where the page was read and states nothing, %d "
             "this tree has not read.* A silent row is a reading - the page was opened on the date beside it and the "
             "sentence quoted is what it says instead of the rule - and it is a different fact from an unread one, "
             "which is a page nobody here has looked at." % (len(read_rules), len(silent_rules), len(unread)))
    L.append("")
    if unread:
        L.append("*UNMEASURED, and what it means:* %s. This tree has not read the programme's pages for that rule, so "
                 "the plan cannot say whether the programme requires it. Read the page and record what it says in "
                 "`PROFILE.json` - the rule, or the sentence that shows it states none - before the first report is "
                 "written: a report filed on an unread rule is filed on a guess, and the guess is the programme's to "
                 "reject." % ", ".join(unread))
        L.append("")
    if read_rules or silent_rules:
        L.append("*What it costs to ignore this section:* a report that does not meet a rule above is one the programme "
                 "can refuse on its form, which is the failure this section exists to show before the work is written "
                 "up, and a silence is not permission - it is the absence of a stated rule, recorded so that a lane "
                 "reading this plan knows the page was opened rather than assuming either way.")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n", plan


# ---------------------------------------------------------------- the modes

def build(root, slugs=None):
    types = read_types(root)
    caps = read_capabilities(root)
    rows = read_rows(root)
    falsifiers = read_falsifiers(root)
    links = read_links(root)
    recon = read_recon(root)
    osint = read_osint(root)
    if slugs is None:
        slugs = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(root, PROFILE % "*")))
    plans = {}
    for slug in slugs:
        profile = read_profile(root, slug)
        text, plan = emit(root, slug, profile, types, caps, rows, falsifiers, read_attempts(root, slug),
                          read_stage(root, slug), read_structure(root, slug), read_scope(root, slug), links,
                          recon, osint)
        plans[slug] = {"text": text, "plan": plan}
    return plans


def distinct(plans):
    bad, slugs = [], sorted(plans)
    for i, a in enumerate(slugs):
        for b in slugs[i + 1:]:
            if fingerprint(plans[a]["plan"]) == fingerprint(plans[b]["plan"]):
                bad.append((a, b))
    return bad


def tool_check(root):
    for phase, tools in sorted(TOOLS.items()):
        for name, path, _what in tools:
            if not os.path.exists(os.path.join(root, path)):
                return "phase %s names %s at %s, which is not in the tree" % (phase, name, path)
    return None


def prove(root):
    """The refusals first, then the tree: a check that has never been seen to refuse is a claim."""
    ok, cases = 0, []

    def check(label, want, got):
        nonlocal ok
        good = want == got
        ok += good
        cases.append(label)
        print("%s  %s" % ("PASS" if good else "FAIL", label))

    types = read_types(root)
    caps = read_capabilities(root)
    rows = read_rows(root)
    falsifiers = read_falsifiers(root)
    links = read_links(root)
    slugs = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(root, PROFILE % "*")))
    if not slugs:
        print("target-plan/1  NOT MEASURABLE  no PROFILE.json in this tree")
        return 2
    prof = json.loads(read(os.path.join(root, PROFILE % slugs[0])))

    # The cases below judge the rule, so their subject has to be theirs: a surface this file groups itself, and a
    # capability set that holds it. Until 2026-12-10 they inherited the first profile in the tree (ably) and the real
    # `_knowledge/CAPABILITIES.md`, so when that index stopped grouping ably's Control API surface the proof case died
    # inside choose_paths with a refusal about ably's rows - a case testing the tree, not the rule, and red for a
    # reason that had nothing to do with what it asserts.
    FIXTURE_SURFACE = "the fixture surface, grouped by this file and not by the tree"
    fixture_caps = dict(caps)
    fixture_caps[FIXTURE_SURFACE] = [("C1", "a row this case invents")]
    fixture_prof = dict(prof, surfaces=[FIXTURE_SURFACE])

    def refusal(fn):
        try:
            fn()
        except Refused as exc:
            return str(exc)
        return None

    msg = refusal(lambda: choose_paths(types, caps, rows, falsifiers, slugs[0], dict(prof, type="W9")))
    check("a profile whose type is not one of the six refuses, and names them", True,
          bool(msg) and "W9" in msg and "W1" in msg)

    import tempfile
    bad = dict(prof, type_reason="the sentence nobody wrote in that file")
    tmp = tempfile.mkdtemp(prefix="target-plan-prove-")
    os.makedirs(os.path.join(tmp, "_knowledge", "targets", slugs[0]))
    os.makedirs(os.path.dirname(os.path.join(tmp, prof["type_source"])) or tmp, exist_ok=True)
    with open(os.path.join(tmp, prof["type_source"]), "w", encoding="utf-8") as fh:
        fh.write("a scope page that says none of the things the profile quotes\n")
    with open(os.path.join(tmp, "_knowledge", "targets", slugs[0], "PROFILE.json"), "w", encoding="utf-8") as fh:
        json.dump(bad, fh)
    msg = refusal(lambda: read_profile(tmp, slugs[0]))
    check("a type whose deciding sentence is not in the source refuses", True, bool(msg) and "byte for byte" in msg)

    msg = refusal(lambda: choose_paths(types, caps, rows, falsifiers, slugs[0],
                                       dict(prof, surfaces=["a surface the index does not group"])))
    check("a surface the capability index does not group refuses", True, bool(msg))

    keep = PHASE_CAPABILITIES["P4"]
    PHASE_CAPABILITIES["P4"] = keep + ["a surface the index does not group"]
    try:
        msg = refusal(lambda: choose_paths(types, caps, rows, falsifiers, slugs[0], prof))
    finally:
        PHASE_CAPABILITIES["P4"] = keep
    check("a phase table naming a surface the index does not group refuses", True, bool(msg))

    fake = dict(fixture_caps)
    fake[FIXTURE_SURFACE] = fixture_caps[FIXTURE_SURFACE] + [("C999", "not a row")]
    msg = refusal(lambda: choose_paths(types, fake, rows, falsifiers, slugs[0], fixture_prof))
    check("a capability naming a row no row file holds refuses", True, bool(msg) and "C999" in msg)

    # The report-rules section, four ways. A rule that was read has to appear with the file it came from; a profile
    # that states none has to print UNMEASURED in every row and say what that means; a rule whose sentence is not in
    # the file it names has to refuse, because that is the rule somebody typed from memory; and a key this script does
    # not know has to refuse too, because it would otherwise print as unread while reading as filled in.
    clause = ("Reports must be in the submitter's own words and must disclose any AI assistance used in producing "
              "them.")
    silence = "No disclosure timeline and no confidentiality clause beyond private submission."
    page = "The authenticated product is in scope.\n\n" + clause + "\n\n" + silence + "\n"

    def rules_fixture(report_rules=None):
        d = tempfile.mkdtemp(prefix="target-plan-rules-")
        os.makedirs(os.path.join(d, "_knowledge", "targets", "zz-rules"))
        os.makedirs(os.path.join(d, "programmes", "zz-rules"))
        with open(os.path.join(d, "programmes", "zz-rules", "scope.md"), "w", encoding="utf-8") as fh:
            fh.write(page)
        rprof = dict(prof, slug="zz-rules", type_source="programmes/zz-rules/scope.md",
                     type_reason="The authenticated product is in scope.", surfaces=[FIXTURE_SURFACE])
        rprof.pop("focus", None)
        rprof.pop("focus_source", None)
        rprof.pop("report_rules", None)
        if report_rules is not None:
            rprof["report_rules"] = report_rules
        with open(os.path.join(d, "_knowledge", "targets", "zz-rules", "PROFILE.json"), "w", encoding="utf-8") as fh:
            json.dump(rprof, fh)
        return d

    def rules_text(d):
        text, _p = emit(d, "zz-rules", read_profile(d, "zz-rules"), types, fixture_caps, rows, falsifiers, [],
                        None, None, None, links, read_recon(root), read_osint(root))
        return text

    d_rule = rules_fixture({"own_words": {"value": clause, "source": "programmes/zz-rules/scope.md"}})
    text_rule = rules_text(d_rule)
    check("a profile carrying a report rule prints the section with the rule quoted and the file it came from", True,
          "The report this programme accepts" in text_rule and clause in text_rule
          and "`programmes/zz-rules/scope.md`" in text_rule and "1 read from the programme's own pages" in text_rule
          and "4 this tree has not read" in text_rule)

    d_none = rules_fixture()
    text_none = rules_text(d_none)
    check("a profile carrying no report rule prints UNMEASURED in every row, and says what that means", True,
          text_none.count("| UNMEASURED | - |") == len(REPORT_RULES)
          and "This tree has not read the programme's pages for that rule" in text_none
          and "0 where the page was read and states nothing" in text_none)

    d_typo = rules_fixture({"nda": {"value": "a sentence nobody wrote in that page",
                                    "source": "programmes/zz-rules/scope.md"}})
    msg = refusal(lambda: read_profile(d_typo, "zz-rules"))
    check("a report rule whose sentence is not in the file it names refuses", True,
          bool(msg) and "byte for byte" in msg)

    # The third state: a page that was read and states nothing. It has to print as silent with the day it was read,
    # not as UNMEASURED, because those are the two facts the section exists to keep apart.
    d_silent = rules_fixture({"confidentiality_window": {"silent": silence, "read_on": "2026-12-09",
                                                         "source": "programmes/zz-rules/scope.md"}})
    text_silent = rules_text(d_silent)
    check("a page read and found silent prints as silent with the date it was read, not as UNMEASURED", True,
          ("*silent, read 2026-12-09:*" in text_silent and silence in text_silent
           and "| UNMEASURED | - |" in text_silent and text_silent.count("| UNMEASURED | - |") == len(REPORT_RULES) - 1
           and "1 where the page was read and states nothing" in text_silent))

    d_nodate = rules_fixture({"confidentiality_window": {"silent": silence,
                                                         "source": "programmes/zz-rules/scope.md"}})
    msg = refusal(lambda: read_profile(d_nodate, "zz-rules"))
    check("a silence recorded without the day it was read refuses", True, bool(msg) and "nobody has looked for" in msg)

    d_both = rules_fixture({"nda": {"value": clause, "silent": silence,
                                    "source": "programmes/zz-rules/scope.md"}})
    msg = refusal(lambda: read_profile(d_both, "zz-rules"))
    check("a rule carrying both a value and a silence refuses", True, bool(msg) and "cannot be both" in msg)

    d_key = rules_fixture({"ai_disclosur": {"value": clause, "source": "programmes/zz-rules/scope.md"}})
    msg = refusal(lambda: read_profile(d_key, "zz-rules"))
    check("a report rule key this script does not know refuses, and names the keys it does", True,
          bool(msg) and "ai_disclosur" in msg and "ai_disclosure" in msg)

    keep_tool = TOOLS["P4"]
    TOOLS["P4"] = keep_tool + [("a tool nobody installed", "tools/not-in-this-tree", "nothing")]
    try:
        msg = tool_check(root)
    finally:
        TOOLS["P4"] = keep_tool
    check("a tool whose path is not in the tree refuses", True, bool(msg))

    plans = build(root, slugs)
    check("no two targets' plans pick the same rows in the same order", True, distinct(plans) == [])
    twin = {"a": plans[slugs[0]], "b": plans[slugs[0]]}
    check("the template check itself can fail: two identical plans are refused", True, distinct(twin) != [])
    check("every plan names at most three paths and never more than two from one phase", True,
          all(len(p["plan"]["paths"]) <= MAX_PATHS and
              all(sum(1 for q in p["plan"]["paths"] if q["phase"] == r["phase"]) <= 2 for r in p["plan"]["paths"])
              for p in plans.values()))
    check("every row a plan names is a row the tree holds", True,
          all(c["row"]["file"] and os.path.exists(os.path.join(root, c["row"]["file"]))
              for p in plans.values() for q in p["plan"]["paths"] for c in q["rows"]))
    stale = [slug for slug, v in plans.items()
             if not os.path.exists(os.path.join(root, OUT % slug)) or read(os.path.join(root, OUT % slug)) != v["text"]]
    check("every plan on disk matches the tree it was assembled from", True, stale == [])

    recon = read_recon(root)
    osint = read_osint(root)
    structure = read_structure(root, slugs[0])

    def first_tech(text):
        m = re.search(r"^\| \*\*(T-[a-d]) ", text, re.M)
        return m.group(1) if m else None

    check("every plan carries the recon stage and the OSINT stage, both ahead of the first path", True,
          all("## 1. Recon, before the first path" in p["text"] and "## 2. OSINT, outside the product" in p["text"]
              and p["text"].index("## 1. Recon") < p["text"].index("## 3. The paths") for p in plans.values()))
    wild = "\n".join(recon_stage(root, slugs[0], prof, types, recon, {"in_scope_hosts": ["*.example.com"]}, structure))
    named = "\n".join(recon_stage(root, slugs[0], prof, types, recon, {"in_scope_hosts": ["www.example.com"]}, structure))
    check("the recon order follows the playbook's discriminator: a wildcard leads with T-a, a named list does not", True,
          first_tech(wild) == "T-a" and first_tech(named) is not None and first_tech(named) != "T-a")
    by = osint["by_type"].get(prof["type"]) or {}
    otext = "\n".join(osint_stage(root, slugs[0], prof, osint))
    check("the OSINT stage carries the catalogue's own decider and floor vectors for this type, and no invented one",
          True, bool(by) and all(("**%s**" % i) in otext for i in by["decider"] + by["floors"]))
    tmp2 = tempfile.mkdtemp(prefix="target-plan-recon-")
    os.makedirs(os.path.join(tmp2, RECON_DIR % "no-such-target"))
    empty = recon_record(tmp2, "no-such-target")
    os.makedirs(os.path.join(tmp2, RECON_DIR % "has-page"))
    open(os.path.join(tmp2, RECON_DIR % "has-page", "2026-12-09-certspotter.md"), "w", encoding="utf-8").close()
    full = recon_record(tmp2, "has-page")
    check("a target with no run page reads NOT READY, and one with a run page reads READY", True,
          empty["files"] == 0 and not empty["pages"] and full["files"] == 1 and len(full["pages"]) == 1)

    parked = [s for s in slugs if json.loads(read(os.path.join(root, PROFILE % s))).get("parked")]
    check("a parked profile carries its reason at the top of its plan, and an unmarked one carries nothing", True,
          parked_banner({"parked": {"reason": "closed for deposits", "on": "2026-12-09"}}) != []
          and parked_banner({}) == []
          and all("PARKED - do not open this target." in plans[s]["text"] for s in parked))

    print("target-plan/1  prove  %d/%d cases hold" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


# --- appended: the attempt route -------------------------------------------------
ATTEMPT_DOC = '''#!/usr/bin/env python3
# attempt-route: the header a new attempt must carry, and why each field is there.
'''

FINISHED_STATES = ("done", "closed-negative", "closed")


def queue_rows(root, slug):
    """(id, step, state, claimed_by) per row, in file order, from the programme's own QUEUE.md."""
    path = os.path.join(root, "programmes", slug, "QUEUE.md")
    if not os.path.isfile(path):
        return None
    rows = []
    for line in open(path, encoding="utf-8", errors="replace"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not cells[0].startswith("Q-"):
            continue
        rows.append({"id": cells[0], "step": cells[1], "state": cells[4], "claimed_by": cells[5]})
    return rows


def map_rows(root, slug):
    """(id, surface) per row of the programme's SYSTEM-MAP.md, or None when there is no map.

    The surface cell is the one the row is about, so it is what an asset is matched against. Reading the first row and
    calling it the attempt's row is what this replaces: `--step` wrote `map_row: I1` for every attempt whatever it was
    about, which is a wrong record that every gate accepts.
    """
    path = os.path.join(root, "programmes", slug, "SYSTEM-MAP.md")
    if not os.path.isfile(path):
        return None
    rows = []
    section = ""
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and re.match(r"^[A-Z]{1,2}\d+$", cells[0]):
            rows.append({"id": cells[0], "surface": cells[1] if len(cells) > 1 else "",
                         "surfaces_section": "surface" in section})
    return rows


def scoped_assets(root, slug):
    """The assets the programme's own scope.json says are in scope, or None when it holds no scope record."""
    path = os.path.join(root, "programmes", slug, "scope.json")
    if not os.path.isfile(path):
        return None
    try:
        rec = json.loads(read(path))
    except Exception:
        return None
    out = []
    for a in rec.get("assets") or []:
        covers = (a or {}).get("covers")
        if covers:
            out.append(covers.strip())
    for h in rec.get("in_scope_hosts") or []:
        if isinstance(h, str) and h.strip() and h.strip() not in out:
            out.append(h.strip())
    return out


def resolve_map_row(root, slug, asset, wanted):
    """The map row this attempt sits in, or a refusal naming what the tree does hold.

    `--map-row` names one and is checked against the map. Without it the asset decides: a row whose surface cell names
    the asset, when exactly one does. Two rows naming it is not a tie to break here - the file does not say which the
    attempt is about, and picking the first is the defect this replaces.
    """
    rows = map_rows(root, slug)
    if rows is None:
        if wanted:
            raise Refused("--map-row %s, and programmes/%s has no SYSTEM-MAP.md" % (wanted, slug))
        return ("map_missing: programmes/%s has no SYSTEM-MAP.md - this attempt is the reading that would fill its "
                "first rows" % slug)
    if not rows:
        raise Refused("programmes/%s/SYSTEM-MAP.md holds no row with an id, so an attempt has no row to cite" % slug)
    if wanted:
        hit = next((r for r in rows if r["id"] == wanted), None)
        if hit is None:
            raise Refused("--map-row %s is not a row in programmes/%s/SYSTEM-MAP.md (%s)"
                          % (wanted, slug, ", ".join(r["id"] for r in rows)))
        return "map_row: %s" % hit["id"]
    host = asset.lstrip("*.").lower()
    # Only the map's own surface rows describe a surface. A disagreement or gap row can name the same host in a
    # sentence about it, and reading that cell as a surface is how `www.ovh.com` came back as two candidates.
    pool = [r for r in rows if r["surfaces_section"]] or rows
    hits = [r for r in pool if host and host in r["surface"].lower()]
    if len(hits) == 1:
        return "map_row: %s" % hits[0]["id"]
    if not hits:
        raise Refused("no surface row in programmes/%s/SYSTEM-MAP.md names %s (%s); name the row with --map-row"
                      % (slug, asset, ", ".join(r["id"] for r in pool)))
    raise Refused("%s is named by %d surface rows of programmes/%s/SYSTEM-MAP.md (%s), and the map does not say which "
                  "this attempt is about; name one with --map-row"
                  % (asset, len(hits), slug, ", ".join(r["id"] for r in hits)))


def class_row_ids(root):
    """Every class row id the library holds, so `--class` is validated and never invented."""
    ids = set()
    base = os.path.join(root, "_knowledge", "classes")
    for dirpath, _dirs, files in os.walk(base):
        for name in files:
            if not name.endswith(".md"):
                continue
            for line in open(os.path.join(dirpath, name), encoding="utf-8", errors="replace"):
                m = re.match(r"^\|\s*([A-Z][A-Z-]*-[0-9]+|C\d+)\s*\|", line)
                if m:
                    ids.add(m.group(1))
    return ids


def emit_attempt(root, slug, klass, owner, date, step=None, asset="", map_row=""):
    """Write one attempt from the tree, or refuse and say which field could not be filled.

    The three fields the gates read are filled here rather than left to the lane: the queue step (the open head, from
    QUEUE.md), the map row or a declared missing map (from SYSTEM-MAP.md), and the class row (validated against
    _knowledge/classes/). A fourth, the lifecycle position, is written as a row in the programme's LIFECYCLE.md with
    the attempt named in its evidence cell and the status OPEN-PENDING, so the file the gates read names the attempt
    from the moment it exists. The lane replaces the status with its verdict; nothing here states one.
    """
    pdir = os.path.join(root, "programmes", slug)
    if not os.path.isdir(pdir):
        raise Refused("programmes/%s does not exist" % slug)
    rows = queue_rows(root, slug)
    if not rows:
        raise Refused("programmes/%s has no QUEUE.md or no Q- row, so there is no step to name" % slug)
    head = next((r for r in rows if r["state"] not in FINISHED_STATES), None)
    if head is None:
        raise Refused("every step in programmes/%s/QUEUE.md is finished, so an attempt would name no open step" % slug)
    # The step is the lane's to name, and the queue's own rule decides whether it may: a step that is not the head is
    # legal only when the attempt's own owner holds the claim. Without this the record allowed something the generator
    # could not write, and a lane that hit it hand-wrote its second attempt - which is what --check-attempt exists to
    # catch, so the route would have been bypassed.
    if step:
        row = next((r for r in rows if r["id"] == step), None)
        if row is None:
            raise Refused("%s is not a step in programmes/%s/QUEUE.md" % (step, slug))
        if row["state"] in FINISHED_STATES:
            raise Refused("%s is %s, and an attempt on a finished step proves nothing new" % (step, row["state"]))
        if step != head["id"] and row["claimed_by"] != owner:
            raise Refused("runs %s while the head is %s, and %s is claimed by %r, not by %r"
                          % (step, head["id"], step, row["claimed_by"], owner))
        head = row
    ids = class_row_ids(root)
    if klass not in ids:
        near = ", ".join(sorted(ids)[:4]) or "none"
        raise Refused("--class %s is not a row under _knowledge/classes/ (%s)" % (klass, near))
    assets = scoped_assets(root, slug)
    if not asset:
        raise Refused("--asset: the surface this attempt is about is the lane's to name, and it is what decides the map "
                      "row%s" % (" (%s)" % ", ".join(assets) if assets else ""))
    if assets is not None and asset not in assets:
        raise Refused("--asset %s is not an asset in programmes/%s/scope.json (%s)"
                      % (asset, slug, ", ".join(assets) or "none"))
    bind = resolve_map_row(root, slug, asset, map_row)
    step_slug = re.sub(r"[^a-z0-9]+", "-", head["step"].lower()).strip("-")[:40]
    name = "%s-%s.md" % (date, step_slug)
    rel = "programmes/%s/attempts/%s" % (slug, name)
    path = os.path.join(root, rel)
    if os.path.exists(path):
        raise Refused("%s already exists; two attempts do not share a name" % rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = (
        "%s\nprimitive: %s\nqueue: %s\ndate: %s\nasset: %s\nclass: %s\nlane: %s\nowner: %s\n\n"
        "# Attempt: %s - %s\n\n"
        "**What is being attempted.** The question this attempt answers, in one sentence.\n\n"
        "**Primitive, checked.** The row `%s` in `_knowledge/classes/`, and the line of it this attempt exercises.\n\n"
        "**Transport, named.** The requests, their count, the user agent, and what the programme's rules allow.\n\n"
        "**Result.** A table of request, status, bytes, and what came back.\n\n"
        "**What this does not establish.** The routes not tried, and why each would produce a false negative.\n\n"
        "**Counts.** Requests, hosts, and the statuses, with no account and no state change named.\n\n"
        "**Verdict.** Negative or positive, in one sentence, with the reason.\n"
        % (bind, klass, head["id"], date, asset, klass, head["claimed_by"] or "daily-attempts", owner, slug,
           head["step"], klass))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)
    life = os.path.join(pdir, "LIFECYCLE.md")
    if os.path.isfile(life):
        text = open(life, encoding="utf-8").read()
        nums = [int(n) for n in re.findall(r"^\|\s*(\d+)\s*\|", text, re.M)]
        n = (max(nums) + 1) if nums else 1
        row = ("| %d | %s | OPEN-PENDING %s | `attempts/%s`: not yet measured | The lane's own verdict | %s |\n"
               % (n, head["step"], date, name, head["claimed_by"] or "daily-attempts"))
        with open(life, "a", encoding="utf-8") as fh:
            fh.write(row)
    else:
        raise Refused("programmes/%s has no LIFECYCLE.md, so the attempt would have no row to sit in" % slug)
    return rel, head["id"], klass, bind



# --- the completion condition of the route ---------------------------------------
TEMPLATE_VERDICT = "Negative or positive, in one sentence, with the reason."
# The words a verdict uses when nothing was measured: the generator's own LIFECYCLE sentence, the placeholders a
# skeleton carries, and the shapes a lane writes when it has not run anything yet. Matched against the verdict as a
# whole rather than anywhere in it: `Negative, with the limit named: ... is UNMEASURED because ...` is a measured
# verdict that names its limit, and a gate that reds on one is worse than the hole it was built to close.
UNMEASURED_PHRASE = re.compile(
    r"\b(not yet measured|unmeasured|not measured|nothing measured|to be measured|not yet run|will be measured|"
    r"to be determined|tbd|tbc|pending|placeholder|n/a)\b", re.I)
UNMEASURED_ONLY_WORDS = set("""negative positive verdict no not yet measured unmeasured nothing to be tbd tbc pending
    placeholder n a reached and this is the attempt says so reason with in one sentence results result""".split())


# The words that say what a request actually carried. Two requests to the same host with different shapes are two
# different requests: on api.superdrug.com a create and a cart read answered 201 then 200 from a page on the brand's own
# site with `credentials: 'include'`, and 201 then 403 Akamai HTML without it, on two configs. The 403 was the missing
# cookie jar, not sign-in state and not reputation.
REQUEST_SHAPE = re.compile(
    r"\b(credential|credentials|cookie|cookies|jar|session token|same[- ]origin|origin|referer|header|headers|"
    r"content[- ]type|body|json|form[- ]encoded|user[- ]agent|preflight|cors)\b", re.I)
REFUSAL_IN_VERDICT = re.compile(r"\b(403|401|denied|refused|blocked|forbidden)\b", re.I)


def unmeasured_verdict(verdict):
    """True when the verdict's whole content is the statement that nothing was measured."""
    if re.match(r"^no verdict\b", verdict.strip(), re.I):
        return True
    if not UNMEASURED_PHRASE.search(verdict):
        return False
    words = re.findall(r"[a-z]+", verdict.lower())
    return bool(words) and all(w in UNMEASURED_ONLY_WORDS for w in words)
MEASURED_SECTIONS = ("**What is being attempted.**", "**Primitive, checked.**", "**Transport, named.**",
                     "**Result.**", "**What this does not establish.**", "**Counts.**", "**Verdict.**")


def incomplete(path, root="."):
    """Reasons an attempt is still the generator's skeleton rather than an attempt.

    A generator that produces a file the three gates accept and a reader can see is empty has moved the problem, not
    solved it. Two refusals, both about what the file says rather than what it names:

      * the Verdict paragraph is the template sentence, or absent;
      * a measurement section is a heading with nothing under it.
    """
    full = path if os.path.isabs(path) else os.path.join(root, path)
    if not os.path.isfile(full):
        return ["%s does not exist" % path]
    text = open(full, encoding="utf-8", errors="replace").read()
    why = []
    verdict = ""
    vline = 0
    # The verdict is a paragraph, not a line: a lane that wraps it would otherwise have half its sentence read, which
    # is how a refusal named on the second line went unseen.
    lines = text.splitlines()
    for n, line in enumerate(lines, 1):
        if line.strip().startswith("**Verdict.**"):
            vline = n
            first = line.strip()[len("**Verdict.**"):].strip()
            rest = []
            for nxt in lines[n:]:
                if not nxt.strip() or nxt.lstrip().startswith("**") or nxt.lstrip().startswith("#"):
                    break
                rest.append(nxt.strip())
            verdict = " ".join([first] + rest).strip()
            break
    if not verdict:
        why.append("no **Verdict.** paragraph")
    elif verdict == TEMPLATE_VERDICT:
        why.append("line %d: the **Verdict.** paragraph is still the template sentence" % vline)
    # A verdict says what the attempt established. `Not yet measured.` is the sentence this generator writes into the
    # LIFECYCLE row, so a lane can paste it into the verdict and the shape checks would all pass: the daily-attempts lane
    # proved that at 22:47 with a file whose Verdict read "Not yet measured." and this function returned COMPLETE. Shape
    # is not measurement, so an unmeasured verdict is refused by the words it uses, and the refusal names the line.
    elif unmeasured_verdict(verdict):
        why.append("line %d: the **Verdict.** reads %r, which says nothing was measured - a verdict is what the attempt "
                   "established, and this says it established nothing" % (vline, verdict[:60]))
    # A closure is a statement about a transport, not about a reply: `curl` answered 403 Access Denied on
    # api.savers.co.uk while the same requests from the cloud browser's page on www.savers.co.uk answered 201 and 200.
    # A verdict that says closed, refuted or negative without saying what was sent from where is not a closure.
    if verdict and re.search(r"\b(closed|refuted|negative)\b", verdict, re.I):
        i = text.find("**Transport, named.**")
        body = ""
        if i >= 0:
            rest = text[i + len("**Transport, named.**"):]
            stop = rest.find("\n\n**")
            body = (rest if stop < 0 else rest[:stop]).strip()
        client = re.search(r"\b(curl|wget|httpie|browser|chrome|cdp|har|page|session|fetch|requests)\b", body, re.I)
        context = re.search(r"\b(page|session|context|identity|cookie|account|anonymous|logged|browser)\b", body, re.I)
        if not body:
            why.append("line %d: the **Verdict.** says %r and there is no **Transport, named.** section, so nothing "
                       "says what was sent from where" % (vline, verdict[:40]))
        elif len(body.split()) < 8 or not client or not context:
            why.append("line %d: the **Verdict.** says %r and **Transport, named.** does not say what was sent from "
                       "where - name the client, the page or session it came from, and the identity it carried"
                       % (vline, verdict[:40]))
        # The second half of the same rule. Where the record already states the request shape a host needs, a refusal
        # sent with a different shape is not evidence about the host: from the API's own origin a cart POST answers 403
        # with a Spring Invalid CORS body, which looks exactly like a security refusal and is neither.
        elif REFUSAL_IN_VERDICT.search(verdict) and not REQUEST_SHAPE.search(body):
            why.append("line %d: the **Verdict.** records a refusal (%r) and **Transport, named.** does not name the "
                       "request shape it was sent with - a refusal from a client without the cookie jar, origin or "
                       "headers the host needs is not evidence about the host; name what the request carried"
                       % (vline, verdict[:40]))
    for head in MEASURED_SECTIONS:
        i = text.find(head)
        if i < 0:
            continue
        rest = text[i + len(head):]
        stop = rest.find("\n\n**")
        body = (rest if stop < 0 else rest[:stop]).strip()
        if not body:
            why.append("%s is a heading with nothing under it" % head)
    return why


def main(argv=None):
    ap = argparse.ArgumentParser(prog="target-plan")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--only", action="append", default=[])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help="write programmes/<slug>/ATTACK-PLAN.md")
    g.add_argument("--check", action="store_true", help="exit 1 if a plan no longer matches the tree")
    g.add_argument("--report", action="store_true", help="print what would be written, one line per target")
    g.add_argument("--prove", action="store_true", help="the refusal cases first, then the tree")
    g.add_argument("--attempt", metavar="SLUG", help="emit one attempt for this programme from the tree")
    g.add_argument("--check-attempt", metavar="PATH", help="refuse an attempt that is still the skeleton")
    ap.add_argument("--step", default="", help="the queue step this attempt runs; defaults to the open head")
    ap.add_argument("--class", dest="klass", default="", help="the class row the attempt exercises, validated")
    ap.add_argument("--owner", default="", help="the lane that will run it")
    ap.add_argument("--asset", default="", help="the asset the attempt is about; validated against the scope record")
    ap.add_argument("--map-row", dest="map_row", default="",
                    help="the SYSTEM-MAP row it sits in; derived from --asset when exactly one row names it")
    a = ap.parse_args(argv)
    root = a.repo

    if a.prove:
        return prove(root)

    if a.check_attempt:
        why = incomplete(a.check_attempt, root)
        if why:
            print("target-plan/1  REFUSED  %s" % a.check_attempt)
            for w in why:
                print("  %s" % w)
            return 1
        print("target-plan/1  COMPLETE  %s  every section carries its own words and the verdict is stated"
              % a.check_attempt)
        return 0

    if a.attempt:
        if not a.klass or not a.owner or not a.asset:
            print("target-plan/1  REFUSED  --attempt needs --class <row id>, --owner <lane> and --asset <name>: the "
                  "three fields the gates read are the step, the map row and the class row, and the asset is what "
                  "decides the map row")
            return 1
        import datetime as _dt
        try:
            rel, step, klass, bind = emit_attempt(root, a.attempt, a.klass, a.owner,
                                                 _dt.date.today().isoformat(), a.step or None,
                                                 asset=a.asset, map_row=a.map_row)
        except Refused as exc:
            print("target-plan/1  REFUSED  %s" % exc)
            return 1
        print("target-plan/1  WROTE  %s  (queue %s, class %s, %s)" % (rel, step, klass, bind))
        return 0

    try:
        missing = tool_check(root)
        if missing:
            raise Refused(missing)
        plans = build(root, a.only or None)
    except Refused as exc:
        print("target-plan/1  REFUSED  %s" % exc)
        return 1

    if not plans:
        print("target-plan/1  NOT MEASURABLE  no `_knowledge/targets/*/PROFILE.json` in this tree, so there is no target "
              "to plan: a plan with no type is the guess this script refuses")
        return 2

    twins = distinct(plans)
    stale, written = [], 0
    for slug, v in sorted(plans.items()):
        path = os.path.join(root, OUT % slug)
        now = read(path) if os.path.exists(path) else None
        state = "same" if now == v["text"] else ("stale" if now is not None else "absent")
        if a.write and state != "same":
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(v["text"])
            written += 1
        if state != "same":
            stale.append((slug, state))
        print("target-plan/1  %-8s %-22s type %-3s %d path(s): %s%s"
              % (state.upper(), slug, v["plan"]["type"], len(v["plan"]["paths"]),
                 "; ".join("%s/%s" % (p["phase"], p["surface"]) for p in v["plan"]["paths"]),
                 "  PARKED" if v["plan"].get("parked") else ""))

    if twins:
        print("target-plan/1  REFUSED  %s pick the same rows in the same order, so one of them is a template with a "
              "different name on it" % ", ".join("%s/%s" % t for t in twins))
        return 1
    if a.check and stale:
        print("target-plan/1  STALE  %d plan(s) no longer match the tree: %s; run --write"
              % (len(stale), ", ".join(s for s, _ in stale)))
        return 1
    if a.write:
        print("target-plan/1  WROTE  %d plan(s) of %d" % (written, len(plans)))
    print("target-plan/1  OK  %d target(s), none of them sharing a plan" % len(plans))
    return 0


if __name__ == "__main__":
    sys.exit(main())
