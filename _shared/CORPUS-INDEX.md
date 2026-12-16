# CORPUS-INDEX.md - every artefact a session reads, with its path and one line

**Written 2026-12-12 01:00 EET, at `b83fa8a`.** One index, so a lane can be pointed at a path and read it instead of
being asked what it remembers. Counts below are from the checkout, not from memory: 52 programmes, 41 with a
`scope.json`, 14 with a `_knowledge/targets/<slug>/PIPELINE.md`, 14 with both; 179 scripts; 385 markdown files under
`_knowledge/`; 114 under `playbooks/`; 186 attempt files under `programmes/*/attempts/`.

**How a session uses it.** One slice per session. The slice is the row(s) below plus the files they name, quoted into the
message body, one decision per item, and the sentence the lane relied on quoted back. A lane that has not been handed the
text is not asked about it.

## 1. The plan, the state and his record

| Artefact | Path | One line |
| --- | --- | --- |
| The one plan | `PLAN.md` | the workstreams with status, evidence, next action and owner, plus the resume block a cold lane reads first |
| The state now | `STATE-NOW.md` | what is live today, in the four lines the estate keeps |
| The method and the plan | `METHOD-AND-PLAN.md` | how we meant to work, what went wrong with numbers, the corrected method, and two targets for 12-18 December |
| The bounty plan | `BUG-BOUNTY-PLAN-2026-12-11.md` | the reconciled plan: one vision, risks decided, first seven days |
| The estate register | `ESTATE-REGISTER.md` | every repo and asset the estate knows, and whether a lane touches it |
| The estate map | `ESTATE.md` | the estate's own description of its parts |
| Memory | `MEMORY.md` | the compressed record of what he said and what was decided |
| His rules | `_shared/OWNER-RULES.md` | 1,093 lines: every rule of his, numbered, with the quote behind it |
| His directives | `_shared/OWNER-DIRECTIVES.md` | the same instructions distilled to one line each, DM-01..DM-64 and D-01..D-20 |
| His words | `Tawffik/owner-words` (`HIS-WORDS-3D.md`, `VOICE-TRANSCRIPTS-2026-12-11.md`) | the private append-only record, in his Arabic, with times |
| The working standard | `WORKING-STANDARD.md` | how a report and a claim are judged |
| Asked vs done | `ASKED-VS-DONE-2026-12-09.md` | what he asked for against what the record shows was done |
| Commitments | `COMMITMENTS-2026-12-07-08.md` | the commitments of those two days and what proves each |
| Finish lines | `FINISH-LINES.md` | what "finished" means per workstream, with the blocked rows named |
| The cold reader's entry | `AGENTS.md`, `BOOT.md`, `README.md`, `RESUME.md` | the read order, the boot, the front page, the resume block |

## 2. The method we hunt with, and the method we should hunt with

| Artefact | Path | One line |
| --- | --- | --- |
| The seven-stage method | `_knowledge/METHOD.md` | S0 to S6, each with a done-criterion and a silent/not-silent flag; the gate |
| The fifteen-stage lifecycle | `_shared/BUG-BOUNTY-LIFECYCLE-2026-12-10.md` | lifecycle S1 to lifecycle S15 from selection to the cold reader, each with the file that owns it, the lane, and the gate before the next |
| The methodology diff | `_shared/METHODOLOGY-DIFF-2026-12-09.md` | where the method as practised differs from the method as written |
| The attempt template | `_shared/templates/ATTEMPT.md` | what a single attempt records before it counts |
| The class library | `_knowledge/classes/` (385 files) | the classes, their knowledge files and the state files that say what has been tried |
| The playbooks | `playbooks/` (114 files) | the per-class playbooks and the case ledger |
| The recurring problems | `_shared/RECURRING-PROBLEMS-2026-12-11.md` | the problems that came back more than once, which is the list that matters |

## 3. The two diagrams, as text a lane can cite

The estate's method is drawn twice, and the two drawings disagree. Both are transcribed here as boxes with a state and
edges between them, because an image cannot be quoted and a lane must be able to cite a box by name.

### Diagram A - the seven-stage method (`_knowledge/METHOD.md`)

