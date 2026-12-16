# Patches: keeping a stage true, and the three ways a target ends

**Target file:** `_knowledge/METHOD.md` (owner: Method and target pipeline, so this patch is from its owner).
**From:** Method and target pipeline, 2026-12-07 19:06 EET, on main's instruction in the 19:00 coordination round.
**Commit message:** `method-lane: the landing step that keeps a stage true, and the three endings a target has`
**Why:** two defects came out of the round. A stage is true only on the day it is written, because nothing recompiles the
ledger or re-sets the stage when a programme's work lands. And the index cannot tell a rule closure from an unfinished
target, because both read as a mood word. Both fixes are text, and both belong in this file, which is where the stage
semantics already live.

## 1. The endings

anchor:  the paragraph beginning `**One target at a time, and a target ends one of two ways.**` in the section
         "Which stage a finding may be filed from"

replace: that paragraph with the text below.

```
**One target at a time, and a target ends one of three ways.** A lane works one target until it is filed, refused or
exhausted, and the index row carries the ending and the one fact that makes it that ending:

- **filed**: the submission, and its queue row.
- **refused**: the rule that refuses it and the message the rule came from, for example rule 55 and Telegram
  `70991793`.
- **exhausted**: the lane's own verdict and its time, for example okx at 15:45 on 2026-12-07.

A target waiting on something is not ended and stays the lane's open target. Its row names the one object or decision it
waits on (one customer field for superdrug F1, content read back from the dialled host for aiven valkey, whose question
it is for gitlab) and the target keeps its stage. "Paused", "parked", "closed" and "waiting on something" appear in no
row, because a reader cannot tell a rule closure from an unfinished target when the word is the same. The queue carries
one active row per lane and `scripts/ahead.py` refuses a second (`submissions/_QUEUE.md`, the `lane` column).
```

Note for the applier: blocked is deliberately not an ending. If a blocked target counted as ended, every waiting target
would free its lane to start a second one, and the one-target rule would stop meaning anything.

## 2. Keeping the stage true

anchor:  the heading `## Stop rules that already exist and are not changed here`

replace: insert the new section below immediately before that heading, and leave the heading and what follows it as they
are.

```
## Keeping the stage true

A stage is true only while the count behind it is current, and nothing in the estate recompiles a ledger or re-sets a
stage when a programme's work lands. This step runs in the landing routine, on the commit that touches a programme or its
target file. It sits here rather than in the routine's own file because it decides when a stage is true, and that is what
this file is for.

**Trigger.** Any commit touching `programmes/<target>/**` or `_knowledge/targets/<target>/PIPELINE.md`.

1. Recompile `programmes/<target>/LEDGER.json` with the existing compiler and stamp two fields: `compiled_at`, an ISO
   time plus the tree sha, and `source_commit`. A ledger carrying neither is uncompiled whatever its contents say, and
   its coverage numbers are not quoted.
2. Recompute the stage: the lowest stage in this file whose done-criterion is not met, from the ledger's counts and the
   stage table in the target's `PIPELINE.md`. The stage is computed, not chosen.
3. Where a stage cannot be recomputed because its count is missing (aiven today: `cells: null`, no grid), do not guess
   and do not leave the old stage standing silently. Write one change-log line, `stage unverified: <the missing count>`,
   keep the recorded stage, and name the programme lane that owes the count.
4. Regenerate the target's row in `programmes/_INDEX.md` from the ledger. A hand-typed coverage number in an index row is
   a defect, not a shortcut.
5. The step is done when the gate set returns 0 and three things agree: the `PIPELINE.md` stage line, the ledger's
   counts, and the index row. A disagreement that is not a written line means the step did not run.
```

Note for the applier: the trigger is a commit, not a schedule. A nightly recompile would hide the case this is meant to
catch, which is work landing and nobody noticing what it did to the stage.

## 3. What this patch does not touch

`programmes/_INDEX.md` (the lifecycle lane owns it, and item 4 above is the rule it applies in its own file),
`_knowledge/targets/**` (no change needed, the files already carry their counts), and the stop rules in section 4 of
`_shared/METHOD-LAYER.md`.
