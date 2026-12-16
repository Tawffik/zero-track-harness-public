# Finish audit, 2026-12-15: what the records say is due, and what is actually there

**What this is.** An audit, not a plan. The plan is `docs/PLAN.md` in `Tawffik/zero-track-harness` and, for the day,
`programmes/cloudinary/PLAN-2026-12-15.md`. This file answers one question and nothing else: **which things do the
repos' own records say should be finished by now, and what does the tree show about each one.**

**How a row was checked.** Every row names the file and line that sets the item, the check that file says would prove
it, and the command or read that decided the state. Three grades, the estate's own (`WORKING-STANDARD.md` rule 2):
**verified live** (I read it from the tree at the sha below, tonight), **one organisation's report** (a file says so
and I did not re-run it), **judgement** (mine). A row I could not settle reads **UNVERIFIED** and says what would
settle it; it is never written as a zero.

**The trees these rows were read at, 2026-12-15 21:20-21:25 EET.**

| repo | head | when |
| --- | --- | --- |
| `Tawffik/bounty-targets` | `b2b9018a1b398c0cab1893f217253081918fd6fd` | 2026-12-15 21:13:39 +0200 |
| `Tawffik/zero-track-harness` | `e195a5bdbd7e0e9d3c466fff7649eb17cf802706` | 2026-12-15 20:32:32 +0200 |
| `Tawffik/BugBountyCI` | `27ff72d6678f148ebce70551e9ff2a1c11d2df88` | 2026-12-15 20:23:13 +0200 |

A sha is not a fact about tonight's tree an hour from now: two lanes pushed to the harness inside the hour this was
written. Every line below is true of the sha in this table and no further.

## 1. What "finished" means, in the repos' own words

Four sentences, because they are the standard every row is judged against and three of them are not about activity.

- `zero-track-harness/docs/PLAN.md:44`, rule 1: "**Purpose:** confirmed findings on programmes we are in scope for,
  submitted, and paid."
- `zero-track-harness/README.md:46`, "The one number": "**Findings that passed the gate and were reproduced by a fresh
  grader: 1.** It is 1 because the lab finding is the only record that has been through every stage and passed all six
  gate checks."
- `bounty-targets/WORKING-STANDARD.md:36`, rule 3: "Done means three things together: reproducible by someone else from
  what you wrote, filed at a path, and honest about what you did not test."
- `bounty-targets/_shared/SESSION-2026-12-15.md:31`, decision 10: "The day has one target and one deliverable. A
  report, or a written no-finding. Nothing else opens before that deliverable exists."

The rule under all four, from `_shared/OWNER-RULES.md` rule 2 as quoted in `zero-track-harness/MEASURES.md`: "Money is
the only measure of the work. Activity is not output."

## 2. Due today

### 2a. The day's plan, `programmes/cloudinary/PLAN-2026-12-15.md` section 4

The plan states six items "still open, in the order they should run", each with its own done test. State at
`b2b9018`, from the tree:

| # | item | the plan's done test | what the tree shows | state |
| --- | --- | --- | --- | --- |
| 1 | Cloudinary: close the rotation cell | an attempt file under `programmes/cloudinary/attempts/` with the verdict and a 401 control | the newest file in that directory is `2026-12-12-secret-rotation-signature-derivation-06cce610.md`; **no attempt file dated 2026-12-15 exists in either programme's `attempts/`** | **NOT DONE** |
| 2 | Cloudinary: name the coverage claim on the three unheld queue rows | the three claim cells stop reading as covered-by-a-file | the plan itself says "no lane holds it today, so this is the first item to assign rather than to stamp" | **BLOCKED - input: a lane to hold the row** |
| 3 | Cloudinary: one hand-paired cell on the delivery surface | an attempt file, control and test | as row 1: no 2026-12-15 attempt file | **NOT DONE** |
| 4 | Aiven: answer one of the two flow pairs | an attempt file naming the pair and its verdict | newest file in `programmes/aiven/attempts/` is `2026-12-12-*` | **NOT DONE** |
| 5 | Aiven: open the Changelog tab and reconcile | one line in `programmes/aiven/SCOPE.md` saying which reading the programme means | `programmes/aiven/SCOPE.md:51` still reads "Next step for the lane's owner: open the Changelog tab" | **NOT DONE** |
| 6 | Both: leave the record honest at the end of the day | the attempt files carry what was measured and what was not | nothing measured today to carry | **NOT DONE** |

