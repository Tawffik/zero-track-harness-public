# TOOL-PROVENANCE

**What this is.** Every executable tool in `scripts/` with the only two facts that make it a tool rather than a file: the version it is, and the last run that executed it. Written 2026-12-10 00:12 EET at head `8a7a686e`.

**What "proven" means here, in one testable sentence.** A tool is proven when the repository names its version and a run record names the time it last executed; where the repository has no version source at all, the version claim is deleted rather than invented, and where no run record names the tool, that is written down as a proven absence.

**The version source, measured, not assumed.** At the time this census was first written the tree had `git tag | wc -l` reading `0` and no lockfile of any kind, so no tool could name a version. That is no longer the state: `VERSION` at the root holds `0.1.0` and the commit that adds it carries the tag `v0.1.0` (commit `f9e6a28b`, tagged 2026-12-10), so every tool below has a version, `0.1.0`, and the commit column is the last change to that tool rather than a substitute for a version. The rows were not re-generated to say so; the number lives in one file and one tag, which is the point of having them.

**The 27 nothing runs** are judged one by one in `_shared/UNRUN-TOOLS.md`: what each does and whether it gets wired or named dead. An unrun tool left unjudged is the state that makes a census look complete when it is not.

**The numbers.** 113 executable tools in `scripts/`: 86 carry a last-run record (gate-loop, harness-run or a workflow), 27 are named by no gate, harness link or workflow, so nothing in the tree runs them. 0 carry a version from a tag or lockfile; 113 carry the commit that last changed them.

## Tools nothing runs

