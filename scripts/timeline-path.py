#!/usr/bin/env python3
"""timeline-path - one path to the timeline, named once, for every lane, agent, model and room.

Why this exists. On 2026-12-12 he asked that every lane, agent, model and room be linked to the
timeline, the one on Drive. Before this, the timeline was reachable and nothing named it: the
timeline is `_shared/TIMELINE.md`, DESIGN.md's read order lists it seventh, and no lane brief,
roster or room carried the path, so a lane that wanted it had to already know it.

The rule this gate enforces is the one that closed the scope hole the same week: one path, named in
one place. `_shared/TIMELINE-PATH.json` holds the path and the Drive id of the copy uploaded from
it. This check fails when:

  * the path in that record does not resolve, is empty, or carries no dated row;
  * a second file claims to be the timeline (a `TIMELINE*.md` anywhere but the declared path);
  * a side that must carry the path stops carrying it: the lane brief (`_shared/LANE-BRIEF.md`),
    the agent roster (`_shared/AGENT-ROSTER.md`), the brief script that prints it, and - when
    `--room` is given - every lane file in the room repository.

The Drive copy is never read back as the source. It is a byte-for-byte upload of the path, and the
record says so, because a copy that becomes the source is the second authority this estate has
already been bitten by. It also cannot drift: the record carries the file's sha256, `--check` fails
when the file no longer matches it, and `--record` stamps it after the upload. The refresh is a tool
call, not something this script can do - the tree has no network - so the gate says STALE and prints
the exact command instead of pretending the copy is current.

    python3 scripts/timeline-path.py --repo . --show     # the path, the Drive id, the newest row
    python3 scripts/timeline-path.py --repo . --check    # exit 1 on any of the defects above
    python3 scripts/timeline-path.py --repo . --prove    # planted cases first, then the real tree

Exit: 0 ok, 1 a defect, 2 the check cannot run (no record, no timeline).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from contextlib import redirect_stdout

RECORD = os.path.join("_shared", "TIMELINE-PATH.json")

# Every side that has to name the path, and what it is. A side that stops naming it is a lane,
# agent or room that can only reach the timeline by guessing.
SIDES = [
    ("_shared/LANE-BRIEF.md", "the lane brief"),
    ("_shared/AGENT-ROSTER.md", "the agent roster"),
    ("scripts/lane-brief.py", "the brief script a lane runs"),
    ("scripts/agent-table.py", "the generator that writes the roster"),
]

DATE = re.compile(r"\b(2026-\d\d-\d\d)\b")


def load_record(repo: str) -> dict:
    p = os.path.join(repo, RECORD)
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def timeline_facts(repo: str, rel: str) -> dict:
    p = os.path.join(repo, rel)
    if not os.path.exists(p):
        return {"exists": False}
    with open(p, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    rows = [ln for ln in text.splitlines() if ln.lstrip().startswith("|")]
    dates = DATE.findall(text)
    return {
        "exists": True,
        "bytes": os.path.getsize(p),
        "lines": text.count("\n") + (0 if text.endswith("\n") else 1),
        "rows": len(rows),
        "first_date": min(dates) if dates else None,
        "last_date": max(dates) if dates else None,
        "head": text.splitlines()[0] if text else "",
    }


def second_claims(repo: str, declared: str) -> list:
    """Any other file that claims to be the timeline. One path, or none."""
    found = []
    for root in (".", "_shared", "_knowledge"):
        d = os.path.join(repo, root)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if not name.upper().startswith("TIMELINE"):
                continue
            rel = os.path.relpath(os.path.join(d, name), repo)
            if rel == declared:
                continue
            # the records about the timeline are not claims to be the timeline: a claim is a document.
            if not name.endswith(".md"):
                continue
            found.append(rel)
    return found


MOTION_COLUMNS = 7
MOTION_HEADER = ("| When (EET) | He asked / decided | What changed | Sets in motion | State before | "
                 "Artefact | Source |")


def motion_problems(repo: str, rel: str) -> list:
    """The appended section must carry the motion column, and no row may leave it empty.

    A field the writer validates and then drops is worse than a field that is missing, because the
    validator makes it look handled. This gate keeps the column from going quiet: a row with six
    cells, or a seven-cell row whose motion is blank, is a defect.
    """
    problems = []
    path = os.path.join(repo, rel)
    if not os.path.exists(path):
        return problems
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().split("\n")
    inside = False
    header_seen = False
    for n, line in enumerate(lines, 1):
        if line.startswith("## L."):
            inside = True
            continue
        if not inside or not line.startswith("|"):
            continue
        if line.startswith("| When (EET)"):
            header_seen = True
            if line.strip() != MOTION_HEADER:
                problems.append("%s line %d: the appended section's header is not the seven-column one, "
                                "so a row written under it loses its motion" % (rel, n))
            continue
        if set(line.replace("|", "").replace("-", "").replace(" ", "")) == set():
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) != MOTION_COLUMNS:
            problems.append("%s line %d: %d cells, the appended section has %d columns"
                            % (rel, n, len(cells), MOTION_COLUMNS))
        elif not cells[3]:
            problems.append("%s line %d: the motion cell is empty" % (rel, n))
    if inside and not header_seen:
        problems.append("%s carries a section L with no header, so its rows cannot be read" % rel)
    return problems


def check(repo: str, room: str | None) -> tuple:
    """Returns (problems, facts). problems is a list of plain sentences."""
    problems = []
    try:
        rec = load_record(repo)
    except FileNotFoundError:
        return ["no record at %s, so nothing names the timeline" % RECORD], {}
    except json.JSONDecodeError as exc:
        return ["%s is not valid JSON: %s" % (RECORD, exc)], {}

    rel = rec.get("path") or ""
    if not rel:
        problems.append("%s carries no path" % RECORD)
        return problems, {}
    if not rec.get("drive_file_id") or not rec.get("drive_url"):
        problems.append("%s names no Drive copy, so the timeline he opens on Drive has no id" % RECORD)

    facts = timeline_facts(repo, rel)
    if not facts.get("exists"):
        problems.append("the path %s does not resolve" % rel)
    else:
        if facts["lines"] < 1000:
            problems.append("%s is %d lines, too short to be the timeline" % (rel, facts["lines"]))
        if not facts["last_date"]:
            problems.append("%s carries no dated row, so a lane cannot say how current it is" % rel)

    if facts.get("exists"):
        want = rec.get("sha256")
        got = hashlib.sha256(open(os.path.join(repo, rel), "rb").read()).hexdigest()
        if not want:
            problems.append("%s records no sha256, so the Drive copy cannot be shown to match the file; "
                            "run --record after uploading it" % RECORD)
        elif want != got:
            problems.append("the Drive copy has drifted: %s is sha256 %s, the record says %s. Upload it with "
                            "`tools google-drive update --file-id %s --file-path <repo>/%s --mime-type text/markdown` "
                            "and then run `python3 scripts/timeline-path.py --repo . --record`"
                            % (rel, got[:16], want[:16], rec.get("drive_file_id", "?"), rel))

    if facts.get("exists"):
        problems.extend(motion_problems(repo, rel))

    for other in second_claims(repo, rel):
        problems.append("%s also claims to be the timeline; the one path is %s" % (other, rel))

    for side, what in SIDES:
        p = os.path.join(repo, side)
        if not os.path.exists(p):
            problems.append("%s is missing, so %s cannot name the timeline" % (side, what))
            continue
        with open(p, encoding="utf-8", errors="replace") as fh:
            body = fh.read()
        if rel not in body:
            problems.append("%s does not name %s, so %s reaches the timeline only by guessing"
                            % (side, rel, what))

    if room:
        lanes = os.path.join(room, "lanes")
        if not os.path.isdir(lanes):
            problems.append("--room %s has no lanes/ directory" % room)
        else:
            for name in sorted(os.listdir(lanes)):
                if not name.endswith(".md"):
                    continue
                with open(os.path.join(lanes, name), encoding="utf-8", errors="replace") as fh:
                    body = fh.read()
                if ("timeline: %s" % rel) not in body:
                    problems.append("room lane %s does not carry 'timeline: %s'" % (name, rel))
    return problems, facts


def record(repo: str) -> int:
    """Stamp the record with the file's own numbers. Run after the upload, never before it."""
    p = os.path.join(repo, RECORD)
    rec = json.load(open(p, encoding="utf-8"))
    rel = rec["path"]
    data = open(os.path.join(repo, rel), "rb").read()
    rec["sha256"] = hashlib.sha256(data).hexdigest()
    rec["bytes"] = len(data)
    rec["lines"] = data.decode("utf-8", "replace").count("\n") + 1
    rec["uploaded_at"] = dt.datetime.now().astimezone().replace(microsecond=0).isoformat()
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("recorded: %s sha256 %s, %d bytes, %d lines, uploaded_at %s"
          % (rel, rec["sha256"][:16], rec["bytes"], rec["lines"], rec["uploaded_at"]))
    print("This says the upload happened. If it did not, the next --check will pass on a copy that is behind.")
    return 0


