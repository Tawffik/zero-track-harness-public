# Lane output, measured 2026-12-16 00:45 EET

**What this is.** The estate's table of lanes sorted by what each one landed, not by how much it reported.
Main's ruling, 2026-12-16 00:39: a lane is judged by what it landed.

**Landed** counts two things, both verified against a repository rather than taken from a report:

1. a commit in one of six repos whose subject line is the subject the lane's own `git commit` command carried
   (`bounty-targets`, `BugBountyCI`, `scope-data`, `zero-track-harness`, `web-security-lab`, `bounty-estate`, all
   branches, read at origin on 2026-12-16 00:40 EET);
2. a verdict the lane reported on a specific master: a report containing a verdict word and a commit id that
   resolves in one of those six repos.

**What is not landed, by that ruling:** a report, a plan, a summary, a sheet that lives only in a workspace, a
'still investigating'. This is why the reports column is kept beside landed and not instead of it: 649
reports for 16 commits is the disease in one row, and a quiet lane that lands four things is not the problem.

**The instrument, and how to re-run it.** The transcript counts come from `tools observations sql` over
`chat_events` per `agent_id`: a bash call is a row whose rendered text starts `Tool: bash`; reports are those
containing `agent_message send`; commit commands are those containing `git commit`. The landed column comes from
matching those commit subjects and verdict commit ids against `git log --all` in the six repos. A lane that
committed in a repository outside those six, or whose commit subject was edited after the fact, is undercounted
here, so **landed is a lower bound**. Three commit subjects match no commit in any of the six repos and are
named at the end rather than silently dropped.

## The table, sorted by what landed

| landed | commits | verdicts | bash calls | reports | wake | last landed | lane |
|---:|---:|---:|---:|---:|---:|---|---|
| 28 | 22 | 6 | 668 | 36 | 0 | 15 Dec 23:51 | ep1 voice takes |
| 17 | 16 | 1 | 573 | 14 | 2 | 16 Dec 00:36 | The series: every episode to passing |
| 17 | 0 | 17 | 921 | 25 | 1 | 16 Dec 00:39 | Bug bounty: permanent |
| 16 | 8 | 8 | 14,059 | 650 | 1 | 16 Dec 00:04 | Re-cut Ep 7-9 |
| 14 | 0 | 14 | 16,139 | 634 | 0 | 16 Dec 00:30 | Web series production Ep0-1 |
| 13 | 0 | 13 | 462 | 11 | 2 | 16 Dec 00:39 | harness first measured run |
| 10 | 6 | 4 | 548 | 13 | 0 | 15 Dec 21:30 | Citation verifier |
| 9 | 3 | 6 | 7,268 | 478 | 1 | 15 Dec 21:25 | Mechanism episodes s1 s2 s3 s7 s8 s14 |
| 8 | 0 | 8 | 3,973 | 143 | 1 | 15 Dec 23:29 | Series lane E: Ep2 Ep3 Ep10 (continued) |
| 7 | 0 | 7 | 280 | 6 | 0 | 16 Dec 00:07 | Five error classes: make them refusable |
| 6 | 0 | 6 | 6,560 | 386 | 0 | 15 Dec 21:47 | Series lane C: Ep5 |
| 5 | 0 | 5 | 274 | 6 | 0 | 15 Dec 23:46 | The eight blocked modules |
| 0 | 0 | 0 | 12 | 3 | 0 | - | Instinct-to-Instinct |
| 0 | 0 | 0 | 92 | 7 | 0 | - | Add email-normalisation ATO skill |
| 0 | 0 | 0 | 145 | 7 | 0 | - | Find the Mechanism publisher |
| 0 | 0 | 0 | 186 | 4 | 0 | - | Take down video 5jf6vdJxnJk |
| 0 | 0 | 0 | 238 | 13 | 1 | - | new-programme watcher |
| 0 | 0 | 0 | 245 | 7 | 1 | - | asset-delta |
| 0 | 0 | 0 | 252 | 13 | 0 | - | MES hunt from his kit |
| 0 | 0 | 0 | 348 | 38 | 1 | - | Proactive value creation |
| 0 | 0 | 0 | 384 | 72 | 0 | - | Agent mail notification manager |

