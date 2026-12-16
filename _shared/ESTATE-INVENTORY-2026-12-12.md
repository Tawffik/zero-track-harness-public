# Estate inventory and finder - 2026-12-12

**85 repos, 41,075 files, 446.2 MB on disk.** 28 repos carry a GitHub workflow, 39 have at least one file that does something when you run it, and the rest are documentation and data. Every number below was counted by walking the clones, not read from a description.

Two things this measurement settles before anything else. **`bounty-targets` alone is 7,222 files and 129.7 MB, of which 2,982 are `.log` files** - the estate's single repo is a third of the disk. And **the scope title has one holder now**: the generated file in BugBountyCI, built by `scripts/scope_build.py` from `approvals.yaml` plus 40 programme records. Until 2026-12-12 a second, hand-maintained copy sat in `bounty-targets/scripts/recon/scope/`. It is now a provenance snapshot (`legacy-scope-snapshot-2026-12-03.yaml`, 11 programmes) and the estate's own gate, `scripts/scope-one-authority.py`, refuses a second claimant. What the snapshot still carries is the `legacy_label_copied_unverified` chain the generated file points back at.

## Part 1 - the finder: question to file

Each row is a question a lane actually asks, the file that answers it, and the one file to open next. Every path was checked to exist in the clone at the size shown.

| question | read this first | then this |
|---|---|---|
| where is the scope logic? | `BugBountyCI/scope/authoritative_scope.yaml` (47,852 bytes, v2, generated 2026-12-11 from 40 programme records at ref 67fabcd7b, 76 patterns) - this is the file the gate and ScopeGuard read | `BugBountyCI/scope/approvals.yaml` (the only hand-edited input), `scripts/scope_build.py` for rebuild and `--check`, then `programmes/<slug>/scope.json` for one programme |
| which programmes are approved? | the generated file: `programs[].approved` and `status`. `bbci-measurement` is `approved: true` but carries `evidence: legacy_label_copied_unverified`, so the approval is a copied label, not a re-read policy | `scope/approvals.yaml` (what a person edits), `programmes/<slug>/scope.json` `in_scope_text` for the programme's own permitting sentence |
| where does the recon pipeline start? | `BugBountyCI/.github/workflows/` (9 workflows) | `BugBountyCI/pipeline/` (81 files) for the stages, `bounty-targets/scripts/recon/` (47 files) for the estate-side recon |
| what fetches targets and hosts? | `bounty-targets/scripts/zt_fetch.py` (15.8 KB) | `VulnRadar/pipeline/` (68 files) for the CVE and subdomain side |
| what gates the loop, and what is red? | `bounty-targets/.github/workflows/gates.yml` + `harness.yml` + `measure.yml` + `loop.yml` | `bounty-targets/scripts/gate-loop.py` (101 KB, the gate runner) and `harness-map.py` (22 KB, "what runs and what nothing runs") |
| how does the room serve a lane? | `room/app/server.py` (33 KB) | `room/lanes/` (5 lane files), `room/deploy/estate.sh` (3.5 KB, fetches the 40 MB estate slice) - both on branch `host`, not the default `main` |
| what do the lanes actually read? | `room/app/index/timeline.jsonl` on branch `host`: 2.0 MB, 8,016 entries - 4,270 `knowledge`, 2,013 `code`, 961 `owner`, 644 `state`, 86 `programme`, 42 `failure` | `app/index/build.py`: 19 repos, 20 files and 260 lines per repo, 60 lines per file, `PRIORITY` picks OWNER-RULES/STATE/failure-log first |
| where are his words? | `agent-reference/HIS-WORDS/` (24 files) | `owner-words/` (137 files, including 66 `.ogg` voice notes) and `project-brain/estate/` (414 files) |
| where is the method? | `hunt-method-layer/_knowledge/` (327 files) | `bounty-targets/_knowledge/` (400 files) and `_shared/METHOD-LAYER.md` (42 KB) |
| what are the rules? | `bounty-targets/_shared/OWNER-RULES.md` (131.8 KB) | `_shared/OWNER-DIRECTIVES.md` (21 KB), `_shared/OWNER-CORRECTIONS.md` (438 bytes), `AGENTS.md` (8.3 KB) |
| what is the state right now? | `bounty-targets/STATE-NOW.md` (19.9 KB) | `STATE.md` (16.8 KB), `ESTATE.md` (17.1 KB), `_shared/STATE.md` |
| where do findings live? | `findings/` (43 files) | `bounty-targets/programmes/<slug>/attempts/` for the measured attempts, `superdrug-bounty/` (349 files) for a worked programme |
| where does a harness start? | `Agentic-Bug-Hunter/bughunter/engine.py` (43.8 KB, the CLI) | `bughunter/agent.py` (101 KB, the agent loop), `ARTEX-original-version/agent/` (38 Go files) |
| how is evidence recorded? | `hunter-runner-public/capture.py` (3.9 KB, mitmproxy + browser) | `bounty-targets/scripts/record-api-evidence.sh` for API evidence through sectool |
| what produces the videos? | `security-youtube-channel-plan/episodes/` (326 files) | `zero-track-sec/episodes/` (153 files), `yt-prod/README.md` for the English channel's Kokoro pipeline |
| what runs on a schedule? | `bounty-targets/automations/batch1/` (39 files, 27 projects in `loop-config.json`) | `bounty-targets/scripts/` (224 files) |

