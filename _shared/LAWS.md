# LAWS.md - his eight rules first, then the twelve laws, each with the incident that produced it

**What this is.** His eight rules, then twelve laws we derived from our own defects. Each derived law is checkable and
names the incident that made it, with the date and the record it is in. A law with no incident behind it is deleted from this file: an estate that
keeps rules it cannot trace to something that happened is keeping decoration.

**Why it exists.** On 2026-12-15 at 12:05 the owner asked how we stop repeating that day. The answer was that these
rules already existed - in messages from main to individual lanes. A message reaches the lane it was sent to and no
other, and a lane's context resets, so a rule that lives in a message is a rule that expires. They move into the
repository, and `scripts/lane-brief.py` prints them by name before a lane starts work, so a lane meets them at the
moment it is about to do something rather than in a document it never opens.

**How it is used.** Every lane reads this file at the top of its brief, and `scripts/lane-brief.py` prints his eight
rules before the twelve laws. Of the derived laws, two are machine-checkable and built (9 and 11); the rest are held by a
lane reading them, which is weaker than a check, and four of his eight say "nothing yet" under *Enforced by* rather than
pretending. That list is the work: R8 first.

---

# HIS RULES

**These come first.** Every law below this line was derived by us from our own defects. These eight were stated by the
owner, and until 2026-12-15 not one of them was in this file - which is why lanes kept saying the opposite of them hours
later. A lane reads these before it reads anything else in this file, and before it decides anything at all.

**R1. Submission route, payout method and payment are not ours.** Do not spend a minute on how a report gets filed, how
money arrives, or which rail it travels. Our job is strong findings that are not duplicates.
*Enforced by:* nothing machine-checkable; it is a boundary a lane holds. A brief that asks a filing question has broken it.

**R2. GitHub first, always.** Nothing counts as done unless it is on GitHub. We must not be the ones who forget to push.
*Enforced by:* the gate's `committer-gate` and `pushed-ref-clean`, and the whole afternoon of 2026-12-15, when ten pieces
of real work existed nowhere a reader could reach.

**R3. Small problems get solved, not escalated.** Two months of targets were held open on registration and identity
questions that were never his to decide.
*Enforced by:* law 6 below, which says the same thing from the lane's side.

**R4. One target at a time, depth rather than attempt count.** A target is not closed until the finding is verified and
packaged.
*Enforced by:* nothing yet. The lane table counts lanes, not depth, and a count of attempts is not a count of findings.

**R5. Free model routes only, until we have made money.** We spend on AI when there is income, not before.
*Enforced by:* `Tawffik/ARTEX`'s pool, which is free and cardless by construction, and by `paid_usd=0` in the ledger.

**R6. No decision from memory.** Every choice is grounded in a measured source; when a source cannot settle it, say it
is unknown rather than picking the plausible one.
*Enforced by:* laws 1, 2 and 4 below - a number names its artefact, absence is never a value, and a check must be seen
to fail.

**R7. A finding that is not filed is worth zero.** Filed within 24 hours or deleted.
*Enforced by:* nothing yet. The ledger records what was filed; nothing compares a finding's age to 24 hours.

**R8. DO NOT OPEN A NEW PROGRAMME, TOOL OR PLAN WHILE THE CURRENT ONE IS UNFINISHED.** This is the rule the estate breaks
most often and the one he is angriest about. A new lane, a new tool, a new plan document, a new repository - each one is
a second thing in flight, and the first thing is then finished by nobody. If the current work is not finished, the answer
to "shall we also..." is no. Finish, then start.
*Enforced by:* nothing yet, and it is the first check worth building: an open programme with an unfinished stage that
gains a new lane is the shape to detect.

---

## Law 1. A check must be seen to fail before it is trusted, and must not take its expected value from the same instrument that produces its measured value.

