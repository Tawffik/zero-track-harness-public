# DESIGN - how this system is designed, and how to run it without me

**What was at this path before.** Until 9 December 2026 this path held his own words, and it was moved to the private repository `Tawffik/owner-words` at `DESIGN.md` when this repository was public, with a one-line pointer left behind. The pointer is replaced here by the system design. This page is not his words and quotes none of his messages verbatim; the earlier file remains in this repository's history and in `owner-words`.

**Written 11 December 2026**, in `Tawffik/bounty-targets`, against `main` as it stood that night (the playbook at v2.8.2, the gate list at 42 checks). It exists because the parts were all written down somewhere and no single page said how they fit: the playbook is a method, the programme directories are work, `_shared/` is state, and nothing joined them. A reader who has lost every conversation should be able to open this page, follow it to the files it names, and run a night.

**The design-method record.** He asked at 08:48:04 on 2026-12-11 (`01M9HXQRNWMZ7HBGDB54HS79Y8`) for the design method itself to be written down, so a page or a render is rebuilt to the method and not to somebody's memory. That record is `DESIGN-METHOD.md` in the private `Tawffik/owner-words`, written 2026-12-12: his requirements quoted with their ids, the method lines they force, and what still does not exist. It is not copied here, because it quotes him.

**What this page is not.** It is not a second copy of any file it names. Where a rule matters, the rule lives in the file that owns it and this page points there. If this page and an owning file disagree, the owning file wins and this page is wrong until it is corrected.

**The one-line version.** A night is one target, worked from a written method, with every attempt recorded as it happens and every claim carrying the evidence and the grade it deserves.

---

## 1. Purpose, and the one sentence a night is judged by

The estate exists to produce one thing: **a finding that a programme accepts and pays for**, on a target whose scope was read, proven end to end by a chain another agent can re-run cold from the files alone.

That is the goal because it is his, stated more than once and recorded in his own words in `MEMORY.md` (rule 00: one integrated project that produces a result, not a new project every week; rule 2: money is the only measure, activity is not output; rule 3: nothing counts unless it would be accepted and paid). The measured version of it is three rows in `FINISH-LINES.md`: six accepted findings by 2027-03-31, a non-zero amount received, and false-positive verdicts at or below 23% of answered reports.

**The sentence a night is judged by.** Every attempt begins with one line in its header, written before any request:

```
impact: <whose data, or which capability, reached by which request>
```

An attempt whose sentence cannot be written does not start. A night whose phase 0 cannot produce a rung-iv or rung-v sentence does not go on to phase 1. That is the top of the method and the reason it is portable: the sentence is written per attempt, not per programme, so the same rule works on a target nobody has looked at yet.

**What the sentence does not do, said plainly because the file itself says it.** An acceptance review tested the sentence rule against the playbook's own register of paid findings and it failed as a predictor: five of the ten paid rows are not sentences about a third party, and seven rows that do name other people's data paid nothing. What actually decides whether a finding pays is programme type first, severity second, the sentence third. The sentence remains the writing instruction, the way a finding is made legible; it is not the predictor, and the playbook no longer opens with it as one. A reader who treats the sentence as a promise will be wrong about money and right about craft.

---

## 2. The method: one playbook, its phases, and the attempt record

### 2.1 The playbook

`playbooks/information-disclosure-plan.md`, version 2.8.2, 21 sections. It is a field playbook, not a class skill: it carries no class falsifier and does not count as class coverage. It is target-agnostic by construction, and that is deliberate: nothing in the method names a programme, a host set, a user agent or a rate limit, because those are filled into the per-target checklist in §13 at run time, before the first request. A step cannot contradict a programme's scope if the step carries no programme inside it.

It is made of six parts, and the order matters:

1. **The chains (§1).** The executable method. Each chain starts from an observation, says what that observation lets you do next, what proves it, and what makes it a report. A chain crosses two disciplines; a chain that only walks a hunter's own recon steps is a scanner instruction.
2. **The judgement layer (§2 to §5).** The invariant, the control, the oracle and the impact ladder (rungs i to v). This is the part a competent hunter does not have written down, and it is what decides whether an artefact is a finding or a hygiene note.
3. **The people lane (§1b).** Twenty-four scenarios where the control is a human decision rather than a file.
4. **The sourcing lane (§1c).** Thirty-four places where a company's own material sits in public, ranked by what the register has ever paid for them.
5. **The three sections that make it a system (§14a to §14c).** The attempt record, the selection and abandon rule, and the authenticated position. The chains say what to send; these say what has already been sent, where it is worth sending, and from which identity.
6. **The evidence layer (§6 to §12).** The classes with numbered steps, the money-by-class table that allocates a night, five angles outside the classes (§6a), the graded sources, the benchmark, and the honest limits.

### 2.2 Phase 0, and the run-sheet

The run-sheet is §14. It is ordered by what a night is worth, not by class number. The money table in §6 decides the order, and the phase numbers exist so a report can say which row produced the proof. The order is D9 first (phases 1 to 3), then D7 (4 and 5), then D8 (6 and 7), then D6 (8 and 9), then D1 (10 and 11); phases 12 to 17 come last and only after a D9 sentence has been tried and failed, because D2, D5, D4, D3 and D10 show no dollar figure on any row.

