#!/usr/bin/env python3
"""skill-gate - a technique that restates what we already hold, or carries no procedure, is refused with the reason.

**The problem this closes.** The knowledge layer is only worth what it adds. Three failures make it worthless and all
three arrive as new files: a technique that restates a hypothesis class `scripts/zt_harness.py` already hunts (so a lane
that loads it does what it would have done anyway), a technique that restates a skill already in the registry (so the
library grows and nothing new is loadable), and a tip - a single named header or path with no sequence behind it - which
reads like a method, passes every check that looks at vocabulary, and leaves the lane exactly where it started. The
estate's answer to this shape is already written down - the duplicate prediction gate refuses a surface it cannot
describe, and the dupe gate refuses a filing with no record - and the rule there is the rule here: **the verdict is the
exit code, the reason is printed, and the gate is seen to fail before it is trusted.**

**The nine rules.** A candidate skill file is read with the same parser the loader uses, so the gate and the loader
cannot disagree about what a skill is.

  R1 no artefact      the primitive names nothing a lane can send. A restatement of a class reads like "test
                      authorisation by changing an object id"; it contains no path, parameter, header, status or
                      quoted literal, so the lane has no request to make. Refused, naming the class it restates.
  R2 class restated   the primitive's content words are covered by the class's own vocabulary in
                      `scripts/zt_harness.py` at 60% or more, and it carries no artefact either. Refused with the
                      class's name, so the author can see what the class already says.
  R3 duplicate skill  the primitive and signal share 45% or more of their content words with an existing skill.
                      Refused, naming the skill id and the file.
  R4 no provenance    the source, its URL or the date it was read is missing. A row whose source you cannot name does
                      not enter.
  R5 incomplete       any of the seven fields a skill must carry is missing, or `stages` names something outside S0-S6.
  R6 no procedure     the file carries fewer than three numbered steps. **This is the rule a tip fails.** A lane
                      refused four tips on its own judgement on 2026-12-15 - a metadata-credentials tip, an
                      X-Forwarded-Host tip, an Expect/417 probe, and a vendor glossary with an artefact attached - and
                      the gate admitted all four at 6% to 20% overlap, because every one of them names an artefact and
                      none of them is a method. A named header with no ordered steps is a tip.
  R7 over the cap     more than 900 words. A file that long is two skills or a document, and a cap is the only thing
                      that keeps a registry a lane reads in one sitting.
  R8 not one decision `decides` is more than one sentence, or longer than 240 characters. One skill settles one
                      decision; a skill that cannot say which decision it settles is two skills or none.
  R9 restates a move  the candidate's primitive and signal are already contained in an existing skill's at 40% or more,
                      or its `decides` and `falsifier` at 45% or more. **R3 catches a copy; this catches a restatement.**
                      The access lane reported five candidates that restated an admitted move and passed R3 at 13% to
                      28% overlap, and it was right about why: two skills for the same move, written by two people from
                      two sources, share less vocabulary than a copy does, so a threshold on symmetric overlap is
                      measuring the wrong thing. The measure here is containment - how much of the candidate is
                      already inside the existing skill - and the thresholds are set from measurement rather than
                      taste: across the 46 real skills the highest body containment is 0.33 and the highest decision
                      containment 0.36, while the five restatements land at 0.40 to 0.80 and 0.20 to 0.62. R3 stays at
                      45% and is not loosened or tightened.

  R10 same source     the candidate's `source_url` matches an existing skill's, and every backticked artefact in its
                      primitive is already in that skill's primitive. One paper can yield two methods - Tsai's parser
                      work gives a path matrix and an alias move, and Kettle's 'Cracking the lens' gives a routing ssrf
                      and a pingback correlation - so the test is same source AND no artefact of its own, never same
                      source alone. A candidate with no backticked artefact at all is left to R1, R3 and R9, because a
                      move may name its artefact as a status code. The refusal prints both ids, so a reader can judge
                      whether the two really are one method.

`--admit` runs the nine rules on one file and prints the verdict. `--check` runs them over the whole registry and calls
`scripts/skill-registry.py --check` so a file without its row is refused here too. `--prove` runs the refusal cases on a
temporary tree and then the control, because a green that has never been red is not evidence.

Usage:
  python3 scripts/skill-gate.py --repo . --admit _knowledge/skills/SK-014.md
  python3 scripts/skill-gate.py --repo . --check
  python3 scripts/skill-gate.py --prove

Exit: 0 admitted / clean, 1 refused / a refusal case that did not refuse, 3 nothing to measure.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skill_loader  # noqa: E402

ARTEFACT = re.compile(r"(`[^`]+`|/[\w{}.-]{2,}|\$\{?\w+|\b(?:GET|POST|PUT|PATCH|DELETE|HEAD)\b|\b[1-5]\d{2}\b|"
                      r"\b[A-Za-z][A-Za-z0-9]*-[A-Za-z][A-Za-z0-9-]*:|\b\w+\[\]=)")
STEP = re.compile(r"^\s*\d+\.\s+\S", re.M)
COVERAGE = 0.60
DUPE = 0.45
MIN_STEPS = 3
MAX_WORDS = 900
MAX_DECIDES = 240
RESTATE_BODY = 0.40
RESTATE_DECISION = 0.45
# Both lines, together, at a lower level: a paraphrase that reuses a move without reusing much of its vocabulary scores
# under either line alone but above both of these, and it is still the same move. Measured: no pair in the 46 real skills
# reaches 0.35 body containment at all, so the clause cannot fire on the library as it stands.
RESTATE_BOTH = 0.35


def zt_classes(repo: str) -> dict[str, set[str]]:
    """The hypothesis classes `scripts/zt_harness.py` hunts, as class key -> its content words.

    Read from the source rather than imported: the module is a 2,500-line compiler with a CLI, and importing it to
    read one constant would run its argument parser. The list is parsed from the `CLASSES = [` block, and a parse that
    finds fewer than five classes is treated as a failed read rather than as "no classes to duplicate".
    """
    path = os.path.join(repo, "scripts", "zt_harness.py")
    out: dict[str, set[str]] = {}
    if not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8", errors="ignore") as fh:
        text = fh.read()
    m = re.search(r"^CLASSES = \[(.*?)^\]", text, re.S | re.M)
    if not m:
        return out
    for entry in re.finditer(r'\(\s*"(\w+)"\s*,\s*"([^"]*)"\s*,\s*\d+\s*,\s*\[(.*?)\]\s*\)', m.group(1), re.S):
        key, desc, hints = entry.groups()
        vocab = skill_loader.words(desc)
        for h in re.findall(r'"([^"]*)"', hints):
            vocab |= skill_loader.words(h)
        out[key] = vocab
    return out


def artefact(primitive: str) -> bool:
    return bool(ARTEFACT.search(primitive))


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def containment(a: set[str], b: set[str]) -> float:
    """How much of `a` is already inside `b`. Directional on purpose: a restatement is a subset of the move it
    restates, while two unrelated skills share a few words in both directions and stay low."""
    if not a:
        return 0.0
    return len(a & b) / len(a)


def body_words(row: dict) -> set[str]:
    return skill_loader.words(str(row.get("primitive", ""))) | skill_loader.words(str(row.get("signal", "")))


def decision_words(row: dict) -> set[str]:
    return skill_loader.words(str(row.get("decides", ""))) | skill_loader.words(str(row.get("falsifier", "")))


def file_facts(path: str) -> tuple[int, int]:
    """(numbered steps, words) for the file, counted on the whole file rather than the body alone.

    The cap counts frontmatter too, because the frontmatter is where a skill hides its second and third idea: a file
    whose body is short and whose `false_positive` is an essay is over the cap in the way that matters.
    """
    with open(path, encoding="utf-8", errors="ignore") as fh:
        text = fh.read()
    return len(STEP.findall(text)), len(text.split())


def source_key(row: dict) -> str:
    """The source url as a comparable key: lowercased, no fragment, no trailing slash.

    Two skills written from one paper carry the same url, and that is the only mechanical fact R10 has: a page can
    yield more than one method, so the url alone is not enough, and it is enough to make the author justify the second.
    """
    url = str(row.get("source_url", "")).strip().lower()
    return url.split("#")[0].rstrip("/")


def spans(row: dict) -> set[str]:
    """The backticked artefacts in a primitive: the request lines, payloads and header values a lane would send."""
    return {m.strip().lower() for m in re.findall(r"`([^`]+)`", str(row.get("primitive", ""))) if m.strip()}


def judge(row: dict, repo: str) -> tuple[bool, str]:
    """(admitted, reason). The reason is printed on both sides, so an admit says what it is based on."""
    # Provenance first, because the two refusals say different things to the author: an empty source is a row that
    # may not enter at all, while a missing false positive is a row that is nearly complete.
    for field in ("source", "source_url", "read_on"):
        if not str(row.get(field, "")).strip():
            return False, "R4 no provenance: %s is empty, and a row whose source you cannot name does not enter" % field
    missing = skill_loader.problems(row)
    if missing:
        return False, "R5 incomplete: " + "; ".join(missing)
    prim = str(row.get("primitive", ""))
    cls = str(row.get("class", ""))
    vocab = zt_classes(repo)
    if cls in vocab:
        body = skill_loader.words(prim)
        cover = len(body & vocab[cls]) / len(body) if body else 0.0
        if cover >= COVERAGE and not artefact(prim):
            return False, ("R2 class restated: %.0f%% of this primitive's content words are already the vocabulary of "
                           "class %r in scripts/zt_harness.py, and it names no artefact - a lane has nothing to send"
                           % (cover * 100, cls))
    if not artefact(prim):
        return False, ("R1 no artefact: the primitive names no path, parameter, header, status or quoted literal, so it "
                       "restates class %r and gives a lane nothing to send" % cls)
    path = row.get("_file")
    if path and os.path.isfile(path):
        steps, total = file_facts(path)
        if steps < MIN_STEPS:
            return False, ("R6 no procedure: the file carries %d numbered step(s) and a move needs at least %d. A named "
                           "header, path or payload with no ordered sequence is a tip, not a method - write the steps a "
                           "lane would actually take, or leave it out" % (steps, MIN_STEPS))
        if total > MAX_WORDS:
            return False, ("R7 over the cap: %d words against a %d-word cap. A file that long is two skills or a "
                           "document" % (total, MAX_WORDS))
    decides = str(row.get("decides", "")).strip()
    if decides:
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", decides) if s.strip()]
        if len(sentences) > 1 or len(decides) > MAX_DECIDES:
            return False, ("R8 not one decision: `decides` is %d sentence(s) and %d characters. One skill settles one "
                           "decision; a skill that cannot say which is two skills or none"
                           % (len(sentences), len(decides)))
    mine = skill_loader.words(prim) | skill_loader.words(str(row.get("signal", "")))
    for other in skill_loader.skills(repo):
        if other.get("id") == row.get("id") or skill_loader.problems(other):
            continue
        theirs = skill_loader.words(str(other.get("primitive", ""))) | skill_loader.words(str(other.get("signal", "")))
        score = jaccard(mine, theirs)
        if score >= DUPE:
            return False, ("R3 duplicate skill: %.0f%% overlap with %s %s (%s) - extend that skill instead of adding a "
                           "second file for the same move" % (score * 100, other.get("id"), other.get("name"),
                                                              other.get("_file")))
        # R9 measures the other half of the same question: not "is this the same words" but "is this the same move".
        # Containment, because a restatement is a subset of the skill it restates and a copy is a copy of it.
        cb, cd = containment(mine, body_words(other)), containment(decision_words(row), decision_words(other))
        if cb >= RESTATE_BODY or cd >= RESTATE_DECISION or (cb >= RESTATE_BOTH and cd >= RESTATE_BOTH):
            return False, ("R9 restates a move: this candidate is already inside %s %s (body containment %.2f, decision "
                           "containment %.2f; lines %.2f body, %.2f decision, and %.2f on both together). Two files for "
                           "one move make the library grow and add nothing a lane can load - extend %s, or make the "
                           "difference a new artefact and a new decision"
                           % (other.get("id"), other.get("name"), cb, cd, RESTATE_BODY, RESTATE_DECISION,
                              RESTATE_BOTH, other.get("id")))
    # R10 runs last on purpose. R3, R7, R8 and R9 each have a case that must be refused by that rule and not by this
    # one, and a source rule placed earlier masks them. What is left for R10 is the gap those rules cannot see: the same
    # paper, the same request, and different words around it.
    src, mine_spans = source_key(row), spans(row)
    if src and mine_spans:
        for other in skill_loader.skills(repo):
            if other.get("id") == row.get("id") or skill_loader.problems(other):
                continue
            if source_key(other) != src:
                continue
            theirs = spans(other)
            if theirs and mine_spans <= theirs:
                return False, ("R10 same source, same artefact: %s and %s %s (%s) cite the same source (%s), and every "
                               "artefact this candidate names is already in %s. That is a restatement of %s, not a second "
                               "method from one paper: give it an artefact %s does not carry, or extend %s"
                               % (row.get("id"), other.get("id"), other.get("name"), other.get("_file"), src,
                                  other.get("id"), other.get("id"), other.get("id"), other.get("id")))
    return True, "admitted: class %r, artefact present, %d numbered steps, %.0f%% best overlap with an existing skill" % (
        cls, file_facts(path)[0] if path and os.path.isfile(path) else 0,
        max([jaccard(mine, skill_loader.words(str(o.get("primitive", ""))) |
                     skill_loader.words(str(o.get("signal", ""))))
             for o in skill_loader.skills(repo) if o.get("id") != row.get("id")] or [0.0]) * 100)


def admit(repo: str, path: str) -> int:
    if not os.path.isfile(path):
        print("skill-gate: no such file: %s" % path)
        return 1
    row = skill_loader.parse_frontmatter(path)
    ok, reason = judge(row, repo)
    print("%s  %s" % ("ADMITTED" if ok else "REFUSED ", reason))
    return 0 if ok else 1


def check(repo: str) -> int:
    found = skill_loader.skills(repo)
    if not found:
        print("skill-gate: no skills under %s - nothing to measure, which is not a pass" % skill_loader.SKILL_DIR)
        return 3
    bad = 0
    for row in found:
        ok, reason = judge(row, repo)
        if not ok:
            bad += 1
            print("REFUSED  %s  %s" % (os.path.relpath(row["_file"], repo), reason))
    # The row travels with the file, so a file with no row is refused here rather than found later by a reader.
    reg = os.path.join(repo, "scripts", "skill-registry.py")
    reg_rc = 0
    if os.path.isfile(reg):
        import subprocess
        p = subprocess.run([sys.executable, reg, "--repo", repo, "--check"], capture_output=True, text=True)
        reg_rc = p.returncode
        if p.returncode:
            print(p.stdout.strip() or p.stderr.strip())
    print("skill-gate: %d skills, %d refused, registry %s" % (len(found), bad, "CLEAN" if reg_rc == 0 else "RED"))
    return 1 if (bad or reg_rc) else 0


# ---------------------------------------------------------------- the seeded cases
FM = """---
id: {id}
name: {name}
primitive: "{prim}"
class: {cls}
stages: [S3]
signal: "{sig}"
false_positive: "{fp}"
decides: "{dec}"
falsifier: "{fal}"
source: "demo source"
source_url: "https://example.test/demo"
read_on: 2026-12-15
grade: CLAIMED
owner: demo
---

