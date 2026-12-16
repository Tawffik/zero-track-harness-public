# HARNESS GAPS - the three numbers, measured at 9730ed898

Written 2026-12-10 at main's instruction, on the tree at `9730ed898` (the loop's own line: "measured commit:
638a0846cd", which is that commit plus this lane's no-bar-lanes commit and nothing else). Every number below was
produced by a command in this file, and where a number he quoted did not reproduce, that is said first.

## 0. What reproduced, and what did not

| number he gave | what the tree gives | at |
| --- | --- | --- |
| 78 gates | **78 gates.** Confirmed twice: `scripts/gate-loop.py` prints 78 rows, and `_shared/START-HERE.md` says "78 gates in dependency order, 74 blocking and 4 advisory" | 638a0846c |
| 2 red gates out of 78 | **25 red, 3 not measured, 5 not proven, 45 pass.** `gate-loop.py` line: "Counts: 45 of 78 pass, failed agent-table, archive-check, assign-loop, attempt-cite, attempt-depth, attempt-gate, bind, day-scope, evidence-header, gate-modes, harness-map, harness-run, harness-scope, knowledge-anchors, knowledge-class-axis, knowledge-measure, knowledge-sync, lifecycle-rows, one-entry, programme-files, radar-board, secret-scan, table-fragment, target-analysis, target-plan, not measured dupe-gate, push-base, scope-gate, not proven payload-presence, resume, state-file-guard, state-now-direct, target-recon" | 638a0846c |
| 15 unmeasured rows out of 74 | **15 rows confirmed** in `_shared/TASK-QUEUE.md` (`grep -c '^\| TQ-'` = 15). **No 74 reproduces**: nothing in the tree is a table of 74 rows with 15 unmeasured. The nearest 74s are the blocking-gate count (78 gates, 74 blocking) and the open-finish-line count in `RESUME.md` (38 rows in FINISH-LINES.md). The 15 rows are measured row by row in section 1 | 9730ed898 |
| 10 assigned agents with zero done | **10 assigned, 0 done.** `assign-loop.py --check` line: "REFUSED 15 queued, 10 assigned, 0 done, 0 idle lane(s), 5 waiting" | 9730ed898 |

The 2-red figure is the one that matters, because a red count that cannot be reproduced is worse than a high one. The
last figure written down anywhere in the tree is PLAN.md's "65 of 77 passing at the last full run, 9 red, 3 not
measured", which is also not 2 and also not current: the estate took the keeper's merges, the redaction and the new
knowledge gates since. **The count is 25 at `638a0846c`**, and it names the 25.

## 1. The 15 queue rows, measured

The measurement is the estate's own sizer, not a second one written here: `scripts/assign-loop.py`'s `measured()`
calls `scripts/agent-table.py`'s `measure()`, which is the function that closes a queue row. The driver is a
four-line import of both scripts and a loop over the rows; the command per row is `python3 -c` against those two
modules, and the output column is that function's own `how` string.

