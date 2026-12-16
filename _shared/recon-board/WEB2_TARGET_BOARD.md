# Web2 target board — ranked, with next action

Scope source: `BugBountyCI/scope.txt` plus the program pages already verified in
`<target>/CLEAN_RECON.txt`. Testing is limited to in-scope assets and read-only
or authorized-account actions.

| Rank | Target | Program | Surface snapshot | Confirmed | Duplicate risk | Next action |
|---:|---|---|---|---|---|---|
| 1 | **aiven.io** | Bugcrowd Aiven MBB | 611 live hosts, 15.9k URLs, GitHub org, admin API | OAuth client secret + unvalidated `redirect_uri` (High); MCP write blocklist bypass (High, conditional) | Medium — auth flow may have prior reports; validate known-issues | Finalize OAuth report; test MCP role impact |
| 2 | **superdrug.com** | Intigriti | `videogp-api` multi-tenant API | Unauth tenant registry + live appointment schedule (Medium 5.3) | Medium — check for prior report on same endpoints | Re-run curl evidence; submit if still live |
| 3 | **cloudinary.com** | HackerOne/Cloudinary | 2330 subs, 611 live, 400 JS, 24.9k wayback | None confirmed; takeover fingerprints and source maps are leads | Low for takeover; backup zips are customer content | Verify CNAME takeover claims; audit upload/transformation API |
| 4 | **ably.com** | HackerOne/Ably | 35 live, 14.8k URLs, realtime SDK | None confirmed | Low | Audit token/auth API and channel authorization |
| 5 | **doctolib.fr** | Not in `scope.txt` | 367 live, 7.6k URLs | None | — | Confirm program scope before any active test |
| 6 | **rowi.com** | Not in `scope.txt` | config/OIDC clue only | None | — | Confirm `*.tbank.ru` scope before testing |
| 7 | **capital.com** | Bugcrowd? | prior scope runs failed | None | — | Re-verify scope; no active test until pass |

## Why Aiven is #1

- Real in-scope admin/OAuth surface with a public SPA and a publicly reachable
  admin API on `:4343`.
- Two independent high-signal paths: OAuth code interception and an MCP
  write-path denylist that fails open for `COPY ... TO PROGRAM` / role changes.
- Both have reproducible evidence; the OAuth chain's only unexecuted hop is the
  Okta-authenticated victim click (documented as NOT EXECUTED).

## Cross-target hunting method

1. **Scope and ROE** — confirm every host/asset; never test out-of-scope
   `internal.*` or customer assets.
2. **Surface** — live hosts → JS → API routes → parameters → auth boundaries.
3. **Auth** — login, OAuth/OIDC, sessions, MFA, password reset, SSO.
4. **Object authorization** — two accounts, cross-tenant IDs, exports, files.
5. **Logic** — billing, credits, invitations, state machines, race windows.
6. **Code/config** — public repos, CI/CD, MCP, SDKs, source maps.
7. **Chain** — only submit when A→B→C has a confirmed impact; label unexecuted
   hops explicitly.

## Kill rules

- A scanner hit, source map, backup zip, or takeover fingerprint is a **LEAD**.
- No cross-tenant read with two accounts → no IDOR report.
- No code interception/victim → OAuth report stays High, not Critical.
- No valid token/role → MCP blocklist bypass stays conditional.
- Out-of-scope host → stop; use the program's disclosure channel if needed.
