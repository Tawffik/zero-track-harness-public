#!/usr/bin/env python3
"""
ZT closure gate, phase two, first build.

Compiles every programme folder in the repo and refuses a false closure: a target
the index calls dead or delivered while its ledger still has cells nobody has
touched. This is the check that would have caught vercel on the night it closed.

**What makes an asset row.** A verdict table contributes asset rows only when its header cell is one of
`Asset`, `Assets`, `Host`, `Hosts`, `Hostname`, `Domain`, `Domains`, `URL`, `URLs`, `Endpoint`, `Endpoints`,
`Target`, `Targets`, `Subdomain` or `Subdomains` - case-insensitive, one trailing qualifier in parentheses
allowed. A table headed `Area`, `Item`, `Candidate`, `Surface` or anything else contributes its verdicts and no
asset, because those columns name what was looked at, not what we may test. If you are adding a findings table
and you want its rows counted as assets, head the column `Asset` or `Host`. A table with no header row
contributes none. A malformed row inside an accepted table still fails.


A programme's `LEDGER.json`, `EXHAUSTION.md`, `LANE-BRIEF.md` and `FLOW-PAIRS.md` are
generated from its `STATE.md`, and the stamp is the input's sha256, not a judgement. So a
STATE.md edit that adds a decision row and moves no verdict still makes all four stale and
turns this gate red on the next run: regenerate with `--write` and commit the result in the
same change. That is the whole fix and it relaxes nothing - the only content that changes
is the stamp.

Usage:
  python3 zt_gate.py --repo /path/to/bounty-targets            # check only
  python3 zt_gate.py --repo /path/to/bounty-targets --write    # also write the three outputs

Exit codes: 0 clean, 1 a false closure or a broken programme folder, 2 usage error.
"""

from __future__ import annotations

import argparse
import tempfile
import re
import hashlib
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_harness as H                                          # noqa: E402
import zt_dupe as D                                             # noqa: E402


def self_sha():
    here = os.path.abspath(__file__)
    return hashlib.sha256(open(here, "rb").read()).hexdigest()[:16]


def programmes(repo: str):
    root = os.path.join(repo, "programmes")
    if not os.path.isdir(root):
        print(f"::error::no programmes/ under {repo}: this checkout is not the estate", file=sys.stderr)
        sys.exit(3)
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if os.path.isdir(d) and os.path.isfile(os.path.join(d, "STATE.md")):
            yield name, d


def state_less_lane_folders(repo: str):
    """Programme folders that hold lane charters and no STATE.md, so no brief is ever generated for them.

    Everything a lane reads - LANE-BRIEF.md, the ledger, the exhaustion table - is generated from STATE.md, so a
    folder with `lanes/` and no STATE.md is a lane with no brief. On 2026-12-07 `programmes/aswatson/` held six
    charters and no STATE.md: the rule that an attempt names its map row and its primitive never reached that
    directory, twelve probes ran with no primitive named, and the register could not see any of them. This
    condition makes the absence something the gate says out loud instead of something a reviewer reconstructs
    from the commit log afterwards.
    """
    root = os.path.join(repo, "programmes")
    out = []
    if not os.path.isdir(root):
        return out
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if os.path.isdir(os.path.join(d, "lanes")) and not os.path.isfile(os.path.join(d, "STATE.md")):
            out.append(name)
    return out


DERIVED = ("LEDGER.json", "EXHAUSTION.md", "LANE-BRIEF.md", "FLOW-PAIRS.md")


def moved_inputs(ledger, root):
    """The recorded inputs whose content no longer matches the hash the ledger was compiled with.

    "It is stale" leaves a lane to guess whether its edit or somebody else's did it. The ledger already carries a
    sha256 per input, so the gate can name the file that moved and say so when none did - which is the other defect,
    a generated file edited by hand.
    """
    out = []
    for item in ledger.get("inputs") or []:
        path, want = item.get("path"), item.get("sha256")
        if not path:
            continue
        full = os.path.join(root, path)
        if not os.path.isfile(full):
            out.append(f"{path} is gone")
            continue
        have = hashlib.sha256(open(full, "rb").read()).hexdigest()
        if want and have != want:
            out.append(f"{path} moved, sha256 {str(want)[:8]} -> {have[:8]}")
    return out


