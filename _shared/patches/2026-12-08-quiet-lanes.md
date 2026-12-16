# Patches for the two quiet lanes, 2026-12-08

Both lanes are past their alarm window: Class axis last wrote 2026-12-07 14:59, Knowledge quality audit 2026-12-07 15:14.
Neither file was stale in the sense of being untouched while nothing moved. Both are stale because the tree moved under
them today and their numbers describe the tree as it was at 15:03 on 2026-12-07. Each patch below is a measurement, taken
tonight at HEAD, with the command that produced it, so the lane can re-run it rather than take my word.

Read at HEAD on 2026-12-08 between 18:10 and 18:20 EET. Nothing here was applied by the lane that wrote it.

---

## P1 - to the Class axis lane: `_knowledge/classes/PRIMITIVES.md`

### P1a - the header contradicts itself about when C62 landed

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    Both changes landed on 2026-12-07, which is why the parts do not run in id order after Part 4.
replace:   The two additions landed a day apart, `C61` on 2026-12-07 and `C62` on 2026-12-08, which is why the parts do
           not run in id order after Part 4.
why:       the same sentence says C62 was "added on 2026-12-08" and then that both changes landed on 2026-12-07. A reader
           taking the date from the second clause dates the row a day early, and the row's own `Tested against` cell says
           2026-12-08.
```

### P1b - the Provenance summary disagrees with the cells it summarises

Measured tonight over the 62 rows, `awk -F'|' '/^\| C[0-9]+ /{...}'` reading the Provenance cell: **F 30, D 24, P 8**.

The file says **F 29, D 12, P 8** across sixty-one rows, which is 49 of 61 rows accounted for, and then a composition
sentence that accounts for thirteen of the `D` rows. Twenty-four rows carry `D`. The eleven the sentence does not cover
are C4, C12, C13, C17, C24, C28, C35, C43, C46, C49, C50, and five of those eleven (C4, C12, C13, C28, C35) give no
reason for the grade in their `Source` cell at all.

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    Counted from the rows themselves on 2026-12-07: **F 29, D 12, P 8** across sixty-one rows. ... and prints no payload.
replace:   Counted from the rows themselves on 2026-12-08, cell by cell: **F 30, D 24, P 8** across sixty-two rows. The
           composition sentence this paragraph carried on 2026-12-07 accounted for thirteen of the twenty-four `D` rows.
           The eleven it did not account for are C4, C12, C13, C17, C24, C28, C35, C43, C46, C49 and C50; five of them
           (C4, C12, C13, C28, C35) give no reason for the grade in the `Source` cell, which is a defect in the row rather
           than in the summary. Seven `M` rows are among the twenty-four: C23, C25, C29, C30, C31, C33 and C34.
           Second-handedness stays in the `Source` cell where it was; this column does not replace it, and a row can be F
           and still carry an `M` only if someone reads the original and removes the mark.
why:       a lane that trusts the summary will read the axis as two-thirds `F` when it is a half, and the five rows with a
           `D` and no stated reason are invisible until the summary is rewritten beside them.
```

### P1c - "nothing in this file was produced by a request to a target" is no longer true

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    Nothing in this file was produced by a request to a target.
replace:   Sixty of the sixty-two rows were not produced by a request to a target. `C61` and `C62` were, on our own
           infrastructure, and their `Tested against` and `Result` cells say what came back.
why:       C61 landed 2026-12-07 from the aiven run and C62 on 2026-12-08 from the Shopify run; both name a target and a
           date in the cell. The sentence now tells a reader that no row here rests on a run of ours, which is the
           opposite of what two rows say, and it is the first sentence anyone reads about provenance.
```

### P1d - the axis has no pointer to the nine class files that landed today

`_knowledge/classes/knowledge/` holds nine class files, an index and a measure page, written tonight and landed with the
twelve `X64`-`X75` register rows and their captures. No row and no paragraph in this file mentions them: `grep -c` for
`knowledge/`, `SQLI.md`, `SSRF.md`, `INDEX.md` and `MEASURE.md` over `PRIMITIVES.md` returns 0. So the axis that a lane
reads to pick a technique does not know where the falsifier and the first request for that technique now live, which is
the half of rule 61's loop the files were built for.

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    ## Evidence at a glance
replace:   ## The class files that carry the requests

Nine files under `knowledge/` hold, per class, the falsifier that closes it, the requests that took results in published
work with their anchors, the difference between what paid and what did not, and where the class is reached on a stack
this estate has mapped. Load `knowledge/INDEX.md` before the first request on a target; it is the one-screen index.

| File | The `C` rows it names | What it adds to this axis |
| --- | --- | --- |
| `knowledge/SQLI.md` | C53 | the sort-parameter control, and the identifier-position `SLEEP` that closes the class |
| `knowledge/SSRF.md` | C46, C61 | the listener-first order, and the uniform-refusal close |
| `knowledge/IDOR-ADMIN.md` | C34, C47, C48, C52, C59 | the two-account same-minute control |
| `knowledge/INJECTION-FAMILY.md` | C54, C56, C57, C58 | the engine's arithmetic probe before any delimiter |
| `knowledge/REQUEST-SMUGGLING.md` | C14, C15 | the probe pair, and the single-code close |
| `knowledge/CACHE-DESYNC.md` | C9, C10, C11 | the stored copy before the cache claim |
| `knowledge/BUSINESS-LOGIC.md` | C21, C34 | the legitimate run recorded as a number first |
| `knowledge/MASS-ASSIGNMENT.md` | C21 | one field, then a re-read from a fresh session |
| `knowledge/RACE-CONDITIONS.md` | C33 | the sequential control before the concurrent run |

A row here says the technique exists and where it was seen. A class file says how to end it on a route and what evidence
counts. Neither replaces the other, and an attempt that cites this axis without the class file is the loop left open.

## Evidence at a glance
why:       the nine files are the reason this axis exists and a lane cannot find them from it. The `C` column is what each
           file itself names, not a claim that the class is only those rows.
```