**Phase 0 is the only row that is not about money.** It produces the surface and the sentence: a dated host list with a first-seen date per row, the bundle and parameter inventory, and one `impact:` sentence per attempt at rung iv or v. It reads four things before anything else:

- the target's attempt record (§14a), so the night does not re-run last week's negative;
- `_shared/ERRORS.md`, so the mistakes already made are in front of the person about to make them again;
- the programme's row in the selection table (§14b), because a sentence about a class the programme does not pay for is a sentence about nothing;
- the test-account clause with the date it was read (§14c), because every class whose proof needs two positions is unmeasurable without it.

**The unit of a night is one host through phases 1 to 17, or ten hosts through phase 0 only, and never both.** One class per host per pass, because a host with three half-run classes has produced no proof for any of them. Every phase from 1 onwards is traffic against a host the programme owns, and so is phase 0's active half; only phase 0's third-party sources touch nothing the programme owns.

### 2.3 The attempt record, and why a row is not done until it is written

The playbook tells a lane to write an `impact:` sentence into "the attempt header" in five places, and for a long time it never said what the header was, where it lived, or who read it. §14a now defines it: **one append-only file per target, one row per attempt, never edited in place.** A correction is a new row that names the row it corrects.

Eleven fields, every one a value the attempt already produced:

| # | Field | Why the record needs it |
|---|---|---|
| 1 | Programme, platform, page URL, date read | the row cannot be read against a policy that has changed since |
| 2 | Host, and the scope line that puts it in scope | a finding on an unscoped host is not a finding, and the record is where that is caught |
| 3 | Path or route, as requested | the dedupe key |
| 4 | Phase and chain | which instrument produced it, so the next night knows what has been tried |
| 5 | The request as sent: method, path, the headers that mattered | reproducible without reading the transcript |
| 6 | Status, content type, size, first bytes | the measurement, not the impression |
| 7 | The control's result | a positive without a refused sibling is not a positive |
| 8 | Rung (i to v) and the in-scope asset it lands on | the impact rule, made durable |
| 9 | The third party named, or the word **lead** | the sentence's subject |
| 10 | Verdict: Closed, Clean negative, or Unmeasured with the blocker named | so a later pass does not re-run a negative |
| 11 | Date, and the account label if one was used | who proved it, and from which identity |

**Why a row is not done until it is written.** An attempt that produced a proof and left no row has produced a proof nobody can find again. That is not a filing preference, it is the failure the estate measures: 0 of 130 Doctolib cells terminal, 85 Cloudinary recon sheets never mapped, because a method with no record cannot tell a second pass from a first one. Three rules make it a record rather than a diary: phase 0 reads it before anything else and the phase cannot close without that read being recorded; a row is not done until its record is written; and the file is committed in the same patch as the write-up it supports, so the record and the finding cannot drift apart.

**Where it lives, and the inconsistency.** §14a names `_knowledge/targets/<target>/ATTEMPTS.md`. The programme directories also carry `programmes/<slug>/attempts/`, one file per attempt, and the live target on 11 December keeps its rows in `programmes/eternal/findings/` instead. All three are append-only records with the same eleven fields; no gate reconciles the paths. A lane opens the target's own directory and follows whichever shape is already there. This is a real inconsistency in the tree, recorded here so nobody discovers it at three in the morning and invents a fourth.

---

## 3. The lanes

### 3.1 What a lane owns

A lane is a unit of work with one owner, one result, and one set of files it may write. The registration is `_shared/AGENT-TASKS.md` (one row per lane: the agent, the result, the benchmark that measures it, the alarm, where it returns, what brings it back) and `_knowledge/LANES.md` (generated: which project, which lane, which surface, which agent, and the last recorded cell).

The kinds of lane, and what each owns:

| Kind | What it owns | Where its output lands |
|---|---|---|
| **Target lanes** (recon, api, frontend, storage, mobile, chains) | one arm of one target: the requests, the rows, the leads | the target's `findings/` or `attempts/` |
| **The plan lane** | the campaign plan for one target: the arms, the instruments, the order, the dead arms and the exclusion that kills each | `programmes/<target>/PLAN.md` |
| **The knowledge lane** | the class library, the sources, the graded register | `_knowledge/` |
| **The harness lane** | the gates, the scripts, the self-tests | `scripts/` |
| **The lifecycle and push lane** | the estate's landing: state, index, the push itself | `STATE-NOW.md`, `_shared/NEXT.md`, `programmes/_INDEX.md` |
| **The evidence lane** | the captures, the replay record, the report before filing | `programmes/<target>/03-evidence/`, `04-reports/` |

One rule carries the rest: **one writer per file.** Every file has exactly one owning lane. A lane that needs a change in a file it does not own sends a patch (path, exact anchor text, replacement, why) and does not write the file. A lane that finds its own file written by someone else stops, reports the collision with both shas, and does not resolve it by rebasing.