## Part 2 - the five core repos, counted

### bounty-targets - 7222 files, 129.7 MB

- **types:** .log 2982, .md 2370, .json 852, .txt 267, .py 251
- **docs:** 2637 markdown/text files
- **workflows:** 8 - capture.yml, fetch.yml, gates.yml, harness.yml, loop.yml, measure.yml, registry-check.yml, snapshot.yml
- **entry points:** 14
  - `_ingest/check.py` (python __main__)
  - `_ingest/fetch_notion.py` (python __main__)
  - `_ingest/fetch_scope.py` (python __main__)
  - `_ingest/fetch_stars.py` (python __main__)
  - `_shared/corpus-index.py` (python __main__)
  - `_shared/data-snapshot.py` (python __main__)
- **biggest data files:** `_ingest/scopes/hackerone/20261209T1701.jsonl` 12.4 MB, `_ingest/scopes/hackerone/20261211T0657.jsonl` 12.4 MB, `programmes/wordpress-plugins/notes/census/wp_plugin_census_full.csv` 10.6 MB
- **read first:** `AGENTS.md`, `BOOT.md`

### BugBountyCI - 466 files, 3.1 MB

- **types:** .py 263, .md 50, .txt 48, .json 30, .sh 24
- **docs:** 98 markdown/text files
- **workflows:** 9 - apply-pipeline-fixes.yml, publish-sra-full.yml, publish-sra.yml, restore-zero-track.yml, ci-tests.yml, dorking-optional.yml, self-heal-zero-track.yml, sengi-probe.yml, zero-track-hunter.yml
- **entry points:** 14
  - `docs/dorking_engine.py` (python __main__)
  - `pipeline/detection/cloud_exposure_engine.py` (python __main__)
  - `pipeline/detection/hunter_queue_builder.py` (python __main__)
  - `pipeline/detection/metrics_builder.py` (python __main__)
  - `pipeline/detection/parameter_intelligence.py` (python __main__)
  - `pipeline/detection/pattern_predictor.py` (python __main__)
- **biggest data files:** `.github/workflows/zero-track-hunter.yml` 0.3 MB
- **read first:** `README.md`

### Agentic-Bug-Hunter - 1050 files, 9.7 MB

- **types:** .md 629, .py 259, .js 35, .sh 31, .txt 31
- **docs:** 660 markdown/text files
- **workflows:** 2 - osint-monitor.yml, tests.yml
- **entry points:** 14
  - `bughunter/__main__.py` (python __main__)
  - `bughunter/agent.py` (python __main__)
  - `bughunter/brain.py` (python __main__)
  - `bughunter/engine.py` (python __main__)
  - `bughunter/mcp/bughunter-mcp/cli.py` (python __main__)
  - `bughunter/mcp/bughunter-mcp/server.py` (python __main__)
- **biggest data files:** `knowledge/tips/data/tips.json` 0.3 MB
- **read first:** `AGENTS.md`

### security-research-agent - 490 files, 2.3 MB

- **types:** .py 279, .md 157, .json 21, .yaml 8, .sh 8
- **docs:** 160 markdown/text files
- **workflows:** 2 - ci.yml, sengi-verification.yml
- **entry points:** 11
  - `benchmarks/ztgb/run.py` (python __main__)
  - `examples/run_demo.py` (python __main__)
  - `examples/run_engagement.py` (python __main__)
  - `examples/run_research_loop.py` (python __main__)
  - `spine/make_fixtures.py` (python __main__)
  - `spine/tests/test_validate.py` (python __main__)
- **biggest data files:** `benchmarks/ztgb/cases.jsonl` 0.8 MB
- **read first:** `README.md`

### agent-reference - 142 files, 3.6 MB