---

## P2 - to the Knowledge quality audit lane: `_knowledge/AUDIT/QUALITY-AUDIT.md`

The audit's numbers were measured at 15:03-15:05 on 2026-12-07 over 126 rows and 135 register keys. Tonight the tree holds
148 rows and 177 keys, plus a subtree the audit has never seen. The audit is the file other lanes quote when they want to
know how well grounded the library is, so a stale denominator in it is worse than no number: it reads as measured.

Measured tonight, with the commands named so the lane can repeat them:

| The audit says | At HEAD, 2026-12-08 | How it was counted |
| --- | --- | --- |
| Primitive rows 126 (86 stack, 40 class) | **148 (86 stack, 62 class)** | table rows matching `^\| \d+ ` in the ten stack files and `^\| C\d+ ` in `classes/PRIMITIVES.md` |
| Source register 135 (`S1`-`S97`, `X1`-`X38`) | **177 (`S1`-`S100`, `X1`-`X77`)** | table rows matching `^\| (S|X)\d+ \|` in `sources/SOURCES.md` |
| Measurements 32 with a target and date | **34** (stack 32 unchanged, class 2) | rows whose `Tested against` cell is not `-`: C61 (aiven api.aiven.io, 2026-12-07) and C62 (0xtefa-h1-test.myshopify.com, 2026-12-08) are the two new ones, so the audit's class contribution of zero is now two |
| Section 2, class column: 40 rows, 16 full triple | stale by 22 rows | the same section's test has not been re-run over C41-C62 |

```
file:      _knowledge/AUDIT/QUALITY-AUDIT.md
anchor:    ## Re-check at HEAD
replace:   ## Re-check at HEAD, 2026-12-08 18:10-18:20

The second re-check, a day after the first. Four denominators moved and one whole subtree appeared, so sections 1, 2 and
the counts in "What was read" describe a tree that no longer exists and must not be quoted until they are re-run.

| Item | 2026-12-07 15:05 | 2026-12-08 18:20 |
| --- | --- | --- |
| Primitive rows | 126 (86 stack, 40 class) | 148 (86 stack, 62 class) |
| Source register | 135 (`S1`-`S97`, `X1`-`X38`) | 177 (`S1`-`S100`, `X1`-`X77`) |
| Rows with a target and a date | 32 | 34 (C61, C62) |
| Class files with a falsifier and anchored requests | none | nine, under `classes/knowledge/` |

What appeared: `_knowledge/classes/knowledge/` - nine class files, `INDEX.md` and `MEASURE.md`, 41 shape rows and 46
anchors, every anchor resolving, `scripts/knowledge-lint.py --gate` reporting L1 to L9 at zero. It is the first tree
written to the Shape-anchor spec in section 6.1, so the audit's next run measures it with the same three tests rather
than exempting it, and its `Tested against` cells are blank on purpose: no lane has measured a class against a target we
hold since the files were written.

Closed on this re-check: the four class rows the anchor lint flags when their captures are absent (C42, C44, C45, C51)
are clean when the captures are present - L5 returns 0 over the class axis once `X39`, `X40`, `X43`, `X44`, `X45` and
`X51` are in the checkout. There is no defect there and nobody should spend a pass on it.

Open, and found by this re-check: `classes/PRIMITIVES.md` summarises its own Provenance column as F 29, D 12, P 8 over
sixty-one rows; the cells hold F 30, D 24, P 8 over sixty-two. Eleven `D` rows are unaccounted for by the summary, and
five of those (C4, C12, C13, C28, C35) state no reason for the grade. A patch is with the class axis lane.

What this re-check does not do: it does not re-read sections 1 to 5 row by row, so their counts, percentages and the
`F`/`D`/`P` cross-tab are stale rather than corrected. It measures the new subtree's gate result, not its content.

## Re-check at HEAD, 2026-12-07 15:03-15:05
why:       the audit is quoted as a measurement, and every denominator in it is now 22 rows and 42 keys short. The new
           subtree is the first thing written to the audit's own spec, so leaving it out of scope is the one omission the
           audit cannot make.
```

---

## What this does not fix

The bar itself. Both lanes are agents with their own cadence, and a file written by someone else tonight makes the row
read current without making the lane current. If the estate wants a 24-hour guarantee on either axis, the guarantee has
to come from that lane's agent running, or from a scheduled task that wakes it; a patch from a neighbouring lane is a
measurement, not a heartbeat.