| Box | State in the file | Edge out |
| --- | --- | --- |
| A1 `S0 Authorisation` | done-criterion: exclusions and in-scope quoted with the read date, wildcard answered, type named, abandon numbers copied; silent | A1 -> A2 |
| A2 `S1 Duplicate floor` | `DUPECHECK.md` exists, or the ledger records the search run; silent | A2 -> A3 |
| A3 `S2 Estate recon` | the dated host list and `ASSET-MAP.md` | A3 -> A4 |
| A4 `S3 Endpoint inventory` | `ENDPOINTS.md`, recorded over seen | A4 -> A5 |
| A5 `S4 Identity and permission map` | two identities counted, the object model shows whether they differ | A5 -> A6 |
| A6 `S5 Endpoint sweep, connected` | tested rows over total rows, per asset | A6 -> A7 |
| A7 `S6 The chain` | `findings/<candidate>/` plus `DUPECHECK.md`; the only stage a finding may be filed from | A7 -> filed |

### Diagram B - the fifteen-stage lifecycle (`_shared/BUG-BOUNTY-LIFECYCLE-2026-12-10.md`)

| Box | State in the file | Edge out |
| --- | --- | --- |
| B1 `Selection` | radar board, `--check` gate | B1 -> B2 |
| B2 `Scope and pre-flight` | `SCOPE.md`, `scope.json`, `POLICY.md`; three gates | B2 -> B3 |
| B3 `Access` | `TEST-ACCOUNTS.md`; **HOLE: no lane, no gate** | B3 -> B4 |
| B4 `Recon` | dated run page per source; gate `target-recon` | B4 -> B5 |
| B5 `Surface to class` | library read as a decision table; three gates | B5 -> B6 |
| B6 `Testing` | attempt files with the attempt gates | B6 -> B7 |
| B7 `Evidence` | request and response, a stranger's reproduction; gate `evidence-header` | B7 -> B8 |
| B8 `Dupe check, before writing` | `DUPECHECK.md`; **HOLE: gate exists, no lane** | B8 -> B9 |
| B9 `Severity, read as the triager` | `_shared/SEVERITY-RULE.md`; **HOLE: no gate** | B9 -> B10 |
| B10 `Report, in the programme's language` | `REPORT.md`; **HOLE: no owner** | B10 -> B11 |
| B11 `Filing` | queue row with four claims; **HOLE: no owner** | B11 -> B12 |
| B12 `Triage and follow-up` | `_SUBMITTED.md`, `_QUEUE-TRIAGE.md`; **HOLE: no gate** | B12 -> B13 |
| B13 `Payout record` | `OUTCOMES.md`, `LEDGER.md`; **HOLE: no owner, owner-blocked on the rail** | B13 -> B14 |
| B14 `Lesson back into the library` | `knowledge-scoreboard` gate | B14 -> B15 |
| B15 `The cold reader's entry` | `live-stage.py`, `gate-loop.py` | end |

### Where the two diagrams disagree - the method slice

| Question | Diagram A | Diagram B | The disagreement |
| --- | --- | --- | --- |
| How many stages | 7 | 15 | two lifecycles are in force at once |
| Where the duplicate check sits | stage 2, before recon, silent | stage 8, after evidence, before writing | A treats duplicate as a floor on the whole target; B treats it as a gate on one finding |
| Where evidence begins | inside S6's finding folder | its own stage 7, before the dupe check | A files evidence with the chain; B requires it before the dupe check can be read |
| Where severity is read | not a stage; folded into S6 | stage 9, before the report | A has no box for the triager's reading; B makes it a gate |
| Where filing happens | S6, the only filing stage | stage 11, after report and severity | A can file from a chain; B cannot file until a report exists |
| What "done" means at the end | a chain file | a cold reader who can tell which stage is live | different terminal conditions |
| Who owns the holes | not applicable, no holes named | five boxes carry a named HOLE | B is honest about the gaps, A is not |

## 4. The projects built, and which are ready

52 programmes; 41 carry a `scope.json`; 14 carry a `_knowledge/targets/<slug>/PIPELINE.md`; 14 carry both, and those are
the ready ones: `ably, aiven, cloudinary, doctolib, mattermost, okx, perlego, shopify, superdrug, swisscom` and four more
in the same list. A target is ready when both files exist and the `PIPELINE.md` stage line names one stage.

