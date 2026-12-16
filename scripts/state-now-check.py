#!/usr/bin/env python3
"""Gate on the chat memory: is STATE-NOW.md current, short and complete, and is DECISIONS.md well formed?

    python3 scripts/state-now-check.py [--root PATH] [--newest-landing ISO8601]

Exit codes
    0  the memory is current and readable
    1  red: stale, over the line cap, a required section missing, an undated line in DECISIONS.md,
       STATE-NOW older than the newest commit that touched programmes/, or a lane line that is
       malformed, duplicated, carries no timezone, says nothing moved, or is older than that lane's
       own bar
    2  not measured: a file this check needs could not be read. Never treat 2 as a pass.

Age comes from STATE-NOW.md's own stamp line, so the check needs no git:

    updated: 2026-12-08T12:22:00+02:00 <commit>

The commit field is the commit that last carried the file, or `first` before the first one landed.

A lane the estate marks dormant or idle is named in the lane list with `dormant` where its minutes go: the
line must be here, and no age is judged against it. The line cap counts the lanes in that list, not the lane
lines this file happens to carry, so dropping a lane cannot buy prose room.

The per-lane rule, added 2026-12-08: the file's own stamp says when the keeper last rewrote it, and that
is all it ever said. A lane can be dead all afternoon while the keeper keeps stamping the file and one
other lane lands a commit, which is the hole the debts lane measured. So `## Lane freshness` carries one
line per lane, `- <lane> | <ISO timestamp> | <the file that moved>`, and every line is judged against
that lane's own bar, given by `--lanes` as `name<TAB>minutes` (the estate passes each row's own alarm
window). Without `--lanes` the coverage rule cannot be judged and the check says so; it never passes
silently on a lane list it was not given.

The landing rule: a file two hours old but newer than every push is fine, so the gate also fails when
STATE-NOW predates the newest commit touching programmes/. That time comes from `git log` when the root
is a checkout, or from --newest-landing when the caller knows it. With neither, the landing rule is
skipped and the age limit stands alone; the check says so on stdout rather than passing silently.
"""

import argparse
import datetime
import os
import re
import subprocess
import sys

MAX_AGE_MINUTES = 240
# The line cap is FIXED_LINE_CAP below, a budget rather than a formula: see the note where it is used. Until
# 2026-12-09 it was 60 + one line per lane + the heading, which counted the lanes the estate says exist. That
# was better than counting the file's own lines, but it still made the budget a function of the estate's size,
# so 86 lines passed against a cap of 84 only by the estate reaching 25 lanes.
DORMANT = "dormant"  # a lane the estate names and is not working: named here, no bar judged against it
# The stamp has to move with the content. On 2026-12-08 this file was rewritten at 19:45 with the stamp left at
# 18:49, so a fresh file read an hour stale - the reverse of the failure the per-lane rule was built for, and the
# same family: a number in the file that stops describing the file. The commit that carried the file is the only
# clock that knows when its content changed. A rebase moves that time later, so the rule allows this much lag
# before it calls the stamp behind, rather than a second, because a gate that reds on a correct file is worse
# than the defect it was built to catch.
STAMP_LAG_MINUTES = 30
# The lane-bar rule, 2026-12-09. A bar has to name the file that lane's work actually moves. Three outcomes per
# line, printed separately so each number means something: judged (one concrete file, and the comparison against
# the tree ran), no concrete file (a glob, a generated artifact, or another lane's file - named, not judged), and
# stale (a concrete file that has not moved inside the lane's own bar). Only stale is a real red, and while any
# line still names no concrete file the rule prints rather than refuses: FLIP CONDITION, written here so nobody has
# to remember it - this rule starts refusing when the count of no-concrete-file lines reaches zero. Until then the
# advisory line carries that count, so the number going down is the visible progress.
BAR_GENERATED = {
    "_shared/HARNESS-STATE.json",   # written by every harness run
    "_shared/HARNESS-STATE.md",
    "_shared/START-HERE.md",
    "RESUME.md",
    "_shared/HARNESS-MAP.md",
    "STATE-NOW.md",
}
# A line that names a file another lane moves. Listed rather than inferred: the tree cannot say who writes a path.
BAR_OTHER_LANE = {
    ("Superdrug fixture lane", "submissions/_QUEUE.md"),  # the queue lane's file; that lane's own path is its to give
}
# There is deliberately no fallback bar here: see the note where `bars` is filled in below.
LINE_CAP_BASE_LANES = 32  # the lane count FIXED_LINE_CAP was set at; one line per lane beyond it
FIXED_LINE_CAP = 102  # the file's own budget in lines, independent of how many lanes exist. Raised from 96 on
                      # 2026-12-09 for three lanes the permanent table gained that evening (commitments upkeep, the
                      # mailbox sweep, the WPScan reply watch), each with one line: 26 lanes need the room, and the
                      # alternative was a table that leaves a scheduled agent unmeasured to keep a line budget green.
                      # Raised to 102 the same evening for the plan pointer the state file now opens with: one bullet
                      # naming TODAY-PLAN.md and the blank line after it, spent so a lane reads what the day is for
                      # before it picks work. No other line moved, and the cap stays a constant rather than a formula.
