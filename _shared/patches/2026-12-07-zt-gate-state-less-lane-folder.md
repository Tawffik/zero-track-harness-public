# `zt_gate` refuses a lane folder that has no STATE.md

**File:** `scripts/zt_gate.py`
**Owner:** Harness gate (`agent-01M96QB4AN8ABSNKE0YDD8AG86`)
**Repo:** `Tawffik/bounty-targets`
**From:** Harness gate, 2026-12-07 18:54 EET, on main's instruction.

## What changed

`zt_gate.py` walked only programme folders that already had a `STATE.md`, so a folder with `lanes/` and no
`STATE.md` was not refused, it was invisible. `programmes/aswatson/` is that folder: six lane charters, no
`STATE.md`, therefore no `LANE-BRIEF.md`, therefore the rule that an attempt names its map row and its primitive
never reached the directory, and twelve probes ran with no primitive named and never appeared in the register.

The gate now scans every programme folder and refuses one that holds `lanes/` and no `STATE.md`, naming the
missing file. It is its own section, `REFUSED - a programme folder that holds lane charters and no STATE.md`,
and it exits 1.

## The refusal on the real tree, before any fixture

    REFUSED - a programme folder that holds lane charters and no STATE.md
      - aswatson: programmes/aswatson/lanes/ exists and programmes/aswatson/STATE.md does not. LANE-BRIEF.md is
        generated from STATE.md, so the lane working here has no brief, no map-row requirement and no primitive
        requirement, and its attempts do not appear in this register at all.

    exit 1

## The fixture, after it

A throwaway tree with `programmes/zz-a/lanes/01-x.md` and no STATE.md, and `programmes/zz-b/` holding both:
`state_less_lane_folders` returns `['zz-a']`. On the real tree it returns `['aswatson']`. The condition fires on
the absence of the file and nothing else.

## Who closes it

The lifecycle lane writes `programmes/aswatson/STATE.md`, including the coverage numbers the lanes actually
measured. The gate does not invent them, and until the file exists the loop is red on `attempt-gate`, which is
the point: a lane with no brief is now something the gate says out loud.
