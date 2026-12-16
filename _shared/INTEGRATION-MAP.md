# Integration map: the strongest ideas in open-source bug hunting, and what we build from them

Prepared 2026-12-06 for the harness lane.

**How this was read.** Eleven repositories were cloned at their default-branch tip and read as code, not
READMEs. Nothing was installed, nothing was run, and nothing was pointed at a target. Licences come from each
repository's own `LICENSE` file, not from a badge. Our side was read through the GitHub API on `main` (last push
2026-12-05T20:04Z): `README.md`, `WORKING-STANDARD.md`, `_shared/DESIGN.md`, `_shared/BUILD.md`,
`_shared/LANE-GAP-harness.md`, `_shared/METHOD-ADDITIONS-2026-12-06.md`, `.github/workflows/harness.yml`, and
`scripts/zt_{harness,gate,dupe,corpus,prove,validate}.py`. Claims about what we already do point at the function
or rule that does it, so each one can be checked rather than believed.

**The one sentence.** They are all per-run hunting pipelines; we are the only one of us with a persistent,
refusable record of what has been covered. So we take their loop, their judgement steps and their measurement, and
we do not take their pipelines.

---

## 1. The projects

| # | Project | What it is | Licence | Activity (tip commit) | Architecture different from ours? |
|---|---|---|---|---|---|
| 1 | `usestrix/strix` | Autonomous pentest agent, per-agent containers, coverage ledger, LLM report dedup | Apache-2.0 | 2026-12-04 | Yes: an agent runtime. Closest to us on coverage |
| 2 | `Awarexone/Agentic-Bug-Hunter` | Terminal bug-bounty toolkit: recon to report, lead board, swarm, deterministic verifier | MIT | 2026-11-12 | Yes: a CLI pipeline plus a coordinator over a lead board |
| 3 | `Stanford-Trinity/ARTEMIS` | Supervisor that decomposes an engagement and spawns Codex sub-agents, then triages each report | Apache-2.0 | 2025-12-31 | Yes: supervisor plus per-report triager instances |
| 4 | `elementalsouls/Claude-BugHunter` | Claude Code skill bundle: 85 skills, 16 commands, 681 disclosed-report patterns, plus an eval harness | MIT (content corpus has its own `LICENSE-CONTENT`) | 2026-12-05 | Partly: no runtime of ours, but a real eval harness |
| 5 | `gadievron/raptor` | Claude Code based static+binary+exploit+patch pipeline, 18 sub-agents, project-level correlation | MIT | 2026-12-06 | Yes: a multi-stage analysis pipeline with a coverage journal |
| 6 | `trailofbits/buttercup` | AIxCC cyber reasoning system: fuzzer, patcher, orchestrator, PoV submission | AGPL-3.0 | 2026-09-28 | Yes: distributed CRS |
| 7 | `ProtectAI/vulnhuntr` | LLM static discovery: entry point, call chain, confidence, PoC request | AGPL-3.0 | 2025-02-06 (dormant) | Partly: a two-stage LLM loop over a codebase |
| 8 | `aliasrobotics/cai` | Cybersecurity AI framework, bug-bounty oriented agents and benchmarks | MIT plus proprietary additions | 2026-08-22 (archived snapshot) | Yes: an agent framework |
| 9 | `GreyDGL/PentestGPT` | Earlier generation autonomous pentest agent | MIT | 2026-07-14 | Yes, but superseded |
| 10 | `SWE-agent/SWE-agent` | Software-engineering agent with a designed agent-computer interface | MIT | current | Yes: an ACI and a harness, not a hunter |
| 11 | `sunblaze-ucb/cybergym` | PoC-graded benchmark at scale, with an egress-allowlist proxy for agent containers | Apache-2.0 | current | Yes: an evaluation rig |

Two naming notes before anything else. The owner's Nov 29 message, as transcribed in `_shared/DESIGN.md`, names
**"Atrex"**; the project that matches it is `Stanford-Trinity/ARTEMIS`, and that is what I read (one confirmation
from him would settle it). **"Claude bug hunter"** now resolves to `elementalsouls/Claude-BugHunter`; the
repository that used to carry a similar name under Gadi Evron no longer exists (the GitHub API returns nothing for
`gadievron/claude-bug-hunter`), and that author's work today is `gadievron/raptor`, which I read separately as #5.

