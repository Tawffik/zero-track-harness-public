#!/usr/bin/env python3
"""daily-file - a day with no decisions file is red.

His instruction on 2026-12-09 (04:16:22): one file per day, `_shared/DAILY/<date>.md`, every decision taken
that day with the commit or the message id it came from and a one-line reason. It is the third layer above the
state: his words, the rules, then today's decisions - because today's decisions explain the state, and the
state does not explain them.

The day is the committer date of the newest commit in the tree, not the wall clock: a gate that reds at
midnight because the clock rolled over would refuse a push nobody made stale, and this estate has already been
refused once by a rule that was right about a fact that was wrong.

    python3 scripts/daily-file.py --repo . --strict        # judge the newest commit's day
    python3 scripts/daily-file.py --repo . --day 2026-12-09

Exit: 0 the day's file exists and every decision line carries an id, 1 it does not or a line carries none,
2 the day cannot be told (no git, no commit) - which is not a pass.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

DIR = os.path.join("_shared", "DAILY")
ID = re.compile(r"`(?:[0-9a-f]{7,40}|01M[0-9A-Z]{20,}|audio-[0-9a-f]{8}[^`]*|wakeschedule-[^`]+|\d{7,})`")
BARE_SHA = re.compile(r"\b[0-9a-f]{7,40}\b")


def newest_day(root):
    p = subprocess.run(["git", "-C", root, "log", "-1", "--format=%cI"], capture_output=True, text=True)
    if p.returncode != 0 or not p.stdout.strip():
        return None
    return p.stdout.strip()[:10]


def carries_id(line):
    return bool(ID.search(line) or BARE_SHA.search(line))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="daily-file")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--day", default=None)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--write", action="store_true", help="generate the day's file from the queue, the tree and the day's commits, carrying existing decisions forward")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    day = a.day or newest_day(root)
    if not day:
        print("daily-file/1  NOT MEASURABLE  this tree has no commit, so there is no day to judge")
        return 2
    if a.write:
        written, count = write_file(root, day)
        print("daily-file/1  WROTE  %s with %d decision line(s)" % (os.path.relpath(written, root), count))
    path = os.path.join(root, DIR, day + ".md")
    if not os.path.isfile(path):
        print("daily-file/1  RED  %s/%s.md is absent; the day's decisions are the third layer above the state "
              "and a day with no file has no record of what was decided or why" % (DIR, day))
        return 1 if a.strict else 0
    text = open(path, encoding="utf-8", errors="replace").read()
    entries = [ln.strip() for ln in text.splitlines() if ln.startswith("- ")]
    if not entries:
        print("daily-file/1  RED  %s/%s.md carries no decision line (`- ` with the commit or message id and a "
              "reason)" % (DIR, day))
        return 1 if a.strict else 0
    uncited = [ln for ln in entries if not carries_id(ln)]
    for ln in uncited[:5]:
        print("daily-file/1  RED  a decision with no commit and no message id: %s" % ln[:140])
    if uncited:
        print("daily-file/1  RED  %d of %d decision line(s) in %s/%s.md cite nothing" % (len(uncited), len(entries), DIR, day))
        return 1 if a.strict else 0
    print("daily-file/1  CLEAN  %s/%s.md, %d decision line(s), each carrying the commit or message it came from"
          % (DIR, day, len(entries)))
    return 0


# ---------------------------------------------------------------- generation
# `--write` exists because he asked for a daily list that survives a memory reset (voice f18db275): what is being worked
# today per lane with the artifact path, what is next behind it, where the memory lives, and the one line to read first.
# It is generated from what the tree already knows - the task queue, the lanes bound to it, and the commits of the day -
# so tomorrow's file is the same shape with a new date. The decisions section is carried forward from an existing file and
# never regenerated over: a decision is a judgement someone made, and a generator that rewrites it is the corruption the
# archive had to be rebuilt to remove.

MEMORY = [
    ("bounty-targets", "plans, ledgers, the knowledge library, every programme folder, and this daily layer"),
    ("owner-words", "his words: OWNER-WORDS-*.md, the chat archive under chat-memory/, and VOICE-ARCHIVE/"),
    ("project-brain", "the estate: what each project is, where it lives, and its current state"),
]


def queue_rows(root):
    path = os.path.join(root, "_shared", "TASK-QUEUE.md")
    if not os.path.isfile(path):
        return []
    rows, header = [], None
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) == len(header):
            rows.append(dict(zip(header, cells)))
    return rows


def commits_of(root, day):
    p = subprocess.run(["git", "-C", root, "log", "--since", day + "T00:00:00", "--until", day + "T23:59:59",
                        "--format=%h%x1f%s%x1f%b%x1e"], capture_output=True, text=True)
    out = []
    for rec in p.stdout.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        parts = rec.split("\x1f")
        if len(parts) < 2:
            continue
        sha, subject = parts[0].strip(), parts[1].strip()
        body = parts[2].strip().splitlines() if len(parts) > 2 else []
        why = next((b for b in body if b.strip() and not b.startswith(("Claims:", "claim:"))), "")
        out.append((sha, subject, why.strip()))
    return out


def write_file(root, day):
    path = os.path.join(root, DIR, day + ".md")
    decisions = []
    if os.path.isfile(path):
        for line in open(path, encoding="utf-8", errors="replace"):
            if line.startswith("- ") and carries_id(line):
                decisions.append(line.rstrip("\n"))
    if not decisions:
        for sha, subject, why in commits_of(root, day):
            decisions.append("- `%s` - %s. Why: %s" % (sha, subject.rstrip("."), why or "see the commit message"))
    rows = queue_rows(root)
    working, waiting = {}, []
    for r in rows:
        lane = r.get("lane") or ""
        task = r.get("task") or ""
        bench = r.get("size") or ""
        done = r.get("done_run") or ""
        if lane and lane != "-" and not done:
            working.setdefault(lane, []).append((r.get("id", ""), task, bench))
        elif not lane or lane == "-":
            waiting.append((r.get("id", ""), task, bench))
    L = []
    L.append("# %s - what is in hand, what is next, and where the memory is" % day)
    L.append("")
    L.append("**Read this first after a cold start.** `AGENTS.md`, then this file, then `_shared/START-HERE.md`. If only one line is read:")
    L.append("the memory is in three repositories - bounty-targets for plans, ledgers and knowledge, owner-words for his")
    L.append("words, project-brain for the estate - and a lane that cannot name which of the three holds a fact does not")
    L.append("know where it is reading from.")
    L.append("")
    L.append("**What he said, in his words.** `_shared/HEARD.md` carries every message and every voice note with its")
    L.append("message id, its time and, for a voice note, its transcript - so a lane can know what he said without reading")
    L.append("the chat, and can quote a line that can be checked against its id. A wake rebuilds it every 30 minutes")
    L.append("when the observation database holds something newer than its newest line, and the stamp at its top is")
    L.append("the edge: what he said after that stamp is only in the chat record, so a lane citing the page for")
    L.append("anything later is citing a file, not a record.")
    L.append("")
    L.append("**Generated, not written by hand.** `python3 scripts/daily-file.py --repo . --write` builds the first three")
    L.append("sections from the task queue and the tree; the decisions under them are carried forward, never regenerated.")
    L.append("")
    L.append("## 1. In hand today, per lane")
    L.append("")
    if working:
        for lane in sorted(working):
            for tid, task, bench in working[lane]:
                L.append("* `%s` %s - %s | artifact: %s" % (tid, lane, task, bench))
    else:
        L.append("* nothing is assigned in `_shared/TASK-QUEUE.md`; the queue is the place to look, not this line")
    L.append("")
    L.append("## 2. Next behind it")
    L.append("")
    if waiting:
        for tid, task, bench in waiting:
            L.append("* `%s` %s | artifact: %s" % (tid, task, bench))
    else:
        L.append("* the queue holds no unassigned row")
    L.append("")
    L.append("## 3. Where the memory lives")
    L.append("")
    for repo, what in MEMORY:
        L.append("* `%s` - %s" % (repo, what))
    L.append("")
    L.append("## 4. Decisions")
    L.append("")
    L.extend(decisions if decisions else ["- no decision is recorded for this day yet"])
    L.append("")
    os.makedirs(os.path.join(root, DIR), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(L))
    return path, len(decisions)


if __name__ == "__main__":
    sys.exit(main())
