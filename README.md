# bounty-targets

## CI cannot run here: a private repository gets no runner, so every gate that matters runs locally

**Read this before trusting any green checkmark.** GitHub Actions has not executed a step in this repository since 2026-12-07T14:24:15Z, and it is not a broken workflow, a missing secret or a bad token. Measured 2026-12-16: 2,449 workflow runs exist and every one of the last twelve concluded `failure`; the two jobs opened in the API (`loop`, run 49676715729, and the newest `capture`) each report `runner_name: ""` and `steps: 0`, and each finished one to two seconds after it started. A job with no runner and no steps never reached the code. Actions permissions are not the cause either: `/actions/permissions` answers `enabled: true, allowed_actions: all`. `gates.yml` has never run at all - workflow 444171284, zero runs ever - which is why the 111 gates have never been executed by the harness.

**What runs instead.** `python3 scripts/gate-loop.py --repo .` runs the gates a lane can run locally, in dependency
order, unattended. Measured 2026-12-16, in this checkout:

- `python3 scripts/gate-loop.py --repo . --pre-push` finishes in **42 seconds** and answers **59 of 86 gates pass**. Of
  the rest: **14 blocking gates are red and were already red at `origin/main`** (`start-here`, `read-paths`,
  `timeline-path`, `registry-counts`, `radar-board`, `gate-modes`, `target-methodology`, `method-instance`,
  `programme-records`, `committer-gate`, `knowledge-measure`, `ingest-fresh`, `day-scope`,
  `scope-record-consistency`), 4 are NOT-MEASURED and 9 are NOT-PROVEN. `--pre-push` writes no state, by design.
- The full run, which is what writes `_shared/GATE-STATE.json` and `_shared/GATE-STATE.md`, **has not completed in
  this box**: three attempts were killed at 100s, 90s and 112s and the state file records all three in its own
  `interrupted_runs` with `finished_at: null`. A state file in that condition is an unfinished record and is not a
  green. The next fix is to split the slow gates (`secret-scan`, `harness-map`, `archive-check`) into their own
  invocation, which the script already supports with `--slow-only`, so each half finishes inside one call.

Its own docstring names the gates the loop does not cover (`zt_harness.py selftest`, `zt_selftest.py`,
`zt_trace_selftest.py`, `zt_review.py`, `zt_evidence.py`, `scope_timeline.py`), so a green there is a statement about
its list and not about `harness.yml`.

Every workflow run in this repository since 2026-12-07T14:24:15Z has been created and then died before a runner picked it up: the jobs report 0 steps, no runner is assigned, and the run's log archive is a 22-byte empty zip. The last run anywhere in this account that actually executed a step is Tawffik/bounty-targets run 47841464557 at 2026-12-07T14:24:15Z, which ran 25 steps on a hosted runner; the next run from the same push, one second later, has an empty archive. The Actions billing endpoint returns 403 for the automation token, so the cause cannot be read from here: an account owner has to check Settings, Billing, Actions. Until that is fixed, a green checkmark in this repository does not mean the code ran.

Cause, measured on 13 December: private repositories drew no runner while a public repository on the same account ran ten steps in the same minute. https://github.com/Tawffik/BugBountyCI/actions/runs/49160189137 (0 steps, no runner) beside https://github.com/Tawffik/hunter-runner-public/actions/runs/49160308861 (ten steps, success). It is the private-repository allowance, not the workflow and not the token.


**What this page is.** The project description for this repository: what the work is, what it is for, the stages it runs in, what exists today, what comes next, what results it must produce, how an agent starts, and what is out of scope. Every sentence that asserts something carries a source you can open, as `path:line` or a message id. Where the record contradicts itself the contradiction is written down in section 9 rather than smoothed over. Starting work here starts at `AGENTS.md`, which sends you to the rest; this page is the description, not the way in.

**Reading it needs the owner's session.** The repository is private: an anonymous clone is refused and the web path returns 404 to a caller without it, so this record is readable by a box that holds his credentials rather than by anyone. It is also read-only to lanes - no integration action creates a branch or a commit - so a lane reports a file and the push lane lands it.

## How a change gets pushed

- **The script.** `scripts/land.py` in this repository. `scripts/push.py` is the plain route underneath it; `land.py` is the same route plus a per-gate `--red 'gate :: reason'` declaration.
- **One install per clone, before any push.** `sh scripts/install-hooks.sh`. It puts `.githooks/pre-push` where git reads hooks from, because `core.hooksPath` is forced to `/dev/null` in this environment and `$GIT_DIR/hooks` holds only samples until something puts the real hook there. `scripts/push.sh` refuses to push when it cannot find an executable `pre-push`, and names both paths it looked in - a pass line that prints when nothing ran is worse than no gate (`_shared/FAILURE-LOG.md`, 2026-12-11).
- **The credential.** The box's git credential helper (`GIT_ASKPASS`), for the push only. No token goes in a file, a script, or a commit.
- **Where the vault path actually is.** `tools vault write-file --name "GitHub token Tawffik - all repos (replaces 'GitHub token Tawffik - active')" --key password --return-channel telegram` returns a path under `/home/sandbox/.vault/.../password`. **That path resolves in the workspace box and not in the tools box**: asked from the tools box the same path answers "no such file", and two lanes on 2026-12-15 read that as "the route does not exist" and reported themselves blocked on access while it was working. Check the workspace box first. Measured 2026-12-15T21:21+02:00: clone, branch, push and merge all worked through a credential helper reading that file, and the file was deleted after the last push. **Keep it for the session and delete it at the end, not after each push**: a lane that pushes repeatedly otherwise turns every push into a credential hunt, which is how one lane reported itself blocked on 2026-12-16T00:00 with the connection working the whole time. The sandbox also refuses `git remote set-url` ("The workspace git remote is managed by setup"), so push and pull through an explicit URL instead: `T=$(cat <path>) && git push "https://x-access-token:$T@github.com/OWNER/REPO.git" HEAD:main`, then read the remote back with `git ls-remote` against the same URL. The token never lands in `.git/config` that way.
- **A secret has a size ceiling.** A GitHub Actions secret cannot exceed 48 KB, so anything larger has to travel another
  way: a scope authority too large to be a secret travels as a committed base64 blob decoded at run time. The secret route
  it replaces is `BB_SCOPE_AUTHORITY_B64` in `.github/workflows/zero-track-hunter.yml`, decoded into
  `$BB_SCOPE_DATA/authoritative_scope.yaml` (`AUDIT-MAP-2026-12-15.md:45`, `_shared/FAILURE-LOG.md:77`).
