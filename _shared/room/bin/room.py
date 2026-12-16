#!/usr/bin/env python3
"""The room: one append-only log, rooms as views of it.

    room.py add --room X --actor Y --did "..." [--found "..."] [--needs room:actor] [--refs "..."]
    room.py add --answer N-003 --actor Y --did "what answered it" [--refs "..."]
    room.py read --room X [--since ISO] [-n 20]
    room.py needs

Standard library only. Every entry is one JSON object on one line in ../log.jsonl, and nothing else is
ever written to that file. A need is never edited closed: answering it appends a line that names it.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
LOG = os.path.join(HERE, os.pardir, "log.jsonl")
ACTORS = os.path.join(HERE, os.pardir, "actors.txt")
ROSTER = os.path.join(ROOT, "_shared", "AGENT-ROSTER.md")
ROOMS = ("models", "bounty", "github", "memory", "harness")
NOTHING = "مفيش"


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def die(msg):
    sys.stderr.write("room: REFUSED - %s\n" % msg)
    return 2


def load():
    if not os.path.exists(LOG):
        return []
    out = []
    with open(LOG, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                sys.stderr.write("room: line %d of the log is not JSON; skipped, not repaired\n" % n)
    return out


def append(entry):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def known_actors():
    """The lanes and agents a need may name: the hand list, the roster, and anyone already in the log."""
    names = set()
    if os.path.exists(ACTORS):
        for line in open(ACTORS, encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            if line:
                names.add(line.lower())
    if os.path.exists(ROSTER):
        for line in open(ROSTER, encoding="utf-8"):
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0].startswith("agent-"):
                names.add(cells[0].lower())
                names.add(cells[1].lower())
    for r in load():
        if r.get("actor"):
            names.add(r["actor"].strip().lower())
    return names


def next_need_id(rows):
    n = 0
    for r in rows:
        m = re.fullmatch(r"N-(\d+)", r.get("need_id") or "")
        if m:
            n = max(n, int(m.group(1)))
    return "N-%03d" % (n + 1)


def open_needs(rows):
    answered = {r.get("answers") for r in rows if r.get("answers")}
    return [r for r in rows
            if r.get("needs") and r["needs"] != NOTHING and r.get("need_id") not in answered]


def cmd_add(a):
    for name in ("actor", "did"):
        if not (getattr(a, name) or "").strip():
            return die("--%s is required and cannot be empty" % name)
    rows = load()

    if a.answer:
        target = [r for r in rows if r.get("need_id") == a.answer]
        if not target:
            return die("%s is not a need in the log" % a.answer)
        if not a.room:
            a.room = target[0].get("room")
        if a.room not in ROOMS:
            return die("room must be one of %s" % ", ".join(ROOMS))
        if a.answer in {r.get("answers") for r in rows if r.get("answers")}:
            return die("%s is already answered" % a.answer)
        entry = {"ts": now_iso(), "room": a.room, "actor": a.actor.strip(), "did": a.did.strip(),
                 "answers": a.answer, "refs": (a.refs or "").strip()}
        append(entry)
        print("%s %s %s answers %s" % (entry["ts"], entry["room"], entry["actor"], a.answer))
        return 0

    if a.room not in ROOMS:
        return die("room must be one of %s" % ", ".join(ROOMS))

    needs = (a.needs or NOTHING).strip()
    if needs != NOTHING:
        if ":" not in needs:
            return die("--needs is written as room:actor, not %r" % needs)
        room, _, who = needs.partition(":")
        if room not in ROOMS:
            return die("%r is not a room; a need names one of %s" % (room, ", ".join(ROOMS)))
        if not who.strip():
            return die("--needs names a room but no actor: %r" % needs)
        if who.strip().lower() not in known_actors():
            return die("%r is not a lane or agent this room can see; name an existing one in "
                       "_shared/room/actors.txt, or say in --found what is missing instead" % who)

    entry = {"ts": now_iso(), "room": a.room, "actor": a.actor.strip(), "did": a.did.strip(),
             "found": (a.found or NOTHING).strip(), "needs": needs,
             "refs": (a.refs or "").strip()}
    if needs != NOTHING:
        entry["need_id"] = next_need_id(rows)
    append(entry)
    print("%s %s %s%s" % (entry["ts"], entry["room"], entry["actor"],
                          (" need " + entry["need_id"]) if "need_id" in entry else ""))
    return 0


def cmd_read(a):
    if a.room not in ROOMS:
        return die("room must be one of %s" % ", ".join(ROOMS))
    rows = [r for r in load() if r.get("room") == a.room]
    if a.since:
        rows = [r for r in rows if r.get("ts", "") >= a.since]
    if a.n:
        rows = rows[-a.n:]
    for r in reversed(rows):
        print("%s  %s" % (r.get("ts"), r.get("actor")))
        print("  DID: %s" % r.get("did", ""))
        if r.get("answers"):
            print("  ANSWERS: %s" % r["answers"])
        else:
            print("  FOUND: %s" % r.get("found", NOTHING))
            print("  NEEDS: %s%s" % (r.get("needs", NOTHING),
                                     ("  [" + r["need_id"] + "]") if r.get("need_id") else ""))
        if r.get("refs"):
            print("  REFS: %s" % r["refs"])
    print("(%d entries in %s)" % (len(rows), a.room))
    return 0


def cmd_needs(a):
    rows = load()
    opens = open_needs(rows)
    if not opens:
        print("no open needs")
        return 0
    for r in opens:
        print("%s  %s  %s/%s -> %s   (%s)" % (r.get("need_id"), r.get("ts"), r.get("room"),
                                              r.get("actor"), r["needs"], r.get("refs") or "no ref"))
    print("(%d open)" % len(opens))
    return 0


def main():
    p = argparse.ArgumentParser(description="one append-only log, rooms as views of it")
    sub = p.add_subparsers(dest="cmd", required=True)

    add = sub.add_parser("add")
    add.add_argument("--room", help="required, except with --answer, which takes the answered need's room")
    add.add_argument("--actor", required=True)
    add.add_argument("--did", required=True)
    add.add_argument("--found")
    add.add_argument("--needs")
    add.add_argument("--answer")
    add.add_argument("--refs")
    add.set_defaults(func=cmd_add)

    read = sub.add_parser("read")
    read.add_argument("--room", required=True)
    read.add_argument("--since")
    read.add_argument("-n", type=int, default=20)
    read.set_defaults(func=cmd_read)

    needs = sub.add_parser("needs")
    needs.set_defaults(func=cmd_needs)

    a = p.parse_args()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
