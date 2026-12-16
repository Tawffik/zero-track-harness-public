# READ-ORDER-POINTERS-2026-12-12 - the read order, the front door and the current state, checked path by path

**A register, not a start.** `AGENTS.md` is the entry point and the one read order is `_shared/START-HERE.md`; this
page checks that order and does not set one of its own.

**What it is.** `_shared/START-HERE.md` names four documents, in this order: `_shared/OWNER-RULES.md`,
`_shared/OPERATING-RULES.md`, `_shared/DAILY/<today>.md` and `_shared/LANE-BRIEF.md`. This page takes every path each
one names, resolves it against the tree at head, and records what happened. Read 2026-12-12 between 11:05 and 11:10
EET through the GitHub API, plus filename searches for the names that carry no directory.

**The result.** 130 path references across the four documents of the read order, `FINISH-LINES.md` and
`_shared/STATE.md` (36, 11, 9, 14, 53, 7). **3 are dead.** Two are in `_shared/STATE.md`, the file every header in the
estate points at as the current state - an hourly workflow and a verifier set that are not where it says they are - and
one is a cross-repository claim in `FINISH-LINES.md` that does not hold. Everything else resolves, either exactly, by
the convention named in section 5, or as a deliberate historical reference that says so in the same sentence.

**Correction, and it is the point of the page.** The first version of this file called six references dead. Three of
the six, all in `_shared/OPERATING-RULES.md`, are references to attempt files that are gone **on purpose**: each
sentence says the file is not in the tree, gives the date it was checked, and names the file that holds the
measurement instead. A path scan flags them; a reader does not. That document is the estate's model for citing a file
that is gone, and it is written up in section 2 rather than listed as a defect.

## 1. Document one - `_shared/OWNER-RULES.md`

Every one of the 25 paths that carries a directory exists, and the 20 markdown ones all have an index row; the five
script paths are not markdown. The eleven names that carry no directory are per-programme artefacts and resolve under
`programmes/<slug>/`: `scope.json` in 54 programmes, `SCOPE.md` in 8, `ENDPOINTS.md` in 6, `SYSTEM-MAP.md` in 6,
`KNOWLEDGE.md` in 5, `TARGET.md` in 4, `METHOD-LAYER.md`, `INSTALL-data.md` and `INSTALL-monitoring.md` once each.

**Two names resolve to nothing:** `RECON-LOG.md` (no file by that name anywhere in the tree) and `JS-ANALYSIS.md` (no
exact match; the nearest is `programmes/superdrug/05-lanes/cart-checkout-js-analysis.md`). Two candidate fixes, for
whoever owns the rule text: **either** replace the name with a real path that exists today **or** keep the name and
mark it as a template the estate has not started using, in the sentence that names it. Recorded, not changed.

Two names point outside this repository and were not checked here: `HIS-WORDS/bug-bounty-work.md` and
`chat-memory/EVERYTHING_HE_ASKED.md`, both under `Tawffik/agent-reference` (the second was read today, 18,423 bytes).

## 2. Document two - `_shared/OPERATING-RULES.md`

| Path | In the tree | In the index |
| --- | --- | --- |
| `AGENTS.md`, `_shared/OWNER-RULES.md`, `_shared/START-HERE.md`, `_shared/OWNER-WORDS-2026-12-07.md` | yes | yes |
| `programmes/superdrug/POLICY.md` | yes | yes |
| `programmes/iciparisxl/sessions/2026-12-10-row-1-precondition-api-host-and-base-site.md` | yes | yes |
| `programmes/superdrug/attempts/2026-12-10-47-the-cart-delivery-write-is-a-dto-echo-not-a-resolved-object.md` | **no** | **yes - a row for a file that is gone** |
| `programmes/superdrug/attempts/2026-12-10-clinical-handlers.md` | **no** | no |
| `programmes/superdrug/attempts/2026-12-10-d22-dependant-handler-remeasured.md` | **no** | no |
| `land.py` (bare) | `scripts/land.py` | not markdown |
| `scope.json` (bare) | 54 programmes | not markdown |

