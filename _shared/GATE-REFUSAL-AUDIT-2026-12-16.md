# Does each gate ever say no?

Written 2026-12-16 by the reports lane, at the head of `bounty-targets` that carries this file. The question is one
line, and it is the question four instruments failed tonight: **has this gate ever refused anything?** A gate that
has only ever said yes is not known to be a gate - it is a script that exits 0.

This is not a repeat of `GATE-AUDIT-2026-12-15.md` (which gate is red, and on what) or of
`GATE-PROVENANCE-2026-12-15.md` (where a PASS row's expected value came from). It asks only for the refusal.

## The method, so it can be re-run

    python3 scripts/zt_selftest.py --repo . --json     # 87 planted cases, per gate: did it refuse?
    python3 scripts/gate-loop.py --repo . --print      # the 86 gates the loop carries, and the provenance column
    python3 scripts/gate-modes.py --repo .             # which flag makes each gate able to refuse

A gate counts as **shown to refuse** on either of two pieces of evidence, and on nothing else:

1. **a planted case that turned it red** - `zt_selftest.py` seeds a defect, the gate exits non-zero, the case
   records `refused: true`; or the gate's own `--prove` runs in the loop's argv, so the same test runs on every push;
2. **a recorded real red** - a dated line in the estate's own audits naming the gate refusing on a real subject.

A gate with neither is **not known to refuse**, whatever its code says it would do.

## The counts at this head

| class | gates | note |
| --- | --- | --- |
| the loop carries | **86** | 24 more are suspended in `_shared/GATE-SUSPENDED.txt` and are not run |
| a `zt_selftest` case was seeded and the gate refused | **41** | the strongest form: a planted defect, a non-zero exit, recorded per gate |
| the gate is its own case table (`OWN_CASES`) | **11** | its argv is the table, and it exits 1 when a case stops holding |
| no `zt_selftest` case, but the loop runs its own `--prove` | **23** | proven on every push, by the gate's own table |
| a case exists but **cannot be measured today** | **2** | `gate-modes`, `secret-scan`: the clean run is red, so a seeded run cannot be told from it |
| **no seeded case the loop runs** | **9** | `start-here`, `resume`, `state-now-stamp`, `state-facts`, `heard-stamp`, `findings-memory`, `recon-gate`, `r8-idle-programme`, `assign-loop` |
| of those, a recorded real red exists | **5** | `state-now-stamp` (lost its stamp, 2026-12-14), `heard-stamp` (85.4 h against a 2 h bar), `r8-idle-programme` (zoho dormant with four live rows; perlego live with no lane), `assign-loop` (two rows assigned to an agent that is not a row), `start-here` (red while the index was stale) |
| **cannot be shown to have refused anything** | **4** | `resume`, `state-facts`, `findings-memory`, `recon-gate` - and the estate already names these four: `_shared/FINISH-AUDIT-2026-12-15.md` line 288 lists them as NOT-PROVEN |

`zt_selftest.py` itself exits 1 tonight: **87 cases planted, 72 refused, 15 not**. Fourteen of the fifteen have a red
control run - the gate was already refusing before the seed, so the case measures nothing. That is the estate's own
"identical response is not a negative until a control proves the request was processed" rule, one level up: a seeded
case whose control is red is an unmeasured case, not a failed one. The fifteen are `rulings-rows`, `knowledge-anchors`,
`knowledge-anchors-prose`, `claim-knowledge-counts`, `gate-modes`, `gate-capture`, `secret-scan`, `attempt-gate`,
`map-ids`, `agent-table` (four cases), `agent-alarms` and `knowledge-serve-json`.

## The one that matters most: `state-facts`

`state-facts` runs `python3 scripts/gen_state.py --repo . --check`. Its subject is `_shared/STATE.md` - the page every
lane reads first to learn what the estate is doing. It has **eleven** `return 1` paths in `gen_state.py` and not one
planted case has ever made it take any of them. It has never been recorded red on a real subject either.

That combination is the most expensive green in the loop. The estate has already lost a day to exactly this subject:
on 2026-12-14 `STATE-NOW.md` stopped carrying state and kept rendering, and the gate that would have caught it
(`state-now-stamp`) only caught it once the page lost a stamp, not a section. `state-facts` is the gate whose green
says "the state page matches its inputs", and nothing in the estate has ever seen it say no. One planted case - an
input file changed under a generated section, expecting exit 1 and the section named - would settle it.

`resume` is the other one: `gen_resume.py --check`, two failure paths, no case, no red. It matters less because a
stale RESUME.md is a page nobody files from.

## The instrument that reports this is itself unreadable from a clone

`gate-loop.py --print` is the column that answers this question per gate. It reads `_shared/GATE-STATE.json`, which
is not in the repository, and on a fresh clone it prints every one of the 86 gates as:

    never-run  since -  blocking  [UNPROVEN: no seeded case for this check]

with no line saying the state file is missing. So the honest reader of `--print` on a clone concludes that all 86
gates are unproven - including the 78 that are proven - and the column stops being read at all. That is the same
failure as a check that reads green over an empty set, in the other direction: it reports "unproven" over an empty
file. The fix is one line: when the state file is absent, say so and point at `zt_selftest.py --json`, which does
answer the question from a clone in twenty seconds. Not landed here: `gate-loop.py` is the loop's own entry point and
its owner should make the change, not a lane passing through.

## What a lane should do with this

- Do not read a green gate as evidence its subject is correct. Read `zt_selftest.py --json` for whether that gate has
  ever been made to refuse, and read the date on the case.
- When you write a gate, write the case that makes it say no in the same commit, and run the case against the gate
  with the fix reverted. If it passes there, it is not a case.
- Two gates cannot be shown to refuse at all, and both are `--check` modes of a generator. A generator's `--check` is
  the cheapest gate in the estate to prove and the least often proven.
