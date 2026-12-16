# ELSEWHERE - the seventeen repositories that hold memory, and which of them this entry point names

**A register, not a start.** `AGENTS.md` is the entry point and the one read order is `_shared/START-HERE.md`; this page is one of the files they point at.

**What it is.** On 2026-12-12 at 22:33:02 he named the repositories that hold memory files and said «اربط كل دا بل الرومز والمودلز كويس» - link all of this to the rooms and the models well (message `01M9KCYA35K84QKE26B9CEM0SZ`, in `_shared/HEARD.md`). This page is the other half of `_shared/OWNER-MEMORY-LIST.md`: that file says whether each path he named exists; this one says, for each repository, what it holds, the first path to open in it, and whether a cold agent reading this entry point would ever hear of it.

**The finding, stated once.** The prose of `_shared/START-HERE.md` - the part a lane reads, lines 1 to 166, before the generated index - names two repositories outside this one: `Tawffik/owner-words` and `Tawffik/data-for-agent-training-and-improvement`. It names none of the seventeen below. The only other mentions of a repository in that file are inside index rows, where a purpose line happens to carry the name. So a lane that starts at `AGENTS.md` and reads the read order in full learns that his words are in `owner-words` and that the study library exists, and learns nothing about where the chat memory, the harness workspace, the live Superdrug programme, the learning half, the estate map or the agent-rules sets are kept.
**And the vault above all of this is empty.** `/memory` - the place a cold Instinct reads before any repository - holds one 73-byte README and nothing else, and it is mounted read-only to every lane: `touch /memory/x` is refused. A lane that lands there is not looking at a broken vault, it is looking at a vault nothing has filled. The indexers write it from conversations and no lane can, so until something fills it the first hop in the chain is `Tawffik/instinct-vault/README.md`, which opens by sending a lane to `AGENTS.md` rather than giving a read order of its own.

| Repository | What he says it holds | First path to open | Named by this entry point today |
| --- | --- | --- | --- |
| `Tawffik/hunt-method-layer` | the one-way mirror of the knowledge library and the owner-record set, written from `bounty-targets` by `scripts/sync-knowledge.py` | `_shared/OWNER-RULES.md` | **no** |
| `Tawffik/agent-reference` | the chat memory: `chat-memory/INDEX.md` is the recovery brief **to 9 December**, with the standing rules, his words theme by theme, and the projects. The current brief is `_shared/DAILY/<today>.md` in this repository, regenerated daily | `chat-memory/INDEX.md` | **no** |
| `Tawffik/BugBountyCI` | the recon pipeline's own state and engineering ledger | `.agent/PROJECT_STATE.md` | **no** |
| `Tawffik/Agentic-Bug-Hunter` | the hunting toolkit's agent entry, its web3 start page and its memory state | `AGENTS.md` | **no** |
| `Tawffik/Agentic-Bug-Hunter-claim-grounding` | the same toolkit on the claim-grounding branch, with a compounding-memory note | `AGENTS.md` | **no** |
| `Tawffik/zero-track-harness` | the harness measurement workspace: per-lane state and the nord-security target rule | `lanes/*/STATE.md` | **no** |
| `Tawffik/superdrug-bounty` | the live Superdrug programme: its state and three ledgers (token, negative, savers-negative) | `STATE.md` | **no** |
| `Tawffik/security-research-agent` | the research agent's control plane state: `.agent/STATE.json`, current task, implementation report | `.agent/STATE.json` | **no** |
| `Tawffik/learning` | the learning half of the record: `STATE.md` and the register verification | `STATE.md` | **no** |
| `Tawffik/agent-lab` | the lab's skill rules and the state-check tool | `skills/repo-handoff/rules.json` | **no** |
| `Tawffik/bounty-research` | the census rules | `census/RULES.md` | **no** |
| `Tawffik/work-log` | the ledger tooling and its lint | `no path was named - he said the ledger tooling and its lint` | **no** |
| `Tawffik/project-brain` | the estate's project map: `projects/knowledge-platform.md` | `projects/knowledge-platform.md` | **no** |
| `Tawffik/knowledge-platform` | the knowledge platform's engineering ledger | `ENGINEERING_LEDGER.md` | **no** |
| `Tawffik/plamen` | an agent-rules set: `CLAUDE.md`, `codex-adapter/AGENTS.md`, `rules/orchestrator-rules.md` | `CLAUDE.md` | **no** |
| `Tawffik/globalhackmap` | its `AGENTS.md` | `AGENTS.md` | **no** |
| `Tawffik/register` | `AGENTS.md` and the domain records under `domains/` | `AGENTS.md` | **no** |

**Seventeen repositories hold the files he listed, and the entry point's prose names none of them.** The two it does name are `owner-words`, as where his words and the chat archive are, and `data-for-agent-training-and-improvement`, as the study library whose state `_knowledge/STUDY-LIBRARY.md` carries. Neither is one of the seventeen: his words and the study library are not the memory files he listed on 12 December, and the repository that holds the chat memory, `agent-reference`, is named nowhere in the read order.

## What a lane does with this page

A lane that needs a fact about the work reads this repository. A lane that needs his words, the chat memory, the harness state, the live programme, the learning half, the estate map or an agent-rules set has to leave, and until this page existed the only way to know that was to be told in a chat. The order is: `AGENTS.md`, `_shared/START-HERE.md`, then the row above for the repository that owns the fact, then that repository's own entry file.

## What this page does not claim

- It does not claim the paths under each repository exist today. `_shared/OWNER-MEMORY-LIST.md` carries that verdict per path, and it found two dead in `agent-reference` (`chat-memory/STATE-NOW.md`, `chat-memory/ESTATE-INDEX.md`) and one moved in this repository.
- It does not read the repositories it lists. Each line is his own list, translated, plus the repository descriptions from the account where one exists. A lane that needs more opens the first path and reads it.
- It is not the mirror rule. `hunt-method-layer` is written from here one way by `scripts/sync-knowledge.py` and is never the recovery source (`_knowledge/CONTRACT.md`, section 5).

## The one thing that would make this page unnecessary

The paragraph in `_shared/START-HERE.md` that names `owner-words` and the study library could carry this table instead of two examples. It is generated from `scripts/gen_start_here.py`, so the change belongs in that template, and this page is then the long form of it.