**The check.** Two questions asked of any case, in this order. Does it fail when the thing it checks is broken - not
"does it pass now"? And: was the value it compares against produced by something other than the thing under test?
A case that answers "no" to either is a line of YAML, not a test, whatever its colour.

**Incidents**

- **2026-12-15 - 33 of the 45 PASS rows in `gate-loop/1` assert no expected value at all.** Not a wrong one, not one
  taken from the instrument: none. They require a clean control, a non-zero seeded exit and nothing else, so they
  cannot fail the way a fixture fails. Over those 45 rows: 0 class-1 expectations (from a design, a rule, a hand
  count), 31 taken from the instrument, 14 that assert nothing. `_shared/GATE-PROVENANCE-2026-12-15.md`, measured at
  tree `f8e5bfcdd`.
- **2026-12-15 - `knowledge-serve-json` was certified by the crash it exists to catch.** Its seeded case planted an
  undefined name, so the seeded run was a `NameError` - a crash, not a refusal - and the case had been passing as a
  refusal since it was written. The case whose whole subject is a crash making `--json` useless was itself certified
  by a crash. Same record.
- **2026-12-15 - `bounty-cadence` printed "that is not a pass" and returned 0**, and the loop believed the exit code.
  A gate's sentence and its exit code disagreed and the exit code won. Same record.
- **2026-12-15 - four of the fifteen checks in the live gate had no case in any suite**, so four checks could not
  have been seen to fail because nothing tried to make them. `zero-track-harness`, `gates/live-gate`.
- **2026-12-15 - the hold check was more permissive than the standard it implements**: the standard's bar and the
  check's default disagreed, and the check won. Landed as payload B, `gates/live-gate/gate.py` `bae579be`.
- **2026-12-15 - the null exemption leaned on another check's output, and then on a loader that had deleted its
  input**, so an exemption that never saw a declaration read as an exemption that found nothing to exempt. Landed as
  payload D, `gates/live-gate/checks.py` `ea3c76b7`, `gate.py` `05c87822`.
- **2026-12-15 - the sync figure was computed from a mark the same plan placed**, so the measurement and its
  expected value came from one instrument and could only agree. Landed as payload A, `gates/live-gate/sync.py`
  `d59dbb12`.
- **2026-12-14 - an assertion that passed on 0 + 500.** The padding assertion tested that head plus tail equalled
  500 ms, and passed on a file with no head. `series/STATE.md` (written 2026-12-14 13:40 EET) carries the corrected
  form: the first audible sample at sample 4800, the last at 7200 from the end.

**The test, when it is built.** At the suite level: every check named in the gate's registry has at least one case
that fails without it. A registry row with no such case is a check nobody has seen fail.

---

## Law 2. Every number names the artefact and its version.

**The check.** A number in a report, a sheet or a document is checkable only if the reader can name the file it came
from and the version of the instrument that produced it. A number without both is a claim about the person who wrote
it, not about the world. The test: take any figure in the estate's records and try to reach its artefact and its
version. If you cannot, the figure is not evidence.

**Incidents**

- **2026-12-14 - a master was assembled with two voices in it, and another master disagreed with its own spec by 37
  frames.** Neither was checkable from any repository: every claim about a master lived in one lane's workspace, and
  a file in one lane's workspace is invisible to every other lane. `series/STATE.md` was written that afternoon to
  make each claim carry the file it was read from, and to call a claim unread when nobody has read one.
- **2026-12-14 - ep05 was recorded as coming from the 13 December pack, and was not.** It had been rendered in that
  morning's Achird session, uniformly wrong-voice rather than mixed. `series/STATE.md`.
- **ep7 was delivered and never sync-gated, and was then found 740 ms out.** A delivered artefact with no gate
  number at all is not "unverified", it is a number nobody produced. Recorded in the series lanes' reports to main
  and the series todo's updates; the date is in those reports.
- **ep5 was gated for an hour with yesterday's narration in the file and today's in the plan.** The gate ran, exited
  clean and measured the wrong artefact, which is worse than not running: it produced a number. Same records.
