#!/usr/bin/env python3
"""archive-check - the voice archive is red when the record holds a note it does not carry.

The archive lives in another repository (`Tawffik/owner-words`, `VOICE-ARCHIVE/`), so this gate reads it through one
configured path in `scripts/loop-paths.json` rather than keeping a clone: a second copy of an archive drifts, and then
somebody has to decide which copy is real.

Two halves, and the loop runs both in one invocation. The fetch reads the record - the tools CLI query for the voice
notes it holds - and the gate judges the archive's manifest against what the fetch returned. Until 2026-12-10 `--prove`
ran *instead of* the judgement, so the loop could have the seeded cases or the verdict and never both: a row carrying
`--prove` would have gone green on the planted cases and never looked at the archive again. Now `--prove` runs the planted
cases first and then judges, and a case that stops refusing returns 1 before anything is judged, because a broken rule
must not go on to pronounce on an archive.

Exit codes:
  0  the archive carries every note the record holds
  1  it does not - the notes are printed, and the fix is `rebuild.py --until now` then `verify.sh`; or a planted case
     stopped refusing, in which case the case is named and nothing was judged
  3  CANNOT CHECK: no configured path, the path is not there, the manifest is unreadable, or the tools CLI is absent or
     its query failed. Nothing was compared, and a 3 is not a verdict on the archive.

    python3 scripts/archive-check.py --repo .            # judge the configured archive against the record
    python3 scripts/archive-check.py --repo . --prove    # the six planted cases, then the judgement - what the loop runs
    python3 scripts/archive-check.py --prove-only        # the six planted cases and nothing else, offline
    python3 scripts/archive-check.py --fetch             # the fetch half alone: what the record holds, nothing judged
    python3 scripts/archive-check.py --archive DIR --record-file R.json   # judge a clone with a record fetched elsewhere
    python3 scripts/archive-check.py --record-queries    # the statements the fetch runs, to run by hand where the CLI is

`--prove` is the case this gate did not have until 2026-12-09: it was red in the loop as UNPROVEN, and ruling 2 says an
unproven gate cannot block a push, so the honest thing was to give it a case rather than an exemption. The five cases
are the gate's own edges - a complete archive, one note missing, a note present under a different id, an unreadable
manifest, and no configured path - and each one asserts the exit code the gate claims above.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

A = "agent-01M80KM63GD47E9MXKG17X0HB3"
CONF = os.path.join("scripts", "loop-paths.json")
# The record starts where the archive does. One statement over the whole window is not possible: a LIKE over
# chat_events that returns the matching text times out at the database's 3 s statement limit for any window wider
# than about a day (measured 2026-12-15: a day answers in 0.5 s, twenty-four days does not answer at all). So the
# fetch walks the window in day-sized statements, projects only the first 2000 characters of each row, and quarters
# its window when a statement still fails - a gate that CANNOT CHECK on real data is read as green by the next runner.
RECORD_FROM = "2026-11-22T00:00:00+02:00"
WINDOW = datetime.timedelta(days=1)
FLOOR = datetime.timedelta(minutes=5)
PROJECT = 2000
AUD = re.compile(r"Audio: /downloads/audio-([0-9a-f]{8})\.ogg")
NOT_A_VERDICT = "Not a verdict on the archive: nothing was compared."


def cannot(why):
    return 3, [f"CANNOT CHECK: {why}", NOT_A_VERDICT]


def read_manifest(path):
    """(ids, why) - the ids the archive carries, or None and the reason it could not be read."""
    man = os.path.join(path, "MANIFEST.jsonl")
    if not os.path.isfile(man):
        return None, f"the configured voice_archive path {path} holds no MANIFEST.jsonl"
    have = set()
    try:
        with open(man, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    have.add(json.loads(line)["id"][3:])
    except (ValueError, KeyError, TypeError) as e:
        return None, f"the manifest at {man} is not readable as one JSON object per line ({e})"
    return have, ""


def compare(path, record):
    """(exit code, lines). The whole verdict, with the archive and the record handed in, so it can be proved."""
    if not path:
        return cannot(f"no voice_archive path is configured in {CONF}, so there is no archive to read")
    have, why = read_manifest(path)
    if have is None:
        return cannot(why)
    new = sorted(record - have)
    lines = [f"record notes: {len(record)}   manifest rows: {len(have)}   not yet in the archive: {len(new)}"]
    if new:
        lines.append("RED: the record holds notes this archive does not: " + ", ".join(new[:12])
                     + (" ..." if len(new) > 12 else ""))
        lines.append(f"Fix in {path}: python3 rebuild.py --until now, then bash verify.sh")
        return 1, lines
    lines.append("CLEAN: the archive carries every note the record holds")
    return 0, lines


def configured(repo):
    try:
        with open(os.path.join(repo, CONF), encoding="utf-8") as fh:
            conf = json.load(fh)
    except (OSError, ValueError) as e:
        return None, 3, [f"CANNOT CHECK: scripts/loop-paths.json is not readable ({e})", NOT_A_VERDICT]
    return (conf.get("voice_archive") or "").strip(), 0, []


def record_query(start, stop):
    """One statement, bounded on both ends and carrying only what the ids are in."""
    return ("SELECT e.ts, left(e.text, %d) FROM chat_events e WHERE e.agent_id='%s' "
            "AND e.text LIKE '%%Audio: /downloads/audio-%%' AND e.ts >= '%s' AND e.ts < '%s' ORDER BY e.ts"
            % (PROJECT, A, start, stop))


def record_windows(now=None):
    """The statements the fetch starts with: day-sized, oldest first, ending now.

    Adaptive at run time rather than here: `record_notes` quarters the window for a statement that still fails, so a
    busy day costs four statements and a quiet week costs one. This is the plan a reader can run by hand where the
    CLI lives, which is also the route `--record-file` feeds back in.
    """
    now = now or datetime.datetime.now().astimezone()
    start = datetime.datetime.fromisoformat(RECORD_FROM)
    out = []
    while start < now:
        stop = min(start + WINDOW, now)
        out.append((start.isoformat(timespec="seconds"), stop.isoformat(timespec="seconds")))
        start = stop
    return out


def record_notes(path=None):
    """The record's note ids. From --record-file when the CLI is not in this box, else from the CLI.

    Two boxes, one input each: the tools CLI lives where the tree is not, so a loop machine without it could fetch
    nothing and the gate could only ever say CANNOT CHECK there. `--record-file` takes a record fetched by the CLI
    elsewhere - the artifact carries the query and the row count, so a reader can check what was compared.
    """
    if path:
        try:
            with open(path, encoding="utf-8") as fh:
                blob = json.load(fh)
        except (OSError, ValueError) as e:
            return None, 3, [f"CANNOT CHECK: the record file {path} is not readable ({e})", NOT_A_VERDICT]
        ids = blob.get("ids") if isinstance(blob, dict) else blob
        record = {str(i) for i in (ids or [])}
        if not record:
            return None, 3, [f"CANNOT CHECK: the record file {path} holds no voice note id, so there is nothing "
                             "to compare", NOT_A_VERDICT]
        return record, 0, []
    record = set()
    windows = record_windows()
    for start, stop in windows:
        q = record_query(start, stop)
        try:
            p = subprocess.run(["tools", "observations", "sql", "--json", "--query", q],
                               capture_output=True, text=True, timeout=120)
        except OSError as e:
            # the docstring says an absent tools CLI is CANNOT CHECK. It was not: the run raised FileNotFoundError and
            # exited 1, which in the loop reads as a red archive rather than as a record nobody read.
            return None, 3, [f"CANNOT CHECK: the tools CLI could not be run ({getattr(e, 'strerror', None) or e}), so "
                             "the record was not read", NOT_A_VERDICT]
        if p.returncode != 0:
            # quarter the window and try the same ground again; below FLOOR the failure is real and named
            lo = datetime.datetime.fromisoformat(start)
            hi = datetime.datetime.fromisoformat(stop)
            if hi - lo <= FLOOR:
                return None, 3, ["CANNOT CHECK: the record query failed even for the %d-minute window %s .. %s: "
                                 % (int((hi - lo).total_seconds() // 60), start, stop)
                                 + (p.stderr or p.stdout).strip().splitlines()[-1][:200], NOT_A_VERDICT]
            step = max((hi - lo) / 4, FLOOR)
            parts = []
            cursor = lo
            while cursor < hi:
                nxt = min(cursor + step, hi)
                parts.append((cursor.isoformat(timespec="seconds"), nxt.isoformat(timespec="seconds")))
                cursor = nxt
            windows.extend(parts)
            continue
        try:
            rows = json.loads(p.stdout).get("rows", [])
        except ValueError as e:
            return None, 3, [f"CANNOT CHECK: the record query returned no readable JSON ({e})", NOT_A_VERDICT]
        for r in rows:
            for m in AUD.finditer(r[1] or ""):
                record.add(m.group(1))
    if not record:
        return None, 3, ["CANNOT CHECK: the record query returned no voice note at all, which cannot be right for "
                         "this estate", NOT_A_VERDICT]
    return record, 0, []


def prove():
    """Six planted cases: the exit code each edge claims, asserted against a throwaway archive."""
    cases = []
    ids = ["aaaaaaaa", "bbbbbbbb", "cccccccc"]
    def archive(rows, body=None):
        d = tempfile.mkdtemp(prefix="archive-prove-")
        with open(os.path.join(d, "MANIFEST.jsonl"), "w", encoding="utf-8") as fh:
            if body is not None:
                fh.write(body)
            else:
                for i in rows:
                    fh.write(json.dumps({"id": "vn-" + i, "path": f"VOICE-ARCHIVE/{i}.ogg"}) + "\n")
        return d

    cases.append(("an archive carrying every note is clean",
                  lambda: compare(archive(ids), set(ids)), 0))
    cases.append(("one note missing is red",
                  lambda: compare(archive(ids[:2]), set(ids)), 1))
    cases.append(("a note present under a different id is not the same note",
                  lambda: compare(archive(["dddddddd", "eeeeeeee", "ffffffff"]), set(ids)), 1))
    cases.append(("an unreadable manifest is CANNOT CHECK, not a pass",
                  lambda: compare(archive([], body="{not json}\n"), set(ids)), 3))
    cases.append(("no configured path is CANNOT CHECK, not a pass",
                  lambda: compare("", set(ids)), 3))

    def no_tools_cli():
        root = tempfile.mkdtemp(prefix="archive-prove-notools-")
        os.makedirs(os.path.join(root, "scripts"))
        arch = tempfile.mkdtemp(prefix="archive-prove-notools-arch-")
        with open(os.path.join(arch, "MANIFEST.jsonl"), "w", encoding="utf-8") as fh:
            fh.write("")
        with open(os.path.join(root, "scripts", "loop-paths.json"), "w", encoding="utf-8") as fh:
            json.dump({"voice_archive": arch}, fh)
        env = dict(os.environ)
        env["PATH"] = tempfile.mkdtemp(prefix="archive-prove-notools-path-")
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", root, "--fetch"],
                           capture_output=True, text=True, env=env)
        last = (p.stdout or p.stderr).strip().splitlines()
        return p.returncode, ["a tools CLI that cannot be run is CANNOT CHECK, not a crash: "
                             + (last[-1] if last else "no output")]

    def empty_record_file():
        f = tempfile.mkdtemp(prefix="archive-prove-record-")
        p = os.path.join(f, "record.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump({"ids": []}, fh)
        _record, code, lines = record_notes(p)
        return code, lines

    cases.append(("an absent tools CLI is CANNOT CHECK, not a crash", no_tools_cli, 3))
    cases.append(("a record file holding no note id is CANNOT CHECK, not a pass", empty_record_file, 3))

    held = 0
    for name, run, want in cases:
        code, lines = run()
        ok = code == want
        held += 1 if ok else 0
        print(f"{'PASS' if ok else 'FAIL'}  {name}{'' if ok else f'  (exit {code}, wanted {want}: {lines[-1]})'}")
    print(f"archive-check/1  prove  {held}/{len(cases)} cases hold")
    return 0 if held == len(cases) else 1


def fetch(repo):
    """The fetch half on its own: the configured path and the record's note ids, nothing judged."""
    path, code, lines = configured(repo)
    if code:
        return code, lines
    record, code, lines = record_notes()
    if code:
        return code, lines
    return 0, ["fetch: the record holds %d voice note(s), %d distinct id(s)" % (len(record), len(record)),
               "fetch: archive path from %s: %s" % (CONF, path or "(none configured)"),
               "fetch: nothing was compared - run without --fetch for the verdict"]


