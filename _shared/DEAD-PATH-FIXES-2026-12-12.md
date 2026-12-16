# DEAD-PATH-FIXES-2026-12-12 - two edits that landed, one withdrawn, and the rule the withdrawal teaches

**A register, not a start.** `AGENTS.md` is the entry point; this page is a work list and its own correction.

**What it is.** The six dead paths the sweep of 2026-12-12 turned up, reduced to what is actually wrong. Three of the six
were never wrong: they are deliberate references to attempt files that moved, and the sentences that carry them say so,
with the date they were checked and the file that holds the measurement now.

That leaves **two** edits, not three. Both are in `_shared/STATE.md`, both were written out below, and **both have
landed** - checked at 12:18 on 2026-12-12, in the file's own Arabic:

- it now says `loop.yml` runs once a day at 03:37 UTC and that "the hourly.yml file that used to be written here is not
  in the tree";
- it now points the seventeen verifiers at `scripts/verifier-count.py` and its gate, and says "the ABH-VERIFIERS.json
  file does not exist in the tree at all".

The third edit, the one against `FINISH-LINES.md:53`, is withdrawn. The reason is the useful part of this page.

## The withdrawn edit, and why it was wrong

**What this page said:** that `FINISH-LINES.md:53` was wrong to say `Tawffik/BugBountyCI-old` carries
`results/infodisc/datacamp.com/report_20260705_0117.md`, because the repository does not carry it - a direct read
returned 404 and a filename search inside the repository returned nothing.

**What the row actually says, quoted from head:**

> **Landmine, 2026-12-10.** `Tawffik/BugBountyCI-old` carries `results/infodisc/datacamp.com/report_20260705_0117.md`
> (blob `f77141b`) and `results/infodisc/oneplus.ch/report_20260705_0207.md` (blob `add3e53`) **in its object graph,
> reachable from 172 `refs/pull/*/head` refs off commit `614a1f3` and from no branch tip** ... It was never filtered:
> 0 of its 172 tips carry the path, so a tip-only reading says clean and the pull refs say otherwise.

The row says object graph and pull refs. Both checks I ran - a read at `main` and a filename search - see branch tips
only. So both returned "not there" and neither was evidence about the claim. The row was right; the check was measuring
a different surface and I reported it as a fact about the repository.

## The rule this page exists to carry

**A check proves only the surface it read.** Three times on 2026-12-12 a check that read one surface was reported as a
fact about the whole repository, and each time a reader would have been misled in the same way:

| The check | What it actually read | What it was reported as |
| --- | --- | --- |
| a direct read of a path | the file at the default branch tip | "the repository does not carry it" |
| a filename search inside a repository | files indexed at branch tips | "nothing by that name anywhere" |
| a path scan of a document | every string shaped like a path | "six dead citations" - three were deliberate historical references that said so in the same sentence |

The habit that fixes it costs one clause: name the surface. "Not at that path on `main`" is a fact. "Not in the
repository" is a claim about an object graph, a history, 172 pull refs and a search index, and it needs a check of all
of them or a narrower sentence.

The same clause applies to the two edits that landed. They say "not in the tree", which is what was read, and not "does
not exist", which would have been a claim about every surface.

## The pattern the other three already use, and the estate should copy

`_shared/OPERATING-RULES.md` cites three attempt files that are gone, and every one of them is correct:

- "**Why the citation moved.** This rule first named `...clinical-handlers.md`, which is not in the tree - 404, checked
  2026-12-10 - so the bracket now names the file that holds the measurement." The live file is named in the same
  sentence, and the same paragraph appears again for `...d22-dependant-handler-remeasured.md`.
- "**Correction to 6381ad5f, kept in the record rather than rewritten.**" - it quotes the commit's wrong Claims line,
  gives the corrected claim, and says the commit was not amended because a force-push to fix a sentence is a worse
  trade than an append-only correction.

That is the shape of a citation to a file that is gone: name it, say when it was checked, name what holds the fact now,
and never rewrite the record. Three sentences in the estate already do it, and this page is the fourth kind - a
correction kept rather than deleted.

## What is not on this list

- The `_shared/OWNER-RULES.md` names `RECON-LOG.md` and `JS-ANALYSIS.md`, which resolve to nothing. They are rule text
  about what a programme should produce, not citations to a file that exists, and the choice between "point at a real
  path" and "mark it as a template" belongs to whoever owns the rule text. Recorded in
  `_shared/READ-ORDER-POINTERS-2026-12-12.md`, section 1, with both candidates written out.
- The index. It is missing 600-odd documents and carries at least one row for a file that is gone; that is one
  regeneration plus the two workflow fixes already in the push queue, not a sentence.
