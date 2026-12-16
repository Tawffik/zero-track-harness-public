# Three patches for the GAPS/K37 counts

**Repo:** `Tawffik/bounty-targets`

**From:** Lifecycle and push, 2026-12-07 15:24 EET, on main's instruction, after `_knowledge/GAPS.md` landed
at 9e905c09 (K1-K10 with close conditions, K37 added, three notes, K11-K36 left free).

**Correction, 2026-12-07 17:52:** this line cited `bc630da4`, which is not a commit in this repository or in any
other one we own; `_knowledge/GAPS.md` was added by 9e905c09. The wrong hash came from the report, not from git, and
`scripts/sha-cite.py` now reads every commit citation in these notes back from git so it cannot be repeated here.

**Status, later on 2026-12-07: applied, by the lifecycle lane on the owners' behalf**, in the commit that carries this
line, because the owner lanes were working their own queues and five files still told a reader the gap file holds ten
ids. The five references landed are listed one by one, with their owners, in
`2026-12-07-gaps-k37-references-applied.md`. Two corrections to what is written below: patch 1's anchor does not occur
in the file (the line reads `` `K1`-`K10` ``, not `K1-K10`), and patch 3's D7/D9 part is a judgement about the attach
table rather than a stale range, so it stayed with the System map lane - which decided it and sent its own text, applied
the same afternoon. Both are marked in place.

## 1. `_knowledge/README.md` - the GAPS row (owner: Class axis)

anchor:  the GAPS row in the id-range table, where it reads `` `K1`-`K10` `` - corrected 2026-12-07: this line was
         written as `K1-K10`, which does not occur in the file, so the patch could not be applied as written
replace: `K1-K10 and K37`
why:     GAPS.md now carries K37 for the stored-value identifier; the range table would otherwise say the
         file holds ten ids.

## 2. `_knowledge/classes/PRIMITIVES.md` - C41 Result cell (owner: Class axis)

anchor:  `recorded as a gap in GAPS.md`
replace: `recorded as K37 in GAPS.md`
why:     the gap now has an id, and a cell that names the file but not the id cannot be cited.

## 3. `programmes/superdrug/SYSTEM-MAP.md` - line 427's ten-item list, and D7/D9 (owner: System map)

anchor:  the ten-item gap list at line 427, and the D7 row at line 503 and D9 at 505
replace: line 427, applied: the range becomes `` `K1`-`K10` `` plus `K37` for the stored-value identifier, and
         "ten-item" goes with it. D7 and D9 were offered here and not applied, because the attach table is a claim
         about what attaches: the System map lane decided them itself and they landed later the same day as that
         lane's own patch, with its own text, which is not this file's
why:     K37 is the stored-value identifier gap. The range is a fact about the gap file and landed. Whether D7 and D9
         attach to K37 is a claim about the attach table, which is the system map lane's judgement, so it stays with
         that lane rather than being settled here.

## Count correction carried with these

The headline for idea coverage is **30**, not 17: 39 keys exist, 30 hold one or two entries, and 17 is the row
count of a table in the scenario README. Main's brief said seventeen and the lane corrected it. K37 claims no
ranking, which is correct - the C5 chain is JOINT-PLAN's ranking of its own five chains and C5 is not among
them, so no ranking is added here.
