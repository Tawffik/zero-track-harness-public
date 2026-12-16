<!-- MIRROR COPY of AGENTS.md. 1 block(s) are absent from this copy because they name a credential
route: the vault item that holds a GitHub token, the path it is written to, or the helper that reads it.
Nothing is redacted in place - a block either appears here whole or not at all, and everything present is
byte-identical to the original. Built by scripts/public-mirror.py. -->
> **Reference, not the record.** The roster is `_shared/AGENTS.json`; this file points at it and does not restate its numbers. A count here that disagrees with the owner is this file being wrong.

# AGENTS.md - read this first, in every run

## Your output is an issue, created before you report

**A lane's output is an issue at the moment it exists, before it reports.** An issue is on GitHub the second a lane
creates it; a commit is on GitHub only when the archiver gets to it. So the order is fixed: create the issue with the file
bytes and their paths delimited, read the body back to confirm it landed, and only then report the work as done. Issue 28
is the worked example - two files, `=== FILE: <path> ===` markers, sizes named in the opening paragraph. A lane that
reports a finished artefact with no issue number and no path on main has produced something nobody else can read, and
`scripts/on-main.py` refuses it: it prints `no issue carries it` beside the path.

This is the first rule in this file because it is the one two lanes broke in one night: files handed upward in a
chat message instead of an issue, which leaves them nowhere anyone else can read. If a lane can create an issue,
the issue comes first and the report comes second.


## Identity, and the attribution header a programme may require

**His HackerOne handle is `tawfiksolimantawfik`, display name `0xtefa`.** Read 2026-12-16 03:30 EET at
`https://hackerone.com/tawfiksolimantawfik`, which returned `0xtefa (tawfiksolimantawfik)`. The alias in circulation,
`tawfiksolimantawolf`, does not exist: that URL returns `Page not found`. It agrees with the alias HackerOne issues him
(`tawfiksolimantawfik+corptools@wearehackerone.com`), which is built from the handle. This line is the record; do not
guess it again.

**Some programmes require that handle on every request, and it is a reward gate rather than etiquette.** Corporate
Tools, quoted from its policy read 2026-12-16: "All HTTP requests must include your HackerOne handle as a custom HTTP
header ... Reports without it may be impossible to verify", with the field `X-HackerOne-Handle`, and its evidence
checklist lists proof that the header was included as a required item. So:

- every request carries `X-HackerOne-Handle: tawfiksolimantawfik`, GETs included, on every in-scope host;
- the attempt header carries `attribution: X-HackerOne-Handle: tawfiksolimantawfik`, or names the programme's own field
  where it differs, and a request log without that line is incomplete;
- a pass recorded before the header was sent is a measurement that stands and an attribution that does not: re-issue the
  requests a report leans on before the report is filed. Measured on 2026-12-16 for Corporate Tools - re-issued with the
  header, the OIDC discovery, MCP metadata and auth responses were byte-identical, and only Cloudflare-challenge bodies
  differed.

## Read main, every time, and record the commit you read

**A lane's first action in a clone is `git fetch origin && git reset --hard origin/main`.** Not a pull, not a rebase:
a reset, because the point is that the copy you hold stops mattering. A working copy is a snapshot of whenever you last
cloned, and this estate has already lost an added line to one: a rebase that took the incoming copy of a shared file
dropped a line a lane had added, and nobody saw it until the file at origin was read.

**Your attempt header records the commit you read.** `git rev-parse HEAD`, one line, in the attempt or the state file.
A number reported without the commit it was read at is not a measurement, it is a memory, and the two are not the same
claim. Measured 2026-12-16: 30 agents cloned and fetched this repository in one day, so a lane that says "the file says
X" is describing one of thirty working copies unless it names the commit.

**`tools github search-code` is discovery only.** It answers with blob URLs pinned at a commit that lags `origin/main`
(on 2026-12-16 it pinned `e54e5e95` while main was `003ad6f76`), so a line it finds may be hours old. Use it to learn
that a file exists and where. Never quote it as current state; open the file in your clone after the reset and cite that.

**A gate is only a gate in a mode that can say no.** Every script the loop invokes has its fail mode written down in
`scripts/gate-modes.py`, with the flag that makes it return non-zero and the reason; a gate row that uses any other mode is
refused by that check. So when you add a gate, add its fail mode in the same patch - a fail mode nobody knows about is a
gate nobody can trust, and `scorecard.py` sat in the loop with its proof written and unrecorded until 2026-12-16.

**Check it with the instrument, not with your memory.** `python3 scripts/on-main.py --repo . <path> ...` answers ON-MAIN,
STALE (with both sizes), LOCAL-ONLY or ABSENT for each path, and exits 1 when any of them is not on main. Run it on the
paths a report claims before the report is sent: it prints `main 12,440; local 15,326` for the exact defect that put
this rule here. `--claims-from` takes a file of `path: N` lines when a report quotes sizes.

