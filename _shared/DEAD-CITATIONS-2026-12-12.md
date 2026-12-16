# DEAD-CITATIONS-2026-12-12 - every citation to a path a clean checkout does not have

**A register, not a start.** `AGENTS.md` is the entry point and the one read order is `_shared/START-HERE.md`; this
page is one of the files they point at.

**What it is.** The sweep that came out of the entry-point audit of 2026-12-12. Every document in
`Tawffik/bounty-targets` that cites `_shared/GATE-STATE.json` (19) or `_shared/AGENT-TABLE.md` (4), read line by line
through the GitHub API between 11:00 and 11:10 EET, with one verdict each: **POINT** (the sentence is right as
written, because the path is where the loop writes its state at run time), **STOP** (the sentence rests on a
committed copy that no checkout has), or **DATE** (true as of a date, and reads as current without one).

**Why it matters.** A citation to a path that is not there is worse than no citation: it reads as though someone
checked. Four of the nineteen quote a last-run time or a gate count from a file that has never been committed, and
three of those are the evidence a row was closed on.

## 0. The row that started this file

| File:line | What the sentence does | Verdict |
| --- | --- | --- |
| `.github/workflows/gates.yml:72` | `git add _shared/GATE-STATE.json _shared/GATE-STATE.md _shared/START-HERE.md`, in the step that opens at line 67 under `set -eu` at line 69 | **STOP** - both GATE-STATE paths are in `.gitignore`, and `git add` refuses an ignored path with exit 1, so `set -eu` fails the step and `_shared/START-HERE.md` - rewritten at line 50 minutes earlier - is never committed. The line should read `git add _shared/START-HERE.md` |

**The part worth keeping.** Creating the two files would not have fixed it. They are ignored, so `git add` still refuses them, and if they were force-added the `state-file-guard` gate would refuse the commit. The defect is a line that stages what the estate has decided never to commit, and the fix is to delete two paths from that line, not to produce two files.

**The second defect, one step earlier.** Line 50 is `python3 scripts/gen_start_here.py --repo . --write`, and that script exits 1 before writing anything when a single tracked markdown file has no line it can use as a purpose. A failed step stops the job, so the gate loop at line 52 never runs, nothing is recorded, and the commit step could not succeed even if line 72 were already fixed. Two defects hold each other up; either fix alone leaves the index frozen.

## 1. The two paths, and why they are absent

`_shared/GATE-STATE.json` and `_shared/GATE-STATE.md` are 404 at head. They are absent **by design**: both are in
`.gitignore`, with the comment "The gate loop writes these; a commit that carries them is a diff of the loop talking
to itself. scripts/state-file-guard.py refuses it." That gate was added on 2026-12-10 after one landed by accident in
a chained commit and was reverted, and `scripts/zt_selftest.py:2685-2694` states the rule as "written on every run
and never committed, because a committed copy is a claim about a tree nobody ran".

`_shared/AGENT-TABLE.md` is 404 and nothing replaced it at that name. The roster is `_shared/AGENTS.json`, which is
what `AGENTS.md` names in its first line; `_shared/AGENT-ROSTER.md` and `_shared/AGENT-TASKS.md` also exist and are
different documents (the roster page and the lane map).

## 2. The nineteen citations to `_shared/GATE-STATE.json`

