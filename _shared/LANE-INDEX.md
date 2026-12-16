# Lane index

Point a lane here first. Every question below has one file that answers it, and one file to open
next. Paths are relative to the repo named, all verified to exist at the size shown on 2026-12-12.

Read order for a lane that has never seen this estate: `bounty-targets/_shared/OWNER-RULES.md`
(rules, 131.8 KB) then `bounty-targets/STATE-NOW.md` (state, 19.9 KB) then the row below that
matches its question.

## Questions

| question | read this first | then this |
|---|---|---|
| where is the scope logic? | `BugBountyCI/scope/authoritative_scope.yaml` (47,852 bytes, v2, generated 2026-12-11 from 40 programme records at ref `67fabcd7b`, 76 patterns) - the file the gate and ScopeGuard read | `BugBountyCI/scope/approvals.yaml` (the only hand-edited input), `scripts/scope_build.py` (`--check` fails on a pattern no record names), then `programmes/<slug>/scope.json` |
| which programmes are approved? | the generated file: `programs[].approved` and `status`. Nine are `live: true, approved: true` (bbci-measurement, coinbase, paypal, slack, github, dropbox, classdojo, perlego, swisscom). **Zoho is not one of them** - it has a record and a published policy but no entry in `approvals.yaml`, so the build emits 0 enabled patterns and the gate denies books.zoho.com. Shopify hosts are denied since 2026-12-12 too: `bbci-measurement` no longer enables `*.shopify.com`, because `shopify-h1` is not_approved and an umbrella does not approve what its own row refuses | `scope/approvals.yaml` (the only hand-edited part), then `programmes/<slug>/scope.json` `in_scope_text` |
| is programme X in scope? | `programmes/<slug>/scope.json` `in_scope` and `out_of_scope` (41 of the 52 programme dirs have one) | the generated file's `excluded` and `disabled_by_ruling`; `excluded` always beats `in_scope` |
| where does the recon pipeline start? | `BugBountyCI/.github/workflows/` (9 workflows) | `BugBountyCI/pipeline/` (81 files) for the stages, `bounty-targets/scripts/recon/` (47 files) for estate-side recon |
| what fetches targets and hosts? | `bounty-targets/scripts/zt_fetch.py` (15,804 bytes) | `VulnRadar/pipeline/` (68 files) for the CVE and subdomain side |
| what gates the loop, and what is red? | `bounty-targets/.github/workflows/gates.yml`, `harness.yml`, `measure.yml`, `loop.yml` | `bounty-targets/scripts/gate-loop.py` (101,339 bytes, the runner), `harness-map.py` (22,494 bytes, what runs and what nothing runs) |
| what runs on a schedule? | `bounty-targets/automations/batch1/loop-config.json` (27 project entries) | `bounty-targets/scripts/` (224 files) |
| how does the room serve a lane? | `room/app/server.py` (33,322 bytes) - on branch `host` | `room/lanes/` (`hunt.md`, `build.md`, `scribe.md`, `deepseek.md`, `nemotron.md`), `room/deploy/estate.sh` |
| what does a lane actually read? | `room/app/index/timeline.jsonl` on branch `host` (2.0 MB, 8,016 entries) | `room/app/index/build.py`: 19 repos, 20 files and 260 lines per repo, 60 lines per file |
| where are his words? | `agent-reference/HIS-WORDS/` (24 files) | `owner-words/` (137 files, 66 of them `.ogg` voice notes), `project-brain/estate/` (414 files) |
| where is the method? | `hunt-method-layer/_knowledge/` (327 files) | `bounty-targets/_knowledge/` (400 files), `_shared/METHOD-LAYER.md` (41,946 bytes) |
| what are the rules? | `bounty-targets/_shared/OWNER-RULES.md` (131,838 bytes) | `_shared/OWNER-DIRECTIVES.md` (20,985 bytes), `_shared/OWNER-CORRECTIONS.md` (438 bytes), `AGENTS.md` (8,278 bytes) |
| what is the state right now? | `bounty-targets/STATE-NOW.md` (19,902 bytes) | `STATE.md` (16,847 bytes), `ESTATE.md` (17,102 bytes), `_shared/STATE.md` |
| where do findings live? | `findings/` (43 files) | `bounty-targets/programmes/<slug>/attempts/` for measured attempts, `superdrug-bounty/` (322 files) for a worked programme |
| where does a harness start? | `Agentic-Bug-Hunter/bughunter/engine.py` (43,788 bytes, the CLI) | `bughunter/agent.py` (101,293 bytes, the agent loop), `ARTEX-original-version/agent/` (38 Go files) |
| how is evidence recorded? | `hunter-runner-public/capture.py` (3,910 bytes) | `bounty-targets/scripts/record-api-evidence.sh` for API evidence through sectool |
| what produces the videos? | `security-youtube-channel-plan/episodes/` (326 files) | `zero-track-sec/episodes/` (153 files), `yt-prod/README.md` for the English channel's Kokoro pipeline |
| what did I already try on programme X? | `bounty-targets/programmes/<slug>/attempts/` (14 of 52 programmes have one) | `bounty-targets/programmes/<slug>/notes/` (14 of 52) |

