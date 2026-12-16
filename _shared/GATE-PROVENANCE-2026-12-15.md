# Gate provenance: what an expected value IS here, and where each PASS row's came from

**Read this first, before any row.** A case in this artefact passes when three things hold: the control run exits 0,
the seeded run exits non-zero, and - in 12 of the 45 rows only - a literal appears in the seeded run's output. There
are **no numeric expected values anywhere**. A reader who assumes these gates work like a fixture with planted
answers will misread every row: nothing here can fail the way a fixture fails when it records the reader's own
numbers as the answer.

Written 2026-12-15 by the standoff target pick lane, after main asked for the provenance of the 45 PASS rows in
`gate-loop/1`. Instrument: `scripts/gate-loop.py` and `scripts/zt_selftest.py`. Tree: `f8e5bfcdd`. The loop was run
with `--pre-push`, which writes no state. Nothing here changed a gate.

## The counts, stated so they can be reconciled

At `f8e5bfcdd` the loop holds 67 rows: **45 PASS / 13 FAIL / 5 NOT-PROVEN / 4 NOT-MEASURED**. The five NOT-PROVEN are
`resume`, `findings-memory`, `verifier-count`, `recon-gate`, `lane-brief` - gates that ran, exited 0 and have no
seeded case. A set of 46/15/5/5 sums to 71 rows, which is a different list: a later commit, or `--all-gates` with the
suspended gates. The count moved with the tree; this classification is trusted to `f8e5bfcdd` and no further.

## The classes, and how each was established

| class | meaning | test applied |
| --- | --- | --- |
| 1 from the design | a rule, a spec, a hand-counted answer, a known-good artefact | the asserted literal appears in the rule corpus (`_shared/OWNER-RULES.md`, `_shared/HIS-RULINGS.md`, `WORKING-STANDARD.md`, `_knowledge/METHOD.md`, `CLAIMS.md`, `RULES.md`, `AGENTS.md`), or the case states a property of a fixture it built itself |
| 2 from the instrument | a run of the thing under test, with nothing independently established | the case lives in the gate it proves, or in the commit that introduced the gate, and/or asserts the gate's own output wording |
| 3 from a second implementation | an expectation computed independently | a case asserting a value produced by a second implementation of the same fact |
| UNKNOWN | provenance cannot be established | the case asserts no value at all, so there is nothing to trace |

Over the 45 PASS rows: **0 class 1, 31 class 2, 0 class 3, 14 UNKNOWN.**