### 3.2 Parallel lanes on one target

Eternal, 11 December 2026, is the worked example and it is the shape to copy.

One target, four lanes, one night, running at once rather than one after another. The plan lane wrote `programmes/eternal/PLAN.md` first, fast, because the other three were already working and needed the arms in front of them. The plan names four arms with one dependency: **A3 host population** feeds everyone, because a host list is the input to A1, A2 and A4, and **A4's bundle strings** are the input to A1 and A2.

| Arm | Lane | Instrument | What would prove it |
|---|---|---|---|
| A3 | host lane | certificate transparency, passive DNS, DNS resolution against tier patterns, CNAMEs into claimable services | a name that resolves and answers an anonymous request with data behind it |
| A4 | plan lane, own arm | served bundles, source maps, public repos and packages, exposed config reached from a bundle string | a key that opens something of theirs, or an internal host or bucket name that A1/A2 then open |
| A2 | api lane | API base hosts and paths from binaries and bundles, requested with no session; JSON twins; staging twins | an endpoint that answers an anonymous caller with another customer's record |
| A1 | storage lane | bucket and project names derived from bundles and app configs; anonymous object read, first bytes | an object served anonymously that contains customer records |

**How the work divides.** Each lane takes one arm and one file. The division is by surface, not by class, so two lanes never send the same request: A1 reads objects, A2 reads endpoints, A3 reads DNS and certificates, A4 reads what the company publishes about itself. Where two arms would touch the same host, the plan says which arm owns it and the other lane records the lead instead.

**How they hand findings to each other.** Through `programmes/<target>/findings/`, which is a directory of one file per lane plus a `README.md` that states the row format and the rules once. Each file carries a "Leads out to other lanes" table and a "Leads in from other lanes" table. A4's first pass on Eternal handed A2 a development API origin shipped in a production bundle, a set of seller-side routes behind an OTP, and a Tier-1 webroute named by first-party code; it handed A3 three in-scope hosts and, separately, five third-party hosts that must not be tested because they belong to another company. That is the hand-off: a row, the lane it goes to, and one line saying why it matters.

**The reading rule is what makes it work.** Every lane reads the whole directory before it starts work, and again before it stops. Not its own file: the directory. That is how a bucket name found in one lane's bundle becomes the storage lane's next request, and how two lanes meeting on the same host get noticed before both spend an hour there. The plan lane, which owns one arm itself, is also the lane that sees all four files, so it is the one that notices the collision.

### 3.3 Why one file per lane

Because a shared file is a commit fight. Four lanes appending to one document produce a rebase every few minutes, and the loser's rows vanish silently; the estate has already had a lane's column land on another lane's rows. One file per lane means a lane never waits for another lane's lock, a collision is impossible by construction, and the diff of a night is readable: one file per arm, each row carrying its own verdict.

It also makes the record honest under loss. If a lane dies mid-night, its file is whatever it had written, and the other three files are untouched. Nothing has to be reconstructed from a chat.

### 3.4 What a lane reports

To main, in one message: what it did, what it found, what changed, what is blocked, and the exact question that unblocks it. To the tree: the file, in the same commit as the evidence for it. A lane reports a landing from the diff (`git show --name-only --pretty=format: <sha>`), never from the commit message. A file list that disagrees with the message is a finding, not a detail.

---

## 4. The memory: every file that carries state

The rule underneath all of it: **a chat is not a record.** A lane that was reset, compacted, or never existed must be able to pick up the work without asking a human anything. If it is not at a path in the primary repository, it is not delivered, and nothing in a chat should be relied on to survive that lane's next run.

### 4.1 The estate-wide files