# {id} - {name}

## The primitive, in steps

{steps}
"""

# R10's two cases. The refused one is the seed's request with every other word changed, so R3 and R9 read it as a
# different skill; the admitted one is a different request from the same source. Neither is derived from SEED_SKILL,
# because a case built by substitution stops testing the rule as soon as the seed is edited.
SOURCE_RESTATE = """---
id: SK-908
name: anonymous-config-look
primitive: "Ask for `/api/v2/configurations` anonymously and look in the payload for credentials."
class: disclosure
stages: [S3]
signal: "a versioned route answers without a session and the payload carries deployment detail"
false_positive: "A payload with no credential or host is a surface map."
decides: "Whether an anonymous versioned route leaks credentials."
falsifier: "The payload carries no credential with or without the session."
source: "demo source"
source_url: "https://example.test/demo"
read_on: 2026-12-15
grade: CLAIMED
owner: demo
---

# SK-908

1. Ask for `/api/v2/configurations` with no session.
2. Read the payload for credentials.
3. Ask again with a session and compare.
"""

SOURCE_DISTINCT = """---
id: SK-909
name: unsigned-export-url
primitive: "Request `/api/v2/exports` with `X-Export-Key: none` and read the JSON body for signed download urls."
class: disclosure
stages: [S3]
signal: "an export route signs download urls and takes a key header the client sends"
false_positive: "A url that expires is a public asset, not a leak."
decides: "Whether an unsigned export request returns a signed download url."
falsifier: "The export refuses `X-Export-Key: none` with the same 401 as a fabricated key."
source: "demo source"
source_url: "https://example.test/demo"
read_on: 2026-12-15
grade: CLAIMED
owner: demo
---