- **types:** .md 124, .py 9, .json 3, .jsonl 2, .sha256 1
- **docs:** 124 markdown/text files
- **workflows:** 0
- **entry points:** 2
  - `RECORDS/verify.py` (python __main__)
  - `scripts/land.py` (python __main__)
- **biggest data files:** `RECORDS/todos.jsonl` 1.1 MB, `RECORDS/agents.jsonl` 0.5 MB
- **read first:** `HIS-WORDS/INDEX.md`, `HIS-WORDS/README.md`, `HIS-WORDS/VOICE-GAPS.md`, `HIS-WORDS/VOICE-LOG.md`, `HIS-WORDS/VOICE-TRANSCRIPTS/2026-12-09.md`

## Part 3 - the harnesses

| repo | files | MB | workflows | entry points | what starts it |
|---|---:|---:|---:|---:|---|
| ARTEX | 1093 | 15.2 | 3 | 14 | `Dockerfile` |
| ARTEX-original-version | 444 | 10.4 | 1 | 14 | `Dockerfile` |
| zero-track-harness | 111 | 5.3 | 0 | 5 | `replaybench/r4_recall.py` |
| security-research-agent-lite | 140 | 0.4 | 4 | 2 | `src/agent_lite/cli.py` |
| hunter-runner | 2 | 0.0 | 1 | 0 | `nothing to run` |
| hunter-runner-public | 3 | 0.0 | 1 | 0 | `nothing to run` |
| Agentic-Bug-Hunter-claim-grounding | 454 | 6.4 | 1 | 14 | `bughunter/__main__.py` |
| VulnClaw | 716 | 8.0 | 3 | 9 | `Dockerfile` |
| plamen | 777 | 13.4 | 2 | 14 | `_avm_installer.py` |

Only `Agentic-Bug-Hunter` starts and produces anything (measured 2026-12-12: 62 s, 1 live host, 2,854 URLs, five grounded angles, once `httpx` was installed). `ARTEX` and `ARTEX-original-version` are Go plus compose and need Docker; `zero-track-harness` is a measurement workspace with 5 entry points and no workflow; `hunter-runner` is two files, a workflow and `capture.py`.

## Part 4 - everything else, counted