- **The command.** `python3 scripts/land.py --red 'gate :: reason'` from the clone, once the patch is applied there: it refuses a dirty tree, runs the gate list, runs `message-claim` over the range, pushes, and reads the remote back.
- **Reach before the first commit.** `git ls-remote origin refs/heads/main` answers, and the report says it did. A lane that cannot reach the remote says so in the same run.
- **When another lane pushes first.** A rejected push is normal: several lanes land in the same hour. Stash the generator's rewrites of other programmes (`git stash`), `git rebase origin/main`, push, then `git stash drop` - never commit the stash, because those files are another lane's work.
- **Never run the estate-wide write to fix your own staleness.** `python3 scripts/zt_gate.py --repo . --write` rewrites 200+ files across every programme. Take only your own programme's generated files from that run; the rest is where two versions of one sentence come from.
- **If the rebase conflicts on a generated file,** regenerate it from your own inputs after rebasing and take your programme's file, rather than choosing a side in a merge.

Written 2026-12-09 against `main` at `24ec39b8a8019c4119bf7c9039162b0d0d812313`, read from a fresh clone of that commit. The tree has moved since: `main` is at `f1a0aa48` as this page is delivered, where the gate list reads 42 - 37 blocking and 5 advisory, which is what `scripts/gate-loop.py` holds and the knowledge lint reads 206 rows, 260 anchors and 212 resolving rather than 197, 234 and 185. Every figure below is the figure at `24ec39b8` and says so; the current ones are in the three project READMEs. **A re-cut at the landed head is due before this page is treated as current**, once the tree has stopped moving.

Requested by the owner by voice note, Telegram `82140110` and `82142397` (2026-12-09, 02:33 and 02:34 EET): a description of everything each project is supposed to do, has done and will reach, taken from the record and not from anyone's head.

## How a measurement goes wrong

**The rule.** An instrument that is too small does not fail, it returns a smaller number that looks like an answer. That is why every instance below was invisible when it happened: none of them errored.

Four instances in one night, one lane, 2026-12-15:

- **A projection.** `scripts/archive-check.py` read the record through `left(e.text, 300)` and carried 1,145 note ids. At 2,000 characters the same query finds 1,158. The verdict moved with the instrument, not with the archive: 557 missing voice notes became 565, against the same 593 manifest rows. Nothing errored. The number was plausible and low.
- **A statement limit.** The same query asked for the whole window in one statement times out at the database's 3 s limit. The gate then printed CANNOT CHECK, which a reader takes as "there is no data" rather than "there is no answer", and the fix was to bound the window rather than the patience.
- **A wall clock.** Twenty-five day-queries in one shell call hit a 45 s execution limit and the run was killed with 11 of the 25 days read. What it had already written looked like a complete list of days.
- **A window.** Day-sized windows still left five days that would not answer in one statement and had to be split into four-hour ones by hand. A window that is too wide is the same defect as a projection that is too short; the gate now quarters a failing window down to five minutes instead of leaving it to the next person.

**What to look at.** The instrument is a projection, a timeout or a window. The symptom is a number that is plausible and low - an id count, a row count, a "clean". Before trusting one, ask what it was cut off from.

---

## 1. What this is, and why it exists

One repository that holds the record of a bug-bounty estate. One folder per programme, and inside it the scope, the assets, the recon, the evidence, the findings with their status, and the notes behind them (`README.md:3-4` of the previous version of this page; the folder anatomy at `README.md:107-124`).

At this commit that is 34 programme folders, 27 of them with a `STATE.md` and a `LEDGER.json`, 13 with a scope file, 9 with a `findings/` directory, 23 attempt files and 39 evidence files. The counts and the command that produces them are in section 10. **Those counts are as of `24ec39b8` on 2026-12-09 and are not current:** at 2026-12-10 the tree holds 39 directories under `programmes/`, 35 of them carrying a `STATE.md`, so every number in this section is a reading of that commit rather than of today.

Around the programmes the repository carries the four things that make a finding worth reading: the knowledge the request came from (`_knowledge/`), the gate that decides whether a claim may be stated at all (`scripts/`), the state of every lane working here (`_shared/`), and the register of what was submitted and what it came to (`submissions/`).

**Why it exists.** Because a chat is not a record. A lane that was reset, compacted, or never existed must be able to pick up the work without asking a human anything: "If your conversation was reset, compacted, or never happened, nothing is lost: the record is in this repository" (`AGENTS.md:5-6`; the same rule at `_knowledge/CONTRACT.md:60-62`). It is his own instruction not to be the memory: "Do not make him the memory. One written reference, re-read before acting" (`MEMORY.md:41`, rule 4).

**What it is not.** Not tool code, not pipelines, not product repos: those stay where they are (`README.md:6`). Not a filing surface: nothing is filed with any programme from here (rule 1, `MEMORY.md:32-33`; `_knowledge/CONTRACT.md:125`). Not a second copy of anything: the rule on the page today is one record, single-copy (`_knowledge/CONTRACT.md:14-25`), though section 9 records why that rule now rests on a misreading.

## 2. The goal, stated as an outcome

