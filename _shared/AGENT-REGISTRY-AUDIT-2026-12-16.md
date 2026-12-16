# Agent registry audit, 2026-12-16

**The question.** Does every row in `_shared/AGENT-TASKS.md` name an agent that exists, and does a row that says it is
running mean that something is running?

**The instrument.** `scripts/agent-registry-check.py`, run from the parent's box against that parent's own
`tools tasks list --json`. It has to run there: from a task box, `tools tasks get` answers "task agent not found" for an
agent that exists outside its scope - measured against main's own id on this date - so a sweep from a task box would
prove live rows dead. The list read here is main's own, 22 agents, attached at 00:37.

## What it found

| Measure | Number |
| --- | --- |
| rows in the table | 62 |
| distinct agent ids named | 56 |
| ids that are live in the list | 3 |
| rows whose agent is gone | 59 |
| of those, rows whose status said open | 33 |
| live agents in the list | 22 |
| live agents the table documents | 3 |
| rows claiming a wake cadence (`wake: every N min`) | 28 |
| wake-claiming rows whose agent exists, so whose wake could be firing | **0** |
| live agents with no wake at all | 12 |

The last two rows are the two facts this audit was for. **Twenty-eight rows claim a wake cadence and not one of their
agents exists**, so none of those wakes is firing and every one of those rows reads as armed. And the twelve live agents
with no wake are one-shot workers that are supposed to have none: they are separated here rather than counted as idle,
because "no wake by design" is not a defect and "a wake claimed and not firing" is the only defect in that column.

## The repair, and what it says

59 rows carry `agent expired 2026-12-16`, with the evidence in the row: the agent is not in the live list. The word is
`expired`, not `never existed`. A finished agent drops off the list after its 24 hour expiry, and this table cannot say
whether a given id was deleted, expired or never created; a correction that claimed the stronger fact would be the
dormant header again, one level down. The 33 rows whose status said open now say `expired 2026-12-16 (was open; its agent
is not in the live list)`, because a row that says open while nothing is running is the failure this audit was run for.

The three live ids are left alone.

## What this audit cannot say

- **Why** each agent is gone. Expiry, deletion and a mistyped id look identical from here.
- Whether a row whose agent expired had its work picked up by another lane. The table does not carry that, and the
  programme's own `STATE.md` is where it would be.
- Anything about the 19 live agents the table does not document. That is the larger half of the same defect and it is
  the next thing to write down, not something this repair fixes: the estate is running agents its own table does not
  name.