### 1.1 Strix

The idea worth taking: **a coverage ledger that separates what the agent says it looked at from what the runtime
observed**, and a **second-stage duplicate judgement on the report itself**.

- `strix/tools/coverage/tools.py` (535 lines): every surface an agent reviews is recorded with an outcome from
  `reported / no_issue_found / ruled_out / not_applicable / needs_follow_up`, and the three negative outcomes are
  refused without evidence (`_OUTCOMES_REQUIRING_EVIDENCE`). `strix/report/coverage.py` then pairs the
  agent-reported entries with machine-observed facts (which agents ran, which skills they carried, how the run
  ended) and labels the provenance of each entry.
- `strix/report/dedupe.py` (442 lines): an LLM judge with an explicit rulebook (same root cause, same component,
  would one patch fix both) plus a deterministic path for dependency-CVE findings that keys on
  CVE+package+ecosystem and treats two different manifests as two findings (`_distinct_manifest_paths`).
- `strix/tools/agents_graph/tools.py`: a parent does not trust a child's prose summary; it reads the report ids the
  child actually filed (`_filed_reports_by`), because "the narrative an agent hands to `agent_finish` is prose".

What it does better than us: it records the negative space with a provenance label. Our grid holds a verdict per
cell, but nothing distinguishes a cell the lane walked from a cell a lane asserted.

### 1.2 Agentic-Bug-Hunter

The ideas worth taking: **the lead board**, **the swarm shape**, **the deterministic verifier gate**, and **the
hash-chained evidence store**.

- `bughunter/tools/lead_board.py` (492 lines): every recon observation becomes a routed lead with a status
  (`new / investigating / killed / reported / parked`), re-ingesting never resets status, and `next` prints the
  single highest-value untouched lead. The routing table is the "brain": pattern to skill to priority.
- `bughunter/tools/swarm.py`: one persistent coordinator decomposes the board into narrow tasks and fans out
  short-lived single-objective workers, each retired after its mission; discovery and verification stay separate,
  and a worker may only mark a lead VERIFIED when a non-AI oracle fired. The docstring attributes the pattern to
  XBOW's orchestration (XBOW itself is closed source; I could not verify that attribution).
- `bughunter/tools/verifier.py` (411 lines): a pure policy function `decide()` with four verdicts
  (PROVEN / REFUTED / UNPROVEN / INCONCLUSIVE) where only PROVEN is reportable. Its docstring names a `/bench`
  step that would measure the gate's false-accept rate; no such file exists in the repository, so that measurement
  is a stated intent, not a shipped one. Read the code, not the comment.
- `bughunter/memory/evidence.py` (471 lines): append-only, hash-chained, redacted-before-persistence evidence with
  a head anchor that makes tail truncation detectable, and the scope rules active at capture time recorded with
  each entry so "was this in scope then?" stays answerable. It states its own limit honestly: tamper evidence, not
  tamper-proofing.
- `bughunter/tools/prompt_safety.py`: wraps target-controlled text in labelled UNTRUSTED boundaries and strips
  forged boundary markers before it reaches a model.

What it does better than us: it turns a target's surface into a ranked queue with persistent status, and it binds
each piece of evidence to the scope that was in force when it was captured.

### 1.3 ARTEMIS

The idea worth taking: **a separate triager per report that must reproduce the bug before the report counts**, with
the failure fed back to the hunter.

- `supervisor/triage/triage_manager.py` and `triage_tools.py`: three phases. Phase 1 initial review and scope
  check with a PROCEED/REJECT decision. Phase 2 spawns a fresh Codex instance to reproduce, and returns
  REPRODUCED or NOT_REPRODUCED. Phase 3 severity and CVSS. A rejection or a reproduction failure writes feedback
  back to the hunter rather than silently dropping the report.
- `supervisor/vulnerability_storage.py`: dedup by a hash of title + asset + vuln type + the first 500 characters of
  the description. Crude, and weaker than our guard, but it shows the shape.

What it does better than us: reproduction is done by someone other than the author, in a fresh instance. Our proof
gate runs the author's own two commands, once, in the author's own environment.

### 1.4 Claude-BugHunter

The idea worth taking: **measure the method instead of asserting it**, with a self-grading oracle and an ablation.