- **ep0's v45 bed is unmeasurable because its row-to-wav map was never recorded.** The audio exists; the mapping from
  a row to a file does not, so no figure can be attached to it. Same records.
- **an architecture document counted 86 proven where 15 produce anything.** The count was of things that exist, in a
  document whose subject was things that work. Same records.

**The test.** Not machine-checkable as written: "names the artefact and its version" cannot be decided by a program
without knowing which number in a sentence is a measurement. This one is prose, and the discipline is that a lane
that writes a number writes the path and the version beside it or writes "no artefact".

---

## Law 3. Every constant cites its source or says it is a judgement.

**The check.** Open the constant. Its comment either names the thing that fixes the value - a standard's clause, a
measured artefact, a vendor's published number - or it says, in words, that the number is a judgement and who made
it. A constant with neither is a number that arrived from nowhere, and the next lane will carry it somewhere else.

**Incidents**

- **2026-12-15 - `offset_tol 0.04` was the clip-trim margin carried one field over.** The 40 ms margin belongs to
  clip trimming (`docs/LIVE-STANDARD.md`: "clip trim | -45 dB, 40 ms margin"), and it was sitting in the live gate as
  the tolerance for narration sync offsets, where it means nothing. `zero-track-harness`, `gates/live-gate/gate.py`.
- **2026-12-15 - `--hold-change` documented a default that no line of code read.** The help text named a value; the
  argument took its default from elsewhere. A documented constant that nothing reads is a claim about the
  instrument made by the instrument. Same tree.
- **2026-12-15 - a docstring's "26 hosts" was the sum of three programmes' whole probe sets, not the forbidden
  ones.** The number looked like a measurement of what a scope row forbids and was a count of something else
  entirely; it is not reproducible from the scope data. `_shared/FETCH-SCOPE-EXPOSURE-2026-12-15.md`, section on the
  26.

**The test, when it is built.** A constant with no citation and no judgement marker in its comment. The marker is a
word the check can find; a constant that cites nothing and says nothing fails it.

---

## Law 4. Absence is never a value. No evidence is NOT_MEASURED, never PASS. A crash is not a refusal.

**The check.** For every verdict the estate prints, ask what it prints when the thing did not run. If "did not run"
and "ran and found nothing" print the same word, the verdict is not reporting: it is a shape. The test: a row with
zero evidence cannot be PASS, and a stage that deliberately does not run has its own word.

**Incidents**

- **2026-12-15 - NOT_RUN, UNMEASURED, REVIEW and SKIPPED lines were silently dropped by a parser**, so a stage that
  said it had not run vanished from the summary and the summary read clean. `_shared/GATE-PROVENANCE-2026-12-15.md`.
- **2026-12-15 - `knowledge-serve-json` was certified by the crash it was supposed to catch** (see law 1). The
  general form: a non-zero exit is not a refusal, and a harness that accepts one as a refusal has made its own
  failure into a certificate.
- **2026-12-15 - `registry.py` read `none` as live and certified nine dead lanes** from a 12 December photograph of
  `_shared/AGENT-TASKS.md`. An absent scheduler row became a live lane, and the certificate was the absence itself.
  The same reading left 28 `none` cells in the task table counting as live until the registry was fixed.

**The test, when it is built.** At the gate's verdicts: a verdict row whose evidence count is zero must not be PASS.

---

## Law 5. A deliverable is evidenced anywhere it can be, not only in a repository.

**The check.** Before saying a thing was never done, look in all five places it can be: the repositories, Drive, the
Files the owner can open, the delivered link in the observation record, and the todo's own update log. A search of
one place is a statement about that place, not about the work. The test: a "never done" claim names the five places
it looked, or it is not a claim.

**Incidents**

- **2026-12-15 - the month ledger's first pass reported the Laplace exam pack as never done.** It had looked at the
  repositories and a scratch directory that empties between runs. The pack had been on Drive since 14 December. The
  work existed; the search was the defect.

