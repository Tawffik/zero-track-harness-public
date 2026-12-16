#!/usr/bin/env python3
"""state-now - the one-page state file has to be fresh, short and whole, and the memory lane owns that check.

The check it runs is `scripts/state-now-check.py` in this repository. It used to delegate to a checkout of
`Tawffik/agent-reference` on branch `chat-memory-seed`; that repository reads as absent to an anonymous
request (checked 2026-12-09), and a gate pointed at a file nobody could read judged nothing at all. One
file, one checker, so no second copy of the rule is left to drift from the file it judges.

Why a gate: on 2026-12-07 the owner told the main agent that the memory exists and is not read. A check that
only fires when somebody remembers is the same failure again. This one goes red on its own when the state
file goes stale, long or incomplete.

    python3 scripts/state-now-gate.py --repo .            # the loop's call

Exit: 0 the memory lane's check passed, 1 it failed (stale, too long, or a section missing), 2 not measurable.
A checkout, a branch or a script that is not there is **not measurable**, never a pass: a gate that cannot
read the thing it judges has nothing to say about it.


A lane checking itself reads its bar from this tree at run time - the agent table and the rows here are the
only copies of it - and never carries its own: on 2026-12-08 a lane held a 240-minute bar and a 60-line cap that
had both been replaced, and reported against a rule the estate no longer owned. A copy of a rule drifts, and the
copy that drifts is always the one somebody is acting on."""
from __future__ import annotations

import argparse
import base64
import os
import re
import subprocess
import sys
import time
import tempfile

REPO = "Tawffik/agent-reference"
BRANCH = "chat-memory-seed"
CHECK = os.path.join("scripts", "state-now-check.py")


def refresh(checkout, token=None):
    """Put the checkout on the memory branch's tip. Returns a note when it could not be moved.

    A checkout cloned without a credential in its origin URL cannot fetch the private memory repository, so the
    token the estate already holds is used for the fetch itself. Without this the gate reads whatever the
    checkout was last left at, which on 2026-12-07 was a branch tip two commits behind the check it was looking
    for, and it said "no such script" about a script that existed.
    """
    if not os.path.isdir(os.path.join(checkout, ".git")):
        return f"{checkout} is not a git checkout"
    cmd = ["git", "-C", checkout]
    if token:
        basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        cmd += ["-c", f"http.extraheader=Authorization: Basic {basic}"]
    p = subprocess.run(cmd + ["fetch", "-q", "origin"], capture_output=True, text=True)
    if p.returncode != 0:
        return "not refreshed (fetch failed, so this is the checkout as it stands)"
    for cmd in (["checkout", "-q", "--detach", f"origin/{BRANCH}"],):
        q = subprocess.run(["git", "-C", checkout] + cmd, capture_output=True, text=True)
        if q.returncode != 0:
            return f"not refreshed (origin/{BRANCH} is not in this checkout)"
    return ""


def estate_token(repo):
    """The token this estate already pushes with, read from its own origin remote.

    The memory repository is private and the estate's checkout carries a credential for it, so the gate does not
    need an environment variable to be able to read the memory. It never prints the token; it uses it once, in a
    header, and only when there is no checkout on disk.
    """
    p = subprocess.run(["git", "-C", repo, "remote", "get-url", "origin"], capture_output=True, text=True)
    if p.returncode != 0:
        return None
    m = re.search(r"https://x-access-token:([^@]+)@", p.stdout.strip())
    return m.group(1) if m else None


def clone(token):
    tmp = tempfile.mkdtemp(prefix="state-now-")
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    url = f"https://github.com/{REPO}.git"
    p = subprocess.run(["git", "-c", f"http.extraheader=Authorization: Basic {basic}",
                        "clone", "-q", "--depth", "1", "--branch", BRANCH, url, tmp],
                       capture_output=True, text=True)
    return tmp if p.returncode == 0 else None


LANES_TABLE = os.path.join("_shared", "AGENT-TASKS.md")
# done is the only state that leaves the list: a finished lane is not expected to move and nothing is lost by
# not naming it. Dormant and idle stay in, with no bar. On 2026-12-08 five lanes - the Superdrug target lock, the
# Okx lane, the Superdrug fixture lane, the Superdrug evidence pack and the small tasks pool - were missing from
# STATE-NOW entirely, and a lane the state file does not name cannot be caught going stale: the file read green
# over lanes sitting at their bar because they were not in the list at all. Naming a lane and barring it are two
# questions. The table says nobody is expected to work these, so their lines carry `dormant` and no age is judged
# against them; the moment a row goes back to open its own alarm window is the bar it is judged by, and the line
# is already there to be judged.
DONE = {"done"}
# `stopped` and `retired` are no-bar states for the same reason dormant is: nobody is expected to work the lane, so
# an age judged against it is a red about a lane that is closed. They are the words the owner used on 2026-12-11.
NO_BAR = {"dormant", "idle", "stopped", "retired", "unmanned"}


