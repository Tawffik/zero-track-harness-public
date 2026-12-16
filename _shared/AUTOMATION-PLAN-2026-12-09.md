# Automation plan - BugBountyCI and VulnRadar

Written 2026-12-09 11:13 EET, after he asked for it at 18:59 on 8 December: what each repository should produce, its
stages, how the two complement rather than duplicate, and how what they produce reaches the harness. Both repositories
were read read-only: `Tawffik/BugBountyCI` at `cc5dcde` (private, 2026-12-09 01:19) and `Tawffik/VulnRadar` at
`b1948ca` (public, 2026-12-09 02:45Z). Nothing was run in either, no workflow was dispatched, and no account was used.

This file is a plan, not a claim about what runs today. Where a stage is not wired to the harness, the row says so.

## 1. What each one is for

**BugBountyCI ("Zero Track")** is the estate's surface finder. A GitHub Actions pipeline, 82 named steps, 1,246 runs
recorded in its engineering ledger: it enumerates subdomains and ASN neighbours, probes and fingerprints live hosts,
collects URLs and JavaScript, and runs the bounded checks a scanner can run safely against a whole surface. Its output
is a picture of *what exists* on a target, per target.

**VulnRadar** is the estate's freshness finder. It watches for newly disclosed CVEs, matches them against the
technologies each of 24 targets actually runs, and verifies the match against the version where it can. Its output is
*which of our targets is affected by what was published this week*.

One answers "what is there"; the other answers "what just became exploitable on it". Neither answers the other's
question, and the estate's own `_shared/BUILD.md` records the second as the link it does not have.

## 2. The boundary between them, stated once

**Nuclei is VulnRadar's, end to end, and is not run in BugBountyCI.** That decision is BugBountyCI's own record:
`docs/ENGINEERING_LEDGER.md`, 2026-11-08, "Nuclei removed from Zero Track (owner: Tawffik/VulnRadar)", and
`README.md:63` states bulk Nuclei as `NOT_RUN` in that pipeline by design, with CVE-scoped work "elsewhere, e.g.
VulnRadar". The capability audit of 2026-10-09 already kept the same line (`docs/WHOLE_SYSTEM_CAPABILITY_AUDIT_2026-10-09.md:37,54`).

The boundary has a reason worth keeping: BugBountyCI's contract is *discovery* - LEAD and inventory only, no
auto-CONFIRMED, soft-fail, `ERROR != EMPTY`, budget caps (`docs/RECON_TOOL_COMPLEMENTARITY.md`). A CVE-scoped
verification run is the opposite shape: one known check, one known target, an answer that can be `vulnerable`. Putting
it in the discovery pipeline is what makes a scanner report "confirmed" on a page it never read.

Consequence: VulnRadar's `scan_allowed` flag is the only place in either repo where an active check may run, and it
runs per target and per CVE.

## 3. BugBountyCI - stages, artifacts, and what the harness consumes

Grouped from the 82 step names in `.github/workflows/zero-track-hunter.yml`. The harness link is the link in
`_shared/harness-links.json` that would read the artifact; `-` means nothing in the harness reads it today.