def main(argv):
    ap = argparse.ArgumentParser(prog="archive-check")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true",
                    help="run the five planted cases first, then judge the archive - the mode the loop runs")
    ap.add_argument("--prove-only", action="store_true",
                    help="run the five planted cases and nothing else, so it works with no record and no archive")
    ap.add_argument("--fetch", action="store_true",
                    help="the fetch half alone: what the record holds and where the archive is, nothing judged")
    ap.add_argument("--archive", default=None,
                    help="the archive path for this run, in place of the one configured in scripts/loop-paths.json")
    ap.add_argument("--record-file", default=None,
                    help="a record already fetched by the CLI elsewhere, as {\"ids\": [...]}; for a box without the CLI")
    ap.add_argument("--record-queries", action="store_true",
                    help="print the statements the fetch runs, one per line, so a box with the CLI can run them by hand")
    a = ap.parse_args(argv)
    if a.record_queries:
        for start, stop in record_windows():
            print(record_query(start, stop).replace("\n", " ") + ";")
        return 0
    if a.prove or a.prove_only:
        prc = prove()
        if prc:
            print("archive-check/1  RED  a planted case stopped refusing, so nothing was judged")
            return prc
        if a.prove_only:
            return 0
        print("")
    if a.fetch:
        code, lines = fetch(a.repo)
        print("\n".join(lines))
        return code
    path, code, lines = configured(a.repo)
    if code and not a.archive:
        print("\n".join(lines))
        return code
    if a.archive:
        path = a.archive
    record, code, lines = record_notes(a.record_file)
    if code:
        print("\n".join(lines))
        return code
    code, lines = compare(path, record)
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