**A finding that a programme accepts and pays for, on a target whose scope was read, proven end to end by a chain another agent can re-run cold from the files alone, with every claim in the record carrying the grade it deserves.**

That sentence is assembled from four of his own rules, not from judgement:

- One integrated project that produces a result, not a new project every week: "مشروع تكاملي واحد بينتج نتيجة، مش مشروع جديد كل شوية" (`MEMORY.md:23-26`, rule 00).
- Money is the only measure; activity is not output: "لسه مش عارف تعمل فلوس انت كداب عمال تسحلني في حجات بس" (`MEMORY.md:35-36`, rule 2).
- Nothing counts unless it would be accepted and paid: "لازم تثبت كلو بل أمبكت" (`MEMORY.md:38-39`, rule 3).
- The proof must replay without us, from the report alone (`MEMORY.md:69-71`, rule 17; `WORKING-STANDARD.md:26-32`).

**Where it stands against that goal today, in the record's own numbers.** Nothing has been filed by this estate, because he files and we never do (`submissions/_SUBMITTED.md:8-10`). What the register holds is read from `submissions/LEDGER.md` section 1 (built 2026-12-09; `submissions/OUTCOMES.md` section 5 reads the same 26 rows as O-01 to O-26): 26 rows, 17 answered - 16 adverse and 1 valid (L-21, a vendor fix with no payout) - 7 filed with no verdict, 2 never delivered, $0 paid. Nothing was accepted: the one valid row was reproduced and fixed by the vendor, and no programme has paid anything. The two older summaries that read "nothing has been filed" (`ESTATE.md:104`; `MEMORY.md:112`) predate that count. `_knowledge/economics/LEDGER-2026-12-08.md` is an older ledger on a narrower basis (14 verified adverse answers, 1 non-adverse worth $0, 0 paid) and is history, not the position. A project description that claimed otherwise would be the defect this estate spends its gates on.

**What the goal is not.** It is not more targets, and it is not throughput. Rule 18 is that ten targets beat twenty projects, and that the ten-target list he was offered was rejected as the same 22 programmes already in the repo (`MEMORY.md:73-76`, voice note `66038347`). Rule 15 is quality over volume, no filler to look busy (`MEMORY.md:64`).

## 3. The stages, and what each one looks like when it is done

The order a target is worked in is `_knowledge/METHOD.md`, and it is a gate, not advice: seven stages, each with a done-criterion someone else can check by reading the output (`_knowledge/METHOD.md:1-4`, `66-78`; restated at `_knowledge/CONTRACT.md:67-72`).

| Stage | The question it answers | Done when, and how someone else checks it | May a finding be filed from it |
| --- | --- | --- | --- |
| **S0 Authorisation** | May we work this at all, and what exactly is in scope? | the exclusion list and the in-scope list are quoted with the date read; every in-scope asset carries the sentence that authorises it; the wildcard question is answered `wildcard` or `named list`; the target type (W1 to W6) is named; the abandon numbers are copied in | no |
| **S1 Duplicate floor** | Has this asset and this class already been reported? | a `DUPECHECK.md` exists for the asset and class, or the ledger records the search that was run: sources, dates, result | no |
| **S2 Estate recon** | What exists, and what does each asset talk to? | every in-scope domain has a dated host list with a source per name; every host row has a technique, a first-seen date and a live-or-refused answer; every asset row names its auth model, its third parties, its render split and the bundle it was read from; zero empty cells | no |
| **S3 Endpoint inventory** | Is every main domain fully enumerated, not sampled? | the enumeration list is a file, and `recorded / seen = 1` per domain; every item is an `ENDPOINTS.md` row or an exclusion with a reason; every row has what it takes and what it returns | no |
| **S4 Identity and permission map** | Who can reach what, and as whom? | every way in is a row with a test state; the identities held are counted with their roles; the object model has one row per object type with its owner field and the endpoint that returns it | no |
| **S5 Endpoint sweep, connected** | What does each row do at each identity, and which rows disagree? | `tested rows / total rows` is recorded per asset; every untested row carries a reason and a date; every defect is a lead with an id and the rows it connects to | leads only |
| **S6 The chain** | What does one causal sequence do end to end, with a read-back? | one file carries the exact requests in order, the two observations that disagree, the read-back at each step, the control case, and the paragraph on what an attacker does not get; another agent can re-run it cold | **yes, file from here** |

Source of the table: `_knowledge/METHOD.md:70-78`. The stage detail, with the tools held and the tools named as missing, is `_knowledge/METHOD.md:80-223`.

**Three rules make the stage table a gate rather than a checklist:**

1. A target is in exactly one stage and that stage is written down in `_knowledge/targets/<target>/PIPELINE.md`. A target with no ledger has not entered the pipeline, and the work on it is a reading, not a hunt (`_knowledge/METHOD.md:22-23`).
2. A stage ends only when its done-criterion is met and the check is recorded. A stage that cannot be marked done keeps the target in that stage; it does not move forward because the lane is bored (`_knowledge/METHOD.md:24-27`).
3. A finding is filed from S6 and from nowhere else. A candidate may be opened at S5; the words of the report are written at S6 (`_knowledge/METHOD.md:227-228`). S0 to S4 are silent: nothing is filed from them, and a defect noticed inside them is written as a lead and waits (`_knowledge/METHOD.md:244-247`).

**A target ends one of three ways, and a target waiting on something has not ended:** `filed`, with its submission and queue row; `refused`, with the rule that refuses it and the message the rule came from; `exhausted`, with the lane's verdict and its time (`_knowledge/METHOD.md:230-242`). "Paused", "parked", "closed" and "waiting on something" appear in no row, because a reader cannot tell a rule closure from an unfinished target when the word is the same (`_knowledge/METHOD.md:240-242`).