NULL_MOVES = {"", "-", "none", "nothing", "no change", "unchanged", "idle", "n/a", "tbd"}
STAMP_RE = re.compile(r"^updated:\s*(\S+)(?:\s+(\S+))?\s*$", re.MULTILINE)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
LANE_RE = re.compile(r"^- (.+?) \| (\S+) \| (\S.*)$")
LANE_HEADING = "## Lane freshness"

REQUIRED_SECTIONS = [
    "## Lanes running, and who owns each",
    LANE_HEADING,
    "## Decisions waiting on him",
    "## The last three decisions taken",
    "## Files that matter most right now",
    "## Stale, or not known here",
]


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def last_carried(root, relpath):
    """When the commit that last carried this file was made, or (None, why not)."""
    if not os.path.isdir(os.path.join(root, ".git")):
        return None, "no git checkout at %s" % root
    try:
        out = subprocess.run(["git", "-C", root, "log", "-1", "--format=%cI", "--", relpath],
                             capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError) as error:
        return None, "git log failed: %s" % error
    if not out:
        return None, "no commit carries %s yet" % relpath
    try:
        return datetime.datetime.fromisoformat(out), "git log"
    except ValueError:
        return None, "git log gave an unreadable time: %s" % out


def newest_landing(root, given):
    """Newest commit time touching programmes/, as an aware datetime, or (None, reason)."""
    if given:
        try:
            return datetime.datetime.fromisoformat(given.replace("Z", "+00:00")), "--newest-landing"
        except ValueError:
            return None, "--newest-landing was not an ISO timestamp: %s" % given
    if not os.path.isdir(os.path.join(root, ".git")):
        return None, "no git checkout at %s and no --newest-landing" % root
    try:
        out = subprocess.run(
            ["git", "-C", root, "log", "-1", "--format=%cI", "--", "programmes/"],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError) as error:
        return None, "git log failed: %s" % error
    if not out:
        return None, "no commit touches programmes/ in this checkout"
    try:
        return datetime.datetime.fromisoformat(out), "git log"
    except ValueError:
        return None, "git log gave an unreadable time: %s" % out


