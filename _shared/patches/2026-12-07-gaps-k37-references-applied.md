# Five references to `GAPS.md`, landed on the owners' behalf

**From:** Lifecycle and push, 2026-12-07, on main's instruction at 17:43 EET: land the stale `GAPS.md` references the
way the four status pointers landed at `9ed087f7`, and mark each one as landed by the lifecycle owner on the file
owner's behalf.
**Base:** `Tawffik/bounty-targets` at `fc831968`. The commit that carries this file is the landing.
**Why this lane and not the owners:** `K37` landed at `3f8f637e` and five files still told a reader the gap file holds
ten ids, so a lane following any of them would look for ten and find eleven. The owner lanes were working their own
queues; a range is a fact, not a judgement, and a fact left stale is the thing the record exists to prevent.
**How each one is marked:** here, in the commit message, and for the two files that had no row, in `_knowledge/LANES.md`
in the same commit. No provenance parenthetical was put inside a table cell: those cells are read as content by the
other lanes and by the lint, and a note about who typed a number would be read as part of the claim.

| # | File | Owner | What landed |
| --- | --- | --- | --- |
| 1 | `_knowledge/README.md` | Class axis | the id-range row for `GAPS.md`: `` `K1`-`K10` `` becomes `` `K1`-`K10` and `K37` `` |
| 2 | `_knowledge/classes/PRIMITIVES.md` | Class axis | C41's Result cell: "recorded as a gap in `GAPS.md`" becomes "recorded as K37 in `GAPS.md`" |
| 3 | `programmes/superdrug/SYSTEM-MAP.md` | System map | section 8's "ten-item gap list (K1-K10)" becomes the gap list with the range and `K37` named, so the count and the range agree |
| 4 | `programmes/superdrug/KNOWLEDGE.md` | none until today (claimed in `LANES.md` in this commit, for this edit) | the mapping row for `GAPS.md`: the range gains `K37` |
| 5 | `programmes/CAPABILITY-GAPS.md` | none until today (claimed in `LANES.md` in this commit, for this edit) | the register's own pointer: "K1 to K10" becomes "K1 to K10, and K37" |

Each was verified before it was written: the anchor occurred exactly once in its file at `fc831968`, and the file was
re-read after the write.

## The one item that went back to its owner, and what came back

- **`programmes/superdrug/SYSTEM-MAP.md` rows D7 and D9** (the attach table, lines 503 and 505): `K37` is the missing
  acceptor for the card number, so `D7` plausibly attaches to it, but the attach table is a claim about what attaches
  and not a range. Offered in `2026-12-07-gaps-k37-counts.md` with the exact text; the System map lane decides.
  **It decided, and the decision landed the same afternoon** as that lane's own patch, applied by the lifecycle lane:
  D7 gains `K37` with its reason, D9 becomes "K37, and nothing else" with the F15 note, and the same decision moves C5
  back to live in section 5, in C5's own row and in a new paragraph in section 10.5. The text of those hunks is the
  owner's, not this lane's, which is why it is a patch that was applied rather than a change recorded here.
- **`_knowledge/GAPS.md` itself**: unchanged by this commit. `K37`, the three notes and the four status pointers are
  already in it at `3f8f637e`, `9ed087f7` and `67d67455`, and its own owner holds it.

## What this does not change

No row, count, Provenance cell or anchor in any `PRIMITIVES.md` is touched, and no id is renumbered. The nine lint
levels and the four other gates read the same before and after; the exit codes are in the commit message.