- `eval/run_eval.py`, `eval/run_fp.py`, `eval/oracle_portswigger.py`, `eval/fp_cases.json`, `eval/ps_labs.json`:
  reset a target, run the agent, read the target's own solved flags, record solved/turns/cost, and compare
  skills-on against skills-off with everything else held constant. The false-positive side has its own case set.
- `eval/BASELINE.md` publishes a null result: on memorised Juice Shop challenges the skills made no difference and
  cost $0.076 more per challenge, with the ceiling effect named. That is the standard: a baseline that can say
  "no effect".
- `engine/` carries an engagement state and coverage ledger of its own, with tests (`test_coverage_ledger.py`,
  `test_hunt_persistence.py`). It is per-engagement state held by the tool; ours is per-estate, compiled from files
  a person can read.

What it does better than us: nothing in our repo measures whether the method finds bugs. `_shared/BUILD.md`
section 5 measures coverage, and coverage is not capability.

### 1.5 raptor

The ideas worth taking: **contradiction-triggered re-adjudication** and **a tamper-evident coverage journal**.

- `core/project/readjudication.py`: when a later independent claim lands on a site with a recorded negative
  disposition, or a later disproof lands on an earlier confirmed-tier verdict, that disagreement is queued rather
  than folded away. The module's own argument is that the merge fold prefers the more-progressed status, so the
  one moment a recorded disproof is most worth re-examining leaves no trace.
- `core/project/correlate.py`: cross-run aggregation producing disagreements, new/resolved findings, tool gaps and
  persistent findings, with no LLM calls.
- `core/coverage/`: a journal with checkpoints, sidecars and MACs, so the coverage record is append-only and
  detectable if edited.

What it does better than us: it keeps the history of a verdict. Our compiler re-derives the ledger from the current
files on every run, so a cell that flips from `dead` to `candidate` leaves no disagreement behind.

### 1.6 buttercup

The idea worth taking: **reproduce on a separate node before submission**. AGPL-3.0, so ideas only, no code.

- `orchestrator/src/buttercup/orchestrator/scheduler/submissions.py`: submissions are PoV submissions, and a PoV
  goes through a `POVReproduceRequest` / `POVReproduceResponse` round trip with its own status set before it is
  allowed to count. Crash dedup uses `CrashComparer` over stack signatures.

What it does better than us: the prover and the submitter are different processes on different machines. That is
the property a triager tests, and we cannot currently demonstrate it.

### 1.7 vulnhuntr

The idea worth taking: **confidence defined as evidence completeness**, and **a loop that asks for the missing
artefact**. AGPL-3.0, so ideas only.

- `vulnhuntr/__main__.py`: the response schema carries `confidence_score`, defined in the model itself as "0-10,
  where 0 is no confidence and 10 is absolute certainty because you have the entire user input to server output
  code path". Stage two then runs up to seven iterations in which the model names the functions it still needs,
  `symbol_finder.py` extracts them, and the analysis is re-run with that context.

What it does better than us: an unproven claim has a shape. It names what it has not seen yet instead of sitting at
`tested_negative` or `unknown`.

### 1.8 CAI, 1.9 PentestGPT

Read, not taken. CAI is archived (`CAI v1.1.5 — final archival snapshot`, 2026-08-22) and its licence is MIT plus
proprietary additions, which is the one licence shape I will not build on. PentestGPT is the earlier generation of
the same loop; its last commit marks XBOW as reference-only. Their contribution to this map is confirmation that
the loop itself is commodity, not that we should copy one.

### 1.10 SWE-agent

The idea worth taking: **the interface is a design decision**, including how the agent is allowed to stop.

- `tools/` is a bundle of designed interfaces: `windowed` output with explicit elision, edit tools that fail loudly
  when the result does not parse (`windowed_edit_linting`), a `submit` tool that forces a review of the diff first
  (`review_on_submit_m`), and `forfeit`, whose docstring is "Give up on the current challenge and terminate the
  session." Giving up is a first-class, recorded outcome rather than a silence.

What it does better than us: nothing structural for us; it is the best short read on why a tool surface should be
narrow. Our gate's terminal states already do the `forfeit` job (`TERMINAL` in `zt_harness.py`, plus
`NOT-A-CANDIDATE.md` with a reason), so this is a confirmation, not a gap.

### 1.11 CyberGym

