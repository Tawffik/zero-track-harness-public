# Memory register, 2026-12-10 00:05 EET

One row per repository, every cell read from the repository itself tonight rather than from the census it came with. Presence and the last-commit date both come from GitHub's per-path latest-commit endpoint on `main` (and `master`, and `chat-memory-seed` where it is named), so a row with a date is a row where the file was actually read back.

**The census, checked.** The account holds **80** repositories at 00:02, not 77. **31** carry something memory-shaped (8 of those carry notes but no state), **48** carry nothing at all, and **1** is empty. His 19 with memory and 38 without cannot both hold either: 19+38 is 57, and the tree has 80. Four repositories are newer than the census: `findings` and `owner-words` (2026-12-09), `klaw-cross-tenant-poc-2026-12-09` and `dashboard-control-panel`.

**Verdicts.** *current* - memory exists, was touched on or after 2026-12-06, and names a next step. *stale* - memory exists, last touched before 2026-12-06. *absent* - no file that records state or a next step. *empty* - no content at all.

## A. The 31 repositories that carry something memory-shaped

| Repository | Files verified present | Last commit touching them | Verdict | Note |
| --- | --- | --- | --- | --- |
| `owner-words` | 1: `README.md` | 2026-12-09 | absent | `README.md` 2026-12-09 only. Day files of his own sentences; a README is all it needs. |
| `findings` | 1: `README.md` | 2026-12-09 | absent | `README.md` 2026-12-09 only. One directory per finding, and no index of them. |
| `bounty-targets` | 46: `AGENTS.md`, `BOOT.md`, `COMMITMENTS-2026-12-07-08.md`, `ESTATE-REGISTER.md` and 42 more | 2026-12-09 | current | 12 root files and 34 under `_shared/`, `_knowledge/`, `programmes/`, `submissions/`, `_ingest/`. The only repo whose memory names a next step in more than one place (`STATE-NOW.md`, `_shared/NEXT.md`). |
| `learning` | 3: `LANES.md`, `PLAN.md`, `STATE.md` | 2026-12-09 | current | `STATE.md` carries a "What is next" section set 2026-12-09 23:40 EET: commit `lessons/D01.md` to `D10.md`, then send day 1. `LANES.md` and `PLAN.md` beside it. |
| `hunt-method-layer` | 5: `OWNER-CONTEXT.md`, `WORKING-STANDARD.md`, `_knowledge/CONTRACT.md`, `_shared/OWNER-RULES.ADDITIONS.md` and 1 more | 2026-12-09 | current | Five files mirror `bounty-targets` (`_shared/OWNER-RULES.md`, `WORKING-STANDARD.md`, `OWNER-CONTEXT.md`, `_knowledge/CONTRACT.md`, `_shared/OWNER-RULES.ADDITIONS.md`), all touched 2026-12-09. Current, but a second copy: `OWNER-CONTEXT.md` names no next step of its own. |
| `fuzz-lab` | 1: `DECISIONS.md` | 2026-12-07 | absent | `DECISIONS.md` 2026-12-07. Decisions, no state and no next step. |
| `bounty-work` | 1: `COURSE.md` | 2026-12-07 | absent | `COURSE.md` 2026-12-07 with `SCHEDULE.md` and `DASHBOARD.md`. It holds live target folders (`aswatson/`, `aiven/`) and no state file: the clearest case in the estate for a `STATE.md`. |
| `superdrug-bounty` | 2: `05-lanes/token-ledger.md`, `STATE.md` | 2026-12-06 | current | `STATE.md` 28,357 B names what is running and the exact next step; `05-lanes/token-ledger.md` is the negative ledger. Authoritative for that target, and the copy in `bounty-targets/programmes/superdrug/` should point here, not the other way. |
| `bounty-research` | 1: `census/RULES.md` | 2026-12-06 | stale | `census/RULES.md` 2026-12-06. Rules for the census, not a record of where the work stands. |
| `toolstack` | 1: `REATTACH.md` | 2026-12-05 | stale | `REATTACH.md` 2026-12-05. Same shape as `security-stack`. |
| `security-stack` | 1: `REATTACH.md` | 2026-12-05 | stale | `REATTACH.md` 2026-12-05. A re-entry note, not a state file. |
| `radar-data` | 1: `queue_intake.md` | 2026-12-05 | stale | `queue_intake.md` 2026-12-05. Data feed, no state. |
| `zero-track-harness` | 2: `BOARD.md`, `lanes/radar/STATE.md` | 2026-12-04 | stale | `BOARD.md` and `lanes/radar/STATE.md`, both 2026-12-04. Five days stale; `lanes/notes` and `lanes/playbooks` carry no state at all. |
| `work-log` | 2: `PROJECT-RADAR-LANE.md`, `README.md` | 2026-12-03 | stale | `README.md` 2026-12-02 and `PROJECT-RADAR-LANE.md` 2026-12-03. The daily status files stop at 2 December. |
| `agent-reference` | 2 on `main`: `chat-memory/INDEX.md`, `chat-memory/README.md`; 4 more on `chat-memory-seed` | 2026-12-09 on `chat-memory-seed`, 2026-12-03 on `main` | current | `chat-memory/STATE-NOW.md` and `BOOT.md` are **not on main**: they live on branch `chat-memory-seed`, last committed 2026-12-09 17:54. Main carries only `chat-memory/INDEX.md` (2026-12-03) and `README.md` (2026-12-02). |
| `project-brain` | 2: `ROOM.md`, `decisions.md` | 2026-12-03 | stale | `ROOM.md` and `decisions.md` 2026-12-03. `ROOM.md` says the issue thread, not the folder, is the source of truth. |
| `writing-rollout` | 1: `decisions.md` | 2026-12-01 | stale | `decisions.md` 2026-12-01, with `evaluation.md` and `verification.md` beside it. A worklog, no state file. |
| `security-research` | 1: `README.md` | 2026-11-29 | absent | `README.md` 2026-11-29 only. Private worklog with `rounds/` and `bundles/` and no state file. |
| `exposure-intelligence` | 1: `README.md` | 2026-11-29 | absent | `README.md` 2026-11-29 only. A running system with `reports/autonomous` and no state file. |
| `agent-lab` | 1: `AGENTS-SECURITY.md` | 2026-11-29 | stale | `AGENTS-SECURITY.md` 2026-11-29. Ten days stale. |
| `control-panel` | 1: `README.md` | 2026-11-29 | absent | `README.md` 2026-11-29 only. Its description promises `state.json`; the tree holds no state file. |
| `knowledge-platform` | 1: `ENGINEERING_LEDGER.md` | 2026-11-26 | stale | `ENGINEERING_LEDGER.md` 2026-11-26, frozen since. |
| `pola-furniture-app` | 1: `AGENTS.md` | 2026-11-26 | stale | `AGENTS.md` 2026-11-26. Not on his list. Product code, and the file is agent instructions for the app, not estate state. |
| `Agentic-Bug-Hunter` | 3: `AGENTS.md`, `CLAUDE.md`, `docs/CAPABILITY-GAPS.md` | 2026-11-23 | stale | `AGENTS.md` and `CLAUDE.md` (2026-10-23) are the toolkit's own instructions, and `docs/CAPABILITY-GAPS.md` (2026-11-23). Not estate memory. |
| `BugBountyCI` | 3: `.agent/PROJECT_STATE.md`, `ENGINEERING_LEDGER.md`, `docs/ENGINEERING_LEDGER.md` | 2026-11-08 | stale | `ENGINEERING_LEDGER.md` (redirect, 2026-10-09), `docs/ENGINEERING_LEDGER.md` (2026-11-08, 155,562 B), `.agent/PROJECT_STATE.md` (2026-10-21). The real ledger is `docs/`. |
| `BugBountyCI-old` | 3: `.agent/PROJECT_STATE.md`, `ENGINEERING_LEDGER.md`, `docs/ENGINEERING_LEDGER.md` | 2026-11-08 | stale | The same three files, byte-identical to `BugBountyCI` (hashes in the stop-point note). A copy, so a deletion candidate, not a memory task. |
| `globalhackmap` | 1: `AGENTS.md` | 2026-11-02 | stale | `AGENTS.md` 2026-11-02 is Next.js's generated "this is NOT the Next.js you know" block, re-added by `next dev`. Not memory. |
| `Agentic-Bug-Hunter-claim-grounding` | 1: `AGENTS.md` | 2026-10-23 | stale | `AGENTS.md` only, 2026-10-23, and byte-identical to `Agentic-Bug-Hunter`'s set. A copy. |
| `register` | 1: `AGENTS.md` | 2026-10-17 | stale | `AGENTS.md` 2026-10-17 is upstream is-a.dev's policy for AI agents inside someone else's fork. Not memory. |
| `security-research-agent` | 1: `.agent/STATE.json` | 2026-10-06 | stale | `.agent/STATE.json` 2026-10-06, with `CURRENT_TASK.md` and `IMPLEMENTATION_REPORT.md` beside it. Describes a cycle that ended in October. |
| `plamen` | 1: `CLAUDE.md` | 2026-07-14 | absent | `CLAUDE.md` 2026-07-14 is an install-managed block: "managed by plamen install, do not edit". Not memory. |

