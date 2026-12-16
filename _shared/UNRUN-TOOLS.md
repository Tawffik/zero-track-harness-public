# Unrun tools, with the predicate written down

A tool can be unrun and accounted for, or unrun and unaccounted, and those are different rows. A count that
mixes them answers a question nobody asked. The producer of every number below is `scripts/harness-map.py`,
and it prints the lists beside the counts so a number and its list cannot disagree.

| row | number | predicate - what makes a script count here | how to read it |
| --- | --- | --- | --- |
| unrun and accounted for | **18** | no gate, no workflow and no import reaches it, **and** the tree says why: a document tells a person to run it (13), it is unused with a stated reason (3), or it is waiting on an input (2) | `python3 scripts/harness-map.py --repo .` prints "tools waiting on an input: 2; tools unused with a stated reason: 3; tools a person runs by hand: 13" |
| unrun and unaccounted | **0** | nothing invokes it, no document tells a person to run it, and no stated reason exists | the same command prints "tools with nothing running them and nobody told to: 0", and reports a DEFECT naming the scripts when it is not zero |
| total unrun | **18** | the sum of the two rows above | 18 = 13 + 3 + 2, and the rows are disjoint by construction |

## Why this file exists

A count of 27 unrun tools was quoted from a lane report tonight. It used a different predicate - tools named
by no gate, no harness link and no workflow - which counts the accounted-for scripts as well, and it named no
file. The row above is what the tree produces; the 27 was never a measurement of the same thing and is
withdrawn rather than reconciled by arithmetic.

A row of this table is only allowed in a report with its predicate. "27 tools nothing runs" is not a number
this estate can produce, and "18 unrun, of which 0 unaccounted" is.

Written 2026-12-10T00:31 EET against `Tawffik/bounty-targets` at `2b57858`, from a live
`python3 scripts/harness-map.py --repo .` reading 69 gates and 113 scripts.