| File | What it owns | Who writes it | How often | If it is lost |
|---|---|---|---|---|
| `_shared/STATE.md` | the night's state in one screen: the lane, the open target, the blocker, the next step, the money line, the decisions required | the lane that moved last, in the same commit as the move | at each close, and at least hourly on a live night | read `_shared/NEXT.md` and `STATE-NOW.md` instead; the state is recoverable from the last three commits, and the loss is visible because the next close rewrites it whole |
| `_shared/TIMELINE.md` | the turning points of the whole working relationship, newest last: a decision, a correction, a delivery, a target chosen or dropped, a constraint discovered, each with the message id or commit it came from | the timeline lane, appended | when a turning point happens, not per message | the turning points are re-derivable from the conversation record and the commit log, at a cost of hours; this is the file whose loss hurts most, because nothing else records why a decision was made |
| `_shared/ERRORS.md` | every mistake made and corrected, newest last: when, what was wrong, how it was caught, what changed afterwards | the errors lane, appended | when a mistake is caught and corrected | the same mistakes recur, which is the reason this file is a gate rather than a reference (see §5.2) |
| `_shared/COMMITMENTS.md` | what he asked for and what was promised, with the status of each | the lane that takes the request | when a request is taken and when it is delivered | the record today is `COMMITMENTS-2026-12-07-08.md` at the repo root, covering 7 and 8 December only. **A standing `_shared/COMMITMENTS.md` does not yet exist**, and that is a gap, not a detail: the promise register is currently a dated snapshot, so anything promised after 8 December is only in a chat |
| `_shared/NEXT.md` | the next action per lane, one row each, with the sha that moved it | each lane, its own row, in the commit that moves it | every time a lane moves | `STATE-NOW.md` carries the detail and the index carries the queue; `NEXT.md` wins over `STATE-NOW.md` where they disagree, because its row carries a sha and a sha can be checked |
| `STATE-NOW.md` (root) | what is filed, what is dead and on which clause, what is running, plus lane freshness | the lifecycle lane, regenerated whole | at each estate landing | rebuilt from the programme directories and the submissions register by `scripts/gen_state_now.py`; a rewrite, never an append |
| `_shared/OWNER-RULES.md` | his numbered rules, dated, each with its message id | the owner-directives lane | when he rules | not recoverable in his own words from anywhere else; the conversation record holds the messages, the numbering does not |
| `_knowledge/LANES.md` | which lane owns which file, project and surface | generated by `scripts/lanes.py`, never edited | on a lane registration, or when a row looks wrong | regenerate it: the registration is `_knowledge/lanes-registered.json` |
| `programmes/_INDEX.md` | every programme, its state, its next action, its evidence, its money | hand-edited, one row per change | when a programme's state changes | the per-programme `STATE.md` wins over it, so the index can be rebuilt from the directories; it is a view, not the record |
| `submissions/LEDGER.md` and `submissions/OUTCOMES.md` | what was filed and what came back, with the platform's own substate | the filing lane | at each filing and each response | not recoverable: the platforms hold the submissions, the estate holds what they meant |

### 4.2 The per-target files

One directory per programme, and inside it:

| File | What it owns | Who writes it | How often | If it is lost |
|---|---|---|---|---|
| `TARGET.md` (or `SCOPE.md`, or `scope.md`, all three in use) | the in-scope assets with the sentence that authorises each, the exclusion list quoted, the reward bands, the date each was read, the wildcard answer, the target type W1 to W6 | the lane that reads the page | whenever the page is read, and on a programme watch | re-read the programme page; nothing else may stand in for it, because a second-hand scope list is how a target came to sit in the repo while its own terms said blocked |
| `PLAN.md` | the arms, the instruments, the order, the dead arms with the exclusion that kills each, the hours | the plan lane | once per target, revised when an arm dies | the night becomes improvisation; this is the file that makes parallel lanes possible |
| `attempts/` or `ATTEMPTS.md` | one row per attempt, eleven fields, append-only | every lane that sends a request, its own rows | as each attempt happens, in the same commit as the write-up | the night has no memory: negatives get re-run, duplicates get missed, and a proof exists with nobody able to find it again |
| `IDENTITIES.md` | one row per account used: label, the programme it was created under, the date created, what data it holds, what it can reach, and every attempt row it appears in | the lane that creates the account | when an account is created or used | no finding may be proved from an identity we cannot name, so the affected rows become unprovable, not merely untidy |
| `findings/` | one file per lane, the live rows and the leads in and out | each lane, its own file, append-only | continuously during a parallel night | the other lanes' hand-offs are gone; the rows survive in the attempt record if it was written |
| `STATE.md` | where this programme actually stands | its lane | at each move | recoverable from `attempts/` and the index, slowly |
| `LEDGER.json` | the coverage grid: assets by classes, with a terminal verdict per cell | the harness | when a cell closes | the coverage number is the estate's honesty about how much it has actually tested; losing it does not lose the tests, only the count of what is left |

### 4.3 The research index

`research/<date>/INDEX.md` is the register of one build: every artefact, what it decided, and whether it is merged, held, superseded or open. The 11 December index covers the information-disclosure build: sixteen artefacts, the critiques, the hunter chains, the recombinations, the world-first chains, the post-mortem and the programme comparison. Its rule is that no row is left as "open" without saying what stands in for it, and where a row's file disagrees with the plan, the disagreement is left standing rather than smoothed.

The playbook points at it in one line at the top, so a reader who opens only the playbook can reach everything the build produced. If the index is lost, the files are still in the directory and the plan's section references still name them; what is lost is the decision record, which of them was merged and which was refused, and that is the part a later lane would re-litigate.

### 4.4 The one thing memory cannot hold

The record holds what was done and what was decided. It does not hold his intent when he has not said it. That is why `_shared/OWNER-RULES.md` quotes him with message ids, why `NEXT.md` opens with a handover section of his own rulings, and why the lane that cannot find a decision writes the question to main instead of choosing for him. An agent that fills a gap in his intent with a plausible guess has corrupted the memory, not extended it.

---

## 5. The gates

Three gates, in order. Each one has a file that must be read and something that must be written before the next thing happens.

### 5.1 Before any work starts