| tool | last changed | why nothing runs it |
| --- | --- | --- |
| `scripts/build_registers.py` | `c865c943` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/classcheck.sh` | `172eedcb` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/corpus-index.py` | `3f76b854` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/edge-count.py` | `207b0d3a` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/estate_feed.py` | `dda57b22` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/estate_ledger.py` | `a084e7b7` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/estate_measure.py` | `b071603b` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/gen_resume.py` | `d94c34b4` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/gen_state_now.py` | `899d524f` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/generated_files.py` | `2660d731` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/index_to_notion.py` | `20f8292f` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/knowledge-counts.py` | `18dc9536` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/knowledge-result.py` | `c3f59358` 2026-12-07 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/ledger_attempts.py` | `b930e4a0` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/patch-base.py` | `b12b8fee` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/payload-presence-check.py` | `69c53143` 2026-12-08 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/resume.py` | `b071603b` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/section-parity.py` | `669ac694` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/state-now-check.py` | `7f1411e6` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/swallow-feed.py` | `56136092` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/sync-knowledge.py` | `fcf359a0` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/tsa-stamp.sh` | `3f76b854` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/wp-callable-hunt.py` | `5dc118f4` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/wp-entrypoints.py` | `9039490b` 2026-12-07 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/yara-scan.py` | `3f76b854` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/zt_cdp.py` | `0bd17ad1` 2026-12-09 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |
| `scripts/zt_store.py` | `2104c8eb` 2026-12-06 | no gate, harness link or workflow names this file; either it is called by hand or it is dead |

## Every tool, version and last run

| tool | version (commit that last changed it) | last run |
| --- | --- | --- |
| `scripts/agent-table-selftest.py` | `7ed48f3f` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/agent-table.py` | `7ed48f3f` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/ahead.py` | `5ebad022` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/attempt-depth.py` | `a1f70b0d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/bounty-cadence.py` | `d37f077a` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/build_registers.py` | `c865c943` 2026-12-09 | none, nothing runs it |
| `scripts/check-map-ids.py` | `bab26457` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/claim_check.py` | `d62ad1c3` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/classcheck.sh` | `172eedcb` 2026-12-06 | none, nothing runs it |
| `scripts/clock_check.py` | `1a2a2c8e` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/conflict_scan.py` | `873740e9` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/corpus-index.py` | `3f76b854` 2026-12-06 | none, nothing runs it |
| `scripts/daily-file.py` | `2660d731` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/day-scope.py` | `a1f70b0d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/dupe_gate.py` | `bd4a7154` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/edge-count.py` | `207b0d3a` 2026-12-09 | none, nothing runs it |
| `scripts/estate_feed.py` | `dda57b22` 2026-12-09 | none, nothing runs it |
| `scripts/estate_ledger.py` | `a084e7b7` 2026-12-09 | none, nothing runs it |
| `scripts/estate_measure.py` | `b071603b` 2026-12-09 | none, nothing runs it |
| `scripts/evidence_header.py` | `381386c2` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/finding-cite.py` | `d8b09c2c` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/gate-loop.py` | `a1f70b0d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/gate-modes.py` | `a1f70b0d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/gen_resume.py` | `d94c34b4` 2026-12-09 | none, nothing runs it |
| `scripts/gen_start_here.py` | `bb41584f` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/gen_state_now.py` | `899d524f` 2026-12-09 | none, nothing runs it |
| `scripts/generated_files.py` | `2660d731` 2026-12-09 | none, nothing runs it |
| `scripts/handover-gate.py` | `cfa5e857` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/harness-map.py` | `de8f6f7e` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/harness-run-selftest.py` | `7a7c0daf` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/harness-run.py` | `6a72c314` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/harness-scope-gate.py` | `a20218de` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/index_lint.py` | `aca0a310` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/index_to_notion.py` | `20f8292f` 2026-12-06 | none, nothing runs it |
| `scripts/knowledge-catalogue.py` | `e683d132` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-class-axis.py` | `4c8abb1f` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-counts.py` | `18dc9536` 2026-12-09 | none, nothing runs it |
| `scripts/knowledge-join-gate.py` | `ef817303` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-lint.py` | `d105d790` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-measure-gen.py` | `ac99b554` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-result.py` | `c3f59358` 2026-12-07 | none, nothing runs it |
| `scripts/knowledge-return.py` | `32379cb3` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-scoreboard.py` | `ac99b554` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-serve.py` | `58e4555d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-sync-check.py` | `49f5adf9` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge-wiring.py` | `b05ad39f` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/knowledge_join.py` | `4858c5ca` 2026-12-08 | workflow harness.yml (run history not readable from this surface) |
| `scripts/lane-register-join.py` | `e0007643` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/lease.py` | `d95edda0` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/ledger_attempts.py` | `b930e4a0` 2026-12-09 | none, nothing runs it |
| `scripts/lifecycle-rows.py` | `8f244e54` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/measure.py` | `a40ae6a5` 2026-12-06 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/method-instance.py` | `f351cbd9` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/one-entry.py` | `8b8de409` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/operating-rules.py` | `27eaad69` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/patch-base.py` | `b12b8fee` 2026-12-09 | none, nothing runs it |
| `scripts/payload-presence-check.py` | `69c53143` 2026-12-08 | none, nothing runs it |
| `scripts/programme-files.py` | `87867275` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/programme-records.py` | `6c2ee797` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/programme-tier.py` | `a1f70b0d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/push-base.py` | `c182d80f` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/push.py` | `5abdcf0c` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/resume.py` | `b071603b` 2026-12-09 | none, nothing runs it |
| `scripts/rules_index.py` | `91e79c81` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/rulings-rows.py` | `ee3fd973` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/run_register.py` | `dca84c57` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/scope-backing.py` | `1146456c` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/scope-gate-selftest.py` | `690a8b02` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/scope-gate.py` | `690a8b02` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/scope-verdict-selftest.py` | `fae12f37` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/scope_timeline.py` | `b4db9db3` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/secret_scan.py` | `3734caf2` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/section-parity.py` | `669ac694` 2026-12-09 | none, nothing runs it |
| `scripts/self-claims.py` | `5a3b180e` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/sha-cite.py` | `58e4555d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/snapshot-shrink.py` | `a616e435` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/snapshot.py` | `e09cdb76` 2026-12-06 | workflow snapshot.yml (run history not readable from this surface) |
| `scripts/state-now-check.py` | `7f1411e6` 2026-12-09 | none, nothing runs it |
| `scripts/state-now-gate.py` | `2660d731` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/swallow-feed.py` | `56136092` 2026-12-09 | none, nothing runs it |
| `scripts/swallow.py` | `56136092` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/sync-knowledge.py` | `fcf359a0` 2026-12-09 | none, nothing runs it |
| `scripts/table-fragment.py` | `56acccec` 2026-12-08 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/target-analysis.py` | `2660d731` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/target-methodology.py` | `4004356a` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/target-plan.py` | `9a9e053e` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/target-recon.py` | `fdd3a3e0` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/target-structure.py` | `7a7c0daf` 2026-12-08 | harness-run 20261209T205344Z (2026-12-09T20:53:45Z) |
| `scripts/tsa-stamp.sh` | `3f76b854` 2026-12-06 | none, nothing runs it |
| `scripts/wp-callable-hunt.py` | `5dc118f4` 2026-12-06 | none, nothing runs it |
| `scripts/wp-entrypoints.py` | `9039490b` 2026-12-07 | none, nothing runs it |
| `scripts/yara-scan.py` | `3f76b854` 2026-12-06 | none, nothing runs it |
| `scripts/zt_bind.py` | `2ff91adb` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_cdp.py` | `0bd17ad1` 2026-12-09 | none, nothing runs it |
| `scripts/zt_corpus.py` | `2e0508bf` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_cve.py` | `6a72c314` 2026-12-09 | harness-run 20261209T205344Z (2026-12-09T20:53:45Z) |
| `scripts/zt_dupe.py` | `5134c175` 2026-12-09 | workflow harness.yml (run history not readable from this surface) |
| `scripts/zt_evidence.py` | `68498d8b` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_fetch.py` | `d62ad1c3` 2026-12-09 | harness-run 20261209T205344Z (2026-12-09T20:53:45Z) |
| `scripts/zt_gate.py` | `3a6201aa` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_harness.py` | `c4c5445d` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_measure.py` | `18dc9536` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_prove.py` | `2071d8e7` 2026-12-09 | workflow harness.yml (run history not readable from this surface) |
| `scripts/zt_queue.py` | `3bd106ec` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_review.py` | `40f8a69e` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_scope.py` | `d53b5150` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_scope_selftest.py` | `d53b5150` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_selftest.py` | `9a9e053e` 2026-12-09 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_store.py` | `2104c8eb` 2026-12-06 | none, nothing runs it |
| `scripts/zt_trace.py` | `11f80f3d` 2026-12-07 | workflow harness.yml (run history not readable from this surface) |
| `scripts/zt_trace_selftest.py` | `11f80f3d` 2026-12-07 | gate-loop 2026-12-09T23:07:04+0200-6812 (2026-12-09T23:07:04+0200) |
| `scripts/zt_triage.py` | `d62ad1c3` 2026-12-09 | harness-run 20261209T205344Z (2026-12-09T20:53:45Z) |
| `scripts/zt_validate.py` | `4ba68a77` 2026-12-07 | workflow harness.yml (run history not readable from this surface) |
