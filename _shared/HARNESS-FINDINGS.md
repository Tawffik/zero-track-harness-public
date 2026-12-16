# HARNESS-FINDINGS

What the harness itself cannot do, found by using it. One entry per finding, with the
evidence that produced it and the cases that show it is structural rather than local.

A finding here is about the machinery, not about a target. It is not a candidate, not a
queue row and not a claim about any programme.

**Numbering, corrected 2026-12-07.** `H-002` and `H-003` were each used twice, so a citation to
either was ambiguous. The later entry of each pair moved: lane provisioning is now **H-005** (it was
the second `H-002`) and "proven" is not "the run was green" is now **H-006** (it was the second
`H-003`). `H-001`, `H-002` (the lane brief's verdict line), `H-003` (the commit author field) and
`H-004` keep their numbers, and no entry changed in substance.

---

## H-001 - the estate's PoCs are pasted output, not re-runnable code

**Found:** 2026-12-07, while running the existing recon PoCs through the new proof gate
(`scripts/zt_prove.py`, which now requires a control run, a test run one variable apart,
and a connection to the declared asset).
**Status:** open. Not a per-PoC defect to be chased one toolchain at a time.

**The finding.** Every PoC the estate holds is either a test file that cannot run outside
its author's environment or an output pasted into a text file. None of the four could
produce a `PROOF.json`, and each failed for a different reason, which is what makes it
structural: the estate has no convention that a PoC must be runnable by someone else.

| Programme | Artefact | What blocks a re-run |
| --- | --- | --- |
| ssv | `programmes/ssv/recon/POC/PoC_SSVPartialRemoval.t.sol` | needs Foundry (`forge`, `solc`); the harness environment has neither, and the repo names no toolchain version |
| okx | `programmes/okx/recon/poc/*_test.go` (12 files) | several Go packages in one directory, so `go test` fails at setup; the tests call project code that is not committed (`VerifySimpleForBip0322` is referenced, never defined); the `github.com/btcsuite/btcd/chaincfg` import no longer resolves |
| aiven | `programmes/aiven/recon/poc/poc-blocklist.test.ts` | imports `../src/tools/pg/validation.js`, a source tree in neither the repo nor `aiven-poc.zip` |
| mcp-use | `programmes/mcp-use/findings/poc_mcp_use_sse.py` | needs Python >= 3.11 and `mcp-use==1.7.1`; also in-process by design, so a host-bound proof cannot express it at all |

Their evidence is what sits beside them: `poc-output.txt`, `*.cast`, `*_output.txt`. That
is a transcript of a run, not a run.

**Why it matters.** `zt_evidence.py` asks every candidate folder for a proven `PROOF.json`.
Today none exists, and none can exist for these four. So the estate's claims about these
programmes rest on prose and screenshots, and the gate that now refuses to let them be
filed is reporting the truth rather than being strict.

**What is not the fix.** Installing forge, pinning a Go module path and upgrading Python
one at a time. That closes four cases and leaves the convention unchanged.

**Directions worth deciding (none taken yet).** One runnable command per candidate with a
committed lockfile; or a container image per PoC with the toolchain pinned inside it; or a
rule that a candidate folder is not a candidate until `zt_prove.py run` succeeds on a clean
checkout. The third is the only one that stops the next PoC from arriving unrunnable.

---

## H-002 - the lane brief's verdict line counts one axis and reads as another

**Found:** 2026-12-07, 13:08 EET, checking what `programmes/superdrug/LANE-BRIEF.md` renders from that programme's
`STATE.md`, while a class-level lifecycle record (41 rows, 14 closed) sat beside it.
**Status:** open. Recorded, not fixed. The remedy taken is a pointer in the programme's `STATE.md`, not a parser change.

**The finding.** `EXHAUSTION.md` and `LANE-BRIEF.md` open with `**Verdict: quiet.** 433 of 442 cells have never been
touched; 9 carry a verdict (2.0%)`, compiled from `06-catalogue/SCENARIOS.md`, the S50 closeout, `ASSET-MAP.md`,
`SCOPE.md` and `STATE.md`. That count is the scenario-cell grid. Class-level verdicts are a different record and are
not an input at all: the same programme's `LIFECYCLE.md` held 41 class rows with 14 closures at the moment the brief
reported 9 verdicts out of 442 cells.

Both numbers are true about their own axis. The defect is that the brief prints one and a reader takes it for the
other: a lane reads "quiet", concludes few classes have answers, and re-tests a closure or files something we already
hold a negative on. It is the same shape as reading a 403 as a refusal of a path: a measurement of one thing used as a
statement about another.

**Why a pointer and not a parser.** The obvious fix is to add the verdict record to the compiler's inputs.
`parse_state_surfaces` understands only `**N. Title.**` entries, the "ruled out" list and the findings table, so a
five-column lifecycle row becomes an unclassified surface or a silent zero, in every programme that adopts the format.
A wrong number in thirty programmes is worse than a missing pointer in one. What was done instead: a paragraph in the
programme's `STATE.md` naming both axes. `state_constraints` carries it into the brief under "Rules the previous lane
set", which is mid-brief, not the top. That is a pointer that renders, not a fix.

**What would close it.** The verdict line itself naming both axes, for example "cells: 9 of 442 carry a verdict
(scenario axis; class verdicts live in the record's own file)". That is a change to the exhaustion reason in this
script and it changes every programme's brief, so it needs an owner's decision, not a lane's.

---

## How to add a finding

Append a section: the date, what you were doing when it appeared, the evidence (paths, run
ids), why it is structural rather than local, and what you deliberately did not do about it.
Mark it open or closed. Do not record a finding here that a gate already fails on - that
belongs in the gate's own message.

---

## H-005 - lane provisioning is inconsistent: a lane can be unable to land its own output

**Found:** 2026-12-07, reported by main at 14:14 EET while the system map lane was mid-work.
**Status:** open. The workaround is main's, and the check does not exist yet.

**The finding.** Push access is not uniform across lanes, and nothing tells a lane before it starts. On the same afternoon the repo took commits from three lanes and had no route for a fourth:

| Lane | Author on its commits | Can it land its own output | Evidence |
| --- | --- | --- | --- |
| lifecycle (superdrug) | `0xtefasoliman` | yes | `ca19fd8c` 14:12, `b5bc0295` 13:49 |
| session record | `Instinct Agent` | yes | `cfbfd88d` 14:10 |
| harness, measure | `zt-harness`, `measure`, `harness-lane` | yes | `7e92c985`, `ea1c04d1`, `beb60284` |
| system map | none | **no** by git, and it does have a browser route (see the correction below) | reported by main: no git credential, no SSH key, `gh` not logged in, and the GitHub integration offers read plus issue and PR creation, with no commit or branch. The cloud browser on his signed-in GitHub session does commit, at a provenance cost |

Three lanes landed commits inside the same half hour, so this is provisioning rather than a repo fault or an expired token.

**Why it matters.** A lane finds out at the end, when it has a finished file and no way to land it. Work sits in a conversation instead of the repo, and main has to route it by hand.

**The rule this wants.** A lane's brief states how that lane lands its output, emitted by `write_brief` from a per-lane capability table, so a lane without push knows at the start and hands the file up then rather than at the end.

**What is not the fix.** Giving every lane a push token. A lane that can commit anything can commit a filing, and filing is the owner's step (rule 1).

### Correction, 2026-12-07 14:28 EET: there is a route, and it costs provenance

The table above is right about the routes the system-map lane checked and wrong as a conclusion. A lane with the GitHub
integration and no git credential can still commit: the cloud browser carries the user's signed-in GitHub session, and
`github.com/<owner>/<repo>/new/main/<dir>` writes a file to main from that session. The capability-gaps lane landed
`programmes/CAPABILITY-GAPS.md` that way on 2026-12-07 (`d8e26f3`, corrected in the next commit), after a clone of the
private repo over HTTPS had failed for want of a credential.

**What the route costs, and why it is not push access.** The commit is authored by his account, not by an agent. The log
cannot tell our work from his, and there is no branch, no review and no revert path before it lands. A lane that uses it
must say in the commit message what the file is and which lane wrote it, because nothing else records that, and a reader
who checks `git log` will read it as his own edit.

**So the rule changes shape, not substance.** A lane's brief should say which of three cases it is in: git push, the
browser route, or neither. The third should now be rare, because the browser route is open to any lane that can reach
github.com. Push access is still the better route for anything that needs a branch or a review, and the reason the
browser route is not a substitute is provenance, not capability.

**Addendum, 2026-12-07 14:26 EET.** A script that cannot run, caught only by CI, is one push away from a gate nobody trusts: `cfef5d13` shipped `zt_bind.py` with a missing argument and `e3e13f08` fixed it a minute later. The rule is local run before push on anything in `scripts/`, and CI is the backstop rather than the check.

---

## H-003 - the commit author field cannot separate his work from an agent's

**Found:** 2026-12-07, reading the day's log to answer a provenance question.
**Status:** open. The guard is a message convention, not a field.

**The finding.** 40 of the 321 commits on 2026-12-07 are committed by `GitHub <noreply@github.com>` and authored
`Tawffik <150173255+Tawffik@users.noreply.github.com>`: commits made through the web interface or the API while signed
in as his account. Agent commits carry the same author string. The clearest case is `ea79581c` (13:02, "Point the repo
at the lane model"): authored as his GitHub account, committed by `Instinct Agent <agent@instinct.com>`, so neither
field says a lane wrote it. A reader asking who decided a filing cannot answer it from the log.

**Why it is structural.** The author field is set by whichever transport made the commit. A browser session uses his
account because the session is his; an agent environment uses whatever identity it was configured with. Neither field
records who chose the content, and no amount of care in the transport fixes that.

**The guard.** `WORKING-STANDARD.md` 12: every agent-made commit names its lane in the first line, as
`<lane>: <what changed>`. The requirement is stated in `_shared/LANE-BRIEF.md` and emitted into every programme brief by
`scripts/zt_harness.py`, so a lane meets it before its first commit. An agent commit whose first line names no lane is a
defect. No existing commit is rewritten: the rule starts now and applies forward, and this entry is the example that
shows why it exists.

## H-006 - "proven" is not "the run was green", and the verdict now says which

**Found:** 2026-12-07 15:02 EET, by the chain runner on a real arm, not by reading the code.

**What happened.** The POST through the webhook timed out, the arm exited 1, and `zt_prove` returned
proven. Correct by the gate's own rule: the observable was printed by the test run and absent from the
control, and the gate never asked the arm to exit zero.

**Why it matters.** "Proven" was being read as "the run was green", which the gate does not assert. A
lane that cites a proof that way is citing something stronger than it holds.

**What changed.** The record carries `verdict_detail` - `proven-clean` when every step of both runs
exited zero, `proven-with-a-failed-step` when the observable was printed and a step then failed - and
`failed_steps` names the run, the command and the exit code. When the detail says
proven-with-a-failed-step, `failed_steps` is required reading: the point of the field is that a reader
does not have to open stderr, so they have to actually read it. Rule 64 in `_shared/OWNER-RULES.md`
carries the rule and the boundary: a report may cite proven, and may not say a run was green unless
the detail says clean. The verdict word and the exit codes did not change, by the owner's decision.

## H-004 - the proxy destroyed the evidence and every gate reported correctly on what was left

**Found:** 2026-12-07, by the chain runner's first real arm; it had read as a mysterious non-zero exit
for two days.

**What happened.** `zt_trace.py` recorded the request but never forwarded the body. Every POST through
it sent a `Content-Length` with no bytes behind it, the target waited, the upstream timed out, and the
arm died - so a write-based finding could not prove clean, and one came back as "the observable is
absent from both runs". The gate was not wrong: it read what the proxy handed it. The proxy had
silently destroyed the evidence first.

**What changed.** The chain runner's fix is landed in `scripts/zt_trace.py`: the body is read and
forwarded, with the original kept as `zt_trace.py.orig` beside it. Verdict logic, controls and
thresholds untouched. `scripts/zt_trace_selftest.py` posts a known body through the proxy to a local
upstream and fails when the upstream does not receive it; it is a step in `harness.yml`, loopback only,
no estate traffic. It fails on the pre-fix file, which is the only reason to trust it.

**Why it matters beyond this file.** This is the clearest example in the estate of a gate that reports
correctly on evidence something else destroyed. Any component that sits between an arm and its target
can do this, and the failure is invisible until something depends on the part being destroyed. The
test for a component like that is not "does it run" but "does the far end receive what was sent".


## H-007 - `sha-cite` can only be green in the one checkout whose origin is the cited repository

**Found:** 2026-12-09, verifying a patch in a fresh clone: the applied tree was byte-identical to the
working clone, and `sha-cite` refused all eight commit citations in it while the working clone read clean.

**Status:** open, with the resolution decided on 2026-12-09 and recorded at the end of this entry. Not
implemented in the patch that found it: the resolution changes the citation format, so every existing note
moves, and that is a migration rather than a repair.

**The finding.** `scripts/sha-cite.py` derives the repository a checkout *is* from `git remote get-url
origin` (`origin_repo`), and refuses any citation that names a different owner/name. So the gate is green
only where origin is the canonical remote. A clone of the working clone has a local origin, and every note
in `_shared/patches/` that names `Tawffik/bounty-targets` is refused: not because the object is missing,
since the clone carries the full history and the hash resolves, but because the name does not match.

| where | command | result |
| --- | --- | --- |
| the working clone, origin `https://github.com/Tawffik/bounty-targets.git`, at `c49eb31b` | `python3 scripts/sha-cite.py --repo .` | `sha-cite/2  repo Tawffik/bounty-targets  CLEAN  8 commit citation(s) in 39 patch note(s)`, exit 0 |
| a fresh `git clone` of that clone, same commit, directory named `bounty-targets` | the same command | exit 1, `8 defect(s) of 8 citation(s)`, each one saying the note "cites 9e905c09 in Tawffik/bounty-targets, and this checkout is <the clone's origin>. A hash from Tawffik/bounty-targets cannot be read here" |

The failure log the gate writes is at `.git/sha-cite-failures.log` in the checkout that refused, and it
records the cwd, the object store and the head it judged, so the two runs above can be compared line for
line.

**Why it matters.** A fresh clone cannot run the loop at all. `sha-cite` is a blocking gate and the first in
the list, so on `46d8bd59` in a clone `gate-loop.py --pre-push` stops there and prints "8 of 39 gate(s) pass,
1 blocking red - sha-cite", with 30 gates never run: the coverage in a second checkout is not one red row,
it is zero gates. `harness-map --check` fails in a fresh clone too, at `c49eb31b` and again at `46d8bd59`,
on a tree nobody has changed, and the only row it wants changed is `sha-cite`. A gate that can only be run
by the person who made the checkout is not a gate. The first CI run in a clean checkout, and any second copy of
the repository, reports eight defects for a reason that has nothing to do with the code, and a reader
cannot tell that apart from eight bad citations. It also makes the harness's own proof column wrong
off-clone: `zt_selftest`'s `sha-cite` case reads unproven there because its control exits 1, so the column
reads `19 of 20` planted instead of 20.

**Same family.** The `state-now` fixture and this are one defect shape: a control whose result depends on
where the tree lives rather than on what the tree contains.

**The resolution, decided 2026-12-09, not implemented.** A citation carries the repository it belongs to as
part of the citation, and the gate compares that string instead of asking the local checkout what it is. The
check becomes two independent questions: does this note name the canonical repository, and does the object
exist in this checkout.

| checkout | names the canonical repo | object present | verdict |
| --- | --- | --- | --- |
| the working clone | yes | yes | pass |
| a mirror, a second copy, a CI checkout | yes | yes | pass, because the name is text and the object is present |
| a note citing another team's repository | no, it names that team's | whatever that checkout holds | pass only against its own repository, which is correct |
| a checkout with the object but a different origin | yes | yes | pass: origin is not consulted at all, so the false negative is gone |
| the note names the canonical repository and the object is absent | yes | no | **defect**, which is the case the gate exists for, and now the only one |

**Fix this before H-008.** If only one of the two can be fixed, this one goes first: `sha-cite` stops the loop
from running at all in a second checkout, while H-008's fixtures only mislead a reader who got that far.

**Why it is a migration.** Every note in `_shared/patches/` cites a bare hash today: the gate reports 8
commit citations across 39 notes. Changing the format means touching all of them, so the format change and
the gate change land together, either with the gate reading both shapes until the last note moves or with
the notes moved in one commit and the gate changed after it.

**What is not the fix.** Accepting any checkout that happens to contain the hash. That deletes the first
question rather than answering it: the point of a citation is that it names the repository it belongs to.

## H-008 - a fixture that reads the clock can red its own control at an hour nobody is watching

**Found:** 2026-12-09, sweeping every clock read in `scripts/zt_selftest.py` after the state-now fixture red
three controls by committing one second behind its own stamp.

**Why this is not H-007.** H-007 is one gate, `sha-cite`, and one dependency, the checkout's `origin`
remote. This entry is the selftest's own fixtures and a different dependency, the wall clock: it does not
cover `sha-cite`, and the sha-cite resolution does not touch it. What the two share is the family below, in
which H-007's entry names the state-now fixture as an example of a control whose result depends on something
other than the tree's content - and this entry is the sweep of that class, so the state-now fixture is the
first row of the table. Two findings, two ids: the file's own "Numbering, corrected 2026-12-07" note is why,
since H-002 and H-003 were each used twice and a citation to either became ambiguous, which is worse now
that a lane brief cites these ids.

**The family.** Three controls found tonight, and the shape is the same in each: the verdict is a fact about
the world rather than a fact about the tree.

- `sha-cite` (H-007) depends on the checkout's `origin` remote.
- the state-now fixtures depend on the wall clock.
- the `cve` link depends on a third party's rate limit: on tonight's push attempt `harness-run` refused it,
  exit 2 on both runs 33 seconds apart, each dying in 0.16 seconds with the advisory API answering both the
  critical and the high query with an HTTPError - an immediate refusal, not a timeout - on a link that had
  passed inside the previous push twenty minutes earlier. The landing lane owns that write-up and the fix (a
  cached advisory snapshot carrying its own date), which is a change to that link, not to this entry.

The same sentence is true of all three: a gate cannot be run by someone who does not have that dependency,
and a tree cannot be judged by a rule that is not about the tree.

**Which to fix first.** H-007 carries the order at the end of its entry and this one does not restate it: fix
H-007 first, and treat H-008 as the reason to pin a fixture rather than to trust the hour.

Thirteen clock reads across eight cases: one was live, one is safe by construction, and the rest run on
margins.

| case | the two reads | margin | what a crossing looks like |
| --- | --- | --- | --- |
| `state-now`, `-coverage`, `-stamp` | stamp written, then the commit that must be older | none (was red) | control red, "STATE-NOW.md is stamped ... older than the newest commit" |
| `bounty-cadence` | staged commit at now vs the working day from local midnight | none at 23:59:59 | control red, "4 finding(s) against 4 live row(s)": every live row reads stale |
| `harness-scope` | commit, then `finished`, which must be newer | none, and safe: the write follows the commit in the fixture | control red, "STALE STATE (run is older than a commit that changes what a run does)" |
| `knowledge-measure` | scoreboard `date.today()` vs the gate's today | 7 days | red at "8 day(s) ago, over its own 7-day bar" |
| `agent-table` | staged commit at now vs a 6h alarm bar | 6 hours | red at a commit 9h back, "2 alarm(s)" |
| `ingest-fresh` | `fetched_at` now vs a 24h cadence | 24 hours | red at a snapshot 25h old |
| `clock-free` | planted `datetime.now()` vs the check's +12-day regeneration | 12 days | the plant is the seeded defect |
| `queue-ahead` | real register dates vs `date.today()`, `STALE_DAYS=30` | 30 days | cannot flip the control: the case runs `ahead.py` without `--fail-on-stale` |

**What changed.** `gitify()` takes a `stamp`, and each case passes its own: `bounty-cadence` pins its commit
to today 12:00 local, so the commit is on the gate's working day whatever hour the loop runs, and
`agent-table` keeps its commit at now because its bar is an age in hours. One shared pin would have traded
one latent defect for another. The pin is what decides the verdict, not the clock: with it the staged commit
reads `2026-12-09T12:00:00+02:00` and the control is green; moved back to `2026-12-08T23:59:59+02:00` the
case refuses.

**Why it matters beyond this file.** A case that reds only between 23:59:59 and midnight is worse than one
that is always red: the person who sees it is the one running late at night, they will assume the tree is
broken, and the next person is told to ignore that case. The margin column is the part that makes "we
checked the fixtures" something a reader can act on when one of them starts reding at an odd hour.

## H-009 - the `cve` link's verdict is a fact about a third party's API, not about the tree

**This entry is the cve member of the family H-008 describes.** H-008 owns the selftest's fixtures and the wall clock; this one owns the external dependency, and it carries only its own detail rather than restating the family.

**What happened.** On 2026-12-09 at 04:47, `scripts/harness-run.py --repo . --from data` refused three times in a row with `harness-run: cve FAIL - exited 2`, and because `harness-run` is a blocking gate, `scripts/push.py` refused the push behind it: `push refused: the gate list is not green (exit 1)`. The link's own log says `::error::the advisory API returned nothing usable (critical: HTTPError; high: HTTPError)`.

**Evidence, all from this tree.** Three runs between 04:47:31 and 04:47:55, each exit 2 in 0.16s; the run's own summary `1 of 9 link(s) passed, stopped at cve (exited 2)`; evidence logs `_shared/harness-evidence/20261209T024731Z-cve.log` and its `-024740Z` sibling; and the same link passing inside the push at `2a4bb910d` (Tawffik/bounty-targets) at 04:45:43, forty minutes after the previous green run. 0.16s rules out a timeout: this is an immediate refusal, not a slow network.

**What the fix would be, not implemented tonight.** The link caches its advisory response in the tree with the date it was fetched, and refuses when the cache is missing or older than its own stated limit. Then a third party's rate limit cannot block a push, and a stale cache is a fact a reader can see and judge instead of a red row that looks like our fault. The bar moves from "can I reach the API" to "is the recorded answer still young enough to mean something", which is a question about the tree.

**Order.** This entry claims no place in the queue. A gate whose result depends on a third party is a design fault, not a priority question, and it blocks every push while it refuses. The fix is the cache above, and changing a blocking gate at five in the morning to let a documentation commit through is the trade this estate has already made wrong.

**Numbering.** H-008 is the bounty-cadence re-cut; this takes H-009 so two entries never claim one id.

---

## H-010 - BugBountyCI's hunter workflow cannot run end to end: 11 of the 18 secrets it references are not configured

**Found:** 2026-12-12 06:38 EET, reading `Tawffik/BugBountyCI` at `be3ceba248505400d592540884a0d380ca536395` (469 files,
265 `.py`) and the repository's own Actions secrets page. Names only were read; no value was opened and nothing was run.

**The number: 18 secrets referenced, 8 available, 11 missing.** `.github/workflows/zero-track-hunter.yml` is 350,712 bytes
and references 18 distinct secret names (three apparent extras - `secrets.txt`, `secrets.json`, `secrets.yml` - are
filenames in its prose, not secrets, and are excluded). The repository's Actions secrets page lists **7**:
`BBCI_GH_TOKEN`, `EXPERIENTIAL_LABS_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`,
`TELEGRAM_BOT_TOKEN`, `WORKFLOW_PAT`. `GITHUB_TOKEN` is issued by the runner, so 8 of the 18 are available.

**The 11 that are not:** `ANTHROPIC_API_KEY`, `AUTH_COOKIE`, `AUTH_HEADER`, `CEREBRAS_API_KEY`, `DISCORD_WEBHOOK`,
`OPENAI_API_KEY`, `PDCP_API_KEY`, `TOKENROUTER_API_KEY`, `TOR_BRIDGE_LINES`, `URLSCAN_API_KEY`, `VIRUSTOTAL_API_KEY`.

**Why it is structural rather than local.** The workflow is generated, and its model section references one key per
provider it can route to, so every provider added to the pool adds a secret that must be configured by hand in a
repository settings page - a place no gate reads and no lane can set. The same shape appears twice more in the same repo:
five workflows sit under `.github/workflows/_legacy_disabled/` with their extensions renamed so they cannot run, and
`.github/workflows/_payload/` holds seven base64 parts (`part_0.b64` to `part_6.b64`) that the workflow reconstitutes at
run time, which is a dependency on the repository's own payload rather than on anything a runner provides.

**What this means for the L10 item ("audit the repo and the flow read-only and rank what actually blocks a real run").**
This is the first-ranked blocker and it is not a code defect: the flow is written and the keys are not there. A lane
cannot close it, because setting a secret is a repository-owner action on his account, and buying the missing providers
is money.

**What the fix would be, not implemented tonight.** Two parts, and the second is the one that matters: configure the keys
he already holds, and make the workflow skip the stages whose key is absent and write `not measured: <secret> absent` into
the run artifact, so a missing key produces a named gap rather than a red run that looks like a broken pipeline. That is
the estate's own rule - an unread subject is not a pass and is not a failure either, it is `NOT-MEASURED`
(`scripts/gate-loop.py`, the closing-counts line).

**Numbering.** H-010; the file's highest entry was H-009.