**The five places.** Repositories. Drive. Files. The delivered link in the observation record. The todo's own update
log. A claim that a deliverable does not exist is a claim about all five, and it costs one search of each.

**The test.** Not machine-checkable as written: a program cannot tell a "never done" claim from any other sentence,
and cannot search five stores whose shapes differ. This one is prose.

---

**A rule the artefact cannot enforce on itself is a wish until something outside it acts.** The production standard
(`docs/LIVE-STANDARD.md`, 335,393 B, sha256 `aef7fadf...`) carries in its own header the rule that a canonical document
lives in a repository. It spent the day in a lane's `/downloads`, was attached twice, and reached the repository only in
commit `2c030714b` - one commit, this afternoon. Until that commit the rule was decoration, and the document was one
rebuilt box away from existing nowhere. It survived because a person acted, not because it said so about itself. Keep the
register beside it for the same reason: it is the provenance the standard's rules came from, it is 43,739 bytes, and
tonight it exists only in a download folder.

**A claim with no file and no literal is a claim nothing checks.** On 2026-12-15 a lane's commit message said a
docstring "now says" the corrected figure, named no file and no literal, and `scripts/message-claim.py` refused the push
until the message carried a `Claims:` block with `claim: <path> :: <literal>` for every addition. The message had been
written the way reports are written, and that is the point: a report that says a file "now says" something is making the
same unchecked claim, and only the commit had a program standing in front of it. When a report asserts an addition, name
the path and quote the literal. A sentence that cannot be quoted back from the file was not verified.

---

## Law 6. A lane solves the problems it meets. What reaches the owner is a decision only he can make, or a result.

**The check.** A report or a close either carries a result or names a decision that is his alone. "Blocked on signup"
is neither, and neither is "waiting on an account". A registration wall, a missing credential, a page that will not
load, an account that has to be created, a number a form demands - these are the lane's work, and a lane that hands
them back has handed back the job it was given. Two addresses are his and either is used when a target wants an
account: `tawfiksoleman77@gmail.com` and `kerollussoleman2@gmail.com`. Exhaust the routes before calling anything a
wall. If there is genuinely no route after all of them have been tried, close the target with the reason written
down and take the next one: a closed target with its reason is a result, and a target held open on a wall is a queue
that never moves.

**Incidents**

- **2026-12-15 - two months of targets held open on registration and identity questions that were never his to
  decide.** They queued behind a form and stayed queued, one after another, each waiting for a person who had already
  said what he wanted: the work done. His words, 2026-12-15 12:09: these small problems, solve them yourselves, do not
  come back to me with them.

**The test.** Not machine-checkable as written: a program cannot tell a wall from a decision, and a lane that writes
"blocked on signup" and a lane that writes "his call whether to accept the terms" are the same sentence to a parser.
This one is prose, and the honest enforcement is that a lane reading it knows which of the two it is holding.

---

## Law 7. A sentence two programs read is an interface.

**The check.** Before rewording any sentence another program parses, grep for the other readers and name them in the
commit message. The cost is one grep. The cost of skipping it is a gate reading a sentence it can no longer parse,
which looks exactly like a gate with nothing to prove.

**Incidents**

- **2026-12-15, about an hour before this law was written - a count line with two readers.** `knowledge_join.py`'s
  count line was reworded so it printed the denominator, and `scripts/knowledge-join-gate.py` was updated with it.
  `scripts/zt_selftest.py` parses the same sentence with its own regex and was not updated, so it found no programme
  to plant against, exited without printing its document, and every gate that reads the proof map went NOT-PROVEN -
  50 of them where 45 had been PASS. Main was degraded for about a minute and nothing failed, because an unproven
  gate cannot block a push, and that is the correct rule.