1. `AGENTS.md` is the entry point, and `_shared/START-HERE.md` is the one read order. Read both.
2. `_shared/OWNER-RULES.md` first, because a numbered rule can refuse the target before anything else is read.
3. `_knowledge/CONTRACT.md`, which says who may write what, and `_knowledge/LANES.md` for the lane's own row.
4. `_shared/SELECTION-RULE.md`, the gates a target passes before a lane opens (see §7).
5. `STATE-NOW.md` at the root, then the lane's row in `_shared/NEXT.md`, then `_shared/AGENT-TASKS.md` for the lane's bar.
6. The target's own `PLAN.md` and its `attempts/` or `findings/`, before the first request.

**What must be written before work starts:** the lane's row in `NEXT.md` if it has none, and the first row of its attempt record naming what it is about to try. A lane that starts without a row is work off the books, and `_knowledge/LANES.md` counts those.

### 5.2 Before any request goes out

1. **The `impact:` sentence**, in the attempt header, at rung iv or v, written before the traffic.
2. **`_shared/ERRORS.md`, read in full, and the read recorded** in the header as `errors-read: <date time>`. This is the gate he asked for on 11 December, and it sits beside the attempt-record read because they are the same act: one record says what has been tried, the other says what went wrong when it was. The same mistakes recur because nothing forced the record in front of the person about to repeat them. It applies before any execution phase, and again before any rendered video or produced artefact is published, because a video is the most expensive way to repeat a mistake that is already written down.
3. **§13's checklist, all seventeen fields filled**, each with the date and the URL it was read on. Field 6 is the required identification header, field 7 the requests-per-second cap, field 8 the scanner clause, field 11 the test-account clause, field 17 the social-engineering exclusion. A field that cannot be filled is recorded as blank and the arm that depends on it does not run.
4. **The scope line** for the host, in the row, before the request.
5. **The traffic rules verbatim**: the required user agent, the cap, the labelling the page asks for. A step that cannot be run inside those is not run.

### 5.3 Before anything is submitted

1. **The duplicate floor.** Both duplicate columns closed: the programme's disclosed list read signed in, and the estate's own filing record read row by row, each with the date it was read. A pack that cannot name the date each was read is not ready.
2. **The proof replays without us.** The video is recorded live, in a real browser, against the live target, with the tooling on screen, set up before recording. Certainty comes before the recording: pick what we are already sure of, investigate, confirm a second time, and only then record. A recording that looks produced rather than performed does not count.
3. **The report states the impact in the terms a triager accepts or rejects on**, and carries the rung and the in-scope asset it lands on.
4. **Nothing is filed as him.** He files. The estate prepares the pack; the prohibitions in §6.5 are absolute.

---

## 6. The rules that do not bend

### 6.1 Scope

**A published policy is the authorisation.** That is his correction, and it is what makes programme work possible at all: a programme that publishes its scope has authorised testing inside it, and a lane does not ask permission again before every request.

What the authorisation covers is narrow and exact:

- an asset is in scope when **the programme's own scope text names it**, quoted with the date it was read. A repository in scope is not the product it ships;
- a host that matches a wildcard is in scope; a host that does not is not, even if it is clearly theirs;
- a host that the programme's **machine-readable asset list** marks `eligible_for_submission=false` or `eligible_for_bounty=false` is out of scope, even when a wildcard covers it and the scope text reads as though it does not. That list is the table the submission form itself uses, so it decides, and a lane that has not read it has not established scope. Eternal's own list is where this was learned: three `hyperpure.com` dev origins named by the production site's own code are marked false on both columns, and the design's §8.1 records the claim that died with them;
- an exclusion list is a boundary document, not a record of what has been reported. A name on it is more likely to belong to a customer or a third party, and deriving siblings from it is the highest-risk idea in the playbook;
- a numbered owner rule refuses a target outright, whatever its scope says (rule 55 refuses WordPress, rule 56 refuses GitLab).

### 6.2 The credential floor, and the per-programme override

For any credential or leaked-material finding, phase 0 fixes the action in advance so it is not left to judgement at three in the morning.

**The floor** is the minimum action that proves the material is live and the target's own: nothing read through it, no state changed, no lateral movement, and a write-up that describes existence and location rather than contents. It is GitHub's own restriction on its credential asset, quoted rather than paraphrased: "Do not test beyond the minimum needed to confirm validity ... Never use a credential to read data, change state, or move further into our systems."

**The override.** A single global rule walks a lane into an ineligible report at the second programme it touches. Cloudflare states that it validates credentials internally and that attempting to validate one yourself may make the report ineligible, which is stricter than the floor. So the selection table's sixth column carries, per programme, what that programme requires, quoted, with the date it was read. Where a programme is stricter than the floor, the programme wins and the liveness step does not run at all. Where a programme is looser, the floor stands: no programme's permission turns into an instruction to use a credential.

### 6.3 Traffic

