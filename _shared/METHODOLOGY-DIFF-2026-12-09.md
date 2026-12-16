# The methodology generator, and what the hand-written targets taught it

**What this is.** `scripts/target-methodology.py` generates a target's six files from one profile, and it refuses two
things that every lane writes by hand and nothing checks: a step with no kill, and a finding with no response. It was
proven the only way that counts - run against the Swisscom lane's own hand output from tonight, section by section, and
against the plans already in the tree.

## 1. What it generates, and from what

`_knowledge/targets/<slug>/PROFILE.json` is the input. The Swisscom profile used for the diff below is at
`_knowledge/targets/_examples/swisscom-PROFILE.json`, not at `_knowledge/targets/swisscom/`, because that path is what
`scripts/target-plan.py` reads to generate a programme's `ATTACK-PLAN.md`, and this estate has not taken Swisscom on as a
programme directory - the lane worked it in its own sandbox. A profile in the real location without a programme
directory reds `target-plan`; a worked example beside the tree does not. The generator writes `SCOPE.md`, `scope.json`,
`TARGET-MODEL.md`, `PLAN.md` and `CLASS-FIT.md` into `programmes/<slug>/`, and with `--attempts` one stub per step
carrying that step's outcomes written before the request. A cell the profile cannot fill says `UNMEASURED`; nothing is
inferred from another target, and a list whose entries are not carried in the profile prints `not carried` rather than a
hash of nothing.

## 2. The two refusals, and their proof

**R1 - a step cannot be written without its kill and its named outcomes.** The write side refuses to emit a step whose
`kill` is blank or which names fewer than two outcomes; the check side refuses an existing `PLAN.md` whose step block
carries no `kill:` or no `outcomes:` line. **R2 - a finding cannot be written without the response that produced it**,
on both sides the same way.

`python3 scripts/target-methodology.py --prove` runs five seeded cases and passes all five:

    prove R1 (no kill): refused - PLAN: step 'no kill' has no kill - a step with no condition that stops it is a request with an owner's name on it
    prove R1 (one outcome): refused - PLAN: step 'one outcome' names 1 outcome(s) - a step names at least two results before it runs, or its result cannot be told from noise
    prove R1 (check): refused - programmes/x/PLAN.md: step 1 carries no `kill:` line - R1
    prove R2 (no response): refused - finding: a finding carries no response - a finding with no response behind it is a guess with a date on it
    prove R2 (check): refused - programmes/x/findings/2026-12-09-1.md: finding 'the tenant boundary does not hold' has no `response:` line - R2
    prove clean: a plan step with kill+outcomes and a finding with its response both pass

**And the check side is not theoretical.** Run over the plans already in this tree it refuses 27 times, every one a
step that a lane wrote without a kill or without named outcomes:

    programmes/doit/PLAN.md: step 8 carries no `outcomes:` line - R1
    programmes/doit/PLAN.md: step 9 carries no `kill:` line - R1
    ... 27 problem(s) under programmes/

## 3. The diff against the Swisscom lane's hand output

The lane wrote its six files by hand tonight, in its own sandbox, and its `PLAN.md` carries the estate's step shape -
`lane:`, `out:`, `draws:`, `started:`, `ground:`, `class:`, `model:`, `where:`. The generator was run from a profile cut
from those files and diffed against them.

| File | Generated | Hand | Steps with `kill:` | Steps with `outcomes:` |
| --- | --- | --- | --- | --- |
| `SCOPE.md` | 64 lines | 179 lines | - | - |
| `scope.json` | 49 lines | not in the hand set I compared against | - | - |
| `TARGET-MODEL.md` | 66 lines | 233 lines | - | - |
| `PLAN.md` | 83 lines, 8 step blocks | 201 lines, 8 step blocks | **10 / 0** | **10 / 0** |
| `CLASS-FIT.md` | 37 lines | 71 lines | - | - |

**The one number that matters is the last pair.** Both plans carry eight steps. The generated one carries a `kill:` and
an `outcomes:` on every step; the hand one carries neither, on any of them. The discipline was there - each hand step
carries a `**BLOCKED AS WRITTEN**` line and each attempt file opens with its outcomes written before the request - but it
was in prose, so nothing could refuse it, and a lane that skipped it would have looked exactly the same.

## 4. Where the generator is behind the hand file, named rather than smoothed