**Totals.** 150 landed (of which 55 commits and 95 verdicts on a specific master), 53,627 bash calls, 2,566 reports,
across 21 lanes. 9 lanes hold a wake, 12 do not.

## What the sort changes

- **Nine lanes landed nothing at all:** Instinct-to-Instinct, Add email-normalisation ATO skill, Find the Mechanism publisher, Take down video 5jf6vdJxnJk, new-programme watcher, asset-delta, MES hunt from his kit, Proactive value creation, Agent mail notification manager. Every one of them reported; none of them changed a file or a
  target's measured state. Three of them are the class main named: `new-programme watcher` (238 calls, 13
  reports), `asset-delta` (245 calls, 7), and `MES hunt from his kit` (252 calls, 13). A watcher that reports a
  new programme and does not add it to the record is a watcher whose finding dies in a chat.
- **The harness lane has 0 commits and 13 landed results.** Its verdicts on specific masters are real landed
  results and they are why it is not at the bottom; but every one of them lives in a sheet outside the repo, so
  the next lane re-derives it. That is the four-unreproducible-episodes defect in the lane main has just made
  permanent.
- **The two loudest lanes are not the top.** `Re-cut Ep 7-9` spent 14,059 calls and 650 reports on 16 landed;
  `Web series production Ep0-1` spent 16,139 calls and 634 reports on 14 landed, none of them a commit that
  could be matched to a repo. `ep1 voice takes` tops the table with 28 landed on 668 calls.
- **No wake is not a proxy for idle.** `Citation verifier` (10 landed, 548 calls, no wake) outranks four
  wake-holding lanes, and two of the nine zero-landed lanes hold a wake.

## Under-measured, named rather than dropped

- Commit commands whose subject matches no commit in the six repos: `series/ep5: the verdict of record for
  b6af5144, from a full-deck run, ...` and `citations: the repo-qualified form, so the verifier resolves them
  and a reader ...` (twice). Either the commit was never pushed, or it lives in a repository outside the six.
  That is a fact to chase, not a rounding error: an unpushed commit is work that does not exist for the next lane.
- Lanes that ran `git commit` but matched no commit at all: `Web series production Ep0-1` (13 commit commands,
  0 matched), `Bug bounty: permanent` (1, 0), `Five error classes: make them refusable` (1, 0). The first is the
  large one: 13 commits issued on 2026-12-13 in `~/work/labN/security-lab`, none of which can be found in that
  repository's history today.

## Record defects fixed in the same commit as this measurement

1. **The freshness column was the stale thing.** 35 rows carried `checked against the roster 2026-12-12` while
   the roster in the tree was 2026-12-15. Fixed by refreshing both photographs from the live scheduler in one
   run (`scripts/agents.py --tasks <json> --write`, `scripts/agent-table.py --roster-from <json> --write`, then
   the table write), which re-checks each row's agent against the scheduler's own answer and stamps the day of
   the check: `predates the roster` now counts 0 and 24 rows carry 2026-12-15. **Five rows could not be
   re-stamped** - AT-41 aiven surface, AT-53 hubstaff api, AT-55 paying programme, AT-63 aiven object sweep,
   AT-67 agents room - because the agent each names is not in the scheduler's answer at all. The instrument
   refuses to date a check it cannot make, which is correct and is why those five still read 2026-12-12: they
   need an owner, not a date.
2. **AT-02's benchmark cell said `at least 19 table rows, one per lane` without saying which table.** It now
   names its subject and both counts: `_knowledge/LANES.md` holds 264 table lines and this table holds 62 lane
   rows, so the threshold is met. The old cell could not be checked by anyone, which is the same defect as
   being wrong.
