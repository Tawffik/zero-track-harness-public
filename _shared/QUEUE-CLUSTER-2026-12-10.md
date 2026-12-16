# The queue cluster: 48 files called QUEUE.md, and they are three documents

Read 2026-12-10 16:28 from the 53-file archive `QUEUE-VERSIONS-2026-12-10.tar.gz` (48 normalising to `QUEUE.md`, five
variants), spanning 2026-12-06T07:16 to 2026-12-10T00:35.

**The finding, and it is not the one the count suggested.** "48 versions of a queue" reads as one document rewritten 48
times. It is not. The files share a name and almost nothing else:

| family | files | what it actually is | authority |
| --- | --- | --- | --- |
| the learning-plan queue | 37 | `# The queue: every artefact the plan consumes` - 121 rows (110 data, 11 content), a status line dated 6 December, about the *learning plan's* artefacts: video kits, lessons, pinned readings | not a hunting queue at all. It belongs to the learning plan, and its newest copy is the one to read: `QUEUE-98c9816a.md` (31,755 B, 2026-12-06T12:00) |
| the generated per-slug hunting queue | 11 | `# QUEUE - <slug>`, produced by `scripts/zt_queue.py --repo . --slug <slug> --write` from the step block of the plan. Nine are superdrug (26 rows: 15 `closed-negative`, 7 `open`), two are swisscom (5 rows) | **the generator is the authority, not any copy.** The output of record is the one in the tree at `programmes/superdrug/QUEUE.md`; the nine superdrug drafts are regenerations of it and the two swisscom drafts were never landed at all |
| supplements to a queue | 5 | `# Replacement rows f...` (3) and `# The A11 rows: less...` (2) - rows written to replace or extend a queue, carrying no queue of their own | each supplement's rows belong in the queue it names, and the supplement is superseded once they are there |

**What this changes.** The estate does not have 48 competing queues to merge into one. It has one generated hunting queue
per slug, of which only superdrug's is in the tree, and a separate 121-row learning-plan queue that shares the filename.
The merge that matters is small: land the swisscom queue from its generator, and move the five supplements' rows into the
queues they belong to. Neither is a 48-way union, and neither needs the other 42 files.

**Why the count was alarming and wrong at the same time.** The inventory normalised on the filename, and `QUEUE.md` carries
none of the words that would flag it as hunting work - the same blind spot that put all 48 outside the bug-bounty tag set.
A file whose name says nothing about its subject is not evidence that it is not about that subject; here the name was the
only thing that made them look like one family.

**What was not done, and why.** The per-row union of the 37 learning-plan copies was not built: they are one document
edited 37 times inside one day, the newest is dated 2026-12-06T12:00, and nothing on the hunting plan reads them. A union
of them is a job for whoever owns the learning plan, and doing it from the hunting lane would be a lane grading another
lane's record.

**The one contradiction found, named rather than averaged.** `programmes/swisscom/QUEUE.md` does not exist in the tree while
two swisscom queue drafts do, so the swisscom queue of record has never been landed. That is not a disagreement between
versions; it is an absent file, and it is why the board carries the plan's steps instead of a queue.
