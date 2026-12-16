#!/usr/bin/env python3
"""target-model - the target's own documentation, laid out as a grid a lane can walk.

A skill says what to look for. It does not say where. "Look for SSRF" produces attempts; "there are 14 objects and
6 roles, test each cell" produces findings. This script builds the second thing, and it builds it only out of the
target's own material: the help centre, the API docs if they are public, the pages where the product describes its
own roles and permissions.

The shape is a matrix. Rows are objects - a conversation, a note, a Docs site, an API key. Columns are roles - the
people the product itself names, plus the two parties it names at its edges (an anonymous visitor, a customer) and
one axis it never describes (a member of another account). Each cell says what the documentation claims should
happen. A cell the documentation does not state is written `unknown`, never left blank: an unknown cell is where a
lane looks first, and a blank one is where a lane assumes the safe answer and stops looking.

Three rules this file keeps, because each one is a way a tool like this goes wrong:

  1. No cell is invented. A cell is `allow` or `deny` only because a sentence or table cell on a cited page says
     so; the quote, the URL and the date the page was read travel with it. Everything else is `unknown`.
  2. A page is fetched once and cached with its sha256. A build with no network re-uses the cache and refuses
     rather than producing a model from a page it could not read (law 11: a surface that cannot tell "nothing
     happened" from "I could not see" reports the second as the first).
  3. What is derived is named as derived. A deny that follows from the words "only the Account Owner can ..." is
     marked `only-clause` rather than passed off as a sentence that said "deny". A lane can disagree with an
     inference it can see.

Usage:
  python3 scripts/target-model.py build --repo . --programme <slug> [--out-dir DIR] [--offline] [--json]
  python3 scripts/target-model.py show  --repo . --programme <slug> [--json]
  python3 scripts/target-model.py prove

The manifest, `programmes/<slug>/TARGET-SOURCES.json`, is the lane's declaration of which pages are the target's
own material:

  {"target": "Example", "sources": [{"url": "https://help.example.com/roles", "kind": "roles",
                                     "why": "the page that lists the roles"},
                                    {"url": "https://help.example.com/permissions", "kind": "help-centre"}],
   "extra_roles": [{"name": "another account's user",
                    "why": "the tenancy axis; the documentation does not describe it, so every cell is unknown"}],
   "extra_objects": []}

`kind` is `roles`, `help-centre` or `api-docs`. A source may also be a path to a saved HTML file, which is how the
prove cases run with no network. Nothing is fetched that is not in the manifest: this script never crawls, never
guesses a URL, and never touches the target's hosts beyond the pages the lane declared.

Output: `<out-dir>/TARGET-MODEL.md` (the grid, the unknowns, the boundary rows, every claim with its citation) and
`<out-dir>/TARGET-MODEL.json` (the same, for `scripts/lane-brief.py` to print from). `--out-dir` defaults to
`programmes/<slug>`, so a programme gets both files beside its STATE.

Exit: 0 built (or shown), 1 the prove cases found a defect, 2 the manifest or a source is missing.
"""
from __future__ import annotations
from typing import Optional

import argparse
import datetime as dt
import hashlib
import html as htmlmod
import json
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser

SCHEMA = "target-model/1"
MANIFEST = "TARGET-SOURCES.json"
MD = "TARGET-MODEL.md"
JS = "TARGET-MODEL.json"
CACHE = "_target-model-cache"
KINDS = ("roles", "help-centre", "api-docs")

# The verbs a permission item starts with. A list item that opens with one of these is a capability the product
# documents, and its remainder is the object that capability acts on ("Delete conversations" -> conversations).
VERBS = ("add or remove", "add", "edit", "delete", "manage", "create", "view", "export", "access", "reset",
         "remove", "change", "import", "purge", "reply", "schedule replies to", "install", "configure")

# A deny and an allow, as the documentation phrases them. Both lists are cue lists, not parsers: a sentence that
# carries a cue from each is reported as a conflict rather than resolved by whichever list is checked first.
DENY_CUES = ("cannot", "can not", "can\u2019t", "can't", "unable to", "not able to", "no access", "not permitted",
             "isn't able", "is not able", "aren't able", "are not able", "not allowed", "not shown", "will not see",
             "do not see", "must be logged in", "not visible", "\u274c")
ALLOW_CUES = ("can", "has access", "have access", "is able", "are able", "access to", "viewable by", "viewable to",
              "manage", "permitted", "allowed", "able to", "\u2705")
# matched on word boundaries, because "cannot" contains "can" and a substring test reads every deny as an allow
DENY_RE = re.compile(r"\b(%s)\b" % "|".join(re.escape(c) for c in DENY_CUES), re.I)
ALLOW_RE = re.compile(r"\b(%s)\b" % "|".join(re.escape(c) for c in ALLOW_CUES), re.I)

# The two parties a product names at its edges. They are columns only when a source names them; the page that names
# them is recorded, because a role invented here would be a role no cell can be tested against.
BOUNDARY_ROLES = (
    ("anonymous-visitor", "anonymous visitor",
     ("visitor", "visitors", "everyone who visits", "anyone who visits", "anyone with access", "the public")),
    ("customer", "customer", ("customer", "customers", "end user", "end users")),
)

# Words that make a row a trust boundary: they are how the documentation says access is scoped, granted, or exposed
# to someone outside the account.
BOUNDARY_CUES = ("only", "public", "private", "visitor", "customer", "authenticated", "access to", "permission to",
                 "everyone", "anyone", "restricted", "another account", "across")

