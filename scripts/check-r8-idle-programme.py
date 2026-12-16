#!/usr/bin/env python3
"""R8: do not open something new while the current thing is unfinished and nothing is on it.

His rule, 2026-12-15: do not open a new programme, tool or plan while the current one is unfinished. It is the rule this
estate breaks most often, and it is the one that turns into "everything is 80% done".

The shape this check reports is narrow on purpose, because a check that cries about a stage that is genuinely in
progress is a red everyone learns to ignore - which is where the day started:

  A VIOLATION is a programme whose current stage declares an artefact, the artefact is not in the tree, AND no live
  agent carries any of that programme's lanes. Nothing is happening on it and nobody is on it, while other lanes exist.

A stage that is unfinished with a live agent is NOT a violation: that is work in progress, which is what a stage is
supposed to look like. A stage with no declared artefact is not judged either, because there is nothing to look for.

Inputs, all in the tree: _knowledge/targets/<programme>/PIPELINE.md (the stage and the artefact it declares),
_knowledge/lanes-registered.json (which lanes belong to which project and whether anyone carries them).

Usage:
  python3 scripts/check-r8-idle-programme.py --repo .            # human output
  python3 scripts/check-r8-idle-programme.py --repo . --check    # exit 1 on any violation
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

STAGE = re.compile(r"^\*\*Stage: (S\d+) - ([^*]+)\*\*", re.M)
PRODUCED = re.compile(r"^\*\*Produced:\*\* (.+)$", re.M)


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def programmes(repo):
    root = os.path.join(repo, "_knowledge", "targets")
    if not os.path.isdir(root):
        return []
    return sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))


def stage_of(repo, programme):
    """The current stage and the artefact its own row says should exist.

    A PIPELINE.md carries a stage table - Stage | State | The number that proves it | Where it is written - and the
    row for the current stage names where its evidence lives. That cell is the declaration this check reads: a stage
    saying "not done" and pointing at a file that is not there is the shape R8 cares about.
    """
    text = read(os.path.join(repo, "_knowledge", "targets", programme, "PIPELINE.md"))
    m = STAGE.search(text)
    if not m:
        return None, None, text
    stage = m.group(1)
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not cells[0].startswith(stage):
            continue
        where = cells[3]
        path = re.search(r"`([^`]+)`", where)
        return stage, (path.group(1).strip() if path else where.strip()), text
    produced = PRODUCED.search(text)
    return stage, (produced.group(1).strip() if produced else None), text


def _awaiting_platform(row):
    """True when the ledger row's own words say the platform holds it, not us.

    `live_submissions` hands back "<id>: <status>", copied from `submissions/LEDGER.md`. A row that is Open with the
    bounty Pending and the report acknowledged is waiting on the programme; a row that is Open with work owed on our
    side is not. Only the second is a reason to call a dormant programme a violation.
    """
    status = row.split(":", 1)[1].lower() if ":" in row else row.lower()
    owed_by_us = any(w in status for w in ("api evidence", "to add", "awaiting our", "needs our"))
    held_by_them = any(w in status for w in ("pending", "acknowledged", "triaged"))
    return held_by_them and not owed_by_us


def lanes_by_project(repo):
    data = read(os.path.join(repo, "_knowledge", "lanes-registered.json"))
    try:
        parsed = json.loads(data)
    except Exception:
        return {}
    out = {}
    for lane in parsed.get("lanes") or []:
        project = (lane.get("project") or "").strip().lower()
        if not project:
            continue
        live = bool(lane.get("agent")) and not lane.get("not_in_use")
        out.setdefault(project, []).append({"lane": lane.get("lane", ""), "live": live})
    return out


def artefact_path(repo, programme, produced):
    """The declared artefact, as a path in the tree, or None when the declaration names no path."""
    if not produced:
        return None
    m = re.search(r"`([^`]+)`", produced)
    candidate = (m.group(1) if m else produced).strip()
    if "/" not in candidate and "." not in candidate:
        return None
    for base in (repo, os.path.join(repo, "programmes", programme), os.path.join(repo, "_knowledge", "targets", programme)):
        if os.path.exists(os.path.join(base, candidate)):
            return os.path.join(base, candidate)
    return candidate  # named but absent


def live_submissions(repo, programme):
    """Submission rows for this programme that are not closed, read from submissions/LEDGER.md.

    The programme LEDGER.json files carry no submissions count at all - that is what made the dormant pass read zero for
    everything - so the estate's own submissions ledger is the source. A row counts as live unless its status says the
    report is closed, adverse or withdrawn.
    """
    text = read(os.path.join(repo, "submissions", "LEDGER.md"))
    live = []
    for line in text.splitlines():
        if not line.startswith("|") or not line.strip("| ").strip():
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not cells[0].startswith(("L-", "S-")):
            continue
        haystack = " ".join(cells).lower()
        if programme.lower() not in haystack:
            continue
        status = cells[5].lower()
        # Live means the report still has a payer's attention on it: open or pending bounty. A row answered "Not an
        # Issue", "Informative", "Not eligible" or closed is finished, and dormancy may bury nothing that is finished.
        if not any(w in status for w in ("open", "pending")):
            continue
        if any(w in status for w in ("not an issue", "informative", "not eligible", "closed", "withdrawn")):
            continue
        live.append("%s: %s" % (cells[0], cells[5][:60]))
    return live


def last_activity(repo, programme):
    """When anything in this programme last changed, from git. None when git cannot say."""
    import subprocess
    try:
        out = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", "--",
                              os.path.join("programmes", programme),
                              os.path.join("_knowledge", "targets", programme)],
                             capture_output=True, text=True)
        return out.stdout.strip() or None
    except Exception:
        return None


def lanes_opened_after(repo, when):
    """Lanes whose created_at is later than `when`, and the project each belongs to."""
    data = read(os.path.join(repo, "_knowledge", "lanes-registered.json"))
    try:
        parsed = json.loads(data)
    except Exception:
        return []
    out = []
    for lane in parsed.get("lanes") or []:
        created = (lane.get("created_at") or "").strip()
        # No git date for the programme (a tree without history, or a programme folder nobody has committed) is not a
        # reason to stay silent: a lane with a creation date is then reported against "unknown" rather than dropped.
        if created and (when is None or created > when):
            out.append((lane.get("lane", ""), lane.get("project", ""), created))
    return out


def audit(repo):
    lanes = lanes_by_project(repo)
    rows = []
    for programme in programmes(repo):
        stage, produced, text = stage_of(repo, programme)
        if not stage:
            continue
        if re.search(r"closed|not a target|out of scope", text[:600], re.I):
            continue
        path = artefact_path(repo, programme, produced)
        exists = bool(path) and os.path.exists(path if os.path.isabs(path) else os.path.join(repo, path))
        # DORMANT IS A STATE, not neglect. The 15:41 decision parked every programme except one for a month; a check
        # that reads a decision as neglect is the red everyone learns to ignore. A programme declares it in its own
        # STATE.md tier line, so the declaration lives next to the thing it describes.
        tier = ""
        for line in read(os.path.join(repo, "programmes", programme, "STATE.md")).splitlines()[:20]:
            m = re.match(r"^`?tier:\s*([^`\n]+)", line.strip())
            if m:
                tier = m.group(1).strip().lower()
                break
        # dormant, parked, paused and closed are all states a programme can be in without being neglected: each is a
        # declaration someone made. "Paused" and "closed" were in this tree before dormancy existed, so they count too -
        # a check that only knew the newest word would red every programme that used an older one.
        if any(word in tier for word in ("dormant", "parked", "paused", "closed")):
            # Dormant means we stopped working it, not that it stopped being live. On 2026-12-15 the dormant pass read
            # `counts.submissions` out of programmes/<p>/LEDGER.json, a key those files do not have, so every programme
            # counted zero pending while submissions/LEDGER.md carried six Zoho rows with four open. A dormant programme
            # with a live submission row is the one shape dormancy must never bury.
            live_rows = live_submissions(repo, programme)
            if live_rows:
                # Main ruled on 2026-12-16: a dormant programme whose live rows are all waiting on the platform is a
                # true state, not a red. The row is the platform's to answer - Open with the bounty Pending and the
                # report acknowledged - and no lane can move it. The vocabulary was the defect: it had one word for
                # "live submissions" and used it for both "we owe an answer" and "they owe an answer".
                awaiting = all(_awaiting_platform(r) for r in live_rows)
                if awaiting:
                    rows.append((programme, stage, produced, "dormant",
                                 "dormant, %d submission row(s) awaiting the platform: %s"
                                 % (len(live_rows), ", ".join(live_rows[:4]))))
                else:
                    rows.append((programme, stage, produced, "VIOLATION",
                                 "declared dormant while %d submission row(s) are still live in submissions/LEDGER.md: %s"
                                 % (len(live_rows), ", ".join(live_rows[:4]))))
            else:
                rows.append((programme, stage, produced, "dormant", "dormant by decision: %s" % tier))
            continue
        project_lanes = lanes.get(programme.lower(), [])
        live = [l for l in project_lanes if l["live"]]
        # A stage waiting on a decision is not idle: it is blocked, and the block is his to lift. Crying about it
        # would make the check a nag about the one thing it must never nag about.
        blocked = re.search(r"blocked", (produced or "") + " " + " ".join(
            l for l in text.splitlines() if l.startswith("|") and stage in l), re.I)
        if blocked and not (path and exists):
            rows.append((programme, stage, produced, "blocked", "waiting on a decision, not idle"))
        elif path and not exists and not live and blocked:
            rows.append((programme, stage, produced, "blocked", "waiting on a decision, not idle"))
        elif path and not exists and not live:
            opened = lanes_opened_after(repo, last_activity(repo, programme))
            if opened:
                rows.append((programme, stage, produced, "VIOLATION",
                             "the stage declares an artefact that is not in the tree, no live agent carries this "
                             "programme, and a lane was opened after it went idle: %s"
                             % ", ".join("%s (%s, %s)" % o for o in opened[:3])))
            elif not project_lanes:
                # A programme no lane was ever opened for is unmanned, not neglected: nobody dropped it, nobody was
                # given it. Main ruled on 2026-12-16 that an unowned row is a fact to write down rather than a red to
                # report as failure (the same ruling that made AT-68 'unmanned' in _shared/AGENT-TASKS.md), and the
                # violation below stays for the case this check exists for: a lane was opened and then went quiet.
                rows.append((programme, stage, produced, "unmanned",
                             "no lane was ever opened for this programme; the stage declares %s and it is not in the "
                             "tree" % produced))
            else:
                rows.append((programme, stage, produced, "VIOLATION",
                             "the stage declares an artefact that is not in the tree and no live agent carries this programme"))
        elif path and not exists:
            rows.append((programme, stage, produced, "in progress", "artefact not yet written, but a live agent carries it"))
        elif not path:
            rows.append((programme, stage, produced, "unjudged", "the stage declares no artefact path"))
        else:
            rows.append((programme, stage, produced, "ok", "artefact present"))
    # A programme with live submission rows must be visible to this check even when it has no pipeline file: dormancy is
    # the state that would bury it, and "no PIPELINE.md" is not a reason for a live report to disappear from the audit.
    judged = {r[0] for r in rows}
    for programme in sorted({p for p in os.listdir(os.path.join(repo, "programmes"))
                             if os.path.isdir(os.path.join(repo, "programmes", p))} - judged):
        live_rows = live_submissions(repo, programme)
        if not live_rows:
            continue
        tier = ""
        for line in read(os.path.join(repo, "programmes", programme, "STATE.md")).splitlines()[:20]:
            m = re.match(r"^`?tier:\s*([^`\n]+)", line.strip())
            if m:
                tier = m.group(1).strip().lower()
                break
        state = "VIOLATION" if any(w in tier for w in ("dormant", "parked", "paused")) else "live-submissions"
        rows.append((programme, "-", "submissions/LEDGER.md", state,
                     "%d live submission row(s): %s" % (len(live_rows), ", ".join(live_rows[:3]))))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="R8: an unfinished programme with nothing and nobody on it.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true", help="exit 1 on any violation")
    a = ap.parse_args(argv)

    rows = audit(a.repo)
    violations = [r for r in rows if r[3] == "VIOLATION"]
    for programme, stage, produced, state, why in rows:
        print("%-28s %-4s %-11s %s" % (programme, stage, state, why))
    print()
    # The four states, named, because the whole value of this check is that it can tell them apart: a programme
    # that is dormant by decision, in progress with a live lane, blocked on a decision he owns, or open and idle.
    print("R8: %d programme(s) judged, %d violation(s), %d dormant, %d in progress, %d blocked, %d unjudged"
          % (len(rows), len(violations),
             sum(1 for r in rows if r[3] == "dormant"),
             sum(1 for r in rows if r[3] == "in progress"),
             sum(1 for r in rows if r[3] == "blocked"),
             sum(1 for r in rows if r[3] == "unjudged")))
    if violations and a.check:
        for programme, stage, produced, _, why in violations:
            print("::error::R8 %s at %s: %s" % (programme, stage, why))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