**Keeping the stage true.** Any commit touching `programmes/<target>/**` or its `PIPELINE.md` triggers a recompile: the ledger is recompiled with `compiled_at` and `source_commit`, the stage is recomputed as the lowest stage whose done-criterion is not met, and the index row is regenerated from the ledger. A hand-typed coverage number in an index row is a defect (`_knowledge/METHOD.md:258-278`).

## 4. What is built today

Everything below was read or run at `24ec39b8`. A path in this table is a path that exists in this commit.

| Surface | Where it is | What is there at this commit |
| --- | --- | --- |
| The entry point | `AGENTS.md` | the one file allowed to call itself the start; `scripts/one-entry.py` refuses a second (`_knowledge/CONTRACT.md:42-43`) |
| State, one screen | `STATE-NOW.md` | stamped `2026-12-09T01:59:52+02:00`, 23 lanes, decisions waiting on him, and the two stale items (`STATE-NOW.md:3`, `7-19`, `45-51`, `65-70`) |
| Finish lines | `FINISH-LINES.md` | one row per open project with the counted remainder; 37 open rows plus a list of what is excluded as finished (`FINISH-LINES.md:7-46`) |
| The gate | `scripts/gate-loop.py`, `scripts/push.py`, `.githooks/pre-push` | 33 gates, 29 blocking and 4 advisory (`GATES` list at `scripts/gate-loop.py:42`; `harness-map` and `gate-modes` both read 33 at this commit) |
| Gate record | `_shared/GATE-STATE.md`, `_shared/GATE-STATE.json` | last run `2026-12-09T02:28:07+0200`, red none, rewritten by every run (`_shared/GATE-STATE.md:3-6`) |
| The harness chain | `scripts/harness-run.py`, `_shared/harness-links.json`, `_shared/HARNESS-STATE.md` | 10 links declared; last run `20261209T003255Z` on `fd4cfbcd7`, PASS 9 of 9 attempted, `fetch` held back (`_shared/HARNESS-STATE.md:3-6`) |
| The harness map | `scripts/harness-map.py` | CLEAN: 33 gates, 71 scripts, 0 orphans, 9 tools a person runs by hand |
| The knowledge library | `_knowledge/` | 15 subdirectories by stack and class; 64 `C` rows in `_knowledge/classes/PRIMITIVES.md` |
| The class library | `_knowledge/classes/knowledge/` | 9 class files plus `INDEX.md`, `MEASURE.md`, `CROSSWALK.json`; `knowledge-lint` reads rows 197, anchors 234, resolving 185, failures 0 |
| The method | `_knowledge/METHOD.md`, `_knowledge/targets/` | seven stages; `PIPELINE.md` for 5 targets: aiven, mattermost, okx, superdrug, wordpress-plugins |
| Field standards | `playbooks/` | 19 field files, one per field, each opening with its research date and what makes it stale (`playbooks/PLAYBOOKS.md:3-27`) |
| The programmes | `programmes/` | 34 folders, 27 `STATE.md` + `LEDGER.json`, 13 scope files, 9 `findings/`, 23 attempt files, 39 evidence files |
| The master index | `programmes/_INDEX.md` | 457 lines, one row per thing with state, next action, whose move, evidence and money (`programmes/_INDEX.md:1-13`, `41-72`) |
| The register | `submissions/` | `_QUEUE.md`, `_SUBMITTED.md`, `OUTCOMES.md`, `packages/`, `outcomes/` |
| The radar | `radar/` | `BOARD.md`, `pool.csv`, `programme_board.py`, `scope_board.py`, `radar_board.py`; the board matches the pool at 3,097 rows, 1,881 ranked (`radar/radar_board.py --check`, run here; also `STATE-NOW.md:29`) |
| The ingest | `_ingest/` | `MATRIX.md`, `INDEX.md`, `COVERAGE.md`, `notion/`, `scopes/`, `stars/`, `sources.json` |
| The tools | `tools/` | `oauthlab/`, `sd-harness/`, `video-harness/` (the fixed evidence harness, `WORKING-STANDARD.md:85`), `casa-pack/` |
| The workflows | `.github/workflows/` | 7 files; `harness.yml` and `measure.yml` are `workflow_dispatch` only, their `push` triggers commented out, which is what `README.md:27-29` says |
| Claims | `CLAIMS.md` | 6 claims, each a row of id, cadence and command, recorded to `_shared/CHECKS.jsonl` (`CLAIMS.md:3-20`) |
| The lane map | `_knowledge/LANES.md` | one row per file, ownership per file and not per directory (`_knowledge/LANES.md:5-24`) |

**The working standard the whole estate is judged by** is `WORKING-STANDARD.md`: the repo is the record; every claim carries one of three grades and no fourth; done means reproducible, filed and honest about what was not tested; one owner per artifact; reports argue against themselves; no credentials, no customer data, no spending without his approval for that amount; commit messages say what changed and why; a lane reports what it measured; blocked means one question; visual evidence is a recording; every file a finding relies on is named, hashed and linked; an agent commit names its lane; no conflict marker and no operation in flight (`WORKING-STANDARD.md:12-127`).

## 5. What is next, in order

The ordering is `FINISH-LINES.md` and it is explicit: one row per open project, nearest finish line first, and the count in the last column is the only ordering fact (`FINISH-LINES.md:5-7`). This is the order at this commit, by that count:

**One step left (6 projects).** `C63` as a row in `_knowledge/classes/PRIMITIVES.md` with its provenance and capture key (`FINISH-LINES.md:9`); the BugBountyCI health report, 348KB against the web editor's 256KB cap, delete-then-add authorised and not done (`:10`); the AI provider keys, which only he can add (`:11`); lesson 7's recording decision (`:12`); the 3-of-3,000 target selection landed as a knowledge file (`:13`); the harness chain run from `fetch` (`:14`).