| File:line | What the sentence does | Verdict |
| --- | --- | --- |
| `scripts/gate-loop.py:41-42` | `STATE_JSON` and `STATE_MD`: the two constants that write the files every run | POINT |
| `scripts/push.py:52,104-105` | the pre-push list: which files a push may carry | POINT |
| `scripts/state-file-guard.py:20` | `PATHS`: the gate that refuses a commit touching either file | POINT |
| `scripts/patch-base.py:101` | `state_only`: which paths are state and not content | POINT |
| `scripts/land.py:98` | reads the file to classify the proof column of a landing | POINT |
| `scripts/zt_selftest.py:73,1159,2689` | proves the gates; line 2689 states the rule that a clean checkout has neither file | POINT |
| `scripts/gen_start_here.py:164` | the template sentence that becomes `_shared/START-HERE.md:64` | POINT |
| `.github/workflows/gates.yml:7` | the comment that names it as the accepted gate's record | POINT |
| `.github/workflows/gates.yml:72` | `git add _shared/GATE-STATE.json _shared/GATE-STATE.md _shared/START-HERE.md` | **STOP** - `git add` refuses an ignored path and `set -eu` fails the step, so `START-HERE.md` is never committed. The line should be `git add _shared/START-HERE.md` |
| `_shared/START-HERE.md:64` | "its record, written on every run" - describes, quotes nothing | POINT |
| `STATE-NOW.md:89` | "rewritten by every loop run; they are the loop's own record, not a claim about anything else" | POINT |
| `README.md:143` | "runs all 33 in dependency order and writes `_shared/GATE-STATE.md` and `.json`" | POINT |
| `README.md:84` | a table row carrying "last run `2026-12-09T02:28:07+0200`, red none, rewritten by every run" | **STOP** the last-run figure; keep the pointer |
| `README.md:156` | "not run here; last recorded 2026-12-09T02:28:07+0200 (`_shared/GATE-STATE.md:3`)" | **STOP** - a line reference into a file no checkout has |
| `ESTATE-REGISTER.md:29` | "Last run recorded inside the file: `2026-12-07T15:18:12+0200`, and it is **red** on `tree-clean`", and the row's load-bearing verdict rests on it | **STOP** |
| `ESTATE-REGISTER.md:219` | "`GATE-STATE.json` inside the repo was written by the gate loop at `2026-12-07T15:18:12+0200`" | **STOP** |
| `_shared/EVIDENCE-2026-12-09.md:23` | a 34,212-byte size and a run id offered as the evidence of the last committed run | **DATE** - true of the working tree it was read in on 9 December, and it must say so |
| `_shared/EVIDENCE-2026-12-09.md:44` | quotes the loop's own output, "state: ... red: none" | **DATE** |
| `_shared/PLAN-REGISTER-2026-12-11.md:97,102,110` | closes rows 40, 45 and 53 on figures read out of the file - "1 run(s) started and never finished", "59 of 63 pass" | **STOP** - the closures rest on a file a checkout does not have |
| `estate/vault/projects/bug-bounty-harness.md:29,67` | `interrupted_runs`, and `GATE-STATE.md sha 6d67194b8a`, run `2026-12-09T23:24:21+0200` | **DATE** |
| `_shared/WORDS-VS-EXECUTION-2026-12-09-CHAT.md:50` | cites `interrupted_runs` against his message of 9 December | **DATE** |
| `ASKED-VS-DONE-2026-12-09.md:51` and `COMMITMENTS-2026-12-07-08.md:70` | row 118's evidence cell | **DATE** |
| `scripts/README.md:32` | "`_shared/GATE-STATE.md` is generated by every ..." | POINT |
| `scripts/README.md:113` | "record, `_shared/GATE-STATE.json`, 187 recorded runs" | **STOP** - 187 runs no checkout can count |

**The rule the verdicts apply.** POINT where the sentence is about what the loop does at run time, because that is
true of every checkout whether or not the file is present. STOP where the sentence quotes content - a time, a size, a
sha, a gate count, a number of runs - because it is a claim about a file that only existed on the machine that ran it.
DATE where the sentence is a dated record of what someone read on a day: the date makes it checkable, and the fix is
to put the date in the sentence, not to delete the row.

## 3. The four citations to `_shared/AGENT-TABLE.md`

| File:line | What the sentence does | Verdict |
| --- | --- | --- |
| `_shared/HEARD.md:623` | his own message of 2026-12-12 22:33:02, quoted with its id | **leave it** - it is his words, and his words are the record even when the path in them is dead |
| `_shared/OWNER-RECORD-2026-12-09.md:40,260` | two of his messages, quoted | **leave it**, for the same reason |
| `docs/DIGEST-RULES-AND-OPEN-2026-12-12.md:1331` | a digest row quoting the same message | **leave it** |
| `_shared/MEMORY-REGISTER-2026-12-10.md:111` | "`_shared/AGENT-TABLE.md` is on his list and is not in the tree: 404 on `main`. The file that exists is `_shared/AGENT-TASKS.md`." | POINT, and extend it: the roster is `_shared/AGENTS.json`, which is what `AGENTS.md` names; `AGENT-TASKS.md` is the lane map, a different document |

## 4. What this sweep does not cover

- The other three `_knowledge/_ingest/` paths in his 12 December list were not read one by one; only
  `_knowledge/_ingest/INDEX.md` was checked, and it is `_ingest/INDEX.md` today.
- Paths cited in the other eighteen repositories. The same sweep can be run there with
  `tools github search-code --query 'repo:Tawffik/<repo> "<path>"'`.
- Any path that exists but whose *content* moved on. This file is about paths a checkout does not have, not about
  sentences that are stale for another reason.