# An abbreviation is an alias only when the corpus uses it. "Admin" is not the documentation's word until a page
# writes it.
ABBREV = {"administrator": ("admin", "admins"), "account owner": ("owner", "owners")}


# ---------------------------------------------------------------- fetching

def _slug_hash(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]


def fetch(url: str, cache_dir: str, offline: bool = False) -> dict:
    """Return {url, path, status, bytes, sha256, read_at, from_cache}. Never returns a body it did not read."""
    os.makedirs(cache_dir, exist_ok=True)
    body_path = os.path.join(cache_dir, _slug_hash(url) + ".html")
    meta_path = os.path.join(cache_dir, _slug_hash(url) + ".json")
    if os.path.isfile(body_path) and os.path.isfile(meta_path):
        meta = json.load(open(meta_path, encoding="utf-8"))
        raw = open(body_path, "rb").read()
        meta.update({"path": body_path, "sha256": hashlib.sha256(raw).hexdigest(), "from_cache": True,
                     "bytes": len(raw)})
        return meta
    if offline and not os.path.isfile(url):
        sys.exit("refused: %s is not in the cache and --offline was given. A model built from a page this run "
                 "could not read would report 'no claim' where the truth is 'not read'." % url)
    if os.path.isfile(url):
        raw = open(url, "rb").read()
        meta = {"url": url, "status": 200, "read_at": dt.date.today().isoformat(), "path": body_path,
                "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "from_cache": False}
        open(body_path, "wb").write(raw)
        json.dump({k: v for k, v in meta.items() if k != "path"}, open(meta_path, "w", encoding="utf-8"))
        return meta
    if not url.startswith(("http://", "https://")):
        sys.exit("refused: %s is neither a URL nor a file that exists" % url)
    req = urllib.request.Request(url, headers={
        "User-Agent": "bounty-targets-target-model/1 (reads the vendor's own documentation; no crawling)",
        "Accept": "text/html,application/xhtml+xml"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read()
            status = getattr(r, "status", 200)
    except Exception as exc:                                  # noqa: BLE001 - the reason is the output
        sys.exit("refused: could not read %s: %s. A source in the manifest that cannot be read is a gap to report, "
                 "not a page to write from memory." % (url, exc))
    meta = {"url": url, "status": status, "read_at": dt.date.today().isoformat(), "path": body_path,
            "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "from_cache": False}
    open(body_path, "wb").write(raw)
    json.dump({k: v for k, v in meta.items() if k != "path"}, open(meta_path, "w", encoding="utf-8"))
    return meta


# ---------------------------------------------------------------- reading a page

BLOCK_TAGS = {"p": "p", "li": "li", "h1": "h", "h2": "h", "h3": "h", "h4": "h", "h5": "h", "td": "cell",
              "th": "cell", "dd": "p", "blockquote": "p", "figcaption": "p"}
SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "noscript", "svg"}


class Reader(HTMLParser):
    """HTML -> blocks. A block is one paragraph, list item, heading or table cell, in page order."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[dict] = []
        self.buf: list[str] = []
        self.kind: str | None = None
        self.skip = 0

    def _flush(self):
        text = " ".join("".join(self.buf).split())
        if text and self.kind:
            self.blocks.append({"kind": self.kind, "text": text})
        self.buf, self.kind = [], None

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1
            return
        if tag in BLOCK_TAGS and not self.skip:
            self._flush()
            self.kind = BLOCK_TAGS[tag]
        elif tag in ("br", "div", "tr") and not self.skip:
            self._flush()

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if tag in BLOCK_TAGS or tag in ("div", "tr"):
            self._flush()

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def read_blocks(raw: bytes) -> list[dict]:
    r = Reader()
    r.feed(raw.decode("utf-8", errors="replace"))
    r._flush()
    return r.blocks


def read_tables(raw: bytes) -> list[list[list[str]]]:
    """Every table on the page as rows of cell texts. The permission grid lives in a table; so does the
    allow/deny column pair some vendors use instead of sentences."""
    text = raw.decode("utf-8", errors="replace")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=re.S)
    out = []
    for t in re.findall(r"<table.*?</table>", text, flags=re.S):
        rows = []
        for r in re.findall(r"<tr.*?</tr>", t, flags=re.S):
            cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S)
            rows.append([" ".join(htmlmod.unescape(re.sub(r"<[^>]+>", " ", c)).split()) for c in cells])
        if rows:
            out.append(rows)
    return out


CALLOUT = re.compile(r"^(note|tip|important|heads up|please note|warning)\b\s*[:,-]?\s*", re.I)
# A UI path is an instruction ("Settings (gear icon) > Users"), not a statement about who may do what.
NAV = re.compile(r"\(gear icon\)|\bSettings\s*\(|>\s*[A-Z][a-z]+\b|\bclick\b|\bselect\b|\bhead (to|into)\b",
                 re.I)


def sentences(block_text: str) -> list[str]:
    """Sentences, with a callout marker removed. "Note: Only the Account Owner can ..." is a statement about the
    Account Owner, not a statement about an object called "note"."""
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(\u201c\"])", block_text)
    out = []
    for p in parts:
        p = CALLOUT.sub("", p.strip())
        if p:
            out.append(p)
    return out


# ---------------------------------------------------------------- vocabulary

def singular(word: str) -> str:
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("sses"):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def singular_name(name: str) -> str:
    """'Administrators' -> 'Administrator'. A role is named in the singular, as the vendor's own prose does."""
    words = name.split()
    if len(words) >= 1 and words[-1].lower().endswith("s") and not words[-1].lower().endswith("ss"):
        words[-1] = singular(words[-1])
    out = " ".join(words)
    return out[:1].upper() + out[1:] if out else out


VERB_WORDS = ("add", "edit", "delete", "view", "manage", "create", "export", "access", "change", "remove", "reply",
              "purge", "import", "reset", "configure", "install", "schedule", "be", "see", "use", "send", "restore")
VERB_CLUSTER = re.compile(
    r"^(?:schedule replies to|be on|be|(?:%s)(?:\s*(?:,|or|and|/)\s*(?:%s))*)\s+"
    % ("|".join(VERB_WORDS), "|".join(VERB_WORDS)), re.I)
LEAD = re.compile(r"^(?:the|a|an|their own|your own|their|your|own|any|all)\s+", re.I)


def strip_verb(text: str) -> str | None:
    """'Delete conversations' -> 'conversations'. None when the item is not a capability phrase.

    Vendors write the verb as a cluster ("Add, edit and delete", "Reply or schedule replies to"), so the cluster is
    stripped whole rather than one word at a time, which is what left "or delete notes by other users" behind.
    """
    t = text.strip().rstrip(".")
    m = VERB_CLUSTER.match(t)
    if not m:
        return None
    rest = t[m.end():].strip()
    rest = re.sub(r"\s*\([^)]*\)\s*$", "", rest)
    rest = re.sub(r"\s*\*+\s*$", "", rest)
    rest = re.sub(r"\s+only$", "", rest, flags=re.I)
    while LEAD.match(rest):
        rest = LEAD.sub("", rest)
    rest = re.sub(r"\s+(only|available)$", "", rest, flags=re.I)
    if re.match(r"(to|for|with|of|in|on|by)\b", rest, re.I) or re.search(r"\s+by\s+", rest, re.I):
        return None
    if not rest or len(rest.split()) > 5:
        return None
    return rest


def discover_roles(blocks: list[dict], corpus: str, tables: list | None = None) -> list[dict]:
    """The roles the product names, in the order its own page lists them."""
    found: list[dict] = []
    listing = None
    for b in blocks:
        m = re.search(r"offers?\s+\d+\s+(?:different\s+)?(?:user\s+)?roles?\s*[:\u2014-]\s*(.+?)(?:\.\s|\.$|$)",
                      b["text"], re.I)
        if m and listing is None:
            listing = m.group(1)
    if listing:
        raw = re.split(r"[,;]|\band\b", listing)
        for name in raw:
            name = re.sub(r"^(the|a|an)\s+", "", name.strip(), flags=re.I).strip(" .")
            if not name or len(name.split()) > 3:
                continue
            name = singular_name(name)
            if slug(name) in {r["key"] for r in found}:
                continue
            found.append({"key": slug(name), "name": name, "kind": "member", "discovered_in": "role listing"})
    for t in tables or []:
        for row in t:
            for cell in row:
                if "\u2705" not in cell and "\u274c" not in cell:
                    continue
                m = re.match(r"(.+?)\s+(?:can|cannot|can not)\b", cell.strip(), re.I)
                if not m:
                    continue
                name = singular_name(re.sub(r"^(the|a|an)\s+", "", m.group(1).strip(), flags=re.I))
                if name and len(name.split()) <= 3 and slug(name) not in {r["key"] for r in found}:
                    found.append({"key": slug(name), "name": name, "kind": "member",
                                  "discovered_in": "an allow/deny table header"})
    if not found:                        # no listing sentence: fall back to the words the pages use
        for cand in ("Account Owner", "Administrator", "Administrators", "Light User", "Light Users", "User", "Users"):
            if re.search(r"\b%s\b" % re.escape(cand), corpus):
                found.append({"key": slug(cand), "name": cand, "kind": "member",
                              "discovered_in": "named on a source page"})
    # aliases: the plural/singular pair, plus an abbreviation only when a page writes it
    for role in found:
        base = role["name"]
        al = {base, base.lower()}
        if singular(base.lower()) != base.lower():
            al.add(singular(base.lower()))
        else:
            al.add(base.lower() + "s")
        for ab in ABBREV.get(singular(base.lower()), ()):
            if re.search(r"\b%s\b" % ab, corpus, re.I):
                al.add(ab)
        role["aliases"] = sorted(a for a in al if a)
    return found


def discover_objects(blocks: list[dict], tables: list[list[list[str]]],
                     headings: set[str] | None = None) -> list[dict]:
    """Objects are the things the documentation's own permission items act on.

    A page's table of contents is also a list of list items, and every one of them repeats a heading on the same
    page ("Add or Remove Permissions For Roles"). Those are section names, not objects, so a list item whose text
    is a heading on its own page is skipped. `headings` is that set, per page.
    """
    headings = headings or set()
    raw: list[tuple[str, str]] = []
    for b in blocks:
        if b["kind"] != "li":        # a permission item is a list item; a heading is a section name, not an object
            continue
        if " ".join(b["text"].split()).lower() in headings:
            continue
        obj = strip_verb(b["text"])
        if obj:
            raw.append((obj, "permission list"))
    for t in tables:
        for row in t:
            for cell in row:
                if not cell:
                    continue
                obj = strip_verb(cell)
                if obj:
                    raw.append((obj, "permission table"))
    # normalise: one entry per object, first spelling wins, plural folded for the merge key only
    seen: dict[str, dict] = {}
    for obj, where in raw:
        key = singular(obj.lower())
        if key not in seen:
            seen[key] = {"key": key, "name": obj, "discovered_in": where, "aliases": {obj.lower()}}
        else:
            seen[key]["aliases"].add(obj.lower())
    # a qualified phrase whose head noun is already an object folds into it ("conversation tags" -> "tags")
    keys = list(seen)
    for key in keys:
        if key in seen and " " in key:
            head = key.split()[-1]
            if head in seen and head != key:
                seen[head]["aliases"] |= seen[key]["aliases"]
                del seen[key]
    out = []
    for key, o in seen.items():
        al = {a for a in (o["aliases"] | {key}) if a not in VERBS}
        o["aliases"] = sorted(al)
        out.append(o)
    return out


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ---------------------------------------------------------------- claims

def _role_hit(text: str, role: dict) -> bool:
    return any(re.search(r"\b%s\b" % re.escape(a), text, re.I) for a in role.get("aliases", [role["name"]]))


def roles_in(text: str, roles: list[dict]) -> set[str]:
    """Which roles a sentence is about.

    "Light Users can ..." mentions "Users", so a plain substring test credits the User role with every statement
    about Light Users. The longest alias wins its span, so a sentence about Light Users is about Light Users only.
    """
    spans: list[tuple[int, int, str]] = []
    for r in roles:
        for a in r.get("aliases", [r["name"]]):
            for m in re.finditer(r"\b%s\b" % re.escape(a), text, re.I):
                spans.append((m.start(), m.end(), r["key"]))
    spans.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
    taken: list[tuple[int, int]] = []
    won: set[str] = set()
    for s0, e0, key in spans:
        if any(s0 < e1 and e0 > s1 for s1, e1 in taken):
            continue
        taken.append((s0, e0))
        won.add(key)
    return won


ROLE_NOUN = r"(?:member|members|user|users|owner|owners|administrator|administrators|admin|admins)"


def _object_hit(text: str, obj: dict) -> bool:
    """Does the sentence name this object?

    An alias that is part of a phrase naming a person is not the object: "team members" is how one vendor page
    says Users, so the word "team" there is not a claim about a team.
    """
    for a in obj.get("aliases", [obj["name"]]):
        if re.search(r"\b%s\b(?!\s+%s\b)" % (re.escape(a), ROLE_NOUN), text, re.I):
            return True
    return False


def _boundary_actor(text: str, role: dict) -> bool:
    for a in role.get("aliases", [role["name"]]):
        if re.search(r"\b%s\b\s+(?:\w+\s+){0,3}(?:can|cannot|can\u2019t|can't|will|would|may|is|are|has|have|"
                     r"see|view|access|read|get)\b" % re.escape(a), text, re.I):
            return True
        if re.search(r"\b(?:viewable by|visible to|shown to|available to|accessible to|exposed to)\s+%s\b"
                     % re.escape(a), text, re.I):
            return True
    return False


def polarity(text: str) -> Optional[str]:
    deny = bool(DENY_RE.search(text))
    allow = bool(ALLOW_RE.search(text))
    if deny and allow:
        return "conflict"
    if deny:
        return "deny"
    if allow:
        return "allow"
    return None


def claim(role, obj, state, rule, quote, src) -> dict:
    return {"role": role, "object": obj, "state": state, "rule": rule, "quote": quote,
            "url": src["url"], "read_at": src["read_at"]}


def claims_from_page(blocks, tables, roles, objects, src) -> list[dict]:
    out: list[dict] = []
    # 1. sentences that name a role and an object and carry a polarity
    for b in blocks:
        for sent in sentences(b["text"]):
            if NAV.search(sent) or sent.rstrip().endswith("?"):
                continue
            about = roles_in(sent, roles)
            for role in roles:
                if role["key"] not in about:
                    continue
                # A party at the edge of the account is only credited when the sentence makes it the actor
                # ("visitors can", "viewable by visitors"), never when the word merely appears in a list of
                # things somebody else cannot delete.
                if role.get("kind") == "boundary" and not _boundary_actor(sent, role):
                    continue
                for obj in objects:
                    if not _object_hit(sent, obj):
                        continue
                    pol = polarity(sent)
                    if pol:
                        out.append(claim(role["key"], obj["key"], pol, "sentence", sent, src))
                    # "only the Account Owner can ..." states the other roles' answer as well
                    m = re.search(r"\bonly\b[^.;]{0,40}?\b(%s)\b[^.;]{0,30}?\b(can|could|may|is able|are able|will|"
                                  r"has|have|holds?)\b"
                                  % "|".join(re.escape(a) for a in role.get("aliases", [role["name"]])), sent, re.I)
                    if m:
                        out.append(claim(role["key"], obj["key"], "allow", "only-clause", sent, src))
                        for other in roles:
                            if other["key"] != role["key"]:
                                out.append(claim(other["key"], obj["key"], "deny", "only-clause", sent, src))
    # 2. the allow/deny column pair ("Light Users can ✅" / "Light Users cannot ❌")
    for t in tables:
        header = None
        for row in t:
            if len(row) >= 2 and ("\u2705" in row[0] or "\u274c" in row[1]):
                header = row
                break
        if not header:
            continue
        about = roles_in(header[0], roles)
        head_role = next((r for r in roles if r["key"] in about), None)
        if not head_role:
            continue
        for row in t:
            if row is header or len(row) < 2:
                continue
            if row[0] and not row[1] and not strip_verb(row[0]):
                continue                                  # a section label, not a capability
            for col, state in ((0, "allow"), (1, "deny")):
                cell = row[col].strip()
                if not cell or not strip_verb(cell):
                    continue
                for obj in objects:
                    if _object_hit(cell, obj):
                        out.append(claim(head_role["key"], obj["key"], state, "allow/deny table", cell, src))
    # 3. the page-level box: "User Roles and Permissions | Account Owners and Administrators can manage"
    for t in tables:
        for row in t:
            if len(row) >= 2 and re.search(r"user role", row[0], re.I):
                for role in roles:
                    if _role_hit(row[1], role):
                        for obj in objects:
                            if _object_hit(src.get("title", ""), obj):
                                out.append(claim(role["key"], obj["key"], "allow", "page-level box",
                                                 "%s: %s" % (row[0], row[1]), src))
    return out


def resolve(cells: list[dict]) -> tuple[str, list[dict]]:
    """One state per (role, object). Contradictions are reported, never averaged."""
    if not cells:
        return "unknown", []
    states = {c["state"] for c in cells}
    if len(states) == 1:
        return states.pop(), cells
    return "conflict", cells


# ---------------------------------------------------------------- the model

def build_model(repo: str, prog: str, out_dir: str | None, offline: bool) -> dict:
    folder = os.path.join(repo, "programmes", prog)
    man_path = os.path.join(folder, MANIFEST)
    if not os.path.isfile(man_path):
        sys.exit("refused: no %s. The generator reads the pages a lane declared and nothing else; without the "
                 "manifest it has no source, and a model with no source is a guess with a table around it."
                 % os.path.join("programmes", prog, MANIFEST))
    man = json.load(open(man_path, encoding="utf-8"))
    srcs = man.get("sources") or []
    if not srcs:
        sys.exit("refused: %s lists no sources." % man_path)
    out_dir = out_dir or folder
    os.makedirs(out_dir, exist_ok=True)
    cache_dir = os.path.join(out_dir, CACHE)

    pages, corpus_parts = [], []
    for s in srcs:
        kind = s.get("kind", "help-centre")
        if kind not in KINDS:
            sys.exit("refused: source kind %r is not one of %s" % (kind, ", ".join(KINDS)))
        meta = fetch(s["url"], cache_dir, offline)
        raw = open(meta["path"], "rb").read()
        blocks = read_blocks(raw)
        title = next((b["text"] for b in blocks if b["kind"] == "h"), "")
        pages.append({"meta": meta, "kind": kind, "why": s.get("why", ""), "blocks": blocks,
                      "tables": read_tables(raw), "title": title,
                      "url": meta["url"], "read_at": meta["read_at"]})
        corpus_parts.append("\n".join(b["text"] for b in blocks))
    corpus = "\n".join(corpus_parts)

    roles = discover_roles(blocks=[b for p in pages for b in p["blocks"]], corpus=corpus,
                           tables=[t for p in pages for t in p["tables"]])
    for key, name, words in BOUNDARY_ROLES:
        where = next((w for w in words if re.search(r"\b%s\b" % re.escape(w), corpus, re.I)), None)
        if where:
            roles.append({"key": key, "name": name, "kind": "boundary", "aliases": sorted(set(words)),
                          "discovered_in": "the word %r appears on a source page" % where})
    for extra in man.get("extra_roles") or []:
        roles.append({"key": slug(extra["name"]), "name": extra["name"], "kind": "declared-axis",
                      "aliases": [extra["name"].lower()], "why": extra.get("why", ""),
                      "discovered_in": "declared in the manifest"})
    if not roles:
        sys.exit("refused: the sources name no role. A matrix with no column is not a model.")

    objects = discover_objects(
        [b for p in pages for b in p["blocks"]],
        [t for p in pages for t in p["tables"]],
        headings={" ".join(b["text"].split()).lower() for p in pages for b in p["blocks"] if b["kind"] == "h"})
    for extra in man.get("extra_objects") or []:
        objects.append({"key": slug(extra["name"]), "name": extra["name"], "aliases": [extra["name"].lower()],
                        "discovered_in": "declared in the manifest"})
    if not objects:
        sys.exit("refused: the sources name no object. A matrix with no row is not a model.")

    all_claims: list[dict] = []
    for p in pages:
        for c in claims_from_page(p["blocks"], p["tables"], roles, objects, p):
            key = (c["role"], c["object"], c["state"], c["rule"], c["quote"])
            if key not in {(x["role"], x["object"], x["state"], x["rule"], x["quote"]) for x in all_claims}:
                all_claims.append(c)

    cells = []
    for obj in objects:
        for role in roles:
            mine = [c for c in all_claims if c["object"] == obj["key"] and c["role"] == role["key"]]
            state, ev = resolve(mine)
            cells.append({"object": obj["key"], "role": role["key"], "state": state, "claims": ev})

    boundaries = []
    for obj in objects:
        mine = [c for c in all_claims if c["object"] == obj["key"]]
        granting = [c for c in mine if c["state"] in ("allow", "conflict")]
        stripped = [re.sub(r"\b(%s)\b" % "|".join(re.escape(a) for a in obj.get("aliases") or [obj["name"]]),
                           " ", c["quote"], flags=re.I) for c in granting]
        reasons = sorted({cue for q in stripped for cue in BOUNDARY_CUES
                          if re.search(r"\b%s" % re.escape(cue), q, re.I)})
        if any(c["rule"] == "only-clause" for c in mine):
            reasons.append("only-clause")
        if any(r["kind"] == "boundary" for r in roles
               if any(c["role"] == r["key"] and c["state"] == "allow" for c in mine)):
            reasons.append("a party outside the account has a documented claim")
        if reasons:
            boundaries.append({"object": obj["key"], "reasons": sorted(set(reasons))})

    counts = {
        "objects": len(objects), "roles": len(roles), "cells": len(cells),
        "unknown": sum(1 for c in cells if c["state"] == "unknown"),
        "allow": sum(1 for c in cells if c["state"] == "allow"),
        "deny": sum(1 for c in cells if c["state"] == "deny"),
        "conflict": sum(1 for c in cells if c["state"] == "conflict"),
        "boundary_rows": len(boundaries),
        "sources": len(pages),
    }
    model = {
        "schema": SCHEMA, "programme": prog, "target": man.get("target") or prog,
        "generated_at": dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
        "read_on": sorted({p["read_at"] for p in pages}),
        "sources": [{"url": p["url"], "kind": p["kind"], "why": p["why"], "read_at": p["read_at"],
                     "status": p["meta"].get("status"), "bytes": p["meta"].get("bytes"),
                     "sha256": p["meta"].get("sha256", "")[:16], "title": p["title"]} for p in pages],
        "roles": [{k: v for k, v in r.items() if k != "aliases"} for r in roles],
        "objects": [{"key": o["key"], "name": o["name"], "discovered_in": o["discovered_in"]} for o in objects],
        "cells": [{"object": c["object"], "role": c["role"], "state": c["state"],
                   "claims": [{"rule": e["rule"], "state": e["state"], "quote": e["quote"], "url": e["url"],
                               "read_at": e["read_at"]} for e in c["claims"]]} for c in cells],
        "boundaries": boundaries, "counts": counts,
    }
    json.dump(model, open(os.path.join(out_dir, JS), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    open(os.path.join(out_dir, MD), "w", encoding="utf-8").write(render(model, roles, objects))
    return model


def render(model: dict, roles: list[dict], objects: list[dict]) -> str:
    c = model["counts"]
    L: list[str] = []
    A = L.append
    A("# TARGET MODEL - %s" % model["target"])
    A("")
    A("Generated by `scripts/target-model.py` from the target's own documentation and from nothing else. No recon, "
      "no account, no request to the target beyond the pages below.")
    A("")
    A("**Built:** %s  **Pages read:** %d  **Read on:** %s"
      % (model["generated_at"], c["sources"], ", ".join(model["read_on"])))
    A("")
    A("**The grid:** %d objects x %d roles = %d cells. %d unknown, %d allow, %d deny, %d conflict, %d rows on a "
      "trust boundary." % (c["objects"], c["roles"], c["cells"], c["unknown"], c["allow"], c["deny"],
                           c["conflict"], c["boundary_rows"]))
    A("")
    A("## How to read a cell")
    A("")
    A("| cell | means |")
    A("| --- | --- |")
    A("| `allow` | a cited page says this role can do this to this object |")
    A("| `deny` | a cited page says this role cannot, or says only another role can |")
    A("| `conflict` | two cited pages disagree, or one sentence carries both a can and a cannot; both are quoted "
      "below and neither is resolved here |")
    A("| `unknown` | the documentation does not state it. This is not a gap in the model, it is the work: the "
      "product has not promised an answer, so what it actually does is unverified behaviour |")
    A("")
    A("A `deny` whose evidence rule is `only-clause` is derived: the page said \"only the Account Owner can ...\", "
      "which answers for every other role. It is marked so a lane can disagree with the inference.")
    A("")
    A("## The grid")
    A("")
    A("| object | " + " | ".join(r["name"] for r in roles) + " |")
    A("| --- | " + " | ".join("---" for _ in roles) + " |")
    for o in objects:
        row = []
        for r in roles:
            cell = next(x for x in model["cells"] if x["object"] == o["key"] and x["role"] == r["key"])
            row.append(cell["state"])
        A("| **%s** | %s |" % (o["name"], " | ".join(row)))
    A("")
    A("## The unknown cells, object by object")
    A("")
    A("These are the cells to test first. Each one is a behaviour the product has not documented, so a lane that "
      "reads the code path or sends the request is reading the only record there is.")
    A("")
    for o in objects:
        unk = [r["name"] for r in roles
               if next(x for x in model["cells"] if x["object"] == o["key"] and x["role"] == r["key"])["state"]
               == "unknown"]
        if unk:
            A("- **%s** (%d of %d unknown): %s" % (o["name"], len(unk), len(roles), ", ".join(unk)))
    A("")
    A("## Rows on a trust boundary")
    A("")
    A("A row is here because a cited page scopes access to it - to an inbox, to a plan, to an authenticated user, "
      "to the public - or because a party outside the account has a documented claim on it. These rows are where a "
      "permission check exists to be bypassed.")
    A("")
    A("| object | why it is a boundary |")
    A("| --- | --- |")
    for b in model["boundaries"]:
        name = next(o["name"] for o in objects if o["key"] == b["object"])
        A("| **%s** | %s |" % (name, ", ".join(b["reasons"])))
    A("")
    A("## Every claim, with the page it came from and the date it was read")
    A("")
    A("A row here is a sentence or table cell on the vendor's page. Nothing else in this file is evidence.")
    A("")
    for o in objects:
        rows = [x for x in model["cells"] if x["object"] == o["key"] and x["claims"]]
        if not rows:
            A("### %s" % o["name"])
            A("")
            A("No cited page states anything about this object for any role. Every cell in this row is unknown.")
            A("")
            continue
        A("### %s" % o["name"])
        A("")
        A("| role | state | rule | what the page says | page | read |")
        A("| --- | --- | --- | --- | --- | --- |")
        for x in rows:
            rname = next(r["name"] for r in roles if r["key"] == x["role"])
            for cl in x["claims"]:
                q = cl["quote"].replace("|", "\\|")
                A("| %s | %s | %s | %s | %s | %s |" % (rname, cl["state"], cl["rule"], q, cl["url"],
                                                       cl["read_at"]))
        A("")
    A("## Sources read")
    A("")
    A("| # | kind | page | title | status | bytes | sha256 (16) | read |")
    A("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for i, s in enumerate(model["sources"], 1):
        A("| %d | %s | %s | %s | %s | %s | %s | %s |" % (i, s["kind"], s["url"], (s["title"] or "")[:60],
                                                         s["status"], s["bytes"], s["sha256"], s["read_at"]))
    A("")
    A("## Roles in this model")
    A("")
    A("| role | kind | where it came from |")
    A("| --- | --- | --- |")
    for r in model["roles"]:
        A("| %s | %s | %s |" % (r["name"], r["kind"], r.get("discovered_in") or r.get("why") or ""))
    A("")
    A("A `declared-axis` role is one the documentation never describes - another account's member, usually. Its "
      "column exists so the cells read `unknown` out loud instead of being left out of the grid, because that "
      "column is the tenancy question every lane eventually asks.")
    A("")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- output

def summary_line(model: dict) -> str:
    c = model["counts"]
    return ("%d objects x %d roles = %d cells, %d unknown, %d on a trust boundary"
            % (c["objects"], c["roles"], c["cells"], c["unknown"], c["boundary_rows"]))


def cmd_build(args) -> int:
    model = build_model(args.repo, args.programme, args.out_dir, args.offline)
    if args.json:
        print(json.dumps(model, indent=1, ensure_ascii=False))
    else:
        folder = args.out_dir or os.path.join(args.repo, "programmes", args.programme)
        print("target-model/1  %s" % summary_line(model))
        print("wrote %s" % os.path.join(folder, MD))
        print("wrote %s" % os.path.join(folder, JS))
    return 0


def cmd_show(args) -> int:
    folder = args.out_dir or os.path.join(args.repo, "programmes", args.programme)
    path = os.path.join(folder, JS)
    if not os.path.isfile(path):
        sys.exit("no %s: run `build` first. A brief cannot print a model that was never generated." % path)
    model = json.load(open(path, encoding="utf-8"))
    if args.json:
        print(json.dumps(model, indent=1, ensure_ascii=False))
        return 0
    print("target-model/1  %s  %s" % (model["target"], summary_line(model)))
    for b in model["boundaries"]:
        print("  boundary: %s (%s)" % (b["object"], ", ".join(b["reasons"])))
    return 0


def prove() -> int:
    """Planted pages, one per behaviour, each with the answer the reader must give. No network."""
    import tempfile
    import shutil
    cases: list[tuple[str, bool, str]] = []

    def case(name, ok, detail=""):
        cases.append((name, ok, detail))

    roles_page = """<html><body><h1>Roles</h1>
      <p>Example offers 3 different user roles: the Owner, Administrators, and Members.</p>
      <p>Only the Owner can change billing information.</p>
      <p>Members cannot delete projects.</p>
      <p>Administrators can manage API keys.</p>
      <h2>Permissions</h2>
      <ul><li>Delete projects</li><li>Manage API keys</li><li>Change billing</li><li>View invoices</li></ul>
      </body></html>"""
    table_page = """<html><body><h1>Guest access</h1>
      <p>Guests have limited access.</p>
      <table><tr><th>Guests can \u2705</th><th>Guests cannot \u274c</th></tr>
      <tr><td>View invoices</td><td>Delete projects</td></tr></table>
      <p>Public collections are viewable by everyone who visits your site.</p>
      <p>Private collections are viewable only by authenticated Members.</p>
      </body></html>"""
    silent_page = """<html><body><h1>Widgets</h1><p>Widgets are created in the dashboard.</p></body></html>"""

    tmp = tempfile.mkdtemp(prefix="target-model-prove-")
    try:
        prog = os.path.join(tmp, "programmes", "demo")
        os.makedirs(prog)
        rp = os.path.join(tmp, "roles.html")
        tp = os.path.join(tmp, "table.html")
        sp = os.path.join(tmp, "silent.html")
        for p, body in ((rp, roles_page), (tp, table_page), (sp, silent_page)):
            open(p, "w", encoding="utf-8").write(body)
        man = {"target": "Example", "sources": [
            {"url": rp, "kind": "roles"}, {"url": tp, "kind": "help-centre"}, {"url": sp, "kind": "api-docs"}],
            "extra_roles": [{"name": "another account's user", "why": "the tenancy axis"}],
            "extra_objects": [{"name": "widgets", "why": "a page names it and states no permission for it"}]}
        json.dump(man, open(os.path.join(prog, MANIFEST), "w", encoding="utf-8"))
        model = build_model(tmp, "demo", None, offline=True)

        def cell(obj, role):
            return next(c for c in model["cells"] if c["object"] == obj and c["role"] == role)

        rkeys = {r["key"] for r in model["roles"]}
        okeys = {o["key"] for o in model["objects"]}
        case("the roles come from the page's own listing sentence",
             {"owner", "administrator", "member"} <= rkeys
             and len([r for r in model["roles"] if r["kind"] == "member"]) == 4,
             str(sorted(rkeys)))
        case("a role the vendor names only in a table header is still a column", "guest" in rkeys)
        case("the objects come from the page's own permission items",
             {"project", "api key", "billing", "invoice"} <= okeys, str(sorted(okeys)))
        case("a sentence states an allow", cell("api key", "administrator")["state"] == "allow")
        case("a sentence states a deny", cell("project", "member")["state"] == "deny")
        case("a deny is not read as an allow by the 'can' inside 'cannot'",
             cell("project", "member")["state"] != "allow")
        case("\"only X can\" gives X allow and every other role deny",
             cell("billing", "owner")["state"] == "allow"
             and cell("billing", "administrator")["state"] == "deny"
             and cell("billing", "member")["state"] == "deny")
        case("the derived deny is labelled, not passed off as a sentence",
             any(c["rule"] == "only-clause" for c in cell("billing", "administrator")["claims"]))
        case("an allow/deny table column is read as its header says",
             cell("invoice", "guest")["state"] == "allow" and cell("project", "guest")["state"] == "deny",
             "%s / %s" % (cell("invoice", "guest")["state"], cell("project", "guest")["state"]))
        case("an object a page names and never scopes produces unknown, never a blank",
             cell("widgets", "owner")["state"] == "unknown"
             and all(cell("widgets", r)["state"] == "unknown" for r in rkeys))
        case("a declared axis is never credited with a documented claim",
             all(c["rule"] == "only-clause" for x in model["cells"] if x["role"] == "another-account-s-user"
                 for c in x["claims"])
             and any(cell(o["key"], "another-account-s-user")["state"] == "unknown" for o in model["objects"]))
        case("a party the docs name at the edge becomes a column",
             any(r["kind"] == "boundary" for r in model["roles"]))
        case("a row scoped by 'only' is on a trust boundary",
             any(b["object"] == "billing" for b in model["boundaries"]), str(model["boundaries"]))
        case("every claim carries its page and the date it was read",
             all(c["url"] and c["read_at"] for x in model["cells"] for c in x["claims"]))
        case("the counts add up", model["counts"]["cells"] == model["counts"]["objects"] * model["counts"]["roles"])
        md = open(os.path.join(prog, MD), encoding="utf-8").read()
        case("the markdown carries the grid, the unknowns and the citations",
             "## The grid" in md and "## The unknown cells" in md and "| page | read |" in md)
        case("the markdown names every source page",
             all(s["url"] in md for s in model["sources"]))

        # a page that contradicts another page is a conflict, not a silent pick
        contra = os.path.join(tmp, "contra.html")
        open(contra, "w", encoding="utf-8").write(
            "<html><body><h1>API keys</h1><p>Administrators cannot manage API keys.</p></body></html>")
        man["sources"].append({"url": contra, "kind": "help-centre"})
        json.dump(man, open(os.path.join(prog, MANIFEST), "w", encoding="utf-8"))
        model2 = build_model(tmp, "demo", None, offline=True)
        c2 = next(c for c in model2["cells"] if c["object"] == "api key" and c["role"] == "administrator")
        case("two pages that disagree are reported as a conflict", c2["state"] == "conflict",
             "%s from %s" % (c2["state"], [x["url"].rsplit("/", 1)[-1] for x in c2["claims"]]))
        case("a conflict keeps both quotes",
             len({x["quote"] for x in c2["claims"]}) >= 2)

        # refusals: no manifest, and a source that cannot be read
        os.remove(os.path.join(prog, MANIFEST))
        try:
            build_model(tmp, "demo", None, offline=True)
            case("build refuses a programme with no manifest", False, "it did not refuse")
        except SystemExit as exc:
            case("build refuses a programme with no manifest", "no programmes/demo/TARGET-SOURCES.json" in str(exc),
                 str(exc)[:70])
        json.dump({"target": "X", "sources": [{"url": "https://example.invalid/nope", "kind": "roles"}]},
                  open(os.path.join(prog, MANIFEST), "w", encoding="utf-8"))
        try:
            build_model(tmp, "demo", None, offline=True)
            case("offline refuses a page it has not cached", False, "it did not refuse")
        except SystemExit as exc:
            case("offline refuses a page it has not cached", "not in the cache" in str(exc), str(exc)[:70])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print("  %-4s %s%s" % ("PASS" if ok else "FAIL", name, ("  (%s)" % detail) if detail and not ok else ""))
    print("target-model prove: %d case(s), %d failed" % (len(cases), len(bad)))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("build", cmd_build), ("show", cmd_show)):
        p = sub.add_parser(name)
        p.add_argument("--repo", default=".")
        p.add_argument("--programme", required=True)
        p.add_argument("--out-dir", default=None)
        p.add_argument("--json", action="store_true")
        if name == "build":
            p.add_argument("--offline", action="store_true",
                           help="read only the cache; refuse a page this run cannot read")
        p.set_defaults(fn=fn)
    pr = sub.add_parser("prove")
    pr.set_defaults(fn=lambda a: prove())
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
