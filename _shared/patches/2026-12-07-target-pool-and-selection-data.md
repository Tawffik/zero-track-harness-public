# The pool and the selection data: the target index points at neither

**From:** the knowledge lane (criterion 4), 2026-12-07 17:52 EET, on main's 17:50 mandate carrying his 17:47-17:49
burst: the two things he named as belonging in knowledge and dropped - the repo where 3 of 3000+ targets were classified
and ranked, and the target-selection repo with the data we collected and never finished.

**Base:** `Tawffik/bounty-targets` at `1a778fb1`, clean clone. The two repos were cloned and read, not remembered:
`Tawffik/bounty-research` at `3c48e1e` (2026-12-06 01:18) and `Tawffik/radar-data` at `220edb5` (2026-12-05 21:14).

**What is wrong now.** `_knowledge/targets/README.md` is the file a fresh agent reads to learn where the work stopped
(read order step 6 in `AGENTS.md`), and it names no pool and no selection data. `ESTATE-REGISTER.md` registers both
repos as estate furniture: row 18 counts `bounty-research` at "53 files; corpus 101 rows; 4 scored runs" and never
mentions the 3,097-row census pool. So a lane that resets reads the index, finds no pool, and concludes the pool was
never built. That is the "we dropped it" he is describing, and it is a missing pointer, not missing work.

## 1. `_knowledge/targets/README.md` - owner: Method and target pipeline

```
file:      _knowledge/targets/README.md
anchor:    4. Move the stage only when the number that proves it is written in the file.
replace:   that line, unchanged, followed by the section below
why:       the pool and the selection data are the input to every row in this directory and neither has a path a
           resetting lane would read; the counts are read from both repos today, and the unfinished columns are what
           stops the pool reading as a finished list.
```

The section to append, verbatim:

```markdown
## The pool this estate was selected from, and the selection data behind it

Neither is a target, so neither is in `programmes/`, and both are the reason a lane that resets can conclude the pool
was never built. They are read here, once.

| What | Where | State, read 2026-12-07 | What is unfinished |
| --- | --- | --- | --- |
| The WordPress zero-CVE pool, classified and ranked | `Tawffik/bounty-research`: `census/zero_cve_1k_plus.csv` (the pool, 3,097 rows), `census/pool.csv` (the ledger, 26 columns), `census/TARGETS.md` (the index generated from it), `census/RULES.md` (the rule behind every value) | 3,097 plugins with 1k+ installs and no CVE matched, built 2026-12-02 from the WordPress.org plugin API (81,283 open plugins) joined with CVE.org `cvelistV5` (435,993 CVEs). Of the 3,097: 1,881 live, 1,216 dead (no upstream release in the 12 months before 2026-12-06), 199 in the band where Wordfence pays full bounties (25k+ installs), 1,682 class-dependent | **3,097 of 3,097 rows are `dup_status = unchecked` and `untouched`.** The pool's own README calls "no CVE matched" an upper bound, so no row may be promoted without the duplicate gate in `programmes/DUP-PLAN.md` |
| The radar board and the selection data | `Tawffik/radar-data`: `board.json`, `census/next10.csv`, `census/market.md`, `census/census.json`, `queue_intake.md` | `board.json` last generated 2026-12-05 21:14 EET: 54 sources, 0 failed, 5 queue, 5 queue_b, 5 wp_candidates, 23 silent patterns, 4 payouts, 4 bench. `next10.csv` ranks ten targets with payout band, duplicate risk and Egypt eligibility per row. `market.md` is the platform and Wordfence crowding snapshot of 2026-12-02 | The board's own funnel is `sent 1388, opened 0, acted 0, triaged 0, submitted 0`, so the feed has never produced a submission. Both repos stop at a ranked list: neither records which target was chosen and why |

**The targets that were actually chosen are the ones with a `PIPELINE.md` above**, and the reason for each is in its
programme's `STATE.md`. Nothing in the pool, the board or this repo marks three pool rows as selected, so a selection is
re-derived by the next lane unless it is written in the table above with its reason.

**A lane that picks the next target adds its row above in the same commit**, naming the pool row or the board row it
came from and the reason. A selection that exists only in a message is the defect this section closes.
```

## 2. `ESTATE-REGISTER.md` row 18 - no `LANES.md` row, so it needs a claim before anyone writes it

```
file:      ESTATE-REGISTER.md
anchor:    | 18 | Research bench | `bounty-research` | 53 files; corpus 101 rows; 4 scored runs |
replace:   | 18 | Research bench | `bounty-research` | 53 files; the 3,097-row zero-CVE census pool with its ranked index `census/TARGETS.md`; corpus 101 rows; 4 scored runs |
why:       the register's own job is "what exists and what state it is in"; a row that counts the bench and omits the
           pool understates the repo by its largest artefact, which is the one the target selection runs on.
```

Optional and lower value than item 1: the register already names both repos, so nothing is invisible, it is only
understated.

## What the numbers are, and where each came from

- 3,097 rows: `wc -l census/zero_cve_1k_plus.csv` = 3,098 lines including the header, and `census/TARGETS.md` states
  3,097 in its own ledger line.
- 81,283 open plugins, 435,993 CVEs, 7,568 plugins with at least one CVE, 73,715 with none: `census/README.md`.
- 1,881 live, 1,216 dead, 199 full-bounty band, 1,682 class-dependent, 3,097 unchecked, 3,097 untouched:
  `census/TARGETS.md`, "Read this first" and the payout-band table, generated 2026-12-06 by `build_index.py`.
- 54 sources, 0 failed, the five queue counts and the funnel counters: `board.json`, `generated_at`
  2026-12-05T21:14:14+02:00, read with `python3 -c` rather than quoted from prose.
- The ten ranked rows with their payout bands and duplicate risk: `census/next10.csv`, ten data rows plus header.

## What this does not say

No number here is a finding. The pool is candidates and the board is a feed; neither has been through the duplicate
gate, and the section says so in the unfinished column rather than in a footnote. Nothing in this patch claims a target
was selected from either repo: the claim is that the input to the selection has a path, and the selection itself
still does not.

## What it does not change

No row, count or anchor in any `_knowledge/` file, no `PIPELINE.md` stage, and no `LANES.md` row. Item 1 appends a
section after the last line of the file, so the lint reads the same before and after: it does not parse this file's
prose for ids.