3. **`scripts/agent-table.py` printed `MISSED` for rows it could not see.** The six cloudinary stages (AT-44,
   AT-45, AT-46, AT-47, AT-50, AT-58) have never carried a file matching their own pattern, so the instrument
   cannot measure them: not a pass and not a zero. Those rows now print `UNSEEN`, the summary names the hole
   with its size (`UNSEEN 6 of 62 row(s)`), and selftest case T pins both directions - a row that cannot be
   measured must never print `met` and must never print `MISSED`.

## Gates, by whether anything has been shown to make them refuse

Measured 2026-12-16 00:55 EET with `scripts/zt_selftest.py --repo . --json` joined to the gate list in
`scripts/gate-loop.py`. A gate is counted as proven only when a named seeded case turned it red.

| class | count | what it means |
|---|---:|---|
| gate entries in `gate-loop.py` | 111 | 24 are suspended by `_shared/GATE-SUSPENDED.txt`, so 87 run on a push |
| proven by a named seeded case | 51 | a planted defect in `zt_selftest`'s record made the gate refuse, and the record names the defect |
| proven, but the seed is not named in the record | 1 | `attempt-verdict`: `seeded: null` with `refused: true`. The control passed and the seeded run refused, so a case ran; the record does not say which |
| proven by their own `--prove` case table | 32 | the gate runs its planted cases inside itself on every push, so a pass is the proof. The proof map read only `zt_selftest`'s document and recorded all 32 as `UNPROVEN: no seeded case`. Two of the 32 (`map-ids`, `agent-table`) also sit in the control-red class below, so they stay unmeasurable until that debt clears |
| planted, but the control is already red | 8 | `map-ids`, `rulings-rows`, `attempt-gate`, `gate-modes`, `secret-scan`, `knowledge-anchors`, `agent-table`, `agent-alarms`. Control and seeded run both exit 1, so a refusal cannot be told from the gate's own standing red |
| no proof of any kind | 27 | no seeded case in `zt_selftest`, no `--prove` in the gate's argv: `start-here`, `resume`, `state-now-direct`, `state-now-stamp`, `state-facts`, `heard-stamp`, `findings-memory`, `recon-gate`, `lane-brief`, `skill-receipt`, `rulings-rows`, `attempt-gate`, `gate-modes`, `harness-run-selftest`, `scope-authority-selftest`, `zt-evidence-seam-selftest`, `link-verdict-selftest`, `scope-selftest`, `scope-verdict-selftest`, `scope-gate-selftest`, `r8-idle-programme`, `assign-loop`, `secret-scan`, `knowledge-anchors`, `state-now`, `agent-alarms`, `attempt-cite` |

The 32 in the fourth row are the largest correction to the numbers in main's message, and the cause is one lookup:
`proof_map()` reads `zt_selftest.py --json`, which carries the cases that suite plants, and knows nothing about the
cases each gate runs for itself. `gate-loop.py` now records a gate's own `--prove` run as its proof, guarded by the
gate's exit code - a gate whose cases stop holding is red and records nothing - and `--prove-self-proof` pins both
directions in four cases (`4 of 4 case(s) behaved`).

Two counts here differ from the numbers main quoted (86 gates, 75 proven, 9 with no case, 2 unmeasurable, 4
never refused), and the difference is the tree rather than the method: `gate-loop.py` carries 111 entries today,
25 more than the state file main read, because lanes added gates during the night. The unmeasurable class grew from
2 to 8 for a reason worth naming: `agent-table` and `agent-alarms` joined it when the lane table went to 55
refusals, so their clean run is now red by standing debt, and a seeded run against them proves nothing.

There is no per-lane version of this column: nothing in the tree maps a gate to the lane that owns it, so a lane
column would be invented. The mapping that does exist is gate -> script (in `GATES`) and script -> lane (in the
mechanism cells of `_shared/AGENT-TASKS.md`), and joining those two is the next measurement rather than this one.

Also found while wiring: four gates run scripts that have no fail mode written down in `gate-modes.py` -
`zt-evidence-seam-selftest`, `timeline-band`, `master-hash`, `counts-reconcile` - so `gate-modes` reports 4 defects
at origin today. That is a pre-existing red, not a new one.