**Three references in one document point at attempt files that are not there, and all three are correct as written.**
All three were confirmed absent by a direct read and by a filename search. Each is a deliberate record of a file that
moved or of a commit that was not rewritten:

- `2026-12-10-clinical-handlers.md` and `2026-12-10-d22-dependant-handler-remeasured.md` each appear in a paragraph that
  begins "**Why the citation moved.** This rule first named ... which is not in the tree - 404, checked 2026-12-10 - so
  the bracket now names the file that holds the measurement." The live file is named in the same sentence.
- `2026-12-10-47-the-cart-delivery-write-is-a-dto-echo-not-a-resolved-object.md` appears inside "**Correction to
  6381ad5f, kept in the record rather than rewritten**": it quotes that commit's wrong Claims line and gives the
  corrected claim, and says the commit was not amended because a force-push to fix a sentence is a worse trade.

So document two has **zero** dead citations, and it is the pattern the rest of the estate should copy: name the path
that is gone, say when it was checked, and name the file that holds the measurement now. The one loose end is that the
third of them still has a row in `_shared/START-HERE.md`, which is consistent with the file having existed when the
index was generated and not evidence that it exists now.

## 3. Document three - `_shared/DAILY/2026-12-12.md`

Nine paths. Seven resolve exactly and are there: `AGENTS.md`, `_knowledge/RUNS.md`, `_shared/AGENT-TASKS.md`,
`_shared/HEARD.md`, `_shared/START-HERE.md`, `programmes/superdrug/LEDGER.json`, `scripts/zt_cdp.py`. Two are bare
names that resolve by convention and are not defects: `zt_cdp.py` is `scripts/zt_cdp.py`, and `SQLI.md` is
`_knowledge/classes/knowledge/SQLI.md` or `_knowledge/classes/state/SQLI.md`, both present (a filename search returns
seven matches, including the two class files and two playbooks).

Nothing dead in this document. The defect it carries is different and already reported: the document itself has no
row in the index.

## 4. Document four - `_shared/LANE-BRIEF.md`

| Path | In the tree | In the index |
| --- | --- | --- |
| `STATE-NOW.md`, `_shared/DECISIONS.md`, `_shared/OWNER-RULES.md` | yes | yes |
| `_knowledge/targets/superdrug/PIPELINE.md`, `programmes/superdrug/ENDPOINTS.md` | yes | yes |
| `BUG-BOUNTY-PLAN-2026-12-11.md` | yes | **no** |
| `_knowledge/STAGE-KNOWLEDGE.md` | yes | **no** |
| `_shared/TIMELINE.md` | yes | **no** |
| `_shared/TIMELINE-PATH.json` | yes | not markdown |
| `scripts/gate-loop.py`, `scripts/gate-modes.py`, `scripts/timeline-path.py` | yes | not markdown |
| `_knowledge/targets/<slug>/PIPELINE.md`, `programmes/<slug>/STATE.md` | templates | n/a |

**Three markdown documents the lane brief names have no index row**, which is the freeze again rather than a defect in
the brief: `BUG-BOUNTY-PLAN-2026-12-11.md`, `_knowledge/STAGE-KNOWLEDGE.md` and `_shared/TIMELINE.md`. Nothing in this
document is missing from the tree.

## 5. What the four documents together show

1. **The read order is sound.** 130 path references, 3 dead: two in the current state itself and one cross-repository claim
   in the finish lines. A lane that follows the order reaches the rules, the operating rules, the day and the brief.
2. **The index is wrong in both directions.** It is missing 600-odd documents landed since 11 December, and it carries
   at least one row for a file that is gone. So neither "in the index" nor "not in the index" settles whether a file
   exists: only a read does, and that is why this page reads.