- **The cap is the programme's, read off its page, and recorded as an assumption when the page names none.** The default assumption is one request per second, and it is written down rather than felt.
- **No burst above four**, and no scanner that generates significant volume.
- **The required identification header and user agent go on every request from the first request of the first phase**, not from the phase where someone remembers. A lane that believes a `curl` of `/.env` is passive sends it with a default user agent, which is how a programme ends.
- **One object, first bytes. Never a listing walk, never a download of a dump, never a count produced by walking an estate.**
- On Eternal that is 1 request per second or slower, `X-Hackerone: 0xtefa`, user agent `bounty-research-observation/1.0`, about 45 requests in a whole pass. When the target's bot mitigation started refusing every path from the same address after 31 chunk fetches, the lane recorded it as an instrument limitation and stopped; it did not rotate, retry or try to defeat the block.

### 6.4 Never using a credential

**No credential found is ever used. Not a read, not a liveness call, not "minimum verification".** The finding is its existence, its location, and what it exposes, never its contents. This is stricter than every programme's floor and stricter than GitHub's own rule, and it is deliberate: a lane that runs at zero cannot be walked into an ineligible report by a programme whose floor is lower. The plan records this as a marked deviation in both places it could be read, so neither can be read without the other.

### 6.5 The four prohibitions

From `_shared/READ-FIRST.md`, as absolutes:

- never file a report as him, and never send anything to a programme in his name;
- never sign an agreement that binds him;
- never spend money or a credit;
- never test a domain he has not authorised.

An exception is not yours to find. If one seems to apply, stop and put the question to main in one line.

---

## 7. The screens: the six criteria a programme must pass

Before a lane opens a target, the programme answers six things. This is §14b's selection table, one row per programme, one page, and the row is filled before phase 0 rather than after, because the largest decision in a night is where to point the method.

| # | Criterion | What it must hold | Where it comes from |
|---|---|---|---|
| 1 | **Pays, and the band** | whether the programme pays at all, then its Low/Medium/High/Critical bands **for this class**, not the headline top bounty | the programme's own page |
| 2 | **Ceiling** | the top of the band, which is the number that decides whether a night is worth it | the same page, with the CVSS mapping where it prints one |
| 3 | **Scanner policy** | whether automated-scanner findings are disqualified, quoted. Where the page is silent, assume it does | the page, verbatim |
| 4 | **Duplicate and repeat policy** | what counts as a duplicate, whether a repeat of a known class pays, the first-to-report rule, any paydown schedule | the page, verbatim |
| 5 | **Last terminal substate, with the date read** | what the programme last did with a report of this family: Resolved, Accepted, Informative, Won't fix | the platform's own programme page or hacktivity. If it was not read, the cell is blank and says so |
| 6 | **Credential-finding override, quoted, with the date read** | what this programme requires for a credential finding, and whether it is stricter than the floor | the programme's own page |

**The sort happens before phase 0.** Order the rows by expected value: pays first, then ceiling, then scope shape (a wildcard beats an allowlist, because an unlisted subdomain is out of scope even when it lists), then the absence of a scanner exclusion, then a repeat policy that pays. A programme that does not pay sorts below every programme that does, whatever its scope. And the sort is written down, because a lane that cannot say why it chose a target has chosen by habit.

**Two more screens sit above the six**, and they are refusals rather than scores:

- **G0, no numbered owner rule refuses it.** The rule is the owner's, so the gate is not a judgement: read the rules, find the number, stop.
- **G1 to G4** in `_shared/SELECTION-RULE.md`: the scope text names the asset, quoted; the classes that pay are alive on its exclusions; the surface a reading can reach produces the finding; and D-15 answers in one line, does this end in money, and if not, what would. Only G0 is written out in that file today. The rest are named and not written, which the file says is a gap and not a licence to invent them.

**The abandon rule, with N made explicit.** Three hours on one target with no terminal substate and the lane leaves. Leaving is recorded in the attempt record as a terminal substate of its own, "abandoned by rule", with the reason, so the next night does not restart it.

---

## 8. What the system does not yet have

*This section is written from the lanes that worked Eternal on the night of 11 December. Each was asked the same two questions, in its own findings file under a heading called STRONGEST: the strongest single thing its arm produced, and the one thing the system lacked that cost it real time. Their answers are attributed to the lane that gave them. A design document that only describes what exists is a description; this is the part that makes it useful.*

### 8.1 The lanes' answers, in their own words

**A1, storage and exposure.** The strongest single thing: `https://zwstatic.zomato.com/` is an S3 bucket, `zweb.zomato.com`, that any anonymous caller can list and read, on a **Tier 1** asset (`*.zomato.com`): 1000 keys on the first page, `IsTruncated=true`, 36,501,766 bytes in that page, 845 `.js` and 155 `.js.LICENSE.txt`, readable objects, and a 404 `NoSuchKey` control. Worth keeping because it is the only live, verified, in-scope, anonymously listable Eternal bucket any lane has, and its key space is a complete inventory of the Zomato web app's served bundles, a corpus for A4 and A2, even though its own contents are public build artefacts and therefore not the sentence.