def compare_derived(ledger, folder, root):
    """The derived files that are not what the generator produces from the current inputs.

    The stamp is a content hash of the inputs, so a programme whose inputs have not changed regenerates
    byte for byte. A difference therefore means one of two things, and both are defects: the inputs moved
    and nobody regenerated, or somebody edited a generated file by hand. The gate repairs neither; it
    names the file and the command that regenerates it.
    """
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        # The ledger being compared carries forward every top-level block this compiler does not generate
        # (`write_ledger` reads the file it replaces). Rendering into an empty directory therefore loses those
        # blocks and reports the file as hand-edited when it is exactly what the generator produces. Seed the
        # comparison with the file on disk, so a carried block is compared like for like and a compiled block
        # that was edited by hand still differs.
        have_ledger = os.path.join(folder, "LEDGER.json")
        if os.path.isfile(have_ledger):
            with open(have_ledger, encoding="utf-8") as f:
                seed = f.read()
            with open(os.path.join(tmp, "LEDGER.json"), "w", encoding="utf-8") as f:
                f.write(seed)
        try:
            H.write_ledger(ledger, tmp)
            H.write_exhaustion(ledger, tmp)
            H.write_brief(ledger, tmp, root)
            H.write_flow_pairs(ledger, tmp)
        except H.StaleRegeneration as e:
            return [f"the generator refused to restate itself: {e}"]
        for name in DERIVED:
            have = os.path.join(folder, name)
            want = os.path.join(tmp, name)
            if not os.path.isfile(want):
                continue
            if not os.path.isfile(have):
                out.append(f"{name} is missing")
            elif open(have, encoding="utf-8").read() != open(want, encoding="utf-8").read():
                out.append(f"{name} is stale: it is not what the generator produces from the current inputs")
    return out


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_gate")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--write", action="store_true", help="write LEDGER.json, LANE-BRIEF.md, EXHAUSTION.md")
    a = ap.parse_args(argv)
    print(f"zt-gate/1 sha256:{self_sha()}  repo:{os.path.abspath(a.repo)}")
    found = 0

    rows, failures, warnings, flow_missing, disputes, dupe_blocks, history_blocks = [], [], [], [], [], [], []
    brief_blocks = []
    scope_blocks = []
    for slug in state_less_lane_folders(a.repo):
        brief_blocks.append(
            f"{slug}: programmes/{slug}/lanes/ exists and programmes/{slug}/STATE.md does not. LANE-BRIEF.md is "
            f"generated from STATE.md, so the lane working here has no brief, no map-row requirement and no "
            f"primitive requirement, and its attempts do not appear in this register at all.")
    # A generated file with no input: LANE-BRIEF.md is written from STATE.md, so a brief in a folder that has no
    # STATE.md is one no generator will ever update, and a lane reading it is reading the day it was last compiled.
    # Two such folders existed on 2026-12-08 (intigriti, mcp) and their briefs were still naming files as if they
    # were here.
    pdir = os.path.join(a.repo, "programmes")
    if os.path.isdir(pdir):
        for slug in sorted(os.listdir(pdir)):
            d = os.path.join(pdir, slug)
            if (os.path.isdir(d) and os.path.isfile(os.path.join(d, "LANE-BRIEF.md"))
                    and not os.path.isfile(os.path.join(d, "STATE.md"))):
                warnings.append(f"{slug}: LANE-BRIEF.md exists and there is no STATE.md, so this brief has no input "
                                f"and no generator will update it - delete it or write the STATE.md")

    for slug, folder in programmes(a.repo):
        found += 1
        try:
            ledger, _ = H.build(a.repo, slug)
        except H.StructError as e:
            failures.append(f"{slug}: STRUCTURE {e.path}:{e.line}: {e.message}")
            continue
        cov = ledger["coverage"]
        con = ledger["contradiction"]
        idx = ledger["index"]
        if a.write:
            try:
                H.write_ledger(ledger, folder)
                H.write_exhaustion(ledger, folder)
                H.write_brief(ledger, folder, a.repo)
                H.write_flow_pairs(ledger, folder)
            except H.StaleRegeneration as e:
                # A compile stamped older than the file on disk is a generator defect, not an update.
                # Refuse the write, keep the file, and fail the gate so somebody reads it.
                failures.append(f"{slug}: REFUSED {e}")
                continue
        else:
            moved = moved_inputs(ledger, a.repo)
            why = ("; ".join(moved) if moved else
                   "no recorded input moved, so a generated file was edited by hand")
            for stale in compare_derived(ledger, folder, a.repo):
                failures.append(f"{slug}: {stale} ({why}) - run `python3 scripts/zt_gate.py --repo . --write` and "
                                f"commit the result")
        rows.append((slug, idx["state"] if idx else "(no index row)", cov["terminal"], cov["cells"],
                     cov["percent_terminal"], ledger["exhaustion"]["verdict"]))
        if con:
            failures.append(f"{slug}: {con['statement']}")
        if cov["cells"] is None and idx and re.search(r"\b(dead|closed|delivered)\b", idx["state"], re.I):
            failures.append(f"{slug}: the index calls it `{idx['state']}` and the ledger cannot state coverage at "
                            f"all ({ledger['exhaustion']['reason']})")
        if not idx:
            warnings.append(f"{slug}: no row in programmes/_INDEX.md")
        elif idx["state"].strip().lower() == "live" and cov["cells"] is None:
            # A live programme whose coverage reads "unknown" three times is indistinguishable from one the
            # gate could not measure at all. Name the reason in the ledger's own words, so the cell cannot be
            # read as a clean zero or as a silent failure.
            warnings.append(f"{slug}: index says live, and the ledger cannot state coverage - "
                            f"{ledger['exhaustion']['reason']}")
        elif idx["state"].strip().lower() == "parked" and cov["percent_terminal"] is None:
            warnings.append(f"{slug}: parked with unknown coverage - the grid could not be read, so the row's "
                            f"reason has to say what is missing")
        elif (idx["state"].strip().lower() == "parked" and cov["percent_terminal"] < 100.0
              and "not started" not in (idx.get("blocked_on") or "").lower()):
            warnings.append(f"{slug}: parked at {cov['percent_terminal']}% coverage - parked is a priority call, "
                            f"not a closure; the row's reason must say so")
        for b in ledger.get("claims_blocking") or []:
            failures.append(f"{slug}: `{b['cell']}` is marked `{b['cell_status']}` while claim {b['claim']} is "
                            f"open - \"{b['text']}\" ({b['source']}). The falsifier is: {b['falsifier']}. "
                            f"Run it, or take the verdict off the cell.")
        for d in ledger.get("disputes") or []:
            disputes.append(f"{slug}: {d['cell']} - {d['why']}")
        if not ledger.get("flows"):
            flow_missing.append(slug)
        if not any(os.path.isfile(os.path.join(folder, n)) for n in ("scope.md", "SCOPE.md")):
            warnings.append(f"{slug}: no scope.md")
        for f in ledger.get("freshness") or []:
            # Computed here, on the day the gate runs, because a derived file that carried the age would change
            # every midnight and read as stale against its own generator.
            read_at = f.get("read_at")
            if read_at:
                try:
                    age = (datetime.now(timezone.utc).date() - datetime.strptime(read_at, "%Y-%m-%d").date()).days
                except ValueError:
                    age = None
                if age is not None and age > int(f.get("max_age_days") or 0):
                    warnings.append(f"{slug}: {f['what']} is stale (read {read_at}, {age}d ago, "
                                    f"limit {f['max_age_days']}d)")
            elif f.get("why"):
                warnings.append(f"{slug}: {f['what']} is stale ({f['why']})")
        for c in ledger["candidates_on_disk"]:
            if not c["dupecheck"]:
                warnings.append(f"{slug}: candidate `{c['name']}` has no DUPECHECK.md")
        for r in D.check(a.repo, slug):
            if r["blocked"] and r.get("kind") == "no_history":
                history_blocks.append(f"{slug}: candidate `{r['candidate']}` - {r['why']}")
            elif r["blocked"]:
                dupe_blocks.append(f"{slug}: candidate `{r['candidate']}` is {r['verdict']} - {r['why']}"
                                + (f" [{r['match']}]" if r["match"] else "")
                                + ". It cannot become a report until this clears.")

    if found == 0:
        print(f"::error::found no programme folders with a STATE.md under {a.repo}/programmes: "
              f"the checkout is wrong, not the estate", file=sys.stderr)
        return 3

    # A LEDGER cell or a proof naming a host the programme's own scope page never authorised is a claim about an
    # asset we have no standing on. The check exists in scripts/zt_scope.py --check and nothing called it, which is
    # the same defect the corpus rig had. It runs only where a scope object was written: five of the thirteen scope
    # pages refuse because they never name the platform page whose rules bind us, and a refusal is already recorded.
    if os.path.isdir(pdir):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
        try:
            import zt_scope
        except Exception:
            zt_scope = None
        if zt_scope is not None:
            for slug in sorted(os.listdir(pdir)):
                ledger = os.path.join(pdir, slug, "LEDGER.json")
                scope = os.path.join(pdir, slug, "scope.json")
                if not (os.path.isfile(ledger) and os.path.isfile(scope)):
                    continue
                try:
                    rc = zt_scope.one(a.repo, slug, check=ledger, write=False)
                except Exception as error:
                    scope_blocks.append(f"{slug}: the scope check could not run ({type(error).__name__})")
                    continue
                if rc == 4:
                    scope_blocks.append(f"{slug}: LEDGER.json names a host the scope page does not authorise")

    # A build that stops part-way reports on the programmes it reached and says nothing about the ones it did not,
    # and its summary line looks exactly like a complete one. The count of rows built against the count of
    # programmes found is the only thing that tells the two apart, so it is checked before any figure is printed.
    if len(rows) != found:
        print(f"::error::partial build: {len(rows)} of {found} programme(s) built - the figures below describe part "
              f"of the estate, not the estate", file=sys.stderr)
        missing = sorted({d for d in os.listdir(pdir) if os.path.isfile(os.path.join(pdir, d, "STATE.md"))}
                         - {r[0] for r in rows}) if os.path.isdir(pdir) else []
        if missing:
            print(f"::error::not built: {', '.join(missing)}", file=sys.stderr)
        return 3

    w = max([len(r[0]) for r in rows] + [10])
    print(f"{'programme'.ljust(w)}  {'index state':<14} {'cells':>6} {'verdict':>8}  coverage")
    print("-" * (w + 48))
    for slug, state, term, cells, pct, verdict in rows:
        frac = "  unknown" if cells is None else f"{term:>3}/{cells:<3}"
        pcts = "unknown" if pct is None else f"{pct}%"
        print(f"{slug.ljust(w)}  {state:<14} {frac:>9} {verdict:>8}  {pcts}")
    print()

    if flow_missing:
        warnings.append(f"flow inventory: {len(flow_missing)} of {found} programme(s) have no FLOWS.md "
                        f"({', '.join(flow_missing)}): the flow-pair axis is empty for them, which is not the "
                        f"same as having been walked")

    if warnings:
        print("WARNINGS")
        for x in warnings:
            print("  -", x)
        print()

    if disputes:
        print("DISPUTES - two open claims disagree about the same cell")
        for x in disputes:
            print("  -", x)
        print()

    if history_blocks:
        print("BLOCKED ON MISSING FILING HISTORY - not a collision")
        for x in history_blocks:
            print("  -", x)
        print("  These clear when submissions/_SUBMITTED.md exists or a person records an override.")
        print()

    if dupe_blocks:
        print("DUPLICATE GUARD - a candidate cannot become a report in this state")
        for x in dupe_blocks:
            print("  -", x)
        print()

    if brief_blocks:
        print("REFUSED - a programme folder that holds lane charters and no STATE.md")
        for x in brief_blocks:
            print("  -", x)
        print()
        print("  A lane with no brief is the shape that produced twelve unnamed probes on 2026-12-07. The")
        print("  lifecycle lane owns the content of that file, including the coverage the lanes measured.")
        # Last line on purpose: the loop records a gate's last line as its summary, so the missing path has to
        # be the thing a reader of GATE-STATE.md sees, not the prose above it.
        print("  Missing: " + ", ".join(f"programmes/{s}/STATE.md" for s in state_less_lane_folders(a.repo)))
        print()

    if scope_blocks:
        print("OUT OF SCOPE - a ledger names a host the programme's scope page does not authorise")
        for x in scope_blocks:
            print("  -", x)
        print()

    if failures:
        print("FALSE CLOSURE - the index closes a target the ledger has not covered")
        for x in failures:
            print("  -", x)
        print()
        print("Fix one of two things: open the empty cells, or mark them terminal with a reason in STATE.md.")

    if failures or brief_blocks or scope_blocks:
        return 1

    if dupe_blocks or history_blocks:
        print("BLOCKED - the duplicate guard is holding at least one candidate. Clear it or record a person's override.")
        return 1
    print("CLEAN - no programme is closed ahead of its coverage, and no candidate is unguarded.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