**Two steps left.** The class review, five spoken lines on why our findings land as by-design or duplicate (`:33`); the attributed transport (`:31`); the radar board rebuilt over programmes whose scope has been read (`:32`); the push route for lanes (`:21`) and agent memory wiring (`:22`), both of which are his; the Superdrug paid-order fixture, the Make.com row 4 decision, Hookdeck's DPA row, Shopify's owner-account session, the portfolio and blog pushes, episode 13's upload (`:24-30`).

**Three steps and beyond.** The agent task table with alarms (3, `:38`); `ds-lifecycle-2026` (3, `:39`); scope radar into CyberOS and the Telegram bot (3, `:40`); the four unanswered reels (4, `:41`); AS Watson's five coverage lines (6, `:42`); the nine specified prior-art changes (8, `:43`); the class-knowledge anchors (48, `:44`); Superdrug's 433 cells with no verdict (`:45`).

**What that means for the next agent.** The first row is a row to apply, not a hunt to run: the patch is written at `_shared/patches/2026-12-08-forwarded-host-cache.md` and the file holds `C1` to `C62` and no `C63` (`FINISH-LINES.md:9`). Take your lane's single next action from `_shared/NEXT.md` (`NEXT.md:64-79`), and take the row above only if no lane holds it.

**Two structural gaps, not rows.** The knowledge to harness link and the harness to agents link both transfer refusals rather than direction, and the link that does not exist at all is the return path from a programme's result back into the class row: no script reads `primitive:` from an attempt and writes the result into the class row it came from (`_shared/NEXT.md:13-61`, especially `55-61`). Every `Tested against` cell in `_knowledge/classes/knowledge/INDEX.md` is empty (`_shared/NEXT.md:55-57`).

## 6. What results this project must produce

1. **Per target: every cell on its coverage grid with a terminal verdict, and every queue row submitted with an id or closed by a clause.** The counted form is Superdrug at 442 of 442, and the honest reading of today is 9 of 442 cells and 10 of 34 assets terminal, 433 cells with no verdict (`FINISH-LINES.md:45`).
2. **A result that lands back in the knowledge library**, in the same commit as the evidence, so a result taken on one target stops being one lane's property (`_knowledge/CONTRACT.md:87-88`; `README.md:43-49` of the previous version).
3. **A submission register that says what happened to each row**, with the commit column as the proof that a claim of change was executed (`_shared/NEXT.md:39-40`; `_knowledge/CONTRACT.md:139-145`).
4. **A money record with a band only where the band was read from the programme's own page, with the date** (`programmes/_INDEX.md:70-72`).
5. **Nothing else.** It does not produce filings (rule 1), reports to vendors with no programme (`_knowledge/METHOD.md:314-330`), or a second copy of itself (`_knowledge/CONTRACT.md:24-25`, and see section 9).

## 7. How an agent starts work here

**One entry point.** `AGENTS.md`, at the repo root, is the only file allowed to call itself the start, and `scripts/one-entry.py` refuses a second (`_knowledge/CONTRACT.md:42-43`).

**The read order, in order, with no substitutions** (`_knowledge/CONTRACT.md:30-58`; the short form at `BOOT.md:6-13`):

1. `_shared/NEXT.md`: one row per active lane, its last sha, what is done, the single next action, who moves. Take your lane's row; the next-action column is your first action.
2. `FINISH-LINES.md`: the checkable finish line and the counted remainder for every open project.
3. `STATE-NOW.md`: the live detail. Where it disagrees with `NEXT.md`, `NEXT.md` wins, because its row carries the sha of the commit that moved the lane (`BOOT.md:13`).
4. `BOOT.md`: the one page behind `AGENTS.md`.
5. `AGENTS.md`.
6. `_shared/OWNER-DIRECTIVES.md`: his instructions in his own words, dated; where it conflicts with anything else here, it wins (`_knowledge/CONTRACT.md:44`).
7. `_knowledge/CONTRACT.md`, then `_knowledge/LANES.md` for your files, then `_knowledge/METHOD.md` for the stage order.
8. `_knowledge/classes/knowledge/INDEX.md` before the first request on any target.
9. `_knowledge/targets/<target>/PIPELINE.md`: where your target actually stopped.
10. `programmes/_INDEX.md`, then `_knowledge/README.md`, then `_knowledge/targets/README.md`.
11. `WORKING-STANDARD.md`: the standard the work is judged by.

**The gates you must pass.** `python3 scripts/gate-loop.py --repo .` runs all 33 in dependency order and writes `_shared/GATE-STATE.md` and `.json`. A push goes through `python3 scripts/push.py`, which runs the same list with `--pre-push` and pushes only on a clean exit from every gate; a crash or a missing script refuses it too, and there is no flag that skips it (`README.md:20-25`). `.githooks/pre-push` is the same guard for a clone whose environment runs hooks (`git config core.hooksPath .githooks`), but it cannot be the rule, because some environments disable hooks from the command line (`README.md:22-25`).

**The commands that are the way in.** Eight of these were run against this commit and the comment carries what each printed. Three are quoted from the estate's own record instead, and the line says so: `gate-loop.py` and `harness-run.py` were not run for this page, because `harness-run.py` is the chain that sends requests to hosts and this page had no reason to touch them.

