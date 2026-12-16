# The three projects

He means three things when he says التلت مشاريع, and they are not the external programmes: Perlego and Hubstaff sit beside them, not among them. Fixed from his voice note `80307026` and re-asserted at `82245827` and `82247068`; recorded in todo `todo-01M9C5NQ4TRWK6B1WXTBGKECRN`, which is where the definition lived until this file existed. A definition that lives only in a todo is invisible to a fresh session, which is how a session can read the tree and conclude there are two.

Every row carries what the project is, where its state is actually read from, and the one next step. The state column is a path or a command and never a typed figure: a figure here would be stale the next time a lane lands.

## The three projects

| Project | What it is | Where its state is read | The one next step |
| --- | --- | --- | --- |
| **bug bounty** | The work that produces findings against the programmes in `programmes/`, and the reports they turn into. Ten attempts in December, no money yet, and nothing filed: Mattermost is closed as a programme by his decision on 2026-12-09 (`O-27`), so MM2 to MM6 are not a queue waiting on him, and the work runs on the two external programmes he chose. | `_shared/NEXT.md` for the queue, `FINISH-LINES.md` for what is open, `programmes/<slug>/attempts/` for what was tried | `_shared/PLAN.md` Part two: the target the day is running on. Nothing waits on a permission: a published programme is the permission to test inside its scope (rule 83), and what stops with him is filing, not work. |
| **harness** | The machinery that runs the work: the chain, the gates, the loop, the state each landing records. | `python3 scripts/gate-loop.py --repo .` for the gate list, `_shared/GATE-STATE.md` for the last run, `_shared/HARNESS-STATE.md` for the chain | keep the loop green and every gate in it proven by a seeded case (`python3 scripts/zt_selftest.py --repo .`) |
| **knowledge** | The library the work learns from: one row per published way to attack a stack, wired into the method so a lane meets it rather than rediscovers it. | `python3 scripts/knowledge-wiring.py --gate` for the wiring, `_shared/MEASURE.md` for the counts, `_knowledge/classes/PRIMITIVES.md` for the rows | the rows that are captured but not yet wired into `_knowledge/METHOD.md` |

## What this file is not

It is not a status report and it does not carry figures. It is the definition, so that every session names the three the same way, and the row's state column sends a reader to the file that is true today.
