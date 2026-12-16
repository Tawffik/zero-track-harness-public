# Proposal: make the knowledge wiring a number that can go red

2026-12-08, lifecycle lane (AT-02). Answer to the owner's complaint that the knowledge base is not finished and that its
wiring to METHOD and recon is wired and then unwired. Lifecycle side only: what keeps a wiring pass alive between agents.
The knowledge lane's own design is separate and main merges the two before anything runs. Nothing here is built.

## 1. Why a pass survives one agent and disappears with the next

Not because someone deletes it. Because every row that touches it measures a file, not a read. Measured at `7c66b7ee`:

- `_knowledge/classes/knowledge/` holds 11 files, and AT-06 "Class knowledge" is green on
  `landed(glob=_knowledge/classes/knowledge/*.md) target=11`. The glob is satisfied by the files sitting in the folder.
- The five per-target method files a lane actually executes against name no class file at all: the `PIPELINE.md` files
  under `_knowledge/targets/{wordpress-plugins,mattermost,okx,aiven,superdrug}/` cite `classes/` zero times between them.
- The one sentence carrying the wiring is `_knowledge/METHOD.md` line 197, which tells the sweep to load the class index
  before it sends its first request. METHOD.md took 14 commits today. A hand insert there survives until the next writer
  rewrites that section: the anchor tonight's insert was written against moved five lines in ninety minutes (218 to 223).
- The row that owns the join, AT-13 "Method and target pipeline", is `unmanned`. The class axis row AT-05 still names
  `agent-01M9B79Z3HM90N23HW4F5MJYD5`, which is deleted. A row whose success measure is a glob stays satisfied after its
  owner dies, so the next agent inherits a lane that reads done and has nothing to do.

The mechanism, in one line: a wiring that lives as prose in a shared file, whose owning row measures existence instead of
use, and whose owner can die without the row changing colour. The pass does not survive the agent. The glob does, and the
glob is not the wiring.

One thing the tree cannot currently do at all: the two sides speak different names. INDEX.md's "Our stack rows" column says
hybris-occ, hybris-platform, wordpress, mattermost, meddbase; the pipeline files are wordpress-plugins, mattermost, okx,
aiven, superdrug. There is no crosswalk, so no script could join them even if one tried. The missing object is the crosswalk,
not another sentence.

I did not find a commit that removed the wiring. The S5 pointer has been in METHOD.md since `9789f17b`. What I found is
that nothing carries it between owners, which is the same failure seen from the other side.

## 2. What the lane alarm checks, and what it would need

`wakeschedule-01M9BQCT19KKZP4XWD36C515H1`, every 6 hours, runs `scripts/state-now-gate.py --over-bar`. That derives one
`lane<TAB>bar` line per open row of `_shared/AGENT-TASKS.md` from the row's own alarm window, has `state-now-check.py`
find each lane's last movement in git, and lists the lanes past their bar. Dormant and done rows are named, not judged.

It would not catch an unwiring, for three reasons, worst first:

1. It judges when a lane's files moved, never what they say. A deletion or a rewrite is movement.
2. Worse than neutral: an unwiring is movement, so after one the sweep reads the lane as fresher. The blind spot points the
   wrong way.
3. The rows that carry this wiring are the ones it cannot judge. AT-13 is unmanned, and the class rows measure globs that a
   deletion does not break unless the file itself goes.

What it needs is a content predicate with a floor: a count of how many targets actually name a class file, recorded in a
committed file as a high-water mark, and a red when the count drops below it. That is item 4.

## 3. Who is accountable, and what makes their lane red

One row, AT-13, with its measure changed from `landed(glob=_knowledge/targets/**/PIPELINE.md) target=1` to the census:
`wiring=N of 5 targets name a class file, high-water H`. A live owner is named in it. The pipeline lane is the right owner
because its files are the join's left side, and the class library already has an owner in AT-06.

Three reds then exist without inventing a fourth mechanism:

- owner dies: `agent-table`, already blocking, reds on the dead id, exactly as it did for AT-05 tonight;
- lane stops moving: `state-now`, already blocking, reds on the row's bar;
- wiring comes off: the new `wiring-census` row reds and names the target that lost its citation and the number it fell from.

AT-06's measure should also change from a file count to "every class file is cited by at least one pipeline row, or is
recorded as unread with a date". A library lane should red when nobody reads it. That is the owner's complaint, stated as a
measure.

## 4. The schedule, concretely

- **Every push.** `scripts/wiring-census.py` as gate row `wiring-census`, blocking. It reads the tree at run time, prints
  `wiring: N of M targets, K of 9 classes cited, method pointer yes/no`, and compares N and K against the high-water line in
  `_knowledge/classes/knowledge/WIRING.md`. Under the floor is a red naming the target and the class.
- **Every 6 hours.** The existing sweep gains one step: run the census, and when it is under the floor, one instruction per
  affected lane (continue from where it stopped, say what the state is, name the target and the number), and on a second
  consecutive fire, main with both stamps. The same two-strikes rule as the bar sweep. No new schedule.
- **Weekly.** The owning lane re-derives the census and lands WIRING.md, which is what keeps the high-water honest. That is
  the class axis row's existing 168h bar, unchanged.
- **Once, before the gate goes blocking.** The five pipeline files get the classes they can reach, generated from INDEX.md
  through the stack-to-target crosswalk that has to be written first. Until that backfill exists the floor is 0 and the gate
  is vacuous, so it ships as a warning and flips to blocking in the commit that lands the crosswalk and the five rows.

## 5. The limit, stated rather than papered over

A census counts citations, and a citation can be written by someone who never opens the class file. The number that says the
wiring is live rather than declared is AT-20's daily attempt naming the class file it worked from. Where the census and the
attempt disagree, the census is the weaker number and should be read that way.
