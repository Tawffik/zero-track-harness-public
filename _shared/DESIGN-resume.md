# Durable resume for the estate: what exists, what we picked, and why

Written 2026-12-09 22:55 EET, before the build, because the pick had to be argued rather than assumed. The problem it answers: every plan the estate made stopped when the lanes stopped, and nothing in the estate said what the next step was.

Two constraints on any candidate, from the owner's instruction:

1. It must be readable by a lane with no history and no access to the conversation.
2. It must not depend on a service we do not already hold an account for. Where a candidate needs one, the account gets named and the candidate stops there.

## The four approaches that actually exist

| # | approach | how it keeps state | what a fresh reader needs | needs a service we hold? | source |
| --- | --- | --- | --- | --- | --- |
| 1 | Temporal durable execution | every step is written to an Event History; a worker that dies is replaced and replays the history to rebuild state, including local variables, then continues | a Temporal cluster, a worker, and the workflow code | No. Temporal Cloud is a paid account; self-hosting is a server we do not run | https://docs.temporal.io/durable-execution |
| 2 | LangGraph persistence | checkpointers write a thread's graph state per step, keyed by thread id; stores hold cross-thread facts; supports resume, time travel and TTL | the LangGraph runtime and a checkpointer backend (SQLite, Postgres) | No. Needs a database and the graph runtime; our lanes are separate agents, not one graph | https://docs.langchain.com/oss/python/langgraph/persistence |
| 3 | Aider repository map | a generated map of the whole repo, ranked by how much each symbol matters, cut to a token budget, sent with every request | nothing but the file; it is generated from the tree | Yes, nothing external: it is generated locally from the repo | https://aider.chat/docs/repomap.html |
| 4 | AGENTS.md | a predictable, in-repo file at a known path, nested per subtree, that a coding agent reads before working; 60k+ projects use it | the convention and the file | Yes, nothing external: it is a file in the repo | https://agents.md/ |

What each one contributes, separated from the packaging:

- 1 gives the durable idea: state is a replay of an append-only log, so it survives the death of whatever wrote it.
- 2 gives the versioning idea: a checkpoint is addressable, so "resumed from state X" can be checked rather than assumed, and a read that is too old can be made to expire.
- 3 gives the readability idea: the index is generated, ranked and bounded, so a reader with no history can orient in a fixed budget.
- 4 gives the discovery idea: the file lives at a path every lane already looks at, inside the repo, not in a sandbox.

## The pick

A generated resume file, composed from those four ideas and from no service:

- Append-only logs are the state: `state/ledger.jsonl` for what each automation run changed, `state/reopens.jsonl` for every time a stopped project was picked up and with what evidence.
- `resume.py generate` replays the feed and the logs into `RESUME.md`: one row per project with where it stopped, the next step by name and what is blocking it. Ranked by how long it has been stopped, capped at 200 lines, and the cap is stated in the file when it bites.
- Every generation carries a sha256-derived id. `resume.py check --lane X` refuses a lane with no read of the current id inside 24 hours, and `ack` writes the receipt. A read of yesterday's file does not count, because the file changed.
- The file sits at the repo root and a one-line pointer goes into `AGENTS.md`, so a lane with no history finds it at the path it already reads.

Why this and not 1 or 2: both are better products for the problem they solve, and both need a runtime we do not hold. A Temporal cluster would be a new service and a paid account, and it would only resume work that runs inside Temporal, while our lanes are separate agents in separate sandboxes. LangGraph would put the estate's state inside one graph runtime that none of the lanes are written against. Neither would be readable by a lane that has no history, which is the first constraint.

Why not a Notion page or a Google Doc: it needs an account, it lives outside the repo, and the last time the estate kept its state outside the repo the state went with the sandbox.

## What the pick costs

- The generator is only as good as its feed. Today the feed is four files produced from the GitHub connection plus one hand-written record for yt-prod, and a project with no record of its next step gets a class rule labelled as a class rule, not a fact.
- A read receipt proves a lane opened the file, not that it acted on it. The reopen log is what proves action.
- Committing `RESUME.md` on a schedule is the part that needs a push, which this lane does not have.

## Proof, run tonight

`python3 resume.py generate` exit 0, 59 projects with a cadence, 31 stopped. `resume.py check --lane content-pipeline` refused with exit 1 before reading, exit 0 after `ack`, and refused again with exit 1 after the file was regenerated, because the generation id had changed. yt-prod's row was picked up from the file alone, its named step was executed (the six scheduled ids checked against the channel), five live videos were confirmed, and the row advanced to the next step with the evidence attached to it.
