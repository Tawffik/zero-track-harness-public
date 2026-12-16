# Front door defects, 2026-12-09

**What this is.** The result of a cold read of this repository by an agent that had never seen it, on main's
instruction, 2026-12-09 09:43-09:50 EET. Fourteen defects, ordered by how much wrong action each would cause. Each
carries its `file:line`, one sentence on what a lane would actually do wrong because of it, and the door it breaks.

**How the read was done.** `_shared/START-HERE.md` first, then the files it names in its own order: `AGENTS.md`,
`_shared/OWNER-RULES.md`, `_shared/OPERATING-RULES.md`, `_shared/DAILY/2026-12-09.md`, `_shared/LANE-BRIEF.md`,
`MEMORY.md`, then only what those named. Files read through the GitHub API at `main`, 2026-12-09. No memory, no
observation database, no other lane's report. No target work and no programme opened: this is a reading, not a run.

**What it is not.** Not a fix, not a second state file, not a rule, and not a lane. Nothing here has been changed in
the tree. It is a worklist for the lifecycle lane, which owns the files it points at and is the single push route.

**The labels.**
- **Door**: the document whose promise the defect breaks. The five doors are the five documents that each present
  themselves as the start of the read: `_shared/START-HERE.md`, `AGENTS.md`, `BOOT.md`, `_shared/LANE-BRIEF.md`,
  `MEMORY.md`. Where the defect breaks the state layer instead of a door, the label is `state`.
- **Strong**: one of the three that would have produced the most wrong action. They come first.

---

## Two rulings, decided (main, 2026-12-09). Not open questions.

**R1. GitLab and WordPress are refused by rules 56 and 55.** They come out of every queue, ranking and open-decision
list. The packages, the census and the material stay in the record as material. A lane that proposes either is
proposing a refused target. The lines that still carry them as live or as a decision for him:
`programmes/_INDEX.md:125` (money queue rank 5, "highest ceiling"), `programmes/_INDEX.md:334` (open decision 3),
`MEMORY.md:149-153` (priority order, GitLab first) and `MEMORY.md:306-307` (open question 2, the five-minute test).
`programmes/_INDEX.md:140` already states the refusal and its move should read `none`, not `his`.

**R2. Aiven Valkey was decided on 2026-12-07 not to be filed.** The decision line stays: `MEMORY.md:310-312`. Every
index line that reopens it goes. Four lines reopen it today, not three: `programmes/_INDEX.md:120` (money queue rank
2), `:138` (programme row, live, move `his`, "File the Valkey report"), `:180` (candidate row, parked, move `ours`,
"unpark on content read back") and `:332` (open decision 2). The count is four because the candidate row reopens it in
the same way the other three do; the ruling's wording says three, so the lifecycle lane should apply it to all four
or say why one stays.

---

## The three strong ones

