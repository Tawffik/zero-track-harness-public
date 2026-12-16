# Route 2 mid-fame target list (built 2026-12-03 ~13:53 EET)

Selection: GitHub topic search (topic:mcp-server / topic:mcp, stars 1k-20k, public API), filtered to active repos with a real security boundary (network-facing, auth-claiming, or filesystem/exec). Reporting status verified per repo BEFORE any code reading (settle-the-blocker-first rule).

## Verified GHSA intake OPEN (live draft-advisory form, 2026-12-03 13:52-13:53 EET, config-c signed in)

1. **apify/apify-mcp-server** (19k stars, pushed 2026-12-03, TS) — policy names GHSA private reporting; 3 published GHSAs incl. "HTTP auth bypass via prototype-chain lookup in resolvePaymentProvider (?payment=constructor)" (GHSA-ffrr-cj64-hrf5, Nov 9 2026) and "Domain Allowlist Bypass via String Prefix Matching" (GHSA-jwp7-wg77-3w9v, May 2026). Bug classes = exactly our lane (auth bypass, allowlist bypass, no deep exploitation); codebase demonstrably not fully blitzed (bugs found as late as Nov 2026). TOP TARGET.
2. **mcp-use/mcp-use** (11k stars, pushed 2026-12-03, TS/Python) — policy names GHSA first; live draft form verified. Framework surface: client + server + agents.

## Intake open but weaker

3. **open-webui/open-webui** (intake verified open 13:47) — heavily farmed (167 open security items). Second priority.
4. **mobile-next/mobile-mcp** (11k, TS) — 4 published GHSAs (Oct 2026: symlink/hardlink output-path escapes, unauth HTTP mode) BUT intake = Slack DM, not GHSA. Credit lands on GHSA after Slack report. Contacting their Slack = "sent to other people" → needs Tawfik's explicit go before any report; code reading is fine.

## Policy verified, intake not yet live-checked

5. **PrefectHQ/fastmcp** — OPEN (verified 13:47) but auth primitives read clean today; residual: cimd.py/oidc_proxy.py consent flow, needs dynamic lab.
6. **modelcontextprotocol/servers + TS/Python SDKs** — OPEN (verified earlier today); reference servers closed clean.

## Verified GHSA intake OPEN, second batch (live draft-advisory form, 2026-12-03 16:45 EET)

7. ~~tonhowtf/omniget~~ (14k) — GHSA form renders, but SECURITY.md names EMAIL intake (security@getomniget.com) with "release notes credit" only, not advisory IDs. Deprioritized: credit outcome does not meet the advisory-ID bar without maintainer goodwill, and email intake = contacting people (his go required).
8. **triggerdotdev/trigger.dev** (16.8k stars, active) — durable agent/workflow platform, self-hostable (auth/session boundary, API keys, JWT). Intake OPEN (form verified). No SECURITY.md, so read their disclosure expectations from the draft form + repo before any report. NEXT READ (#3 of 10).

Intake NOT confirmed (no SECURITY.md, draft-advisory page did not render the form): MODSetter/SurfSense, xinnan-tech/xiaozhi-esp32-server, xpzouying/xiaohongshu-mcp, mrexodia/ida-pro-mcp. awslabs/mcp: policy routes to AWS Security VDP/email, no GHSA named — deprioritized (slow, non-GHSA credit).

## Rejected from band scan

- xinnan-tech/xiaozhi-esp32-server, MODSetter/SurfSense: no SECURITY.md (intake unknown, would need live check; deprioritized behind verified targets).
- tadata-org/fastapi_mcp: last push 2025-11-24, stale — maintainer engagement risk (credit needs a published advisory).
- 0x4m4/hexstrike-ai: stale (2026-08) + command execution is the product's purpose, report quality risk.
- Topic-search noise (not MCP servers): spree, rocketmq-rust, nuclear, mcp-for-beginners (curriculum), docker-android, OpenMetadata, nginx-ui, nightingale, XHS-Downloader, etc.

## Next actions

1. Clone apify/apify-mcp-server; read HTTP transport auth path (resolvePaymentProvider is patched — look at the same file's neighbors and the domain-allowlist module) and Actor-definition cache sharing code (GHSA-957f-6f36-mv2h's neighborhood).
2. Read mcp-use server-side auth/session code.
3. Hit-rate checkpoint after 10 mid-fame repos read (main's bar): if band is clean, report the band clean and change instrument again.

## Second batch (scan 2026-12-03 17:21 EET, topic:mcp-server stars 1k-20k pushed>2026-10-01)

GHSA intake named in SECURITY.md (no contact needed):
- #5 zereight/gitlab-mcp (2.1k, TS) — GHSA named. Boundary: GitLab token handling, apiUrl validation, file/exec. NEXT READ.
- #6 haris-musa/excel-mcp-server (4.4k, Python) — GHSA named. Boundary: file parse/write, formulas.
- #7 jgravelle/jcodemunch-mcp (2.9k, Python) — GHSA named, 3-day ack promise, has Security Controls doc (documented boundary to test).
- #8 Zipstack/unstract (7.5k, Python) — GHSA named but Django platform, heavy read; last resort.

Email intake (contact = user's go, deprioritized): reticlehq/reticle (hey@reticle.sh), pipeshub-ai/pipeshub-ai (security@pipeshub.com).
No SECURITY.md / intake unknown: archestra-ai/archestra (4.5k, MCP gateway w/ credential vault — juicy but intake unknown), stickerdaniel/linkedin-mcp-server, cloudflare/mcp, jnMetaCode/agency-orchestrator.

## Third batch additions (2026-12-03 17:31 EET)

- #8 dagucloud/dagu (4.7k, Go) — GHSA intake OK per SECURITY.md ("If GitHub private vulnerability reporting is available, you may use that flow"). 5 GHSAs incl. TWO "incomplete fix" advisories (path traversal HTTP-middleware-only guard vs in-process MCP service, %2F-encoded slashes) + SSE auth bypass + unauth RCE (Feb-Jul 2026). Incomplete-fix history = regression-prone guards. NEXT READ.
- Email intake (deprioritized, contact = user's go): skyhook-io/radar (2 CRITICAL GHSAs — CSRF cluster takeover, exec plugins from untrusted Secrets; security@skyhook.io), anysearch-ai/anysearch-mcp-server (security@anysearch.com).
- No SECURITY.md, GHSA form unverified: mixelpixx/KiCAD-MCP-Server (3.7k), chunkhound/chunkhound (1.5k), 777genius/agent-teams-ai (2.6k) — need live form check before reading.
- Zipstack/unstract stays #9 fallback (GHSA named, heavy Django read).

## GHSA intake live check (2026-12-03 ~18:20 EET, signed-in browser)
- mixelpixx/KiCAD-MCP-Server: /security/advisories/new → 404 signed-in = GHSA intake CLOSED. No SECURITY.md. No channel. PARK.
- chunkhound/chunkhound: /security/advisories/new → 404 signed-in = CLOSED. No SECURITY.md. PARK.
- 777genius/agent-teams-ai: /security/advisories/new → "Draft Advisory" form renders = GHSA intake OPEN, no SECURITY.md. PROMOTE to next read slot (candidate #9 if unstract stalls).