## The repos worth knowing, one line each

| repo | files | MB | what it is |
|---|---:|---:|---|
| bounty-targets | 7,222 | 129.7 | the estate itself: rules, state, programmes, recon scripts, 8 workflows. 2,982 of its files are `.log` |
| BugBountyCI | 466 | 3.1 | the CI pipeline: 9 workflows, 81 pipeline files, 263 Python files |
| Agentic-Bug-Hunter | 1,050 | 9.7 | the only harness that runs here; `bughunter/engine.py` is the CLI |
| security-research-agent | 490 | 2.3 | the research loop and ScopeGuard; `benchmarks/ztgb/cases.jsonl` is the test set |
| agent-reference | 142 | 3.6 | his words, the voice log, the records |
| ARTEX / ARTEX-original-version | 1,093 / 444 | 15.2 / 10.4 | Go harness plus compose; needs Docker, so it does not run here |
| zero-track-harness | 111 | 5.3 | the replay bench, 5 entry points, no workflow |
| room | 62 (main) / 97 (`host`) | 38.9 | the lane runtime; 39 MB of the main branch is `bin/cloudflared` |
| project-brain | 516 | 7.4 | the estate's memory of record, 338 markdown files |
| hunt-method-layer | 344 | 4.3 | the method mirror, 333 markdown files |
| superdrug-bounty | 322 | 6.8 | one programme worked end to end |
| security-youtube-channel-plan | 308 | 19.5 | the Arabic channel; 326 episode files |
| owner-words | 110 | 14.0 | 66 voice notes as `.ogg` |
| learning | 156 | 1.6 | 97 lessons that rebuild real findings |
| register | 20,177 | 8.6 | someone else's data (is-a.dev fork); nothing here reads it |

The other 70 repos are documentation, data or stubs. Full counts for all 85 are in
`_shared/ESTATE-INVENTORY-2026-12-12.md`.

## Traps, in the order a lane hits them

1. **The scope title has one holder.** `BugBountyCI/scope/authoritative_scope.yaml` (47,852 bytes) is generated by `scripts/scope_build.py` from `approvals.yaml` plus 40 programme records, and `zero-track-hunter.yml` reads it from its own checkout. The old hand-maintained copy that sat at `bounty-targets/scripts/recon/scope/` was renamed to `legacy-scope-snapshot-2026-12-03.yaml` on 2026-12-12 and is provenance only; `scripts/scope-one-authority.py` fails the estate if a second claimant appears. Read the generated one.
2. **Nothing in the scope file is a verified authorisation.** Its own header says the label was copied, not re-checked against live policy pages, and `bbci-measurement` carries `evidence: legacy_label_copied_unverified`. Six programmes carry `approved_by: owner, relayed in chat 2026-12-03` and nothing else.
3. **The room's runtime is on branch `host`, not `main`.** `app/index/timeline.jsonl`, `deploy/estate.sh` and `app/lanes/` exist only there. A default clone of `room` has none of them.
4. **`bounty-targets` is a third of the estate and mostly log.** 2,982 `.log` files. Grep it with a path filter or you read logs for a minute.
5. **Most repos do nothing.** 28 carry a workflow, 39 have a file that runs. 17 repos are five files or fewer.
6. **Docker is absent**, so `ARTEX`, `ARTEX-original-version` and `VulnClaw` cannot start. `Agentic-Bug-Hunter` needs `httpx` on `PATH`; with it, it produced 1 live host, 2,854 URLs and 5 grounded angles in 62 s.
7. **52 programme dirs, 41 `scope.json`, 14 `attempts/`.** A lane told to "check the programme folder" will find a folder for most programmes and a measured attempt for a quarter of them.
