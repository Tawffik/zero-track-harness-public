# FINDING - a generated claim whose citation resolves and does not support it

Written 2026-12-09 by the project-README lane, at `f1a0aa48`, while writing the three project READMEs. Handed to main
rather than fixed, because `_shared/PROJECTS.md` is another lane's file and `RESUME.md` is generated: a fix made in
`RESUME.md` comes back on the next regeneration.

## The defect

`_shared/PROJECTS.md:11` gives the bug bounty project's next step as: the write token, "the one thing standing in front
of a submission, and it is the owner's to give (`82348664`)".

Message `82348664` is his correction of the estate for demanding a written approval before testing inside a published
programme. It is quoted, with its date and time, at `_shared/OPERATING-RULES.md:47`, and the decision to quote it there
is logged at `_shared/DAILY/2026-12-09.md:15`. It says a published policy is the authorisation. It says nothing about a
write token, and nothing about a submission waiting on one.

So the row carries a claim, a citation, and a citation that does not support the claim.

## Why the citation gate does not catch it

`scripts/sha-cite.py` and the checks around it ask whether a cited id or hash resolves. `82348664` resolves: it is a
real Telegram voice message of 2026-12-09 03:53:29 EET, quoted verbatim in the rules file. Resolution is not support.
A gate that checks the id exists will pass every sentence that attaches a real id to a claim the id never made, which is
the shape most likely to survive review, because the reader stops checking once the id is familiar.

## Why it matters more than one wrong row

`RESUME.md:17` repeats the claim word for word, because `scripts/gen_resume.py` builds that section from
`_shared/PROJECTS.md`. `RESUME.md` is the page a fresh agent reads after a reset. The estate's stated next step for the
bug bounty project therefore reaches every new lane with a false citation behind it, and it will come back after any
hand fix in `RESUME.md`.

## What the record does support as the next step

`programmes/_INDEX.md` section 2: the only four candidates the gate passes are Mattermost's MM-1 to MM-4, and they wait
on his decision to file, not on any work. `FINISH-LINES.md:38` puts the same step beside the ten MM-2 files.

The bug bounty README written from this record carries that step, and records this citation defect in its own conflicts
table, so a reader of the project does not inherit the false one.

## What a fix has to touch

1. `_shared/PROJECTS.md:11`, the next-step cell: replace the claim, or re-cite it to a message that makes it.
2. `scripts/gen_resume.py`, so the regenerated `RESUME.md:17` carries the corrected sentence. Fixing `RESUME.md` alone
   does not hold.
3. `scripts/sha-cite.py` or a new check, if the estate wants a gate for support rather than resolution. That is a
   design question, not a patch: a support check needs a rule for what counts as support, and the honest version of
   that rule may be "a person reads the sentence against the message".

## Not claimed

Nothing here says the write token does not exist. It may well exist and be his to give. The finding is narrower: the
citation attached to that sentence does not say so, and no other file in the tree was found that does.
