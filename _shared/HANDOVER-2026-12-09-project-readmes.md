# HANDOVER - the project READMEs, 2026-12-09

Five files, one subject: the project description he asked for in the README of every project. Base commit
`f1a0aa48c82586dff9fd3588399d773c2c8f5936`. Applied and pushed by the landing lane, not by the lane that wrote them.

- `README.md` (root): the estate's own project description, replacing the file on the branch.
- `programmes/README.md`: the bug bounty work, one directory per programme.
- `scripts/README.md`: the harness, the chain and its gates.
- `_knowledge/README.md`: the knowledge base, replacing the existing 344-line file.
- `_shared/FINDING-2026-12-09-unsupported-citation.md`: a claim whose citation resolves and does not support it, in
  `_shared/PROJECTS.md:11` and in the generated `RESUME.md`. Recorded, not fixed: `PROJECTS.md` is another lane's file
  and the fix has to reach `scripts/gen_resume.py` or it comes back.

Every figure in the four is dated and names the commit or the command that produced it, so a reader can re-cut it
rather than trust it.

## Read this before you rebase

`scripts/harness-scope-gate.py` accepts a recorded harness head that is `HEAD` or `HEAD^` and nothing else. The harness
run and the commit that lands have to be adjacent: run the harness on the commit that will be the parent of the landing
commit. A rebase that inserts a commit between the run and the landing invalidates the run, and `harness-scope` goes red
on a tree where the harness ran fine. Observed on this landing at 04:39 to 04:41 EET: a run recorded `24b48c90`, two
commits later the gate read "recorded head 24b48c90 is not the current head (133a9de9) or the commit that head was
written on top of".

## What the landing regenerates, and this series deliberately does not carry

Four generated files move because the tree changes. They are not in this series, because the landing does one
regeneration pass over the final tree and a generated file applied from a patch is a file that describes a tree it was
not generated from.

| File | Command |
| --- | --- |
| `_shared/START-HERE.md` and `RESUME.md` | `python3 scripts/gen_start_here.py --repo . --write` (tracked markdown goes from 1418 to 1422 with this series) |
| `_shared/HARNESS-MAP.md` | `python3 scripts/harness-map.py --repo . --write` |
| `STATE-NOW.md` | `python3 scripts/gen_state_now.py --repo . --write` (the newest commit touching `programmes/` is the one that lands) |

## Four programmes cannot be worked from a readable scope

`python3 scripts/scope-gate.py --repo .` refuses the scope page of four programmes for a named field:
`google-vrp`, `hookdeck`, `mcp-use` and `wordpress-plugins`, on `authorisation_reference`, and on `platform` for two of
them. One of the four is on the board as a live target. The gate reports this on every run and nothing reads it, so it
is written here: those four cannot be worked from a scope a lane can read, and no amount of hunting changes that.

## What this series does not touch

`_shared/PROJECTS.md`, `scripts/gen_resume.py`, any programme's `STATE.md` or scope page, and any library row. The
citation defect that prompted `_shared/FINDING-2026-12-09-unsupported-citation.md` is recorded there and not fixed
here: `PROJECTS.md` is another lane's file and `RESUME.md` is generated from it, so the fix has to reach the generator
or it comes back.