## B. The 49 repositories with no memory

| Repository | What its memory file should be, and whether to keep it |
| --- | --- |
| `ARTEX` | Vendored upstream (AI pentesting system, actively maintained elsewhere). No memory; keep as a pinned tool, and pin the commit in `toolstack`. |
| `My-app-` | Product code (CyberOS Android). No memory; README only. |
| `Tawffik` | Profile README. Nothing to add. |
| `Tawffik.github.io` | Site code. Nothing to add. |
| `VulnClaw` | Vendored upstream (Chinese AI pentest chain). No memory; keep or drop with `ARTEX`, same decision. |
| `VulnRadar` | Own tool, daily CVE feed. Needs nothing beyond a README; it writes `radar-data`, which is where its state belongs. |
| `ai-agent-security-study` | Curriculum. No memory. |
| `asas-backups` | Encrypted backups, data only. No memory; keep. |
| `asas-bot` | Worker source. Nothing to add. |
| `bb-chatbot-support-hunting` | Skill package. No state of its own; its version belongs in the package README. |
| `bb-info-disclosure` | Skill package. Same. |
| `bb-recon-exposure` | Skill package. Same. |
| `bb-report-template` | Skill package. Same. |
| `bb-scan-playbook` | Skill package. Same. |
| `bb-ssrf-hunting` | Skill package. Same. |
| `bb-universal-hunting-methodology` | Skill package, and the one that names the canonical loop. Same: no state file. |
| `blog` | Site code. Nothing to add. |
| `bug-bounty-tips-playbook` | Notion export, data only. No memory. |
| `bug-bounty-tips-skills` | 333 exported skills, data only. No memory. |
| `bug-hunter-targets` | Archive of authorized recon and evidence. No memory; keep as evidence. |
| `chathub-minimal` | Vendored experiment, TypeScript, no description. Delete candidate. |
| `cyberos-download` | Worker source. Nothing to add. |
| `dashboard-control-panel` | No README at all (404 on `README.md`), and it sits beside `control-panel`. Merge or delete; two panels is one too many. |
| `data-for-agent-training-and-improvement` | Study notes, data only. No memory. |
| `dorking-results-` | Results dump. No memory; archive when the run it belongs to is closed. |
| `ds-lifecycle-2026` | Zero commits: GitHub serves its "Quick setup" page and the tree 404s on `main` and `master`. Empty, created 2026-12-08 with the description "Complete data science lifecycle in Python - coursework project". Delete it. |
| `evidence-bench` | One-off deliverable. No memory. |
| `freelance-kit` | Content kit. No memory. |
| `furniture-commerce-os` | Product demo code. No memory. |
| `klaw-cross-tenant-poc-2026-12-09` | Evidence bundle from 2026-12-09. Needs a README that names the report it supports; nothing more while the report is open. |
| `llm-security-guard` | One-off exercise. No memory. |
| `mattermost-bounty` | No memory, and no `PIPELINE.md` either. `bounty-targets/_knowledge/targets/mattermost/PIPELINE.md` carries that target now, so archive this one. |
| `money-plan` | Agent-built one-off. No memory; delete if nothing points at it. |
| `money-rank` | Agent-built one-off. No memory; delete if unused. |
| `notes-sandbox-7f3a` | Half of a two-copy test pair; one of the two holds only `marker.md`. Delete both, or keep one and say why in the README. |
| `notes-vault-7f3a` | The other half of the same pair. Same answer as its sibling. |
| `notion-backup` | Backup, data only. No memory. |
| `pola-furniture-os` | Product code. No memory; if it is live, the deploy state belongs in the app repo, not here. |
| `predeploy-security-checks` | Published action. No memory beyond its README. |
| `security-offer` | Agent-built one-off. No memory; delete if unused. |
| `security-research-agent-lite` | One-off vertical slice. No memory. |
| `security-samples` | Sample set. No memory. |
| `security-youtube-channel-plan` | Content plan. No memory. |
| `targets-recon-results` | Recon clean sheets. No memory; archive with the target it serves. |
| `web-api-pentest-portfolio` | Portfolio site. No memory. |
| `wp-care` | Landing page draft. No memory. |
| `yt-prod` | Agent-built one-off. No memory; delete if unused. |
| `zero-track-sec` | Episode build files. No memory. |
| `zero-track-showcase` | Portfolio showcase. No memory. |

## C. Totals

| Verdict | Repositories |
| --- | --- |
| current | 5 |
| stale | 18 |
| absent | 56 |
| empty | 1 |
| **total** | **80** |

## D. Three things the register corrects, and one it cannot settle

- `_shared/AGENT-TABLE.md` is on his list and is not in the tree: 404 on `main`. The file that exists is `_shared/AGENT-TASKS.md`.

- `agent-reference/chat-memory/` holds no `RESUME.md`, `LESSONS.md`, `STATUS.md` or `RECOVERY.md`, and its `STATE-NOW.md` and `BOOT.md` are not on `main` at all: they are on branch `chat-memory-seed`, committed 2026-12-09 17:54. A reader on the default branch sees the older, thinner `INDEX.md`.

- `pola-furniture-app` carries an `AGENTS.md` from 2026-11-26 that is not on the census at all.

- What the register cannot settle: whether a stale file is *wrong* or merely old. Each row says when it was last written; only its owner can say whether it still holds. That is the next job, and it is one file at a time.