3. **Bare names need their convention written down.** `SQLI.md`, `zt_cdp.py`, `land.py` and `scope.json` are not paths;
   they resolve under `_knowledge/classes/`, `scripts/` and `programmes/<slug>/`. A lane that guesses the wrong one
   concludes the file is missing, which is the failure `_shared/START-HERE.md` already records once ("five guessed
   paths and a code search once left a lane convinced the file did not exist").

## 6. The front door - `FINISH-LINES.md`

53 path references across 40 rows. 34 resolve exactly in this repository and have an index row; the rest resolve by
the bare-name convention, or in the repository the row itself names. **One does not hold:**

**The BugBountyCI-old landmine.** Line 53 reads "Landmine, 2026-12-10. `Tawffik/BugBountyCI-old` carries
`results/infodisc/datacamp.com/report_20260705_0117.md` (blob `f77141b`)". The repository exists - private, last
updated 2026-12-08 - and a filename search inside it returns nothing, and a direct read of that path returns 404. So
the file the row calls a landmine is not in the repository the row names. The same paragraph cites
`results/infodisc/oneplus.ch/report_20260705_0207.md` and `results/oneplus.ch/ai_report_20260705_0141.md`; neither was
found either, and both were checked the same way.

This is the one that matters most of the four, because the row is a flip gate: a visibility decision that rested on a
raw request returning a named file. If the file is not where the row says, the gate cannot be re-measured by following
the row.

**Six references that look dead in this repository and are not.** `01-recon/unauth-surface-2026-12-08.md` is
`programmes/hookdeck/01-recon/unauth-surface-2026-12-08.md`; `captures/x78-portswigger-practical-web-cache-poisoning.md`
is `_knowledge/sources/captures/x78-portswigger-practical-web-cache-poisoning.md`;
`.github/workflows/zero-track-hunter.yml` is in `Tawffik/BugBountyCI`; and the three `results/` paths are attributed by
the row itself to `Tawffik/BugBountyCI-old`. Each was read at the resolved path before being written down here, which
is why they are not in the dead list.

## 7. The current state - `_shared/STATE.md`

Seven path references, and this is the file that `MEMORY.md`, `BOOT.md`, `ESTATE.md` and `STATE.md` itself all point at
as the current state. It is stamped `2026-12-12T10:31`.

| Path | In the tree | In the index |
| --- | --- | --- |
| `radar/BOARD.md` | yes | yes |
| `_shared/COLLABORATION-ROUTE.md`, `_shared/HEARD.md`, `_shared/TIMELINE.md` | yes | **no** (markdown, so the freeze) |
| `_shared/PACING.json` | yes | not markdown |
| `.github/workflows/hourly.yml` | **no** | no |
| `ABH-VERIFIERS.json` | **no** | no |

**The two that matter.** `_shared/STATE.md` says the work runs hourly - "run.py every hour (`.github/workflows/hourly.yml`
with a run log)" - and there is no such workflow in `Tawffik/bounty-targets`, nor in the five repositories that could
plausibly carry it (`BugBountyCI`, `zero-track-harness`, `estate-health`, `hunter-runner`, `Agentic-Bug-Hunter`). And it
names `ABH-VERIFIERS.json`, "17 verifiers generated from the pin", which no repository returns: a filename search across
the account finds nothing and the three plausible repositories do not have it at their root.

So the file that states the current state describes a runner and a verifier set that are not in the estate. That is the
same class as his row 40 and row 45 - the record survives, the work does not run - except that this time the record
claims it is running.

**What I can and cannot say about absence.** I read `bounty-targets` and five named repositories. I did not check the
other 83, so the honest sentence is: neither path is in the repository that names it, and not in the five that could
plausibly hold it. A lane with a checkout settles it in one command: `git -C . ls-files | grep -E 'hourly\.yml|ABH-VERIFIERS'`.

## 8. What this page does not cover

- Whether the rules are current against his later words. That is `_shared/HIS-RULINGS.md` and the daily files.
- The 34 open rows of `FINISH-LINES.md`, and whether the files they name exist. That is a separate sweep.
- Anything under the other seventeen repositories, which `_shared/ELSEWHERE.md` maps and does not read.
