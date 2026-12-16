# Plan: the push path regenerates START-HERE, so a lane cannot push a stale index

**Written 2026-12-15 22:00 EET, not landed.** Main's decision: the change is right and it does not happen tonight, because
every lane is pushing and a change to `scripts/push.py` is a change to the only door they all go through. Land it when
the tree is quiet, first thing, before a lane starts. Written down here so the reasoning is not carried in a chat.

**The failure, three times tonight.** `_shared/START-HERE.md` is generated from every tracked markdown file. A lane
regenerates it, `--check` reads CLEAN, and then any commit that adds a document turns `start-here` red for everybody
after it: at 21:33 the index described 3,153 documents, at 21:48 it described 3,158, at 21:54 it described 3,160 because
`AUDIT-SEAMS.md` landed in `466a69f60` after the regeneration. Nothing in the pushing lane's path noticed, and the red
appeared in other lanes' push sentences.

**Why `scripts/push.py` and not the alternatives.** It is the one point every lane goes through, it already runs the
gate loop, and it already commits generated files before it pushes (`gate-proof.py --write`, then
`state: the gate loop's record from this push`). A hook cannot commit; a workflow on main puts the churn on main and
races lanes the same way they race each other; a pre-commit hook folds a generated file into a lane's commit, which is
the mixed commit main ruled against.

## The change, in the order it has to run

1. **Dirty check stays first and unchanged** (`refusing_dirt`, `main`'s `git status --porcelain` block). A lane that
   hand-edited `_shared/START-HERE.md` is still refused, because that is a person's writing, not the generator's.
2. **Regenerate, immediately after the dirty check and before the loop:**
   `python3 scripts/gen_start_here.py --repo . --write`. A failure here refuses the push with the generator's own line
   - a push that could not regenerate the index must not go out as if it had.
3. **Run the loop as it runs today.** With the index regenerated, `start-here` is green for this push, which is the
   point: the gate stops being a red a lane inherits for a file it never touched.
4. **After the loop is green**, if `git status --porcelain -- _shared/START-HERE.md RESUME.md` is non-empty, add those
   paths and commit them, in the same block that already commits the loop's state files:

       generated: the index describes the tree this push sends

   **Two files, and no `--only` flag** (main's decision, 2026-12-15 22:00): `gen_start_here.py --write` regenerates
   `RESUME.md` in the same step on purpose, the boot file and the resume must not drift, and a commit whose message
   says "generated" and carries both outputs of one command is one act, not a hand-written commit with a generated
   file folded in. Splitting it would give the generator two modes that can disagree, and a second path nobody tests.
5. **Push**, through the existing `retry_push`, which already rebases and retries. A rebase that lands another
   document makes the index stale again. **The regeneration must therefore run inside `retry_push` on every attempt,
   not only once before the loop**: `retry_push` today retries the push and not the preparation, so without this the
   failure this plan exists to fix reappears inside the fix - a rebase lands a document, the retry pushes, and the
   index at the tip is stale again. Make it a named step of the retry, and say in the retry's output which attempt
   regenerated the index, so a reader can tell that it happened rather than assuming it.

## No exception to the dirty-tree rule is needed

The earlier estimate said this change needs "one named exception to the dirty-tree rule for that single path". It does
not: the regeneration runs *after* `refusing_dirt`, so the file is clean at the check and dirty only because push.py
itself wrote it a moment later, exactly as `gate-proof.py` already does. A lane's own dirty `START-HERE.md` still
refuses, which is the behaviour worth keeping.

## The caveat that has to be in the code, not only here

The START-HERE change is **not itself gated by the run that produced it**: the loop runs before the commit that carries
the regenerated file. That is acceptable only because the file is derived from the tree and its own check runs on the
next push - and because the alternative, a lane pushing an index nobody regenerated, is what put the red in every
other lane's sentence tonight. Put that sentence in the comment beside the block, because the next reader of `push.py`
will otherwise assume everything in that commit passed the loop.

## How to know it works

- **Positive case:** in a scratch clone, add a markdown file, commit it, run `python3 scripts/push.py`. It pushes, the
  branch carries a second commit named above, and `gen_start_here.py --repo . --check` reads CLEAN at the tip.
- **Negative case:** hand-edit `_shared/START-HERE.md` and run `python3 scripts/push.py`. It still refuses at the dirty
  check, naming the file, and nothing is regenerated over the lane's writing.
- **Rename case:** delete a markdown file and push. The index loses it, and `--check` is CLEAN at the tip.
- **Race case:** push while another commit that adds a document lands first. Either the retry regenerates again and
  the tip is CLEAN, or the push refuses and says which of the two happened. Silence is the failure.
- Add both directions to `scripts/push.py`'s own `prove()`, which already plants cases for the gate classification.

## What it costs

About 30 lines in `scripts/push.py`, one generator call before the loop, one commit block beside the existing state
commit, a re-run of the regeneration inside `retry_push`, and two cases in `prove()`. The visible cost to a lane is one
extra commit on any push that adds or removes a markdown file.

## The sentence worth keeping

The alternative to all of this is making `start-here` advisory, which is the wallpaper outcome: a gate that goes red so
often that lanes stop reading it is worse than no gate.
