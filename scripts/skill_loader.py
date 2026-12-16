#!/usr/bin/env python3
"""skill_loader - the one function the lane brief calls, so a skill that is not loaded does not exist.

**The problem this closes.** A library of skills that nobody loads is a document. The estate has already paid for that
shape twice: `playbooks/` held ninety class skills and the receipt rule had to be invented afterwards to find out that
most of them had never been opened, and the sixteen patterns from the 2026-12-11 harvest sat in one flat file that a
lane read as a section of a playbook rather than as a move it could run. The rule that fixes it is mechanical: the
generator of the lane brief calls `load()` or `match()`, and the brief prints the ids it got. A skill file that neither
returns is not in any lane's context, and the registry check says so by name.

**What a skill is here.** One move, from a person's own work or from a named source, with seven fields that decide
whether it can be loaded and what it must say: the primitive, the class it belongs to, the source and the date it was
read, the signal that says it applies, the false positive that makes it wrong, the one decision it settles, and the
falsifier that closes it. A file missing any of them is refused by `scripts/skill-gate.py`, not loaded quietly.

**Two ways in, and why both exist.**

  * `load(repo, stage, surface)` - the stage path. Each skill declares the stages it can help (`stages: [S4,S5]`) and the
    brief knows the lane's stage, so this returns the skills that name that stage, plus any whose signal shares two
    content words with `--surface`. It is what a lane gets when it opens with no surface in hand.
  * `match(repo, facts, limit=3)` - the surface-first path, added 2026-12-15. It takes **observable facts** - a header, a
    parameter name, a status, a quoted literal out of a response - and returns at most three skills, ranked. The stage
    path requires the lane to know the class before it can find anything, which is backwards: the lane is looking at a
    response, not at a taxonomy. A fact reaches a skill when it shares two content words with that skill's `signal`, or
    when it carries a literal the skill names inside backticks - and nothing is returned otherwise, because a matcher
    that always answers teaches a lane to trust a card it should have refused.

Ranking is deterministic in both paths: score, then id. No model, no hidden order - a loader whose answer changes
between runs cannot be checked.

Usage:
  python3 scripts/skill_loader.py --repo . --stage S4                 # what a lane brief prints
  python3 scripts/skill_loader.py --repo . --stage S3 --surface "webhook registry" --json
  python3 scripts/skill_loader.py --repo . --fact "CDX query with filter=urlkey answered 504" --fact "GET /swagger returned 200"
  python3 scripts/skill_loader.py --repo . --check                    # exit 1 when a skill file cannot be loaded
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

SKILL_DIR = os.path.join("_knowledge", "skills")
REQUIRED = ("id", "name", "primitive", "class", "stages", "signal", "false_positive", "decides", "falsifier",
            "source", "source_url", "read_on", "grade", "owner")
# Two-letter tokens are kept, because `id`, `ip` and `js` are the words a surface fact is made of and dropping them
# made a real surface ("an id[] parameter returns another tenant's row") match nothing at all. The two-letter function
# words are stopped instead, which is the half that was carrying the noise.
STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "is", "it", "that", "this", "with", "as",
        "at", "by", "from", "be", "are", "was", "not", "no", "its", "you", "your", "when", "what", "which",
        "than", "then", "there", "their", "has", "have", "had", "can", "one", "own", "so", "if", "but", "into",
        "does", "did", "answer", "answers", "answered", "return", "returns", "returned", "get", "set", "sets",
        "same", "still", "after", "before", "only", "also", "any", "all", "more", "less", "two", "three", "each",
        "we", "us", "my", "me", "up", "do", "go", "am", "an", "re", "ve", "ll", "s", "t", "d", "m", "he", "she",
        "they", "them", "his", "her", "our", "out", "off", "over", "under", "very", "just", "like", "made", "make"}
BACKTICK = re.compile(r"`([^`]+)`")
MATCH_LIMIT = 3


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
        body = v[1:-1]
        return body.replace('\\"', '"').replace("\\\\", "\\")
    return v


def parse_frontmatter(path: str) -> dict:
    """The `---` block as a dict. Values are strings; `stages` and `used_by` become lists.

    Deliberately not a YAML parser: the estate has no third-party packages, and the frontmatter shape is fixed by this
    loader, so a file that does not parse is a file written to a different shape and is refused rather than guessed at.
    """
    with open(path, encoding="utf-8", errors="ignore") as fh:
        text = fh.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {"_error": "no --- frontmatter block"}
    out: dict = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            return {"_error": "frontmatter line without a colon: %r" % line}
        key, val = line.split(":", 1)
        key, val = key.strip(), val.strip()
        if val.startswith("[") and val.endswith("]"):
            out[key] = [_unquote(x) for x in val[1:-1].split(",") if x.strip()]
        else:
            out[key] = _unquote(val)
    out["_file"] = path
    return out


def skills(repo: str) -> list[dict]:
    """Every skill file in the tree, parsed, in id order."""
    base = os.path.join(repo, SKILL_DIR)
    if not os.path.isdir(base):
        return []
    rows = []
    for name in sorted(os.listdir(base)):
        # A skill is `SK-nnn.md` and nothing else. README, HARVEST and INDEX are documents that live beside the skills,
        # and a loader that tried to parse them would either refuse the directory or - worse - load a page of prose as
        # a move. The name is the type here, which is why the gate can say "no row" about a real skill and not about
        # the harvest.
        if not re.match(r"^SK-\d{3}\.md$", name):
            continue
        rows.append(parse_frontmatter(os.path.join(base, name)))
    return sorted(rows, key=lambda r: str(r.get("id", "")))


def problems(row: dict) -> list[str]:
    """Why a skill cannot be loaded, or an empty list when it can."""
    if "_error" in row:
        return [row["_error"]]
    out = []
    for field in REQUIRED:
        if field not in row or row[field] in ("", []):
            out.append("no %s" % field)
    stages = row.get("stages") or []
    if not isinstance(stages, list):
        out.append("stages is not a list")
    else:
        bad = [s for s in stages if s not in ("S0", "S1", "S2", "S3", "S4", "S5", "S6")]
        if bad:
            out.append("stage not in S0-S6: %s" % ", ".join(bad))
    if row.get("read_on") and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(row["read_on"])):
        out.append("read_on is not a date: %r" % row["read_on"])
    if row.get("source_url") and not str(row["source_url"]).startswith(("http://", "https://")):
        out.append("source_url is not a URL: %r" % row["source_url"])
    return out


def words(text: str) -> set[str]:
    """Content words, keeping underscores so `__NEXT_DATA__` reads as `next_data` rather than as `next` and `data`."""
    return {w for w in re.findall(r"[a-z][a-z0-9_-]{1,}", str(text).lower()) if w not in STOP}


def stems(row: dict) -> list[str]:
    """The surface patterns a skill names inside backticks - its artefacts, as substrings a response can be searched for.

    A backticked literal is the part of a skill a lane can recognise in a response: `/swagger`, `__NEXT_DATA__`,
    `filter=`, `id[]`. The pattern is the literal cut at its first placeholder, so `/files/{id}` matches the fact
    `/files/8821` while `curl --resolve old.name:443:<edge-ip>` matches almost nothing - which is right, because the
    second is an instruction and the first is an artefact. Patterns under three characters are dropped: a bare `*` or
    `0` would match every response ever captured.

    Extracted from every field a lane reads, not the primitive alone, so a signal that names an artefact still counts.
    """
    text = " ".join(str(row.get(f, "")) for f in ("primitive", "signal", "decides", "falsifier", "false_positive"))
    out = []
    for lit in BACKTICK.findall(text):
        stem = re.split(r"[{<]", lit.strip())[0].strip().lower()
        # Four letters, or three characters that include something a word is not: `url` in backticks is a word and
        # matched every fetch skill in the library, while `id[]`, `%pdf` and `filter=` are artefacts. The length rule is
        # the cheap half of "is this a thing a response can be searched for".
        if (len(stem) >= 4 or (len(stem) >= 3 and not stem.isalpha())) and stem not in out:
            out.append(stem)
    return out


def load(repo: str, stage: str | None = None, surface: str | None = None) -> list[dict]:
    """The skills a lane gets for this stage and surface. This is the function the brief calls.

    A skill with no stage match and no surface match is not returned, and that is the point: the answer has to be
    short enough that a lane reads all of it. A skill that cannot be loaded is skipped here and refused by
    `scripts/skill-gate.py --check`, so a broken file is a red gate rather than a silent absence.
    """
    rows = [r for r in skills(repo) if not problems(r)]
    if not stage and not surface:
        return rows
    want = words(surface or "")
    picked = []
    for row in rows:
        by_stage = bool(stage) and stage in (row.get("stages") or [])
        by_surface = bool(want) and len(want & words(row.get("signal", ""))) >= 2
        if by_stage or by_surface:
            picked.append((0 if by_stage else 1, str(row.get("id")), row))
    picked.sort(key=lambda t: (t[0], t[1]))
    return [t[2] for t in picked]


def match(repo: str, facts: list[str], limit: int = MATCH_LIMIT) -> list[dict]:
    """The skills the observable facts reach, best first, at most `limit`, and none when nothing is specific enough.

    A fact reaches a skill on one of two conditions, and both are mechanical:

      * it shares **two** content words with the skill's `signal` - the field written to be matched against a surface; or
      * it carries a token the skill names inside backticks - an artefact a lane can see in a response.

    Score is 2 per signal word, 3 per artefact token and 1 per primitive word, summed over the facts given, so a fact
    that names an artefact outranks a fact that merely shares vocabulary. One signal word alone is not a match: `cookie`
    is in a session skill's signal and in half the responses on the internet, and a matcher that answers on one shared
    word is the nearest-row habit with a rank order attached.

    Each returned row carries `_score` and `_why` - the fact and the tokens it matched - so the brief can print why a
    card was handed over, and a lane can disagree with the reason rather than with the card.
    """
    rows = [r for r in skills(repo) if not problems(r)]
    scored = []
    for row in rows:
        sig, prim, art = words(row.get("signal", "")), words(row.get("primitive", "")), stems(row)
        score = 0
        why = []
        for fact in facts:
            low = str(fact).lower()
            ft = words(fact)
            hit_sig, hit_prim = ft & sig, ft & prim
            hit_art = [a for a in art if a in low]
            if len(hit_sig) >= 2 or hit_art:
                score += 2 * len(hit_sig) + len(hit_prim) + 3 * len(hit_art)
                why.append({"fact": fact, "signal": sorted(hit_sig), "artefact": hit_art})
        if score:
            row = dict(row)
            row["_score"], row["_why"] = score, why
            scored.append(row)
    scored.sort(key=lambda r: (-r["_score"], str(r.get("id"))))
    return scored[:limit]


def line(row: dict) -> str:
    return "%s  %-40s [%s]  %s" % (row.get("id"), row.get("name"), row.get("class"),
                                   str(row.get("primitive", ""))[:110])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--stage")
    ap.add_argument("--surface")
    ap.add_argument("--fact", action="append", default=[], help="an observable surface fact; repeatable")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.check:
        rows = skills(args.repo)
        if not rows:
            print("skill_loader: no skills under %s - a library that is absent is not a pass" % SKILL_DIR)
            return 1
        bad = [(r, problems(r)) for r in rows if problems(r)]
        for row, why in bad:
            print("REFUSED  %s  %s" % (row.get("_file"), "; ".join(why)))
        print("skill_loader: %d skills, %d refused" % (len(rows), len(bad)))
        return 1 if bad else 0

    if args.fact:
        rows = match(args.repo, args.fact)
        if args.json:
            print(json.dumps([{k: v for k, v in r.items() if k != "_file"} | {"file": r["_file"]} for r in rows],
                             indent=2))
            return 0
        print("skill_loader: %d of at most %d matched %d fact(s)" % (len(rows), MATCH_LIMIT, len(args.fact)))
        for row in rows:
            print("  %3d  %s" % (row["_score"], line(row)))
            for w in row["_why"]:
                print("        on %r: signal %s, artefact %s" % (w["fact"][:80], w["signal"] or "-", w["artefact"] or "-"))
        return 0

    rows = load(args.repo, args.stage, args.surface)
    if args.json:
        print(json.dumps([{k: v for k, v in r.items() if k != "_file"} | {"file": r["_file"]} for r in rows], indent=2))
        return 0
    print("skill_loader: %d loaded for stage=%s surface=%s" % (len(rows), args.stage or "-", args.surface or "-"))
    for row in rows:
        print("  " + line(row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
