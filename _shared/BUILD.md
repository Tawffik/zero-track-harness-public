# Build

What we are building, what is proven, and where each part actually stands. One page. Every section points at the file
that holds the detail instead of repeating it, and section 5 carries only measured numbers with the date beside them.

## 1. The links, and where each one is today

The harness as the harness lane states it: one chain from "a new thing exists" to "a report a triager accepts". A chain
is as strong as its weakest link, so the weak links are named here rather than discovered later.

**The chain as data carries eleven links since 2026-12-09** (`_shared/harness-links.json`, run by
`scripts/harness-run.py`): the six below, plus `join` and `queue` (the intake step), `structure` (the target's own
structure before anything is hunted on it), `scope` (the validated scope object) and `knowledge` (the reading link,
which runs the return edge and the two knowledge gates and writes what it read to `_shared/KNOWLEDGE-SERVE.md`).
The knowledge link is the one that answers "is the library read": before it, no link in this chain opened
`_knowledge/`.

| Link | What it does | State today |
| --- | --- | --- |
| Fetch | pulls new endpoints, subdomains and services from the programmes and the recon sources | **scheduled, since 2026-12-06**. `.github/workflows/fetch.yml` runs daily at 04:10 UTC and commits what it finds: the first run over six roots committed 2,039 subdomains from certificate transparency and 392 endpoints from robots.txt of scope-listed hosts, with `_shared/FETCH-LOG.md` carrying one row per source per run including the zeros. It does not probe hosts that only a certificate named. Caveat from that first run: crt.sh failed on every root and the certspotter fallback carried four of six, so the link is live but one source away from failing quietly. |
| Data | holds what the fetch brings, so every other link reads one place | **end to end**. `.github/workflows/harness.yml` compiles the ledger, the lane brief and the flow pairs on every push, and commits them back. |
| CVE | keeps the CVE and KEV picture the classes depend on | **missing**. No holder, no feed, nothing refreshed. |
| Hunt | works the grid, one cell at a time, with a verdict per cell | **half**. Verdicts reach the ledger when they are in a shape the compiler reads; findings still come back as prose in `findings/` rather than as ledger rows. |
| Report | turns a proven finding into the report and the video | **manual by design**. He files; no agent sends anything on his behalf (rule 1). The proof gate is rule 17. |
| Duplicate guard | stops re-work before it starts | **live as a gate, since 0819476**. `scripts/zt_dupe.py` exits non-zero on DUPLICATE or UNKNOWN-CLOSED, and the workflow runs it over every programme. It held 8 candidates at 02:36 and 1 at 02:45 on 2026-12-06. Verdicts across the estate on 2026-12-06: 2 SELF-RECORDED (the candidate is the finding's own record row - filing, not writing), 1 DUPLICATE (superdrug S04, a declared fold-in of F10), 2 EXCLUDED by a written marker, 2 CLEAR, 1 UNKNOWN-CLOSED (no CANDIDATE.md row). Its false-negative replay is in section 5. |

## 2. The instruments worth keeping

Each one is described, with what it replaces and why, in `_shared/METHOD-ADDITIONS-2026-12-06.md`.

- **The desync pair test** (section A) - one request split into two forms, compared; class-agnostic, cheap, and it turns a guess into an observation.
- **The protocol ruler** (section B) - measure what the front end transforms before claiming what the back end does.
- **Micro-inspiration** (section C) - a small set of concrete shapes to try when the grid says "test this class" and the lane has nothing specific in mind.
- **Rediscovery as calibration** (section D) - re-find a known bug with the current method; if the method cannot, the method has a gap, not the target.
- **The two false-positive filters** (section G) - the checks that stop a desync observation from being reported as a finding it is not.

## 3. The AI and MCP classes

`_shared/AI-SURFACE-CLASSES.md` holds the classes, the probes and what actually pays. They enter the coverage grid as
cells like any other class, not as a separate document: today the compiler's class list is the thirteen in
`scripts/zt_harness.py`, so AI work lands in the cells that already exist (authn, authz, disclosure, injection, supply)
until a class of its own is added to the compiler. A cell with no verdict is an unmeasured cell, whatever the class is
called.

## 4. The rules that gate work

- **The duplicate guard, before any report** (rule 7): a candidate without `DUPECHECK.md` does not get written up. `_shared/templates/DUPECHECK.md` is the shape; `programmes/DUP-PLAN.md` is the cross-programme plan.
- **The proof that replays without us** (rule 17): live browser, real tools on screen, a report a triager who never spoke to us can follow, and the impact stated in the terms a triager accepts or rejects on.
- **The state rules** (rules 00 and 18, and section 1 of `programmes/_INDEX.md`): a target is `dead` only when every cell is terminal and nothing is unfiled; partial coverage is `quiet` and carries the number; an unreadable grid is `unknown`, never zero.
- **The stage gate has no owner** (found 2026-12-16). `_knowledge/targets/<target>/PIPELINE.md` is the file that says which stage a target is in, every lane reads it before it spends anything, and no lane owns it: there is no method lane, no knowledge lane, and no row in `_shared/AGENT-TASKS.md` or `_knowledge/LANES.md` that answers for it. That is why aiven's S3 cell said "not done: no `ENDPOINTS.md`" for four days while `programmes/aiven/ENDPOINTS.md` sat in the tree, last touched by the same commit `6c975ae`: a file every lane reads and no lane keeps, so the cell drifted and the next lane would have rebuilt an inventory that exists. It is the fourth thing tonight whose owner turned out not to exist. Until a lane claims it, the writer is the lane that finds the cell wrong, one programme at a time, and the claim goes in the same commit as the fix.

## 5. Evaluation and results - measured only

Numbers below are regenerated from `_shared/MEASURE.md` (measured at `f8eec59`, 2026-12-06) and
`_shared/FILING-RECORD-2026-12-06.md`. Nothing in this section is a plan and nothing in it is hand-counted.

**Coverage, by programme** (cells with a verdict out of cells known, from the ledger `MEASURE.md` reads):

| Programme | Coverage | Note |
| --- | --- | --- |
| superdrug | 9 of 442 (2.0%) | quiet |
| wordpress-plugins | 12 of 442 (2.7%) | 430 cells untouched |
| vercel | 8 of 247 (3.2%) | quiet |
| gitlab | 2 of 52 (3.8%) | quiet |
| mattermost | 0 of 260 | 5 of 20 assets carry an asset-level verdict the grid cannot hold |
| litellm | 0 of 364 | not started |
| aiven | 0 of 221 | 2 claims open, 1 disputed, blocking the only terminal cell |
| vinted | 0 of 13 | quiet |
| 17 other programmes | not measured | no `scope.md`, so no grid; each row in `MEASURE.md` says why |

A null cell count is not zero: where the grid could not be enumerated the line says `not measured`.

**Claims:** unchanged today. 2 open and 1 disputed, both on `aiven` (C-001 and C-002, the identity-provider
requirement).

**Gate:** GREEN on `main`. Harness run `47634409144` on `28ebdd9` passed every step, including the ones that had
never executed because the credential scan failed before them: regenerate the estate, refuse a stale document
index, commit the regenerated outputs, the duplicate gate, and the filing gate. The five scan hits were false
positives on the scanner's own assignment rule, fixed in `scripts/secret_scan.py` at `20e7841` with no allow-rule.
The figures on this page come from `_shared/MEASURE.md`, whose newest regeneration is `d1990f1`; they were last
lifted at `f8eec59`, so where the two disagree, MEASURE is the newer.

**Proved on a real target:** nothing paid. **22 rows have a send behind them**, which is sends and not filings, and
**1 is accepted**: S-025, a vendor-confirmed reproduction and fix that **paid nothing**, printed with its payout
beside it because accepted and paid are different words. No programme has accepted a report for a bounty, and no
accepted row records a payment. 10 report files exist, 10 passed the estate's own duplicate gate, 6 have a proof
that replays without us, and 6 are ready to file. Total if every ready report is accepted: $1,200, taking the lower
band wherever a report argues with its own `STATE.md`.

### Duplicate guard: false-negative replay, 2026-12-06

Five candidates, seven mechanical rewordings each, 35 variants, run against the record with candidate rows
removed. A variant only has a true answer of "duplicate" where the record holds that finding somewhere else, and
three of the five do.

| Measure | Result |
| --- | --- |
| Variants with a true answer of duplicate | 21 (3 findings x 7 transformations) |
| Blocked | 21 of 21 |
| Blocked by the correct row | 21 of 21 |
| Misses | 0 |
| Variants of findings with no prior record | 14, all CLEAR, which is correct |

**This is a count, not a rate.** Twenty-one variants of three findings is not a sample, and a percentage over it
would read as the guard's recall when it is three cases.

The first version of this test scored 35 of 35 and was worthless: it searched a record that still contained the
candidate each variant came from. That number is why `submissions/_SUBMITTED.md` was repaired the same night -
five rows whose `what` cell held a title rather than a finding, which left the guard's submissions history empty
in the column it matches on. Fifteen rows now carry asset, class, mechanism and evidence, and three that the
estate cannot support are marked MISSING-TEXT rather than reconstructed from their titles.

The replay found two defects in the guard itself, both fixed and both re-measured:

- **Precision on a host holding several findings.** Two shared tokens on the same site was enough, so a
  loyalty-search variant matched the configuration-disclosure row on `returns`, `same` and `sap`. Tokens carried
  by more than 40 percent of a host's rows, and by at least three of them, are now discounted. Wrong rows named
  per catch fell from 1.4 to 1.0.
- **A candidate that is its own record row.** With a submission row pointing into the candidate's own folder, the
  guard called it DUPLICATE and blocked the lane that owns it. New verdict `SELF-RECORDED`, keyed on the row's
  file path, so it cannot be cleared by anything a lane writes about itself.

Caveat kept with the number: the record cells and the candidate rows were written from the same reports, which
inflates the overlap. Cutting every record cell to its first twelve words still catches 21 of 21, and the shared
vocabulary is domain nouns rather than phrasing, but that is not the same as two lanes writing independently.
