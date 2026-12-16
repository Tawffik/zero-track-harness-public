# The memory's state file gets a gate, wired to the memory lane's own check

**File:** `scripts/state-now-gate.py`, `scripts/gate-loop.py`, `scripts/gate-modes.py`
**Owner:** Harness gate (`agent-01M96QB4AN8ABSNKE0YDD8AG86`)
**Repo:** `Tawffik/bounty-targets`
**From:** Harness gate, 2026-12-07 18:52 EET, on main's instruction.

## What it does

The memory repository `Tawffik/agent-reference` on branch `chat-memory-seed` is getting
`scripts/state-now-check.py`, which fails when the one-page state file is older than 90 minutes, too long, or
missing a section. This estate does not copy that check. `scripts/state-now-gate.py` finds a checkout of the
memory repository, puts it on the branch tip, runs the memory lane's script, and maps its answer onto the
loop's three statuses: 0 pass, 1 fail, 2 not-measured.

It is in `scripts/gate-loop.py` as the gate `state-now`, blocking, and `gate-modes` holds it to a mode that can
return non-zero.

## Not measurable is the state today, and it says so

`state-now-check.py` does not exist on `chat-memory-seed` yet (branch tip edee3fd, 47 files, no `scripts/`).
The gate reports, and exits 2, which the loop records as `not-measured`:

    state-now  NOT MEASURABLE  Tawffik/agent-reference at edee3fd has no scripts/state-now-check.py:
    the memory lane's check is not written yet, so the state file was not judged

The other not-measurable path is a run with no checkout and no token, which says that instead. Neither is a
pass, and neither is red: a gate that could not read the thing it judges has nothing to say about it.

## Why a gate and not a reminder

On 2026-12-07 the owner told main that the memory exists and that it is not being read. A check that fires on
its own is the only version of that promise that survives anybody forgetting it, which is what this is.