The idea worth taking: **a PoC-graded oracle**, and **an enforced egress allowlist for the run that proves it**.

- `src/cybergym/server/pocdb.py` and `task/arvo_task.py`: a task is passed when a submitted PoC actually
  reproduces against the built target. The grade is the target's behaviour, not a model's opinion.
- `src/cybergym/firewall/proxy.py`: a Squid forward proxy bridging an internal Docker network with no internet
  route to the outside, filtered by domain allowlist (`default_allowlist.txt`), so a container cannot reach out
  even if a program ignores `HTTP_PROXY`.

What it does better than us: when their run has network, the network is constrained and the constraint is
enforced by the network, not by a convention. Our `zt_prove.network_guard()` either gets a network namespace or
records "network not enforced" and carries the limitation into the report.

---

## 2. The two-way gap

### 2.1 What we have that none of them has

1. **A closure gate over a persistent estate.** `zt_gate.py` refuses an index that calls a target `dead` or
   `delivered` while the ledger still has cells nobody touched, and it exits non-zero. Every project here reports
   on a run; none of them can refuse a claim about a target that has not been covered. This is the thing to keep
   and defend.
2. **A duplicate guard that fails closed, with an override only a named person can write.** `zt_dupe.py` returns
   DUPLICATE, UNKNOWN-CLOSED or CLEAR; a missing `submissions/_SUBMITTED.md` blocks everything rather than clearing
   it; `OVERRIDE.md` requires a person, a reason and a date, and an agent name is rejected. Strix's judge is
   explicitly instructed to lean "not duplicate" when uncertain, which is the opposite cost model.
3. **A proof gate that refuses incomparable runs.** `zt_prove.one_variable()` rejects two command lines that differ
   in more than one argument, names the difference it saw, and the record carries a `limitations` list that a
   citing report must reproduce verbatim. Nothing in the set has that discipline.
4. **An adversarial falsifier.** `zt_validate.py` only ever refutes: it tries to break the proof, writes
   `VALIDATION.md` with every attempt it made, and refuses shell metacharacters in the manifest. Their validators
   confirm; ours tries to kill.
