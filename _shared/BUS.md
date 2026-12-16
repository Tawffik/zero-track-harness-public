# BUS - what one lane hands another, and whether a person is still carrying it

**His instruction, 2026-12-13.** Every cross-lane handoff went through him, and that is the defect: the
system has to talk to itself, so a lane's output reaches the lane that needs it without a message. This
page is the table. `machine` means the consumer's own code opens the producer's path - the scan in
`scripts/lane-bus.py --check` proves it, so an edge cannot be claimed that only exists because a person
typed something. `human` means it is still carried by hand, and the row says in one line why.

**11 edge(s): 8 machine, 3 human, 2 created on 2026-12-13.** The scan sees 50 edge(s) in the code
today; 3 lane(s) are named at one end of a row.

| id | from | writes | to | reads | mode | why it is not machine |
| --- | --- | --- | --- | --- | --- | --- |
| E01 | L09 radar (the entry gate) | `radar/TARGET-GATE.json` | L02 bounty-plan-and-depth (the chooser) | `scripts/target-replace.py` | **machine** | - |
| E02 | L09 radar (the entry gate) | `_shared/bus/gate.verdict.json` | L02 bounty-plan-and-depth | `scripts/lane-bus.py` | **machine** | - |
| E03 | scripts/timeline-append.py | `_shared/TIMELINE.md` | scripts/timeline-path.py | `scripts/timeline-path.py` | **machine** | - |
| E04 | scripts/registry-counts.py | `_shared/LANE-REGISTRY.md` | scripts/agents.py | `scripts/agents.py` | **machine** | - |
| E05 | scripts/programme-record.py | `submissions/LEDGER.md` | scripts/ledger-count.py | `scripts/ledger-count.py` | **machine** | - |
| E06 | scripts/gate-loop.py | `_shared/GATE-STATE.json` | scripts/push.py | `scripts/push.py` | **machine** | - |
| E07 | scripts/report-rule.py | `_shared/LANE-BRIEF.md` | scripts/read-paths.py | `scripts/read-paths.py` | **machine** | - |
| E08 | scripts/assign-loop.py | `_shared/AGENT-TASKS.md` | scripts/agent-table.py | `scripts/agent-table.py` | **machine** | - |
| H01 | scripts/lane-clock.py | `_shared/LANE-MINUTES.md` | the harness measure (MEASURES.md, zero-track-harness) | - | **human** | the measure is a page in the other repository and no script there or here opens this file, so the number reaches it when a person reads it and types it |
| H02 | scripts/state-source-gate.py | `_shared/ACCOUNTS.md` | any lane that would file | - | **human** | the account side is his, not ours (his ruling 122470020), and no file in this tree can hold what a platform answered |
| H03 | scripts/target-structure.py | `_shared/TARGET-STRUCTURE.md` | L06 chain-s6 | - | **human** | no script opens it: the structure reaches a hunt when a person pastes it into the lane, which is the handoff this table exists to remove |

**The wire.** A producer publishes `_shared/bus/<topic>.json`: `{seq, topic, from, at, payload}`. A
consumer reads it and writes `_shared/bus/consumed/<topic>.<lane>.json` naming the sequence it read and
the decision it took, so the cycle is two files and a read rather than a claim. `--cycle` runs one.

**What this page is not.** It is not a diagram of what should happen. A row is here because the code was
read, and `--check` fails when the code and the row disagree in either direction.
