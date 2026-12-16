# LIFECYCLE - the eight stages, the files each one writes, and the gate that refuses the next

The map of how a week actually runs, from picking a target to a platform answering. Every stage names the file it
writes and where that file lives, the gate in `scripts/gate-loop.py` that refuses the next stage when the file is
missing or wrong, and who owns it. Where a stage has no gate, the line says **no gate** rather than describing the stage
as though something enforced it.

A gate named here is one of the gates in `python3 scripts/gate-loop.py --repo .` unless the line says it is run by
hand. This file does not carry the length of that list: a count typed by hand into a status document is the first thing
to go stale and the last thing anyone re-reads, and this one carried two of them that disagreed. `scripts/lifecycle-claims.py`
reads every stage's Gate line and refuses a gate name the loop does not carry, or one it carries with `blocking: False`,
so a stage cannot rest on a check that refuses nothing.
This file is the estate-level map. It is not the per-programme `programmes/<slug>/LIFECYCLE.md` that
`programme-files` requires for each programme directory: that one is the target's own record, one row per object class.

## 1. Selection - which target the day runs on

- **Writes:** `radar/BOARD.md` (the board a person reads) and `radar/board.json` (the machine copy), both from
  `python3 radar/radar_board.py --repo . --write`. The board reads `programmes/*/scope.json` and nothing else.
- **Gate:** `radar-board` (`radar/radar_board.py --check`), blocking in `scripts/gate-loop.py`. It reads CLEAN at
  this tip. It was stale for hours earlier tonight and nothing refused, which is how it was found - the gate existed and
  no push ran it until it was wired into the loop.
- **Owner:** the Radar board lane (`AT-14`) generates the board; **the pick is his**, and once made it stands for the day. A programme his own rules refuse is printed on the board's face and not ranked.

## 2. Scope - what the programme actually authorises