**What is finished on this page, and it is real:** the two scope reads and their dated reads, the debt-owner
correction (`da95ef2c1`, and the plan's section 1 names the ruling behind it), and the plan file itself, generated
from the tree with a fingerprint the next run can compare against. Five of six work items are open, one of them
blocked on a lane rather than on him.

### 2b. The harness's week one, `docs/FIX-PLAN-2026-12-15.md:5`

The plan's own words for the week: "Week one produces the first per-identity finding path, a finished report at the end
of it that stops at his hands, and six of the fourteen instrument items become numbers." Eight items, and ":40 That is
about five days of work." The week starts today, so no item is overdue; what follows is whether any is already in the
tree. Each was checked against **the check the plan itself names**, which is the only test that cannot be argued with.

| # | the plan's change | the plan's own check | what the tree shows at `e195a5b` | state |
| --- | --- | --- | --- | --- |
| W01 | scope refusal survives a redirect | "a seeded case in `app/test_base_scope.py`: a lab route answering 302 to an out-of-scope host must refuse" | `app/test_base_scope.py` holds three tests, lines 29, 41 and 48 - out-of-scope base refused, in-scope not refused, loopback allowed. None is a redirect. `bin/crawl.py` `get()` calls the scope guard on the base host and then `urllib.request.urlopen`, which follows a `Location` without asking the guard again | **NOT DONE, and the defect it names is still reachable** |
| W09 | S3 emits item templates, S4 reads the envelope, the gate enforces the handoff | "a gate layer before the six: a sweep artifact whose map has 0 owner fields read is red" | `bin/identity_map.py:17-18` writes "owner field not read, checked <date>", so S4 records the gap; `app/gate.py` contains no owner-field layer (`grep owner app/gate.py` returns nothing) | **PARTIAL - recorded, not enforced** |
| W10 | per-identity pair reporting | "the sweep artifact cannot be written with an aggregate ratio and no per-identity breakdown" | `bin/sweep.py:315` prints one aggregate: "tested/total = %s"; no per-identity field was found in `bin/sweep.py` or `app/gate.py` | **NOT DONE as named** |
| W13 | S2 reads the spec it is given | "`recorded / seen = 1.0` cannot be reported without the spec coverage ratio beside it" | `bin/spec_reader.py` exists; `bin/crawl.py` takes `--spec` and `--spec-rows` and prints "N documented endpoint(s) the crawl did not see" (line 323) beside the ratio | **DONE as described** |
| W02 | an empty store refuses instead of passing | "three seeded cases, one per file, each run against an empty store and asserted to refuse" | no `NOT_MEASURED` verdict in `app/dup_check.py`, `app/gate.py` or `bin/memory_check.py` | **NOT DONE** |
| W03 | every result record names provider, harness commit, window and denominator | "a schema check over `replaybench/*.json` and `runs/*/07-gate.json` that refuses a record missing any of the six fields" | `grep -r harness_commit --include=*.py` returns nothing in the tree | **NOT DONE** |
| W12 | pass^8 on one station | "a rate cannot be reported from fewer than eight repeats of a named station" | no repeat-of-eight mechanism found in `bin/` or `app/` | **NOT DONE** |
| W08 | lane minutes in the attempt header | "the measure refuses to print a rate when minutes are 0 for a run that produced candidates" | the only `minutes` in the code is `app/guard.py`'s per-run request budget; the attempt header carries no minutes field | **NOT DONE as named** |

**One of eight built, one partial, six absent, four hours into a five-day week.** That is not a criticism of the week;
it is what "due by now" actually means today, and it is the number a reader should carry instead of the phrase "the
fix plan is written".

**What this table cannot say, and it matters.** The tree holds work the plan does not name - `bin/authz_replay.py`,
`bin/unauth_probe.py`, `bin/race_probe.py`, `bin/coverage_ledger.py`, `bin/handoff_export.py` - so "the plan's item is
not in the tree" is not the same sentence as "nobody built anything". A later audit that treats the plan as the
inventory of the work will undercount it, and this row is here so that reader knows.

## 3. What the record itself says is not finished

Quoted, not summarised, because each of these is a sentence the estate wrote about itself tonight or yesterday.

- `_shared/SESSION-2026-12-15.md:40`: "The fifteen gates that are blocking and red at `origin/main`, which `push.py`
  lets through as inherited debt. Three escape hatches - unproven, declared, inherited - are why a commit that lands
  nothing can sit on red indefinitely."
- The same file's open list: the fifteen blocked module rows, "the chain link that would run the harness", and "the
  measurement that would answer whether any of this changes output: an experiment designed, not yet run."
- `zero-track-harness/docs/FIX-PLAN-2026-12-15.md:15`: "the estate has records of gates running and almost no records of
  anything working." The same paragraph gives the two counts: 82 modules marked PROVEN, 11 by the stricter test.
- `zero-track-harness/README.md:71`: "The chain works end to end on a lab target. On a real programme it stops at hunt."
- `zero-track-harness/docs/PLAN.md` section 4, still open with no file that closes it: the gate in the base, the
  identity map in the base, the connected sweep in the base, the duplicate floor's missing half ("his
  submitted-candidates list; no file of ours closes it"), and the dated host list for S2.
- `_shared/STATE.md:8`, generated today: `submissions=26 · answered=17 · adverse=16 · valid=1 · paid_usd=0`.

The last line is the one that settles what "finished" means tonight: 26 submitted, 1 valid, **$0 paid**. Every row in
sections 2 and 3 above is upstream of that number, and none of them has moved it.

## 4. A claim that does not survive being run

`Tawffik/BugBountyCI/DONE.md` says: "**Is it finished?** `python3 done_check.py` - exits 0 or 1", and "the failing
check prints the artefact and the reason". Run at `27ff72d` in a clean clone tonight:

    ok    pipeline directory                 pipeline (present)
    ok    CI workflows                       .github/workflows (present)
    ok    scope.txt                          scope.txt (819 bytes)
    ok    engineering ledger                 ENGINEERING_LEDGER.md (433 bytes)

    DONE

Four paths exist. Nothing in the check runs the pipeline, reads a run, or looks at a finding: "DONE" here means the
directory is shaped like a pipeline. That is the defect this estate named in its own words - a check that proves
existence rather than output - and it is the reason this audit judges rows by the check the *plan* names, not by a
gate that a lane can make green by creating a file.

I have not changed `done_check.py`. It is another repo's instrument, the fix is a decision about what that repo means
by done, and this file records the reading rather than taking it.

**And the same shape sits inside this repo's own gate, by ruling.** `_shared/GATE-SUSPENDED.txt` suspends **30** of the
loop's gates, on main's ruling of 2026-12-10, each with the measurement that suspended it - `start-here` among them.
So the gate that would refuse a document the index cannot describe is off, and a file can land tonight that no lane
will find. That is why this audit regenerated the index (`scripts/gen_start_here.py --repo . --write`, 3,133 documents)
rather than trusting the gate to have done it.

## 5. The thirty suspended gates, each one run tonight

`_shared/GATE-SUSPENDED.txt` holds 32 lines. **30 name a gate the loop carries; 2 name nothing it carries any more.**
The file's own header says "One gate per line, `name` then the reason". **The lines carry a name and no reason** - the
only reasons that exist are the header's single ruling and `_shared/GATE-DEBT-2026-12-10.md`. So the file answers
"what is off" and not "why", and this section is the first place both are in one table.

**When and by whom.** All 32 lines were added in one commit: **`ac8de9f84`, 2026-12-10 16:26:08 +0200, Instinct Agent**,
"the board as a generated file, a suspend list for the gate set, and the secret-scan allow rule". `git log -S<name>` for
every one of the 32 names returns that commit as the line's first appearance. The header states the ruling: "Suspended
2026-12-10 16:25 on main's ruling, after the logic-money lane measured the set across the whole tree: 144 attempt files,
and the gates refused: zt_bind 95, attempt-cite 132, lifecycle-rows 90."

**Does the reason still hold.** Each gate was run tonight with its own command from `scripts/gate-loop.py`, suspension
ignored, at `b2b9018`. The verdict is the gate's, not mine: **4 pass, 25 refuse, 1 cannot be
measured, 2 are not gates.**

| gate | added | tonight | does the reason still hold | what it printed (first 130 characters) |
| --- | --- | --- | --- | --- |
| `state-file-guard` | ac8de9f84 | **PASSES** | stale: restoring it would not refuse tonight | state-file-guard/1 CLEAN 1 commit(s) checked in HEAD, none carries only the loop's state; 1 record(s) sealed: gate-proof/1 CLEAN 1 |
| `start-here` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | ::error::_shared/START-HERE.md is stale: the tree has 3153 tracked markdown files and the file on disk does not describe them. Run |
| `state-now` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | red: STATE-NOW.md has no 'updated: <ISO timestamp> <commit>' stamp line |
| `state-now-direct` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | red: STATE-NOW.md has no 'updated: <ISO timestamp> <commit>' stamp line |
| `rulings-rows` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  rule 96 has no row in `_shared/HIS-RULINGS.md` and is not recorded debt: a rule with no row is a rule nobody has asked whether an |
| `self-claims-manifest` | ac8de9f84 | **PASSES** | stale: restoring it would not refuse tonight | self-claims-manifest CLEAN 0 manifest(s), 0 entr(ies) |
| `self-claims-red` | ac8de9f84 | **PASSES** | stale: restoring it would not refuse tonight | self-claims-red CLEAN 74 gate row(s), 15 blocking failure(s), 0 advisory, 5 not measured, 5 not proven |
| `self-claims-cap` | ac8de9f84 | **PASSES** | stale: restoring it would not refuse tonight | self-claims-cap CLEAN 0 quoted line(s), file 9 line(s), cap 102 |
| `self-claims-repo` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  README.md:7 cites github.com/Tawffik/hunter-runner-public, which is not on the verified list |
| `map-ids` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | C. index names undefined: 0 |
| `table-fragment` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  A row with no header and no separator above it is a paragraph to every parser. Put it back in its table, or give it the header it |
| `knowledge-sync` | ac8de9f84 | **NOT MEASURED** | undecidable on this box: the input it names is missing | knowledge-sync NO COMPARISON not measured: no mirror is reachable from this checkout (no mirror checkout at /tmp/hunt-method-layer |
| `knowledge-anchors` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | undated-fetch debt (known debt as of 2026-12-08, parent e1ec9257): 11 rows in 0 captures carry a commit date and no fetch time - a |
| `lane-register-join` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | lane-register-join/1 3 contradiction(s): the lane file claims live an item the register closes later. Correct the lane file, or da |
| `bind` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | zt-bind/1 attempts 227 bound 56 refused 171 map debt 20 (oldest 2026-12-08) no-row debt 3: programmes/aiven/attempts/2026-12-13-a1 |
| `evidence-header` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  the header template is _shared/templates/EVIDENCE.md; the rule is Rule 61 |
| `attempt-gate` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | Fix one of two things: open the empty cells, or mark them terminal with a reason in STATE.md. |
| `attempt-cite` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  refused: programmes/zoho/sessions/2026-12-12-org-b-setup-broken.md - it cites no estate reference. Add one of: a tool invocation  |
| `attempt-standing` | ac8de9f84 | **NOT A GATE** | the line is dead: the loop carries no gate by this name | not in GATES list |
| `lifecycle-rows` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  a row is the record of a state: add the row to the programme's LIFECYCLE.md from the attempt's own verdict, or list the file in s |
| `harness-run` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | harness-run: the recorded run's verdict is FAIL, so this state is not a success: knowledge: exited 1 |
| `harness-scope` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | harness-scope RED STALE STATE (the content it measures has changed): recorded head 44e59fdbe is not a commit in this history. A ve |
| `one-entry` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  - `_shared/DAILY/2026-12-15.md` is in the read order and is not in the tree, so a lane told to read it finds nothing |
| `agent-table` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | agent-table: NOT-MEASURED 6 row(s) - AT-44, AT-45, AT-46, AT-47, AT-50, AT-58 (a shallow checkout or a lane's first reading is not |
| `agent-alarms` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | agent-table: NOT-MEASURED 6 row(s) - AT-44, AT-45, AT-46, AT-47, AT-50, AT-58 (a shallow checkout or a lane's first reading is not |
| `target-analysis` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | target-analysis/1 DEBT aiven, ankr, hubstaff, make-com, mattermost, perlego, shopify, superdrug - analysis file owed, listed in sc |
| `target-plan` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | __main__.Refused: ably: the sentence PROFILE.json says decided the type is not in programmes/ably/scope.md byte for byte, so the t |
| `programme-files` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | programme-files/1 DEBT ably(SCOPE/LIFECYCLE), ankr(SCOPE/LIFECYCLE), aswatson(SCOPE/EXCLUSIONS/LIFECYCLE), automattic(SCOPE/LIFECY |
| `exclusion-quotes` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | exclusion-quotes/1 RED 26 register(s) read: 11 programme(s) clean, 16 programme(s) with named debt, 7 red line(s) and 17 advisory  |
| `skill-receipt` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed |  debt programmes/swisscom/attempts/2026-12-10-widget-public-api-seven-routes.md (before 2026-12-11) |
| `run-register` | ac8de9f84 | **REFUSES** | restoring it blocks every push until its subject is fixed | ::error::_knowledge/RUNS.md is stale: the attempt files changed and the register was not regenerated. Run `python3 scripts/run_reg |
| `zt-selftest` | ac8de9f84 | **NOT A GATE** | the line is dead: the loop carries no gate by this name | not in GATES list |

**What the table decides, and what it does not.** 4 suspensions are stale on the evidence: those gates pass
tonight and restoring them costs nothing. 25 would refuse on the tree as it stands, so restoring them is not a
switch but a decision about which of their subjects the estate wants red - and each refusal in the last column names
that subject. `knowledge-sync` cannot be decided from a box with no mirror checkout, which is an input and not a
verdict. The two dead lines should be deleted or re-pointed, and deleting a line that names no gate changes nothing.

**What changed after this table was read, on main's ruling of 2026-12-15 21:33 EET.** The four that passed were
restored - `state-file-guard`, `self-claims-manifest`, `self-claims-red`, `self-claims-cap` - because a suspension on a
gate that does not refuse costs nothing and buys nothing. The two dead lines, `attempt-standing` and `zt-selftest`, were
deleted, because a line naming no gate changes nothing when it is removed. **The file now holds 26 lines: 25 that
REFUSE and `knowledge-sync`, which cannot be measured from a box with no mirror checkout.** The table above is now
inside `_shared/GATE-SUSPENDED.txt` as a comment block with its date and the sha it was read at, so the next reader sees
what each remaining suspension would cost rather than a list of names. Nothing about the 25 refusals was relaxed: each
one still names its subject in that block.

## 6. The twenty-eight submissions, listed

`submissions/LEDGER.md` owns this list; the table below is a copy so the number can be read without opening a 900-line
file, and the ledger wins on any row.

**The ledger's headline says 26. There are 28 rows.** `L-31` and `L-32` sit in its section 2's table - both Perlego, both
"HackerOne and direct VRP", both sent 2026-12-10 - and section 1's count of 26 does not include them, so a reader who
takes 26 as "everything he sent" is reading one short by two. They are in the table below and the count is stated as
28 because a count that is short by two in a document about what is finished makes every other number in the file
suspect. **$0 received, $0 awarded, 6 open or pending** (L-17 to L-20 at Zoho, L-31 and L-32 at Perlego).

The ledger's own caveat travels with the table: eighteen of the 26 in section 1 name neither a file in this repository
nor a directory in `Tawffik/findings`, so they are claims the ledger cannot back, and it says so rather than hiding them.

| # | platform | programme | title as filed (truncated here) | submitted | status |
| --- | --- | --- | --- | --- | --- |
| L-01 | Bugcrowd | Mattermost, Public Bug Bounty | "Team member can post into a private channel they cannot read, as the webhook's owner" (Play... | 2026-12-05 | Not applicable, $0 |
| L-02 | Bugcrowd | Mattermost, Public Bug Bounty | Playbooks status-updates read of a private channel (MM-3); the title as submitted is not in ... | 2026-12-07 06:32:48 GMT+0 | Not applicable, and duplicate |
| L-03 | Intigriti | Superdrug (AS Watson) | cross-application access via App ID manipulation (title not in the record) | 2026-03-31 | Informative, withdrawn at his request |
| L-04 | Intigriti | Superdrug (AS Watson) | publicly reachable Swagger UI and OpenAPI spec on the UAT API | 2026-08-13 | closed out of scope (record's word) - verdict unread |
| L-05 | Intigriti | Superdrug (AS Watson) | live NHS API keys in the production Video GP frontend bundle | 2026-11-11 | closed out of scope (record's word) - verdict unread |
| L-06 | Intigriti | Superdrug (AS Watson) | "unauthenticated disclosure of full loyalty member records - card number, member number and ... | 2026-12-06 | Informative, by design |
| L-07 | HackerOne | OKG | "Cardano VerifyMessage accepts signatures from unrelated keys (Missing Public Key <-> Addres... | 2026-11-09 10:30 UTC | Duplicate (Closed) of #3982920 |
| L-08 | HackerOne | OKG | "VerifySimpleForBip0322 skips signature check for P2PKH addresses (nil returned for any input)" | 2026-11-20 12:25 UTC | Duplicate (Closed) of #3740178 |
| L-09 | HackerOne | OKG | "VerifySimpleForBip0322 (P2WPKH) derives the verification script from the supplied public ke... | 2026-11-20 13:07 UTC | Duplicate (Closed) of #4008893 |
| L-10 | Patchstack | wordpress-plugins | NETOPIA Payments 1.4.4 keeps the merchant's uploaded private key under its original filename... | 2026-12-02 15:13 UTC | rejected, rule 4.2; appeal answered, AC:H stands, out of scope under rule 4.12 |
| L-11 | Patchstack | wordpress-plugins | Live Sales Notifications for WooCommerce 2.3.76 - broken access control reading customers' o... | 2026-12-02 15:17 UTC | rejected, rule 3.9 |
| L-12 | Patchstack | wordpress-plugins | Express Checkout PayPal for WooCommerce 1.9.6 - a pending order can be marked paid without p... | 2026-12-02 15:19 UTC | rejected, rule 3.9 |
| L-13 | Patchstack | wordpress-plugins | HitPay Payment Gateway 4.2.1 - cancelling other customers' unpaid orders through the public ... | 2026-12-02 15:20 UTC | rejected, rule 3.9 |
| L-14 | Patchstack | wordpress-plugins | Essential Real Estate 5.4.0 - publishing other users' draft listings | 2026-12-02 15:22 UTC | rejected, rule 3.9 |
| L-15 | Zoho bug bounty portal | Zoho | Zoho Invoice: task delete ignores the project in the URL and deletes another project's task | 2026-11-30, resubmitted 2026-12-01 | Not an Issue; bounty Not eligible |
| L-16 | Zoho bug bounty portal | Zoho | Zoho Books: task delete ignores the project in the URL, deleting another project's task | 2026-11-30, resubmitted 2026-12-01 | Not an Issue; bounty Not eligible |
| L-17 | Zoho bug bounty portal | Zoho | Zoho Desk cross-department attachment read | 2026-11-30 04:44 EET | Open; bounty Pending; CVSS 6.5 Medium; acknowledged 2026-12-01; still Open at a live portal read 2026-12-11 04:32 EET |
| L-18 | Zoho bug bounty portal | Zoho | Zoho CRM note-attachment missing authorization | 2026-11-30 04:46 EET | Open; bounty Pending; CVSS 6.5 Medium; acknowledged 2026-12-02; still Open at a live portal read 2026-12-11 04:32 EET |
| L-19 | Zoho bug bounty portal | Zoho | Zoho CRM DELETE on note attachments | 2026-11-30 06:03 EET | Open; bounty Pending; CVSS 6.5 Medium; acknowledged 2026-12-02; API evidence added 2026-12-10; still Open at a live portal read 2026-12-11 04:32 EET |
| L-20 | Zoho bug bounty portal | Zoho | Zoho CRM read-only user deletes note attachments | 2026-11-30 06:19 EET | Open; bounty Pending; CVSS 6.5 Medium; acknowledged 2026-12-02; API pair added 2026-12-10; still Open at a live portal read 2026-12-11 04:32 EET |
| L-21 | Direct (vendor ticket) | Brainstorm Force | spectra-blocks 1.0.17: `spectra-blocks/search-posts-by-block` registered readonly, returns o... | 2026-12-03 05:24 UTC | reproduced, fix shipped in 1.0.17.1, verified by him 2026-12-04 - valid, no payout |
| L-22 | Direct (email) | mcp-use | SSE endpoint accepts connections the documentation says need auth | 2026-12-03 | sent, no answer; followed up 2026-12-09 |
| L-23 | Direct (email) | Homebase | Production Sentry DSN Allows Unauthenticated Event Injection (title read from the sent mail,... | 2026-08-02 | closed 2026-12-11, no route to a verdict: bugbounty@joinhomebase.com is not an intake, the programme is private and invitation-only through Bugcrowd (Homebase's security page, read 2026-12-10) |
| L-24 | Direct (email) | REDLINE Fire Watch | Security Vulnerability Report - Critical Sensitive Data Exposure (Public GitHub Repository) ... | 2026-08-01 | closed 2026-12-11, no route to a verdict: no programme and no security.txt (404, checked 2026-12-10); the 2026-12-08 message was a close-out |
| L-25 | Direct (email) | drivuno.com | unauthenticated writes to the build-integrity ledger (`/api/public/integrity-report`) | 2026-11-30 06:12 -0800 | never delivered: both published addresses answer 550 |
| L-26 | Direct (email) | Vercel | Next.js 16.4.5 middleware authorization bypass | 2026-12-03, twice | never delivered: Gmail refused the PoC attachments both times |
| L-31 | HackerOne and direct VRP | `perlego` | "Perlego VRP: research assistant returns verbatim book passages to an account with no subscr... | 2026-12-10 15:08 | Open (unclaimed as of the 2026-12-11 sweep, which may mean unattributed to his account rather than unsubmitted); claim invitation expires around 2027-01-09 |
| L-32 | HackerOne and direct VRP | `perlego` | "Security report: JWT signature not verified in api.perlego.com/recommendations-essence" - t... | 2026-12-10 09:43 | Open (unclaimed as of the 2026-12-11 sweep); claim invitation expires around 2027-01-09; a support ticket 696805 was opened because the claim endpoint returned 422 and HackerOne marked it resolved without fixing anything |

## 7. The W01 fix: built, tested, and on `main`

**`zero-track-harness` `main` = `fd8c62f55694a6b9dd1e49f3ad274f0b0db05e41`, pushed through `.githooks/pre-push` and read
back from the remote.** The commit is `crawl: a redirect is a request, and the scope now travels with it (W01, S-22)`.

- `bin/crawl.py`: every request goes through one opener whose redirect handler asks the scope before it follows a
  `Location`. A host that is not on the frozen list, and is not loopback, raises `REDIRECT_NOT_IN_SCOPE` naming the
  host; the run exits 2 and writes no crawl artifact.
- `app/test_base_scope.py` `RedirectScopeTest`: a lab route answering 302 to `out-of-scope.example` must refuse, name
  the host and leave no artifact. **Run against the code before the fix it failed the way the defect predicts: exit 3,
  and `01b-crawl.json` written - the crawl read the out-of-scope page and recorded it as one it had read.** After the
  fix: exit 2, `REFUSED`, host named, no artifact. The suite is 403 tests, exit 0, and the pre-push hook ran its own
  gates before the push.
- `DEFECT-LEDGER.md` S-22 stays OPEN and its CHECK field stops saying "none": it names the case, and says the
  CDN-origin and third-party-include legs are still unguarded.

**Two blockers stood between the fix and `main`, and both were cleared the way their own gates ask, not around them.**
`tools/push.sh` - the repository's only documented push route - refused at its first gate on two `session-token`
matches in `memory/corpus/artex/findings.json`, committed 2026-12-14 (`745859e`) by another lane. Both were
credential-shaped JWTs inside quoted prose in a lab evidence record about OWASP Juice Shop on `127.0.0.1:3000`: line 32
a real captured admin token, line 64 the forged `alg:none` token built to demonstrate the bypass. **Redacted in place,
each with a note saying the date and why.** The finding is in the prose and was never in the bytes, and the bytes were
only ever valid on a loopback training target - so redaction makes the record publishable without losing anything it
was evidence of. The second blocker was `bin/wiring_check.py`'s one orphan, `tools/law1-can-fail.py`: a planted failing
case run by hand (`docs/law1-run-2026-12-15.txt`), so it is named in `EXEMPT` with its reason rather than deleted or
wired into a pipeline that should not call it. `check_secrets` reads clean at `origin/main` and `wiring_check` reports
0 orphans.

## 8. What this audit did not do

- It did not get a passing verdict out of the harness's own one command. `python3 bin/spike.py --lab --corpus` was run
  at `e195a5b` plus the W01 commit: it wrote every artifact and then **the gate refused at `stages`, because stage
  `10-info-disclosure` is `NOT_RUN` - "the probe checkout is not on this box (ZT_ABH or gates/SOURCE-ROOTS.json)"**.
  That is a missing input on this box, not a defect in the chain, and it is the same rule the estate applies to every
  row here: blocked with the input named, never counted as a pass. The README's number stays **one organisation's
  report** in this file, because a run that could not finish is not a verification of it.
- It did not run the full gate loop in its default mode. The pre-push mode was run at `b2b9018` with this file in the
tree and returned exit 0 in 83s: **49 of 70 gates pass, 12 blocking gates are red and were already red at
`origin/main`** (state-now-stamp, heard-stamp, read-paths, radar-board, gate-modes, target-methodology,
r8-idle-programme, assign-loop, daily-file, programme-records, committer-gate, ingest-fresh - inherited debt this push
does not make worse), **4 are NOT-MEASURED** (push-base, scope-gate, dupe-gate, scope-authority) and **5 are
NOT-PROVEN** (resume, state-facts, findings-memory, recon-gate, lane-brief). One of the twelve reds is this lane's to
name and not to fix: `daily-file` refuses because `_shared/DAILY/2026-12-15.md` is absent, and the day's decisions
file belongs to the lane that took today's decisions, not to an audit.
- It did not open a browser against either programme, so nothing in section 2a is a claim about the live programme
  pages; it is a claim about the tree.