**A lane's output is not done until it is on main.** With no branch and no file write in the integration, the landing
inbox is an issue: the file bytes, delimited, with their path, ready to commit verbatim (issue 22 documents the API,
issue 28 is a worked example). A pull request from a lane points at an empty head and cannot work; do not spend a run
on it.


entry-point: yes

Any agent, any lane, any thread: this file is the entry point. It exists because a chat is not a record. If your
conversation was reset, compacted, or never happened, nothing is lost: the record is in this repository.

**Two limits on that, stated narrowly.** The record is readable by a box that holds the owner's session; the repository is private, so an anonymous clone is refused and the web path returns 404 without it. And no lane can write to it: the GitHub integration exposes read, issue and pull-request actions and no action that creates a branch or a commit, so a lane that "lands" a file is handing it to the push lane, and reports the file rather than claiming a landing.

**First, the goal: `GOALS.md` at this repository's root.** He asked for it at 2026-12-16 02:11: one big goal, seven stages,
each stage saying what comes out of it and what the last stage must produce, because the results decide and not the work. Read
it before anything else here. The seven-stage table at its end is the only scorecard: if stages 5, 6 and 7 are all zero after
a week, the machine is not working, whatever stages 1 to 4 say. A lane that cannot say which stage it is serving is not
serving one, and stage 3's test is the one that would have caught the four closed submissions before they were filed - does
the candidate cross a boundary, another user, tenant, company or role. A defect that only affects the account that performed
it is not a candidate.

**What we already know: `_knowledge/research/INDEX.md`.** One row per study the estate has done - the question it answers, the
file, the date, and whether its conclusion is still the one we act on. A lane about to propose a method, a technique or a chain
reads what the research already concluded about it first, and a row marked `superseded` names the evidence that replaced it. A
study with no conclusion says so rather than disappearing, and a study nobody can find is not a study.

**Before any target: `_shared/RECORD.md` in `Tawffik/zero-track-harness`.** It is the index of every mistake this
project has made with the entry that proves it, every decision the owner made with the record that carries it, and
every dead end, and it is generated by `scripts/record_index.py` there. A lane that proposes something RECORD.md
records as a dead end must quote the row it is overturning, with its citation, in the report that proposes it.

**Before writing any report: `skills/report-writing/SKILL.md`.** It is the standard every report from here is written
to, and it is the shape a triager accepts on the first read. Four rules in it do not bend: prove it, then write it; a
"what I did not prove" section is mandatory; no finding without a control; and the duplicate check reads this lane's own
submission history on the account the report is filed from. A lane that has not read it does not have a draft.

**The contract is `_knowledge/CONTRACT.md`.** It says what to read, in what order, who owns which file, how a change
reaches the mirror, and how to recover after a chat reset. **The registry is `_shared/LANE-REGISTRY.md`**: every lane
and every task in the estate, the agent on it, whether it is live, and the one count of lanes. `_knowledge/LANES.md`
keeps the other half - which lane owns which file, and where a patch goes when the file is not yours - and carries no
count of its own.

**`RESUME.md` is generated and must be read before work starts.** `python3 scripts/resume.py check --lane <your lane>`
refuses a lane that has not read the current generation, and the generation id changes when the file does. Regenerate it,
never hand-edit it.

**`_shared/LANE-BRIEF.md` is the first minute of every run.** `python3 scripts/lane-brief.py open --programme <slug>`
prints the four reads a lane resumes from - the programme's STATE, the owner's rule index, the last five lane decisions,
and the plan's section for the stage the lane is on - and `close` writes the lane's one-line decision with the evidence
that proves it. A lane that resumes from a chat transcript has resumed from nothing.

## The read order is in `_shared/START-HERE.md`

**There is one order and it is not repeated here:** `_shared/START-HERE.md`, whose first document is
`_shared/OWNER-RULES.md` and whose first work file is `_shared/STATE.md` at the repo root; that page names the three
files a cold lane needs, with their sizes and the total. Those three, in the order you read them, are `_shared/OWNER-RULES.ADDITIONS.md`, `_shared/STATE.md` and `_shared/AGENT-TASKS.md`, and this line names them too, so a lane that never opens the index still has their paths. This section is the map - what each document is for - not a second chain. `BOOT.md`, `_shared/LANE-BRIEF.md`, `MEMORY.md` and `_shared/READ-FIRST.md` each say the same in one line. **Which of them wins when two disagree is the section below, "Which file wins when two disagree".**

**Tonight's record of his words is `_shared/OWNER-RECORD-2026-12-09.md`**: his messages and voice notes from 17:40 to
22:48 on 2026-12-09, exact, each with the id that recovers it, and the estate's own rulings kept in a separate part so
they are never read as his. A lane that needs to know what he asked for tonight reads that file, not a summary.

0. `_shared/STATE.md` - the first work file in that order, after the owner rules: one screen of what is filed, what is dead and on which clause, what is
   running, and the number. Regenerated in the same commit as any change it describes.
0a. `_shared/AGENT-TASKS.md` - the task table: one row per lane or task with its benchmark, its alarm window and its
   return channel. `_shared/LANE-REGISTRY.md` is generated from it, and holds the one count.