### 1. F11 is dead in two places and live in two. A lane would file a closed finding.
- Evidence: dead at `programmes/_INDEX.md:174` ("None: closed by SD-EX-09, do not file") and `:330` ("F9, F11 and
  F12 are dead on SD-EX-04, SD-EX-09 and SD-EX-16"). Alive at `:121` ("F11 is **not** dead: SD-EX-09 is a hold for a
  missing attacker win, not a kill ... F11 is the one that waits on his read") and `:136` ("F11 live and waiting on
  his read"). `MEMORY.md:303-305` refuses only F9 and F12. Both index readings cite SD-EX-09 and disagree about what
  it does.
- What a lane would do wrong: it would file a closed finding. The index tells it to read the money queue first
  (`:115`), the money queue puts F11 at rank 1 as the one waiting on his read, so the lane's first act of the day is
  to put a finding the programme's own clause has already closed in front of him as the top of the queue. The lane
  that reads section 4 first does the opposite and drops a finished finding. Same file, same day, two answers.
- Door: state. **Strong.**

### 2. The state is off the front door's own path. A lane would report three-day-old numbers as today's.
- Evidence: `_shared/START-HERE.md:6-14` names `AGENTS.md`, `OWNER-RULES.md`, `OPERATING-RULES.md`,
  `DAILY/2026-12-09.md`, `LANE-BRIEF.md` and `MEMORY.md`, and never names `STATE-NOW.md`. `STATE-NOW.md` appears
  only as a row of the generated index, `_shared/START-HERE.md:375`. `AGENTS.md:14` calls it "the only file read
  before acting". `_shared/START-HERE.md:14` sends the reader to `MEMORY.md` instead, which is written 2026-12-06
  03:50 (`MEMORY.md:9`) and opens "Not a starting point" (`MEMORY.md:3`).
- What a lane would do wrong: it would tell him GitLab is priority one and ask him to run the five-minute test.
  That is `MEMORY.md:149-153` and `:306-307`, and rule 56 (`_shared/OWNER-RULES.md:643-647`) refuses GitLab outright,
  so the lane spends his attention on a target no lane may touch. It would also never see the lane freshness table
  or the five decisions waiting on him (`STATE-NOW.md:48-52`), which are the two things a taking-over lane most
  needs and the only place they exist.
- Door: `_shared/START-HERE.md`. **Strong.**

### 3. Five doors, each claiming to be the only one. A lane would work a target without ever meeting the rules.
- Evidence: `_shared/START-HERE.md:6-14` (AGENTS, OWNER-RULES, OPERATING-RULES, DAILY, LANE-BRIEF, MEMORY);
  `AGENTS.md:12-30` (STATE-NOW, BOOT, OWNER-DIRECTIVES, CONTRACT, LANES, METHOD, then the index); `BOOT.md:6-9`
  (NEXT, FINISH-LINES, STATE-NOW, BOOT); `_shared/LANE-BRIEF.md:3` ("in this order and no other": STATE-NOW, BOOT,
  AGENTS, OWNER-DIRECTIVES, CONTRACT, LANES, METHOD); `MEMORY.md:3` (BOOT, AGENTS, OWNER-DIRECTIVES, CONTRACT,
  LANES, METHOD); and `_shared/READ-FIRST.md:3`, which calls itself "the second read its order names" when
  `AGENTS.md` never names it. `_shared/START-HERE.md:12` also says a lane that has not read "all four" has not
  started, while `_shared/LANE-BRIEF.md:3` sets a chain of seven.
- What a lane would do wrong: it would open a GitLab attempt. A lane that enters at `_shared/LANE-BRIEF.md:3` reads
  seven files, and `OWNER-RULES.md` and `OPERATING-RULES.md` are not among them, so it works the day without meeting
  rule 55, rule 56, or the user-agent rule at `_shared/OPERATING-RULES.md:61-65`, and it reads STATE-NOW before the
  document that explains what STATE-NOW is for. Which chain you enter by decides which rules you never see.
- Door: all five. **Strong.**

---

## The rest, in order

### 4. Two live STATE-NOW files, a day apart, both "rewritten, never appended".
- Evidence: `_shared/NEXT.md:11` (the file `BOOT.md:6` sends you to first) names `chat-memory/STATE-NOW.md` on
  `Tawffik/agent-reference` as the live state. It exists, reads `updated: 2026-12-08T19:46:47+02:00`, and its own
  first line names `_shared/READ-FIRST.md` as the entry point. `_shared/LANE-BRIEF.md:15` says that copy "is not
  readable from here"; `STATE-NOW.md:10` says the pointer to it "is deleted".
- Wrong action: it would work from a state a day older than the root file and follow a fourth entry point, because
  the two files that describe where the state lives disagree and the one it reads first is the wrong one.
- Door: `BOOT.md`.

### 5. Aiven's Valkey row has four answers. A lane would reopen a settled decision.
- Evidence: `programmes/_INDEX.md:138` (live, move `his`, "File the Valkey report, or decide to push it to a chain
  first"), `:120` (money queue, "Parked, not his"), `:180` (parked, move `ours`, "Aiven publishes no SSRF clause, so
  no decision of his can unpark it"), `:332` (open decision: "file the Valkey report now, or push it toward a chain
  first?"), `MEMORY.md:310-312` (decided 2026-12-07, not to be filed, "a lane may not re-open it").
- Wrong action: it would put a question back to him that was answered on 2026-12-07, which rule 13 forbids
  (`_shared/OWNER-RULES.md:218-220`) and which costs him exactly the attention the rules are written to protect.
  Ruling R2 above closes it; these four lines are the work.
- Door: state.

### 6. The money number has three versions. A lane would report the wrong one.
- Evidence: `README.md:34` (26 filings sent by him, 1 accepted, $0 received, 7 of 17 answered not-a-vulnerability);
  `MEMORY.md:124-133` (16 filed, 12 answered, 0 accepted, $0); `programmes/_INDEX.md:197` (Review row, "0 filed, 0
  accepted, $0 paid"). `MEMORY.md:135-139` adds AHEAD 0.00 at n=3.
- Wrong action: it would tell him the money position from whichever file it read first. Rule 2 makes money the only
  measure (`_shared/OWNER-RULES.md:170-172`), so this is the one number a report cannot get wrong, and 0 accepted and
  1 accepted are not the same claim.
- Door: `MEMORY.md` and state.

### 7. The repository is described as public and is private.
- Evidence: `STATE-NOW.md:10`, stamped 2026-12-09T09:38:41+02:00, says "The record is one public repository" and that
  an anonymous `git ls-remote` lists its refs. `MEMORY.md:11` records it going private again at 2026-12-09 07:57:25.
  The GitHub API for the repository returned `private: true` on 2026-12-09.
- Wrong action: it would cite a URL as one a reader can open, or trust an anonymous check it never ran, and the
  citation resolves to a 404 for anyone outside the account. `MEMORY.md:9-12` and `STATE-NOW.md:10` already disagree
  about which of them is current.
- Door: state.

### 8. The gate has four counts. A lane would believe it is watching the right loop.
- Evidence: `_shared/NEXT.md:54` ("8 من 30 gate"), `STATE-NOW.md:11` (`gate-modes/1  CLEAN  33 gate(s)`),
  `README.md:5` ("the gate list reads 38 rather than 33"), `_shared/START-HERE.md:26` (42 gates, 37 blocking and 5
  advisory). `scripts/gate-loop.py` holds 42 gate entries, 37 `True` and 5 `False`, counted 2026-12-09.
- Wrong action: a lane that reads STATE-NOW, as `AGENTS.md:14` instructs, believes the loop has 33 gates and will
  read a gate output naming gate 40 as if it came from somewhere else, or conclude the loop it ran is not the
  accepted one.
- Door: state.

### 9. Six owner rules are not in the file the front door calls the rules.
- Evidence: `_shared/OWNER-RULES.md:19-20` says "a gap in the numbers is a number nothing was written at" and the
  index runs 20 then 27. `_shared/OWNER-RULES.md:265-268` says rules 20-26 were captured in
  `_shared/OWNER-RULES.ADDITIONS.md` and "are not repeated here". `_shared/START-HERE.md:53` calls `OWNER-RULES.md`
  "the owner's standing rules" and never names the additions file.
- Wrong action: it would work without six of his rules and would report "no rule covers this" for something he has
  already ruled on. The gap reads as deliberate and is not.
- Door: `_shared/START-HERE.md`.

### 10. START-HERE characterises two rules wrongly. A lane would cite a rule that does not exist.
- Evidence: `_shared/START-HERE.md:54` says "Rule 00 gates whether work may start". There is no rule 00; that content
  is rule 20 (`_shared/OWNER-RULES.md:136`), and "00" exists only in `MEMORY.md:25`. The same line says rule 18 is
  "work ten targets instead of twenty projects", but rule 18 is "Direct the lanes to think properly"
  (`_shared/OWNER-RULES.md:242`), whose own gloss says the ten-target list is "current work rather than a ceiling",
  and `MEMORY.md:75` records that he rejected the ten-target list.
- Wrong action: it would treat rule 18 as a ten-target ceiling he refused, and refuse a better target on the
  strength of a rule that says the opposite.
- Door: `_shared/START-HERE.md`.

### 11. `_shared/STATE-NOW.md` does not exist, and the day's decisions file points at it.
- Evidence: `_shared/DAILY/2026-12-09.md:3` ("Read it before `_shared/STATE-NOW.md`") and `:7` ("not a second copy
  of `_shared/STATE-NOW.md`"). The file is at the repository root; the `_shared/` path returns 404.
- Wrong action: it would stop at a 404 on the third document the front door makes it read, or conclude the state
  file is missing and go looking for another one, which is defect 4.
- Door: `_shared/START-HERE.md`.

### 12. The external-programmes next action was already done. A lane would redo finished work.
- Evidence: `programmes/_INDEX.md:162-163` and `_shared/NEXT.md:78` both give "read its policy and write `scope.md`"
  as the next action. `programmes/hubstaff/scope.md` and `programmes/perlego/scope.md` both exist, read live at
  2026-12-09 06:31 EET.
- Wrong action: it would re-read two programme pages and rewrite two scope files finished three hours earlier, and
  report that as the day's progress, which rule 7 (`_shared/OWNER-RULES.md:194-196`) and rule 10 (`:205-208`) both
  name as the failure. The real next action is in `programmes/hubstaff/STATE.md` section 1, item 2.
- Door: `_shared/NEXT.md`.

### 13. The money queue breaks its own table.
- Evidence: `programmes/_INDEX.md:124` puts a paragraph ("The only four candidates the gate passes are Mattermost's
  MM-1 to MM-4...") between row 4 at `:123` and rows 5 and 6 at `:125-126`.
- Wrong action: it would read a four-row queue, because rows 5 and 6 render as body text, and miss the GitLab and
  WordPress entries that R1 now removes anyway. The section the index tells you to read first is the one that
  renders wrong.
- Door: state.

### 14. The lane count has three answers.
- Evidence: `_knowledge/LANES.md:34-62` holds 24 lane rows; `STATE-NOW.md:68` and `_shared/NEXT.md:3` both count 23;
  `_knowledge/LANES.md:114-130` binds only 15 of them to a directive.
- Wrong action: a lane whose row is the 24th cannot tell whether its freshness bar is unset or whether it is missing
  from the table the gate reads, so it either ignores a real red or chases a bar nobody set.
- Door: state.

---

## How this file lands

- It is a new tracked markdown file, so `python3 scripts/gen_start_here.py --write` must run in the same commit, or
  the `start-here` gate refuses the push (`_shared/START-HERE.md:42-44`).
- It is an unowned file, so the landing commit claims it with a row in `_knowledge/LANES.md`, which is the lifecycle
  lane's write (`_knowledge/LANES.md:101-103`).
- Nothing in it has been applied. The two rulings are main's, dated, and the four Aiven lines are the work R2 leaves.

## Two classes added at landing (main, 2026-12-09 09:50)

- **A delivered file that never existed.** A report says a file was delivered, and no commit holds it. The read that
  caught it: the claim, the path and `git log -- <path>` side by side. A delivery is a commit sha, not a report.
- **Closures the estate cannot reconstruct.** Five programmes are reported closed. Shopify and SoundCloud are proved by
  their own records; three are not, and no lane may repeat the closure as fact until the record that proves it is
  found. The rule: a closure carries the file and line that closed it.

## Landing notes (lifecycle lane, 2026-12-09)

- #6 settled: one money number, from `submissions/OUTCOMES.md:101-113`, written into README, MEMORY and `programmes/_INDEX.md`.
- #14 settled: `_knowledge/LANES.md` holds 24 ownership rows; `scripts/agent-table.py` measures 23. The one it does not
  measure is the "Next-action state file" row, which is a file, not a running lane. Both counts are right for what they count.
- R2 applied to all four index lines, as main asked.

