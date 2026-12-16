# Ten architectures the estate does not have

2026-12-08. From his starred repos, read at README and architecture level, not source.

**What "does not have" is measured against.** `_shared/CAPABILITIES.md` (held, not named: a tool in a playbook is a reading list), `_knowledge/METHOD.md` stages S0 to S6, and `_knowledge/prior-art/SYNTHESIS.md` for the eight projects already read as code. A repo that repeats something CAPABILITIES already names as the answer is not on this list, which is why interactsh, Schemathesis, mitmproxy and the ProjectDiscovery suite are absent.

**The list itself.** The public API returned 192 of the 195 stars; the other three are not visible to an unauthenticated read, so they are unread and unjudged.

| # | Repo | What it does that we do not | Stage | Cost | Licence |
|---|---|---|---|---|---|
| 1 | `sw33tLie/bbscope` | Polls HackerOne, Bugcrowd, Intigriti, YesWeHack and Immunefi, normalises each scope into categories (wildcards, CIDRs, URLs), and diffs new and removed targets between polls. We have no programmatic scope ingestion at all: 15 of 26 programme folders had no `scope.md` on 2026-12-07 and S0 is read by hand off a programme page. | S0 | days; the API tokens are the work, not the code | Apache-2.0 |
| 2 | `reddelexc/hackerone-reports` | A local, machine-readable corpus of disclosed HackerOne reports in `data.csv`, grouped by bug type and refreshed by script. `DUP-PLAN.md` sources c and d are browser searches run per candidate; a corpus makes the disclosed-report half greppable and repeatable. | S1 | days; it holds tops only, so it is a floor and not a full source | no licence file at HEAD |
| 3 | `mukul975/cve-mcp-server` | 28 tools over 24 sources (NVD, EPSS, CISA KEV, GreyNoise, VirusTotal, GitHub) behind one `triage_cve` call that returns a composite score with a KEV override. `DUP-PLAN.md` source b is CVE and NVD by hand; this is one call plus exploited-in-the-wild status. | S1, and S6's impact paragraph | days; several sources need keys | Apache-2.0 |
| 4 | `0xbartita/h1-asset-fetcher` | Pulls in-scope Android, iOS and EXE assets from five platforms and decompiles them (apkeep, jadx). We hold no mobile asset: the method is written for web end to end and CAPABILITIES has no mobile section. | S2 | days | MIT |
| 5 | `dwisiswant0/apkleaks` | Extracts URIs, endpoints and secrets from an APK. Second half of the same idea as #4 and a different job (extract, not acquire), which is why both are here. | S3, into `ENDPOINTS.md` | days | Apache-2.0 |
| 6 | `hisxo/gitGraber` | Monitors GitHub's newest indexed files for leaked credentials per service (AWS, Stripe, Mailgun and others) and alerts on a webhook. We have no leak surface around a target's suppliers and staff, and leaks do not only come from the organisation itself. | S2 | days; unlicensed, so read the regex set and write our own rather than run it | no licence file at HEAD |
| 7 | `julianosig/easi.run` | One command on our own server gives each agent an isolated Chrome with a persistent profile and saved logins, and a live window where a person takes over for a login, a 2FA prompt or a CAPTCHA while the agent waits. `zt_cdp.py` sets a real Chrome with the programme's UA and has no profile, no persistence and no handover, and the `sd` cart arm in STATE-NOW is blocked on exactly a session a person can drive. | S5 | days to stand up, but it needs a server with memory we do not have on 1 vCPU and 1 GB, so it carries a monthly cost | AGPL-3.0 |
| 8 | `go-appsec/toolbox` (`sectool`) | An MCP server with a built-in intercepting proxy: the person browses and authenticates, the agent queries the same flows, mutates requests, finds reflections and watches out-of-band interactions. Our lanes work from notes and screenshots and no two share one authenticated session. | S5 | days | MIT |
| 9 | `zeroc00I/DontFeedTheAI` | A transparent proxy that replaces hostnames, IPs and credentials with stable surrogates before a request reaches a model and restores them on the way back. Our rule that no target data leaves the estate is a promise today; this makes it a boundary. | all of S2 to S6; it is the egress control, not a step | days for the regex layer; its local-LLM layer needs Ollama, which does not fit in 1 GB | MIT |
| 10 | `projectdiscovery/notify` | Streams a tool's output or a file to Telegram, Slack, Discord, email or a webhook. Our gates already exit non-zero and `_shared/ALARMS.md` names what fires, but the return channel is a chat, so a red gate at 3am reaches nobody. | none of the seven; it is the alarm delivery the method assumes | hours to days | MIT |