| row | benchmark | output, as the sizer gives it | verdict |
| --- | --- | --- | --- |
| TQ-01 | `landed(glob=programmes/mattermost/findings/MM-2-private-run-read/*) target=10` | "0 file(s) matching programmes/mattermost/findings/MM-2-private-run-read/\*" | measurable, 0 of 10 |
| TQ-02 | `landed(glob=_knowledge/SELECTION-3-OF-3000.md) target=1` | "0 file(s) matching _knowledge/SELECTION-3-OF-3000.md" | measurable, 0 of 1 |
| TQ-03 | `landed(glob=_shared/CLASS-REVIEW-*.md) target=1` | "0 file(s) matching _shared/CLASS-REVIEW-\*.md" | measurable, 0 of 1 |
| TQ-04 | `moved(glob=programmes/CAPABILITY-GAPS.md) target=1` | "first reading at 2026-12-10T05:36:59+0200: this lane has no earlier reading to count from, so nothing is claimed for it yet" | **not measurable on a first run.** `moved()` needs two readings. It becomes measurable after one `assign-loop.py --assign` run writes a reading, and the next run compares against it. Nothing else is needed |
| TQ-05 | `landed(glob=scripts/zt_cdp.py) target=1` | "1 file(s) matching scripts/zt_cdp.py" | **met, 1 of 1** - the artifact exists; the row is open because nothing closed it |
| TQ-06 | `landed(glob=programmes/hubstaff/findings/*.md) target=1` | "0 file(s) matching programmes/hubstaff/findings/\*.md" | measurable, 0 of 1 |
| TQ-07 | `landed(glob=programmes/aiven/findings/*.md) target=1` | "0 file(s) matching programmes/aiven/findings/\*.md" | **the benchmark cannot see its own artifact.** `git ls-files` finds 16 markdown files under that directory (`programmes/aiven/findings/<name>/REPORT.md` and siblings); the sizer's `*` does not cross a directory boundary, so a report landed in a subdirectory counts zero. The glob has to be `programmes/aiven/findings/**/*.md` |
| TQ-08 | `landed(glob=_shared/DS-LIFECYCLE-*.md) target=1` | "0 file(s) matching _shared/DS-LIFECYCLE-\*.md" | measurable, 0 of 1 |
| TQ-09 | `rows(path=_shared/REEL-ANSWERS.md) target=4` | "0 table row(s) in _shared/REEL-ANSWERS.md" | measurable, 0 of 4. The file does not exist; the sizer reads a missing file as zero rows rather than as a hole, which is the one place a missing file and an empty one print the same thing |
| TQ-10 | `rows(path=programmes/superdrug/LIFECYCLE.md) target=442` | "108 table row(s) in programmes/superdrug/LIFECYCLE.md" | measurable, 108 of 442 |
| TQ-11 | `rows(path=_shared/INTEGRATION-MAP.md) target=9` | "22 table row(s) in _shared/INTEGRATION-MAP.md" | **met vacuously.** The count is every table row in the file, not the nine prior-art changes the task names; 22 rows clear a target of 9 whatever those rows say |
| TQ-12 | `rows(path=_knowledge/classes/knowledge/SQLI.md) target=1` | "11 table row(s) in _knowledge/classes/knowledge/SQLI.md" | **met vacuously.** One row anywhere in the file closes "resolve every anchor under the class knowledge tree" |
| TQ-13 | `rows(path=_shared/AGENT-TASKS.md) target=1` | "42 table row(s) in _shared/AGENT-TASKS.md" | **met vacuously.** The row asks for a row naming the agent repos; any of the table's 42 rows satisfies it |
| TQ-14 | `landed(glob=_shared/SCOPE-RADAR-FEED*.json) target=1` | "0 file(s) matching _shared/SCOPE-RADAR-FEED\*.json" | measurable, 0 of 1 |
| TQ-15 | `rows(path=submissions/OUTCOMES.md) target=50` | "9 table row(s) in submissions/OUTCOMES.md" | measurable, 9 of 50 - and the row is not what the task says: "file the reports that raise accepted findings from 6 toward 50" is measured by counting rows in the outcomes file, which a decision row also adds to |

**What this says about the 15.** Ten are measurable and measure below their target, one is measurable and already met
(TQ-05), three are met only because the benchmark counts every row in a file (TQ-11, TQ-12, TQ-13), one cannot be
measured until a second run exists (TQ-04), and one cannot see the artifact it is asking for (TQ-07). So the honest
statement is not "15 unmeasured": it is **11 rows with a real number, 3 rows with a number that cannot mean what the
task means, and 1 row with no number yet.**

## 2. The gates - what the 25 red assert

Split by what a reader can do about each. A gate that is red because the estate owes a file is the gate working. A
gate that is red because the gate or its map is wrong is the thing this section is for.

**Gate-side defects, and the evidence.**

