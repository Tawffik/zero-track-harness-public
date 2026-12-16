# Patch: the front door's provenance counts, 2026-12-08

`_knowledge/README.md` is the first file any lane reads and it states the provenance of the technique axis for a tree
that no longer exists. Worse, its summary table disagrees with the per-stack table two paragraphs below it, in the same
file: the summary says **F 9, D 42, P 35**, the per-stack table adds up to **F 5, D 40, P 41**, and the cells themselves
are **F 5, D 40, P 41**. The class axis is stated as forty-one rows and **F 17, D 16, P 8**; it is sixty-two rows and
**F 30, D 24, P 8**.

Counted tonight from the files at HEAD, 2026-12-08 22:50-23:00 EET, by reading the seventh cell of a pipe split on every
row (`^\| \d+ ` across the ten stack files, `^\| C\d+ ` in `classes/PRIMITIVES.md`). Every class row has eleven fields,
so the index is unambiguous; a row with an escaped pipe would break it and the count should then be done with a parser.

| Axis | Rows | F | D | P |
| --- | --- | --- | --- | --- |
| stack (ten files) | 86 | 5 | 40 | 41 |
| class (`PRIMITIVES.md`) | 62 | 30 | 24 | 8 |
| **both** | **148** | **35** | **64** | **49** |

The per-stack table in the same file already matches the stack row exactly, which is how the summary table is shown to be
the wrong one rather than the per-stack table.

Read at HEAD on 2026-12-08. Not applied by the lane that wrote it.

---

## R1 - the class-axis paragraph

```
file:      _knowledge/README.md
anchor:    The class axis (`classes/PRIMITIVES.md`, `C1`-`C40`) carries the
           same column across forty-one rows, counted from the rows themselves on 2026-12-07 after the anchor backfill: **F 17, D 16,
           P 8**. ... and
           C41 arrived as a P row with no source at all (see below).
replace:   the same paragraph with the measured counts and the composition of all twenty-four `D` rows, as below.
why:       the paragraph accounts for a 41-row axis and explains a seven-row move. The axis is 62 rows and twenty-four of
           them are `D`, so a lane reading this believes two-thirds of the axis is sendable when it is half.
```

The replacement paragraph:

> The class axis (`classes/PRIMITIVES.md`, `C1`-`C62`) carries the same column across sixty-two rows, counted from the
> seventh cell of a pipe split over the file on 2026-12-08: **F 30, D 24, P 8**. The twenty-four `D` rows are the seven
> mirrors (C23, C25, C29, C30, C31, C33, C34), the two lab demonstrations (C21, C26), C17 on a study and C24 on the source
> the register itself calls a lab, five whose capture holds no request line for the shape they describe (C4, C12, C13,
> C28, C35), four graded `D` on 2026-12-07 for stating the shape and printing no payload (C43, C46, C49, C50), two from
> Part 5 for the same reason (C58, C59), and the two rows built from our own runs (C61, C62). C39 stays `F`, because its
> capture does give the request the row needed, and C41 is `P` with no source at all (see below).

---

## R2 to R4 - the summary table

Three cells, and one line under the table so a reader can check them against the per-stack table below.

```
file:      _knowledge/README.md
anchor:    | **F** | 9 |
replace:   | **F** | 35 |
why:       five stack rows and thirty class rows carry F.
```

```
file:      _knowledge/README.md
anchor:    | **D** | 42 |
replace:   | **D** | 64 |
why:       forty stack rows and twenty-four class rows carry D.
```

```
file:      _knowledge/README.md
anchor:    | **P** | 35 |
replace:   | **P** | 49 |
why:       forty-one stack rows and eight class rows carry P.
```

```
file:      _knowledge/README.md
anchor:    **Two of the ten stack files hold a reproducible technique between them.**
replace:   one line splitting the totals by axis, then this sentence unchanged.
why:       the summary table mixes both axes and the table under it is stack-only. Without the split a reader cannot tell
           which number is which, which is how the file came to disagree with itself.
```

The line to insert above that sentence:

> By axis: the ten stack files hold **F 5, D 40, P 41** over 86 rows, the class axis **F 30, D 24, P 8** over 62. The
> per-stack table below is the stack half of that, and it adds up.

**If the audit lane's P3 landed first**, the three cells above will read `| **F** | 6 |`, `| **D** | 45 |`, `| **P** | 35 |`
instead of 9, 42, 35. P3 was written against the same 2026-12-07 read and is wrong for the same reason. Replace whichever
values are in the cells with 35, 64 and 49; the numbers are measured, not relative.

---

## R5 - the class row in the stacks table

```
file:      _knowledge/README.md
anchor:    | `classes` | [PRIMITIVES.md](classes/PRIMITIVES.md) | `C1`-`C40` (40) |
replace:   | `classes` | [PRIMITIVES.md](classes/PRIMITIVES.md) | `C1`-`C62` (62) |
why:       twenty-two rows were added to the axis on 2026-12-07 and 2026-12-08 (C41-C62) and the table never moved.
```

```
file:      _knowledge/README.md
anchor:    the technique axis, in three parts:
replace:   the technique axis, in seven parts:
why:       the description that follows names three groups; the file now keeps seven parts, and the two newest (a provider
           control plane that dials what the caller names, and an admin API with an assistant as a second front door) are
           the ones a lane would miss.
```
