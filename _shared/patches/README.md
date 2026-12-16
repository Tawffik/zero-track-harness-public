# _shared/patches - the record of patches that have landed

**Nothing in this directory is waiting to be applied.** Every patch here has been applied and committed; the directory is
the record of what was handed over and where it went, not a queue of work in flight. It reads as work in flight to anyone
browsing, which is why this file exists and why the table below is the first thing in it.

**What the table proves, and what it does not.** Each line names the file the patch points at and the last commit that
touched that file. Every target here was committed at or after the patch's own commit, which is consistent with landing
and does not by itself prove that every word of the patch was applied. Two patches say in their own titles that they were
applied (`gaps-k37-references-applied`, `note3-two-cve-entries-applied`), and the rest are established by their target
moving. Where a lane needs certainty, the target file is one open away and the patch is beside it.

**Why the landed ones were not moved into a `landed/` subdirectory.** Their paths are cited from outside this directory -
`programmes/aswatson/LANES.md` cites the k-entries patch, `programmes/superdrug/SYSTEM-MAP.md` row G29 cites the lane-03
point-share patch - so a move would break a citation to make a listing read better. This file is the cheaper fix.

**Adding a patch.** A lane that cannot push writes the patch here, names the target file and the command that applies it,
and hands it to the push lane. It stays in this table after it lands, with the commit that carried it.

| Patch | Points at | Patch committed | Target last committed |
| --- | --- | --- | --- |
| `2026-12-07-chains-cb-ca-cc-results.md` | `programmes/aswatson/lanes/06-chains.md` | 61ced6f5 2026-12-07 | 935ceeef 2026-12-07 |
| `2026-12-07-gaps-k37-counts.md` | `_knowledge/GAPS.md` | 9ed087f7 2026-12-07 | 4e1633e4 2026-12-07 |
| `2026-12-07-gaps-k37-references-applied.md` | `_knowledge/LANES.md` | 7b06f324 2026-12-07 | 1e4e197c 2026-12-07 |
| `2026-12-07-harness-gate-row.md` | `_knowledge/LANES.md` | d9915717 2026-12-07 | 1e4e197c 2026-12-07 |
| `2026-12-07-k-entries-as-named-measurements.md` | `_knowledge/targets/superdrug/MEASUREMENTS.md` | af2beb17 2026-12-07 | 482b09c3 2026-12-07 |
| `2026-12-07-knowledge-lane-landed-on-owners-behalf.md` | `_knowledge/targets/README.md` | 38e44137 2026-12-07 | 38e44137 2026-12-07 |
| `2026-12-07-knowledge-sync-check.md` | `scripts/knowledge-sync-check.py` | a7d61e39 2026-12-07 | 98e1f72f 2026-12-07 |
| `2026-12-07-lane03-point-share-disabled.md` | `programmes/aswatson/03-evidence/business-logic-money-2026-12-07.md` | 83d1d2ff 2026-12-07 | eb592056 2026-12-07 |
| `2026-12-07-note1-idea-key-merge-review.md` | `_knowledge/GAPS.md` | 54d10ad0 2026-12-07 | 4e1633e4 2026-12-07 |
| `2026-12-07-note3-two-cve-entries-applied.md` | `_shared/patches/2026-12-07-note3-two-cve-entries.md` | 9f9eb0bb 2026-12-07 | 7dca36a0 2026-12-07 |
| `2026-12-07-note3-two-cve-entries.md` | `_knowledge/GAPS.md` | 7dca36a0 2026-12-07 | 4e1633e4 2026-12-07 |
| `2026-12-07-one-target-until-it-ends.md` | `_knowledge/METHOD.md` | 6855bd2c 2026-12-07 | 39a811fd 2026-12-07 |
| `2026-12-07-selection-record-and-read-order.md` | `_knowledge/targets/README.md` | a5b73da9 2026-12-07 | 38e44137 2026-12-07 |
| `2026-12-07-sha-cite-repository.md` | `scripts/sha-cite.py` | 69de2eb3 2026-12-07 | 6aa77086 2026-12-07 |
| `2026-12-07-stage-true-and-endings.md` | `_knowledge/METHOD.md` | 39a811fd 2026-12-07 | 39a811fd 2026-12-07 |
| `2026-12-07-state-now-gate.md` | `scripts/state-now-gate.py` | b0c63a66 2026-12-07 | 6ee77e05 2026-12-07 |
| `2026-12-07-target-lock-registry-row.md` | `_knowledge/LANES.md` | d28097f6 2026-12-07 | 1e4e197c 2026-12-07 |
| `2026-12-07-target-pool-and-selection-data.md` | `_knowledge/targets/README.md` | 78a68c75 2026-12-07 | 38e44137 2026-12-07 |
| `2026-12-07-undated-captures.md` | no tracked target named | 2b2304f4 2026-12-07 | - |
| `2026-12-07-zt-gate-state-less-lane-folder.md` | `scripts/zt_gate.py` | 6797c643 2026-12-07 | e63eed75 2026-12-07 |
| `2026-12-07-zt-prove-two-phase-arm.md` | `scripts/zt_prove.py` | 3e8ec01c 2026-12-07 | bf02f989 2026-12-07 |