```
python3 scripts/harness-map.py --repo .             # run here: CLEAN 33 gate(s) and 71 script(s), orphans 0
python3 scripts/gate-modes.py --repo .              # run here: CLEAN 33 gate(s)
python3 scripts/knowledge-lint.py --repo . --report # run here: rows:197 anchors:234 resolving:185, failures 0
python3 scripts/state-now-check.py --root .         # run here: two reds, a lane over its bar and the STATE-NOW stamp
python3 scripts/secret_scan.py --repo .             # run here: CLEAN, 49 hits covered by the allow list
python3 scripts/conflict_scan.py --repo .           # run here: clean, 2697 tracked files, no marker, nothing in flight
python3 scripts/one-entry.py --repo .               # run here: CLEAN, one entry point, 9 front-door files
python3 radar/radar_board.py --repo . --check       # run here: CLEAN, the board matches pool.csv, 3,097 rows, 1,881 ranked
python3 scripts/gate-loop.py --repo .               # not run here; last recorded 2026-12-09T02:28:07+0200, red none (_shared/GATE-STATE.md:3)
python3 scripts/harness-run.py --repo .             # not run here; last recorded 20261209T003255Z, 9 of 9 attempted (_shared/HARNESS-STATE.md:3-6)
python3 scripts/claim_check.py record               # not run here; appends each claim's check to _shared/CHECKS.jsonl (CLAIMS.md:3-6)
```

**The writing rules that will fail you.** One writer per file, ownership per file and not per directory; a lane that needs a change in a file it does not own sends a patch to the owner and does not write the file (`_knowledge/CONTRACT.md:74-91`; `_knowledge/LANES.md:5-24`). Evidence and its row land in the same commit. Commit messages name the lane, in the form `<lane>: <what changed>` (`WORKING-STANDARD.md:97-107`). No conflict marker and no rebase in flight before a commit (`WORKING-STANDARD.md:108-127`).

## 8. What is explicitly out of scope

- **Tool code, pipelines and product repos.** They stay where they are (`README.md:6`).
- **Filing.** Nothing is filed with any programme from here. Every report stops with the owner, and he submits (`MEMORY.md:32-33`; `ESTATE.md:104`; `_knowledge/CONTRACT.md:125`).
- **Any domain in no scope file.** 23 domains appear in a target list and in no scope file; they are listed in `_pending/authoritative-scope-pending-2026-12-03.md` and get no folder here until he says go (`_registry.md:48-51`; `README.md:104`).
- **WordPress as a target.** Refused by his own rule 55, "WordPress is not a target. No lane proposes it" (Telegram `70991793`, 2026-12-07 02:52 EET, recorded at `FINISH-LINES.md:16`).
- **Credentials, real customer data, enumeration of real people, spending money without his approval for that specific amount** (`WORKING-STANDARD.md:52-57`; `_knowledge/CONTRACT.md:124`). This repository was public by his decision of 8 December 19:26 and is private again since 2026-12-09T05:57:25Z (`STATE-NOW.md:10`); the lines stay as written, because a repository that can be flipped public again is the reason they exist, not a preference.
- **A report to a vendor with no bounty programme.** Credit, a publication and an advisory are not payment (`_knowledge/METHOD.md:314-330`).
- **Work outside the stage the target's `PIPELINE.md` records** (`_knowledge/CONTRACT.md:127-128`).
- **A second copy of the record.** A duplicate of a file is a fork, and it is settled in the primary (`_knowledge/CONTRACT.md:129`). Read section 9 on this one before repeating it.

## 9. Where this description comes from, and where the record contradicts itself

**Sources, in the order of authority used here.** His own words as recorded: `MEMORY.md:17-85` (the rules, each with its source), `_shared/OWNER-RULES.md`, `_shared/OWNER-DIRECTIVES.md`, `_shared/OWNER-CORRECTIONS.md`, `_shared/OWNER-HISTORY-REVIEW.md:5-140`, and the Telegram message ids quoted in those files. Then the tree at `24ec39b8`: the fifteen root documents, `_knowledge/`, `programmes/`, `_shared/`, `scripts/`, `submissions/`, `radar/`, `_ingest/`, `playbooks/`, `tools/`. Then the estate's own summaries, which are the weakest of the three because they are rewrites: `STATE-NOW.md`, `ESTATE.md`, `FINISH-LINES.md`, `_registry.md`. Then the live account: the authenticated repository listing and the public HTTP answers, used only in conflicts 1 and 2. The full ordered list, including what was read in full and what was sampled, is in `README-SOURCES.md`.

**Conflicts, each with the two sides and which one the tree supports.**