# SK-909

1. Request `/api/v2/exports` with `X-Export-Key: none`.
2. Read the body for a signed url.
3. Request with a fabricated key as the control.
"""

STEPS = """1. Send the request named above to the host in scope.
2. Read the status and the body, and record both.
3. Send one fabricated sibling as the control and compare.
4. Write the two observations that disagree, or say they do not."""

# The four tips another lane refused on judgement, on 2026-12-15, and which the gate admitted before R6 existed. Each is
# written here as that lane described it: an artefact, a signal, a false positive, no procedure. Each is then given the
# same numbered procedure, and the pair is the proof: the only difference between the refused file and the admitted one
# is the steps, so the refusal is R6's and nothing else's.
TIPS = {
 "metadata-credentials": dict(
     name="instance-metadata-credentials",
     prim="Request `http://169.254.169.254/latest/meta-data/iam/security-credentials/` from a server-side fetch and read the role name.",
     cls="ssrf", sig="an in-scope parameter makes the server fetch a URL you choose",
     fp="The host is not on a cloud that serves that path, or the egress blocks the metadata range.",
     dec="Whether the fetched URL can reach the instance metadata service.",
     fal="The same fetch to a receiver you control arrives and the metadata path answers 403."),
 "x-forwarded-host": dict(
     name="forwarded-host-header",
     prim="Send `X-Forwarded-Host: attacker.example` and read whether the response's absolute links or reset mail change host.",
     cls="routing", sig="a host builds absolute URLs from the request's host header",
     fp="A proxy rewrites the header before the application sees it, so the test proves the proxy.",
     dec="Whether the application trusts a client-supplied forwarded host header.",
     fal="The response's links stay on the real host with the header set and without it."),
 "expect-417": dict(
     name="expect-header-probe",
     prim="Send `Expect: 100-continue` and treat a `417` as evidence that a second parser handled the header.",
     cls="routing", sig="a request is parsed by more than one component before it reaches the application",
     fp="The 417 comes from the same parser that answers every other malformed header.",
     dec="Whether a second parser sees the request before the application does.",
     fal="The 417 and the 400 come from the same server header and the same error body."),
 "vendor-glossary": dict(
     name="vendor-glossary-field-name",
     prim="Read `/glossary` for the vendor's own name for a field, then use that name as the parameter on `/api/v2/search`.",
     cls="disclosure", sig="the vendor publishes documentation or a glossary on an in-scope host",
     fp="The glossary name is the documented public parameter, so nothing is learned from it.",
     dec="Whether the vendor's own vocabulary names a parameter the API does not document.",
     fal="`/api/v2/search` refuses the glossary name in the same shape it refuses a fabricated one."),
}


def tip(no_steps: bool, key: str, sid: str) -> str:
    d = TIPS[key]
    return FM.format(id=sid, name=d["name"], prim=d["prim"], cls=d["cls"], sig=d["sig"], fp=d["fp"],
                     dec=d["dec"], fal=d["fal"], steps="" if no_steps else STEPS)


# A note for whoever adds the next skill, from 2026-12-15: this seed is built from generic route vocabulary (`read`,
# `routes`, `serves`, `api`, `v2`, `json`, `session`), so a candidate whose primitive is written in the same register
# collides with it under R9 at 0.40 or more and the control below goes red. SK-039 did exactly that at 0.47 while
# describing a different move (lifting an endpoint list out of a page's bundles). The fix is in the candidate - say what
# it does in its own words - and not here: editing this seed to admit a file would weaken the proof it exists for. If the
# control fails, run `--admit` on the seed's text as a file and the refusal names the skill and the containment.
SEED_SKILL = """---
id: SK-900
name: demo-move
primitive: "Request `/api/v2/configurations` with no session and read the JSON body for connection strings."
class: disclosure
stages: [S3]
signal: "an unauthenticated API host serves versioned JSON routes"
false_positive: "A configuration document with no connection string or key is a surface map, not a finding."
decides: "Whether an unauthenticated configuration route is a surface map or a data exposure."
falsifier: "The same route answers 401 with the session and 401 without it."
source: "demo source"
source_url: "https://example.test/demo"
read_on: 2026-12-15
grade: CLAIMED
owner: demo
---