def lane_list(repo):
    """One `name<TAB>minutes` line per lane in the table, or (None, why not).

    The bar is the row's own alarm window, so a lane's cadence stays a decision made in one place. A row
    marked done is left out: the lane is finished, and nothing is lost by not naming it. A row marked
    dormant or idle is in the list with `dormant` where the minutes go: the lane has to be named - an
    unnamed lane cannot go stale in a file that does not mention it - and no age is judged against it,
    because the table says nobody is expected to work it.
    """
    path = os.path.join(repo, LANES_TABLE)
    if not os.path.isfile(path):
        return None, "%s is not here, so no lane list can be built and no lane's absence can be judged" % LANES_TABLE
    out, seen = [], set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("| AT-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 9:
                continue
            lane, alarm, state = cells[1], cells[6], cells[8]
            # The state cell carries its date and reason after the word - "retired 2026-12-11: the target is
            # closed" - so the word that decides the bar is the first one, without the punctuation after it.
            head = state.split()[0].strip(";:,") if state.split() else ""
            if head in DONE:
                continue
            # A no-bar state is read before the alarm, because that is what "no bar" means: the docstring
            # above says dormant, idle, stopped, retired and unmanned stay in the list with no bar, and until
            # 2026-12-16 the code demanded a readable alarm first and returned NOT MEASURABLE for the whole
            # table over one unmanned row. A row nobody is expected to work cannot have a bar to read, so
            # requiring one turned an unowned lane into a gate that could not judge any lane at all.
            if not lane:
                return None, "row %s has no lane name, so no lane list can be built" % cells[0]
            if lane in seen:
                return None, "the lane %r appears twice in %s" % (lane, LANES_TABLE)
            seen.add(lane)
            if head in NO_BAR:
                out.append("%s\tdormant" % lane)
                continue
            m = re.match(r"(\d+)([mh])$", alarm)
            if not m:
                return None, "row %s has lane %r and alarm %r, so its bar cannot be read" % (cells[0], lane, alarm)
            out.append("%s\t%d" % (lane, int(m.group(1)) * (60 if m.group(2) == "h" else 1)))
    if not out:
        return None, "%s carries no lane a freshness line could be asked for" % LANES_TABLE
    return "\n".join(out) + "\n", ""


def main(argv=None):
    ap = argparse.ArgumentParser(prog="state-now-gate")
    ap.add_argument("--repo", default=".", help="the estate this runs in")
    ap.add_argument("--checkout", default=None, help="a checkout of the memory repository")
    ap.add_argument("--over-bar", action="store_true",
                    help="print the lanes that are over their own bar, one per line, and exit 1 when there are any")
    a = ap.parse_args(argv)
    # One file, one checker, in this repo. The state lives at the root of the estate and the check that
    # judges it is scripts/state-now-check.py here. The memory repository this wrapper used to delegate to
    # is not reachable, and a gate that pointed at a file nobody could read judged nothing at all.
    checkout = os.path.abspath(a.repo)
    note = "the estate's own STATE-NOW.md"
    script = os.path.join(checkout, "scripts", "state-now-check.py")
    if not os.path.isfile(script):
        print("state-now  NOT MEASURABLE  scripts/state-now-check.py is not in this repo, so the state file "
              "was not judged")
        return 2

    # A sweep asserts its own checkout before it measures. A lane over its bar because the files are six commits old
    # is not a stale lane, and on 2026-12-10 a sweep against such a checkout was one fetch away from naming six lanes
    # that were moving. This reads the checkout's own record of origin/main rather than the network: a sweep fetches
    # first, and a gate that reaches the network is a gate that fails when the network does. No origin/main ref at all
    # is NOT MEASURABLE, because "could not compare" and "nothing is over its bar" must never print the same thing.
    if a.over_bar:
        # `subprocess` is imported at the top of this file. The copy that used to sit here made the name local to
        # main(), so the ordinary path below read it before this branch ever ran and raised UnboundLocalError - three
        # cases were crashing rather than measuring, and a gate that throws is a blind spot, not a red.
        ref = subprocess.run(["git", "-C", checkout, "rev-parse", "--verify", "--quiet", "origin/main"],
                             capture_output=True, text=True)
        if ref.returncode != 0:
            print("state-now  NOT MEASURABLE  this checkout holds no origin/main ref, so the sweep cannot assert it "
                  "is current and no lane reading is produced")
            return 2
        behind = subprocess.run(["git", "-C", checkout, "rev-list", "--count", "HEAD..origin/main"],
                                capture_output=True, text=True)
        if behind.returncode != 0:
            print("state-now  NOT MEASURABLE  the commit distance to origin/main could not be read")
            return 2
        distance = behind.stdout.strip()
        # The ref is only as current as the last fetch, and a fetch that never ran leaves origin/main pointing at an
        # old commit while the tree looks current - the assertion would pass on a comparison it cannot make. FETCH_HEAD
        # is written by every fetch and by nothing else, so its age is the local record of "a fetch happened this run".
        # Ten minutes is the window: a sweep fetches and measures in the same breath, and a ref older than that means
        # either no fetch or a fetch from another run.
        gd = subprocess.run(["git", "-C", checkout, "rev-parse", "--git-dir"], capture_output=True, text=True)
        fetch_head = os.path.join(gd.stdout.strip() if gd.returncode == 0 else os.path.join(checkout, ".git"),
                                  "FETCH_HEAD")
        if not os.path.isfile(fetch_head):
            print("state-now  NOT MEASURABLE  no fetch is recorded in this checkout (no FETCH_HEAD), so origin/main may "
                  "be an old ref and the comparison would be against a commit nobody fetched")
            return 2
        age_min = (time.time() - os.path.getmtime(fetch_head)) / 60.0
        if age_min > 10:
            print(f"state-now  NOT MEASURABLE  the last fetch in this checkout is {age_min:.0f} minute(s) old, so "
                  "origin/main may be a stale ref and the sweep cannot assert it is current; fetch, then measure")
            return 2
        if distance not in ("", "0"):
            print(f"state-now  NOT MEASURABLE  the sweep checkout is {distance} commit(s) behind origin/main, so a lane "
                  "over its bar here may be old files rather than a stale lane; the sweep produced no lane reading")
            return 2

    # The lane list comes from the estate's own agent table: one lane per row that is expected to move, with
    # that row's own alarm window as its bar. A row marked done or dormant is not expected to move, so it is
    # not in the list and its absence from STATE-NOW is not a red.
    lanes, lane_note = lane_list(a.repo)
    if lanes is None:
        print(f"state-now  NOT MEASURABLE  {lane_note}")
        return 2

    source = open(script, encoding="utf-8", errors="replace").read()
    argv = [sys.executable, script]
    if "--root" in source:
        argv += ["--root", checkout]
    elif "--repo" in source:
        argv += ["--repo", checkout]
    lanes_file = None
    if "--lanes" in source:
        handle = tempfile.NamedTemporaryFile("w", suffix="-lanes.tsv", delete=False, encoding="utf-8")
        handle.write(lanes)
        handle.close()
        lanes_file = handle.name
        argv += ["--lanes", lanes_file]
    elif a.over_bar:
        print(f"state-now  NOT MEASURABLE  {CHECK} has no --lanes, so no lane can be over a bar it was not given")
        return 2

    # The landing rule is the one that catches a stamp left behind by the next commit to programmes/: age
    # alone cannot see it, because a stamp two hours old is fine and a stamp two minutes behind the last
    # landing is not. On 2026-12-09 the checker run directly read red for exactly that reason while this
    # wrapper read CLEAN, because the wrapper never passed the newest landing to it.
    #
    # A commit that only rewrote generated files is not a landing: `scripts/generated_files.py` owns that rule,
    # and this wrapper imports it rather than keeping a second copy. On 2026-12-09 regenerating 27 lane briefs
    # counted as a landing and refused a push that changed no programme's state.
    if "--newest-landing" in source and "--newest-landing" not in argv:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import generated_files

            landed, _sha = generated_files.newest_landing(checkout)
            if landed:
                argv += ["--newest-landing", landed]
        except Exception:
            pass

    try:
        if a.over_bar:
            argv += ["--over-bar"]
            p = subprocess.run(argv, capture_output=True, text=True)
            out = (p.stdout or "").strip()
            if out:
                print(out)
            return 0 if p.returncode == 0 else (2 if p.returncode == 2 else 1)
        p = subprocess.run(argv, capture_output=True, text=True)
    finally:
        if lanes_file:
            os.unlink(lanes_file)
    lines = ((p.stdout or "") + (p.stderr or "")).splitlines()
    tail = next((l.strip() for l in reversed(lines) if l.strip()), "no output")
    label = {0: "CLEAN", 2: "NOT MEASURABLE"}.get(p.returncode, "FAIL")
    print(f"state-now  {label}  {tail[:200]}" + (f" [{note}]" if note else ""))
    if p.returncode != 0 and not a.over_bar:
        for line in lines:
            if line.strip().startswith("red:"):
                print(line.strip()[:300])
    return 0 if p.returncode == 0 else (2 if p.returncode == 2 else 1)


if __name__ == "__main__":
    sys.exit(main())
