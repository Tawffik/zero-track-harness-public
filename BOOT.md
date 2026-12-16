> **Not the current state.** The current state is `_shared/STATE.md`, and this file does not restate it: it is the pointer page: the entry point and the read order, not the state. A number in here that also appears there is a second place to say it, and the one place wins.

# BOOT (pointer)

**`AGENTS.md` is the entry point, and the one read order is `_shared/START-HERE.md`.** It sets the chain: its first document is `_shared/OWNER-RULES.md` and its first work file is `_shared/STATE.md` at the
repo root. This page is the short version of what binds and where everything lives; it sets no chain of its own.
`_shared/NEXT.md` is a table of next actions per lane and `FINISH-LINES.md` is the counted remainder per project -
both are consulted from your lane's step, not before it.

**When `_shared/NEXT.md` and `_shared/STATE.md` disagree, `NEXT.md` wins**, because its row carries the sha of the commit that moved the lane and a sha can be checked, while the state file is a rewrite that can lag a commit. `_shared/STATE.md` wins only where the `NEXT.md` cell is `?` or the lane has no row at all. A disagreement is itself a defect: the lane that finds one writes it into its own `NEXT.md` row and tells main, and does not quietly pick a side.

This file is a pointer, not a copy. Two BOOT.md files with different contents is how a lane ends up following the wrong one: one live file, one pointer.