1. `BOOT.md` - the one page: what binds, where everything lives, and where to look.
2. `_shared/OWNER-DIRECTIVES.md` - his instructions in his own words, dated. Where it conflicts with anything in this
   repo, it wins.
3. `_knowledge/CONTRACT.md` - the rules and how a change reaches the mirror.
4. `_knowledge/LANES.md` - your lane, your files, your patch target.
5. `_knowledge/METHOD.md` - the order a target is worked in, and the gate between the stages.
5a. `_knowledge/classes/knowledge/INDEX.md` - the class library: one row per class, the falsifier that closes it, and
   the requests that took results with their anchors. Read before the first request on any target.
6. `_knowledge/targets/<target>/PIPELINE.md` - where your target actually stopped.
7. `programmes/_INDEX.md` - every target, project, report and open decision, with state and next action.
8. `_knowledge/README.md` - the library: what a row is, the admission rule, the id and source-key ranges.
8a. `_knowledge/targets/README.md` - where each target stopped, and the two repos the estate was selected from.
9. `WORKING-STANDARD.md` - the standard the work is judged by.

## Which file wins when two disagree

**This block is here and not in `_shared/START-HERE.md`, from 2026-12-15.** The read order exists so that a cold lane does not have to open that page, and a rule kept inside the page a lane is meant to skip is a rule that lane never reads. `START-HERE.md` points at this section and does not restate it: two copies of a precedence block are two truths.

Every quote below is exact as it stands today, and each is found by its own words rather than by a line number: the files it cites grow, and the block this replaces had been re-pointed twice and was still one line short of the clause it quoted.

- **Owner rules over everything:** `_shared/OWNER-DIRECTIVES.md`, as item 2 of the list above puts it: "Where it conflicts with anything in this repo, it wins."
- **Owner rules over the state:** `_shared/OWNER-RULES.md` is document one of the read order, and `_shared/START-HERE.md` says of it: "read before any work starts, before the rest of this file, and before anything else in this repo."
- **A programme's state over the index:** `MEMORY.md`, in its row for `programmes/<slug>/STATE.md`: "the programme's own state; it wins over the index".
- **A plan over the state, where the plan carries a sha:** `BOOT.md`: "When `_shared/NEXT.md` and `_shared/STATE.md` disagree, `NEXT.md` wins, because its row carries the sha of the commit that moved the lane and a sha can be checked, while the state file is a rewrite that can lag a commit. `_shared/STATE.md` wins only where the `NEXT.md` cell is `?` or the lane has no row at all."
- **A lane's row: the task table, not the state.** The chain is written in both files: `_shared/LANE-REGISTRY.md` is rebuilt "from `_shared/AGENT-TASKS.md`, `_knowledge/lanes-registered.json` and `_shared/NEXT.md`", and `_shared/STATE.md` says in its first line that it is written from the lanes register (2026-12-14T11:52). A row's benchmark, its alarm or its return channel is `_shared/AGENT-TASKS.md`'s; a state line that differs is downstream, and it is the thing to fix.
- **The count of lanes: `_shared/LANE-REGISTRY.md`, not either of them.** `_knowledge/CONTRACT.md` says it holds "the only count of lanes in the estate", and that `scripts/registry-counts.py` "fails when another file states a different number".
- **Anything else between the state and the task table: nothing ranks them.** No file in the repo says which wins on a lane's name, its programme or a date, and neither file ranks itself against the other. Written here: quote both lines, write the disagreement into your own `_shared/NEXT.md` row as `BOOT.md` does, and put it to the owner in one line. Do not edit either file to match the other, and do not pick a side.
- **Plans over profiles:** nothing in the repo states this. Written here: a plan that names a target, a host or a class outranks any profile, note or impression about the person who owns it.
- **The repo over any summary of it:** `MEMORY.md` says "Everything here was read from the repo `Tawffik/bounty-targets`" and that "Where two repo documents disagree, the disagreement is written down rather than smoothed over", but it does not make the file outrank the summary. Written here: a summary never outranks the file it summarises, this page and `MEMORY.md` included. The file wins and the summary is the thing to fix.

## The rules that carry the rest

## The mirror

`Tawffik/hunt-method-layer` holds `_knowledge/` one way, primary to mirror, by `scripts/sync-knowledge.py`. An edit made
in the mirror is a fork; the script refuses rather than overwrite, and names the file with both hashes.

The same script also writes the owner record, at its own paths: `OWNER-CONTEXT.md`, `WORKING-STANDARD.md`,
`_shared/OWNER-RULES.md`, `_shared/OWNER-DIRECTIVES.md`, `_shared/OWNER-RULES.ADDITIONS.md`, `_shared/OWNER-CORRECTIONS.md`
and `_shared/OWNER-HISTORY-REVIEW.md`. A fresh agent that has only the mirror can therefore learn how he works, not just
what we do; the mirror's README gives the read order and names what is deliberately left behind. `programmes/` is never
mirrored.

https://github.com/Tawffik/bounty-targets/blob/main/_knowledge/CONTRACT.md