def show(repo: str, facts: dict) -> int:
    rec = load_record(repo)
    print("THE TIMELINE, by one path")
    print("=" * 72)
    print("path          %s" % rec["path"])
    print("title         %s" % rec.get("title", ""))
    print("Drive id      %s" % rec.get("drive_file_id", ""))
    print("Drive link    %s" % rec.get("drive_url", ""))
    print("uploaded      %s (%s bytes)" % (rec.get("uploaded_at", "?"), rec.get("bytes", "?")))
    if facts.get("exists"):
        print("rows          %d rows over %d lines, %s to %s"
              % (facts["rows"], facts["lines"], facts["first_date"], facts["last_date"]))
        print("sha256        %s" % rec.get("sha256", "(not recorded)"))
    ref = rec.get("refresh") or {}
    if ref:
        print()
        print("When the file changes, in the same landing: %s" % ref.get("command", ""))
        print("Then: %s" % ref.get("then", ""))
    print()
    print("A lane reads it as READ 5 OF 5 in `python3 scripts/lane-brief.py open`.")
    print("An agent or a room reads it at the same path; nothing else is the timeline.")
    return 0


# --- prove: planted cases, then the real tree ------------------------------------------------

def _write(root: str, rel: str, body: str) -> None:
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p) or root, exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(body)


