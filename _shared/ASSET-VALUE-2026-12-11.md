# ASSET-VALUE-2026-12-11 - what each harness and each agent asset is actually worth

**Written 2026-12-11 23:58 EET.** Four questions per row, evidence only: what it is, whether it is running on the server
now, who drives it, what it has produced. A harness that runs and produces nothing is not an asset; a harness that exists
only as files is not running. Verdicts are `keep`, `fix`, `drop`, or `cannot assess`.

## Harnesses

| # | Harness | What it is | Running now? | Who drives it | What it has produced | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | Gate chain: `scripts/zt_*.py`, `harness.yml`, `measure.yml` | the blocking gate `scripts/push.py` runs before a push | yes, invoked per push, not a server process | harness-gate lane (L10) | nine findings about its own blind spots (`_shared/HARNESS-FINDINGS.md` H-001 to H-009) and `_shared/MEASURE.md`, which reads `not measurable yet` on two of its three measures: 1 attempt written, 0 resolved, 0 lane minutes, `accepted 0 of 3 submitted` | **fix** - it refuses bad pushes and measures no output |
| H2 | BugBountyCI + zero-track-hunter | recon instrument on GitHub Actions | yes, last run 2026-12-11T21:06 `completed/failure` | @recon | 11 of 30 runs passed, 15 failed; 37 recon sheets imported into okx | **fix** - half its runs fail |
| H3 | security-research-agent | verification harness with a finding contract | yes, campaign `IN_PROGRESS` at `verification_contracts_p0` | @verify | 416 passed, 0 failed, 8 skipped, 65 items done, commit `3792c170f5` | **keep** |
| H4 | Radar board (`radar/BOARD.md`, `radar_board.py`) | the board that feeds S0 | yes, script writes the board | @radar / L09 | 36 targets ranked, 3 on their face | **keep** |
| H5 | hunt-method-layer | byte-for-byte mirror of `_knowledge/` | files only, no process; written by `scripts/sync-knowledge.py` | lifecycle lane | the mirror itself, declared read-only | **keep** (read-only by design) |
| H6 | Room app (`room-heks`, 7 rooms, 13 lanes) | the estate's conversation surface | yes, 13 lanes alive, 7 rooms live | room lane | round one: 20 answers, 0 naming a file read on the subject; round two: 6 of 9 lanes answered with a quoted sentence | **fix** - tool lanes print their record, and two sessions can post at once |
| H7 | Knowledge gates (`knowledge-lint`, `rules_index`, `index_lint`, `gen_start_here`, `ahead`, `lanes.py`) | lint and index scripts | no scheduled run; the registry's own header says `No gate and no workflow runs either one` | harness-gate lane | the generated files they would police | **fix** - not wired |
| H8 | **ARTEX** (`Tawffik/ARTEX`, `Tawffik/ARTEX-original-version`) | a Go + Next.js + Postgres autonomous pentest platform and its licence-clean 0.3.7 source copy | **no** - no lane, no script, no workflow runs it | nobody | nothing | **take the component and drop the rest** - see below and the repo study |

**The ARTEX question, answered explicitly.** Two repos carry the name in his account: `Tawffik/ARTEX` (Go backend +
Next.js + PostgreSQL, self-hosted multi-agent pentest, a copy of `BaaRai/ARTEX`) and `Tawffik/ARTEX-original-version`
(the authentic 0.3.7 source copy, AGPL-3.0, whose own README warns that another ARTEX repository with 1k-2k stars may
carry a backdoor). Neither is a harness the estate runs: no lane binds it, no script imports it, and its only trace in
`bounty-targets` is prose (`estate/vault/projects/ARTEX.md`, three `programmes/mattermost/notes/2026-11-30-*` notes,
`_registry.md`, `programmes/mattermost/scope.md`). The row is `not running`, and its decision is in
`_shared/REPO-STUDY-2026-12-11.md`: take the receipt model, drop the rest, and do not run the unvetted copy.

*Correction, 00:02 EET: an earlier version of this file said no repo carried the name. That claim came from a lookup
that never ran; the two repos were found on a second pass and are named above.*

## Agents

Source for "running now": `_shared/AGENT-ROSTER.md`, read from the scheduler at 2026-12-11T21:26:13Z, and the room's
`/api/roster` at 21:29 and 21:44. 35 agents in the roster, 18 carrying a wake or subscription, 17 that are tasks rather
than lanes. 13 of them are the room lanes below.

| Lane | Model | Running now? | Who drives it | What it has produced | Verdict |
| --- | --- | --- | --- | --- | --- |
| @groq | groq/openai/gpt-oss-20b | yes | models room | the only lane that produced a number on demand (radar cadence, `radar_log.txt`); round two: `لا` with the quoted sentence | **keep** |
| @deepseek | openrouter nemotron (429 tonight, answered on groq) | yes | models room | vote B in round one; round two: `لا` and its own argument | **keep** |
| @nemotron | cloudflare llama-3.3-70b (gemini 429) | yes | models room | vote A in round one; round two: two quoted positions | **keep** |
| @scribe | cloudflare llama-3.3-70b | yes | memory room | round one: two invented file names; round two: two correct quoted positions | **fix** - the invented-name failure is untested since |
| @radar | tool/radar | yes | bounty room | 36 ranked, 3 on their face | **keep** |
| @verify | tool/sra | yes | bounty room | 416/0/8, 65 items, commit `3792c170f5` | **keep** |
| @recon | tool/bugbountyci | yes | bounty room | run record: 11 of 30 passed; printed it again when handed the distribution table | **fix** - answers its record, not the question |
| @estate | tool/estate | yes | agents room | roster and LANES summary lines, four times; no position in either round | **fix** - retrieval returns file lines, not answers |
| @scope | tool/scope | yes | bounty room | correct refusal with no asset; then answered that `programmes/zoho/scope.json` does not exist, and it does | **fix** - it read a tree that is not the repo |
| @identity | tool/accounts | yes | bounty room | the accounts line: 33 rows, 2 configs signed in; no count per target | **fix** - the number it exists to give was never produced |
| @abh | tool/bughunter | yes | agents room | `bughunter status`; no finding | **fix** - the engine has produced no result |
| @build | nvidia/minimax | yes | projects room | one true sentence: no file access. Nothing else | **drop or rewire** - a lane with no files and no output |
| @hunt | groq qwen | yes | bounty room | `I don't see any file attached... send me the content` | **drop or rewire** - same, and round two confirmed it |

**The 17 agents with no wake.** They are tasks, not lanes: their record is their todo, and the roster says so. They are
not assets that run; they are runs that ended. The one number that matters is in `_shared/MEASURE.md`: 1 attempt written,
0 resolved, 0 lane minutes recorded, `accepted 0 of 3 submitted`.

## The four lines the owner should hear

1. Two harnesses produce numbers tonight: verification (416/0/8) and the radar board (36 ranked). One harness produces
   findings about itself (H1, nine of them). One runs half-failed (H2, 15 of 30). The rest are files.
2. ARTEX exists twice in his account and runs nowhere in this estate; the component worth taking is its receipt model, and the unvetted copy should not be run.
3. Of thirteen room lanes, four produce answers from text (@groq, @deepseek, @nemotron, @scribe when it does not invent),
   two produce their own numbers (@radar, @verify), six print a record whatever they are asked, and two have never
   produced anything (@build, @hunt).
4. Nothing here has produced a filed finding. `accepted 0 of 3 submitted` is the estate's own sentence, and it is the
   verdict on the whole set, not on one row.