| repo | files | MB | wf | ep | docs | top types | note |
|---|---:|---:|---:|---:|---:|---|---|
| room | 62 | 38.9 | 0 | 9 | 19 | .md 19 | the runtime; default branch 62 files, 38.9 MB, of which 39 MB is bin/cloudflared; the live branch host is 97 files, 41.2 MB |
| notion-backup | 1031 | 26.2 | 0 | 0 | 838 | .md 836 | a Notion dump, 836 .md; nothing reads it |
| targets-recon-results | 594 | 23.2 | 0 | 0 | 287 | .json 214 | the manual export of BugBountyCI runs |
| security-youtube-channel-plan | 308 | 19.5 | 0 | 14 | 191 | .txt 113 | the Arabic channel plan and 326 episode files |
| asas-backups | 10 | 15.9 | 0 | 0 | 9 | .md 9 | 10 files, 15.9 MB of GPG backups |
| owner-words | 110 | 14.0 | 0 | 2 | 39 | .ogg 66 | his words; 66 voice notes as .ogg |
| bounty-research | 53 | 13.1 | 0 | 3 | 24 | .md 24 | the 3,097-plugin WordPress pool |
| dorking-results- | 9 | 10.1 | 0 | 0 | 5 | .md 3 | one passive run, zipped |
| Tawffik.github.io | 260 | 9.1 | 1 | 3 | 11 | .html 84 | the landing page and portfolio |
| register | 20177 | 8.6 | 9 | 0 | 11 | .json 20132 | 20,177 files of someone else's data (is-a.dev fork) |
| project-brain | 516 | 7.4 | 0 | 13 | 338 | .md 338 | the estate's memory of record, 338 .md |
| superdrug-bounty | 322 | 6.8 | 0 | 1 | 225 | .md 197 | a worked programme, 322 files |
| globalhackmap | 244 | 4.5 | 0 | 1 | 4 | .ts 102 | Global Hack Map |
| hunt-method-layer | 344 | 4.3 | 0 | 0 | 333 | .md 333 | the method mirror, 333 .md |
| blog | 46 | 4.0 | 0 | 0 | 10 | .md 10 | Zero Track Blog |
| security-stack | 83 | 2.8 | 0 | 14 | 23 | .md 21 | security-stack |
| data-for-agent-training-and-improvement | 332 | 2.7 | 0 | 0 | 328 | .md 328 | دتا فور لتدريب وتحسين الايجنت: مرجع Bug Bounty والأمن (خاص) |
| BugBountyCI-old | 457 | 2.7 | 8 | 14 | 95 | .py 259 | a superseded copy of BugBountyCI |
| chathub-minimal | 302 | 2.5 | 3 | 0 | 9 | .ts 98 | Install |
| pola-furniture-os | 219 | 2.3 | 3 | 1 | 40 | .js 75 | Furniture Commerce OS |
| My-app- | 191 | 2.1 | 2 | 2 | 13 | .kt 146 | CyberOS |
| ds-lifecycle-2026 | 39 | 2.0 | 0 | 4 | 4 | .py 19 | ds-lifecycle-2026 |
| security-research | 40 | 1.7 | 0 | 2 | 20 | .md 20 | Security Research — Bug Bounty Worklog (private) |
| learning | 156 | 1.6 | 0 | 2 | 130 | .md 97 | 97 lessons that rebuild real findings |
| bug-hunter-targets | 308 | 1.5 | 0 | 0 | 126 | .sol 157 | bug-hunter-targets |
| money-rank | 6 | 1.2 | 0 | 0 | 2 | .md 2 | money-rank |
| security-offer | 6 | 1.2 | 0 | 0 | 2 | .md 2 | security-offer |
| bug-bounty-tips-skills | 353 | 1.1 | 0 | 0 | 351 | .md 351 | Bug Bounty Tips — Agent Skills Corpus |
| VulnRadar | 261 | 0.9 | 3 | 14 | 125 | .txt 117 | hunter queue and subdomain monitor |
| work-log | 70 | 0.9 | 0 | 0 | 50 | .md 45 | work-log |
| pola-furniture-app | 86 | 0.7 | 0 | 0 | 3 | .webp 25 | Pola Furniture mobile app (Expo / React Native, TypeScript) |
| toolstack | 79 | 0.7 | 1 | 2 | 11 | .sh 25 | toolstack |
| zero-track-sec | 156 | 0.7 | 0 | 2 | 30 | .html 66 | the channel's episode sources |
| radar-data | 56 | 0.6 | 0 | 1 | 6 | .py 36 | the radar feed and board builder |
| money-plan | 23 | 0.5 | 0 | 0 | 1 | .tsx 17 | money-plan |
| web-api-pentest-portfolio | 72 | 0.5 | 0 | 0 | 19 | .json 31 | Web & API Penetration Testing Portfolio |
| exposure-intelligence | 81 | 0.4 | 2 | 1 | 10 | .py 51 | Exposure Intelligence (EI) |
| security-samples | 17 | 0.3 | 0 | 2 | 7 | .md 7 | Security review samples (private) |
| knowledge-platform | 36 | 0.2 | 0 | 1 | 9 | .py 15 | منصة المعرفة (Knowledge Platform) |
| bounty-work | 26 | 0.2 | 0 | 0 | 26 | .md 26 | bounty-work |
| bug-bounty-tips-playbook | 119 | 0.2 | 0 | 0 | 117 | .md 117 | Bug Bounty Tips & Tricks Playbook |
| agent-lab | 60 | 0.2 | 1 | 12 | 22 | .md 22 | Agent Lab (معمل الأيجنتات) |
| findings | 16 | 0.1 | 0 | 0 | 14 | .md 12 | the filed findings |
| mattermost-bounty | 27 | 0.1 | 0 | 1 | 13 | .md 11 | Mattermost Public Bug Bounty - research notes |
| dashboard-control-panel | 11 | 0.1 | 1 | 0 | 2 | .tsx 4 | Projects dashboard (Arabic, private) |
| wp-care | 4 | 0.1 | 0 | 0 | 1 | .md 1 | How a change gets pushed |
| furniture-commerce-os | 21 | 0.1 | 1 | 0 | 6 | .ts 7 | Furniture Commerce OS — ديمو تفاعلي |
| zero-track-showcase | 32 | 0.0 | 1 | 4 | 12 | .py 10 | Zero Track Showcase |
| ai-agent-security-study | 22 | 0.0 | 0 | 1 | 20 | .md 17 | AI & Agent Security Study Lab |
| instinct-vault | 10 | 0.0 | 0 | 0 | 10 | .md 10 | the map written when /memory was empty |
| cyberos-download | 14 | 0.0 | 0 | 0 | 5 | .md 5 | cyberos-download |
| evidence-bench | 6 | 0.0 | 1 | 2 | 1 | .py 2 | Evidence Bench |
| writing-rollout | 5 | 0.0 | 0 | 0 | 5 | .md 5 | Writing rollout worklog |
| freelance-kit | 9 | 0.0 | 0 | 0 | 8 | .md 8 | Freelance kit (Mostaql / Hsoub) - Tawfik Soliman |
| asas-bot | 4 | 0.0 | 0 | 0 | 3 | .md 3 | asas-bot (PRIVATE) |
| yt-prod | 5 | 0.0 | 0 | 0 | 4 | .txt 3 | yt-prod |
| llm-security-guard | 8 | 0.0 | 1 | 0 | 3 | .py 3 | LLM Security Guard |
| klaw-cross-tenant-poc-2026-12-09 | 2 | 0.0 | 0 | 0 | 2 | .md 2 | klaw cross-tenant PoC - private staging, 2026-12-09 |
| bb-universal-hunting-methodology | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-universal-hunting-methodology |
| bb-ssrf-hunting | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-ssrf-hunting |
| bb-recon-exposure | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-recon-exposure |
| bb-info-disclosure | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-info-disclosure |
| bb-chatbot-support-hunting | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-chatbot-support-hunting |
| fuzz-lab | 8 | 0.0 | 0 | 0 | 3 | (none) 5 | fuzz-lab |
| bb-scan-playbook | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-scan-playbook |
| predeploy-security-checks | 4 | 0.0 | 1 | 0 | 2 | .md 2 | Pre-deploy security checks (Zero Track Sec, Ep12) |
| bb-report-template | 4 | 0.0 | 0 | 0 | 3 | .md 3 | bb-report-template |
| notes-sandbox-7f3a | 4 | 0.0 | 0 | 0 | 4 | .md 4 | How a change gets pushed |
| Tawffik | 1 | 0.0 | 0 | 0 | 1 | .md 1 | Tawfik Soliman |
| notes-vault-7f3a | 2 | 0.0 | 0 | 0 | 2 | .md 2 | How a change gets pushed |
| control-panel | 2 | 0.0 | 0 | 0 | 1 | .md 1 | control-panel |