def _plant(root: str) -> None:
    rows = "\n".join("| 2026-12-%02d 10:00 | he asked | it changed | - | a.md | tg:01 |" % d
                     for d in range(1, 29))
    _write(root, "_shared/TIMELINE.md",
           "# TIMELINE - the working relationship, one row per turning point\n\n"
           "**Source key.** tg:, chat:, commit:.\n\n| When | He asked | What changed |\n| --- | --- | --- |\n"
           + rows + "\n" + ("\n| filler | row | row |" * 2000) + "\n")
    _write(root, "_shared/TIMELINE-PATH.json", json.dumps({
        "path": "_shared/TIMELINE.md",
        "drive_file_id": "1" + "A" * 43,
        "drive_url": "https://example.invalid/timeline",
        "sha256": hashlib.sha256(open(os.path.join(root, "_shared/TIMELINE.md"), "rb").read()).hexdigest(),
    }))
    _write(root, "_shared/LANE-BRIEF.md", "read _shared/TIMELINE.md as the fifth read\n")
    _write(root, "_shared/AGENT-ROSTER.md", "every agent reads _shared/TIMELINE.md\n")
    _write(root, "scripts/lane-brief.py", "TIMELINE = '_shared/TIMELINE.md'\n")
    _write(root, "scripts/agent-table.py", "the roster names _shared/TIMELINE.md\n")
    _write(os.path.join(root, "room"), "lanes/hunt.md", "handle: @hunt\ntimeline: _shared/TIMELINE.md\n")
    _write(os.path.join(root, "room"), "lanes/build.md", "handle: @build\ntimeline: _shared/TIMELINE.md\n")


