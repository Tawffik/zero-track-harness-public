#!/usr/bin/env python3
"""agent-table - the permanent table, the benchmark and the alarm, in one place.

His requirement, 7 December, in his words: "لازم في جدول مهمام ليهم ومفيش حد يبطل غير لما يخلص
ماهمه وفي بنش مارك يقيس بيه نجاح المهمه من خلال نتيجه" and "اي هيربط كل ايجنت بجداول مهام دائم
يرجع لي لما يقف وميقوفش خالص ولو عطل ررجع لينا". A task table for every agent, nobody stopping
before the task is done, a benchmark that measures the task by its result, and a lane that stalls
comes back to him.

`_shared/AGENT-TASKS.md` is that table and it is the source of truth: one row per lane, carrying the
agent it is bound to, the result the lane exists to produce, the benchmark that measures it, the
alarm that fires when it stops moving, and where it returns to when it stops. It lives in the repo,
so a chat reset changes nothing.

This script is what reads it. It refuses a row that cannot be measured or cannot return, measures
every benchmark against the tree, groups the same measurement by the agent that holds the rows, and
writes three generated files:

    _shared/AGENT-BENCHMARK.md   every lane and every agent, its benchmark, the number the tree gives
    _shared/ALARMS.md            the lanes that are stalled, unmanned or have nothing that brings them
                                 back, and where each returns to

    python3 scripts/agent-table.py --repo . --write            # measure, write, print the alarms
    python3 scripts/agent-table.py --repo . --strict           # exit 1 on a refusal (a row that cannot be
                                                               # measured or cannot return)
    python3 scripts/agent-table.py --repo . --strict --block-on-alarms   # an alarm refuses too
    python3 scripts/agent-table.py --repo . --alarms-only      # exit 1 when any lane is red

Two different questions, and the flags keep them apart. A **refusal** is a row that cannot be measured
or cannot return: no benchmark, a benchmark that counts activity, a mechanism that is a mood, an agent
the lane registry does not carry. A **red row** is a lane the table can measure and that has stopped:
nothing brings it back, no agent is on it, its files have not moved inside its own alarm window, or the
scheduler keeps its agent alive while no row holds it. `--strict` refuses the first, `--alarms-only`
reports the second, and `--block-on-alarms` puts the second in the first's way for a run that wants a
lane going quiet to stop a push.

`_shared/AGENT-ROSTER.md` is the third input: the live agents the scheduler holds, read at a stated
time. A row naming an agent that snapshot does not carry is a lane that reads staffed and is not, which
is what nine rows did on 2026-12-09 while every one of them said `open`. The snapshot is dated because
a roster that has aged past its own bar is a roster that cannot say who is live.

Benchmarks are declared, never invented at measurement time, and the counting rule is printed with
the number. A benchmark that counts activity instead of a result is refused by name: commits,
messages, minutes, requests, tokens, lines and edits are not results.

Exit codes: 0 nothing refused and no alarm; 1 a refusal, or an alarm under --alarms-only or
--block-on-alarms; 2 the table, the lane registry or the roster could not be read.
"""
from __future__ import annotations

import argparse
import fnmatch
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

TABLE = os.path.join("_shared", "AGENT-TASKS.md")
LANES = os.path.join("_knowledge", "LANES.md")
BENCHMARK_MD = os.path.join("_shared", "AGENT-BENCHMARK.md")
ALARMS_MD = os.path.join("_shared", "ALARMS.md")
ROSTER = os.path.join("_shared", "AGENT-ROSTER.md")
RUNS = os.path.join("_shared", "LANE-RUNS.jsonl")
ROSTER_STAMP = re.compile(r"read from the task scheduler at\s+(\d{4}-\d{2}-\d{2}T[0-9:+\-Z]+)", re.I)
ROSTER_MAX_HOURS = 24

COLUMNS = ["id", "lane", "agent", "task", "result", "benchmark", "alarm", "last", "state", "return",
           "brings-back"]
# What brings a lane back is a mechanism, not a mood. His words on 2026-12-09, after five lanes sat idle with zero
# wakes and no file anywhere recorded that they were meant to wake up: the value is the concrete thing, and a row
# whose cell is empty is a lane that has stopped silently. "Will resume" and "ongoing" are empty cells with extra
# words, so the cell has to start with one of these and carry the thing itself.
#
# The four shapes he named: a named schedule (`wake:`), an event source (`subscription:`), the next item in the file
# that holds it (`queue:`), and a named condition with the thing that checks it (`condition:`). The fifth,
# `commit:`, is what a finished lane carries: his ruling was that a completed lane may be quiet without anyone
# inventing a schedule to keep the table green, so finished is an answer and the commit that closed it is the proof.
# `condition:` was missing from this list until 2026-12-09, which is why lanes waiting on something outside the
# estate had no honest cell to carry: they were named in a debt file instead, and a debt file is a prose excuse with
# a table around it. It is gone. An empty cell is now a red row - an alarm naming the lane - and nothing else.
BRINGS = ("wake", "subscription", "queue", "condition", "parked", "commit")
# `stopped` and `retired` are the owner's words for two states the table was writing as prose inside an `open`
# row: a lane with no owner whose work is carried elsewhere, and a lane closed because its target is closed.
# A state nobody can count is a state nobody acts on, and the prose is what let five dead lanes read as live.
STATES = ("open", "blocked", "done", "unmanned", "dormant", "idle", "stopped", "retired", "withdrawn")

# Metrics that measure a result. Anything else is refused, and these six are named because they
# are the ones a lane reaches for when its result is not there yet.
METRICS = ("landed", "rows", "resolved", "moved", "mentions")
ACTIVITY = ("commits", "commit", "messages", "minutes", "hours", "requests", "tokens",
            "lines", "edits", "files-changed", "notes", "sessions", "runs")

RESOLVED_WORDS = re.compile(r"^\s*[-*]?\s*(status|state|verdict)\s*:\s*(resolved|closed|done|accepted|proven)\b",
                            re.IGNORECASE)
AGENT_ID = re.compile(r"agent-[0-9A-Z]{26}")
BENCH = re.compile(r"^([a-z][a-z-]*)\((.*)\)\s+target\s*=\s*(-?\d+)(?:\s+op\s*=\s*(>=|<=|==))?$")
ALARM = re.compile(r"^(\d+)\s*([mh])$")


def now_utc(override=None):
    if override:
        dt = datetime.fromisoformat(override)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def parse_alarm(text):
    m = ALARM.match((text or "").strip())
    if not m:
        return None
    return int(m.group(1)) * (60 if m.group(2) == "h" else 1)


def parse_when(text):
    try:
        dt = datetime.fromisoformat((text or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_table(repo):
    path = os.path.join(repo, TABLE)
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    header, rows, in_table = None, [], False
    for line in lines:
        if not line.strip().startswith("|"):
            if in_table:
                break
            continue
        row = cells(line)
        if header is None:
            if row and row[0].lower() == "id":
                header = [c.lower() for c in row]
                in_table = True
            continue
        if set("".join(row)) <= set("-: "):
            continue
        rows.append(dict(zip(header, row)))
    if header is None:
        raise ValueError("%s holds no table whose first column is `id`" % TABLE)
    missing = [c for c in COLUMNS if c not in header]
    if missing:
        raise ValueError("%s is missing column(s): %s" % (TABLE, ", ".join(missing)))
    return rows


def lane_agents(repo):
    """The agents `_knowledge/LANES.md` registers, in two sets: every id the map lists, and the ones it lists as live.

    A row the map marks "not in use" names an agent that is no longer kept alive and has no task row by design: main's
    ruling on 2026-12-11 was that a row is a claim someone is working, so the answer to "no row" is to say the lane is
    not in use rather than to invent one. Those rows stay listed so the map is still complete.

    The same goes for a row that says in its own status why it has no live agent - the map's own two reasons are
    "its agent is not in the live task list" and "its agent was deleted". Main's ruling on 2026-12-12 was that such a
    row is finished, not broken, and the fix belongs in this check rather than in twelve rows. The exemption stays
    narrow on purpose: it matches the reason in the row itself, so a row that simply lost its agent without saying so
    still reds, and that distinction is the whole value of the finding.

    An id in the status text is not a registration. The row that says "the agent it was reassigned to, agent-X, was
    deleted, so the row would be naming a dead id" names an agent in prose precisely to say it carries none, and
    reading that as a registration put the id back in the set the sentence removes it from.
    """
    path = os.path.join(repo, LANES)
    if not os.path.exists(path):
        return None, None
    listed, live = set(), set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            # The map's rows are its table lines. Its summary bullets name agents too - "3 lane(s) with a live agent
            # and no wake" - and reading those as registrations made a lane count as present in a line that says it
            # is not in use.
            if not line.lstrip().startswith("|"):
                continue
            # A markdown table may carry an id in code form. Reading the backticks as part of the cell made a
            # registered agent look unregistered, which is a refusal about the registry that the registry does not
            # support: the selftest's own fixture writes its lane that way and the gate refused it for a year of runs.
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            ids = {c for c in cells if AGENT_ID.fullmatch(c)}
            if not ids:
                continue
            listed.update(ids)
            if "not in use" in line or "not in the live task list" in line or "its agent was deleted" in line:
                continue
            live.update(ids)
    return listed, live


def is_git_repo(repo):
    """True when the directory is inside a git work tree at all. Outside one, no file can be dated."""
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--is-inside-work-tree"],
                         capture_output=True, text=True)
    return out.stdout.strip() == "true"


def is_shallow(repo):
    """True when this checkout has no history to read. A metric that needs history says so rather than guessing."""
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--is-shallow-repository"],
                         capture_output=True, text=True)
    return out.stdout.strip() == "true"