| # | Stage (its own step names) | What it produces | Harness link | Owner | Freshness measure |
| --- | --- | --- | --- | --- | --- |
| 1 | Scope: "Verify Target Is In Authorized Scope", "Environment Validation" | a refusal when the target is not in the authorised scope; the run stops there | `scope` reads `programmes/*/scope.json`, which is not this repo's file | unowned (no lane holds this repo) | the run's own log: a run that skipped the scope check is a run to discard |
| 2 | Toolchain: Go/Python setup, tool install, "Verify Tools", "Check For Newer Tool Versions" | a working toolchain inside the runner, and a record of which tool versions ran | `-` | unowned | the version record inside each run's results |
| 3 | Surface: "Subdomain Enumeration", "ASN/CIDR Discovery", "Live Host Probing & Fingerprinting", "Port Scanning", "Absorb TLS SAN hosts" | subdomains, live hosts, fingerprints, ports | `fetch` reads `programmes/*/subdomains.txt` and `endpoints.txt` | unowned | date of the newest `subdomains.txt` in the estate against the run |
| 4 | Quality gates: "Quality Gate - Live surface", "Quality Gate - URL surface" | a stop, not a zero, when the surface is empty for a reason | `-` (the harness's own `ERROR != EMPTY` rule is the same idea) | unowned | the gate's own line in the run log |
| 5 | URLs and JavaScript: "URL Collection", Wayback, "JavaScript Analysis", "Source Map Analysis", "Content Discovery Fuzzing" | endpoint and parameter inventory | `fetch` (endpoints, sitemap), then `data` compiles the ledgers | unowned | same as stage 3 |
| 6 | Intelligence: "WAF Bypass Recon", "Information Disclosure Scan", "Cloud Origin Discovery", "API Discovery", "Parameter Intelligence", "Access-Control Intelligence", "Open Redirect Intelligence", "Security Analysis" | per-target findings candidates, LEAD only | `hunt` binds an attempt to a primitive and a surface; `report` refuses pasted output | unowned | the attempt header's date in `programmes/<slug>/attempts/` |
| 7 | Health report: "Pipeline Health Report" | `pipeline_health.md` and the flags that stop a zero reading as clean | `-` | unowned | the report's own run id |

What is wrong with it today, in its own record: `.agent/PROJECT_STATE.md` says "HEAD target:
fix/health-md-sync-scripts-only (pending merge)" and "OPEN: live E2E GATE after RRP + YAML apply of health sync". That
file is the only state pointer the repo has, and it names a branch that is not `main`. Stage 7's honesty fix landed on
`main` at `cc5dcde` (346,232 bytes, the "0 live hosts despite confirmed subdomains" flag present), so the code is
ahead of the state file.

## 4. VulnRadar - stages, artifacts, and what the harness consumes

From `docs/PROJECT_PLAN.md` section 2, which is the repo's own ordered list.

| # | Stage (its own module) | What it produces | Harness link | Owner | Freshness measure |
| --- | --- | --- | --- | --- | --- |
| 1 | Fingerprint targets (`pipeline/recon/fingerprint.py`, `scripts/refresh_target_fingerprints.py`) | `technologies:` written back into `targets/*.yaml` | `-` | unowned | the newest `targets/*.yaml` change against the fingerprint cadence |
| 2 | Fetch CVEs (`pipeline/collectors/`, 5 sources) | the CVE set for this cycle | `cve` reads `_shared/CVE-LEDGER.md` | unowned | the collector's own timestamp; `cve` exits 2 when the API answers nothing usable |
| 3 | Diff against saved state (`pipeline/intelligence/state_diff.py`) | only new/changed entries proceed | `-` | unowned | state file's last write |
| 4 | Match targets (`technology_matcher.py`) | CVE x target rows | `-` | unowned | rows in `output/hunter_queue.md` |
| 5 | Version check (`version_check.py`) | `confirmed` / `safe` / `unknown` per row | `-` | unowned | the `unknown` share of the queue is the measure that matters |
| 6 | Passive exposure scan (`pipeline/recon/exposure_scan.py`) | git exposure, sensitive files, source maps - every target, no opt-in | `-` | unowned | findings in `output/hunter_queue.md` |
| 7 | Live nuclei verification (`pipeline/verify/nuclei_runner.py`) | `vulnerable` / `not-vulnerable`, only with `scan_allowed: true` | `-` (this is the check the 2026-11-08 boundary gives to this repo) | unowned | how many rows reached a real verdict rather than a guess |
| 8 | Report and notify (`pipeline/reporting/hunter_queue.py`, `notifiers/discord.py`) | `output/hunter_queue.md`, `output/monitor_summary.md`, alerts | `join` reads `submissions/_QUEUE-TRIAGE.md` | unowned | the queue's newest row date |
| 9 | Commit back | `state/`, `output/`, `targets/` in the repo | `-` | unowned | the commit the run produced |

Two honesty notes that belong in the plan because the repo states them itself: three of the five collectors
(`github_advisories`, `nvd`, `nuclei_templates`) are schema-based and were **not** live-verified in its development
sandbox, and `docs/ROADMAP.md` records that. And the risk tiers are not a suggestion: passive read-only runs always,
CVE-scoped nuclei only behind `scan_allowed`, broad payload testing is **not built and not planned**, Tor and IP
rotation are **rejected outright** in that repo, and browser User-Agent rotation is allowed because it changes nothing
about attribution.

## 5. How they complement, and where they would meet

1. **Surface to freshness.** BugBountyCI produces the host and endpoint inventory per target. VulnRadar's matcher
   currently reads only `targets/*.yaml` (scope hint plus stack). The join that does not exist: a CVE match on a
   technology should be resolved against the hosts BugBountyCI found running it, not against the apex domain.
2. **Freshness to surface.** A CVE matched to a target is the freshest reason there is to look at that target's
   surface that week. Today the VulnRadar queue (`output/hunter_queue.md`) and the estate's triage list
   (`submissions/_QUEUE-TRIAGE.md`) are joined by nothing: the `join` link reads the estate's own fetch, not the radar.
3. **Neither duplicates the other.** BugBountyCI does not run Nuclei (2026-11-08 boundary), and VulnRadar does not
   enumerate a surface - it reads the stack off a yaml and verifies one CVE against one target. Where both touch the
   same host, BugBountyCI reads it, VulnRadar asks one question of it.
4. **What the harness would gain.** `fetch` gains a producer it already knows how to read. `cve` gains a real feed:
   `_shared/CVE-LEDGER.md` is the artifact the `cve` link names, and `_shared/BUILD.md` records that link as missing.
   That is the whole wiring argument, and it needs no new link.

## 6. What is missing before any of this is true

- **No owner.** `_registry.md` and `programmes/_INDEX.md:245-246` give both repos the next step "his", and no lane in
  `_knowledge/LANES.md` holds either. Every stage above is therefore unowned. This plan does not invent an owner; it
  says where one is needed, which is stage 3 and 5 of BugBountyCI and stages 2, 4 and 7 of VulnRadar.
- **The CVE link is declared missing** in `_shared/BUILD.md` and named again at `_shared/GAP-AUDIT-2026-12-06.md:35`.
  VulnRadar is the obvious holder and nothing writes `_shared/CVE-LEDGER.md` from it today.
- **No artifact crosses the repo boundary.** Nothing in the estate reads `output/hunter_queue.md` or
  `programmes/*/subdomains.txt` from these repos; the estate's own copies are moved by hand (`ESTATE-REGISTER.md:99`).
- **BugBountyCI's state pointer is stale** (`.agent/PROJECT_STATE.md`, a pending branch and an open E2E gate) while
  `main` has moved past it.
- **A self-hosted runner does not exist.** VulnRadar's own plan says the correct answer to a blocked GitHub Actions IP
  range is a self-hosted runner, not evasion, and it is not built.

## 7. The measure for "fresh", per repository

A stage is fresh when the artifact it produces has been written since the cadence it claims. Concretely: BugBountyCI
stage 3 is fresh when `programmes/<slug>/subdomains.txt` is newer than the target's own fetch cadence; VulnRadar stage 2
is fresh when `_shared/CVE-LEDGER.md` carries a read from this cycle, and the `cve` link already refuses an empty
answer as red rather than quiet. Nothing in this plan asks for a new bar; it asks that each stage name the artifact
whose date is the bar.