No row is class 1, and that is measured, not judged: the rule corpus was searched for every literal any case
asserts and none of the 12 appears there. They are the gates' own sentences - `CLEAN`, `no refusals`, `past the
6-hour bar`, `REFUSED`, `DEFECTS`. The one partial exception is `programme-records`, whose first literal is
`programmes/demo`, the fixture the case itself built.

The 31 split two ways. Nineteen are proven by a case table that lives inside the gate it proves - 14 via `--prove`,
5 whose own argv is the case table. The other twelve assert the gate's own wording, so the case pins the
instrument's vocabulary rather than the rule.

## The headline

**33 of the 45 PASS rows assert no expected value at all.** Not a wrong one, not one taken from the instrument -
none. They require a clean control and a non-zero seeded exit and nothing else. This artefact mostly does not record
what correct looks like, so most of its rows cannot be a receipt and cannot be a test either.

**A case asserting an exit code cannot tell a correct comparison from a wrong one, so the gates with the most to get
wrong are the ones whose proof says least.**

## The one swallowed path, and the guard that closed it

`bounty-cadence` printed `no programmes/_INDEX.md - nothing to read, and that is not a pass` and then returned 0,
which `gate-loop` reads as PASS. Its own sentence and its exit code disagreed and the loop believed the exit code. It
returns 2 now, and `UNMEASURED_OK` names it so the loop records NOT-MEASURED rather than FAIL.

**A crash is not a refusal, and this is the proven instance.** A case passes when the seeded run exits non-zero, so a
gate that falls over on the planted defect counted as having refused it - the harness's failure becoming the case's
certificate. The judgement now reads the seeded run's output for a traceback, an argparse usage error, an `Errno` or
a command-not-found and refuses the case when it finds one, printing that line as the diagnosis.

The guard found a live one on its first run: **`knowledge-serve-json`**. It planted an undefined name in the tool's
own `--json` line, so its seeded outcome had always been a NameError - a crash, not a refusal - and the case had been
passing as a refusal since it was written. It is the case whose entire subject is a crash making `--json` useless,
and it was itself certified by a crash. The tool now validates its own document and refuses in its own words
(`knowledge-serve/1 REFUSED the --json document does not parse (...)`), the plant is a document that is well-formed
Python and invalid JSON, and the case asserts that refusal. No exemption list was left behind: an exemption list is
how a guard becomes a formality.

## The magnitude gap: no case pins the NUMBER a gate prints

Reading the plants shows the comparison gates mostly already seed a value that disagrees while both sides are
present - `registry-counts` plants a claimant claiming 17 lanes against the registry's own count, `record-claims`
plants a record naming a suspension the file does not carry, `knowledge-join` renames a status across claims so each
contradicts the row it cites. So the gap is not "no wrong-value cases". It is narrower and worse: a gate that detects
the disagreement and then computes the magnitude wrong passes every case it has, and those magnitudes are the numbers
quoted to the owner.

Six rows, in cost order, each needing a fixture whose answer is hand-counted and written into the case before the gate
is run:

| gate | the number it prints | what the case would seed |
| --- | --- | --- |
| `registry-counts` | lanes, tasks, rows | a synthetic registry holding a hand-counted 3 lanes and 2 tasks, plus six claimants that agree; then one claimant stating 4, refused by name |
| `measure` | accepted over submitted, resolved over hours | 5 attempts with 2 accepted, asserting "2 accepted over 5 submitted" |
| `bounty-cadence` | findings against live rows | an index with 3 live rows carrying a programme folder and 1 stale, asserting "1 finding(s) against 3 live row(s)" |
| `knowledge-join` | programmes, lifecycle rows, claims checked | 3 programmes, 4 rows, 2 claims, asserting "2 claim(s) checked" |
| `snapshot-shrink` | sources compared, rows before and after | a previous snapshot of 10 rows and a new one of 8, asserting both numbers |
| `radar-board` | ranked rows | 3 scope objects, asserting "3 ranked row(s)" rather than the phrase alone |

## What a hand-count on 2026-12-15 found

**Two hand-counted: `registry-counts` correct, `bounty-cadence` prints a subset as a total.** Both are recorded
below, because a file that lists only the wrong ones gives a false picture of how much is broken.

- **`registry-counts` is right.** An independent parse of `_shared/LANE-REGISTRY.md`'s two tables gives 72 lane rows and
  13 task rows, which is the 85 the file claims and the 72/13 the gate prints. No discrepancy.
- **`bounty-cadence` printed a subset as if it were a total.** It reported `2 finding(s) against 6 live row(s)`, while
  the index carries 45 `live` rows across its seven state tables. The gate only judges a live row whose entry names a
  `programmes/<slug>` folder, so 39 live rows were silently outside the number it printed. The arithmetic was not
  wrong; the total was. That is the estate's own "absence is not a value" shape, in the one sentence a reader quotes
  as the bounty's daily state. Main ruled the third option on 2026-12-15: name them as unjudged, do not judge them and
  do not turn the gap into a finding. The gate now prints `2 finding(s) against 6 live row(s) that carry a programme
  folder; 39 live row(s) not judged, because the entry names no programme folder`.

`registry-counts` now carries its magnitude as a case rather than as a note: `magnitude()` in the gate builds a
registry holding 3 lanes and 2 tasks - counted by hand from the fixture, not read off the output - with six claimants
that agree, asks the gate what it read, then makes one claimant state 4 and requires the defect to name both numbers.
It runs on every `--prove` pass. Its own seeded check: with the expectation changed to 4 lanes the case fails and the
gate exits 1, so the case can say no.

`snapshot-shrink` and `measure` now carry their magnitudes as cases too, both run on every `--prove` pass:

- `snapshot-shrink` builds three fixtures and states the counts by hand before the gate runs - 10 rows down to 9 is
  allowed because nine tenths is the line, 10 down to 8 is refused, and 10, 10 then 5 is refused by comparing the
  previous snapshot with the newest rather than the oldest. Each refusal has to name both counts.
- `measure` builds five attempts - holds, holds, dead, blocked with a reason, blocked with none - at 30 minutes each,
  one lead, three submitted rows and two accepted, and requires every number the counter returns to be the hand
  counted one: 5 attempts, 4 resolved, 1 open, 150 minutes, 2.5 hours, 1.6 chains per hour, 1 lead, 0.25 conversion,
  3 submitted, 2 accepted, 0.667. It passed first time, which is the counter's arithmetic confirmed rather than
  assumed.

Both were seeded to prove they can fail: inverting the snapshot-shrink expectation makes it refuse a nine-tenths
snapshot, and expecting 5 resolved where the fixture holds 4 makes the measure case fail with "resolved is 4 where
the fixture says 5".

**`knowledge-join` was hand-counted and is right by its own definition, and its label now prints the denominator.**
`scripts/knowledge_join.py` counts a lifecycle row only when the row sits in section 2 or 7 AND its status cell starts
with a word from the programme's own vocabulary. Counted that way aiven holds 12, which is the number the gate printed;
counted as every numbered row in those two sections it holds 18, and counted as every numbered row in the file it holds
27, because section 2b carries 9 more and the join does not read it. So the arithmetic was correct and the label was
the same shape as `bounty-cadence`: `12 lifecycle row(s)` read as the programme's total. Main's ruling - print both
numbers, change the label and not the count - is in: the gate now prints `aiven: 12 of 18 row(s)` and
`3 programme(s), 86 of 96 lifecycle row(s) carry a vocabulary status`. The 9 rows in section 2b are still outside both
numbers, and that is now visible as a gap between 96 and the file's 117 numbered rows rather than hidden inside a total.

**`radar-board` now proves its counts too.** The fixture holds four scope pages, one of them a duplicate of another,
and one programme folder with no scope page at all; counted from that description the board must print 3 ranked, 0 on
their face, 0 named and not ranked and 1 with no scope page. A board that ranked the duplicate twice would print 4 and
one that dropped the gap would print 0, so both directions are pinned. The fixture builds its own account files rather
than copying the estate's, because a case whose stage is a copy of a live tree fails for reasons it did not plant.
Seeded: expecting 4 ranked makes it fail with `it printed (3, 0, 0, 1) where the fixture states (4, 0, 0, 1)`.

**`bounty-cadence` and `knowledge-join` close the six.** `bounty-cadence`'s fixture holds four live rows, three naming
a programme folder and one naming none, plus a parked row that names one; it must print `3 finding(s) against 3 live
row(s) that carry a programme folder; 1 live row(s) not judged` - which pins the unjudged count that was missing until
today. `knowledge-join`'s fixture holds two numbered rows, one carrying a vocabulary status and one not, and one claim
that matches its row; it must print `1 of 2 lifecycle row(s) carry a vocabulary status, 1 claim(s) checked`, and when
the claim's status is changed the same fixture must produce a `DISAGREE`.

All six magnitude cases now run on every loop pass through `--prove`, and each has been shown to fail when its
expectation is wrong. One thing to know when reading the gate sheet: five of the six still carry the tag `proven: its seeded case in
scripts/zt_selftest.py`, because the proof map takes its answer from the selftest when the selftest has a case for that
gate, and the magnitude case runs beside it in the same `--prove` argv. The tag names the older evidence; the newer case
still runs and still fails the gate. Only `registry-counts`, which has no selftest case, shows `--prove` in the column.

What that buys is narrow and worth stating: it pins the arithmetic of four gates against answers
counted by hand. It does not make the other 41 rows any more proven than they were.

## What this file does not do

It does not say the gates are wrong. It says which greens are proven, which are receipts, and which record nothing at
all - and that the next instrument to be trusted should be able to answer, for every row, what its expected value was
and who counted it.
