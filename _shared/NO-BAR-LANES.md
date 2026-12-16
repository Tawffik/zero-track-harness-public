# NO-BAR LANES - the eighteen lanes the freshness gate names and does not judge

Written 2026-12-10 at main's instruction, on the tree at `9730ed898`. `scripts/state-now-gate.py` reports 32 lanes, 14
of them inside a bar and 18 named with no bar. "0 over their bars" is true of the 14. This file answers the other 18,
one row each: why it has no bar, and what would notice if the thing it waits on happened.

**Why a bar is the wrong instrument for all eighteen.** A bar is a clock: it says a lane has gone too long without
moving. Every one of these lanes is `dormant` in `_shared/AGENT-TASKS.md`, which means nobody is expected to work it
until something outside the lane changes - an owner is named, a programme reopens, a record appears. Judging them by
a clock would produce a red every period for work nobody has been asked to do, and a bar that reports eighteen reds
is not a measurement. That is why `scripts/state-now-check.py` carries no fallback bar and why the 18 are named
instead of judged.

**What is missing is not the bar. It is the detector.** A parked lane is only safe if something notices when the
condition that ends the park is met. `scripts/agent-table.py` refuses a `parked` cell that gives no reason, no return
condition or no checker, and refuses a checker that is not a file in this tree. What it does not do - and cannot, as
a validator - is check that the named script *looks for the condition*. Read against what each named script actually
does, one of the eighteen has a detector that watches its condition, four wait on a file that any reader can glob for
and no script does, and thirteen name a checker that exists and does not look for what they wait on.

| lane | what it is parked on, in the row's words | the checker the row names | what that checker actually does | detector |
| --- | --- | --- | --- | --- |
| AT-03 Harness gate | "the chain is green at this head and runs on every push, so no agent is needed, returns when a push runs the chain" | `scripts/gate-loop.py` | runs the chain on every push, which is exactly the condition | **watches it** |
| AT-28 Proactive value creation | "nothing in this tree records a proactive deliverable ... returns when the lane writes a record of each landed improvement under `_shared/PROACTIVE-*.md`" | `scripts/agent-table.py` | validates the row; no glob for `_shared/PROACTIVE-*.md` anywhere | **artifact in the tree, nothing globs for it** |
| AT-29 Agent mail notification manager | "returns when a forwarded-notice record lands under `_shared/AGENT-MAIL-*.md`" | `scripts/agent-table.py` | as above; no file matches the glob today | **artifact in the tree, nothing globs for it** |
| AT-30 Instinct-to-Instinct | "returns when each accepted request lands a record under `_shared/I2I-*.md`" | `scripts/agent-table.py` | as above; no file matches the glob today | **artifact in the tree, nothing globs for it** |
| AT-32 Estate memory audit | "returns when an audit finding lands under `_knowledge/AUDIT/` from that lane" | `scripts/agent-table.py` | as above; nothing reads `_knowledge/AUDIT/` as a return condition | **artifact in the tree, nothing globs for it** |
| AT-04 Stack library | "no owner since its agent was deleted on 2026-12-09, returns when an owner is named in this row" | `scripts/agent-table.py` | validates that the row is well formed; a row that gains an owner while staying `dormant` alarms nothing | **none** |
| AT-05 Class axis | as AT-04 | `scripts/agent-table.py` | as above | **none** |
| AT-11 System map | as AT-04 | `scripts/agent-table.py` | as above | **none** |
| AT-13 Method and target pipeline | as AT-04, and the row's agent cell is `none` | `scripts/agent-table.py` | as above | **none** |
| AT-17 Superdrug fixture lane | "no owner, and the rows wait on his paid-order fixture, returns when an owner is named and the fixture is recorded" | `scripts/agent-table.py` | as above; nothing reads `programmes/superdrug/00-brief/TEST-ACCOUNTS.md` for a fixture record | **none** |
| AT-21 Shopify candidate lane | "no owner ... and the lane is held open until the organisation-role contradiction is measured, returns when an owner is named" | `scripts/agent-table.py` | as above | **none** |
| AT-22 Chat memory keeper | "no owner ... and the memory repository it reads is not reachable from this estate, returns when an owner is named" | `scripts/agent-table.py` | as above | **none** |
| AT-23 Small tasks pool | "no owner since its pool agent was deleted on 2026-12-09, returns when a small task is assigned to it" | `scripts/agent-table.py` | as above; a task assigned elsewhere alarms nothing here | **none** |
| AT-12 Superdrug target lock | "no owner, and the target stops at his paid-order fixture and the attribution decision, returns when an owner is named and the fixture is recorded in `programmes/superdrug/00-brief/TEST-ACCOUNTS.md`" | `scripts/agent-table.py` | as above; the fixture file exists and nothing reads it as a condition | **none** |
| AT-08 From finding to paid | "returns when a submission reaches a verdict the economics pages do not price" | `scripts/measure.py` | computes the estate's numbers from the tree; it does not compare verdicts against the economics pages | **none** |
| AT-10 Chain runner | "returns when a queue row passes its own claim and has no report" | `scripts/ahead.py` | computes AHEAD and refuses a `ready` queue row killed by an exclusion; it does not look for a claim that passed with no report | **none** |
| AT-15 Okx lane | "the target is closed on its own clause OK-EX-23 and no further row opens, returns when the programme reopens an asset" | `scripts/zt_scope.py` | builds and validates `programmes/<slug>/scope.json`, and refuses an asset the scope does not cover. It does not watch a programme page for a reopened asset | **none** |
| AT-19 Superdrug evidence pack | the row carries no `parked` cell: its brings-back is `wake: every 60 min, every 360 min, one-shot 2026-12-09T08:50`, and its note says "the lane stays parked until his paid-order fixture" | none named | nothing reads the fixture | **none**, and the row is the one dormant lane whose park is recorded only in prose beside a wake |

## What this file does and does not do

**Does.** It gives every one of the 18 a written reason, and it records which of them something actually watches. The
reason is the same for all of them - a park with no clock, because nobody is expected to work it - and the
difference that matters is the last column.

**Does not.** It sets no bar and changes no row's state: reactivating a parked lane is a decision about who works it,
and `dormant` is the table's own marker for "no bar". It adds no gate. It does not touch `scripts/state-now-check.py`,
`scripts/state-now-gate.py` or `scripts/agent-table.py`.

**The gap it names.** Thirteen lanes would stay parked with nobody noticing if the thing they wait on happened, and
four more wait on a file whose appearance no script tests. The one-line shape of a fix is a glob per parked row,
tested by the table it already lives in: a `dormant` row whose return condition names a path that now exists is a row
that has come back. That is a change to a gate, so it is main's ruling and not this file's, and the row that most
needs it is AT-19, which names no checker at all.

**The count, stated the way it has to be quoted upward.** 32 lanes: 14 measured against a bar, 0 over, 18 with no bar
and a reason now written down, of which 1 is watched, 4 wait on an artifact nothing globs for, and 13 have no
detector at all.