- **Writes:** `programmes/<slug>/scope.md` or `SCOPE.md` (the page's own words with the read date and the URL), and
  `programmes/<slug>/scope.json` generated from it by `python3 scripts/zt_scope.py --repo . --slug <slug>`. The
  directory also needs `EXCLUSIONS.md` and `LIFECYCLE.md`.
- **Gates:** `scope-gate` (a host in a ledger, proof or sentence that the published scope does not authorise; a
  contradiction it cannot read is a STOP for hunting), `scope-backing` (every authorised host has an asset row behind
  it), `programme-files` (a directory without scope, exclusions or lifecycle is red), plus the three scope selftests.
- **Owner:** the Programme watch lane (`AT-16`).

## 3. Plan - how this target is worked

- **Writes:** `_knowledge/targets/<slug>/PROFILE.json` (the target's own type and surfaces) and
  `programmes/<slug>/ATTACK-PLAN.md`, both from `python3 scripts/target-plan.py --repo . --write`. Once the programme has
  an attempt file it also owes `programmes/<slug>/TARGET-ANALYSIS.md`, the thirteen-section custom methodology.
- **Gates:** `target-plan` (a plan that no longer matches the tree), `target-analysis` (an attempt file with no analysis
  file behind it; programmes that owe one and have not written it are named debt in
  `scripts/target_analysis_allow.txt`).
- **Owner:** the Method and target pipeline lane (`AT-13`).

## 4. Attempt - one run, one verdict

- **Writes:** `programmes/<slug>/attempts/<date>-<name>.md`, header first: `map_row:` or `map_missing:` with the
  primitive, then the run, ending in one verdict. The register `_knowledge/RUNS.md` is generated from those files by
  `python3 scripts/run_register.py --repo . --write`.
- **Gates:** `bind` (`zt_bind.py`: every attempt bound to a map row or a declared missing map), `run-register` (a register
  that does not match the attempt files), `evidence-header` (an evidence file whose header names neither a map row nor
  a primitive), `secret-scan`.
- **Queue:** `programmes/<slug>/QUEUE.md`, generated from the step block of `_shared/PLAN.md` by
  `python3 scripts/zt_queue.py --repo . --slug <slug> --write`. The attempt that runs a step cites it (`queue:
  Q-<slug>-<n>`), and the row is the claim record: `state`, `claimed_by`, `since`, `register`.
- **Gates:** `queue-order` (a step run before the head, a `done` row with no register row behind it, an attempt citing
  a step no queue carries), `queue-claim` (a step held with no `since`, held by two lanes, or held past the six-hour
  bar).
- **Run end and handover:** `programmes/<slug>/runs/<stamp>-<agent>.md`, written by
  `python3 scripts/zt_queue.py --repo . --end --slug <slug> --agent <id> --produced <path> [--hands-to <id>]`. It
  records the step the run held, what it produced, how many steps were still open, and who takes the head next; when it
  names a successor it claims the head for them in the queue in the same command, so the work moves to a named agent
  rather than ending with the agent.
- **Gate:** `queue-handover` (a run-end record that leaves steps open and names nobody, names a successor the queue
  does not show holding the head, says nothing about what it produced, or records an open count the queue disagrees
  with). A programme with no run-end record yet is printed as a count, not refused: no lane has ended there, so there
  is no silence to refuse.
- **Owner:** the Daily attempts lane (`AT-20`).

## 5. Dupe filter - has this already been answered

- **Writes:** `programmes/<slug>/findings/<candidate>/DUPECHECK.md`, or under `reports/<candidate>/` for the shape a
  programme already uses. The check reads `submissions/OUTCOMES.md` and `submissions/_SUBMITTED.md` for the closure
  rows, and it names them.
- **Gates:** `dupe-gate` (`dupe_gate.py`: a candidate folder with no `DUPECHECK.md`), `attempt-gate` (`zt_gate.py`: an open
  duplicate block holds the candidate).
- **Owner:** the lane holding the candidate. The gate refuses; the reading is the lane's.

## 6. Pack - what he files

- **Writes:** `programmes/<slug>/findings/<candidate>/REPORT.md`, the evidence files beside it (requests, responses,
  `VIDEO.md` when there is a recording), and the Arabic explanation he sends with it.
- **Gates:** `evidence-header`, `finding-cite` (a finding that names no library row and no `No row applies` line),
  `dupe-gate` again at this stage.
- **Not a gate:** `measure`. This line read "`measure` (a proof that replays: a control run and a test run one variable
  apart)" until 2026-12-10, and it was wrong: `measure` is `scripts/zt_measure.py` in the loop with `blocking: False`
  and the loop's own reason for it is "advisory: it reports the three numbers, and nothing downstream reads it yet". It
  counts three numbers and refuses nothing, so no proof replay is refused by anything at this stage. Whether it should
  block is a separate decision, and it is main's rather than a lane's.
- **Gate: no gate** on the Arabic explanation. Nothing in the loop refuses a pack that has a report and no explanation
  for him to send, and nothing refuses a report whose stated fix version is wrong.
- **Owner:** the Chain runner lane (`AT-10`) turns proof into a filed-ready package; **filing is his**.

## 7. Outcome - what the platform said

- **Writes:** `submissions/OUTCOMES.md` (one row per platform answer, with the platform's own words) and
  `submissions/_SUBMITTED.md` (what went out, with its number).
- **Gate: no gate.** Nothing in the loop refuses an outcome row, an unanswered row or a register that disagrees with
  itself. `ahead.py` reads both registers for the counts and `zt_dupe.py` reads the closures, so a wrong row is read by
  two gates as if it were true. The register needed a hand-written exception
  section (`3b`) before a `not filed - decided not to file` row (`O-27`) could be recorded at all, and nothing would have
  refused that row being written as a submission instead.
- **Owner:** **him** (he files and he reports the answer); the Lifecycle and push lane (`AT-02`) records it.

## 8. Money in hand - what actually arrived

- **Writes:** nothing. No file in this tree records a payout rail, an invoice, an amount due or an amount received for
  an accepted report. `submissions/OUTCOMES.md` stops at the platform's answer, and stage 7 above stops where the
  platform's words end.
- **Gate: no gate. NO GUARD.** Nothing refuses an accepted report that never becomes money, and nothing would notice
  money that arrived and was never recorded. What a guard would be: one row per accepted report carrying the rail the
  platform pays on, the amount and the date received, with a gate that refuses an accepted report whose row says
  nothing about money - and a second reading that refuses a row claiming money with no platform artefact behind it,
  because that is the HackerOne shape one stage further on, a sentence carried as a state. Neither exists.
- **Owner:** **him.** The rail is his account, the invoice is his, and the chase is his; the estate's part ends at a
  filed-ready pack in stage 6.
- **Open work:** the payout rail is `todo-01M94F02ACGY4K65870GDS43SD`, open since 2026-12-06 03:20 EET with him as its
  owner: no Payoneer, Wise or PayPal exists anywhere in the estate, and the two candidates are whatever Bugcrowd already
  has configured on his own account and Immunefi paid in USDC/USDT on Ethereum or Base. This stage is that work's map
  row, and the guard above is what it would have to build.

## The shape of a day

Five rules he has stated, each with where it is recorded and whether the estate actually runs that way. Where a rule
comes from main rather than from his own record, the line says so: a rule he never said is not his rule, and putting it
here as though it were would make this file the same kind of flattering map as the rest.

**1. One target for the whole day, not a spread across several.** His record: `_shared/OWNER-DIRECTIVES.md` rows
`DM-14` (understand and filter the target before spending an attempt, end the day with one strong payable non-duplicate
finding), `DM-19` (the day is measured by one finding that pays and that nobody has filed), `DM-32` (the target is
chosen first and the hunt plan built on that choice) and `DM-64` (persist on one target until it is finished). Several
tracks on that one target is `DM-15`, which is depth, not a spread. The originals are in `Tawffik/owner-words`,
`OWNER-DIRECTIVES.md`, at the dated entries those rows name.
*Tonight does not run this way, by his own ruling:* today is the harness, the knowledge base and two external
programmes (Hubstaff, Perlego), with WP Engine and Salto parked. Four things, no hunt target, and the radar board's top
rows went unworked. That is recorded here rather than smoothed over.

**2. The work does not stop when he sleeps, and the day's work is done by the time he wakes.** *Ruling by main, not the
owner:* no row in `_shared/OWNER-DIRECTIVES.md` says this, and no file in the tree sets a deadline for the day. What
the estate does instead: lanes run on wakes, which do fire through the night - the claim check hourly, the lane
freshness sweep every six hours - so work continues, but nothing measures "done by the time he wakes" and no gate
refuses a day that ends with nothing filed. The nearest recorded rule is `DM-64`'s "keep it running".

**3. Every attempt ends in one verdict, and an attempt without a verdict is not an attempt.** *Ruling by main, not the
owner*: no directive row states it. The tree carries it as the attempt convention, and the gates enforce the attempt's header rather than its ending.
Counted on this tree, 2026-12-09: 41 attempt files under `programmes/*/attempts/`, 29 carry a verdict line, 12 do not,
and no gate refuses the 12 - `bind` wants a map row or a declared missing map, `evidence-header` wants a row or a
primitive, and neither reads the last line. The rule is true of most of the estate and enforced on none of it.

**4. One report to him at the end of the day: what was tried, what came back, what is blocked and on what.** *Ruling by
main, not the owner* as a single end-of-day report. What he has recorded is `DM-61` (review what closed and what went
out, and treat everything as unproven until impact and full proof are confirmed) and `DM-06` (every task comes back
with a number, and no lane closes a task half-done). What happens instead: lanes report to main as rows move, main
decides what reaches him, and no file and no gate assembles the day into one report at a fixed time.

**5. Filing is his, always, and nothing goes to a platform from a lane.** His record: `DM-62` (a finding goes to him
proven or not at all, and the filing is his - Rule 1), `DM-20` (reporting is not the lane's move), `D-01` (nothing small
is filed). The estate runs this way and could not do otherwise: no lane holds a programme account, and every pack in
stage 6 stops at filed-ready.

## What this map says about the estate

Three of the eight stages are enforced end to end by gates that refuse the next one: scope, plan and attempt. The dupe
filter and the pack are enforced in part - the files must exist and the headers must name a row, but the quality of the
reading, the Arabic explanation and a proof that replays are nobody's gate. Selection, outcome and money in hand have no
gate at all, and they are the three stages where a wrong record costs him most: a target chosen off a stale board, a
submission recorded as filed when it was not, and money that arrived and was never recorded - or never arrived and
nobody noticed. The last of the three was not in this document at all until 2026-12-10; the map stopped at the
platform's answer, which is the stage before his outcome rather than it. Two of the five rules in the shape of a day are his own record and three arrive from main with nothing in
his record behind them; that split is in the file rather than in the chat.


**What a green register says, and what it does not.** A row in a programme register is a class or an attempt, and its status is the claim. **A register with nothing live in it
is not evidence that every lane behind it is watched**, and a lane that reads a green file as "all green" is reading a
statement about the lanes that have a bar.

The count, and it has to be quoted this way: **32 lanes, 14 measured against a bar, 0 over, 18 with no bar at all**
(`scripts/state-now-gate.py`, tree `9730ed898`, 2026-12-10; the 18 with their reasons are in `_shared/NO-BAR-LANES.md`).
Of those 18, **13 name a checker that exists and does something else**: eight name `agent-table.py`, which validates that
a parked row carries a reason and a checker path and never looks for the condition itself; AT-08 names `measure.py`,
which computes estate numbers; AT-10 names `ahead.py`; AT-15 names `zt_scope.py`; AT-19 names no checker at all. Four
more wait on an artifact no glob tests for, and one is genuinely watched by the gate loop.

So "all green" is a statement about 14 lanes and a statement about paperwork on 18 more. **Quote the bar count**, never
"all green", and read a red-free register as a claim about the 14 until one of the 18 gets a detector.

## The estate's own failures

Not a lane's debt. Each row is a state this estate reported without having measured it, found by reading the tree
rather than by the gate that was supposed to catch it.

| id | the state that was reported | where | what it actually measured | what catches it now | found |
| --- | --- | --- | --- | --- | --- |
| E-01 | "the hunt ran" - every green run in that workflow was green whether or not the scanners ran | `.github/workflows/zero-track-hunter.yml`, `Tawffik/BugBountyCI` at cc5dcde, read 2026-12-10 | 77 of 82 steps carried `continue-on-error: true`, so nothing a scanner did could fail the run. The nine bare `|| true` in the queue were the smallest part of it, and removing them would have changed no outcome. | `Phase Failure Gate`, `Tawffik/BugBountyCI` 90decea: each core tool invocation appends `phase <name> exit <rc>` to `$RD/logs/phase_failures.txt` and one final step, with no `continue-on-error`, exits 1 when that file is non-empty. Proved by planting a failing tool for each line: subfinder, amass, ffuf and nikto exit 7, jq exit 2 and python3 exit 5 all record; grep exit 1 (no matches) records nothing and grep exit 2 records; the gate exits 1 on a non-empty file and 0 on an empty or absent one. | 2026-12-10 |
| E-02 | `scripts/swallow.py` reported 9 guarded swallows in that workflow | `scripts/swallow.py`, count read at cb4bbd85f | a tool name on the swallow's own line, or in the three lines after a `continue-on-error`. A step whose `run:` is three hundred lines long hid its own `continue-on-error` behind it, so the gate counted the smallest swallows and missed the ones that make them irrelevant. | the wider window, printed and not counted: 241 more, of which 26 are a step-level `continue-on-error` (24 of them in that workflow) and 215 a fallback inside such a step. Nothing baselined, so the exit code has not moved. | 2026-12-10 |

The same defect as a file called redacted that still carries its tokens, one level up: the run reported a state it had
not measured.