def newest_commit(repo, rel):
    """The committer date of the newest commit that touched one path, or "" when git has none."""
    out = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", "--", rel],
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def parse_iso(stamp):
    """An ISO timestamp as a datetime, accepting +02:00 and +0200, or None.

    Comparing the strings was wrong and it showed: a file committed at 18:26+02:00 sorted after a marker of
    16:52+0000 as text while being 26 minutes earlier as time, so a lane that had produced nothing measured 1.
    """
    m = re.match(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?)([+-]\d{2}):?(\d{2})$", (stamp or "").strip())
    if not m:
        return None
    base, hh, mm = m.group(1), m.group(2), m.group(3)
    if len(base) == 16:
        base += ":00"
    try:
        return datetime.fromisoformat("%s%s:%s" % (base, hh, mm))
    except ValueError:
        return None


def prev_readings(repo):
    """Each row's own last reading, read from the generated file before this run overwrites it.

    This is what makes a `moved(..., since=self)` marker per-lane rather than a global date: the marker is the
    moment this table last read that row, and one lane moving cannot reset another lane's clock.
    """
    path = os.path.join(repo, BENCHMARK_MD)
    if not os.path.exists(path):
        return {}
    out = {}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("| AT-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 7 and re.match(r"^AT-\d+$", cells[0]):
                out[cells[0]] = cells[6]
    return out


def _glob_paths(repo, pattern):
    """The files a benchmark's glob names.

    `*` does not cross a directory boundary in glob(3), and a benchmark here is written as "an artifact of this kind
    landed under this path", not "at this exact depth". On 2026-12-10 a row measuring
    `landed(glob=programmes/aiven/findings/*.md) target=1` read 0 while sixteen findings files sat under that
    directory, one subdirectory each, so a task already delivered could not close and the sizer that is supposed to
    measure the deliverable measured the layout. A pattern whose last component starts with `*` is therefore read at
    any depth below the directory it names. A pattern that names a file, a directory or a `**` behaves exactly as it
    did: `**` is still how a row asks for depth explicitly, and this only stops `dir/*.ext` from silently meaning
    "`dir/` and nothing below it".
    """
    direct = sorted(p for p in glob.glob(os.path.join(repo, pattern), recursive=True) if os.path.isfile(p))
    head, sep, tail = pattern.rpartition("/")
    if not sep or not tail.startswith("*"):
        return direct
    deep = sorted(p for p in glob.glob(os.path.join(repo, head, "**", tail), recursive=True)
                  if os.path.isfile(p))
    return sorted(set(direct) | set(deep))


MANIFEST_NAME = "agent-table-manifest.json"
_SEEN = {}


def manifest_path(repo):
    """Where the record lives: the git dir, not `<repo>/.git`.

    In a worktree `.git` is a file holding a `gitdir:` pointer, so a path built from `<repo>/.git` cannot be
    written and the record would be lost while the gate still claimed to keep one. `git rev-parse --git-dir`
    answers the real directory in both shapes.
    """
    override = os.environ.get("AGENT_TABLE_MANIFEST")
    if override:
        return override
    try:
        out = subprocess.run(["git", "-C", repo, "rev-parse", "--git-dir"],
                             capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            gitdir = out.stdout.strip()
            if not os.path.isabs(gitdir):
                gitdir = os.path.join(repo, gitdir)
            return os.path.join(gitdir, MANIFEST_NAME)
    except (OSError, subprocess.SubprocessError):
        pass
    return os.path.join(repo, ".git", MANIFEST_NAME)


def load_manifest(repo):
    try:
        with open(manifest_path(repo), "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _note_seen(repo, pattern, paths):
    """Remember the path and sha256 of every file this run looked at, pass or fail."""
    if not paths:
        return
    _SEEN[pattern] = {os.path.relpath(q, repo): _sha256(q) for q in paths}


def write_manifest(repo):
    """Write the file-and-sha record every run leaves behind, ruled 2026-12-10.

    A row whose benchmark names no file has three outcomes, not two:

      * the file is here: measured, pass or fail, as before;
      * it is absent and appears in no earlier manifest: NOT-MEASURED, "this stage has never carried <pattern>";
      * it is absent but an earlier manifest holds it at a sha: REFUSED, "present at <sha> on <date>, absent now".

    The third arm is what stops a lane reading unmeasured by deleting its own files: absence after presence is a
    change, and a change is a finding. The first run of this gate has no manifest, so every absent row reads
    NOT-MEASURED that run, and the gate only becomes REFUSED-capable from its second run.
    """
    path = manifest_path(repo)
    prev = load_manifest(repo)
    patterns = prev.get("patterns") if isinstance(prev.get("patterns"), dict) else {}
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    for pattern, files in _SEEN.items():
        patterns[pattern] = {"seen": stamp, "files": files}
    data = {"gate": "agent-table", "updated_at": stamp, "patterns": patterns}
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, sort_keys=True)
        os.replace(tmp, path)
    except OSError as exc:
        print("agent-table: the manifest was not written at %s (%s) - until that path is writable this run cannot "
              "tell a file that was never here from one that was deleted" % (path, exc))


def _ref_paths(repo, pattern, ref):
    """The files a glob names at a git ref, in whichever checkout that glob points into.

    Main's instruction, 2026-12-12 14:45: `landed()` needs a `ref=`, because a benchmark that cannot say which branch it
    read is the same defect as a gate that cannot say which sha it measured. AT-67 is the case: its deliverable is
    `app/lanes/watchdog.py` on branch `host` in the room repo, and the room checkout beside this one sits on another
    branch, so a filesystem glob read the work as absent. The ref is resolved in the repository the glob points into,
    found by walking the pattern's own leading directories until one holds a `.git`.
    """
    parts = [x for x in pattern.replace(os.sep, "/").split("/") if x not in ("", ".")]
    root, rest = repo, parts
    for i in range(len(parts), 0, -1):
        cand = os.path.join(repo, *parts[:i])
        if os.path.isdir(cand) and (os.path.isdir(os.path.join(cand, ".git")) or os.path.isfile(os.path.join(cand, ".git"))):
            root, rest = cand, parts[i:]
            break
    pat = "/".join(rest)
    p = subprocess.run(["git", "-C", root, "ls-tree", "-r", "--name-only", ref],
                       capture_output=True, text=True)
    if p.returncode != 0:
        # A branch that exists only as a remote-tracking ref is still the branch the row means. The reading says which
        # ref it actually read, so nothing is claimed about a ref that was not there.
        alt = "origin/%s" % ref
        q = subprocess.run(["git", "-C", root, "ls-tree", "-r", "--name-only", alt],
                           capture_output=True, text=True)
        if q.returncode == 0:
            p, ref = q, alt
        else:
            raise ValueError("benchmark ref=%r could not be read in %s: %s"
                             % (ref, os.path.relpath(root, repo),
                                (p.stderr or "").strip().split("\n")[0][:120]))
    names = [n for n in (p.stdout or "").split("\n") if n.strip()]
    hit = [n for n in names if fnmatch.fnmatch(n, pat) or fnmatch.fnmatch(n, "**/" + pat)]
    return [os.path.join(os.path.relpath(root, repo), n) for n in sorted(hit)]


def measure(repo, spec, rid=None, readings=None):
    """Return (value, how, files) or raise ValueError when the tree cannot answer."""
    m = BENCH.match(spec.strip())
    if not m:
        raise ValueError("benchmark %r is not `<metric>(<args>) target=<n>`" % spec)
    metric, argstr, target, op = m.group(1), m.group(2), int(m.group(3)), m.group(4) or ">="
    if metric in ACTIVITY:
        raise ValueError("benchmark %r counts activity, not a result" % metric)
    if metric not in METRICS:
        raise ValueError("benchmark %r uses an unknown metric; the metrics are %s" % (metric, ", ".join(METRICS)))

    args = {k.strip(): v.strip() for k, v in (part.split("=", 1) for part in argstr.split(",") if "=" in part)}
    pattern = args.get("glob") or args.get("path")
    if not pattern:
        raise ValueError("benchmark %r names no glob= or path=" % spec)
    ref = (args.get("ref") or "").strip()
    if ref:
        # A ref is read from the branch itself and never falls back to the working tree: a benchmark that says which
        # branch it measured must not answer from whatever happens to be checked out.
        try:
            paths = _ref_paths(repo, pattern, ref)
        except ValueError as exc:
            return {"value": 0, "target": target, "op": op, "met": False, "how": "REFUSED: %s" % exc,
                    "files": [], "refused_absence": True}
        value = len(paths)
        met = {">=": value >= target, "<=": value <= target, "==": value == target}[op]
        return {"value": value, "target": target, "op": op, "met": met,
                "how": "%d file(s) matching %s at ref %s" % (value, pattern, ref), "files": paths}
    paths = _glob_paths(repo, pattern)
    _note_seen(repo, pattern, paths)

    if not paths:
        prev = (load_manifest(repo).get("patterns") or {}).get(pattern)
        if not prev:
            return {"value": 0, "target": target, "op": op, "met": False,
                    "how": "NOT-MEASURED: this stage has never carried %s" % pattern,
                    "files": [], "not_measured": True}
        files = prev.get("files") or {}
        name, digest = sorted(files.items())[0] if files else ("", "")
        return {"value": 0, "target": target, "op": op, "met": False,
                "how": "REFUSED: %s was present at %s on %s and is absent now"
                       % (name, digest[:12], prev.get("seen", "an earlier run")),
                "files": [], "refused_absence": True}

    if metric == "landed":
        value, how = len(paths), "%d file(s) matching %s" % (len(paths), pattern)
    elif metric == "mentions":
        # `mentions(path=..., match=<literal>)` counts the FILES whose text carries the literal, headers included.
        # `rows()` cannot answer a claim about what a document says: `AGENTS.md` names the read order in a heading,
        # and a table-row count read that as 0 while the sentence was on line 18. The question "does this file say
        # the thing the lane promises" needs a reading of the file, not of its table.
        want = next((v.strip().strip('"').strip("'") for k, v in
                     (part.split("=", 1) for part in argstr.split(",") if "=" in part)
                     if k.strip() == "match"), "")
        if not want:
            raise ValueError("benchmark %r is `mentions()` and names no match=<literal>" % spec)
        said = []
        for p in paths:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                if want.lower() in f.read().lower():
                    said.append(p)
        value = len(said)
        how = "%d of %d file(s) in %s mention %r" % (value, len(paths), pattern, want)
    elif metric == "rows":
        # `match=<literal>` counts only the rows that carry the literal the task names. Without it a `rows()`
        # benchmark counts every table row in the file, so a target can be cleared by rows that have nothing to do
        # with the task: TQ-11 asked for nine prior-art changes and read 22 project rows in a map, "met vacuously"
        # on 2026-12-10 (`_shared/HARNESS-GAPS-2026-12-10.md:40`). A filter makes the population the named work.
        # `match=` is read from the argument string directly and not from `args`: stripping every key here
        # would also change `since= self` in five rows that are read as not-measured today, and a filter
        # for one task must not move another lane's number.
        want = next((v.strip().strip('"').strip("'") for k, v in
                     (part.split("=", 1) for part in argstr.split(",") if "=" in part)
                     if k.strip() == "match"), "")
        value, how = 0, "no file at %s" % pattern
        if want:
            for p in paths:
                header_pending, n = True, 0
                with open(p, "r", encoding="utf-8", errors="replace") as f:
                    for line in f:
                        row = line.strip()
                        if not row.startswith("|"):
                            header_pending = True  # the next table starts with a header
                            continue
                        if set(row) <= set("|-: "):
                            continue
                        if header_pending:
                            header_pending = False
                            continue
                        if want.lower() in row.lower():
                            n += 1
                value += n
            how = "%d table row(s) in %s carrying %r" % (value, pattern, want)
        else:
            for p in paths:
                with open(p, "r", encoding="utf-8", errors="replace") as f:
                    n = sum(1 for line in f if line.strip().startswith("|")
                            and not set(line.strip()) <= set("|-: "))
                value += max(0, n - 1)  # the header row is not a row
            how = "%d table row(s) in %s" % (value, pattern)
    elif metric == "moved":
        # Files matching the glob whose newest commit is newer than this row's own last reading. This is the
        # progress number: `landed` counts what exists, and a floor that can only fall if a file is deleted is a
        # benchmark of existence. A lane that has produced nothing since its last reading measures zero here.
        since = args.get("since") or "self"
        if not is_git_repo(repo):
            return {"value": 0, "target": target, "op": op, "met": False,
                    "how": "NOT-MEASURED: this is not a git checkout, so no file here can be dated",
                    "files": [], "not_measured": True}
        if is_shallow(repo):
            return {"value": 0, "target": target, "op": op, "met": False,
                    "how": "NOT-MEASURED: this checkout is shallow, so the commits before its tip cannot be "
                           "dated and a moved count would be a guess", "files": [], "not_measured": True}
        marker = (readings or {}).get(rid) if since == "self" else since
        if not marker or not re.match(r"^\d{4}-\d{2}-\d{2}T", marker):
            return {"value": 0, "target": target, "op": op, "met": False,
                    "how": "first reading at %s: this lane has no earlier reading to count from, so nothing is "
                           "claimed for it yet" % time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    "files": [], "not_measured": True}
        mark = parse_iso(marker)
        if mark is None:
            raise ValueError("benchmark %r names a marker %r that is not a timestamp" % (spec, marker))
        fresh = []
        for p in paths:
            when = parse_iso(newest_commit(repo, os.path.relpath(p, repo)))
            if when and when > mark:
                fresh.append(p)
        value = len(fresh)
        how = ("%d file(s) matching %s landed after this lane's last reading (%s)"
               % (value, pattern, marker))
        files = [os.path.relpath(p, repo) for p in fresh][:6]
        met = {"<=": value <= target, "==": value == target}.get(op, value >= target)
        return {"value": value, "target": target, "op": op, "met": met, "how": how, "files": files}
    else:  # resolved
        value, how = 0, "no file at %s" % pattern
        for p in paths:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                if any(RESOLVED_WORDS.match(line) for line in f):
                    value += 1
        how = "%d of %d file(s) in %s carry a resolved verdict" % (value, len(paths), pattern)

    met = {"<=": value <= target, "==": value == target}.get(op, value >= target)
    return {"value": value, "target": target, "op": op, "met": met, "how": how,
            "files": [os.path.relpath(p, repo) for p in paths][:6]}


def last_moved(repo, benchmark):
    """The newest commit that touched the files this row's benchmark names, or (None, why not).

    The `last` column was hand-written, and on 2026-12-08 all 19 rows carried the same value - 18:00 - while the
    state file's own 17 lane lines carried 17 different times and none was 18:00. A column a person types is a copy
    of a fact the tree already holds, and a copy drifts: the table read every lane as fresh three hours old, and four
    lanes that had not moved in a day looked like lanes that had. This reads the fact instead.
    """
    # `since=<path>` dates a row by a file the lane actually moves, when the file its result is counted in
    # is one it only touches on a structural change. AT-02 counts the lane registry's rows, and the registry
    # changes only when ownership does: on 2026-12-09 the estate landed twenty commits in an hour and AT-02
    # still alarmed at six hours, because its last-move read the registry and not the landing. The result
    # check and the dating check are two questions and a benchmark may name both.
    since = re.search(r"since=([^\s)\]]+)", benchmark or "")
    m = since or re.search(r"(?:glob|path)=([^\s)\]]+)", benchmark or "")
    if not m:
        return None, "its benchmark names no path"
    pattern = m.group(1)
    # `:(glob)` so git reads `**` the way the benchmark's own glob does - zero or more directories.
    # Without it `programmes/aiven/**/*.md` skipped the SCOPE.md at the top of that folder and the row
    # read 2026-12-07 while the lane had edited the file at 2026-12-09T01:50.
    out = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", "--", ":(glob)" + pattern],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return None, "git could not read %s" % pattern
    stamp = out.stdout.strip()
    if not stamp and since is not None:
        # A `since=` path with no history is not a stale lane: in a staged copy there is no history at all.
        # Fall back to the path the result is counted in rather than reading the row as six hours old.
        back = re.search(r"(?:glob|path)=([^\s),\]]+)", benchmark or "")
        if back and back.group(1) != pattern:
            return last_moved(repo, "path=" + back.group(1))
    if not stamp:
        return None, "nothing in the history has touched %s" % pattern
    when = parse_when(stamp)
    if when is None:
        return None, "git gave %r for %s" % (stamp, pattern)
    return when, pattern


def last_runs(repo):
    """row id -> {"ok": newest run that exited 0, "any": newest run of any kind}.

    A lane that runs its instrument and finds nothing to change has worked; a file mtime cannot tell
    that apart from a lane that never ran, and on 2026-12-09 that is exactly what AT-14 read as an idle
    lane while the instrument had run and answered "already current". A recorded run is progress; a
    recorded failure is not.
    """
    path = os.path.join(repo, RUNS)
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            rid = rec.get("row")
            if not rid:
                continue
            slot = out.setdefault(rid, {})
            if slot.get("any") is None or rec.get("ts", "") > slot["any"].get("ts", ""):
                slot["any"] = rec
            if rec.get("exit") == 0 and (slot.get("ok") is None or rec.get("ts", "") > slot["ok"].get("ts", "")):
                slot["ok"] = rec
    return out


def record_run(repo, rid, cmd):
    """Run the row's own instrument, append the run to the log, and return its exit status."""
    if not cmd:
        print("agent-table: --record-run needs a command after `--`")
        return 2
    out = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    first = (out.stdout.strip().splitlines() or out.stderr.strip().splitlines() or [""])[0]
    rec = {"row": rid, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "exit": out.returncode, "first": first.strip(), "cmd": " ".join(cmd)}
    path = os.path.join(repo, RUNS)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    print("recorded run for %s exit=%d %s" % (rid, out.returncode, first.strip()[:110]))
    return out.returncode


def mechanism_problem(repo, text):
    """Why a `brings-back` cell is not a mechanism, or None when it is one. An empty cell is refused by COLUMNS."""
    t = (text or "").strip()
    if not t:
        return None
    head, _, rest = t.partition(":")
    head, rest = head.strip().lower(), rest.strip()
    if head not in BRINGS:
        return ("brings-back %r names no mechanism: start the cell with `wake:`, `subscription:`, `queue:` or "
                "`commit:` - a category is an empty cell with extra words" % t[:60])
    if head == "wake" and not re.search(r"every\s+\d+\s*(m|min|mins|minute|minutes|h|hr|hour|hours)\b|\bcron\(|"
                                        r"one-shot\s+\d{4}-\d{2}-\d{2}", rest, re.I):
        return ("brings-back names a wake with no cadence: the cell carries `every <n> min`, `cron(...)` or "
                "`one-shot <date>`, because a wake nobody can look up is a wish")
    if head == "subscription" and not rest:
        return "brings-back names a subscription with no source"
    if head == "queue":
        path = rest.split()[0] if rest else ""
        if not path or not os.path.exists(os.path.join(repo, path)):
            return "brings-back names %r, which is not a file in this tree" % path
    if head == "commit" and not re.search(r"\b[0-9a-f]{7,40}\b", rest):
        return "brings-back names a commit with no sha"
    if head == "parked":
        # His fourth answer, asked for on 2026-12-09 at 18:00: a lane nobody is on and that nothing outside the
        # estate is blocking is not an open row and not a finished one. It is parked, and the park carries three
        # things: the real reason, the condition that ends the park, and the thing in this tree that looks for that
        # condition. A park without a reason is an excuse; without a condition it is a dead end; without a checker
        # it is the debt file again with a new word on it.
        if not re.search(r"returns when\s+\S", rest):
            return ("brings-back parks this lane and does not say what ends the park: the cell carries "
                    "`parked: <why>, returns when <the condition>, checked by <path>`")
        m = re.search(r"checked by\s+([^\s,;]+)", rest)
        if not m:
            return "brings-back parks this lane and names nothing that checks the condition it is waiting on"
        checker = m.group(1).strip("`")
        if not os.path.exists(os.path.join(repo, checker)):
            return "brings-back names the checker %r, which is not a file in this tree" % checker
    if head == "condition":
        # His third shape: a named condition with the thing that checks it. A condition with no checker is a
        # wish, and a checker that is not in this tree is a pointer to a script nobody wrote - the same defect
        # as a benchmark naming a file no lane produces.
        m = re.search(r"checked by\s+([^\s,;]+)", rest)
        if not m:
            return ("brings-back names a condition with no checker: the cell carries `checked by <path>` naming "
                    "the script or file in this tree that looks for the condition")
        checker = m.group(1).strip("`")
        if not os.path.exists(os.path.join(repo, checker)):
            return "brings-back names the checker %r, which is not a file in this tree" % checker
    return None


ROSTER_TEMPLATE = """# AGENT-ROSTER

Read from the task scheduler at {stamp}. Written by `scripts/agent-table.py --roster-from <json>` from
the scheduler's own answer to `tools tasks list --json`; never hand-edited, and never typed from memory.

**This is a photograph, and the stamp is the edge of it.** It is what the scheduler held at {stamp}, not what it holds
now: when an agent stops or a lane is deleted, this file is stale rather than wrong, and a check that reads it will name
the agents that just left. Refresh both photographs in the same run - `agents.py --tasks <json> --write` and
`agent-table.py --repo . --roster-from <json> --write` - before believing a red about a dead wake. (Main, 2026-12-12
15:42, after `agents.py --check` reported three dead wakes that were only the previous photograph.)

**Why this file exists.** `_shared/AGENT-TASKS.md` binds every lane to an agent, and on 2026-12-09 nine
of its rows named agent ids that had been deleted - every one of them still saying `open`. The check
that was supposed to catch that compared the rows against `_knowledge/LANES.md`, which named the same
dead ids, so the table read staffed while nobody was on nine lanes. A row naming an agent the scheduler
does not have is a lane that has stopped silently, which is the thing this whole table exists to stop.

**How the gate reads it.** `scripts/agent-table.py` alarms on a row whose agent this list does not
carry, and on an agent on this list that has a wake or a subscription and no row in the table. A roster
older than {hours} hours is named rather than trusted, because a snapshot that old cannot say who is
live; the alarm says so once and no per-row judgement is made from it. An agent with no wake and no
subscription is a task rather than a lane - its record is its todo - and is not expected to have a row.
A platform agent's schedule is held by the platform, so it needs no row either.

**How to refresh it.** `python3 scripts/agent-table.py --repo . --roster-from <the json the task list
returned>` and commit the result. The lifecycle lane owns the refresh; the alarm on a roster over its
bar is the thing that asks for it.

**The timeline.** Every agent on this list reads the timeline at `_shared/TIMELINE.md`, and that is the
only path to it: `_shared/TIMELINE-PATH.json` names it once, `scripts/timeline-path.py --repo . --show`
prints it with the id of the Drive copy, and `scripts/timeline-path.py --repo . --check` fails when this
paragraph stops naming it. The Drive copy is uploaded from that file; the file is the authority.

| agent | name | what keeps it alive | platform |
| --- | --- | --- | --- |
{rows}
"""


def write_roster(repo, payload, stamp, caller=None):
    """Write _shared/AGENT-ROSTER.md as the union of the scheduler's JSON and every agent the table names.

    The roster was hand-typed once, on 2026-12-09, and a hand-typed copy of a live reading is the defect this
    table keeps finding: it is right the minute it is written and nobody knows when it stopped being right. This
    is the producer, so the file has one, and its date is the date the scheduler was read.

    Main's ruling, 2026-12-10 12:19: the scheduler output is an update, not a replacement. `tools tasks list`
    omits the agent that calls it, so a roster built only from that list deletes a real agent with real rows -
    which is what happened when this was first run. The roster is therefore the union: every agent the list
    returns, plus every agent `_shared/AGENT-TASKS.md` still names, keeping the row it already had when the list
    cannot see it. A union cannot drop the caller, and it cannot drop any other agent the list leaves out.
    """
    try:
        data = json.loads(open(payload, encoding="utf-8").read())
    except (OSError, ValueError) as exc:
        print("agent-table: --roster-from could not read %s (%s)" % (payload, exc))
        return 2
    agents = data.get("task_agents") or []
    if not agents:
        print("agent-table: --roster-from read %s and it names no task agent" % payload)
        return 2
    # What the roster said last time, so an agent the list cannot see keeps its own row rather than a blank one.
    previous = {}
    path = os.path.join(repo, ROSTER)
    try:
        for line in open(path, encoding="utf-8"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 4 and cells[0].startswith("`agent-") and cells[0].endswith("`"):
                previous[cells[0].strip("`")] = (cells[1], cells[2], cells[3])
    except OSError:
        previous = {}
    rows = []
    seen = set()
    for a in sorted(agents, key=lambda x: (not x.get("platform_owned"), x.get("agent_id", ""))):
        aid = a.get("agent_id") or ""
        if not AGENT_ID.fullmatch(aid):
            continue
        keeps = [w.get("schedule_summary") or "wake" for w in (a.get("wake_schedules") or [])]
        keeps += ["subscription: %s" % s.get("source", "?") for s in (a.get("subscriptions") or [])]
        what = "; ".join(keeps) if keeps else "nothing: no wake and no subscription, so it is a task and not a lane"
        rows.append("| `%s` | %s | %s | %s |" % (aid, (a.get("name") or a.get("task") or "").replace("|", "/")[:80],
                                                 what.replace("|", "/"), "yes" if a.get("platform_owned") else "no"))
        seen.add(aid)
    # Every agent the table still names, kept even when the scheduler list omits it.
    table_agents = []
    try:
        for line in open(os.path.join(repo, TABLE), encoding="utf-8"):
            if not line.startswith("| AT-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                aid = cells[2].strip("`")
                if AGENT_ID.fullmatch(aid):
                    table_agents.append((aid, cells[1], cells[10] if len(cells) > 10 else ""))
    except OSError:
        table_agents = []
    kept = 0
    for aid, lane, brings in table_agents:
        if aid in seen:
            continue
        name, what, platform = previous.get(aid, (lane, "named in _shared/AGENT-TASKS.md and not in the scheduler "
                                                  "list this refresh read, so its row is kept rather than dropped", "no"))
        # The union keeps the row; it may not keep the claim. A row carried forward from an older roster used to
        # repeat "recurring every 60 minutes" for an agent the scheduler no longer answers for, which reads as an
        # armed lane (found 2026-12-12: fifteen such rows). The row stays, the wake it used to carry is labelled as
        # last known rather than live, and `agents.py --check` reds a row that claims a live wake for a gone agent.
        if aid in previous and not what.startswith("not in the scheduler at"):
            what = "not in the scheduler at %s - kept because _shared/AGENT-TASKS.md still names it; last known: %s" % (stamp, what)
        rows.append("| `%s` | %s | %s | %s |" % (aid, name.replace("|", "/")[:80], what.replace("|", "/"), platform))
        seen.add(aid)
        kept += 1
    if caller and AGENT_ID.fullmatch(caller) and caller not in seen:
        rows.append("| `%s` | the agent that ran this refresh | not in the scheduler list this refresh read, which "
                    "omits the agent that calls it, so the caller is added back rather than dropped | no |" % caller)
        kept += 1
    # One row per agent. The union has three sources - the payload, the table, and the caller - and a duplicate
    # row makes the roster claim the same agent is live twice, which is how a reader stops trusting the file.
    deduped, seen_rows = [], set()
    for r in rows:
        aid = r.split("|")[1].strip().strip("`")
        if aid in seen_rows:
            continue
        seen_rows.add(aid)
        deduped.append(r)
    rows = deduped
    # The main agent is not a task agent, so the scheduler list never carries it. It used to be a canned row in
    # the template, which meant a refresh that also kept main from the table wrote it twice (found 2026-12-11).
    # It is added here, once, and only when the union has not already produced it.
    MAIN_AGENT = "agent-01M80KM63GD47E9MXKG17X0HB3"
    if MAIN_AGENT not in seen_rows:
        rows.append("| `%s` | main | on every channel; the lane his messages arrive on (not a task agent, so the "
                    "task list does not carry it) | yes |" % MAIN_AGENT)
    rows.sort(key=lambda r: (r.split("|")[4].strip() != "yes", r))
    body = ROSTER_TEMPLATE.format(stamp=stamp, hours=ROSTER_MAX_HOURS, rows="\n".join(rows))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)
    print("agent-table: wrote %s: %d agent(s) from %s, read at %s (%d kept from the table or the caller)"
          % (ROSTER, len(rows), payload, stamp, kept))
    return 0


def read_roster(repo, now):
    """The live agents the scheduler holds, from a dated snapshot: (agents, platform, stamp, problems).

    A row that names an agent the scheduler no longer has is a lane that reads staffed and is not. The table cannot
    see that on its own: on 2026-12-09 nine rows named agent ids that had been deleted, every one of them still
    saying `open`, and the lane registry they were checked against named the same dead ids, so the check passed.
    The snapshot is a file because this gate runs offline on a checkout and must not claim a live reading it did not
    take; the date is in the file so a snapshot that has aged past its own bar is named rather than read as current.
    The lifecycle lane refreshes it from the task list.
    """
    path = os.path.join(repo, ROSTER)
    if not os.path.isfile(path):
        return None, set(), None, ["%s is not in the tree, so no row's agent can be checked against a live agent"
                                   % ROSTER]
    text = open(path, encoding="utf-8", errors="replace").read()
    m = ROSTER_STAMP.search(text)
    if not m:
        return None, set(), None, ["%s carries no `read from the task scheduler at <ISO>` line, so its age cannot be "
                                   "judged and its rows cannot be read as live" % ROSTER]
    stamp = m.group(1)
    when = parse_when(stamp)
    if when is None:
        return None, set(), stamp, ["%s dates itself %r, which is not an ISO timestamp" % (ROSTER, stamp)]
    age_h = (now - when).total_seconds() / 3600.0
    if age_h > ROSTER_MAX_HOURS:
        return None, set(), stamp, ["%s was read from the scheduler %d hour(s) ago and nothing has refreshed it; a "
                                    "roster that old cannot say who is live, so no row's agent was judged against it"
                                    % (ROSTER, int(age_h))]
    agents, platform = {}, set()
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 2:
            continue
        aid = c[0].strip("`")
        if not AGENT_ID.fullmatch(aid):
            continue
        # A carried-forward row says in its own cell that the scheduler does not hold the agent. It is kept so a
        # lane does not lose a real agent's rows, and it must not be read back as live: on 2026-12-15 the union
        # read as 33 live lanes where the scheduler held 9.
        keeps_cell = (c[2] if len(c) > 2 else "").strip().lower()
        if keeps_cell.startswith("not in the scheduler"):
            continue
        agents[aid] = c[1] or "(unnamed agent)"
        keeps = (c[2] if len(c) > 2 else "").strip().lower()
        # Two agents are named here and need no row: a platform agent, whose schedule the platform holds, and an
        # agent with no wake and no subscription, which is a task rather than a lane - its record is its todo.
        # Everything else the scheduler keeps alive is a lane, and a lane with no row has no result measured.
        if keeps.startswith("nothing") or keeps.startswith("platform"):
            platform.add(aid)
        if len(c) > 3 and c[3].lower().startswith("yes"):
            platform.add(aid)
    if not agents:
        return None, set(), stamp, ["%s names no agent id, so it says nothing about who is live" % ROSTER]
    return agents, platform, stamp, []


def check(repo, rows, agents, now, readings=None, listed=None):
    refusals, alarms, measured, parked = [], [], [], []
    runs = last_runs(repo)
    roster, platform, roster_stamp, roster_problems = read_roster(repo, now)
    for why in roster_problems:
        alarms.append(("roster", "the live agent roster", why, "-", "-", "-"))

    covered = set()
    for row in rows:
        rid = row.get("id") or "(no id)"
        state = (row.get("state") or "").strip()
        red_here = []

        def brings_back(row=row):
            return (row.get("brings-back") or "").strip() or "nothing: the cell is empty"

        for column in COLUMNS:
            if row.get(column):
                continue
            if column == "brings-back":
                # An empty cell is a red row, and the red is this row's own alarm: the lane is named, measured and
                # returned to main with the reason it cannot be brought back. Two states carry it without an alarm
                # of their own - `dormant`, a park with a date and a reason that is checked below, and `unmanned`,
                # where the alarm says nobody is on the lane. This used to be a refusal excused by a debt file; the
                # debt file is gone, because a list of lanes nobody has to fix is how the table read green while
                # twelve lanes had nothing behind them.
                if state_word(state) == "dormant":
                    pass
                elif state != "unmanned":
                    # A red row is not enough on its own. The alarm is advisory by main's ruling, so an empty
                    # cell only turned the line red in a file nobody is blocked by: the push went through and
                    # the blank read as fine. It is a refusal now, because the two shapes that are allowed to
                    # carry no mechanism - `dormant`, a park with its reason and its checker, and `unmanned`,
                    # where the alarm says nobody is on the lane - are named states, not blanks.
                    msg = ("nothing brings this lane back: the `brings-back` cell is empty and the row is not "
                           "parked - a lane with no mechanism is the defect this column exists to catch")
                    red_here.append(msg)
                    refusals.append((rid, msg))
                continue
            refusals.append((rid, "the `%s` cell is empty; a row without it cannot be worked or measured" % column))
        # A lane that is stopped, retired or done has nothing that brings it back, and asking it for a mechanism
        # would be asking a closed row to pretend it is waiting for something.
        if state_word(row.get("state")) not in ("stopped", "retired", "done", "withdrawn"):
            problem = mechanism_problem(repo, row.get("brings-back"))
            if problem:
                refusals.append((rid, problem))
        # A state cell may carry its date and reason after the state word - "retired 2026-12-11: the target is
        # closed" - because the reason is what makes a park or a closure a decision rather than a blank. The word
        # that decides the state is the first one; the rest is for the person reading the row.
        if state and state_word(state) not in STATES:
            refusals.append((rid, "state %r is not one of %s" % (state_word(state), ", ".join(STATES))))
        if state and state_word(state) in PARKED:
            # One check per row, made here so the refusal names the row and the reason together.
            for _rid, why in roster_check_defects(repo, [row]):
                refusals.append((rid, why))
        if row.get("benchmark"):
            # A parked lane has no result to measure: that is what parking means, and a glob that happens to
            # match something else would be a softer benchmark than the one the lane owes. `-` is the only
            # benchmark a dormant row may carry, and it is refused on any row that is not parked.
            if row["benchmark"].strip() == "-":
                if state_word(state) not in ("dormant", "stopped", "retired", "withdrawn"):
                    refusals.append((rid, "benchmark `-` is for a dormant row: a lane that is not parked is "
                                          "measured, and a lane measured by nothing is the debt file again"))
            elif state_word(state) == "withdrawn":
                # Withdrawn means the artefact the benchmark names is not in the tree and there is no work behind it.
                # Measuring it would report NOT-MEASURED for ever and read as a lane somebody should fix.
                parked.append((rid, row.get("lane") or "", row.get("task") or ""))
                result = None
            else:
                try:
                    result = measure(repo, row["benchmark"], row["id"], readings)
                    measured.append((row, result))
                except ValueError as exc:
                    refusals.append((rid, str(exc)))
                    result = None
                if result and result.get("refused_absence"):
                    refusals.append((rid, result["how"]))
                if result and state == "done" and not result["met"]:
                    refusals.append((rid, "claims done, and its own benchmark says %s (target %s %s)"
                                     % (result["how"], result["op"], result["target"])))

        agent = (row.get("agent") or "").strip().strip("`")
        row["_agent"] = agent
        if agent and agent != "none":
            covered.add(agent)
            if not AGENT_ID.fullmatch(agent):
                refusals.append((rid, "agent %r is not an agent id" % agent))
            elif listed is not None and agent not in listed:
                refusals.append((rid, "agent %s is not in %s: the table names an agent the registry does not carry"
                                 % (agent, LANES)))
            if roster is not None and agent not in roster:
                red_here.append("names agent %s, which the live roster read at %s does not carry: the scheduler has "
                                "no such agent, so nothing can bring this lane back" % (agent, roster_stamp))

        minutes = parse_alarm(row.get("alarm"))
        if row.get("alarm") and minutes is None:
            refusals.append((rid, "alarm %r is not `<n>m` or `<n>h`" % row["alarm"]))
        when = parse_when(row.get("last"))
        moved, source = last_moved(repo, row.get("benchmark") or "")
        row["_git_last"] = moved
        if moved is not None:
            when, row["_last_src"] = moved, "git: %s" % source
        else:
            row["_last_src"] = "the row's own cell (%s)" % source
        if (row.get("run") or "").strip() not in ("", "-"):
            run = (runs.get(rid) or {}).get("ok")
            if run:
                row["_run"] = run
                rw = parse_when(run.get("ts"))
                if rw is not None and (when is None or rw > when):
                    when = rw
                    row["_last_src"] = ("its own recorded run `%s` (exit 0: %s)"
                                        % (run.get("cmd", "?"), (run.get("first") or "").strip()[:110]))
        if when is not None:
            row["_last_iso"] = when.astimezone(timezone.utc).astimezone().isoformat(timespec="seconds")
        if row.get("last") and when is None:
            refusals.append((rid, "last %r is not an ISO timestamp and the benchmark gives no path to date it by"
                             % row["last"]))

        if state_word(state) in ("blocked", "stalled") and not AGENT_ID.search(row.get("return") or ""):
            refusals.append((rid, "blocked and its `return` names no agent: a lane that stops here stops silently"))
        if state_word(state) == "dormant":
            # A parked lane is a decision, not an alarm, and only if it carries the date and the reason.
            # Without both it is a lane that went quietly empty, which is the thing this table exists for.
            if not re.search(r"dormant since \d{4}-\d{2}-\d{2}", row.get("task") or ""):
                refusals.append((rid, "is dormant and its task cell does not say `dormant since <date>` and why: "
                                      "a lane parked without a date and a reason is a lane that went quietly empty"))
            else:
                parked.append((rid, row.get("lane") or "", row.get("task") or ""))
        elif state_word(state) == "unmanned":
            red_here.insert(0, "no agent is working this lane")
        elif state_word(state) not in ("done", "idle", "stopped", "retired", "withdrawn") and minutes and when:
            age = (now - when).total_seconds() / 60.0
            if age > minutes:
                red_here.append("no progress for %d minute(s); the alarm is %s (last move from %s)"
                                % (int(age), row["alarm"], row.get("_last_src")))
        if red_here:
            # The last-progress column carries the derived move, not the hand-written cell: a copy drifts, and the
            # number a person reads here has to be the one the tree gives.
            alarms.append((rid, row.get("lane") or "", "; ".join(red_here),
                           row.get("_last_iso") or row.get("last") or "-", row.get("return") or "-", brings_back()))

    if roster is not None:
        # Every agent the scheduler keeps alive is a row, with no exception. This used to exempt two kinds - a
        # platform agent whose schedule the platform holds, and an agent with no wake and no subscription, called a
        # task rather than a lane - and on 2026-12-09 that exemption hid five agents the roster names: the proactive
        # lane, the mail notifier, the i2i agent, the submissions ledger and the memory audit. A stopped agent with no
        # row is exactly the silence the table exists to end, so the exemption is gone and an agent with no row is
        # named here, whatever its schedule says.
        for agent in sorted(roster):
            if agent in covered:
                continue
            alarms.append((agent, roster[agent],
                           "the scheduler keeps this agent alive and %s carries no row for it: a scheduled lane with "
                           "no row has no result to be measured by" % TABLE, "-", "-", "-"))

    if agents:
        for agent in sorted(agents - covered):
            refusals.append((agent, "is in %s and has no row in %s: an agent with no task row has no "
                                    "result to be measured by" % (LANES, TABLE)))
    return refusals, alarms, measured, parked


def per_agent(rows, measured, alarms):
    """[(agent, {rows, measured, met, mech, alarms})] - the measurement grouped by the agent holding the rows."""
    by_id = {row["id"]: result for row, result in measured}
    counted = {}
    for rid, _lane, _why, _last, _back, _brings in alarms:
        counted[rid] = counted.get(rid, 0) + 1
    out = {}
    for row in rows:
        agent = row.get("_agent") or "none"
        slot = out.setdefault(agent, {"rows": [], "measured": 0, "met": 0, "mech": 0, "alarms": 0})
        slot["rows"].append(row["id"])
        result = by_id.get(row["id"])
        if result:
            slot["measured"] += 1
            slot["met"] += 1 if result["met"] else 0
        if (row.get("brings-back") or "").strip():
            slot["mech"] += 1
        slot["alarms"] += counted.get(row["id"], 0)
    for agent, _lane, _why, _last, _back, _brings in alarms:
        if agent.startswith("agent-"):
            slot = out.setdefault(agent, {"rows": [], "measured": 0, "met": 0, "mech": 0, "alarms": 0})
            slot["alarms"] += 1
    return sorted(out.items(), key=lambda kv: (-kv[1]["alarms"], kv[0]))


ROSTER = "_shared/AGENT-ROSTER.md"
ROSTER_READ = re.compile(r"Read from the task scheduler at (\d{4}-\d{2}-\d{2})")
ROSTER_CHECK = re.compile(r"checked against the roster (\d{4}-\d{2}-\d{2})")
PARKED = ("dormant", "stopped", "retired", "unmanned", "withdrawn")


def state_word(state):
    """The state a row is in: the first word of the cell, without the punctuation a stamped row carries after it."""
    parts = (state or "").strip().split()
    return parts[0].strip(";:,") if parts else ""


def roster_read_date(repo):
    """The day the roster in this tree was read from the scheduler, or "" when it says nothing."""
    try:
        with open(os.path.join(repo, ROSTER), encoding="utf-8") as f:
            m = ROSTER_READ.search(f.read())
        return m.group(1) if m else ""
    except OSError:
        return ""


def roster_check_defects(repo, rows):
    """A parked or closed row is a claim about the live roster, so it carries the day it was checked against it.

    Main, 2026-12-11 18:49: "dormancy lines must be re-checked against the live roster when the file is written, not
    carried forward". The failure this catches is the one that hid five dead lanes: a row written on 2026-12-10 says
    "dormant since 2026-12-08", nobody looks again, and a day later the file reads as today's state. A row whose check
    date is older than the roster in this tree has not been re-checked since that roster was read, and the gate says
    so rather than letting the old sentence pass as current.
    """
    read = roster_read_date(repo)
    if not read:
        return [("roster", "no roster read date in %s, so no parked row can be re-checked against the live roster"
                 % ROSTER)]
    out = []
    for row in rows:
        state = state_word(row.get("state"))
        if state not in PARKED:
            continue
        m = ROSTER_CHECK.search(row.get("state") or "")
        if not m:
            out.append((row.get("id", "?"), "state `%s` with no `checked against the roster <date>`: a park or a "
                        "closure is a claim about the live roster and has to carry the day it was checked" % state))
        elif m.group(1) < read:
            out.append((row.get("id", "?"), "`checked against the roster %s` predates the roster in this tree (%s): "
                        "re-check the live roster and write the day of the check" % (m.group(1), read)))
    return out


def stamp_roster_checks(repo):
    """Write the roster's own read date into every parked or closed row, so the claim names when it was checked.

    The date written is the day the roster was read from the scheduler, never today's date: a row stamped with the
    day it was typed would say it was checked when it was only copied.
    """
    read = roster_read_date(repo)
    if not read:
        return []
    path = os.path.join(repo, TABLE)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    stamped = []
    for i, line in enumerate(lines):
        if not line.startswith("| AT-"):
            continue
        cells = line.split("|")
        if len(cells) < 12:
            continue
        state = cells[9].strip()
        if state_word(state) not in PARKED:
            continue
        if ROSTER_CHECK.search(state):
            new = ROSTER_CHECK.sub("checked against the roster %s" % read, state)
        else:
            new = state + "; checked against the roster %s" % read
        if new != state:
            cells[9] = " " + new + " "
            lines[i] = "|".join(cells)
            stamped.append(cells[1].strip())
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return stamped


def refresh_last(repo, rows):
    """Rewrite the `last` column of _shared/AGENT-TASKS.md from git, and say which rows moved.

    The column was hand-typed, and on 2026-12-08 all 19 rows carried the same 18:00 - the exact drift
    `last_moved()` was written to end. `last_moved()` fixed the alarm and left the cell: every row still read
    one of three hand-typed values while the git facts were hours apart. A column a person reads has to be the
    fact, or it is the same defect with a fresh coat of paint.
    """
    path = os.path.join(repo, TABLE)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().split("\n")
    by_id = {row["id"]: row for row in rows}
    moved = []
    for i, line in enumerate(lines):
        if not line.startswith("| AT-"):
            continue
        cells = line.split("|")
        if len(cells) < 12:
            continue
        row = by_id.get(cells[1].strip())
        if not row:
            continue
        when, why = last_moved(repo, row.get("benchmark") or "")
        if not when:
            continue
        new = when.strftime("%Y-%m-%dT%H:%M%z")
        new = new[:-2] + ":" + new[-2:]  # the table's own shape, +02:00 rather than +0200
        if cells[8].strip() != new:
            moved.append((row["id"], cells[8].strip(), new))
            cells[8] = " " + new + " "
            lines[i] = "|".join(cells)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    # Every parked or closed row is re-stamped with the day this tree's roster was read, in the same write that
    # rewrites `last`: the two columns are the same kind of fact and neither may be carried forward by hand.
    stamp_roster_checks(repo)
    return moved


def write_outputs(repo, rows, measured, refusals, alarms, now, parked, reading=None):
    by_id = {row["id"]: result for row, result in measured}
    reading = reading or now.strftime("%Y-%m-%dT%H:%M:%S%z")
    lines = [
        "# AGENT-BENCHMARK",
        "",
        "Generated by `scripts/agent-table.py --write` at %s from `_shared/AGENT-TASKS.md`. Never hand-edited."
        % now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "One row per lane: the benchmark it declared, the number the tree gives today, and whether that meets",
        "the target. The number is a result the repository holds, not activity: a lane that has committed a",
        "hundred times with no deliverable measures zero here.",
        "",
        "| id | lane | benchmark | measured | target | met | read at |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        result = by_id.get(row["id"])
        if not result:
            lines.append("| %s | %s | %s | not measurable | - | NO | %s |" % (
                row["id"], row.get("lane", ""), (row.get("benchmark") or "").replace("|", "/"), reading))
            continue
        lines.append("| %s | %s | %s | %s | %s %s | %s | %s |" % (
            row["id"], row.get("lane", ""), row["benchmark"].replace("|", "/"), result["how"],
            result["op"], result["target"], "yes" if result["met"] else "NO", reading))
    # Per agent, because that is what he asked for: a benchmark that measures the result per agent. A table grouped
    # by lane cannot answer it - one agent holding four lanes was reported as four lanes and never as one agent's
    # result - and an agent with no row at all was reported nowhere.
    per = per_agent(rows, measured, alarms)
    lines += ["", "## Per agent", "",
              "The same measurement grouped by the agent that holds the rows: what one agent is answerable for, and",
              "whether the tree says it produced it. An agent the scheduler keeps alive with no row here is listed",
              "with zero lanes, because that is the answer to \"does every agent have a result measured\".", "",
              "| agent | lanes | benchmarks met | lanes with a mechanism | alarms |",
              "| --- | --- | --- | --- | --- |"]
    for agent, slot in per:
        lines.append("| %s | %s | %d of %d | %d of %d | %d |"
                     % (agent, ", ".join(slot["rows"]) or "none", slot["met"], slot["measured"],
                        slot["mech"], len(slot["rows"]), slot["alarms"]))
    met = sum(1 for _, r in measured if r["met"])
    unmeasured = [row["id"] for row in rows if (by_id.get(row["id"]) or {}).get("not_measured")]
    lines += ["", "**%d of %d measured lane(s) meet their benchmark.** %d refusal(s), %d alarm(s)."
              % (met, len(rows), len(refusals), len(alarms))]
    if unmeasured:
        # Said in these words, in the file and in the run's own output: a metric that cannot read history must not
        # look like a metric that read it and found nothing.
        lines += ["", "**NOT-MEASURED: %d lane(s) could not be counted here - %s.** A shallow checkout or a lane's "
                  "first reading is not a zero." % (len(unmeasured), ", ".join(unmeasured))]
    with open(os.path.join(repo, BENCHMARK_MD), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    alarm_lines = [
        "# ALARMS",
        "",
        "Generated by `scripts/agent-table.py --write` at %s. Never hand-edited." % now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "",
        "Every lane that has stopped moving or has nobody working it, and where it returns to. This is the",
        "file that answers his requirement that no agent stops silently: a row here is a lane that has to come",
        "back to him, and main reads this file before it reports the day.",
        "",
    ]
    if refusals:
        alarm_lines += ["## Refused rows - these cannot be measured or cannot return", "",
                        "| row | why |", "| --- | --- |"]
        alarm_lines += ["| `%s` | %s |" % (rid, why.replace("|", "/")) for rid, why in refusals]
        alarm_lines.append("")
    if alarms:
        alarm_lines += ["## Alarms - these lanes are red", "",
                        "| row | lane | why it is red | last progress | returns to | what brings it back |",
                        "| --- | --- | --- | --- | --- | --- |"]
        alarm_lines += ["| `%s` | %s | %s | %s | %s | %s |" % a for a in alarms]
        alarm_lines.append("")
    if parked:
        alarm_lines += ["## Dormant, by decision - parked with a date and a reason, not an alarm", "",
                        "| row | lane | why |", "| --- | --- | --- |"]
        alarm_lines += ["| `%s` | %s | %s |" % (rid, lane, why.replace("|", "/")[:400]) for rid, lane, why in parked]
        alarm_lines.append("")
    if not refusals and not alarms:
        alarm_lines += ["Nothing is refused and no lane is stalled. That is a statement about the table as it",
                        "stands at the timestamp above, not a claim about the work."]
    with open(os.path.join(repo, ALARMS_MD), "w", encoding="utf-8") as f:
        f.write("\n".join(alarm_lines) + "\n")


PROVE_TABLE = """| id | lane | agent | task | result | benchmark | alarm | last | state | return | brings-back |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AT-01 | fresh lane | `agent-01M982BSJRQMAR2H3SG253PP2R` | a lane that moved now | one file | landed(glob=fresh/*.md) target=1 | 24h | 2026-12-08T18:00+02:00 | open | main | wake: every 60 min |
| AT-02 | stale lane | `agent-01M982BSJRQMAR2H3SG253PP2R` | a lane that moved three days ago | one file | landed(glob=stale/*.md) target=1 | 24h | 2026-12-08T18:00+02:00 | open | main | wake: every 60 min |
"""


def prove():
    """The derivation, on a throwaway git repository where one lane moved now and one moved three days ago.

    The point is the column. Both rows in the fixture carry the same hand-written `last`, 18:00 - the state the estate
    was in on 2026-12-08, where 19 rows read the same time and the table reported all 19 fresh. If the derivation is
    what decides, the stale lane is three days old and the fresh one is minutes old; if the column is what decides,
    both read 18:00 and the case fails.
    """
    import tempfile
    import datetime
    with tempfile.TemporaryDirectory(prefix="agent-table-prove-") as tmp:
        subprocess.run(["git", "init", "-q", tmp], check=True)
        subprocess.run(["git", "-C", tmp, "config", "user.email", "prove@example.invalid"], check=True)
        subprocess.run(["git", "-C", tmp, "config", "user.name", "agent-table prove"], check=True)
        for name, days in (("stale", 3), ("fresh", 0)):
            os.makedirs(os.path.join(tmp, name))
            open(os.path.join(tmp, name, "f.md"), "w", encoding="utf-8").write("x\n")
            stamp = (datetime.datetime.now() - datetime.timedelta(days=days)).isoformat()
            subprocess.run(["git", "-C", tmp, "add", name], check=True)
            subprocess.run(["git", "-C", tmp, "commit", "-qm", name], check=True,
                           env=dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp))
        now = now_utc(None)
        stale, stale_src = last_moved(tmp, "landed(glob=stale/*.md) target=1")
        fresh, fresh_src = last_moved(tmp, "landed(glob=fresh/*.md) target=1")
        if stale is None or fresh is None:
            print("agent-table  prove  NOT MEASURED  the throwaway repository gave no time for %s"
                  % (stale_src if stale is None else fresh_src))
            return 1
        stale_min = (now - stale).total_seconds() / 60.0
        fresh_min = (now - fresh).total_seconds() / 60.0
        ok = stale_min > 1440 and fresh_min < 60
        print("  %s  a lane whose files last moved three days ago is %.0f minutes old, and one that moved now is %.0f"
              % ("held" if ok else "MISSED", stale_min, fresh_min))
        if not ok:
            print("agent-table  prove  FAILED  the last-move derivation does not separate a stale lane from a fresh one")
            return 1
    # The `mentions=` arm, proved on a throwaway tree: a file with the right name that does not say the thing reads 0,
    # and the same file with the sentence in a heading reads 1. `rows()` reads both as 0.
    with tempfile.TemporaryDirectory(prefix="agent-table-mentions-") as tmp:
        os.makedirs(os.path.join(tmp, "docs"))
        open(os.path.join(tmp, "docs", "ENTRY.md"), "w", encoding="utf-8").write("# Rules\n\nnothing here\n")
        silent = measure(tmp, "mentions(path=docs/ENTRY.md, match=read order) target=1")
        open(os.path.join(tmp, "docs", "ENTRY.md"), "a", encoding="utf-8").write("\n## The read order is in START-HERE.md\n")
        spoken = measure(tmp, "mentions(path=docs/ENTRY.md, match=read order) target=1")
        ok = silent["value"] == 0 and spoken["value"] == 1
        print("  %s  a file that never says it reads 0 and the same file after the heading reads 1"
              % ("held" if ok else "MISSED"))
        if not ok:
            print("agent-table  prove  FAILED  `mentions=` does not separate a document that says it from one that does not")
            return 1

    # The `match=` filter, proved on a throwaway tree: a table of three rows reads 3 unfiltered and 2 when the
    # benchmark names the literal one row at a time. This is the arm that stops a target of 9 being cleared by 22
    # rows about something else.
    with tempfile.TemporaryDirectory(prefix="agent-table-match-") as tmp:
        os.makedirs(os.path.join(tmp, "_shared"))
        open(os.path.join(tmp, "_shared", "MAP.md"), "w", encoding="utf-8").write(
            "| # | what | status |\n| --- | --- | --- |\n"
            "| 1 | one | built 2026-12-08 |\n| 2 | two | cut |\n| 3 | three | built |\n")
        whole = measure(tmp, "rows(path=_shared/MAP.md) target=9")
        named = measure(tmp, "rows(path=_shared/MAP.md, match=built) target=9")
        ok = whole["value"] == 3 and named["value"] == 2
        print("  %s  a table of three rows reads %d whole and %d carrying `built`"
              % ("held" if ok else "MISSED", whole["value"], named["value"]))
        if not ok:
            print("agent-table  prove  FAILED  `match=` does not separate the named rows from the rest")
            return 1

    # The manifest rule, proved on a throwaway tree: a file that was here and is gone is a refusal, a file this
    # stage never carried is not-measured, and a file that is here is measured as before. Without the middle arm a
    # lane could read unmeasured by deleting its own files; without the last arm the first run of the gate would
    # read every absent row as a refusal.
    with tempfile.TemporaryDirectory(prefix="agent-table-manifest-") as tmp:
        os.environ["AGENT_TABLE_MANIFEST"] = os.path.join(tmp, "manifest.json")
        try:
            os.makedirs(os.path.join(tmp, "lane"))
            with open(os.path.join(tmp, "lane", "f.md"), "w", encoding="utf-8") as f:
                f.write("x\n")
            first = measure(tmp, "landed(glob=lane/*.md) target=1")
            write_manifest(tmp)
            os.remove(os.path.join(tmp, "lane", "f.md"))
            second = measure(tmp, "landed(glob=lane/*.md) target=1")
            never = measure(tmp, "landed(glob=never/*.md) target=1")
        finally:
            os.environ.pop("AGENT_TABLE_MANIFEST", None)
        arms = [
            ("file here", first["met"] and not first.get("not_measured"),
             "measured as before: %s" % first["how"]),
            ("file gone after being here",
             bool(second.get("refused_absence")) and "absent now" in second["how"], second["how"]),
            ("file this stage never carried",
             bool(never.get("not_measured")) and "never carried" in never["how"], never["how"]),
        ]
        for name, good, how in arms:
            print("  %s  manifest %-32s %s" % ("held" if good else "MISSED", name, how[:100]))
        if not all(good for _, good, _ in arms):
            print("agent-table  prove  FAILED  the manifest rule does not separate present, gone and never-carried")
            return 1

    # The `brings-back` rule, proved on strings rather than on the tree: a mechanism passes and a category does not.
    # An empty cell is already refused by the COLUMNS loop, so the cases here are the ones that look filled and are not.
    cases = [
        ("wake: every 60 min", None),
        ("wake: every 6 hours", None),
        ("wake: cron(0 21 * * ? *) daily", None),
        ("subscription: gmail", None),
        ("queue: _shared/AGENT-TASKS.md row AT-06", None),
        ("commit: 7fe505cc", None),
        ("ongoing", "no mechanism"),
        ("will resume", "no mechanism"),
        ("wake: whenever it is needed", "cadence"),
        ("commit: the landing one", "no sha"),
        ("queue: no/such/file.md row Q-1", "not a file"),
    ]
    held, total = 0, 0
    for text, want in cases:
        got = mechanism_problem(".", text)
        good = (got is None) == (want is None) and (want is None or want in got)
        held += 1 if good else 0
        total += 1
        print("  %s  brings-back %-38r %s" % ("held" if good else "MISSED", text,
                                                "is a mechanism" if got is None else got[:90]))
    # The `condition:` shape, proved on strings and on the tree: his third shape is a named condition with the
    # thing that checks it, and a condition with nothing behind it is the same wish as an empty cell.
    cond_cases = [
        ("condition: a day file is missing for a day he spoke, checked by scripts/daily-file.py", None),
        ("condition: a push runs the chain, checked by scripts/gate-loop.py", None),
        ("condition: his paid-order fixture lands", "no checker"),
        ("condition: something, checked by scripts/no-such-checker.py", "not a file"),
    ]
    parked_cases = [
        ("parked: no owner since the agent was deleted, returns when an owner is named, checked by scripts/agent-table.py", None),
        ("parked: no owner, returns when a queue row is ready, checked by scripts/ahead.py", None),
        ("parked: no owner since the agent was deleted", "does not say what ends the park"),
        ("parked: no owner, returns when an owner is named", "names nothing that checks"),
        ("parked: no owner, returns when X, checked by scripts/no-such.py", "not a file"),
    ]
    for text, want in parked_cases:
        got = mechanism_problem(".", text)
        good = (got is None) == (want is None) and (want is None or want in got)
        held += 1 if good else 0
        total += 1
        print("  %s  parked   %-72s %s" % ("held" if good else "MISSED", text[:72],
                                           "carries reason, condition and checker" if got is None else got[:80]))
    for text, want in cond_cases:
        got = mechanism_problem(".", text)
        good = (got is None) == (want is None) and (want is None or want in got)
        held += 1 if good else 0
        total += 1
        print("  %s  condition %-72s %s" % ("held" if good else "MISSED", text[:72],
                                             "names its checker" if got is None else got[:80]))
    # The roster, proved on files: a dated snapshot is read, a snapshot that has aged past its own bar is named
    # rather than trusted, and a file with no date is not a roster. This is the check that would have caught the
    # nine rows naming deleted agents while every one of them said `open`.
    with tempfile.TemporaryDirectory(prefix="agent-table-roster-") as tmp:
        os.makedirs(os.path.join(tmp, "_shared"), exist_ok=True)
        good_roster = ("# AGENT-ROSTER\n\nRead from the task scheduler at 2026-12-09T15:41:00+00:00.\n\n"
                       "| agent | name | what keeps it alive | platform |\n| --- | --- | --- | --- |\n"
                       "| `agent-01M982BSJRQMAR2H3SG253PP2R` | lifecycle owner | wake: every 60 min | no |\n")
        roster_cases = [
            ("a dated snapshot", good_roster, 0, 1),
            ("a snapshot a week old", good_roster.replace("2026-12-09T15:41:00+00:00", "2026-12-02T15:41:00+00:00"), 1, 0),
            ("a file with no date", good_roster.replace("Read from the task scheduler at 2026-12-09T15:41:00+00:00.", "read it somewhere"), 1, 0),
        ]
        for why, text, want, want_agents in roster_cases:
            open(os.path.join(tmp, ROSTER), "w", encoding="utf-8").write(text)
            found, _platform, _stamp, problems = read_roster(tmp, now_utc("2026-12-09T16:00:00+00:00"))
            good = len(problems) == want and (want or len(found or {}) == want_agents)
            held += 1 if good else 0
            total += 1
            print("  %s  roster %-38s %s" % ("held" if good else "MISSED", why,
                                             problems[0][:80] if problems else "%d agent(s) read" % len(found)))
    if held != total:
        print("agent-table  prove  FAILED  %d of %d case(s) held" % (held, total))
        return 1
    print("agent-table  prove  CLEAN  %d of %d: the last move is read from the tree, a mechanism is not a mood, a "
          "condition names the thing that checks it, a roster that has aged is named rather than trusted, and an "
          "empty cell is a red row" % (held, total))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="agent-table")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true", help="write AGENT-BENCHMARK.md and ALARMS.md")
    ap.add_argument("--caller", default=None, metavar="AGENT_ID",
                    help="the agent running the refresh; the task list omits the caller, so it is added back")
    ap.add_argument("--roster-from", default=None, metavar="JSON",
                    help="write _shared/AGENT-ROSTER.md from the JSON `tools tasks list --json` returned")
    ap.add_argument("--strict", action="store_true", help="exit 1 on a refusal: a row that cannot be measured "
                                                          "or cannot return")
    ap.add_argument("--alarms-only", action="store_true",
                    help="exit 1 when any lane is red - stalled, unmanned, or with nothing that brings it back")
    ap.add_argument("--block-on-alarms", action="store_true",
                    help="with --strict, an alarm refuses too, so a lane going quiet stops a push")
    ap.add_argument("--now", default=None, help="ISO timestamp to measure staleness against")
    ap.add_argument("--prove", action="store_true",
                    help="run the last-move refusal case on a throwaway repository first, then the table")
    ap.add_argument("--record-run", default=None, metavar="ROW_ID",
                    help="run the row's own instrument (after `--`), append the run to %s, and exit with it" % RUNS)
    ap.add_argument("run_command", nargs=argparse.REMAINDER, help="the command, after `--`")
    a = ap.parse_args(argv)
    if a.roster_from:
        return write_roster(os.path.abspath(a.repo), a.roster_from,
                            (now_utc(a.now)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            caller=a.caller)
    if a.record_run:
        cmd = list(a.run_command)
        if cmd and cmd[0] == "--":
            cmd = cmd[1:]
        return record_run(os.path.abspath(a.repo), a.record_run, cmd)
    if a.prove and prove():
        return 1

    repo = os.path.abspath(a.repo)
    try:
        rows = read_table(repo)
        agents = lane_agents(repo)
    except (OSError, ValueError) as exc:
        print("agent-table: %s" % exc)
        return 2
    if agents is None:
        print("agent-table: %s is not in the tree, so no agent can be checked against the registry" % LANES)
        return 2
    listed, agents = agents

    now = now_utc(a.now)
    readings = prev_readings(repo)
    refusals, alarms, measured, parked = check(repo, rows, agents, now, readings, listed)

    for row, result in measured:
        # An instrument that cannot see a row is not passing it and not failing it, and it must not print either
        # word for it. UNSEEN is its own status: a reader scanning the column for what needs work must not count a
        # row this checkout could never measure as a row somebody has to fix, and must not read it as met either.
        if result.get("not_measured"):
            status = "UNSEEN"
        elif result["met"]:
            status = "met"
        else:
            status = "MISSED"
        print("%-6s %-28s %-9s %s" % (row["id"], (row.get("lane") or "")[:28], status, result["how"]))
    for row in rows:
        if row.get("_run"):
            g = row.get("_git_last")
            print("RUN     %s %s: its own recorded run `%s` at %s (exit 0: %s); the file reading is %s"
                  % (row["id"], row.get("lane", ""), row["_run"].get("cmd", "?"), row["_run"].get("ts", "?"),
                     (row["_run"].get("first") or "").strip()[:110],
                     ("the last commit on it, %s" % g.isoformat()) if g else "no commit has touched it"))
    for rid, why in refusals:
        print("REFUSED %s: %s" % (rid, why))
    for rid, lane, why, last, back, brings in alarms:
        print("ALARM   %s %s: %s (last progress %s, returns to %s, brought back by %s)"
              % (rid, lane, why, last, back, brings))
    for agent, slot in per_agent(rows, measured, alarms):
        print("AGENT   %s: %d lane(s) (%s), %d of %d benchmark(s) met, %d with a mechanism, %d alarm(s)"
              % (agent, len(slot["rows"]), ",".join(slot["rows"]) or "-", slot["met"], slot["measured"],
                 slot["mech"], slot["alarms"]))

    if a.write:
        write_outputs(repo, rows, measured, refusals, alarms, now, parked)
        refreshed = refresh_last(repo, rows)
        print("\nagent-table: wrote %s and %s" % (BENCHMARK_MD, ALARMS_MD))
        if refreshed:
            print("agent-table: refreshed the `last` column on %d row(s) from git: %s"
                  % (len(refreshed), ", ".join("%s %s -> %s" % m for m in refreshed[:6])
                     + (" ..." if len(refreshed) > 6 else "")))

    write_manifest(repo)

    with_mech = sum(1 for row in rows if (row.get("brings-back") or "").strip())
    by_row = {row["id"]: result for row, result in measured}
    not_measured = [row["id"] for row in rows if (by_row.get(row["id"]) or {}).get("not_measured")]
    print("\nagent-table: %d row(s), %d measured, %d with a mechanism, %d without, %d refused, %d alarm(s)"
          % (len(rows), len(measured), with_mech, len(rows) - with_mech, len(refusals), len(alarms)))
    if refusals:
        # A bare count is a number nobody can check, and on 2026-12-11 one was quoted: a `--write` run printed
        # "26 refused" while `--strict` printed "0 refused" on the same tree a minute later, and the 26 could not be
        # reproduced or explained from the output. Refusals are counted before this run writes anything, so a write
        # that repairs a row cannot repair the count in the same run. The ids and the reasons are printed with the
        # number for exactly that reason: a count that cannot be traced to rows is not a measurement.
        print("agent-table: the %d refusal(s), counted before this run wrote anything:" % len(refusals))
        for rid, msg in refusals[:12]:
            print("agent-table:   %-8s %s" % (rid, msg.replace("\n", " ")[:150]))
        if len(refusals) > 12:
            print("agent-table:   ... and %d more" % (len(refusals) - 12))
        if a.write:
            print("agent-table: those refusals were counted before this run wrote anything. A refusal whose reason "
                  "is that a row's roster stamp predates this roster is repaired by the write itself - that is how "
                  "one tree printed 26 refused and then 0 refused a minute later on 2026-12-11 - so re-run to read "
                  "the post-write number rather than quoting this one.")
    if not_measured:
        # Not a pass and not a silence: the run says NOT-MEASURED in those words, names the rows, and exits 6.
        # gate-loop reads 6 as its own third status - neither pass nor red - so a lane that could not be counted
        # here cannot be mistaken for a lane that was counted and found at zero.
        # The hole is named with its size, so a reader knows what share of the table the instrument could not see:
        # "six rows" alone reads as a small corner, and "6 of 62" reads as a coverage gap in a file that claims to
        # measure every lane.
        print("agent-table: UNSEEN %d of %d row(s) - NOT-MEASURED, so neither passing nor failing here: %s "
              "(a shallow checkout or a lane's first reading is not a zero)"
              % (len(not_measured), len(rows), ", ".join(not_measured)))
        if not refusals:
            return 6
    if a.alarms_only:
        return 1 if alarms else 0
    if a.strict and (refusals or (alarms and a.block_on_alarms)):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))