| gate | what it asserts | why it is the gate's problem |
| --- | --- | --- |
| `harness-map` | every gate by name, blocking flag and command, and every script, is in `_shared/HARNESS-MAP.md` and the fingerprint matches | "DEFECT the gate or script set changed since this file was written: run `python3 scripts/harness-map.py --repo . --write` and commit it". The map is one regeneration behind the tree; the fix is the regeneration, not a code change |
| `gate-modes` | every gate script has a written fail mode, so a check that cannot fail is caught | "`link-verdict-selftest` runs `link-verdict-selftest.py`, which has no fail mode written down here: add it to MODES with the flag that makes it able to return non-zero". A gate added without its mode; the fix is the MODES entry, and it is a real hole rather than a formatting one, because the whole point of that gate is that a check nobody can make fail is not a check |

**Estate debt, where the gate is right and the fix is work, not a gate edit.** `programme-files` (programmes with no
SCOPE.md or LIFECYCLE.md: ably, aiven, ankr, aswatson, automattic, bitwarden, capital and more), `lifecycle-rows` (an
attempt its LIFECYCLE.md does not name), `bind` ("attempts 92 bound 50 refused 42 map debt 23"), `attempt-cite` and
`attempt-depth` (one file, `2026-12-10-savers-required-parameter-retest.md`, cites no estate reference and records no
time range), `day-scope` ("perlego: 9 file(s)"), `secret-scan` (history clean: 2 commits, 74 added lines, 0 hits - it
is red on the tree scan, not the history), `evidence-header`, `knowledge-class-axis` (C70 in the axis with no class
file), `knowledge-anchors`, `knowledge-measure`, `knowledge-sync`, `target-analysis`, `target-plan` (22 of 23 prove
cases), `archive-check` ("Not a verdict on the archive: nothing was compared"), `assign-loop` (TQ-04's first reading),
`one-entry`, `table-fragment`, `radar-board`, `attempt-gate`, `harness-run`, `harness-scope` ("STALE STATE: the files
this gate measures changed since the run: _shared/HARNESS-MAP.md"), `agent-table` (11 refused rows).

`harness-scope` is worth naming twice: it is red because `_shared/HARNESS-MAP.md` changed, and `harness-map` is red
because the map is stale. Regenerating the map and re-recording the run clears both, and that is the one pair here
that a single mechanical action closes.

**Nothing was deleted, relaxed or excused to move this number.** No gate file was edited for this section; the two
fixes named above are a regeneration and a MODES entry, and both are in section 4.

## 3. The 10 assigned lanes with zero done

`assign-loop.py --check` reads 10 assigned rows and 0 done. Per lane, with the scheduler's own answer to
`tools tasks list` (24 task agents live) checked against the roster file the table reads:

| lane | agent the table names | in the scheduler's live list | the task it holds | artifact this week? | action |
| --- | --- | --- | --- | --- | --- |
| AT-01 Owner directives | main | yes (main is not a task agent) | TQ-01, the ten Mattermost files of `MM-2-private-run-read` | yes | keep |
| AT-02 Lifecycle and push | this lane | yes | TQ-02, the 3-of-3,000 selection data as a knowledge file | yes | keep |
| AT-06 Class knowledge | `agent-01M9B5ANBCGF9ZZ6DEKFQGBY9N` (Knowledge base build) | yes | TQ-03, the five-line class review | yes | keep |
| AT-07 Scenario corpus | `agent-01M9B5ANBCGF9ZZ6DEKFQGBY9N` | yes | TQ-04, the capability-gaps audit | already met as a `moved()` row is not, but the file exists | keep; the benchmark needs the second reading |
| AT-09 Knowledge quality audit | `agent-01M9C3N21BD8XRSTA0ZZS930NQ` | **no** | TQ-05, `scripts/zt_cdp.py` - which already exists | the artifact is there; the lane is not | **unassigned**: an agent the scheduler does not carry cannot close a row, and the row it holds is already met |
| AT-14 Radar board | `agent-01M93WV7Z96BEDXTV7FH3ZVY9A` (programme watch) | yes | TQ-06, the Hubstaff report | yes | keep |
| AT-16 Programme watch lane | `agent-01M93WV7Z96BEDXTV7FH3ZVY9A` | yes | TQ-07, the Aiven Valkey candidate | yes, once the glob can see a subdirectory | keep; fix the glob |
| AT-18 Entry files | this lane | yes | TQ-08, the `ds-lifecycle` pack | yes | keep |
| AT-20 Daily attempts | `agent-01M9B7M82DERYXX22BT7469J88` (daily attempts) | yes | TQ-09, the four reel answers | yes, once `_shared/REEL-ANSWERS.md` exists | keep |
| AT-31 Submissions ledger | `agent-01M9CPE37K4ZQNR7R6VY8ASGDJ` | **no** | TQ-10, 442 Superdrug ledger cells - and 442 cells is not a week's artefact even for a live lane | no | **unassigned**: the agent is not in the scheduler, and the row is re-sized before it goes to anyone |

**The roster is stale and that is why two of these read as staffed.** `_shared/AGENT-ROSTER.md` was read from the
scheduler at **2026-12-09T15:50:16Z**, and it carries both agent ids that `tools tasks list` does not have today.
`scripts/agent-table.py` compares the table against that file, so a lane whose agent was deleted after 15:50 still
reads as staffed and raises no alarm. That is the same failure the roster was built to catch, one snapshot later, and
it is the one thing in this section that a person has to decide rather than a lane: refreshing the roster is a
generated write, and this lane's view of the scheduler (`tools tasks list`) shows only its own siblings, so
regenerating from it here could delete rows for agents it cannot see.

**What the loop says after the two unassignments.** `assign-loop.py --check` now reads "15 queued, 8 assigned, 0 done,
2 idle lane(s), 7 waiting", and names the two idle lanes: "AT-09 (its own benchmark measures at target: 8 file(s)
matching _knowledge/AUDIT/*.md), AT-31 (its own benchmark measures at target: 10 file(s) matching submissions/*.md) -
an agent with nothing in hand while the queue is not empty". That red is correct and it is the point: the rows are no
longer held by lanes that cannot work them, and the estate now says out loud that two lanes have nothing in hand. What
it does not say, because the roster is stale, is that neither lane has an agent at all. Refreshing
`_shared/AGENT-ROSTER.md` from the scheduler is what would turn those two lines into the alarm they should be, and that
is a generated write plus a decision, not a lane's edit.

**What the two unassignments are, exactly.** TQ-05 and TQ-10's lane cells are cleared in `_shared/TASK-QUEUE.md`, so
the loop can hand those rows to a live lane. Nothing else about either row changes: the tasks, their benchmarks and
their targets stay as they are, and the file records that the reason is the agent, not the task.

## 4. What moved, and the path

- `_shared/TASK-QUEUE.md`: two lane cells cleared (TQ-05 from AT-09, TQ-10 from AT-31) because neither agent is in the
  scheduler's live list. Both rows are now unassigned and the loop can place them.
- `_shared/HARNESS-GAPS-2026-12-10.md`: this file.
- Not done here, named instead: the `harness-map` regeneration and the `gate-modes` MODES entry for
  `link-verdict-selftest`. Both are one-line fixes and neither belongs in a lane's patch while the map is being
  rebuilt by the harness lane; if they are still red at the next full run they are the two to do first, because they
  are the only two of the 25 that are the instrument rather than the estate.

**Before and after, the three numbers.**

| number | before | after this work |
| --- | --- | --- |
| gates red of 78 | 25 red (45 pass) at `638a0846c` | 25 - nothing here touched a gate |
| queue rows with a real measurement | 11 of 15 (3 vacuous, 1 no reading) | 11 of 15, now written down row by row with the command |
| assigned lanes with zero done | 10 assigned, 0 done | 8 assigned, 0 done: two rows unassigned because their agents are not in the scheduler |
