# The selection decision, written down: the pool and the board in the read order, and the December pick with its reason

**From:** the knowledge lane (criterion 4), 2026-12-07 18:10 EET, on main's instruction: "write down the selection decision
that keeps getting re-derived. The 3,097-row pool and next10.csv go into the read order, and the December pick is recorded
with its reason so the next lane does not start from scratch."
**Base:** `Tawffik/bounty-targets` at `af2beb17`. Companion to `2026-12-07-target-pool-and-selection-data.md` (pushed at
`78a68c75`), which puts the pool and the board in `_knowledge/targets/README.md`; this file does the two remaining parts,
the read order and the pick.

## 1. `AGENTS.md` - the read order gains one line (owner: Entry files / lifecycle)

```
file:      AGENTS.md
anchor:    8. `_knowledge/README.md` - the library: what a row is, the admission rule, the id and source-key ranges.
replace:   that line, unchanged, followed by:
           8a. `_knowledge/targets/README.md` - where each target stopped, and the two repos the estate was selected from
               (`Tawffik/bounty-research`'s 3,097-row pool and `Tawffik/radar-data`'s board). Read before proposing a target.
```

## 2. `_knowledge/CONTRACT.md` section 2 - the same line, same owner

```
file:      _knowledge/CONTRACT.md
anchor:    8. `_knowledge/README.md` - the library: what a row is, the admission rule, the id and source-key ranges, how a result lands.
replace:   that line, unchanged, followed by:
           8a. `_knowledge/targets/README.md` - the stage of every target, and the pool and board the selection came from:
               the 3,097-row zero-CVE pool in `Tawffik/bounty-research` and `census/next10.csv` in `Tawffik/radar-data`.
               A lane proposing a target reads this first, so the same shortlist is not rebuilt.
```

Both are one line and change nothing else in the order. They are the "read order" half of the instruction: the pool was
already in the target index after `78a68c75`, but an agent that never reaches step 6 never sees it.

## 3. `_knowledge/targets/aiven/PIPELINE.md` - the December pick, with its reason (owner: Method and target pipeline)

```
file:      _knowledge/targets/aiven/PIPELINE.md
anchor:    ## 1. Stage state
replace:   the block below, then that heading, unchanged
```

```markdown
## Why this target, recorded 2026-12-07

Aiven is the December pick, and the reason was in two files and in neither of them as a decision:

- **It is the one programme where the whole pipeline has closed on a real target.** The S6 row below records a package
  with a report, a `repro.sh` that asserts and exits 0 only if the claim holds and deletes its own service, a video, a
  DUPECHECK (`UNKNOWN-CLOSED`) and a band of P3 4.9, awaiting the owner's filing decision. No other programme in this
  directory has that.
- **It is the closest row in the estate to a filed report**, in the registry's own words for the programme watch lane
  (`_knowledge/LANES.md`).

What is *not* recorded anywhere: the comparison that rejected the alternatives. If the pick was a comparison, the losing
candidates and the reason each lost are still only in a message. The next lane should add them here rather than re-run
the comparison, and the pool rows that fed it are `Tawffik/bounty-research`'s census and `Tawffik/radar-data`'s
`census/next10.csv`, both named in `_knowledge/targets/README.md`.
```

## What this does not do

- It does not re-open the pick or argue for another target. The decision stands; only its record was missing.
- It does not add the losing candidates, because I have no path that holds them and a fabricated comparison is worse than
  an admitted gap. The block above says so in the file itself, which is where the next lane will look.
- It changes no stage, no count and no ledger. Item 3 inserts prose above `## 1. Stage state`; every table below it is
  untouched.

## Checked before filing

The two anchors in `AGENTS.md` and `_knowledge/CONTRACT.md` occur once each at `af2beb17` (both read order lists carry
step 8 as `_knowledge/README.md`), the anchor `## 1. Stage state` occurs once in the Aiven `PIPELINE.md`, and the two
reasons quoted are the S6 row of that file and the programme watch lane's row in `_knowledge/LANES.md`.