| # | The two sides | What the tree supports | Why it matters |
| --- | --- | --- | --- |
| 1 | `README.md:6` says "**Private.**" and `MEMORY.md:9` says "Repo is private". The live account says `private=false`, an unauthenticated request for the repository answers 200, and an unauthenticated clone of it succeeds. | **Public, deliberately, since a dated decision.** He decided at 19:26:45 on 8 December: "خلاص حولهم لبابليك ولما يرجع لما تخلص شغل اخر الاسبوع يتحولوا برايفت تاني حولهم لبابليك وشغلهم" (`_shared/OWNER-WORDS-2026-12-08.md:244`, quoted at `:257`), recorded as COMMITMENTS row 18 and executed at 00:03 on 9 December, when `bounty-targets` and `zero-track-sec` were flipped public and read back from the API (`COMMITMENTS-2026-12-07-08.md:61`). The three live reads agree with that record. | The two sentences are **stale, not evidence of an accident**: they were written while the repository was private, and nothing moved them when it went public at his instruction. What still has teeth is the consequence. The hard lines (`WORKING-STANDARD.md:52-57`, `_knowledge/CONTRACT.md:124`) were written as house style for a private repository; on a public one they are the condition of it being public at all. And the second half of his decision is still open: the repositories go back to private at the end of the week, and that flip has not happened (`COMMITMENTS-2026-12-07-08.md:61`). |
| 2 | `STATE-NOW.md:10`, `_knowledge/CONTRACT.md:20-25`, `:53-56`, `:99-110` and `BOOT.md:11` say `Tawffik/hunt-method-layer`, `agent-reference`, `bounty-research` and `radar-data` "do not exist" because they return 404 and "are not among the account's public repositories". | **They exist, and all four are private.** The authenticated repository listing returns all four with `private=true`. A 404 to an unauthenticated request is what GitHub returns for a private repository; `git ls-remote` asking for a username is the same fact, not a second one. | Three rules were built on the misreading: "there is no mirror" (`CONTRACT.md:99-110`), "the primary is single-copy" (`:24-25`), and "the pool and the census have to be supplied before a selection is rebuilt" (`:53-56`). `AGENTS.md:44-53`, which describes the mirror and the sync script, is therefore not stale. The blocker in `FINISH-LINES.md:13` and the AT-14 note at `STATE-NOW.md:69` also rest on it. |
| 3 | Gate count: `README.md:16-18` says 33 gates, 29 blocking and 4 advisory; `STATE-NOW.md:11` records `gate-modes` as "31 gate(s)"; `_shared/NEXT.md:27` says 30. | **33.** The `GATES` list in `scripts/gate-loop.py:42` holds 33 entries, and at this commit `gate-modes` prints "CLEAN 33 gate(s)" and `harness-map` prints "CLEAN 33 gate(s) and 71 script(s)". The 31 and the 30 are earlier reads of a list that grew. | A lane that trusts the 31 will believe two gates were removed. |
| 4 | Programme counts: `ESTATE.md:110` says 26 programme folders; `README.md:126-136` lists 21 in four tiers; `ESTATE.md:60` says only 7 programmes have a `LEDGER.json`. | **34 folders, 27 ledgers, 13 scope files, 9 `findings/`, 23 attempt files, 39 evidence files.** Counted on the tree at this commit. `ESTATE.md` is dated 2026-12-06 and says so twice (`ESTATE.md:10`, `:134`), and it was right when it was written. | The old tier table named 21 programmes and put `mattermost` at "closed", while `ESTATE.md:28` records it as "open again (his decision)" and `FINISH-LINES.md:35` gives it a live finish line. A reader who took the tier table as the estate would miss 13 folders. |
| 5 | Read order: `AGENTS.md:12-16` puts `STATE-NOW.md` at 0 and calls it "the only file read before acting"; `BOOT.md:6-9` and `_knowledge/CONTRACT.md:30-41` put `_shared/NEXT.md` at 0 and `STATE-NOW.md` at 0b; `README.md:8-12` gives a chain that omits `NEXT.md`, `FINISH-LINES.md` and `STATE-NOW.md` altogether. | **`NEXT.md` first, then `FINISH-LINES.md`, then `STATE-NOW.md`.** Two of the three files agree, and the tie is settled by the estate's own rules: `AGENTS.md:8` defers to `_knowledge/CONTRACT.md` as the contract, and `CONTRACT.md:42-43` makes `AGENTS.md` the entry point while `CONTRACT.md:30-58` is the order. `BOOT.md:13` adds the tiebreak that `NEXT.md` wins over `STATE-NOW.md`. | A cold agent that follows `AGENTS.md` alone reads the live detail first and never reads the single next action. |
| 6 | Knowledge counts: `FINISH-LINES.md:44` records 213 anchors with 165 resolving, read at 2026-12-08T19:46. `CLAIMS.md:19` pins `rows:197 anchors:234 resolving:185` as the count a pass must reproduce. | **197 rows, 234 anchors, 185 resolving, failures 0.** `python3 scripts/knowledge-lint.py --repo . --report` at this commit prints exactly the `CLAIMS.md` triple. The `FINISH-LINES` numbers are a day old. | 48 "anchors that do not resolve" is the largest remaining count in `FINISH-LINES.md` and it is measured against a count that has since moved. |
| 7 | The index against the programmes: `programmes/_INDEX.md` records make-com as parked with desk notes and no account, and shopify's test account as a decision waiting on him; both programmes' own `STATE.md` say otherwise. | **The `STATE.md` wins, and the index is wrong until corrected.** This is not my reading: `programmes/_INDEX.md:6-8` states the rule, and `FINISH-LINES.md:25` and `:27` record both conflicts with the evidence on each side. `FINISH-LINES.md:45` records a third of the same shape, `programmes/superdrug/STATE.md` still stamped 2026-12-05 while the map records 8 December passes. | Three index rows currently assert something a programme file contradicts. They are rows to correct, not facts to quote. |
| 8 | The harness: `FINISH-LINES.md:14` records COMMITMENTS row 7 as "the harness project is not done, with the workflows unrun since 2026-12-07" while `_shared/HARNESS-STATE.md` records a passing local run. | **Both are true, and they are about different things.** The local runner passes: run `20261209T003255Z` on `fd4cfbcd7`, 9 of 9 attempted links. The cloud workflows cannot run: `harness.yml` and `measure.yml` have their `push` triggers commented out and are `workflow_dispatch` only. And `fetch`, the first link, has never been attempted, because the chain was started at `data` (`_shared/HARNESS-STATE.md:3-6`; `_shared/NEXT.md:27-28`). | "The harness is green" is true of 9 of 10 links and false of the chain. |

**Unconfirmed, and what would settle each.**

- **`project-brain`'s slug.** `OWNER-CONTEXT.md:43` grades it `[R] exact slug not confirmed`. The account holds `Tawffik/project-brain`, private, described as the shared living reference for every project. That is very likely the same repo, but no record binds the two, so it stays unconfirmed until a file names the slug.
- **CyberOS and `Tawffik/My-app-`.** `OWNER-HISTORY-REVIEW.md:41-43` names CyberOS as a project; the repository description of `My-app-` names CyberOS. No file in this repo binds the project to that repo. One line in `OWNER-CONTEXT.md` would settle it.
- **The purpose of the 20-odd repositories the record never names.** They are listed, with their repository descriptions and nothing else, in `PROJECT-INDEX.md`. Their purpose is not recorded here, and this page does not invent one.
- **What `REDACTION-MANIFEST.md` governs.** The file exists at the root and no document read for this page describes it. It was not opened for this description, so it is named here as unread rather than summarised.

## 10. Connections

**Documents to read first, in this order.** The order is `_knowledge/CONTRACT.md:30-58`; the paths are relative to the repo root.