**A1, the one thing the system lacked:** a host and storage inventory. There is no per-programme host list and no bucket-name corpus, so discovery was hand-built from four free sources that return very little for an estate this size (certificate transparency gave 71 names for `zomato.com`, 18 for `blinkit.com`, 12 for `hyperpure.com`, 14 for `district.in`). The class skill rightly forbids guessed bucket names, so the candidate set collapsed to the two names in Eternal's own disclosed reports; every lane re-derives the same surface by hand each night; and a code search across public repositories rate-limited after six queries on top of that.

**A2, the API and application layer.** The strongest single thing, after the scope list struck its first answer: the delivery-action family on the production origin `api.hyperpure.com`, `/consumer/order/delivery_action_details`, `/consumer/v1/digital_pod` and `/consumer/order/delivery_action_type`, which answer an anonymous caller with a structured refusal (`{"response":null}` and `INVALID_LINK`) on fabricated codes, are named by the production bundle, and are minted on the server rather than derivable from the client. It is an endpoint lead on an in-scope wildcard and not a finding, and the code space was not walked. **The answer it used to give is struck:** `devapi.hyperpure.com`, and `dev.hyperpure.com` and `devpod.hyperpure.com` with it, are explicit URL assets in Eternal's own machine-readable asset list marked `eligible_for_submission=false` and `eligible_for_bounty=false`, so a finding on any of them is worth nothing and the dev-origin work is recorded as method, not as a result. Source: `https://hackerone.com/teams/eternal/assets/download_csv.csv`, the list the programme's own submission form uses, 63 data rows, fetched at 04:19 EET on 11 December 2026.

**A2, the one thing the system lacked:** two things. No HTTP path to the Akamai-fronted Tier-1 domains without a browser session, which parked the whole Tier-1 surface (`zomato.com`, `blinkit.com`, `district.in`) for the block while the Tier-2 surface was the only one measurable. And no recorded per-app request-header recipe: `X-Client`, `HeaderRoute`, `APIVersion: 12.1` and `AppType` had to be recovered by reading a minified bundle, and without them 154 endpoints all read as a uniform `475` error that looks like a clean estate. A one-line "app headers per vertical" note in the programme file would have saved that hour.

**A3, host population.** The strongest single thing: `prodhpadmin.zomans.com` and the twenty-name Akamai EAA estate it sits in, production Hyperpure admin plus `hpadmin`, `hpadminpod`, `sentry`, `rpa`, `storeops`, `foodpark-erp`, `design-hub` and `archive-hub`, all on a Tier-1 wildcard. Worth keeping because it is the only place on this target where the company's internal application catalogue is published to the public internet in plain DNS, it cost nothing to obtain, and every name in it is an SSO-gated admin surface where a single misconfigured policy is a Critical rather than a hygiene finding.

**A3, the one thing the system lacked:** a passive-DNS or subdomain-enumeration source with an API. Certificate transparency alone produced 43 usable names for the whole of `zomato.com`, because the apex is covered by wildcard re-issuances; 74 of the 262 names, including the whole `zomans.com` block and the EAA estate, came from one free HTML-only aggregator that has no API and no rate contract. Four scrapers, a resolver and a resumable prober had to be hand-built to do what one enumeration call would have done, and certificate transparency's 404s and two-byte replies cost two retries each.

