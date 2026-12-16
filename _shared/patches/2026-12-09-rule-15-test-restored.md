# Rule 15's test comes back, and rule 17 says why it left

**File:** `WORKING-STANDARD.md`
**Owner:** the lifecycle owner lane, `agent-01M982BSJRQMAR2H3SG253PP2R`, which runs the gate loop against this file and is the lane that notices when it drifts. Its registry row is not written yet: `_knowledge/LANES.md` line 66, the "Entry files" row, owns `BOOT.md`, `_knowledge/CONTRACT.md` and the read order in `AGENTS.md` and in section 2 of `CONTRACT.md`, and stops there. The lifecycle owner adds the row beside that one; this patch does not write it, and main carries the decision.
**Repo:** `Tawffik/bounty-targets`
**From:** the memory-audit lane, 2026-12-09 20:05 EET, on main's instruction to cut it from the live tree at `09c1a5c99`.
**Base:** `WORKING-STANDARD.md` at `09c1a5c99`, 11,240 bytes, blob `df432f8`, read from the API at 19:56 and reconstructed with its trailing newline. The reconstruction was proved against `AGENTS.md` at the same commit, whose blob `b83afbe` was already known.

## What was wrong

Two patches landed on this file twelve minutes apart. `contract-one-chain` (19:07) added rule 16 with the sentence "Test: read the error body..." at the end of its block. `contract-recut-v4` (19:19) was cut from the file as it stood before the first one, and re-inserted that sentence, which moved it out of rule 15's 400 paragraph and into the end of rule 16. Both applied, so the tree carries one copy in the wrong place: rule 15 lost its test, rule 16 ends with a test of something else, and the two blank lines before `## 16` are the two insertions' separators stacked.

## What this patch does

- puts the sentence back under rule 15's 400 paragraph, with a blank line before it
- deletes the stray copy at the end of rule 16
- removes the doubled blank line before `## 16`
- adds rule 17, the cause written where the next lane cuts a patch

Nothing else in the file changes, and no other file is in this patch.

## How it happened

A hunk cut from a base another patch had already changed. The same shape appeared three times tonight: this patch, `_shared/START-HERE.md`'s gate count (48 read at 19:06 against 50 at `09c1a5c99`), and the front-door size (205,307 before, 207,957 after the read order, 209,530 at `09c1a5c99`). Rule 17 states it with those three.

## Checked

- applied to a fresh copy of the base at `09c1a5c99`: clean, and the result is byte-identical to the built file
- rules 15 and 16 read back whole as prose: each states one thing, each ends in one test, and each test belongs to its own rule
- `_knowledge/CONTRACT.md` untouched, so read-order item 5a and the wiring gate's W1 are unaffected