`_shared/NEXT.md` → `FINISH-LINES.md` → `STATE-NOW.md` → `BOOT.md` → `AGENTS.md` → `_shared/OWNER-DIRECTIVES.md` → `_knowledge/CONTRACT.md` → `_knowledge/LANES.md` → `_knowledge/METHOD.md` → `_knowledge/classes/knowledge/INDEX.md` → `_knowledge/targets/<target>/PIPELINE.md` → `programmes/_INDEX.md` → `_knowledge/README.md` → `_knowledge/targets/README.md` → `WORKING-STANDARD.md`

**Other projects this one takes from and gives to, by path.** Each link names both ends. A link with one end in this repo and the other end nowhere is marked one-way.

| Direction | This end | The other end | What crosses |
| --- | --- | --- | --- |
| takes | `_knowledge/classes/PRIMITIVES.md`, `_knowledge/classes/knowledge/*.md` | `programmes/<slug>/attempts/*.md` | the primitive and map row an attempt must cite; `scripts/zt_bind.py` refuses an attempt that names neither (`_shared/NEXT.md:44-47`) |
| gives | `programmes/<slug>/KNOWLEDGE.md`, `_knowledge/classes/MAP-<slug>.md` | `_knowledge/` | which primitives apply to a target and which map row each attaches to; `programmes/superdrug/KNOWLEDGE.md` and `_knowledge/classes/MAP-superdrug.md` are the only pair that exist |
| gives | `programmes/<target>/LEDGER.json` | `programmes/_INDEX.md`, `_knowledge/targets/<target>/PIPELINE.md` | the coverage counts and the stage; the index row is generated from the ledger and a hand-typed number in it is a defect (`_knowledge/METHOD.md:267-276`) |
| gives | `programmes/*/findings/`, `programmes/*/attempts/` | `submissions/_QUEUE.md`, `submissions/_SUBMITTED.md`, `submissions/OUTCOMES.md` | the candidate, its verdict, and the outcome with the commit that proves it (`_shared/NEXT.md:39-40`) |
| takes | `programmes/*/scope.json`, `radar/BOARD.md` | `_knowledge/targets/README.md` | the programmes whose own scope page has been read, and the board a target is proposed from (`AGENTS.md:28-29`); `radar/radar_board.py --check` keeps the board and those scope files in step. `radar/pool.csv` is the 3,097-row WordPress census, kept as material: G0 refuses that target under rule 55, so the pool is no longer on the board (2026-12-09) |
| one-way | `_knowledge/targets/README.md:53-57` (as `CONTRACT.md` describes it) | `Tawffik/bounty-research` and `Tawffik/radar-data` | the pool and the census the selection was built from. Both repositories exist and are private, so the link is real at the account level and unreadable from inside this tree; `CONTRACT.md:53-56` records the consequence as a blocker, and conflict 2 above records why the reasoning behind it is wrong |
| gives | `_ingest/` | `programmes/*/EXCLUSIONS.md`, `_knowledge/sources/` | the Notion rows, the scope files and the starred repos, and the exclusion registers built from them (`_shared/NEXT.md:74`) |
| takes | `playbooks/recon.md`, `_shared/RECON-OSINT.md`, `_shared/METHOD-LAYER.md`, `programmes/DUP-PLAN.md` | `_knowledge/METHOD.md` S0 to S6 | the how behind each stage; the method owns the order and these own the detail (`_knowledge/METHOD.md:8-18`) |
| takes | `tools/video-harness/` | `WORKING-STANDARD.md:81-89` | the recording a finding with visual evidence ships, its proxy log and its verifier |
| one-way | `AGENTS.md:44-53` | `Tawffik/hunt-method-layer`, `scripts/sync-knowledge.py` | the one-way mirror of `_knowledge/` and the owner record files. The repository exists and is private; the script is in this tree; no run of it is recorded, and `_knowledge/CONTRACT.md:99-110` says it has no target. The two ends disagree and the disagreement is recorded here rather than resolved. |
| takes | `Tawffik/BugBountyCI` (public, `private=false`) | `programmes/<slug>/recon/` | the recon sheets a programme's raw recon came from (`ESTATE.md:55-57`, `:115`) |
| takes | `Tawffik/superdrug-bounty` (private) | `programmes/superdrug/` | the live Superdrug workspace; the copy here is a snapshot at `c875832` and the source repo's `STATE.md` is authoritative (`README.md:132`; `_registry.md:12`) |

**The gates, and where their definitions live.** The list is `GATES` in `scripts/gate-loop.py:42` (33 entries, each a script path and a sentence saying what it protects); the mode rule is `scripts/gate-modes.py`; the map of gates to scripts and of scripts to callers is `scripts/harness-map.py`, whose output is `_shared/HARNESS-STATE.md` for the chain and `_shared/GATE-STATE.md` for the loop. The chain's ten links are declared in `_shared/harness-links.json`. The workflow files that used to run the same list in the cloud are `.github/workflows/harness.yml` and `measure.yml`, and they no longer fire on push (`README.md:27-29`).

**The commands that are the way in** are in section 7. The counts in section 4 are reproducible from the root of a clone at `24ec39b8`:

```
git rev-parse HEAD                                    # 24ec39b8a8019c4119bf7c9039162b0d0d812313
ls -d programmes/*/ | wc -l                           # 34
ls programmes/*/STATE.md | wc -l                      # 27
ls programmes/*/LEDGER.json | wc -l                   # 27
find programmes -path '*attempts*' -name '*.md' | wc -l   # 23
find programmes -path '*evidence*' -name '*.md' | wc -l   # 39
grep -cE '^\| *C[0-9]+' _knowledge/classes/PRIMITIVES.md  # 64
ls scripts/*.py | wc -l                               # 82; harness-map counts 71 scripts and 0 orphans
```