**This is the third instance of one family in a single day**, and three in a day is what makes it a law rather than
an anecdote: a gate that printed "not a pass" and returned 0, so the loop read the exit code instead of the
sentence; "6 live row(s)" read as the total when it was a subset of the table; and now a count line whose second
reader was a regex in another program.

**The test.** Not machine-checkable as written: a program cannot tell which sentences another program parses, and a
grep is not a checker. This one is prose, and the discipline is one grep before the reword.

---

## Law 8. A new check runs over everything in hand before its first result is quoted.

**The check.** A check's first number is a hypothesis about the check, not a finding about its subject. Before a first
result is quoted, the check runs over every artefact in hand - every deck, every payload, every record it can reach -
and the sweep carries at least one case expected to fail and one expected to pass. If a number moves when the sweep
widens, that number belongs to the check and not to the deck.

**Incidents**

- **2026-12-15 - a new declaration-continuity check reported that seven of one card's eight line numbers were too low,
  when six were.** One card, one run, one number quoted. It took a sweep over four decks and six payloads to find out
  that the seventh was the check's own arithmetic and not the deck's. The same sweep produced the case the check
  exists for: a card whose excerpt elides a blank line and keeps counting - a defect that is invisible without the
  check, and invisible to the check on its own, because a check cannot find its own blind spot by looking harder at
  one artefact.

**The test.** Not machine-checkable as written: a program cannot tell whether a sweep covered "everything in hand",
and the one part it could check - that a new check's first run names at least one case expected to fail and one
expected to pass - is not built. This one is prose, and the discipline is one sweep before the first number is
quoted.

---

## Law 9. A test that builds its own input proves the reader, not the loader.

**The check.** A test that constructs the dict it then reads proves the function and never the path. The proof that a
field arrives is a test that reads a real payload file through the real loader and asserts the field is there. A green
on a dict you built yourself is not evidence about a payload.

**Incidents**

- **2026-12-15 - four fields, declared in a payload, written to the file, and invisible to every reader that asked for
  them.** A line-number reader that accepted only strings and saw nothing in a list of objects; a drawn record the
  loader kept and no reader consulted; a per-frame time that arrived and was dropped one level down; and a commit and
  repo pair the loader filed into its own empty-field scan. Each was found by a reader returning nothing on data that
  existed - none was found by a unit test, because every test built the dict it then read. Four times in one day, and
  the same shape every time: the data arrived correctly and a reader could not see it.

**The test, and it is built.** `gates/live-gate/test_loaders_real_files.py` in `zero-track-harness`, landed `6f812bb`:
eleven cases that write a payload file in the shape a real deck writes and assert a field came out of the real loader,
plus the rule itself - any function that parses a path is a loader, and a loader with no such case fails the suite by
name. Seen to fail before it was trusted: removing the frames case makes the rule fail and name `gate.frames_meta`.
One exemption carries its reason in the open (`gate.run_episode` is the episode runner, covered end to end), because
an exemption has to be a sentence somebody writes.

---

## Law 10. Keep the verdict, report the doubt.

**The check.** An instruction that can be read two ways does not license a change of meaning. Report the result under
the rule that is in force, and put the doubt beside it in the same message with the number attached. When a sentence is
ambiguous, the verdict stays and the question travels with the number.

**Incidents**

- **2026-12-15 - a ruling said "report intervals rather than failing a row", which was about the form of the report,
  and was read as an instruction to change a verdict.** A failing check was flipped to NOT_MEASURED, and the offer to
  flip it back was made in the same breath. An undo button does not make a silent change of meaning safe, because the
  undo only works if someone notices - and the person who would have noticed was reading a number, not a change.

**The test.** Not machine-checkable as written: a program cannot tell whether an instruction was ambiguous or whether a
lane resolved it in the wrong direction. This one is prose, and the discipline is the sentence itself: the verdict
stays and the question travels with the number.

## Law 11. A surface that cannot distinguish "nothing happened" from "I could not see" reports the second as the first.