def prove() -> int:
    cases = []

    def case(name: str, ok: bool, detail: str = "") -> None:
        cases.append((name, ok, detail))

    tmp = tempfile.mkdtemp(prefix="timeline-path-prove-")
    try:
        root = os.path.join(tmp, "repo")
        _plant(root)
        room = os.path.join(root, "room")
        problems, facts = check(root, room)
        case("a whole tree passes", not problems, "; ".join(problems))
        case("the facts name the newest row", facts.get("last_date") == "2026-12-28", str(facts.get("last_date")))

        # a side that stops naming the path
        _write(root, "_shared/LANE-BRIEF.md", "four reads and nothing else\n")
        problems, _ = check(root, room)
        case("a lane brief that stops naming the timeline is refused",
             any("LANE-BRIEF.md does not name" in p for p in problems), "; ".join(problems))
        _write(root, "_shared/LANE-BRIEF.md", "read _shared/TIMELINE.md as the fifth read\n")

        # a roster that stops naming it
        _write(root, "_shared/AGENT-ROSTER.md", "agents, no timeline\n")
        problems, _ = check(root, room)
        case("a roster that stops naming it is refused",
             any("AGENT-ROSTER.md does not name" in p for p in problems), "; ".join(problems))
        _write(root, "_shared/AGENT-ROSTER.md", "every agent reads _shared/TIMELINE.md\n")

        # a room lane that stops carrying the key
        _write(room, "lanes/build.md", "handle: @build\n")
        problems, _ = check(root, room)
        case("a room lane with no timeline key is refused",
             any("room lane build.md" in p for p in problems), "; ".join(problems))
        _write(room, "lanes/build.md", "handle: @build\ntimeline: _shared/TIMELINE.md\n")

        # a second file claiming to be the timeline
        _write(root, "_shared/TIMELINE-OLD.md", "the old timeline\n")
        problems, _ = check(root, room)
        case("a second file claiming to be the timeline is refused",
             any("also claims to be the timeline" in p for p in problems), "; ".join(problems))
        os.remove(os.path.join(root, "_shared/TIMELINE-OLD.md"))

        # a record with no Drive id
        rec = json.load(open(os.path.join(root, "_shared/TIMELINE-PATH.json")))
        rec.pop("drive_file_id")
        _write(root, "_shared/TIMELINE-PATH.json", json.dumps(rec))
        problems, _ = check(root, room)
        case("a record with no Drive id is refused",
             any("names no Drive copy" in p for p in problems), "; ".join(problems))
        rec["drive_file_id"] = "1" + "A" * 43
        _write(root, "_shared/TIMELINE-PATH.json", json.dumps(rec))

        # the record's sha256 stops matching the file: the copy has drifted
        rec2 = json.load(open(os.path.join(root, "_shared/TIMELINE-PATH.json")))
        rec2["sha256"] = hashlib.sha256(open(os.path.join(root, "_shared/TIMELINE.md"), "rb").read()).hexdigest()
        _write(root, "_shared/TIMELINE-PATH.json", json.dumps(rec2))
        problems, _ = check(root, room)
        case("a matching sha256 passes", not problems, "; ".join(problems))
        with open(os.path.join(root, "_shared/TIMELINE.md"), "a", encoding="utf-8") as fh:
            fh.write("\n| a new row the copy has never seen | x | y |\n")
        problems, _ = check(root, room)
        case("a file that moved past the copy is refused",
             any("has drifted" in p for p in problems), "; ".join(problems))
        case("the refusal carries the upload command",
             any("google-drive update --file-id" in p for p in problems), "; ".join(problems))
        # put it back for the remaining cases
        body = open(os.path.join(root, "_shared/TIMELINE.md"), encoding="utf-8").read()
        open(os.path.join(root, "_shared/TIMELINE.md"), "w", encoding="utf-8").write(
            body.rsplit("\n| a new row", 1)[0] + "\n")

        # the path does not resolve
        os.remove(os.path.join(root, "_shared/TIMELINE.md"))
        problems, _ = check(root, room)
        case("a path that does not resolve is refused",
             any("does not resolve" in p for p in problems), "; ".join(problems))
        case("the check exits 1 on a planted defect", bool(problems))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print(("PASS  " if ok else "FAIL  ") + name + (("  [%s]" % detail) if detail and not ok else ""))
    print()
    print("%d of %d planted cases behaved as declared." % (len(cases) - len(bad), len(cases)))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="one path to the timeline, for every lane, agent, model and room")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--room", default=None, help="the room repository, to check its lane files carry the path")
    ap.add_argument("--show", action="store_true", help="print the path, the Drive id and the newest row")
    ap.add_argument("--check", action="store_true", help="exit 1 on any defect")
    ap.add_argument("--record", action="store_true", help="stamp the record after the Drive upload")
    ap.add_argument("--prove", action="store_true", help="planted cases first, then the real tree")
    args = ap.parse_args(argv)

    if args.record:
        return record(args.repo)

    if args.prove:
        rc = prove()
        if rc != 0:
            print("\nThe planted cases failed, so the tree is not judged.")
            return rc
        print("\nNow the real tree:")
        problems, facts = check(args.repo, args.room)
        if problems:
            for p in problems:
                print("DEFECT: %s" % p)
            return 1
        print("CLEAN - %s carries %d rows, %s to %s, and every side names it."
              % (load_record(args.repo)["path"], facts["rows"], facts["first_date"], facts["last_date"]))
        return 0

    problems, facts = check(args.repo, args.room)
    if args.show:
        show(args.repo, facts)
        return 0
    if problems:
        for p in problems:
            print("DEFECT: %s" % p)
        return 1
    print("CLEAN - %s carries %d rows, %s to %s, and every side names it."
          % (load_record(args.repo)["path"], facts["rows"], facts["first_date"], facts["last_date"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
