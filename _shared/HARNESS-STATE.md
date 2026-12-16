# HARNESS-STATE

Written by `scripts/harness-run.py`, run `20261210T034301Z` at 2026-12-10T03:43:01Z on `44e59fdbe`. Never hand-edited: the next run
rewrites it. This is where the chain stopped, not a claim about any target.

**Verdict: FAIL.** 9 of 10 attempted link(s) passed, stopped at `knowledge` (exited 1).

**Held back, not attempted:** `fetch`. This verdict covers the attempted links only: the held link(s) would contact third-party hosts, and which targets are in scope is the owner's to name, not a registry row's.

| # | link | verdict | exit | seconds | what it produced | log |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `fetch` | not-run | - | 0.0 | contacts third-party hosts and this run named no --scope, so it was not attempted | - |
| 2 | `data` | PASS | 0 | 1.43 | produced 56 artifact(s): programmes/ably/LANE-BRIEF.md, programmes/aiven/EXHAUSTION.md, programmes/aiven/FLOW-PAIRS.md, programmes/aiven/LANE-BRIEF.md | `_shared/harness-evidence/20261210T034301Z-data.log` |
| 3 | `cve` | PASS | 0 | 1.43 | produced 1 artifact(s): _shared/CVE-LEDGER.md | `_shared/harness-evidence/20261210T034301Z-cve.log` |
| 4 | `join` | PASS | 0 | 0.05 | produced 1 artifact(s): submissions/_QUEUE-TRIAGE.md | `_shared/harness-evidence/20261210T034301Z-join.log` |
| 5 | `queue` | PASS | 0 | 0.58 | produced 1 artifact(s): _shared/harness-verdicts/queue.json | `_shared/harness-evidence/20261210T034301Z-queue.log` |
| 6 | `structure` | PASS | 0 | 0.12 | produced 1 artifact(s): _shared/TARGET-STRUCTURE.md | `_shared/harness-evidence/20261210T034301Z-structure.log` |
| 7 | `hunt` | PASS | 0 | 1.33 | produced 1 artifact(s): _shared/harness-verdicts/hunt.json | `_shared/harness-evidence/20261210T034301Z-hunt.log` |
| 8 | `report` | PASS | 0 | 0.06 | produced 1 artifact(s): _shared/harness-verdicts/report.json | `_shared/harness-evidence/20261210T034301Z-report.log` |
| 9 | `dupe` | PASS | 2 | 0.06 | exited 2, which the link declares: carry no report path to check | `_shared/harness-evidence/20261210T034301Z-dupe.log` |
| 10 | `scope` | PASS | 0 | 0.19 | produced 36 artifact(s): programmes/ably/scope.json, programmes/aiven/scope.json, programmes/ankr/scope.json, programmes/aswatson/scope.json | `_shared/harness-evidence/20261210T034301Z-scope.log` |
| 11 | `knowledge` | FAIL | 1 | 0.49 | exited 1 | `_shared/harness-evidence/20261210T034301Z-knowledge.log` |

## What each link is for

- `fetch` - pulls new subdomains and endpoints from the sources the scope allows, so every later link reads something that was measured today rather than remembered
- `data` - compiles the ledger, the lane brief and the flow pairs from what the fetch brought, so every other link reads one place
- `cve` - keeps the CVE and KEV picture the classes depend on, from the public advisory database, with no key and no account
- `join` - turns what the fetch pulled into queue rows a lane can act on
- `queue` - refuses a queue row that cannot pass its own claim, so a lane does not spend a request on something the estate already answered
- `structure` - the target's own structure in the repo before anything is hunted on it: the scope, the endpoints, the JavaScript and its maps, the flows and the services he named on 7 December
- `hunt` - the gate that decides whether a claim is admissible at all: an attempt needs a map row and a primitive, and its derived files have to be what the generator produces
- `report` - asks every candidate folder for a proof that replays without us: a control run, a test run one variable apart, and a connection to the declared asset
- `dupe` - stops re-work before it starts, against the record and the submissions history
- `scope` - a validated scope per programme, so a host in a ledger or a proof is a host the programme authorised
- `knowledge` - the library is only worth what the hunt reads out of it: this link runs the return edge, which writes an attempt's verdict into the class row it came from, and refuses a tree whose rows or whose pointers no longer hold