**The check.** Before you read a zero, an empty list or a green tick, ask what the instrument prints when it is blind.
If that is the same thing it prints when it looked and found nothing, the reading is not evidence. The repair is never
a better reader: it is making the instrument able to say which of the two happened, and printing it where the number is.

**The three shapes it takes.**

1. **A swallowed exit code.** `timeout 300 tool || true`: the tool is killed at its cap, `|| true` eats the 124, and
   the step reports success. The tolerance is right; erasing the difference is not.
2. **A silent command.** `curl -s` on a 302 prints nothing, so a take shows the command and not its result, and a dead
   cookie jar reads exactly like a server that said no.
3. **A dropped field.** A loader that drops a scalar `drawn` string makes the drawn-text check report "no drawn record
   available" on every deck ever judged - an absence the loader created, reported as a property of the subject.

**Incidents**

- **2026-12-15 - three commits reported as landed, and they were only in one clone.** `git push -q ... | tail -1` printed
  nothing on rejection, and silence was read as success, so three commits were reported to main with hashes that existed
  nowhere but the working box. The next `git reset --hard origin/main` discarded them from the branch; the reflog still had
  them, which is luck and not process. The rule: a commit hash is not landed until the remote answers for it - read the
  commit API or the remote ref, never the local repo and never the exit code of a piped command. The estate already has
  the wrapper that does this (`scripts/push.py`: it gates, checks the base is the remote tip, and its exit status is the
  verdict, written after the same failure on 2026-12-09). The gap is not the mechanism, it is that the wrapper is optional
  and a lane can type `git push` instead - which is "a switch nobody can reach" with the poles reversed.

- **2026-12-15 - the dormant pass, and the missing key that read as a measurement.** Fifty programmes were being declared
  dormant. The rule said to except any programme with a submission still pending, so the pass counted
  `counts.submissions` out of each `programmes/<p>/LEDGER.json`. Those files have no such key at all, so every programme
  counted zero and the pass reported "no programme carries a pending submission" as a measured all-clear - while Zoho
  carried four rows reading "Open; bounty Pending" since 2026-11-30 and Perlego two reports with a January deadline. A
  count whose field is absent returns the same value as a count of nothing, and only reading the file shows the
  difference. The estate's submissions ledger is `submissions/LEDGER.md`; the programme ledgers never carried a count.

- **2026-12-15 - BugBountyCI step 40, run 49539146847.** CloudFail ran exactly 300 seconds, its own cap, was killed at
  the wall, `|| true` swallowed the 124, and GitHub recorded SUCCESS. A reader of that run concludes cloud origin
  discovery found nothing; it never completed one query. Fixed the same day: `bb_timeout` records OK / FAILED /
  ABORTED before behaving exactly like `timeout`, all 25 bounded calls go through it, and the Phase Failure Gate
  prints the ABORTED count - `BugBountyCI` `b7700a9`.
- **2026-12-15 - the series lane's terminal takes.** `curl -s` printing nothing on a 302, so a take showed a command
  and not its result.
- **2026-12-15 - the gate's loader.** A scalar `drawn` string dropped, so the drawn-text check reported "no drawn
  record available" on every deck, an absence it created and reported as a property of the subject.

Three instruments, three layers, one law, found on one day by three lanes that were not looking for it.

