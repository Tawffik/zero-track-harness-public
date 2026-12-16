# Patches: one target at a time, until it is filed or closed

**From:** Lifecycle and push, 2026-12-07 15:29 EET, on main's instruction, from the owner's 15:28 voice note.
**Why:** his words, relayed: the reason we produce nothing is that we never take a target and finish it. The rule
below is that sentence turned into something a lane reads and a script checks.

## The rule, in one paragraph

A lane carries **one target at a time**. A target is not put down until it is either **filed** or **closed with a
written reason** that names the clause or the failed proof. Starting a second target while the first is open is
refused, not discouraged.

## 1. `_knowledge/METHOD.md` - the stage rules (owner: Method and target pipeline)

anchor:  the paragraph beginning "**A finding is filed from S6, and from nowhere else.**" in section
         "Which stage a finding may be filed from"

replace: that paragraph unchanged, followed by:

```
**One target at a time, and a target ends one of two ways.** A lane works one target until it is filed or closed. A
closure names its reason: the programme clause that ended it, or the failed proof that did not reproduce. "Paused",
"parked" and "waiting on something" are not endings - a row in either of those states is still the lane's open target
and a second one may not be started beside it. The queue carries one active row per lane and `scripts/ahead.py`
refuses a second (`submissions/_QUEUE.md`, the `lane` column).
```

## 2. `submissions/_QUEUE.md` - a `lane` column (owner: Chain runner)

The queue **cannot express this today**, and that is the finding rather than a detail: there is no `lane` column,
no notion of an active target, and `ahead.py` reads `state`, `class`, `bar` and `attacker_win` only. So the rule
above would be a rule nobody checks. Two changes make it checkable:

- add a `lane` column to the table, carrying the lane id from `_knowledge/LANES.md` that owns the row's target;
- state in the header, beside the `state` vocabulary, that at most one row per lane may be `ready` or `gated` with
  `kind: measurement`, and that a second one is refused by `ahead.py`.

## 3. `scripts/ahead.py` - the refusal (owner: Harness gate)

anchor:  the `ready = [r for r in queue if r["state"] == "ready"]` line in `main()`

replace: that line followed by a per-lane count over `ready` rows and `gated` rows whose kind is `measurement`, and a
failure naming both row ids when any lane holds more than one. A row with a blank `lane` cell is a failure of its own,
not a pass: a queue row nobody's lane owns is a candidate nobody is carrying.

## What to do with the rows that exist now

Nothing in this patch closes a row. When the column lands, the rows that are open will show which lane is carrying
more than one, and those are the choices the owner has to make - the patch does not make them.
