# Patch: the audit's class column, re-run over 62 rows, 2026-12-08

You asked for the re-run. It is a row-by-row read of all sixty-two class rows, and it produced a finding about the
instrument as well as the number: the four buckets in section 2 have no cell for a row that names a concrete input but no
method and no path, and twenty-two of the sixty-two rows are in that shape. The patch adds a section 2a with the counts,
the ids in each bucket, the two rows that present an effect as a shape without saying so, and the borderline rows named so
a second reader can move one with a reason instead of re-reading the axis.

Read at HEAD on 2026-12-08, 23:00-23:10 EET. Not applied by the lane that wrote it.

```
file:      _knowledge/AUDIT/QUALITY-AUDIT.md
anchor:    ## 3. What has been measured
replace:   section 2a below, then this heading unchanged.
why:       the class column in section 2 was measured over 40 rows on 2026-12-07 and the axis is 62 rows at HEAD. Replacing
           the number without replacing the instrument would have produced a fifth number nobody could check; the buckets
           are stated, the ids are listed, and the weak calls are named.
```

## 2a - the class column, re-run over 62 rows (2026-12-08)

One reader's read of all sixty-two class rows at HEAD on 2026-12-08, using this section's two questions and its rule that
every row is read rather than pattern-matched. The instrument changed in one place, and the change is the finding: the four
columns above have no cell for a row that names an input but no method and no path, and twenty-two of the sixty-two rows
land there.

The questions, applied as written:

- **(i)** does the Shape cell give an HTTP method with a concrete path, or a concrete named input (a parameter, field,
  header, tool or operation) that a lane can put in a request without inventing anything;
- **(ii)** does it state what comes back when the precondition holds.

| Bucket | Rows | Ids |
| --- | --- | --- |
| HTTP method and path, plus the answer | 25 | C2, C5, C7, C8, C9, C10, C11, C14, C18, C19, C21, C22, C24, C26, C27, C36, C38, C39, C47, C48, C53, C54, C57, C60, C62 |
| A named input and the answer, no method or path | 21 | C1, C3, C4, C23, C28, C30, C31, C34, C35, C42, C43, C44, C45, C46, C49, C50, C51, C52, C55, C56, C61 |
| The answer only | 5 | C12, C25, C29, C33, C59 |
| A named input only | 1 | C58 |
| Neither | 10 | C6, C13, C15, C16, C17, C20, C32, C37, C40, C41 |

Against the four columns this section uses, that is **25 full triple, 0 method and path only, 5 response only, 10 neither**,
and **22 rows the four columns cannot hold**. The column above says 40 rows, 16 / 0 / 10 / 14.

**What moved, and why it is not only the row count.** At 62 rows the class axis is stronger than the 40-row column on every
count, and the gain is concentrated in C41 to C62, the rows added on 2026-12-07 and 2026-12-08: they carry an oracle in the
cell, which is what (ii) asks for. Twenty-one of the twenty-two rows outside the four columns name a concrete input (a tool
call, a field, a header, a payload) and no route, because the source published none. A lane can send those the moment it
finds the route on a target it holds; a count that files them under "neither" understates the axis, which is the reason the
fifth bucket exists.

**What stays true.** Ten rows cannot be sent from the row at all. Eight of them say so in the cell, in the words "no request
line is in the capture" (C6, C15, C16, C20, C32, C37, C40, C41). Two do not say so and should: C13 presents a campaign's
effect as a shape and C17 a study's success rate, and a reader who trusts either will look for a request that is not there.

**Where this read is weak, named.** This is one reader's judgement on one date, and the rows that a second reader might
place differently are these, so that moving one takes a reason rather than a re-read: C19 (the method and path come from an
action token, not a literal path), C35 (a payload in the body of "the protected route", with no path), C52 (a GraphQL
operation, not an HTTP path), C44, C45 and C46 (a tool call named, no HTTP surface), C23, C30 and C31 (a named input and no
route), C58 (a documented option and no request) and C59 (an oracle and no request).