**The test.** Make the instrument produce the case deliberately and check that it *says so* - not that it survives it,
that it names it. Worked examples from 2026-12-15: a cleanup plan row with a zeroed sha (skipped, "tip moved since the
plan: now 894d893f5af4..."); a plan row with an empty sha (refused, exit 1, nothing written); and two regex guards, each
proved by feeding it the line it must reject and the line it must accept before trusting its green. A check that has
never been shown its own failure case is a check whose green means nothing - which is law 1, arriving from the other
side.


## Law 12. A check whose two sides come from the same producer cannot fail, and its pass means nothing.

**The check.** For every check, name the two producers of its two sides. If the same file, the same function or the same
build step produces both, the check is a mirror: it compares a value with itself and goes green forever. A mirror is
harder to catch than a blind instrument, because it produces a real comparison with real data and nothing about it looks
broken.

**The test.** Write both producers down, next to the check, and make them different on purpose: the expected side comes
from the copy of record, written before the build, so that a build that drifts from the plan has something to disagree
with.

**Incident**

- **2026-12-15 - the drawn-text check, caught by the series lane in its own work before it shipped.** The check compares
  the text a card painted against the text the card was meant to paint, and both sides were about to come from the
  builder. Drawn and plan would have been the same string by construction, so the check would have passed on every deck
  forever. The lane stopped rather than shipping a green light. The fix is the shape the test above describes: the
  intended text is taken from the copy of record written before the build, so the two sides can disagree.

**A shape worth its own line under law 11.** On 2026-12-15 the whole-chain audit lane delivered a strict handoff check
wired into the gate behind `BB_STRICT_HANDOFFS`, and nothing could set it: no dispatch input, no environment line. The
patch was correct and unusable at the same time, and it would have read as done on any list of what landed. "The feature
exists" and "the feature can be turned on" are the two things this estate keeps confusing, and the test is the same as
law 11's: make the instrument produce its case and check that it says so - here, turn the mode on once and read what it
prints. A switch nobody can reach is a blind surface with a label on it.

Law 11 and this one are separate on purpose. Law 11 is an instrument that cannot see; this is one that can see and is
only looking at itself. Both print a confident green, and only the first looks broken.


---

## What is machine-checkable, and what is prose

| law | checkable | the check, stated so it can be built |
| --- | --- | --- |
| 1 | yes, at the suite level | every check named in the gate's registry has at least one case that fails without it |
| 2 | no - prose | a program cannot tell which number in a sentence is a measurement, or which artefact it belongs to |
| 3 | yes, at the constant | a constant with no citation and no "judgement" marker in its comment |
| 4 | yes, where the gate emits verdicts | a verdict row whose evidence count is zero must not be PASS |
| 5 | no - prose | a program cannot tell a "never done" claim from any other sentence, and the five stores have five shapes |
| 6 | no - prose | a program cannot tell a registration wall from a decision that is his, and both are one sentence to a parser |
| 7 | no - prose | a program cannot tell which sentences are read by another program, and a grep is not a checker |
| 8 | no - prose | a program cannot tell whether a sweep covered everything in hand, and a check cannot find its own blind spot on one artefact |
| 9 | yes, at the suite level | every function that parses a path has a case that reads a real payload file through it, not a constructed dict - `zero-track-harness` `6f812bb`, `gates/live-gate/test_loaders_real_files.py` |
| 10 | no - prose | a program cannot tell whether an instruction was ambiguous, or whether a lane resolved it in the wrong direction |
| 11 | yes, at the surface | a bounded call that cannot report OK / FAILED / ABORTED, or a surface whose blind state reads as its empty state - `BugBountyCI` `b7700a9`, `tests/test_bounded_timeout.py` |
| 12 | no - prose, with a cheap prompt | a program cannot tell where a value came from; every check can be made to name both producers of its two sides in its own docstring |

## What is not built

Law 9's check exists as of 2026-12-15 (`zero-track-harness` `6f812bb`), and law 11's exists at the workflow surface
(`BugBountyCI` `b7700a9`, 8 tests). The other three - law 1 at the suite level, law 3 at the constant, law 4 at the
verdict - do not, and they are the next job; law 1's own tool exists (`zero-track-harness` `76fcba9`) and reports that
11 of the 15 presentation checks cannot be made to fail, which is the finding, not the fix. Until they exist, this file
is a document for those three, and the honest statement of what enforces the twelve laws today is: two are enforced by
tests that fail by name, and the rest by a lane reading them at the top of its brief - a lane that ignores them is
caught by a person and not by a program.
