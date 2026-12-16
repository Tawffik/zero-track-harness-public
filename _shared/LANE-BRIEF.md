# LANE-BRIEF - the five reads before work, and the one line after it

**Why this file exists.** A lane's context resets every few hours. Before this, resuming meant re-reading a 700-line
rules file, a 300-line STATE and a chat transcript, and a lane that could not do that either re-derived the programme or
invented it. The protocol below is fixed so that the first minute after a reset costs three reads and no guessing.

**The entry point is `AGENTS.md` at the repo root.** This brief is Document four of the read order in
`_shared/START-HERE.md`, and a lane that has read only this file has not read the entry point: `AGENTS.md` is where the
map of every document is, and where the three files a cold lane needs are named with their sizes.

**Nothing a lane needs may live only in a chat transcript.** A fact that exists in a chat and nowhere else is not a fact
this estate can act on: it cannot be cited, gated or recovered. If something matters, it goes into a STATE, a rule, or
a decision line.

## The protocol

### Open: five reads, in this order, then the skills it loads

    python3 scripts/lane-brief.py open --repo . --programme <slug> --lane <your lane>

1. **STATE** - `programmes/<slug>/STATE.md` (or `STATE-NOW.md`): the programme's header, its sections and its open
   questions. **If there is no STATE the brief refuses and the lane does not start.** It never falls back to a
   transcript, and where `scripts/programme_records_allow.txt` carries a reason, the refusal quotes it.
2. **RULES** - the rule index at the top of `_shared/OWNER-RULES.md`: every rule number and its title. The full text is
   read when a rule is being applied, not before.
3. **LAST FIVE DECISIONS** - the last five lines in `_shared/LANE-DECISIONS.jsonl` for that programme, plus any line
   recorded against `estate`. Each carries its evidence paths.
4. **THE PLAN FOR THE STAGE THE LANE IS ON** - `BUG-BOUNTY-PLAN-2026-12-11.md`, the section for that stage: what the
   stage asks, **what it produces**, the gate it has to pass and what has to be true for it. The stage comes from
   `_knowledge/targets/<slug>/PIPELINE.md`; a programme with no pipeline file is on **S0**, by the method's own rule
   (no file, no stage). `--stage S5` overrides it for a lane deliberately working ahead.

5. **THE TIMELINE** - `_shared/TIMELINE.md`, the one path every lane, agent, model and room reaches it by. `open`
   prints its row count and its newest dated row, and `python3 scripts/timeline-path.py --repo . --show` prints the
   path, the Drive copy's id and the newest row. Read the rows for your programme before you decide anything new:
   a decision already made, a target already dropped and a constraint already discovered are in there, and a lane
   that re-proposes one of them is the cheapest kind of wasted night. `_shared/TIMELINE-PATH.json` names the path
   once; the file is the authority and the Drive copy is a byte-for-byte upload of it, never read back. The copy is
   refreshed by the lifecycle lane in the same landing that changes the timeline: the record carries the file's
   sha256, and `--check` says STALE and prints the upload command until the copy and the stamp are both done.

The plan read is mandatory and it is not a summary: if the plan is missing, or has no section for the stage, `open`
refuses. A lane that cannot say which stage it is on and what that stage produces has no brief.

Then the lane says, in one line, **which stage it is on, what the plan says that stage produces, and why**.

### The skills the brief loads, and the receipt they need

**Sixth item, and not a sixth read.** `open` prints, after the five reads, one section headed `SKILLS LOADED FOR STAGE
Sx`: the technique skills `scripts/skill_loader.py` returns for the lane's stage, and any whose signal matches
`--surface`, each with its id, its class and the signal it applies to. The five reads are what a lane resumes from; the
skills are what it acts with, which is why they are printed rather than linked - a lane told where a library is has to go
and find the right file, and a lane handed six ids has six moves.

**Why it is printed and not pointed at.** The estate has a library of ninety class skills and, until the receipt rule, no
way to say which of them any run had opened; the first count of that question found most of them never cited. The
technique library is wired the same way on purpose: a skill the brief does not load is not in the lane's context, so the
brief prints the ids it loaded and the lane writes one of them back.