1. **No section for what the enumeration found.** The hand `SCOPE.md` section 5 records the 133 entries walked and what
   resolved. The profile has no field for it, so the generator cannot emit it.
2. **No per-node services or privileged-surface sections.** Hand `TARGET-MODEL.md` sections 3 and 4. The generator has
   nodes, edges and hypotheses and stops there.
3. **No fact-step section.** Hand `PLAN.md` section 4 carries the F-numbered steps that establish a fact and the one
   decision the target waits on. The generator numbers only the testing steps.
4. **No owner-rule section in the plan.** Hand `PLAN.md` section 6 carries the AI-disclosure clause that binds the
   report. The generator's plan has no place for a rule that binds the output rather than the work.
5. **`CLASS-FIT.md` lacks the "pays well and nobody looks" section**, which is the one part of the hand file that turns
   the library's market column into a next move.
6. **The class rows are the profile's, not the library's.** The generator prints the rows the profile answers and
   `unmeasured` for the rest; it does not read the class index itself, so a class added to the library does not appear
   until a person answers it in the profile.

## 5. What is not landed, and why

`programmes/swisscom/` is not in the tree. The lane wrote its files into its own sandbox, so the estate holds no
Swisscom programme directory at all - that is the first thing the diff shows and it is not the generator's to fix. Landing
it needs `EXCLUSIONS.md` and `LIFECYCLE.md` beside the generated five (or an entry in `scripts/programme_files_allow.txt`
naming them as debt), and the index and registry regenerations that any new programme directory forces. That is a
decision about a target, not about the generator.

The generator is also not wired into the loop. It is proven by its own `--prove`, but a gate that runs nowhere is
`written-only` by this estate's own rule, and adding it changes the loop's gate count from 62 to 63. That is the next
call, and it is not taken here.

## 6. The generator's open list, in the order that would have cost a lane the most tonight

1. **Nowhere to put a rule that binds the report rather than the work.** Swisscom's rules reject unedited AI-generated
   reports by name and require the reporter to disclose AI use; the hand `PLAN.md` carries that as its section 6. A
   generated plan has no such slot, so it produces plans whose work is right and whose output cannot be filed at all.
   This is first because it is the only gap on the list that stops money rather than slowing it.
2. **No enumeration section.** Hand `SCOPE.md` section 5 records what the passive pass found - 43 bases, 703 names, 511
   resolving - and what it did not: the two largest blocks, 80 of the 133 entries. Without the slot, a generated scope
   record cannot say which half of the programme was never looked at, which is the difference between a scope record and
   a list of names.
3. **No per-node services or privileged-surface sections.** Hand `TARGET-MODEL.md` sections 3 and 4. A model with nodes
   and edges but no "what each service owns" and no "which surfaces are privileged" is a diagram, and the chains a lane
   builds come out of those two sections.
4. **No fact-step section and no place for the one decision the target waits on.** Hand `PLAN.md` section 4. A step that
   establishes a fact, and the single decision that unblocks the rest, are how a plan stays honest when it cannot run.
   The generator numbers testing steps only.
5. **Class rows come from the profile, not the library.** A class added to `_knowledge/classes/` does not appear in a
   generated `CLASS-FIT.md` until a person answers it in the profile, so the file can silently fall behind the library it
   is supposed to be asked against.
6. **No "pays well and nobody looks" section in `CLASS-FIT.md`.** The hand file's section 2 turns the library's market
   column into the next move; the generated one stops at the table.

## 7. The shortcut this generator invites, and why it is refused

**Eight stub attempts, generated because the plan named them.** The first version of `--attempts` wrote one skeleton per
step so that every `out:` path in a generated plan would exist. It red four gates at once - `run-register`,
`attempt-gate`, `target-analysis`, `lifecycle-rows` - and it was wrong for the reason the whole night was about: a file in
`attempts/` that says "not run" is a claim that an attempt exists. Eight of them read as eight attempts that happened.

The fix was to delete them, not to fill them in. A step whose attempt file is not in the tree now says so in a note rather
than in an `out:` path, and the tree went green on all five gates again. **The same rule applies to a kill written to
satisfy a gate:** a plan whose steps carry a kill because a checker wants one is the same defect in a new place, which is
why the live target's steps are left alone rather than filled in at the end of a night.
