# The index lane

What this lane owns: `programmes/_INDEX.md` (the source of truth for state), the generated Notion board, the `_shared/`
documents that hold the method and the record, and the guards that keep the index honest.

## The weakest point, named

**The index is the deliverable and nothing checked its rows.** The coverage gate reads the 22 programme folders; the
other ~130 rows - projects, ideas, dossiers, tools, open decisions, the debt - had no schema check at all. A row could
lose its state, its next action or its move, or say "in progress", and the board he actually opens would be generated
from it. That is the one failure that would make the whole lane worthless, because the index exists so he never has to
re-explain his work, and a row that cannot say what state a thing is in makes him do exactly that.

It was also the step skipped for being boring: reading 189 rows by hand is nobody's idea of work.

## How it is closed

`scripts/index_lint.py`, run by `.github/workflows/harness.yml` step "Refuse an index row that is not a state". It
refuses a row with no state, a state outside the six, no next action, a move outside `his`/`ours`/`none`, no evidence,
an empty money cell, a duplicated title, or activity wording where a state belongs. It fails the run; it does not warn.

What the first run changed: one candidate row carried a raw pipe inside a code span, so every column after it had
shifted - its state, next action and move were not the cells the header promised, and the board was generated from that
row. Corrected. It also found two entries sharing a title; the linter now keeps backticks significant, because
`` `tiktok` `` the programme and "TikTok" the channel are two different things and renaming one would have churned the
board.

Recorded in `_shared/FAILURE-LOG.md`, so the next lane inherits the guard rather than the mistake.

## The next gap in this lane, not yet closed

`scripts/index_to_notion.py` shells out to the `tools` CLI, and the `tools` CLI exists in a different sandbox from the
repo. So the board can only be regenerated from the sandbox that has both, and a session that has only the repo can
edit the index without being able to publish it. Two ways to close it: give the script a local-file mode
(`--index programmes/_INDEX.md`) so it needs no fetch, and run the Notion calls from the sandbox that has the CLI; or
move the whole sync into the Action with a Notion token as a repository secret. Not closed tonight because it changes
where a credential lives, which is his decision, not the lane's.

## What this lane does not own

The programme records (`programmes/<slug>/`), the ledgers and the gate (harness lane), the target choices (dossiers
lane), the reports and their filing (the programme lanes). This lane reads them and states their state; it does not
change them.