**The receipt is checked, not requested.** A lane that uses a skill writes, in the attempt header beside `map_row:` and
`primitive:`: `skill: _knowledge/skills/SK-nnn.md`, or `skill: playbooks/<class>.md` for a class skill.
`scripts/skill-load.py` reads both libraries, counts the citations, **refuses an id that does not exist and prints the
ids that do**, and prints the never-cited list - so a receipt is a claim the record checks, not a line a lane is trusted
to have written. A lane whose surface no skill covers writes `skill: none - <what the library does not cover>`, with the
reason, and that is a recorded gap rather than a silent skip.

### Why the timeline is a read and not a link

He asked on 2026-12-12 that every lane, agent, model and room be linked to the timeline, the one on Drive. A link in
a document is a path a lane has to already know; a read is a path it cannot miss. The timeline was reachable for a
week and nothing in a brief named it, so a lane that wanted the history had to guess at it - and a lane that guesses
at the history re-proposes what was already refused. `scripts/timeline-path.py` is the gate: it fails when the path
stops resolving, when a second file claims to be the timeline, and when the lane brief, the agent roster or the brief
script stops naming it.

### Why the plan is a read and not a link

The plan is the only file that says what "done" means at each stage. A lane that opens without it does the work it
can think of rather than the artefact the next stage needs, and the estate has paid for that already: S2 recon with
no dated host list, S3 inventories that sampled one domain, findings that reached a gate with no proof because no
stage ever said a proof was the output. The plan is four lines of reading that prevents each of those.

### Close: one line, with evidence, and the knowledge file it read

    python3 scripts/lane-brief.py close --repo . --programme <slug> --lane <your lane> \
        --decision "<one line>" --evidence <path> [--evidence <path> ...] \
        --knowledge _knowledge/<the file you read>

Appended to `_shared/LANE-DECISIONS.jsonl` as one JSON object: `at`, `lane`, `programme`, `decision`, `evidence`,
`knowledge`. The command refuses an empty decision, a decision over 400 characters, a decision with no evidence path, and
an evidence path that does not exist.

**A close that names no knowledge file is dropped, not recorded.** An answer that used no knowledge is not an answer,
and recording it would make the estate's memory look better read than it is. The same rule applies to a path outside
`_knowledge/`: the file a lane read is what makes its answer reviewable, and anything else is a note. `check` fails on
any recorded line with no knowledge, so the rule is enforced at both ends - nothing enters the log without it, and a
line that gets in by hand turns the gate red.

### What the open prints about knowledge coverage

After the plan section, `open` measures the stage's knowledge requirements from `_knowledge/STAGE-KNOWLEDGE.md` and
prints `N of M requirements present`, naming every gap and the path it is expected at. So a lane sees what is missing
**before** it works the stage, rather than discovering it mid-work.

### Check

    python3 scripts/lane-brief.py check --repo .

Every line parses, carries all six fields, names a programme that exists, carries evidence, and names a knowledge file. Wired into
`scripts/gate-loop.py` as `lane-brief`, blocking, with its mode declared in `scripts/gate-modes.py`; `prove` runs twenty-eight
planted cases before it judges.

## What this is not

- **It is not `_shared/DECISIONS.md`.** That file is the register of the owner's decisions, numbered `D-nn` and keyed to
  `Tawffik/project-brain`. A lane decision is not his, has no number, and must never be cited as one.
- **It is not a journal.** A decision line records what was decided and what proves it. Anything longer belongs in the
  programme's own files, and the decision line points at them.
- **It is not a substitute for the STATE.** The brief reads the STATE; it does not write it. A lane that changed the
  programme's state updates the STATE, and the decision line records that it did.

## The cold-start proof, as run on 2026-12-11

A lane that had never seen the tree ran `open` on `superdrug` with nothing but the repo. From the five reads it could
name the programme, its open questions, the rule that governs filing (rule 1, never send anything on his behalf), that
no lane had recorded a decision for it yet, **that it is on S3 - endpoint inventory, set by the method lane on
2026-12-07 in `_knowledge/targets/superdrug/PIPELINE.md`**, and **that S3 produces `programmes/superdrug/ENDPOINTS.md`
plus the enumeration list it came from, with `recorded / seen = 1` per domain as the gate**. That is the acceptance
test: a cold lane states its stage, its expected artefact and why, from these five reads alone, and never from a
transcript.