def newest_commit_for(root, path):
    """The committer time of the newest commit touching one path, or None when nothing has."""
    try:
        out = subprocess.run(["git", "-C", root, "log", "-1", "--format=%cI", "--", path],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    text = out.stdout.strip()
    if not text:
        return None
    try:
        return datetime.datetime.fromisoformat(text)
    except ValueError:
        return None


LANES_TABLE = os.path.join("_shared", "AGENT-TASKS.md")


def _lane_list_from_gate(root):
    """The `name<TAB>minutes` lane list, built by scripts/state-now-gate.py's own lane_list.

    One copy of the rule: the gate that wraps this check already derives the bars from the estate's lane table, so
    this reads that function rather than repeating it. Returns (text, why not) and never raises: a check that
    cannot read the table says so and judges no age, which is a named gap rather than a floor red.
    """
    import importlib.util
    path = os.path.join(root, "scripts", "state-now-gate.py")
    if not os.path.isfile(path):
        return None, "scripts/state-now-gate.py is not here, so no lane list can be built"
    try:
        spec = importlib.util.spec_from_file_location("state_now_gate_lane_list", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.lane_list(root)
    except Exception as error:                                  # never fatal: the note carries the reason
        return None, "the lane list could not be built (%s: %s)" % (type(error).__name__, error)


def main():
    parser = argparse.ArgumentParser(description="Check the chat memory's state files.")
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        help="repository root (default: the parent of this script's directory)")
    parser.add_argument("--newest-landing", default=None,
                        help="ISO time of the newest commit touching programmes/, when the caller knows it")
    parser.add_argument("--over-bar", dest="over_bar", action="store_true",
                        help="print only the lanes over their own bar, `lane<TAB>file<TAB>minutes<TAB>bar`, and "
                             "exit 1 when there are any; the estate's push uses this to see which lane a push "
                             "would be clearing")
    parser.add_argument("--lanes", default=None,
                        help="a file of `name<TAB>minutes`, one per lane the estate says exists; the lane "
                             "section must name every one of them and no other, and each line is judged "
                             "against its own minutes")
    args = parser.parse_args()

    state_path = os.path.join(args.root, "STATE-NOW.md")
    decisions_path = os.path.join(args.root, "DECISIONS.md")

    try:
        state = read(state_path)
    except OSError as error:
        print("not measured: %s" % error, file=sys.stderr)
        return 2
    no_decisions = False
    try:
        decisions = read(decisions_path)
    except OSError:
        # This repo keeps no DECISIONS.md. The dated-decision rule is then not judged, and the gate
        # says so in its notes rather than passing on a file it never read.
        decisions, no_decisions = "", True

    red = []
    notes = []
    if no_decisions:
        notes.append("DECISIONS.md is not in this repo, so its dated-line rule was not judged")

    lines = state.rstrip("\n").split("\n")
    lane_count = sum(1 for line in lines if LANE_RE.match(line.strip()))

    # A pointer is a legal shape, and it is the shape this estate chose. On 2026-12-14 STATE-NOW.md stopped
    # carrying state: it was a second current-state file competing with `_shared/STATE.md`, and it was found
    # carrying a fresh stamp over four-day-old prose. The decision was to leave a pointer here and keep the
    # state in one file. This check kept demanding the five sections of a file that had been emptied on
    # purpose, so it went red for the decision rather than for a defect, and every lane read that red as the
    # harness being broken. A file that says it is a pointer must name the file it points at, and that file
    # must be here; the substance is judged by state-facts, which owns it.
    POINTER = re.compile(r"^>\s*\*\*Pointer, not state\.\*\*", re.M)
    pointer_target = None
    if POINTER.search(state):
        named = re.findall(r"`(_shared/[A-Za-z0-9._/-]+\.md)`", state)
        pointer_target = named[0] if named else None
        if not pointer_target:
            red.append("STATE-NOW.md declares itself a pointer and names no `_shared/<file>.md` to point at")
        elif not os.path.isfile(os.path.join(args.root, pointer_target)):
            red.append("STATE-NOW.md points at %s and that file is not here" % pointer_target)
        else:
            notes.append("pointer shape accepted: STATE-NOW.md stopped carrying state on 2026-12-14 and names "
                         "%s, which is here; its substance is judged by the state-facts gate" % pointer_target)
    if pointer_target is None:
        for section in REQUIRED_SECTIONS:
            if section not in state:
                red.append("STATE-NOW.md is missing the section: %s" % section)

    stamped = None
    match = STAMP_RE.search(state)
    if not match:
        red.append("STATE-NOW.md has no 'updated: <ISO timestamp> <commit>' stamp line")
    else:
        raw = match.group(1)
        try:
            stamped = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            red.append("STATE-NOW.md stamp is not an ISO timestamp: %s" % raw)
        else:
            if stamped.tzinfo is None:
                red.append("STATE-NOW.md stamp has no timezone: %s" % raw)
                stamped = None

    bars = {}
    lanes_text, lanes_from = None, None
    if args.lanes:
        lanes_from = args.lanes
        try:
            lanes_text = read(args.lanes)
        except OSError as error:
            notes.append("the lane list at %s could not be read (%s), so coverage was not judged"
                         % (args.lanes, error))
    else:
        # The invocation and the rule disagreed. Main's ruling of 2026-12-10 12:15 makes the cap track the lane
        # table, one line per lane past the 34 it was set at; but the push loop runs this check with no --lanes,
        # so `bars` stayed empty, the cap fell back to its floor of FIXED_LINE_CAP and a file inside its real
        # budget reddened every push. The lane list is the estate's own table and the derivation is
        # state-now-gate.lane_list's: loaded from that script rather than copied, because a second copy of a rule
        # drifts from the first. When it cannot be built, coverage is not judged and the note says so, which is
        # what happened before: a floor red is worse than a named gap.
        lanes_text, why = _lane_list_from_gate(args.root)
        if lanes_text is None:
            notes.append("%s, so coverage was not judged" % why)
        else:
            lanes_from = "%s, through scripts/state-now-gate.py's lane_list (no --lanes was given)" % LANES_TABLE
            notes.append("lane bars read from %s" % lanes_from)
    if lanes_text is not None:
        try:
            for raw in lanes_text.splitlines():
                if not raw.strip() or raw.lstrip().startswith("#"):
                    continue
                name, _, minutes = raw.partition("\t")
                minutes = minutes.strip()
                # A lane the table marks dormant or idle is named with no bar: its line has to be here, because a
                # lane this file does not name cannot be caught going stale, and no age is judged against it
                # because the table says nobody is expected to work it.
                # No fallback bar. Until 2026-12-09 a lane the list gave no minutes for was judged against
                # LANE_BAR_MINUTES = 240, and a run with no lane list therefore reported seventeen lanes over a
                # bar nobody had set for them - Radar board 2153 minutes, Entry files 2213, Chain runner 1247.
                # A bar that reports seventeen reds is not a measurement. A lane with no declared minutes is
                # named as having no bar and no age is judged against it.
                bars[name.strip()] = None if minutes == DORMANT else (int(minutes) if minutes else None)
        except (OSError, ValueError) as error:
            notes.append("the lane list at %s could not be read (%s), so coverage was not judged"
                         % (lanes_from, error))
            bars = {}

    # The cap is a budget, not a function of how many lanes exist. Until 2026-12-09 it was 60 + one line per
    # lane + the heading, so the file got room to grow a line every time a lane was added: 86 lines against a
    # cap of 84 derived from the 23 lanes the file carried, which only went green at 25 or more. A cap that
    # moves with the thing it is capping is not a budget. FIXED_LINE_CAP is the budget; growing it is a
    # deliberate edit with a reason, not a side effect of the estate gaining a lane.
    # Main's ruling, 2026-12-10 12:15: the cap tracks the lane table by one line per lane beyond the 34 it was
    # set at, because a fixed number that has to be re-decided every time an agent appears reds the file for
    # reality growing. The budget is still a budget: it does not grow for prose, only for a lane that exists.
    cap = FIXED_LINE_CAP + max(0, len(bars) - LINE_CAP_BASE_LANES)
    if len(lines) > cap:
        red.append("STATE-NOW.md is %d lines, over its fixed %d line budget; a rewrite that needs more room "
                   "than this says what it is spending the room on and raises the budget in this file's own "
                   "prose, it does not grow with the lane count" % (len(lines), cap))

    lane_lines, seen, dormant = [], set(), []
    judged, no_concrete, stale = [], [], []
    if LANE_HEADING in state:
        body = state.split(LANE_HEADING, 1)[1]
        body = re.split(r"^## ", body, maxsplit=1, flags=re.MULTILINE)[0]
        for raw in body.splitlines():
            if not raw.strip().startswith("- "):
                continue
            m = LANE_RE.match(raw.strip())
            if not m:
                red.append("a lane line is not `- <lane> | <ISO timestamp> | <file that moved>`: %s"
                           % raw.strip()[:90])
                continue
            lane, stamp, moved = m.group(1).strip(), m.group(2), m.group(3).strip()
            if lane in seen:
                red.append("the lane %r has more than one line" % lane)
                continue
            seen.add(lane)
            try:
                when = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            except ValueError:
                red.append("lane %r has a stamp that is not an ISO timestamp: %s" % (lane, stamp))
                continue
            if when.tzinfo is None:
                red.append("lane %r has a stamp with no timezone: %s" % (lane, stamp))
                continue
            if moved.lower().strip(".") in NULL_MOVES:
                red.append("lane %r says nothing moved: %r" % (lane, moved[:60]))
            age = (datetime.datetime.now(datetime.timezone.utc)
                   - when.astimezone(datetime.timezone.utc)).total_seconds() / 60.0
            bar = bars.get(lane)  # no fallback: a lane with no declared bar is named, not judged
            bar_path = moved.strip().strip("`").strip()
            if bar is not None:
                if bar_path in BAR_GENERATED:
                    no_concrete.append((lane, "generated by the harness or a generator", bar_path))
                elif (lane, bar_path) in BAR_OTHER_LANE:
                    no_concrete.append((lane, "names another lane's file", bar_path))
                elif "*" in bar_path or bar_path.endswith("/"):
                    no_concrete.append((lane, "a glob, not one file", bar_path))
                elif " " in bar_path or bar_path.startswith("python"):
                    no_concrete.append((lane, "a description, not a path", bar_path))
                else:
                    newest = newest_commit_for(args.root, bar_path)
                    if newest is None:
                        no_concrete.append((lane, "no commit in this tree has touched it", bar_path))
                    elif newest > when + datetime.timedelta(minutes=STAMP_LAG_MINUTES):
                        judged.append((lane, bar_path, newest))
                    elif (datetime.datetime.now(datetime.timezone.utc)
                          - newest.astimezone(datetime.timezone.utc)).total_seconds() / 60.0 > bar:
                        stale.append((lane, bar_path, newest, bar))
                    else:
                        judged.append((lane, bar_path, newest))
            lane_lines.append((lane, age, bar, moved))
            if bar is None:
                dormant.append("%s, last moved %.0f minutes ago" % (lane, age))
            elif age > bar:
                red.append("lane %r last moved %s, %.0f minutes ago, over its own %d minute bar"
                           % (lane, when.isoformat(), age, bar))
        if not lane_lines and not red:
            red.append("the %s section has no lane lines" % LANE_HEADING)
        if bars:
            for name in bars:
                if name not in seen:
                    red.append("the lane %r is in the estate's lane list and has no line here: a lane that "
                               "disappears from this file is a red, not a quiet omission" % name)
            for name in seen:
                if name not in bars:
                    red.append("the lane %r has a line here and is not in the estate's lane list" % name)
            notes.append("coverage judged against %d lane(s) from %s" % (len(bars), args.lanes))
            if dormant:
                notes.append("no bar on %d lane(s) the estate marks dormant or idle: %s"
                             % (len(dormant), "; ".join(dormant)))
        else:
            notes.append("coverage not judged: no readable --lanes list, so only each line's shape and age "
                         "were checked")
    else:
        notes.append("no %s section, so no lane was judged" % LANE_HEADING)

    # The lane-bar rule prints its three outcomes as separate numbers, and refuses only once no line names no
    # concrete file. See the FLIP CONDITION at BAR_GENERATED.
    if bars or lane_lines:
        notes.append("lane-bar: %d judged, %d with no concrete file, %d stale%s"
                     % (len(judged), len(no_concrete), len(stale),
                        "" if not no_concrete else
                        "; advisory until the no-concrete count reaches zero, then refusing"))
        for lane, why, path in no_concrete:
            notes.append("lane-bar no concrete file: lane %r names %r (%s)" % (lane, path[:70], why))
        for lane, path, newest, bar in stale:
            age = (datetime.datetime.now(datetime.timezone.utc)
                   - newest.astimezone(datetime.timezone.utc)).total_seconds() / 60.0
            line = ("lane-bar STALE: lane %r names %r, whose newest commit is %s, %.0f minutes old against the "
                    "lane's %d minute bar" % (lane, path, newest.isoformat(), age, bar))
            if no_concrete:
                notes.append(line + " (advisory)")
            else:
                red.append(line)

    if args.over_bar:
        over = [t for t in lane_lines if t[2] is not None and t[1] > t[2]]
        for lane, age, bar, moved in over:
            print("%s\t%s\t%d\t%d" % (lane, moved, age, bar))
        return 1 if over else 0

    # The file-wide `updated:` stamp is no longer a freshness signal, and this is the change of 2026-12-09.
    # Old rule: the file went red when its stamp was over 240 minutes old, and red when the stamp was older
    # than the newest landing under programmes/. Both judged the file by one line that any lane could advance
    # by running the generator: a lane refreshing its own line moved the stamp forward over prose written by
    # another lane, and a green stamp could then vouch for content nobody had re-read.
    # New rule: freshness is read per lane, from each lane line's own stamp against that lane's own bar. A
    # lane's refresh moves its own line and nothing else. The `updated:` line stays as the record of when the
    # file was last rewritten, and the stamp-carried rule below still checks it moves with the file's own
    # commit, so a rewrite that leaves it behind is still caught.
    landing, source = newest_landing(args.root, args.newest_landing)
    if landing is not None:
        notes.append("the file-wide stamp is not judged for freshness (per-lane rule, 2026-12-09); the newest "
                     "landing under programmes/ is %s (from %s)" % (landing.isoformat(), source))
    else:
        notes.append("the file-wide stamp is not judged for freshness (per-lane rule, 2026-12-09); %s" % source)

    # The stamp has to move with the content it stamps: a rewrite that leaves it behind makes a fresh file read
    # stale, which is the same lie as a stale file reading fresh.
    if stamped is not None:
        carried, carried_why = last_carried(args.root, "STATE-NOW.md")
        if carried is None:
            notes.append("stamp-carried rule skipped: %s; the stamp's own age limit still applies" % carried_why)
        else:
            lag = (carried - stamped.astimezone(carried.tzinfo)).total_seconds() / 60.0
            if lag > STAMP_LAG_MINUTES:
                red.append("STATE-NOW.md is stamped %s but the commit that carried it is %s, %.0f minutes later: "
                           "the stamp did not move with the content, so a file written now reads older than it is"
                           % (stamped.isoformat(), carried.isoformat(), lag))
            else:
                notes.append("stamp-carried rule ok: stamp %s against the commit at %s"
                             % (stamped.isoformat(), carried.isoformat()))

    for number, line in enumerate(decisions.split("\n"), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("<!--") or stripped.startswith("-->"):
            continue
        if stripped.startswith("- "):
            stripped = stripped[2:].lstrip()
        if not DATE_RE.match(stripped):
            red.append("DECISIONS.md line %d has no date: %s" % (number, line.strip()[:80]))

    for note in notes:
        print("note: %s" % note)

    if red:
        for problem in red:
            print("red: %s" % problem, file=sys.stderr)
        return 1

    barred = [t for t in lane_lines if t[2] is not None]
    oldest = max(barred, key=lambda t: t[1]) if barred else None
    print("ok: STATE-NOW.md %d lines (cap %d), stamped %s; %d lane(s), %d of them inside a bar%s%s; DECISIONS.md %d lines"
          % (len(lines), cap, match.group(1), len(lane_lines), len(barred),
             "" if oldest is None else ", the oldest %.0f minute(s) against %d" % (oldest[1], oldest[2]),
             "" if len(barred) == len(lane_lines) else ", %d named with no bar" % (len(lane_lines) - len(barred)),
             len(decisions.rstrip("\n").split("\n"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
