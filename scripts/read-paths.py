#!/usr/bin/env python3
"""read-paths - can a participant open the memory, the transcripts and the repositories, by path?

His instruction, 2026-12-12: the room's participants must be able to open, by path, the memory files,
the chat transcripts and the repositories. A brief that quotes a file is a copy, and a copy goes stale
the hour it is written; a path is either open or it is a defect, and a defect can be seen.

This check lists each class with the paths a participant opens and the route that opens it, and fails
when a path does not resolve in this tree. It does not copy anything and it does not judge content.

**A brief names paths, it does not quote a reading.** The finding of 2026-12-12 was a room brief that
quoted a reading taken at 21:05 the night before, so a lane answered from a copy and nothing could tell.
So a brief is judged too: it must name at least one path from the three classes, and a dated reading
stamp (`قراية 2026-12-11`, `reading 2026-12-11`) older than a day is a defect, because a stamp that old
in a brief is a quotation being presented as the present. `--room` adds that checkout's briefs.

Two kinds of participant, two routes:

  a lane in a sandbox     a checkout of Tawffik/bounty-targets. Every path below is a file in it.
  a room participant      the room's host, which reads Tawffik/bounty-targets over the GitHub API with
                          the token in the room repo's `config/github.token` (`app/lanes/tools.py`,
                          `gh()`), and the room repo's own checkout for its files. A model lane has no
                          filesystem of its own, so its prompt has to carry the paths and the host has
                          to resolve them; a path printed in a brief that the host cannot resolve is the
                          copy this check exists to prevent.

    python3 scripts/read-paths.py --repo . --check     # exit 1 on a path that does not resolve
    python3 scripts/read-paths.py --repo . --prove     # planted cases, then the tree
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import sys
import tempfile

# class -> [(path or glob, what it is)]. A glob is resolved to its newest match, because "the newest
# day file" is the path a participant wants and naming a fixed date would go stale by morning.
CLASSES = [
    ("memory files", [
        ("_shared/OWNER-RULES.md", "his numbered rules"),
        ("_shared/STATE.md", "the night's state in one screen"),
        ("_shared/DESIGN.md", "how the system works and the read order"),
        ("_knowledge/METHOD.md", "the method every stage runs on"),
        ("_shared/HEARD.md", "what he said, with ids (rebuilt by a wake every 30 min; the stamp is the edge)"),
    ]),
    ("chat transcripts", [
        ("_shared/HEARD.md", "every message and voice note, newest first, with its id - rebuilt by a wake every 30 min when there is something newer; the stamp is the edge"),
        ("_shared/TIMELINE.md", "the turning points of the whole relationship"),
        ("_shared/DAILY/*.md", "the day files, the newest of them"),
    ]),
    ("repositories", [
        ("_shared/AGENT-ROSTER.md", "the live agents, read from the scheduler"),
        ("_knowledge/LANES.md", "the lane registry"),
        ("programmes/_INDEX.md", "the programme queue"),
        ("scripts/lane-brief.py", "the brief a lane runs to open its work"),
    ]),
]


BRIEFS = ["_shared/LANE-BRIEF.md"]
# A pointer is a path that says the file moved. It resolves only if it also carries the route that opens
# the new location: a task agent reading "moved" with no command has to guess its way past it.
POINTER_GLOB = "_shared/VOICE-NOTES-*.md"
POINTER_TEXT = "is in the private repository"
ROUTE_TEXT = "tools github get-file-content"
ROOM_BRIEFS = ["app/lanes/brief.md"]
# A brief that says in its own header that it is superseded is a record of what was said, not the brief a lane
# reads now. Judging it as the brief asks it to be refreshed forever, which is how a record gets rewritten. The
# generator it names has to exist: "superseded" with nothing to read instead is the same defect, renamed.
SUPERSEDED = re.compile(r"Superseded by `([^`]+)`")
STAMP = re.compile(r"(?:قراية|reading)\s*[:\-]?\s*(\d{4}-\d{2}-\d{2})", re.I)


def brief_defects(text: str, where: str, now=None) -> list:
    """A brief must name paths, and a dated reading in it must not be older than a day."""
    import datetime as dt
    now = now or dt.date.today()
    problems = []
    named = [p for p, _ in [e for _, es in CLASSES for e in es] if p.split("*")[0] in text]
    if not named:
        problems.append("%s names no path from the three classes, so a lane reading it has no path to open" % where)
    stamps = STAMP.findall(text)
    if stamps:
        newest = max(stamps)
        try:
            age = (now - dt.date.fromisoformat(newest)).days
        except ValueError:
            age = 0
        if age >= 1:
            problems.append("%s quotes a reading from %s instead of naming paths (%d day(s) old): a lane reading it "
                            "answers from a copy" % (where, newest, age))
    return problems


def pointer_defects(repo: str) -> list:
    problems = []
    for p in sorted(glob.glob(os.path.join(repo, POINTER_GLOB))):
        text = open(p, encoding="utf-8", errors="replace").read()
        if POINTER_TEXT in text and ROUTE_TEXT not in text:
            problems.append("%s is a pointer to a private repository with no route in it: a task agent reading it "
                            "has to guess the command" % os.path.relpath(p, repo))
    return problems


def resolve(repo: str, pattern: str) -> tuple:
    """(the path that resolves, or None). A glob resolves to its newest match."""
    if "*" in pattern:
        hits = sorted(glob.glob(os.path.join(repo, pattern)))
        hits = [h for h in hits if os.path.getsize(h) > 0]
        if not hits:
            return None, 0
        newest = hits[-1]
        return os.path.relpath(newest, repo), os.path.getsize(newest)
    p = os.path.join(repo, pattern)
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        return None, 0
    return pattern, os.path.getsize(p)


# A path a document names, in backticks, with at least one slash. STATE.md is the file every header in the
# estate points at, so a path it names is a path a lane will try to open.
NAMED_IN_STATE = re.compile(r"`([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.<>:{}-]+)+/?)`")
# A bare filename with an extension carries no directory, so it resolves if any file in the tree has that name.
# `ABH-VERIFIERS.json` was the second false claim in STATE.md and it has no slash, so the path rule missed it.
BARE_NAME_IN_STATE = re.compile(r"`([A-Za-z0-9_-]+\.[A-Za-z0-9]+)`")


def state_named_defects(repo: str) -> list:
    """Every path named inside `_shared/STATE.md` must exist in the tree.

    His ruling of 2026-12-12: STATE.md named `.github/workflows/hourly.yml`, which exists in no repository,
    and `ABH-VERIFIERS.json`, which exists nowhere at all - a file that says the work is running, describing
    a runner the record does not contain. Narrow on purpose: only paths named in STATE.md, only existence,
    no other rule. A path with a `{`, `<` or `*` in it is a template rather than a path and is skipped.
    """
    p = os.path.join(repo, "_shared", "STATE.md")
    if not os.path.exists(p):
        return ["_shared/STATE.md does not exist, so no path it names can be checked"]
    problems = []
    text = open(p, encoding="utf-8", errors="replace").read()
    for m in NAMED_IN_STATE.finditer(text):
        rel = m.group(1).rstrip("/")
        if rel.startswith("http") or any(c in rel for c in "{<>*"):
            continue
        if not os.path.exists(os.path.join(repo, rel)):
            problems.append("_shared/STATE.md names %s and it does not exist in the tree" % rel)
    names = set()
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "__pycache__")]
        names.update(filenames)
    for m in BARE_NAME_IN_STATE.finditer(text):
        name = m.group(1)
        if name not in names:
            problems.append("_shared/STATE.md names %s and no file of that name exists in the tree" % name)
    return problems


def check(repo: str, room: str | None = None) -> list:
    problems = []
    for klass, entries in CLASSES:
        for pattern, what in entries:
            path, size = resolve(repo, pattern)
            if path is None:
                problems.append("%s: %s (%s) does not resolve" % (klass, pattern, what))
    problems.extend(pointer_defects(repo))
    problems.extend(state_named_defects(repo))
    for rel in BRIEFS:
        p = os.path.join(repo, rel)
        if os.path.exists(p):
            problems.extend(brief_defects(open(p, encoding="utf-8", errors="replace").read(), rel))
    if room:
        for rel in ROOM_BRIEFS:
            p = os.path.join(room, rel)
            if os.path.exists(p):
                text = open(p, encoding="utf-8", errors="replace").read()
                m = SUPERSEDED.search(text)
                if m:
                    live = os.path.join(room, m.group(1))
                    if not os.path.exists(live):
                        problems.append("room %s says it is superseded by %s, and that file does not exist: the "
                                        "lane has nothing to read" % (rel, m.group(1)))
                    continue
                problems.extend(brief_defects(text, "room " + rel))
    return problems


def matrix(repo: str) -> None:
    print("READ PATHS - what a participant opens, and the route that opens it")
    print("=" * 78)
    print("a lane in a sandbox : a checkout of Tawffik/bounty-targets; every path below is a file in it")
    print("a room participant  : the host reads the same paths over the GitHub API (app/lanes/tools.py, gh())")
    print()
    for klass, entries in CLASSES:
        print("%s" % klass.upper())
        for pattern, what in entries:
            path, size = resolve(repo, pattern)
            if path is None:
                print("  DEAD   %-34s %s" % (pattern, what))
            else:
                print("  OPEN   %-34s %7d bytes  %s" % (path, size, what))
        print()
    print("agent-only, with no path from a room: the live observation database (`tools observations sql`)")
    print("and the memory filesystem. The estate's own copies above are the path a participant uses.")


def prove() -> int:
    cases = []

    def case(name, ok, detail=""):
        cases.append((name, ok, detail))

    tmp = tempfile.mkdtemp(prefix="read-paths-prove-")
    try:
        root = os.path.join(tmp, "repo")
        os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
        os.makedirs(os.path.join(root, "_knowledge"), exist_ok=True)
        os.makedirs(os.path.join(root, "programmes"), exist_ok=True)
        os.makedirs(os.path.join(root, "scripts"), exist_ok=True)
        for rel in ("_shared/OWNER-RULES.md", "_shared/STATE.md", "_shared/DESIGN.md", "_shared/HEARD.md",
                    "_shared/TIMELINE.md", "_shared/AGENT-ROSTER.md", "_knowledge/METHOD.md",
                    "_knowledge/LANES.md", "programmes/_INDEX.md", "scripts/lane-brief.py"):
            with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                fh.write("a line\n")
        os.makedirs(os.path.join(root, "_shared", "DAILY"), exist_ok=True)
        for d in ("2026-12-10", "2026-12-11"):
            with open(os.path.join(root, "_shared", "DAILY", d + ".md"), "w", encoding="utf-8") as fh:
                fh.write("a day\n")
        case("a tree with every path resolves", not check(root), "; ".join(check(root)))

        os.remove(os.path.join(root, "_shared/HEARD.md"))
        problems = check(root)
        case("a missing transcript path is refused",
             any("HEARD.md" in p for p in problems), "; ".join(problems))
        with open(os.path.join(root, "_shared/HEARD.md"), "w", encoding="utf-8") as fh:
            fh.write("a line\n")

        open(os.path.join(root, "_shared/STATE.md"), "w").close()
        problems = check(root)
        case("an empty file is not a path that resolves",
             any("STATE.md" in p for p in problems), "; ".join(problems))
        with open(os.path.join(root, "_shared/STATE.md"), "w", encoding="utf-8") as fh:
            fh.write("a line\n")

        with open(os.path.join(root, "_shared", "STATE.md"), "w", encoding="utf-8") as fh:
            fh.write("run.py كل ساعة (`.github/workflows/hourly.yml` مع run log)\n")
        problems = check(root)
        case("a path named inside STATE.md that does not exist is refused",
             any("hourly.yml" in p for p in problems), "; ".join(problems))
        with open(os.path.join(root, "_shared", "STATE.md"), "w", encoding="utf-8") as fh:
            fh.write("17 فيريفاير (`ABH-VERIFIERS.json` مولّد من الـpin)\n")
        problems = check(root)
        case("a bare filename named inside STATE.md that exists nowhere is refused",
             any("ABH-VERIFIERS" in p for p in problems), "; ".join(problems))
        with open(os.path.join(root, "_shared", "STATE.md"), "w", encoding="utf-8") as fh:
            fh.write("run.py كل ساعة (`.github/workflows/loop.yml` مع run log)\n")
        os.makedirs(os.path.join(root, ".github", "workflows"), exist_ok=True)
        with open(os.path.join(root, ".github", "workflows", "loop.yml"), "w", encoding="utf-8") as fh:
            fh.write("on: schedule\n")
        problems = check(root)
        case("the same sentence with a path that exists is not refused",
             not any("loop.yml" in p for p in problems), "; ".join(problems))

        problems = check(root)
        case("the day-file glob resolves to the newest one",
             not any("DAILY" in p for p in problems), "; ".join(problems))
        os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
        with open(os.path.join(root, "_shared", "LANE-BRIEF.md"), "w", encoding="utf-8") as fh:
            fh.write("read _shared/STATE.md and _shared/HEARD.md before you work\n")
        os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
        with open(os.path.join(root, "_shared", "VOICE-NOTES-2026-12-08.md"), "w", encoding="utf-8") as fh:
            fh.write("`x` is in the private repository `Tawffik/owner-words`, at `x`, since 2026-12-09.\n"
                     "`tools github get-file-content --owner Tawffik --repo owner-words --path x`\n")
        case("a pointer with a route passes", not pointer_defects(root), "; ".join(pointer_defects(root)))
        with open(os.path.join(root, "_shared", "VOICE-NOTES-2026-12-08.md"), "w", encoding="utf-8") as fh:
            fh.write("`x` is in the private repository `Tawffik/owner-words`, at `x`, since 2026-12-09.\n")
        case("a pointer with no route is refused", any(
            "no route in it" in p for p in pointer_defects(root)), "; ".join(pointer_defects(root)))
        with open(os.path.join(root, "_shared", "VOICE-NOTES-2026-12-08.md"), "w", encoding="utf-8") as fh:
            fh.write("`x` is in the private repository `Tawffik/owner-words`.\n"
                     "`tools github get-file-content --owner Tawffik --repo owner-words --path x`\n")

        case("a brief that names paths passes", not brief_defects(
            open(os.path.join(root, "_shared", "LANE-BRIEF.md"), encoding="utf-8").read(), "brief"))

        case("a brief that names no path is refused", any(
            "names no path" in p for p in brief_defects("a brief with no paths at all", "brief")))

        case("a brief quoting a reading from last night is refused", any(
            "quotes a reading from" in p for p in brief_defects(
                "_shared/STATE.md (قراية 2026-12-11 بين 21:05 و21:50)", "brief", now=__import__("datetime").date(2026, 12, 12))))

        case("a brief built this morning is not refused", not brief_defects(
            "_shared/STATE.md (قراية 2026-12-12 01:40)", "brief", now=__import__("datetime").date(2026, 12, 12)))

        path, size = resolve(root, "_shared/DAILY/*.md")
        case("the newest day file is the one it names", path.endswith("2026-12-11.md"), str(path))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print(("PASS  " if ok else "FAIL  ") + name + (("  [%s]" % detail) if detail and not ok else ""))
    print()
    print("%d of %d planted cases behaved as declared." % (len(cases) - len(bad), len(cases)))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="the paths a participant opens, and the route that opens them")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--room", default=None,
                    help="a room checkout, to judge its briefs too; defaults to ../room when it exists")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if args.prove:
        rc = prove()
        if rc:
            return rc
        print("\nNow the real tree:")
    room = args.room or ("../room" if os.path.isdir(os.path.join("..", "room", "app", "lanes")) else None)
    if room and not os.path.isdir(room):
        print("room briefs: not measured, no checkout at %s" % room)
        room = None
    matrix(args.repo)
    problems = check(args.repo, room)
    if problems:
        print()
        for p in problems:
            print("DEFECT: %s" % p)
        return 1
    print()
    print("CLEAN - every path a participant opens resolves in this tree.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
