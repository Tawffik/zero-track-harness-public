#!/usr/bin/env python3
"""
State sources: every state a register records has to say what it was read from, and there are only four answers.

Why this exists. On 2026-12-10 a HackerOne row was carried as a state - "blocked until 18 February" - when it was a
sentence in a brief. Nothing in the tree said it, no mail carried it, and no page was read to produce it. The claim was
never sourced at all rather than sourced and gone stale, and it survived because nothing in the register asked which
class of evidence a state came from.

The four classes, strongest first:

  page   a signed-in page read. This is the only class that is a state of the platform.
  mail   the platform's own message. A platform artefact and a reading of it, weaker than a page, and not a brief.
  vault  a credential exists in the vault. Says the login exists, not that it works.
  brief  a document a person wrote: a lane brief, his own report, "the record's word". Evidence of what someone said,
         never of what the platform does.

The check reds on a register row that names none of the four. It does not judge whether the class is good enough for the
claim - a row that says `mail` where the claim needs `page` is a judgement for the reader, and the class is what makes
that judgement possible. Rows that predate this check are listed in `scripts/state_source_baseline.txt`, one id per
line, and the count prints on every run because it has to reach zero; a new row cannot join the baseline without a line
someone wrote on purpose.

Usage:
  python3 scripts/state-source.py --repo . --check
  python3 scripts/state-source.py --repo . --baseline     # print the current unclassified ids, to be reviewed by hand

Exit codes: 0 clean, 1 a row names no source class, 2 not measurable (a register is missing).
"""

from __future__ import annotations

import argparse
import os
import re
import sys

BASELINE = os.path.join("scripts", "state_source_baseline.txt")
SOURCES = [
    (os.path.join("_shared", "ACCOUNTS.md"), "account"),
    (os.path.join("submissions", "OUTCOMES.md"), "outcome"),
]

CLASSES = (
    # a signed-in page read
    ("page", re.compile(r"\b(page|dashboard|licences?|profile)\s+(page\s+)?read\b|\bread at \d{1,2}:\d{2}"
                        r"|\bsigned in on\b|\bthe platform'?s own\b|\bthe page\b|\bread-back\b"
                        r"|\bre-measured live\b|\btriager'?s (answer|own activity)\b|\bcomment \d{9,}", re.I)),
    # the platform's own message, named by a mail id or a dated mail
    ("mail", re.compile(r"\bmail\b|\be-?mail\b|\bmessage [0-9a-f]{8,}|\bmailbox\b|\b[0-9a-f]{16}\b", re.I)),
    # a credential exists
    ("vault", re.compile(r"\bvault\b", re.I)),
    # something a person wrote
    ("brief", re.compile(r"\bbrief\b|\bhis report\b|\bthe record'?s word\b|\bno commit here\b|\bnot recorded\b"
                         r"|\bnever read\b|\bunread\b", re.I)),
)


def rows_text(text: str, rel: str) -> list[dict]:
    """Every register row in `text`, as {id, body, raw}.

    `body` is what the class is derived from and `raw` is the line as written, so a gate that judges only the rows a
    push changed can map a changed line back to the row it belongs to without parsing the register a second way.
    """
    kind = "outcome" if rel.endswith("OUTCOMES.md") else "account"
    out = []
    for line in text.splitlines():
        # `OUTCOMES.md` writes its register without a leading pipe - `O-04 | file | ...` - so the test is on the shape
        # of the row, not on a table border. A register that is not read is a register this check silently passes.
        if not (line.startswith("|") or re.match(r"^O-\d+\s*\|", line)):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or set("".join(cells)) <= set("-: "):
            continue
        head = cells[0]
        if head.lower() in ("account", "platform", "config", "what", "slug", "row"):
            continue
        if kind == "outcome":
            if not re.match(r"^O-\d+$", head):
                continue
            # the last column is the commit that carries the row's evidence in the tree, and it is a different question
            # from what the state was read from. Reading the whole line made 18 rows `brief` because their commit cell
            # says "his report, no commit here" while their source cell names a platform mail. The class comes from the
            # state and the source columns; the commit column says whether the tree can point at it.
            out.append({"id": head, "body": " | ".join(cells[:13]), "raw": line})
        else:
            # the money and hosting tables: the row names an account and carries an Evidence column. The browser-config
            # table is a mapping of which account is signed in where, not a state, and it is skipped by name.
            if len(cells) not in (4, 5) or head.startswith("config-"):
                continue
            out.append({"id": "account:" + head, "body": line, "raw": line})
    return out


def rows(path: str, kind: str):
    """Yield (row_id, text) for each register row that carries a state."""
    rel = os.path.basename(path)
    text = open(path, encoding="utf-8", errors="replace").read()
    for row in rows_text(text, rel):
        yield row["id"], row["body"]


STRONG_BRIEF = re.compile(r"\bnever read\b|\bunread\b|\bthe record'?s word\b|\bbrief\b|\bhis report\b"
                          r"|\bno commit here\b", re.I)


def classify(text: str) -> str | None:
    """The class a row names, strongest marker first.

    A row that says its verdict was never read is a `brief` row even when it also mentions a page: the page is what was
    consulted and the class is what the state rests on. Ordering this wrong read three `unread` rows as `page` on the
    first run, which would have been a check that flatters the register.
    """
    if STRONG_BRIEF.search(text):
        return "brief"
    for name, pattern in CLASSES:
        if pattern.search(text):
            return name
    return None


def baseline(repo: str) -> list[str]:
    path = os.path.join(repo, BASELINE)
    if not os.path.isfile(path):
        return []
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if line:
            out.append(line)
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Every register state names what it was read from.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--baseline", action="store_true", help="print the ids that name no class, for review")
    args = ap.parse_args(argv)
    repo = os.path.abspath(args.repo)

    missing = [p for p, _ in SOURCES if not os.path.isfile(os.path.join(repo, p))]
    if missing:
        print("state-source  NOT MEASURABLE  %s not in this tree, so the registers were not read"
              % ", ".join(missing))
        return 2

    seen, unclassified = 0, []
    for rel, kind in SOURCES:
        for row_id, text in rows(os.path.join(repo, rel), kind):
            seen += 1
            if classify(text) is None:
                unclassified.append("%s\t%s" % (rel, row_id))

    known = set(baseline(repo))
    new = [u for u in unclassified if u not in known]
    print("state-source/1  rows:%d  unclassified:%d  baselined:%d" % (seen, len(unclassified), len(known)))
    print("  the baseline is debt: %d row(s) name no source class and have to reach zero" % len(known))
    if args.baseline:
        for u in sorted(unclassified):
            print(u)
        return 0
    if new:
        print("::error::a register row records a state and names no source class (page, mail, vault, brief):")
        for u in sorted(new):
            print("  " + u)
        print("  name the class and the artefact beside it, or add the id to %s with a reason" % BASELINE)
        return 1
    print("state-source  CLEAN  every register row names a source class")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