# SK-900 - demo-move

## The primitive, in steps

1. Request `/api/v2/configurations` with no session.
2. Read the JSON body for connection strings or keys.
3. Request a fabricated sibling as the control.
"""


# The five candidates the access lane reported in section D of HARVEST-access.md: each is the same move as an
# admitted skill, written independently from the source that documents it, and each passed R3 at 13% to 28%. They are
# reconstructed here from that lane's own one-line descriptions, which is a limit on the numbers and is stated: the
# containment figures below are measured on this reconstruction, not on the lane's files. Each carries a procedure and
# one decision, so R9 is the rule that refuses it and not R1 or R6.
RESTATEMENTS = {
 "cors-reflected-origin": dict(same="SK-033", name="cors-reflected-origin",
   prim="Set `Origin: https://attacker.example` on a request to an authenticated JSON route and see whether the "
        "answer comes back readable to that origin because it echoes the value it was sent.",
   sig="an API route returns per-user JSON and reflects the Origin header it is sent",
   dec="Whether an echoed origin plus credentials makes an authenticated response readable elsewhere.",
   fal="The response reflects the origin without credentials, or answers a wildcard instead."),
 "takeaways-list": dict(same="SK-030", name="encoded-forms-list",
   prim="Walk the blocked path with the encoded forms `./`, `/a/../`, `..;/` and single and double encoding of one "
        "character, and keep the form that answers 200.",
   sig="one path answers 403 and a variant of the same path answers 404 behind a reverse proxy",
   dec="Whether an encoded path form reaches the function the edge blocked.",
   fal="Every encoded form answers the same 403 the plain path answers."),
 "tsai-semicolon": dict(same="SK-032", name="semicolon-parameter",
   prim="Send `/static%2f..;/system%2fconsole;/bundles/.json` and read whether the console answers behind an edge that "
        "serves the static prefix.",
   sig="the target is a Java servlet container behind a CDN that refuses the administrative prefix",
   dec="Whether a semicolon path parameter carries a request past the edge's prefix rule.",
   fal="The semicolon form answers the same 403 as the plain administrative prefix."),
 "kettle-wildcard": dict(same="SK-033", name="wildcard-with-credentials",
   prim="Send `Origin: null` and check for `Access-Control-Allow-Origin: *` together with "
        "`Access-Control-Allow-Credentials: true`, which the browser refuses to combine.",
   sig="an API route answers with Access-Control-Allow-Credentials: true",
   dec="Whether a wildcard origin is served together with credentials.",
   fal="The response carries the wildcard without `Access-Control-Allow-Credentials`."),
 "crest-segment": dict(same="SK-032", name="crest-segment-shift",
   prim="Request `/static%2f..;%2fopenidm/info/ping` and read whether the edge's 403 or the container's own 401 "
        "answers.",
   sig="a static prefix is served by an edge in front of a Java container",
   dec="Whether a segment shift inside an allowed static prefix reaches the administrative path.",
   fal="The request answers the edge's 403 rather than the container's own response."),
}


def restatement(key: str, sid: str) -> str:
    d = RESTATEMENTS[key]
    return FM.format(id=sid, name=d["name"], prim=d["prim"], cls="routing", sig=d["sig"], fp=d["fal"],
                     dec=d["dec"], fal=d["fal"], steps=STEPS)


def prove() -> int:
    """Refusal cases on a temporary tree, then the control again, so the green has been seen to turn red."""
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "scripts"))
        os.makedirs(os.path.join(tmp, "_knowledge", "skills"))
        real = os.path.abspath(__file__)
        shutil.copy(real, os.path.join(tmp, "scripts", "skill-gate.py"))
        shutil.copy(os.path.join(HERE, "skill_loader.py"), os.path.join(tmp, "scripts", "skill_loader.py"))
        shutil.copy(os.path.join(HERE, "skill-registry.py"), os.path.join(tmp, "scripts", "skill-registry.py"))
        shutil.copy(os.path.join(HERE, "zt_harness.py"), os.path.join(tmp, "scripts", "zt_harness.py"))
        # The real library comes with the tree. R9 asks whether a candidate restates a move that is already admitted, and
        # a temporary tree holding one demo skill cannot answer that question: the five restatements were admitted until
        # the 37 real skills were beside them, which is the proof that the rule measures the library and not the fixture.
        real_skills = os.path.join(os.path.dirname(HERE), skill_loader.SKILL_DIR)
        if os.path.isdir(real_skills):
            for name in os.listdir(real_skills):
                if name.startswith("SK-0") and name.endswith(".md"):
                    shutil.copy(os.path.join(real_skills, name), os.path.join(tmp, skill_loader.SKILL_DIR, name))

        def run(*args):
            import subprocess
            p = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "skill-gate.py"), "--repo", tmp] +
                               list(args), capture_output=True, text=True)
            return p.returncode, p.stdout + p.stderr

        def write(name, text):
            path = os.path.join(tmp, "_knowledge", "skills", name)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            return path

        base = write("SK-900.md", SEED_SKILL)
        rc, out = run("--admit", base)
        cases.append(("a skill that names an artefact, a procedure and a source is admitted", rc == 0, out))

        # R1 to R5, the cases the gate has carried since it was written.
        variants = {
         "restates-authz": (SEED_SKILL.replace(
             'primitive: "Request `/api/v2/configurations` with no session and read the JSON body for connection strings."',
             'primitive: "Test authorisation by changing the object id to another user\'s object and seeing whether the '
             'permission check lets you read it."').replace("class: disclosure", "class: authz"), "restates class 'authz'"),
         "duplicate": (SEED_SKILL.replace(
             'primitive: "Request `/api/v2/configurations` with no session and read the JSON body for connection strings."',
             'primitive: "Request `/api/v2/configurations` with no session and read the JSON body for connection strings '
             'and versioned routes."').replace("id: SK-900", "id: SK-901"), "R3 duplicate skill"),
         "no-source": (SEED_SKILL.replace('source: "demo source"', 'source: ""').replace("id: SK-900", "id: SK-902"),
                       "R4 no provenance"),
         "no-fp": (SEED_SKILL.replace('false_positive: "A configuration document with no connection string or key is a '
                                      'surface map, not a finding."', 'false_positive: ""').replace("id: SK-900",
                                                                                                     "id: SK-903"),
                   "R5 incomplete"),
         "bad-stage": (SEED_SKILL.replace("stages: [S3]", "stages: [S9]").replace("id: SK-900", "id: SK-904"),
                       "R5 incomplete"),
         "no-decides": (SEED_SKILL.replace('decides: "Whether an unauthenticated configuration route is a surface map or '
                                           'a data exposure."', 'decides: ""').replace("id: SK-900", "id: SK-905"),
                        "R5 incomplete"),
         "two-decisions": (SEED_SKILL.replace(
             'decides: "Whether an unauthenticated configuration route is a surface map or a data exposure."',
             'decides: "Whether the route is unauthenticated. Whether the body carries a key."'
             ).replace("id: SK-900", "id: SK-906"), "R8 not one decision"),
         "over-cap": (SEED_SKILL.replace("id: SK-900", "id: SK-907") + ("\nThe file keeps going. " * 400),
                      "R7 over the cap"),
        }
        for name, (text, want) in variants.items():
            path = write("CASE-%s.md" % name, text)
            rc, out = run("--admit", path)
            os.remove(path)
            cases.append(("the %s case is refused with %r" % (name, want), rc == 1 and want in out, out))

        # R6, the rule the four tips are the evidence for. Each tip is refused as written and admitted once the same file
        # carries the numbered procedure, so the refusal is the missing steps and not the tip's vocabulary.
        for i, key in enumerate(sorted(TIPS), start=1):
            sid = "SK-91%d" % i
            bare = write("CASE-tip-%s.md" % key, tip(True, key, sid))
            rc, out = run("--admit", bare)
            os.remove(bare)
            cases.append(("the %s tip is refused with R6 no procedure" % key, rc == 1 and "R6 no procedure" in out, out))
            withsteps = write("CASE-tip-%s-steps.md" % key, tip(False, key, sid))
            rc, out = run("--admit", withsteps)
            os.remove(withsteps)
            cases.append(("the %s tip is admitted once the same file carries the numbered steps" % key, rc == 0, out))

        # R9, the restatement rule, proved on the five the access lane reported.
        for i, key in enumerate(sorted(RESTATEMENTS), start=1):
            sid = "SK-92%d" % i
            path = write("CASE-restate-%s.md" % key, restatement(key, sid))
            rc, out = run("--admit", path)
            os.remove(path)
            same = RESTATEMENTS[key]["same"]
            cases.append(("the %s restatement is refused by R9, naming %s" % (key, same),
                          rc == 1 and "R9 restates a move" in out and same in out, out))

        # R10, the source rule, proved both ways. One paper can yield more than one method, so the test is same source
        # AND no artefact of its own. The refused case carries the seed's request and none of its words, which is the
        # gap R3 and R9 cannot see; the admitted case carries a different request from the same source. The carve-out -
        # a candidate with no backticked artefact is left to R1, R3 and R9 - is proved by --check on the real library,
        # where SK-005 names a status code and no backticks and is not refused.
        path = write("CASE-source-restate.md", SOURCE_RESTATE)
        rc, out = run("--admit", path)
        os.remove(path)
        cases.append(("the same source and the same artefact is refused by R10, naming both ids",
                      rc == 1 and "R10 same source" in out and "SK-908" in out and "SK-900" in out, out))

        path = write("CASE-source-distinct.md", SOURCE_DISTINCT)
        rc, out = run("--admit", path)
        os.remove(path)
        cases.append(("a second method from the same source, with its own artefact, is admitted", rc == 0, out))

        rc, out = run("--check")
        cases.append(("a file with no registry row is refused by --check",
                      rc == 1 and ("no row" in out or "registry is absent" in out), out))

        import subprocess
        subprocess.run([sys.executable, os.path.join(tmp, "scripts", "skill-registry.py"), "--repo", tmp, "--write"],
                       capture_output=True, text=True)
        rc, out = run("--check")
        cases.append(("the control: one admitted skill, its row written, --check is clean", rc == 0, out))

        os.remove(base)
        # Both roots come off, including the real library the restatement cases need, because "nothing to measure" has
        # to mean nothing: a check that still finds 37 skills reports a pass on a tree with no registry at all.
        shutil.rmtree(os.path.join(tmp, skill_loader.SKILL_DIR))
        rc, out = run("--check")
        cases.append(("no skills at all is 'nothing to measure', not a pass", rc == 3, out))

    bad = [c for c in cases if not c[1]]
    for name, ok, _ in cases:
        print("%s  %s" % ("pass" if ok else "FAIL", name))
    if bad:
        print("\n" + bad[0][2])
        return 1
    print("\nskill-gate --prove: %d/%d" % (len(cases) - len(bad), len(cases)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--admit")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args()
    if args.prove:
        return prove()
    if args.admit:
        return admit(args.repo, args.admit)
    if args.check:
        return check(args.repo)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