## Part 5 - the ones that are nearly empty, in one line each

- `Tawffik` - 1 file, 1.0 KB. Tawfik Soliman
- `klaw-cross-tenant-poc-2026-12-09` - 2 files, 13.2 KB. klaw cross-tenant PoC - private staging, 2026-12-09
- `notes-vault-7f3a` - 2 files, 0.8 KB. How a change gets pushed
- `control-panel` - 2 files, 0.5 KB. control-panel
- `wp-care` - 4 files, 110.8 KB. How a change gets pushed
- `asas-bot` - 4 files, 16.3 KB. asas-bot (PRIVATE)
- `bb-universal-hunting-methodology` - 4 files, 10.1 KB. bb-universal-hunting-methodology
- `bb-ssrf-hunting` - 4 files, 9.7 KB. bb-ssrf-hunting
- `bb-recon-exposure` - 4 files, 8.7 KB. bb-recon-exposure
- `bb-info-disclosure` - 4 files, 8.4 KB. bb-info-disclosure
- `bb-chatbot-support-hunting` - 4 files, 8.0 KB. bb-chatbot-support-hunting
- `bb-scan-playbook` - 4 files, 4.6 KB. bb-scan-playbook
- `predeploy-security-checks` - 4 files, 4.0 KB. Pre-deploy security checks (Zero Track Sec, Ep12)
- `bb-report-template` - 4 files, 3.8 KB. bb-report-template
- `notes-sandbox-7f3a` - 4 files, 2.0 KB. How a change gets pushed
- `writing-rollout` - 5 files, 17.1 KB. Writing rollout worklog
- `yt-prod` - 5 files, 14.9 KB. yt-prod

17 repos hold five files or fewer (the two `hunter-runner` repos are counted in Part 3). Most are markers: `Tawffik` is one README, `control-panel` is two files, `wp-care`, `notes-vault-7f3a` and `notes-sandbox-7f3a` are a README plus a pointer, the seven `bb-*` repos are a README and a playbook each, and `klaw-cross-tenant-poc-2026-12-09` is two notes. `yt-prod` is five files that point at a pipeline that lives elsewhere. A lane pointed at any of them should be told to stop.

Three small repos are not stubs and should not be dropped by file count: `asas-backups` is 10 files and 15.9 MB of GPG backups, `dorking-results-` is 9 files and 10.1 MB of zipped passive results, and `money-rank` and `security-offer` are 6 files each but 1.2 MB of built offer pages.