| Artefact | Path | One line |
| --- | --- | --- |
| The programme index | `programmes/_INDEX.md` | every programme, its platform, and whether it carries a lane |
| A ready target | `programmes/okx/` + `_knowledge/targets/okx/PIPELINE.md` | the worked example: scope with 10 in-scope assets, stage S1, one candidate dead on the duplicate floor |
| A target with a scope and no ledger | `programmes/zoho/` | `scope.json` and `TARGET.md`, no `PIPELINE.md`, no `SYSTEM-MAP.md`, no `KNOWLEDGE.md` (P-14, P-20) |
| The submissions | `submissions/_QUEUE.md`, `_SUBMITTED.md`, `LEDGER.md`, `OUTCOMES.md` | the eight waiting, the three submitted, the zero accepted |
| The radar | `radar/BOARD.md`, `board.json`, `pool.csv` | 36 ranked, 3 on their face |
| The attempts | `programmes/*/attempts/` (186 files) | one attempt written as a measurement, one file per attempt |
| The harnesses | `_shared/HARNESS-FINDINGS.md`, `_shared/MEASURE.md` | nine findings about the harness itself, and three measures of which two cannot be computed |

## 5. The mistakes, and where each is recorded

| Artefact | Path | One line |
| --- | --- | --- |
| The numbers of what went wrong | `METHOD-AND-PLAN.md` section 2 | 32 lanes of which 14 have a bar; 170 attempt files of which 54 acceptable; 13 class state files of which 4 say nothing; zero real sessions on the chosen target; 2-3% coverage at best; 26 rows, 17 answers, 16 adverse, $0 |
| The repeat complaints | `_shared/RECURRING-PROBLEMS-2026-12-11.md` | the same mechanisms in the 100 records, which is why they are repeat failures |
| The harness's own blind spots | `_shared/HARNESS-FINDINGS.md` | H-001 to H-009: PoCs that are pasted output, a verdict line that reads two axes, a commit author that cannot separate his work from an agent's, a proxy that destroyed evidence, and more |
| The estate's own gaps, tonight | `_shared/OPEN-PROBLEMS.md` | 40 rows, each with the artefact that closes it |
| The analysis of the biggest gap | `_shared/ANALYSIS-2026-12-12.md` | where the pipeline stops per stage, eight causes with numbers, one cause closable this week |

## 6. The chat, the memory and the records

| Artefact | Path | One line |
| --- | --- | --- |
| The chat record | `Tawffik/agent-reference`, `chat-memory/EVERYTHING_HE_ASKED.md` | what he asked, marked delivered, in progress, not started or unclear |
| The daily records | `_shared/DAILY/<date>.md` | one file per day, with the day's decisions and their ids |
| The commitments | `COMMITMENTS-2026-12-07-08.md`, `FINISH-LINES.md` | what was promised and what would prove it |
| The lane registry | `_knowledge/LANES.md` | 30 projects, 65 lane rows, 17 running, 32 finished, 13 with no agent |
| The lane bindings | `_shared/AGENT-TASKS.md` | every lane bound to an agent, with the measure that proves it |
| The roster | `_shared/AGENT-ROSTER.md` | 35 agents, 18 with a wake or subscription, read from the scheduler |
| The distribution | `_shared/DISTRIBUTION.md` | 51 items, 46 assigned, 15 on lanes with no live agent |
| Tonight's session documents | `_shared/JOINT-SESSION-2026-12-11.md`, `-R2.md`, `GRAPH-DESIGN-2026-12-12.md`, `TARGET-ONBOARDING.md`, `REPO-STUDY-2026-12-11.md`, `ASSET-VALUE-2026-12-11.md` | what the two rounds decided, the graph design, the gates, the repo study and the asset verdicts |

## 7. The first slice, and why the method is first

The method is first because his two diagrams disagree with each other and that disagreement is the one he most wants
settled: two lifecycles in force at once, the duplicate check in two different places, evidence before or after it,
severity as a gate or not, and filing from a chain or from a report. Until one of them is named the estate's method, a
lane can satisfy either and the register cannot tell which gate it passed.
