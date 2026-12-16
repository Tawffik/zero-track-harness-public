# Five mechanical edits landed on their owners' behalf

**From:** the knowledge lane (criterion 4), 2026-12-07 18:26 EET.
**On whose instruction:** main's method change at 18:2x, relaying his own instruction that today finishes today and that
handing work to another lane is how it dies: "where a hunk is mechanical - a count, a reference, a row in a table you can
anchor - apply it yourself and commit under your own name". Same shape as `2026-12-07-gaps-k37-references-applied.md`,
where the lifecycle lane landed five references on the owners' behalf.
**Base:** `Tawffik/bounty-targets` at `54d10ad0`.

| # | File | Owner whose file it is | What landed | Mechanical because |
| --- | --- | --- | --- | --- |
| 1 | `_knowledge/targets/README.md` | Method and target pipeline | the section naming `Tawffik/bounty-research`'s 3,097-row pool and `Tawffik/radar-data`'s board, with the counts read from both repos today and an unfinished column | it is a pointer and a set of counts, both read from the sources rather than judged |
| 2 | `_knowledge/targets/aiven/PIPELINE.md` | Method and target pipeline | "Why this target, recorded 2026-12-07": the two reasons the repo already holds, and the statement that the rejected comparison is recorded nowhere | both reasons are quoted from this repo (the S6 row and the registry's line about the closest row to a filed report) |
| 3 | `AGENTS.md` | Entry files / lifecycle | read-order step 8a pointing at `_knowledge/targets/README.md` | one reference line in a list |
| 4 | `_knowledge/CONTRACT.md` | Entry files / lifecycle | the same step 8a in section 2 | one reference line in a list |
| 5 | `ESTATE-REGISTER.md` | no owner at HEAD | row 18 now counts the 3,097-row census pool and its ranked index | a cell correction, with the count read from the repo |

## What was not applied, and why

- **`_knowledge/scenarios/CVES.md` and `_knowledge/sources/SOURCES.md`** (Note 3's two entries, three source rows, the
  count and the total): already routed by main to the lifecycle lane before this commit, so applying them here would be a
  second writer on the same file in the same hour. The patch with the five hunks is
  `2026-12-07-note3-two-cve-entries.md`; the three captures are already in the tree.
- **`_knowledge/scenarios/README.md` and `SCENARIOS.md`** (Note 1's merge review and the page rule): admitting a scenario
  entry and retagging a key are the corpus lane's judgement, not a count or a reference. The review is filed as
  `2026-12-07-note1-idea-key-merge-review.md`.
- **`_knowledge/targets/superdrug/MEASUREMENTS.md`**: routed by main to the target-lock lane, and it needs that lane's
  claim because the file has no owner until it does.

## Gate at the commit

`scripts/knowledge-lint.py --repo . --report` at this commit: rows with no anchor 0, L1 through L9 all 0, total failures
0, and the one non-zero number is the standing debt line ("1 rows in 2 captures carry a commit date and no fetch time").
The mirror needs a sync run for `_knowledge/targets/README.md` and `_knowledge/targets/aiven/PIPELINE.md`; the sync run
and its `.sync-state.json` are the lifecycle lane's write, and this commit deliberately does not touch the mirror.

## Second batch, 2026-12-07 17:55: the four main approved

1. `_knowledge/scenarios/README.md` - the page rule now reads: a page at three entries, or when a lane's measurement cites the key; otherwise the key is the tag that finds the mechanism. Applied from `2026-12-07-note1-idea-key-merge-review.md`. The corpus lane's rule, changed on its behalf because the review it asked for is the evidence for the change.
2. `_knowledge/scenarios/SCENARIOS.md` - INJ-02's `idea:` tag folded from `array-parameter-splits-the-payload` into `request-value-reaches-a-query`. Same class, same mechanism, the array is the delivery.
3. `_knowledge/targets/superdrug/MEASUREMENTS.md` - created from `2026-12-07-k-entries-as-named-measurements.md`, and the claim recorded in `_knowledge/LANES.md` as a new row for `agent-01M98K547P73KZZ64SJE6K1QD3`, marked as claimed on that lane's behalf. The alternative was a patch with no owner, which is what this file exists to stop.
4. `_knowledge/GAPS.md` - Note 3 struck and replaced with its close record; Note 1 struck and replaced with its close record plus the one merge still open.

Each of these is a count, a reference or a table row anchored to a unique string, checked with `grep -c` before writing. The judgement inside them (which merge, which rule wording) is written down in the two patch files they came from, so a lane that disagrees can revert one commit and keep the rest.