**A4, code and artefacts (the plan lane's own arm).** What still stands from this arm is the corpus and the way it was got: the served bundles it read from the production site are what named `devapi.hyperpure.com` and every API path the other arms tested, and reading a site's own code to find its surfaces is the method working. **Its strongest claim is struck with A2's**, because the origin it named is the same out-of-scope asset: `devapi.hyperpure.com` cannot be submitted, so the bundle work is recorded as a way of finding surfaces rather than as a surface. Its runner-up, `api-internal.edition.in`, an "internal" hostname shipped in `district.in`'s chunks, is a Tier-3 name and a lead, not a result.

**A4, the one thing the system lacked:** there is no way for a lane to write a file into the repository. Every other part of its task had a supported action; the shared record the lanes depend on did not, so the write path had to be assembled by hand, and every sibling lane pays that cost again unless it is told the shape of it. That is §8.2. Its second answer, smaller and just as expensive: the page reader returns a page as prose and drops `script[src]`, so the playbook's own D1 step 1 cannot be run with it. That is §8.3.

**Three limits that stand whatever any lane answered.**

- **The bundle arm cannot be finished from a plain HTTP client on this target.** After 31 chunk fetches and 9 probes, every `*.hyperpure.com` path from the same address returned Akamai `Access Denied`, including the homepage that answered 200 four minutes earlier; `zomato.com` and `district.in` answered 403 from the first request. The lane recorded the limitation and stopped, which is the correct behaviour and leaves three of four domains unread by that instrument.
- **The sixth selection column is blank on the live target.** Nothing has read Eternal's HackerOne hacktivity, because it is client-rendered and no browser lane was free, so no lane can say what the programme last did with a report of this family. That is the column that would price the night.
- **Every authenticated arm is parked on an SMS OTP to his phone.** The programme contemplates test accounts; the estate cannot reach a session without him, so every class whose proof needs two positions is unmeasurable tonight.

**The scope conflict is settled, and the rule that settled it.** The scope lane's reading was right and A2's first answer is dead. The programme's own machine-readable asset list, the same list its submission form uses, marks `devapi.hyperpure.com`, `dev.hyperpure.com` and `devpod.hyperpure.com` as `eligible_for_submission=false` and `eligible_for_bounty=false`. Two lanes fetched that list independently and both corrected their own rows against it, which is the behaviour the method asks for and the reason the correction is trustworthy. The rule this leaves behind outlives the night: **scope is decided by the programme's machine-readable asset list, not by a lane's reading of a scope page and not by a hostname looking in scope.** A lane that has not read that list has not established scope, and a row written against a scope page alone is provisional until it has. The scope lane's own strongest lead is untouched by the correction and stands: `api.zdev.net`, a public ingress on `*.zdev.net`, which the asset list marks submission- and bounty-eligible and which no lane had named before it.

### 8.2 The write path into the repository

**The gap.** A lane cannot write to the repository through any supported action. The shared record that every parallel lane depends on is the repository, so each lane assembles a push by hand: a repository credential obtained for the length of one push, a shallow clone, one commit, one push, and then the credential deleted. It is two minutes of work and ten minutes of discovery, and every lane pays the discovery again because nothing records it.

**The rule that matters more than the procedure.** The credential is a live key to his whole account. It exists for the length of one push, it is deleted immediately afterwards, and it never enters a commit, a message, a log or the clone's own configuration. Nothing about how it is obtained or where it is kept belongs in this repository, which is why this section describes the shape of the job and not the commands: a written-down credential recipe is a liability that outlives the night it was useful on.

**What it costs him.** A push that should be one supported action costs a lane ten minutes and a security decision, and the deletion is the step that gets forgotten. The fix is a supported write action for lanes, or a push lane that owns landing for everyone. Until one of those exists, this is the shape and the rule above is absolute.

### 8.3 Which instrument for which job

Tonight a lane lost time discovering that the page reader could not do the playbook's own first step. The rule, in one table:

| Job | Instrument | Why not the others |
|---|---|---|
| Read a public page as text, follow a link, check a policy page | the page reader | it returns prose and drops `script[src]`, so it cannot see what a page loads |
| Take the bundle path out of served HTML, then fetch the bundle | a plain HTTP client | the reader drops the script tags; a plain client sees them and returns bytes |
| The same, when the edge answers 403 to a plain client | a browser session, reading the page's own `script[src]` list and fetching from inside the session | the plain client is exactly what the edge blocks; retrying, rotating or disguising it is not an option, because it is the target's mitigation and not a puzzle |
| Anything that needs a session, a click, or JavaScript to render | a browser session | nothing else executes the page |
| A repository, a package registry, an API with a documented shape | the integration for that surface, or a plain client | the reader flattens structure |

**And the rule that sits above the table:** when the instrument cannot reach the surface, the row records **Unmeasured, blocker named** and the lane moves to the next arm. It does not escalate the request to defeat a mitigation, and it does not report a surface as clean because its tool could not see it.

---

## 9. Recovery: if the conversation and the memory both reset

Read in this order. The whole path is about twenty minutes and it needs no chat.

1. **`AGENTS.md`**, then **`_shared/START-HERE.md`**. The entry point and the one read order.
2. **`_shared/OWNER-RULES.md`**. His rules, numbered, with message ids. A refusal lives here.
3. **`_shared/READ-FIRST.md`**. The four prohibitions, and where everything else lives.
4. **`_knowledge/CONTRACT.md`**. Who may write what, one writer per file, what a patch is.
5. **`STATE-NOW.md`** at the root, then **`_shared/NEXT.md`** for the next action per lane, then **`FINISH-LINES.md`** for what counts as finished. `NEXT.md` wins over `STATE-NOW.md` where they disagree, because its row carries a sha.
6. **`_shared/AGENT-TASKS.md`** for the lane's bar, then **`_knowledge/LANES.md`** for the lane's row.
7. **`_shared/TIMELINE.md`** for how the work got here, then **`_shared/ERRORS.md`** for what has already gone wrong.
8. **`_shared/SELECTION-RULE.md`**, then **`programmes/_INDEX.md`** for the queue and the programme's state.
9. **The target's `PLAN.md`**, then its `attempts/` or `findings/`, then its `TARGET.md` or `SCOPE.md`.
10. **`playbooks/information-disclosure-plan.md`** for the method, and **`research/<date>/INDEX.md`** for the build that produced it.

**What to write first, before any work.** The lane's row in `NEXT.md` if it has none, and the first attempt row naming what it is about to try. Then work, and record as it happens. The estate has one test for whether this page works: a lane that was reset cold can run a night without asking a human a single question, and its record lets the next lane continue rather than restart.

---

**Where this page is wrong, and how it gets fixed.** It was written from the tree at 11 December 2026, and the tree moves. Two known disagreements are recorded here rather than smoothed: the attempt record has three homes (§2.3) and `_shared/COMMITMENTS.md` does not exist yet (§4.1). A reader who finds a third writes it here with the path and the line, and does not fix it silently in the file it describes.