**If three are done first:** 1, then 4 and 5 as one piece of work, then 7. Scope ingestion is the link the rest of the chain is stale without, mobile is a whole asset class we cannot see, and the browser handover is what stops a lane at a login wall.

## Pairs, and which one wins

- **`easi.run` beats `camofox-browser`.** Both give an agent a browser. Our blocker is a session a person can log into and hand back, not a fingerprint: `zt_cdp.py` already sets a real Chrome with the programme's UA. camofox's anti-detection work is scope risk we have no rule for.
- **`bbscope` beats `bounty-targets-data` and `programs-watcher`.** All three feed scope. bbscope polls the platforms for the programmes we hold, normalises by category and diffs new and removed targets, which is what S0 and the programme watch lane need. `bounty-targets-data` is a bulk dump of every programme's domains with no rules text, which is radar input, and radar already keeps a pool. `programs-watcher` is the same poll-and-notify idea with a MongoDB and a Discord webhook; bbscope v2 does it with the categories and the change tracking we can query.
- **#4 and #5 are not a pair.** One acquires the binary, the other reads it. Neither substitutes for the other.

## Three considered and rejected

- **`OWASP/OFFAT`** — source-aware API testing that maps an API from its code and proves source-to-sink paths before executing. Rejected because it needs the target's source: our 26 targets are closed SaaS, and the one source-available area is WordPress, which rule 55 refuses.
- **`jo-inc/camofox-browser`** — an anti-detection Firefox fork with C++-level fingerprint spoofing. Rejected in favour of `easi.run`, for the reason above.
- **`dstotijn/hetty`** — an open Burp alternative: scope-aware MITM proxy, search, replay. Rejected because we already hold the capture: mitmproxy sits beside the video harness and writes `proxy.jsonl` with a sha256 in `manifest.json`. The missing half is a shared surface, which is why sectool is on the list and hetty is not.

**Seen and set aside without a row**, so the sweep is visible: `interactsh` (already named in CAPABILITIES section 5 as the OOB answer), `rengine` (reconftw's territory, already read and refused), the skill and prompt corpora (`yaklang/hack-skills`, `SnailSploit/Claude-Red`, `mdpsec`, `pm-claude-skills` — SYNTHESIS section 5 refuses prose corpora), the general agent harnesses (`ruvnet/ruflo`, `affaan-m/ECC`, `herdrdev/herdr` — CAPABILITIES section 9: none worth taking whole), `lissy93/web-check` (a popular aggregator whose checks are the enumeration the recon playbook already runs), `anthropics/oss-scanner` (a sign-up service for open-source projects, not a mechanism we adopt), and the single-CVE PoCs, wordlists and study lists.

## Two things this list does not cover

- **S4 has no candidate.** Not one starred repo improves the identity and permission map, which is the stage where BOLA and IDOR pay and the one the estate has no architecture for. That is a finding, not a gap in the sweep.
- **The hardware bites twice.** `easi.run` and the Ollama layer of `DontFeedTheAI` both want more than 1 vCPU and 1 GB. The rest run on this box one at a time.

**Sources.** Each row's claim comes from the repo's own README at HEAD, read 2026-12-08; licences from each repo's `LICENSE` file at HEAD; star count and the 192-repo enumeration from `api.github.com/users/Tawffik/starred`. Estate facts from `_shared/CAPABILITIES.md`, `_knowledge/METHOD.md`, `_knowledge/prior-art/SYNTHESIS.md`, `programmes/DUP-PLAN.md` and `chat-memory/STATE-NOW.md` (agent-reference, branch `chat-memory-seed`, stamped 18:46 today). Nothing installed, nothing run, nothing pointed at a target.
