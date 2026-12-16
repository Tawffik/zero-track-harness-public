# GOALS

Written 2026-12-16 02:11 on his instruction: the system needs a big goal, divided into small goals, and each stage says what comes out of it and what the last stage must produce. The results decide, not the work.

## The big goal

**A filed vulnerability report that a programme accepts and pays for, produced by this machine rather than by luck.**

One sentence, one number. Not "a harness", not "a library", not "coverage". Those are means. If a quarter passes and no programme has paid, the goal was not met regardless of what was built.

## The boundary: where our work ends (his words, 2026-12-16 02:29)

> "ملكش دعوه بالابلاغ، انا اللي هبلغ ملكش دعوه. وملكش دعوه بطريقة استلام الفلوس. انت عليكوا تجيبوا باجز بس، تجيبوا باجز قوية."
>
> Reporting is not your business, I am the one who reports. And receiving the money is not your business either. Your job is to
> bring bugs - strong bugs.

**The chain ends at stage 4: a report proven, with a control.** Stages 5, 6 and 7 are his. They are not work this estate does, and
no lane prepares a submission, opens a filing channel, resets a credential to reach one, or plans a payout. A lane that finds
itself working on filing has left its job, whatever the task said.

This outranks the seven stages below and every cadence built on them. Where a document, a lane or a check treats filing as the
estate's work, that document is wrong and this paragraph is the correction.

## The chain

Seven stages. Each has an output, a test, and a failure mode. A stage that cannot state its output is not a stage.

### 1. A target we can actually reach

**Output:** a programme whose published scope is readable, whose surface we can reach with an account we can make, and which has paid someone in the last 90 days.

**Test:** we hold a working session on an in-scope host, and the programme's payout history is a published number.

**Fails when:** registration needs an identity we do not have, or the only route in is a mobile app. Then the target is dropped the same cycle, not parked.

### 2. The target read completely

**Output:** `programmes/<target>/ANALYSIS.md` - every layer read, or named with the reason it could not be.

**The layers, and where the list comes from.** This stage said "every layer" without ever saying which, which is how a pass that
read three of them could be called complete. The list is his own description of the work, 2026-12-16 02:33, and it is the
dissection `_knowledge/BUG-BOUNTY-LIFECYCLE.md` stages S4 and S5 perform: recon and OSINT first; then the target from the user's
side; subdomains; administrative surfaces; JavaScript; the services behind it; the backend; how it talks to itself; mobile where
there is one; and the attack chain built from all of it. One target at a time, for as long as it takes - the lifecycle is the plan
of record and this stage is the outcome it produces.

**Test:** the document names what it could not read. A document with no "could not read" section was not read, it was summarised.
The marker `layers: <n> read of <m>, unreadable: <list>` at the top is what `scripts/scorecard.py` reads, so a stage that is
complete can be told from one nobody looked at.

**Fails when:** a layer is skipped silently. That is the defect that made every earlier pass shallow.

### 3. A candidate with impact

**Output:** a ranked list, each entry saying whose data or whose account, and what an attacker gains.

**Test:** does it cross a boundary - another user, another tenant, another company, another role. A defect that only affects the account that performed it is not a candidate, however odd it looks.

**Fails when:** the candidate is a class any shallow pass would find on a programme that has already answered a duplicate. Then it is not a candidate, it is a duplicate waiting to be filed.

### 4. Proven, with a control

**Output:** a report to the standard in `skills/report-writing/SKILL.md`, with the control in the steps and a "what I did not prove" section.

**Test:** the control refuses. For every "X is allowed" there is a measurement of "Y is refused" that proves the check exists and merely does not cover X.

**Fails when:** the ceiling is argued rather than measured. A Medium written as a High is refused in triage and remembered.

### 5. Filed

**Output:** a submission id on the programme's platform.

**Test:** the id exists and the platform shows the report.

**Fails when:** the duplicate check was not run against the account that files. That is what closed the last four submissions.

### 6. Accepted

**Output:** a triager's verdict that the report is valid.

**Test:** the platform's state, not our reading of it.

### 7. Paid

**Output:** money, in a form he can receive.

**Test:** the balance.

## The harness's own goal

**Make stages 2 to 4 not depend on a person.**

Every module in the harness either performs a stage or checks one. A module that does neither is not part of the machine and does not belong in the inventory. That is the whole of the module rule: 216 modules, 207 proven, 9 blocked with the input each one needs named.

The gate layer exists to make sure a stage that claims to have run actually ran. A gate that has never refused anything is not known to be on.

## What each stage is measured by, in one line

**Stages 1 to 4 are ours and they are the scorecard.** They are what the estate is judged on, and `scripts/scorecard.py`
prints them from the record.

**Stages 5 to 7 are his and are recorded for information, not worked.** They appear in the scorecard so the picture is whole,
and no lane moves them.

| stage | whose | the number |
|---|---|---|
| 1 | **ours** | programmes reachable today |
| 2 | **ours** | layers read / layers named unreadable |
| 3 | **ours** | candidates that cross a boundary |
| 4 | **ours** | reports with a control that refused |
| 5 | his | filed |
| 6 | his | accepted |
| 7 | his | paid |

If a week passes and stages 1 to 4 have not moved - no programme reached, no layer read, no candidate crossing a boundary, no
report with a control - the machine is not working, whatever the filing ledger says. Stages 5 to 7 at zero are a fact about
his week, not a verdict on this estate.

**Reconciled against `_knowledge/BUG-BOUNTY-LIFECYCLE.md`, 2026-12-16.** The two documents are not the same axis and they do not
disagree: the lifecycle's fifteen stages are a process, from selection to the cold reader's entry, and these seven are outcomes a
process produces. Two consequences, written here so a lane is not left to reconcile them. Stage 2 adopts the lifecycle's dissection
as its layer list, above. And the lifecycle's **S11 Filing, S12 Triage and S13 Payout record** fall outside the boundary at the top
of this file: they are his, and the lifecycle's own table already records that no lane owns them.
