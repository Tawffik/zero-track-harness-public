#!/usr/bin/env python3
"""target-structure - the target's structure, in the repo, before anything is hunted on it.

His words, 7 December, note 08 of the voice notes: "حدث كل ده بقى في الريبو أول بأول يعني ظبط الريبو كده،
اعمل الستركشر للترجت، خلي الريبو احترافي كده حط فيها بقى الجي إس ماب، الإند بوينت، الترجتس، الفلو،
السيرفس، كل حاجة" - and note 12, that a lane has to know how the system talks to itself before it
starts breaking it. Note 04 names the failure directly: a lane that opens a target for a few minutes
and leaves.

This is the link that says, per target, which of those parts the repository actually holds. It reads
the tree and writes `_shared/TARGET-STRUCTURE.md`.

It reports; it does not block by default. A structure check that fails because a lane named its file
something else teaches lanes to distrust the gate, so the verdict is written where a person reads it
and `--strict` is the only mode that returns non-zero. Every missing part prints the patterns it
tried, so the first run on a real target is a diagnosis and not an accusation.

    python3 scripts/target-structure.py --repo . --programme superdrug
    python3 scripts/target-structure.py --repo . --all --write
    python3 scripts/target-structure.py --repo . --programme superdrug --strict   # exit 2 if a part is missing
"""
from __future__ import annotations

import argparse
import glob
import os
import sys
import time

OUT = os.path.join("_shared", "TARGET-STRUCTURE.md")

# The parts he named, in his order, with the patterns each one may live under. Adding a pattern is a
# one-line change and it is the only thing to change when a lane's naming turns out to differ.
PARTS = [
    ("scope", "what the programme pays for and what is out of it",
     ["programmes/{p}/SCOPE.md", "programmes/{p}/scope.md", "programmes/{p}/*/SCOPE.md", "programmes/{p}/00-brief/*.md"]),
    ("endpoints", "the endpoints the target exposes, as the estate holds them",
     ["programmes/{p}/**/ENDPOINTS.md", "programmes/{p}/**/endpoints*.md", "programmes/{p}/recon/**/*.json",
      "programmes/{p}/**/endpoints/*.md"]),
    ("js", "the JavaScript and the source maps the front end ships",
     ["programmes/{p}/**/JS-MAP*.md", "programmes/{p}/**/js/*.js", "programmes/{p}/**/*js*.md", "programmes/{p}/**/jsmap*"]),
    ("flows", "the flows: who calls whom, and what is handed over",
     ["programmes/{p}/**/FLOW*.md", "programmes/{p}/**/flows/*.md", "programmes/{p}/**/*FLOW-PAIRS*"]),
    ("services", "the system map: which service talks to which",
     ["programmes/{p}/SYSTEM-MAP.md", "programmes/{p}/**/SYSTEM-MAP.md"]),
    ("attempts", "what has already been tried, with a verdict per attempt",
     ["programmes/{p}/attempts/*.md", "programmes/{p}/**/attempts/*.md"]),
]


def programmes(repo):
    base = os.path.join(repo, "programmes")
    if not os.path.isdir(base):
        return []
    return sorted(name for name in os.listdir(base)
                  if os.path.isdir(os.path.join(base, name)) and not name.startswith("_"))


def check(repo, programme):
    rows = []
    for part, why, patterns in PARTS:
        tried, hits = [], []
        for pat in patterns:
            full = pat.format(p=programme)
            tried.append(full)
            hits.extend(p for p in glob.glob(os.path.join(repo, full), recursive=True) if os.path.isfile(p))
        hits = sorted(set(os.path.relpath(h, repo) for h in hits))
        rows.append({"part": part, "why": why, "present": bool(hits), "hits": hits, "tried": tried})
    return rows


def work_file(repo, programme):
    """The target's own ranked work file, when it has one.

    Read from the directory rather than written into this file, because a dated map is replaced by the next
    one and a pointer carrying a date would outlive the file it names. A target with no `ATTACK-MAP-*.md`
    gets no line, which is the truth about it.
    """
    try:
        names = sorted(n for n in os.listdir(os.path.join(repo, "programmes", programme))
                       if n.startswith("ATTACK-MAP-") and n.endswith(".md"))
    except OSError:
        return None
    return "programmes/%s/%s" % (programme, names[-1]) if names else None


def render(repo, results, when):
    lines = [
        "# TARGET-STRUCTURE",
        "",
        "Written by `scripts/target-structure.py` at %s. Never hand-edited: the next run rewrites it." % when,
        "",
        "What the repository holds of each target's own structure, part by part, in the order the owner named",
        "them on 7 December: the scope, the endpoints, the JavaScript and its maps, the flows, the services and",
        "the attempts already made. A part that is absent is absent from the record, which is the only thing a",
        "lane can read after a reset.",
        "",
    ]
    for programme, rows in results:
        have = sum(1 for r in rows if r["present"])
        lines += ["## `%s` - %d of %d parts" % (programme, have, len(rows)), ""]
        wf = work_file(repo, programme)
        if wf:
            lines += ["**Work file:** `%s` - the ranked classes, the test that settles each, its status, its "
                      "owner, its dupe risk, and the class-to-knowledge wiring." % wf, ""]
        lines += ["| part | what it is for | in the repo | what matched |", "| --- | --- | --- | --- |"]
        for r in rows:
            if r["present"]:
                matched = ", ".join("`%s`" % h for h in r["hits"][:4]) + (" ..." if len(r["hits"]) > 4 else "")
            else:
                matched = "nothing; tried " + ", ".join("`%s`" % t for t in r["tried"])
            lines.append("| `%s` | %s | %s | %s |" % (r["part"], r["why"], "yes" if r["present"] else "**no**",
                                                      matched.replace("|", "/")))
        lines.append("")
    os.makedirs(os.path.join(repo, os.path.dirname(OUT)), exist_ok=True)
    with open(os.path.join(repo, OUT), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main(argv):
    ap = argparse.ArgumentParser(prog="target-structure")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--programme", default=None)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--write", action="store_true", help="write %s" % OUT)
    ap.add_argument("--strict", action="store_true", help="exit 2 when any part is missing")
    a = ap.parse_args(argv)

    repo = os.path.abspath(a.repo)
    # `--all` on a checkout with no programmes/ used to fall through to the line below and tell the caller to pass
    # `--all`, which is what it had just passed: a gate whose refusal names the wrong cause sends the next reader to
    # fix the thing that is already right. The two conditions are different and are now said differently.
    if a.all and not os.path.isdir(os.path.join(repo, "programmes")):
        print("::error::no programmes/ under %s: this checkout is not the estate, so --all has no target to read"
              % repo, file=sys.stderr)
        return 3
    names = [a.programme] if a.programme else (programmes(repo) if a.all else [])
    if not names:
        print("target-structure: name a programme with --programme, or --all for every one in programmes/")
        return 2

    results, incomplete = [], 0
    for name in names:
        if not os.path.isdir(os.path.join(repo, "programmes", name)):
            print("target-structure: no programmes/%s in this tree" % name)
            return 2
        rows = check(repo, name)
        results.append((name, rows))
        missing = [r["part"] for r in rows if not r["present"]]
        incomplete += len(missing)
        print("%-14s %d of %d parts%s" % (name, len(rows) - len(missing), len(rows),
                                          "" if not missing else " - missing: " + ", ".join(missing)))

    if a.write:
        render(repo, results, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        print("target-structure: wrote %s" % OUT)

    if a.strict and incomplete:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