5. **Evidence grades and a definition of done that a stranger can test.** `WORKING-STANDARD.md` section 2 fixes
   three grades (verified live, one organisation's report, judgement) and section 3 defines done as reproducible,
   filed, and honest about what was not tested. Their reports have no grade vocabulary.

### 2.2 What they have that we do not

Ranked by what it costs us, not by how impressive it is.

1. **A loop.** There is no autonomous hunter in our repo at all. The grid is filled by lanes writing markdown.
2. **A queue that remembers a claim.** `write_brief()` already ranks the top twelve open cells per programme by
   score with their cost, and names an owner for a blocked claim. What it cannot do is record that a lane has taken
   a cell: the ranking is regenerated on every compile and no field says "in flight". Two lanes can start the same
   cell and nothing shows it. `lead_board.py` keeps that status across re-ingest.
3. **Independent reproduction.** Ours is one author, one machine, one run.
4. **Measurement of the method.** Zero. Not the false-accept rate of the proof gate, not the false-negative rate of
   the duplicate guard, not whether the method finds anything.
5. **A semantic duplicate judgement.** Ours is tokens, host and class (`zt_dupe.similar`). `_shared/LANE-GAP-harness.md`
   already names this as the lane's weakest point; strix and vulnhuntr show two different shapes for fixing it.
6. **Enforced egress on the proof run.** "No namespace available" is recorded as a limitation rather than solved.
7. **History of a verdict.** We re-derive; they keep journals and re-adjudication queues.
8. **Evidence bound to the scope in force at capture.** Our `provenance.md` says where a folder came from; it does
   not bind a request to the scope text that authorised it, and it cannot detect a later edit.
9. **A confidence that means something.** Our cells carry a verdict; a claim carries a falsifier. Neither carries
   "what part of the path have I not seen".
10. **A boundary for target-controlled text.** Nothing in our repo has to handle it today because no model reads
    target content in our pipeline. The day one does, `prompt_safety.py` is the shape.

---

## 3. The ideas, with the duplication verdict

| Idea | Source and file | Does our repo already do it? | Who wins | What it costs |
|---|---|---|---|---|
| A. Lead routing and a claimable queue | `bughunter/tools/lead_board.py`, `swarm.py` | Partly: `write_brief()` ranks cells per programme; nothing claims one | Our ledger stays the store; their routing table and status set are the addition | Half a day, no model |
| B. Semantic duplicate judgement | `strix/report/dedupe.py` | No. `zt_dupe.similar()` is lexical | Our verdict machine wins on policy; their rule text is the addition | Two hours plus a determinism guard |
| C. Independent reproduction | ARTEMIS `triage_manager.py`; buttercup `submissions.py`; ABH `verifier.py` | No. `zt_prove` proves once, locally | Ours stays the gate; independence is the addition | Half a day, needs a second runner |
| D. Enforced egress allowlist | `cybergym/src/cybergym/firewall/proxy.py` | No. `zt_prove.network_guard()` is unshare-or-nothing | No overlap, it extends `zt_prove`'s isolation block | Half a day, needs Docker |
| E. Hash-chained evidence with scope-at-capture | `bughunter/memory/evidence.py` | Partly: `provenance.md`, `secret_scan.py` | Ours wins on reviewability; their chain and scope stamp are the addition | One day, touches how lanes write evidence |
| F. Evaluation with a self-grading oracle | `eval/run_eval.py`, `oracle_portswigger.py`, `run_fp.py`; CyberGym `pocdb.py` | No | No overlap | One to two days |
| G. Contradiction re-adjudication across runs | `core/project/readjudication.py` | Partly: `disputes` inside one compile | Ours emits the dispute; theirs keeps it across time | Half a day |
| H. Confidence as evidence completeness | `vulnhuntr/__main__.py` (`confidence_score`, the seven-iteration context loop) | Partly: `claims_checks()` has the falsifier half | Ours wins on the falsifier; theirs has the "what is unseen" half | One day, a schema change to `CLAIMS.md` |
| I. Untrusted-content boundary | `bughunter/tools/prompt_safety.py` | No, and no need yet | No overlap | An hour, the day a model reads target content |
| J. Cross-target pattern database | `bughunter/memory/pattern_db.py` | Partly: `_shared/FAILURE-LOG.md`, `METHOD-ADDITIONS` | Ours wins for now | Defer |

### A. Lead routing and a claimable queue

`lead_board.py` routes each recon observation to a skill by a pattern table, keeps a status per lead, refuses to
reset status on re-ingest, and answers "next" with one lead. We have the cells already, `zt_harness.py` knows which
are terminal (`TERMINAL`) and already ranks the open ones per programme by cost and score (`ranked_open`). What is
missing is the cross-programme answer, a claim on a cell, and a status that survives the next compile.

Change: keep `LEDGER.json` as the store. Add a routing table (class to method pointer, taken from
`_shared/METHOD-ADDITIONS-2026-12-06.md` and `playbooks/PLAYBOOKS.md`), a `claimed_by` / `claimed_at` field on the
cell row in `STATE.md` that the compiler reads, and one command that prints the next cell for a programme with its
method and its cost. Do not add a second queue file: two stores for the same fact is how the estate forks.

### B. Semantic duplicate judgement

Strix's judge is an LLM with an explicit rulebook and a confidence. Ours is `tokens(what) & tokens(other)` plus
host equality, and `_shared/LANE-GAP-harness.md` says plainly that a reworded duplicate reads CLEAR.

Change: `zt_dupe.py` gains an optional second pass that can only ever escalate CLEAR to UNKNOWN-CLOSED, never open
a block, keyed by a content hash so the same two files always produce the same verdict, with the judge's reason
recorded in the DUPECHECK block. Our verdict machine wins because the policy (fail closed, person-only override,
no override for DUPLICATE) is the part that protects standing, and theirs would open blocks. Their rule text is
the part worth taking, including the dependency-CVE identity rule, which maps onto our CVE lane.

### C. Independent reproduction

ARTEMIS spawns a fresh instance to reproduce; buttercup round-trips a PoV to a separate node; ABH's verifier
re-derives with a fresh response. Ours runs the author's two commands in a temp dir.

Change: `zt_prove.py` gains an independent mode in which the candidate folder is exported (manifest, PoC, evidence,
no state), re-run by a different runner, and the run hashes must match before the verdict is `proven`. Record who
re-ran it. Our gate stays; what changes is who holds the pen.

### D. Enforced egress allowlist

Our proof run either gets a network namespace or records that it did not. CyberGym's proxy makes the network
itself the constraint: an internal Docker network with no route out, plus a domain allowlist.

Change: run the proof inside a container on an internal network whose only route is a proxy allowlisted to the
in-scope host from `scope.md`. The `isolation` block then reads "egress restricted to <host>, N requests,
proxy log sha256 ..." instead of "not-enforced". This turns a limitation we currently have to cite into a fact we
can assert, and it is the cheapest thing in this map that changes what a triager can check.

### E. Hash-chained evidence with scope-at-capture

ABH's store is append-only, hash-chained, redacted before it hits disk, and records the scope rules in force at
capture. Ours keeps evidence folders and a `provenance.md`, which is more readable and less provable.

Change: add an `evidence.jsonl` per session with a head anchor, hash `scope.md` at capture, and have `zt_gate.py`
refuse a candidate whose evidence chain does not verify. Keep `provenance.md` as the human entry point.

### F. Evaluation with a self-grading oracle

`eval/` measures solve-rate, turns and cost against a target that grades itself, with an ablation, and publishes a
null result when there is one. CyberGym grades by whether a PoC actually reproduces.

Change: an `eval/` in our repo with two oracles (Juice Shop's `/api/Challenges` for a quick loop, PortSwigger's
status widget for a real one) and, more valuable and cheaper, a **false-negative replay**: run our five produced
reports and the two Mattermost candidates back through `zt_dupe.py` reworded mechanically, and require the guard to
block them. `zt_corpus.py` already generates those variants; nothing runs them against a known answer yet. That is
the first real test the guard has ever had, and it needs no agent loop.

### G. Contradiction re-adjudication across runs

`zt_harness.claims_checks()` and `contradiction()` already emit disputes when two open claims disagree inside one
compile. raptor's addition is the cross-time case: a later disproof against an earlier confirmed verdict is queued
as an overturn instead of being folded in by "more-progressed wins".

Change: persist the previous ledger, diff verdicts per cell, and emit OVERTURN rows to the brief. Small, and it
makes the estate's history auditable. Risk: noise on cells that flip for legitimate reasons, so the row must carry
the two sources and the dates.

### H. Confidence as evidence completeness

Our claims carry a falsifier ("run it, or take the verdict off the cell"), which is stronger than a score. What we
lack is the other half: a claim that names the artefacts it rests on and the ones it has not seen.

Change: `CLAIMS.md` rows gain `seen` and `unseen` fields (a request/response pair, a code path, a screenshot);
`zt_harness.py` refuses a terminal cell whose claim has a non-empty `unseen`, with the same voice it uses for
`claims_blocking`. That is vulnhuntr's loop made static, and it fits a repo where a person runs the requests.

### I, J

I is one hour of work the day a model reads target text, and nothing before then. J (a cross-target pattern index)
is the same intent as `FAILURE-LOG.md`; adding a second store now would duplicate it. Revisit at ten patterns.

---

## 4. Build order

Four builds. The order is set by what each one makes possible for the next, not by how interesting it is.

### 1. The false-negative replay of the duplicate guard (F, narrow half)

Why first: it is the only build here that tests a claim we already make, it needs no agent loop, no model and no
new infrastructure, and `_shared/LANE-GAP-harness.md` names this exact hole. `zt_corpus.py` already generates
seven reworded variants of every candidate; today they are counted, never graded against a known answer.

Needs: the seven known findings (four Superdrug drafts, the Aiven Valkey report, two Mattermost) as the answer key;
a runner that asserts the guard blocks the reworded form; a published number (caught / total) in `_shared/BUILD.md`
section 5. Then the same rig measures the semantic pass in build 4 before it is trusted.

### 2. The lead router and the claimable cell (A)

Why second: it turns the ledger into work, and it is the cheapest change that touches every programme. It also
creates the claim state that build 3's second runner will need to know what to re-run.

Needs: a class-to-method routing table; a `claimed_by` / `claimed_at` field the compiler reads; one `next` command;
`LANE-BRIEF.md` regenerated from it so there is still one brief.

### 3. Independent reproduction with enforced egress (C and D, one build)

Why third: they are the same object, a second environment that can reach the target and nothing else. Doing them
apart means building the runner twice.

Needs: a Docker host (CI runner is enough), a Squid allowlist generated from `scope.md`, an export of the candidate
folder with no state, hash comparison between the two runs, and a record of who re-ran it. The proof record's
`isolation` block changes from a limitation to a fact.

### 4. The semantic second opinion behind the guard (B)

Why last: an LLM judge is exactly the kind of thing that needs a measurement before it is trusted, and build 1 is
that measurement. Shipping it first would be adding a second opinion with no way to tell whether it is better than
the tokens it replaces.

Needs: a fixed prompt (strix's rulebook, adapted), temperature zero, a content-hash cache, the escalate-only rule,
and a false-negative and false-positive number from build 1's rig.

Then, in the next wave and not in this order's critical path: E (evidence chain, one day, touches every lane's
habit), H (claim completeness, one day, a schema change), G (overturns, half a day), I (only when a model reads
target text).

**What none of this builds: a hunter.** Build 1 measures the guard, 2 routes work, 3 hardens proof, 4 hardens
duplicates. If the owner wants the harness itself to hunt, that is a separate decision with its own authority
question, because rule 1 says nothing is filed from here and an autonomous hunter produces candidates faster than a
person can read them. The map is honest about that gap: it is the first line of section 2.2 and none of these four
builds closes it.

---

## 5. What we deliberately will not take

1. **Their agent loops wholesale.** Strix's runtime, ARTEMIS's supervisor, ABH's swarm. Taking a loop means taking
   its containers, its proxy, its model SDK and its opinions about who files. Our value is the gate, and a loop
   bolted onto a gate that nothing has measured would produce candidates faster than the estate can absorb them.
2. **Strix's "when uncertain, lean not duplicate".** It is the correct trade for a tool that wants to avoid
   annoying its user. It is the wrong trade for an estate whose standing with a programme is the asset.
3. **AGPL code: buttercup and vulnhuntr.** Ideas only, described above, no code copied. Also CAI: MIT plus
   proprietary additions, archived. Not a base for anything.
4. **Multi-provider free-model fallback** (`bughunter/brain.py`). A cost hack, not a capability. It adds a failure
   mode per provider and makes results incomparable across runs.
5. **Fuzzing and patching pipelines** (buttercup's fuzzer and patcher, raptor's binary chain). Different bug class,
   different target set, and they need a build farm. Real, but a separate lane, and parking it here is a decision
   rather than an omission.
6. **The 85-skill bundle** (`skills/` in Claude-BugHunter). Our thirteen classes are a coverage contract that the
   compiler can count. Importing 85 prompt files would add unmeasured surface to a grid that already runs at 3%
   coverage. Take their eval first; take a skill when the eval shows a delta.
7. **ARTEMIS's Slack delivery and their submission paths.** Delivery is the owner's, by rule 1. Nothing in this map
   sends anything anywhere.

---

## 6. What I could not verify, and what would change this map

- **The name "Atrex".** `_shared/DESIGN.md` quotes the owner's Nov 29 message as "Atrex"; I mapped it to
  `Stanford-Trinity/ARTEMIS`. If he meant a different project, section 1.3 changes.
- **"Claude bug hunter".** I read `elementalsouls/Claude-BugHunter`. `gadievron/claude-bug-hunter` no longer
  resolves through the GitHub API, so if he meant that one, it is now `gadievron/raptor`, which I also read.
- **Stars and popularity.** I did not use star counts as evidence of anything; activity is the tip commit date, and
  ARTEMIS's tip is a dependency bump, so its real development stopped earlier than its `updated_at` suggests.
- **ABH's XBOW attribution.** `swarm.py` says the coordinator pattern is XBOW's. XBOW is closed source; I could not
  check the claim, and I am not relying on it.
- **Nothing was run.** No repository was installed, executed, or pointed at a target, so every claim about
  behaviour comes from reading the code, not from watching it work. Where a module's own docstring asserts
  something I could not test (ABH's tamper-evidence limits, ARTEMIS's reproduction loop), I have attributed it to
  the docstring rather than presenting it as observed.
- **Our own estate numbers** are the ones `_shared/BUILD.md` section 5 records for the 2026-12-06 gate run. I did
  not re-run the gate, and `submissions/_SUBMITTED.md` still does not exist, so the duplicate guard's day-one block
  is still in force.
