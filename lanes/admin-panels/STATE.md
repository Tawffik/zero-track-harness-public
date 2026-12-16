# admin-panels - state

**Lane boundary, read before every cycle: where a programme's published scope requires an argument, no request is sent.** Use only named assets and explicit wildcard families after exclusions. If a host or service is only case-by-case, third-party, or otherwise ambiguous, record it and leave it untouched.

**First action on any target: read `_shared/RECORD.md` in `Tawffik/zero-track-harness`.** Use it to locate prior decisions, mistakes, and dead ends before choosing work. The first-cycle GET checks in this draft preceded my first reading because the record and template arrived later in the handoff. I read it at 02:26 EET, then re-read it at 03:35 EET before the current Aiven bundle work; future cycles start there.

**Which stage of `GOALS.md` is this lane serving?** Stage 2, the target read. This lane produces the admin/auth-path slice of each programme's recon record and names any bundles or hosts it could not read. It does not complete the whole stage-2 target analysis, create a stage-3 impact candidate, or prove a finding by itself.

**Before writing a vulnerability submission:** read `skills/report-writing/SKILL.md` in `Tawffik/bounty-targets`. This lane has produced no vulnerability submission. Any distinct 2xx route response stays a discovery observation, not a finding, until separately authorized and manually verified.

## What this lane owns

Anonymous, read-only administrative/authentication path discovery from programme recon, with one per-programme result file at `programmes/<programme>/recon/ADMIN-PANELS-<date>.md`; it does not own credential testing, authenticated route testing, programme filings, or account actions.

## Last produced

| when | what | where it landed | the record |
|---|---|---|---|
| 2026-12-16 02:19-02:22 EET | First partial cycle. New anonymous GET checks: Aiven API login and console signup, Perlego login/session route, Corporate Tools auth root. Vercel skipped, Superdrug waiting for its required username, Ably had no new in-scope path in reviewed artifacts. Corporate Tools later review found that its required attribution header was absent on the two requests. | Six programme reports and the class boundary update are in `bounty-targets`; this state is in `zero-track-harness`. A correction to the Corporate Tools report and request-recording rule is attached for commit. | Per-programme reports and this state, with live policy sources and the request details stated in each row. |
| 2026-12-16 03:33-03:46 EET | Corporate Tools' two same-path GETs were reissued with the verified H1 handle. Aiven's current entry bundle and all 546 referenced chunks were read; `/profile/auth` was tested against a fresh fabricated-path control and matched the known SPA shell by status/size. No new open panel was found. Account/service-specific routes and the SSO callback were recorded as skipped. | Updated Corporate Tools and Aiven reports plus the 546-row request TSV are attached to the parent for repository landing; this state is updated for the harness record. The earlier 69-host Corporate Tools pass remains header-unverified; only the two directed GETs were replayed. | `ADMIN-PANELS-corporate-tools-2026-12-16.md`; `ADMIN-PANELS-aiven-2026-12-16.md`; `ADMIN-PANELS-aiven-2026-12-16-chunk-requests.tsv`. |

## Open

| item | what closes it |
|---|---|
| Superdrug is waiting for the exact Intigriti username required in `X-Intigriti-Username`. | Parent receives and verifies the exact handle from the user. Until then, no Superdrug request. |
| Vercel live GET discovery is not clearly allowed by the current policy. | A current program-policy source clearly permits this specific anonymous discovery, or the programme clarifies the boundary. Until then, no Vercel requests. |
| Corporate Tools has one prior-scope ambiguity: `www.northwestregisteredagent.com` was tested although the current policy puts unlisted subdomains of other assets in case-by-case scope. | A source-grounded scope decision from the programme or a full earlier-host list showing explicit inclusion. Do not repeat that request meanwhile. |
| Perlego SSO routes resolve to the Okta issuer origin, and the public security-policy host's ownership/sensitive-data scope is unclear. | A current programme source establishes a permitted, Perlego-owned service before any request to those hosts. |

## Operating boundary

Use anonymous GET only, no cookies, tokens, credentials, default logins, signups, form submissions, or state-changing methods. Do not test POST/write-shaped routes by converting them to GET. Do not inspect organization/customer/employee data. If a candidate returns a distinct 2xx response that could contain protected data, record only existence, status, and byte count, then stop. Before each request, record the current policy's required headers, user-agent, and rate ceiling, and the exact headers actually sent. Do not infer request headers from the lane's configured rule. Do not follow off-host redirects. A same-host port redirect is tested only when current policy clearly covers that host and port.

For tested paths, retain the class file's four labels `open`, `gated-by-control`, `no panel`, and `unreachable`. A skipped or ambiguous path has no verdict and is recorded with its reason. The class file's original credential and authenticated-route arms are outside this lane unless separately authorized.

The recurring wake runs hourly and is gated on a new or changed recon path or published policy change. The parent also wakes this lane directly when an owner-only value, such as the H1 handle, is confirmed.
