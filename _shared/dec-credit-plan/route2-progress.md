# Route 2 progress log

## 2026-12-03 ~13:35 EET
- Browser check done: litellm GHSA CLOSED (HackerOne VDP instead), mcp/servers OPEN. See PLAN.md Route 2.
- ~/variant/servers = modelcontextprotocol/servers clone, pulled current.
- mcp-server-fetch (~2229 lines, src/fetch/src/mcp_server_fetch/): already hardened - operator allowlist (allowlist.py, #2317), DNS pinning vs rebinding (pinning.py, #5557), private-address guard, redirect-hop body-cap fix, robots.txt checked per origin for autonomous fetches (server.py:383-400,732-800). Security PRs recent. Next run: read server.py fetch flow end-to-end looking for a bypass in current code (redirect to disallowed host? robots checked per hop? tool vs prompt path differences - the tool fetch when given a URL by the user ignores robots by design, prompt/autonomous path enforces it; check that distinction), then mcp-server-filesystem (allowed-directory escape: symlink handling, path normalization).

## 2026-12-03 13:48 EET — reference servers closed clean; FastMCP/open-webui intake verified

**mcp reference servers (modelcontextprotocol/servers @ current main) — real pass, no candidate:**
- mcp-server-fetch: full read (server.py 1198 lines + allowlist.py/pinning.py). Robots enforced per redirect hop with its own origin; allowlist + private-IP + DNS-pinning hooks run on every request incl. hops; body cap 5MB streamed w/ bounded inflater; 5xx robots = full disallow (RFC 9309); prompt path skips robots by documented design but keeps allowlist/private guards. Clean.
- mcp-server-filesystem: path-validation.ts (ADS/device-name/trailing-dot refusals, separator-boundary prefix check), lib.ts validatePath (component-wise realpath, broken-symlink handling, allowed-dir re-check of the resolved allowed dir itself), pinned-directory.ts (chdir-anchor anti-swap subsystem; the Windows residual race is a documented "decided limit" in README → not reportable), http.ts (loopback default + localhost Origin validation). Clean at documented boundaries.
- mcp-server-git: --repository confinement + validate_repo_path + validate_opened_repo (worktree/submodule/alternates/index-entry tricks checked), promisor-remote refusal, hardened config. Clean.
- memory / sequentialthinking / time: no documented security boundary (operator-set paths, no client-controlled IO). everything: test server, not production. Scoped out.

**GHSA intake verified live (browser, config-c signed in, 13:47 EET):**
- PrefectHQ/fastmcp: OPEN. Policy asks GHSA-private; live draft advisory form served with "You will be credited if the advisory is published" + MITRE credit. Scope: FastMCP library code only; in-scope = failure of an ENABLED auth/authz check or configured protection; out = dependency/SDK vulns, IdP limits, attacker-has-server-access, deliberately disabled protections, AppConfig.visibility (declared NOT a boundary). Primary read surface: src/fastmcp/server/auth/ (OAuth proxy, bearer).
- open-webui/open-webui: OPEN (live draft advisory form, same credit language). 167 open security items — heavily farmed; secondary.
- litellm: CLOSED (settled earlier today, HackerOne VDP only, no GHSA credit).
- Caveat: fastmcp SECURITY.md links an off-domain incident page (emudhra.we-have-a-problem.com) for the Oct 2026 CA notice. Untrusted external content; not followed. Flag for Tawfik if he reads the same policy.

**Next:** FastMCP auth module read (~/variant/fastmcp @ a2d00ec3). Candidate test: OAuth proxy confused-deputy with consent enabled, bearer-token verification gaps in enabled-by-default paths.

## 2026-12-03 13:50 EET — FastMCP auth core: hardened; position on Route 2

FastMCP 4 (fastmcp_slim/fastmcp/server/auth @ a2d00ec3) spot-read:
- redirect_validation.py (632 lines): userinfo-bypass defense by design, unsafe schemes refused, byte-preserving query handling, RFC 9207 single-iss, special-cased `*.example.com` host wildcards (not raw fnmatch over host), dot-segment rejection on original spelling. Clean.
- ssrf.py (566 lines): HTTPS-only, DNS resolve + blocklist (incl. NAT64/IPv4-translated/ISATAP), per-IP pinned dial with Host/SNI pinning, redirects DISABLED, size cap, overall deadline; proxy-trust mode documented as removing guarantees. Clean.
- cimd.py + oidc_proxy.py not yet read line-by-line; both sit behind ssrf.py and redirect_validation.py primitives that are intact. Deeper yield needs a consent-flow dynamic lab, not more static reading of primitives.

**Position (evidence, not opinion):** today four flagship security surfaces (mcp fetch, filesystem, git; fastmcp auth) all show the same signature: the documented boundary is the most-reviewed code in the repo, post-2025/26-blitz. Static same-day passes over flagship boundaries are low-yield. Route 2 yield concentrates in: (1) mid-fame AI/MCP tooling (1k-20k stars) with GHSA intake open and no security blitz in git history; (2) brand-new features (<60 days) in flagship repos. Adjusting target selection accordingly: next run builds a mid-fame target list (GHSA-enabled, recent commits, an auth/parsing boundary) before reading more flagship code.

**Open-webui** stays on the list (intake open) but is heavily farmed (167 open security items) — second priority after mid-fame targets.

## 2026-12-03 13:58 EET — apify-mcp-server first pass: patched classes verified fixed, no candidate yet

Cloned @ latest (depth 1). Read so far:
- fetch_apify_docs.ts: docs-domain allowlist now exact-hostname set + https + default-port + per-hop redirect re-check (manual redirects). The prefix-match bypass class (GHSA-jwp7-wg77-3w9v) is dead. Clean.
- parseInputParamsFromUrl (mcp/utils.ts) → processInput (input.ts): query keys flow into Input but Input is now narrow (actors/tools/maxActorMemoryBytes); no resolvePaymentProvider remains (the ?payment=constructor class, GHSA-ffrr-cj64-hrf5, is removed with the payment layer). querystring.parse returns null-proto objects; spread is CreateDataProperty-safe. Clean.
- Actor definition cache (utils/actor.ts): GHSA-957f-6f36-mv2h fixed with documented invariants — caller-relative ~name never a cache key; private actors served only to owner userId (users/me under caller's own token); fails closed on API error. Residual observation (NOT a candidate): a public→private visibility flip stays served from the 30-min TTL cache as "public" — staleness, bounded, likely accepted risk.
- Standby-origin resolution (mcp/actors.ts resolveOnStandbyOrigin): GHSA-6gr2-qh89-hxwm (path authority injection) fixed — same-parser origin equality, userinfo stripped, standbyUrl allowlisted to https *.apify.actor default port (loopback only in local dev). Clean.

Next read surface in this repo (fresh, not GHSA neighborhoods): mcp/tool_call_engine.ts, mcp/task_execution.ts, tools/api/apify_api_request.ts (token-scoped API proxy), tools/schedules/schedule_helpers.ts. Then mcp-use.

## 2026-12-03 14:52 EET — CANDIDATE FOUND: mcp-use SSE auth bypass

See findings/december-credit-plan/mcp-use-sse-auth-bypass.md (full evidence). Verified locally 3 ways; reported to main 14:50; awaiting Tawfik's go for GHSA submission. Parity check on the TS package (libraries/typescript/packages/server): no legacy SSE transport found (streamable-HTTP only; OAuth gate design differs) — no parity finding. Hit-rate tally: 2 of 10 read, 1 candidate.

## 2026-12-03 16:48 EET — repo #3 queued: trigger.dev survey started

- Intake: GHSA preferred per SECURITY.md (+ CVE where applicable, credit default). Scope precise: cross-org reach or auth bypass IN SCOPE even from self-hosted testing (Cloud runs same code); within-org member privesc OUT (single trust domain, RBAC plugin absent from OSS is deliberate).
- Surface map: apps/webapp (Remix + Prisma), 673 routes, 97 using route params; models in app/models/*.server.ts; API-key/PAT auth in app/models/api-key.server.ts + route auth helpers.
- Hunting pattern for cross-org IDOR: routes whose loader/action pulls params.<id> into prisma.findUnique({where:{id}}) (unique-key fetch cannot carry org constraint) without a separate organizationId equality check against the caller's org/environment. Compare with helper-enforced patterns (findFirst with organizationId in where).
- Also on the list: omniget deprioritized (email intake, release-notes credit only). Band tally: 2 read (apify clean, mcp-use 1 candidate), omniget skipped pre-read, trigger.dev in progress = #3.

## 2026-12-03 17:20 EET — repo #3 trigger.dev: CLEAN on cross-org IDOR surface

Read: apiBuilder.server.ts auth chain (scoped keys fail closed w/o authorization, RBAC bridge), dashboardBuilder.server.ts (fail-closed scope resolution, permission-denied vs redirect semantics), rbac fallback authenticateSession + deniedByMembership (tenant floor: non-member in scoped context DENIED, replica→primary fallback for fresh memberships — comments show this exact bug class was found and fixed in-repo), loadProjectEnvironmentFromRequest chain (membership-scoped at both project and env level, DEVELOPMENT envs pinned to owning member).
Route-level verification: api.v1.prompts.* (compound keys incl. projectId+envId), bulk-actions, sessions, realtime streams/sessions (all env-scoped), vercel.connect (membership-constrained project fetch + signed state), unsubscribe (sha256(userId+secret) token, low impact), waitpoints.complete, ai-generate-payload, deployment logs/cancel/redeploy, regenerate-api-key (context-resolved org floor + env-tier ability check in handler). All scoped.
Verdict: CLEAN. Codebase signature = post-blitz, engineered boundaries with regression comments at exactly the classes we hunt. 673 routes but every fetch path funnels through two disciplined builders + membership-scoped model helpers.
Hit-rate tally: 3 read (apify clean, mcp-use 1 candidate SUBMITTED, trigger.dev clean).

## 2026-12-03 17:25 EET — repo #4 mobile-next/mobile-mcp: CLEAN

Read: HTTP transport (index.ts: createMcpExpressApp w/ localhost binding + DNS-rebinding protection, SSE removed w/ migration hint, default stdio), output-path subsystem (utils.ts validateOutputPath: realpath(dir)+basename, path.relative root check, roots=tmpdir+cwd-if-not-broad; writeOutputFile: O_EXCL partial + rename-over anti-symlink/hardlink; createPrivateOutputPath 0700 mkdtemp for mobilecli outputs; moveOutputFile EXDEV-safe), exec surface (all execFileSync w/ arg arrays, no shell concat; device-side shell = product purpose, documented threat model in SECURITY.md).
Verdict: CLEAN. The 4 Oct-2026 GHSA fixes are thorough with anti-regression comments — post-blitz signature again. NOTE: intake for this repo is Slack DM, not GHSA — any future candidate here needs the user's explicit go before contact.
Hit-rate tally: 4 read (apify clean, mcp-use 1 SUBMITTED, trigger.dev clean, mobile-mcp clean).

## Lane coordination (17:20 EET, via main relay): direct sibling messaging is rejected from my scope ("can only message your parent") — all lane traffic routes through main. Radar's ruled-out list acknowledged (no overlap). Full outbound ruled-out list sent to main for relay.

## 2026-12-03 17:24 EET — repo #5 zereight/gitlab-mcp: CANDIDATE (contested), reported to main

Repo profile: 2.1k stars, 10 GHSAs Oct-Nov 2026 (latest Nov 24), GHSA intake in SECURITY.md. Code is post-blitz hardened on OAuth (callback-proxy: PKCE bound, client+redirect bound, one-time codes, replay cache, signed stateless, consent gate, redirect policy w/ exact+prefix rules) and remote-auth session handling (upstream token validation, session owner keys, ALS fail-closed).
Candidate: GITLAB_PERMISSION_MODE=modify blocks destructive-teardown TOOLS (deleteTools: cancel_pipeline, cancel_pipeline_job, erase_pipeline_job, stop_environment) but the opt-in raw tool gitlab_api_request rejects only HTTP DELETE — the same operations execute as POST endpoints (verified current docs.gitlab.com: POST .../pipelines/:id/cancel, .../jobs/:id/cancel, .../jobs/:id/erase, .../environments/:id/stop, .../environments/stop_stale). No path denylist. GHSA-582m class (REST flavor).
Rebuttal risk: api toolset is explicitOnly opt-in; README:298 + :344 disclaimers ("full token permission scope exposed"). Neither names permission mode; the code's DELETE rejection shows the mode is meant to bind the tool. Reported to main 17:24 with recommendation: one GHSA submission if Tawfik approves.
Still reading: oauth-device-flow.ts, masking/ engine. Tally: 5 read (apify clean, mcp-use SUBMITTED, trigger.dev clean, mobile-mcp clean, gitlab-mcp 1 contested candidate).

## 2026-12-03 17:26 EET — repo #5 gitlab-mcp read COMPLETE

Rest of the read: oauth-device-flow.ts (local CLI login; scope-upgrade re-auth table conservative, write scopes force re-login — clean), masking/ (DLP layer, fail-closed "deny" default for unbound projects — operator defense-in-depth, clean), oauth-consent.ts consent gate (CSRF cookie, signed per-client+redirect approvals, escapeHtml everywhere — clean).
Final verdict: one contested candidate PARKED (PARKED-gitlab-mcp-modify-mode-bypass.md, per main: drafted, unsent). Everything else clean. Parked write-up can go out in ~10 min if Tawfik overrides.
Tally: 5 read (apify clean, mcp-use SUBMITTED, trigger.dev clean, mobile-mcp clean, gitlab-mcp 1 parked). Next: #6 haris-musa/excel-mcp-server (cloned).

## 2026-12-03 17:28 EET — repo #6 haris-musa/excel-mcp-server: CLEAN

Read: HTTP transport (server/http.py: bearer token REQUIRED off-loopback, hmac.compare_digest, fail-closed unless --allow-unauthenticated; loopback set deliberately narrow vs DNS rebinding), PathPolicy (symlink-resolving confinement, Windows device names, extension allowlists per file kind), zip_limits (ratio+total expansion caps), upload_scan.py (streaming constant-memory scan: refuses zip escapes, shadowing, data connections, query tables, Power Query, external links), links.py (http/https/mailto only, no creds in netloc, control-char refusal), VBA write behind explicit flag, formulas engine sandboxed (no external workbook refs found).
Verdict: CLEAN. Deepest hardening seen today — this repo had a real security review.
Tally: 6 read (apify clean, mcp-use SUBMITTED, trigger.dev clean, mobile-mcp clean, gitlab-mcp 1 parked, excel clean). Band signature holds: repos w/ SECURITY.md + GHSA history are post-blitz. Adjusting #7+ selection toward repos WITHOUT published GHSAs (unfarmed) or fresh features <60d.

## 2026-12-03 17:30 EET — repo #7 jgravelle/jcodemunch-mcp: CLEAN

3 GHSAs (config-trust, path traversal, slug collision) — all properly fixed w/ regression tests: project config may only LOWER permissions (_PROJECT_MAY_ONLY_LOWER + per-key _apply_project_value), trust-defining keys never read from project files (_PROJECT_NEVER_SETS incl. trusted_folders, license_key), paid/remote summarizer needs user opt-in. Verified polarity of exclude_secret_patterns override (project keeps only user's own opt-outs — cannot weaken secret detection; secret_classifier is basename/dir-shape classifier). checkout_boundary.py handles worktree/submodule/separate-git-dir (#372/#492/#1202 pinned). credentials via system keyring. CLEAN.
Tally: 7 read (apify clean, mcp-use SUBMITTED, trigger.dev clean, mobile-mcp clean, gitlab-mcp 1 parked, excel clean, jcodemunch clean).

## 2026-12-03 17:32 EET — repo #8 dagucloud/dagu: interim (trending clean, post-fix verified)

- July GHSA-5m6c (traversal guard HTTP-middleware-only vs in-process MCP): FIXED at the right layer. MCP getDAGSpec → api.GetDAGSpec → DAGRepository.GetSpec → store.Get → locateDAG → locateDAGInDirectories → ResolveFile (discovery.go:359): ResolvePathWithinBase confinement (safe_path.go: clean, reject .., re-check within base) + rejectSymlinkedParentDirectories + EvalSymlinks + external-symlink policy (confined in projects). Guard lives in the store all callers share.
- March GHSA-9wmw (SSE auth bypass, basic auth mode): FIXED. MCP route group (server.go:1826-1842) has auth.Middleware with buildStreamAuthOptions; basic mode now AuthRequired for streams; MCP-specific APIKeySurfaceMCP; injectDefaultStreamUser only in AuthModeNone. (Stale comment at server.go:1982 claims the old behavior; code disagrees — comment drift only.)
- wiki store (newest feature): safePath (store.go:211) = Clean + within-base + ancestor symlink walk. Solid.
- Remaining for next run: inline DAG execution (dagRunId traversal GHSA-m4q3 neighborhood), connections/credential stores, workbook tools. No candidate so far.
Tally: 8 read, 1 SUBMITTED + 1 parked. 2 reads to the 10-repo checkpoint.

## 2026-12-03 18:20 EET — repo #8 dagucloud/dagu: CLEAN (read complete)

- GHSA-m4q3 (dagRunId traversal in inline execution): FIXED — validateDAGRunID on body value before loadInlineDAG (dagruns.go:212), ir.ValidateDAGName on name hint, tmpDir under os.TempDir with validated components only.
- Connections credential store: API returns token STATE only (status, granted scopes, booleans — connections.go:619 toConnectionResponse); FetchConnectionToken gated by CanManageAudit role and returns state not tokens; audit entries hold no token; AllowTokenExport per-connection flag for any export path.
- Verdict: CLEAN. All 5 published GHSA classes verified fixed at the correct layers. This repo's maintainers ship real fixes, but the fixes are in place.
Tally: 8 read (apify clean, mcp-use SUBMITTED, trigger.dev clean, mobile-mcp clean, gitlab-mcp 1 parked, excel clean, jcodemunch clean, dagu clean). 2 to checkpoint.

## 2026-12-03 18:22 agent-teams-ai read #9 (777genius/agent-teams-ai @3169df5) - CANDIDATE, UNPROVEN
- Money path: none found (no bounty program; GHSA credit only). Credit-only tier.
- Fastify desktop API binds 127.0.0.1:3456 (HttpServer.ts:69-75,153), CORS only localhost origins (HttpServer.ts:104). No global onRequest/addHook Host or auth check anywhere in src/main (grep addHook = 0 hits). ~89 routes registered under src/main/http.
- Host/Origin guard (localAccess.ts isLocalHttpRead) is applied only in pr-monitor and notification-channels features. MCP server HTTP has its own gate (mcp-server/src/index.ts:73-87). Newer features guarded, core API not = asymmetry, same shape as mcp-use.
- Reachable core routes incl. POST /api/teams/:teamName/launch (teamLaunchRoute.ts:272), /api/read-claude-md, /api/validate/path (path existence oracle).
- Class: DNS rebinding / local web page to loopback API. JSON POST needs rebinding since CORS preflight blocks cross-origin. Impact depends on what launch accepts (cwd/args) - NOT yet read. Needs running the app in a lab to prove; Electron heavy. NOT claimed.
- Next: read launchProjectTeam payload handling for command/cwd control; decide lab feasibility.

### agent-teams-ai read #9 - launch path read (18:33 EET)
- POST /api/teams/:name/launch -> admitProjectLaunch (teamLaunchRoute.ts:173-211): copyBody.cwd attacker-controlled, only checks absolute + existing dir (assertAbsoluteCwd + stat isDirectory). Team config from saved definition; provider fixed from definition. Launch spawns agent session in attacker-chosen cwd.
- Chain shape (design level): rebind -> POST launch with cwd=/home/victim or ~ -> agent session starts in sensitive dir -> unguarded GET routes read session/tasks -> agent can be tasked via unguarded message/task routes -> file disclosure/RCE-by-agent. All routes unauthenticated, no Host check anywhere in Fastify app (addHook grep = 0).
- Mitigations present: loopback bind (HttpServer.ts:70), CORS localhost-only default (line 104) - both defeated by DNS rebinding; MCP transport has its own Host gate (mcp-server/src/index.ts:73) - core API has none.
- VERDICT: guard-missing candidate (passes main's bar), class = drive-by DNS rebinding to local agent-launch API. UNPROVEN - needs lab run of the Electron app (or standalone Fastify wiring) to demonstrate rebinding + launch + output read. Repo has no money path; credit-only. Awaiting main's call before lab hours.
- Money screen: no bounty program found for 777genius/agent-teams-ai. Per payout screen this drops behind any paying-path target.
