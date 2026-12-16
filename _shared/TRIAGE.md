# TRIAGE - the join between what the fetch pulls and what a programme will pay for

**Built 2026-12-06 06:00 EET by the surface-triage lane. Paper only: no request was sent to any target while this was
written, and nothing here authorises one.**

| Number | Value |
| --- | --- |
| Assets the fetch log counts | **2,431** (2,039 subdomains + 392 endpoints, six roots) |
| Hostnames triaged one by one | **745** (aiven 143, superdrug 200, shopify 200, gitlab 185, vercel 17) |
| Counted but not nameable | **886** (mattermost: pulled, never persisted, and out of scope by domain) |
| In scope by the programme's own text | **223** (aiven 5, superdrug 200, vercel 17, gitlab 1) |
| Candidates ranked | **20** (19 in scope, 1 unverified pending the Shopify asset list) |
| Of those with a proof of any kind | **0** |

Two of those numbers are the point. 2,431 assets were pulled and 745 of them can be named today; the other 1,686 are a
count in a log with nothing behind it. And 223 of the 745 are in scope, which means the fetch is spending most of its
volume on names no programme will pay for.

---

## 1. What the two sources actually hold

### The fetch log

`_shared/FETCH-LOG.md` holds 33 rows across three manual runs (00:58, 01:00, 01:02 UTC on 6 Dec). One row per source per
run, zeros included. The totals it reaches, per root:

| root | subdomains | endpoints |
| --- | --- | --- |
| aiven.io | 63 | 4 |
| gitlab.com | 529 | 89 |
| superdrug.com | 84 | 0 |
| mattermost.com | 886 | 2 |
| shopify.com | 305 | 2 |
| vercel.com | 172 | 295 |
| **total** | **2,039** | **392** |

**The hole.** The log counts hostnames and the estate does not hold one of them. `programmes/<programme>/subdomains.txt`
does not exist for any of the six roots (HTTP 404 on all six), `_shared/FETCH-STATE.json` does not exist, and
`scripts/zt_fetch.py` - the fetcher itself - is not in `scripts/`. `fetch.yml` opens with a guard that refuses to run
without it (`test -s scripts/zt_fetch.py`), so the daily 04:10 UTC job fails at its own first step. It fires again at
06:10 Cairo, about twenty minutes after this file was written, and will fail the same way.

That is why the count of candidates behind 2,431 assets is zero: there is no asset record to join against. The 745 names
triaged below come from two other places - the VulnRadar monitor's own per-domain lists (`data/monitor/<domain>/`, last
run 2026-12-05 23:18 UTC) and a passive certificate-transparency read done for this file.

### The radar board

`radar-data/board.json`, generated 2026-12-05 21:14 Cairo: 54 sources, 0 failed. Funnel: **1,388 sent, 0 opened, 0 acted,
0 triaged, 0 submitted**. The queue holds 5 programme-level items (T-Mobile, Nord Security, YesWeHack, Electroneum,
Immutable) and 124 CVE items in layer B, plus WordPress plugin candidates. None of it is an asset under any of the six
roots. The radar answers "which programme or CVE is worth a look"; it has never answered "which host". The two boards do
not overlap, which is why 1,388 items produced no triage: nothing in them can be triaged as an asset.

---

## 2. The join, per programme

Scope verdicts are quoted from each programme's own text as the estate holds it. Where the estate's copy is a snapshot,
the date is in the row.

| programme | platform | root | scope verdict, in its own words | pulled | named | in scope | band | what runs there | best class | what the rules forbid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **aiven** | Bugcrowd | aiven.io | Named assets only: console.aiven.io, aiven.io, help.aiven.io, api.aiven.io, regatta.aiven.io; "video.aiven.io, uptime.aiven.io, aquarium.aiven.io" explicitly out | 63+4 | 143 | **5** | P1 $4,100-4,500 (console/API), $16,500-23,100 (database services) | console: web app, aivenv1 bearer token; regatta: internal app behind Okta | cross-account object access | production testing allowed; no DoS, no deleting, own accounts only; Okta out of scope |
| **gitlab** | HackerOne | gitlab.com | "All GitLab Inc. products are in scope"; gitlab.com named; subdomains "neither explicitly in scope nor out of scope" are not encouraged and close Informative; non-production pays less | 529+89 | 185 | **1** | $100-750 / $1,000-2,500 / $5,000-15,000 / $20,000-35,000 | cells, KAS, registry, AI gateway, Duo proxy; staging (gstg) and prod (gprd) environments | authz on the new cell and AI surfaces, manual only | **"Automated scanning reports of any kind"**; DoS never on gitlab.com; volumetric never eligible; test account with a @wearehackerone.com alias |
| **superdrug** | Intigriti | superdrug.com | 19 Superdrug + 9 Savers assets named, plus `*.superdrug.com` and `*.savers.co.uk` as Tier 5 wildcards | 84+0 | 200 | **200** | T1 $100-8,500; T4 $50-2,000; T5 $10-500 | SAP OCC API and consumer client, Hybris storefront, pharmacy and telehealth apps, customer care | IDOR and business logic on OCC objects | automated tooling max 5 requests/second; no DoS, no brute force, no rate-limit findings; OTP abuse out |
| **mattermost** | Bugcrowd | mattermost.com | **"mattermost.com and its subdomains" out of scope**; in scope is the server, webapp, desktop and mobile apps and 13 bundled plugins | 886+2 | 0 | **0** | P1 $2,000 / P2 $750 / P3 $300 / P4 $150 | n/a on this root | none on this root | domain excluded; local install allowed; hosted tenant needs a @bugcrowdninja.com account |
| **shopify** | HackerOne | shopify.com | "Only the assets on the programme's scope page (24 listed)"; `supplier-portal.shopifycloud.com` is listed with no bounty and no submission | 305+2 | 200 | **0 verified** | $500-1,000 / $1,300-10,000 / $17,000-85,000 / $90,000-200,000 | 180 of the 200 names answer, and most are noise (`666`, `sexo`, `spy`, `180`) | none until the 24-asset list is read | list not held in the estate; working PoC required or the report is N/A |
| **vercel** | HackerOne | vercel.com | "vercel.com and `*.vercel.com`, v0.dev, v0.app, Vercel Sandbox, the REST API and dashboard..." as the Platform class | 172+295 | 17 | **17** | Platform table (per-asset focus areas) | admin, auth, SAML, checkout, kms, datarequest | SAML assertion handling, admin authz | scanners limited to 5 QPS; **no production testing for open-source findings**; only accounts and projects you own |

What the join says in one line: the two roots with the most pulled names (mattermost 886, gitlab 529) are the two that
pay the least per name - one excludes the whole domain, the other closes unlisted subdomains as Informative. The root
that pays best per name (superdrug, 200 in scope with 7 named Tier 1/4 assets) is the one the fetch pulled least of (84).

---

## 3. The ranked list

Ordering rule, stated so it can be argued with: expected money per hour = band x class value x evidence already in hand,
divided by duplicate risk, with a cap on any row a programme's rules keep on paper.

| # | asset | programme | scope basis | live | what it runs | class | next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `api.superdrug.com` | superdrug | Tier 1, named | yes | SAP OCC API, public spec at `/api/v2/api-docs` | authz/IDOR + business logic | Read `chunk-U7N4PPNZ.js` for the vip-reward code format; test one code across two of our own accounts |
| 2 | `console.aiven.io` | aiven | Tier 1, named | yes | web console, aivenv1 bearer token | cross-account object access | Run the top FLOWS pair on two of our own accounts; the programme pre-answers header replay |
| 3 | `app.pharmacy.superdrug.com` | superdrug | Tier 4, named | estate record | pharmacy application | PII/IDOR | One account, walk prescription and order ids, try a second account's id |
| 4 | `media.superdrug.com` | superdrug | Tier 1, named | yes | media origin | SSRF / transform abuse | Transform parameters with our own URLs only |
| 5 | `www.superdrug.com` | superdrug | Tier 1, named | yes | Hybris storefront | business logic | Coupon, cart and price logic with our own account |
| 6 | `api.aiven.io` | aiven | Tier 1, named | yes | Aiven public API | cross-account object access | Paper-map org-scoped hosts first; test only our own org's objects |
| 7 | `ccs.superdrug.com` | superdrug | Tier 5 wildcard | yes | customer-care service | IDOR | Order and customer lookup with our own session |
| 8 | `admin-uk.onlinedoctor.superdrug.com` | superdrug | Tier 5 wildcard | estate record, not in today's live set | telehealth admin panel | authn/IDOR | One GET for liveness; then admin-route and login-only checks |
| 9 | `ai-gateway-eks.cloud.gitlab.com` | gitlab | product surface, not a listed subdomain | no | AI gateway on GitLab cloud | authz | NOT IN SCOPE. GitLab's published HackerOne asset table lists 19 bounty-eligible assets and cloud.gitlab.com is not one of them; a tracker indexing the table records it as not in scope. The only other-infrastructure bucket is capped at Medium, so there is no critical-band reward. Do not test this host. The same code is reachable legitimately through the Your Own GitLab Instance asset at Critical. Sources: https://hackerone.com/gitlab/ (policy, updated 5 Oct 2026), https://hackerone.com/gitlab/policy_scopes, https://hackerone.com/teams/gitlab/assets/download_csv.csv, https://cybersixt.com/bounty/programs/gitlab |
| 10 | `saml-authentication.vercel.com` | vercel | `*.vercel.com` | unknown | SAML SSO endpoint | authn | Our own IdP; walk audience, recipient and destination validation; 5 QPS |
| 11 | `regatta.aiven.io` | aiven | Tier 1, named | yes | internal app behind Okta (IdP out of scope) | authz inside the app | Role boundaries with our own account, inside the app only |
| 12 | `app.superdrug.com` | superdrug | Tier 1, named | yes | OCC consumer client | route discovery | Diff its bundle routes against the OCC spec |
| 13 | `duo-agent-proxy.gitlab.com` | gitlab | product surface, not a listed subdomain | unknown | Duo agent proxy | authz | **Paper only** - read token handling in source first |
| 14 | `paygtw.superdrug.com` | superdrug | Tier 5 wildcard | unknown | payment gateway | payment tampering | Liveness, then unsigned callback/return parameters |
| 15 | `www-uat.superdrug.com` | superdrug | Tier 5 wildcard | unknown | non-production storefront | auth bypass / debug | Liveness, then actuator/debug routes and staging banners |
| 16 | `staging.superdrug.com` | superdrug | Tier 5 wildcard | unknown | staging deployment | auth bypass / debug | Compare its login and API surface against production |
| 17 | `consent.superdrug.com` | superdrug | Tier 5 wildcard | yes | consent management | privacy/IDOR | Read consent state by identifier with our own cookie |
| 18 | `clickom.superdrug.com` | superdrug | Tier 5 wildcard | yes, new today | unknown | fingerprint first | One GET, read title and headers, classify or drop |
| 19 | `admin.vercel.com` | vercel | `*.vercel.com` | unknown | admin console | authz | Map our own team roles, test one boundary with a second team we own |
| 20 | `apps.shopify.com` | shopify | **unverified** - the 24-asset list is not held | yes | app store | authz on install scopes | Read the 24-asset scope list before any work here |

### Why the top ten are there

1. **api.superdrug.com** - Tier 1 e-commerce, live, and the estate already holds two unauthenticated endpoints (`/api/v2/sd/vipReward/{code}` and the `?codes=` list form). The cheapest path from a name to a bug that exists anywhere in this estate.
2. **console.aiven.io** - Tier 1 at $4,100-4,500 with the flow pairs already ranked in `programmes/aiven/FLOWS.md`; the programme pre-answers the token-replay pair, so only identity-to-unrelated-object survives, and that is one test.
3. **app.pharmacy.superdrug.com** - the only named asset in the estate carrying prescriptions. Health PII is the highest-severity shape on the wildcard and the surface least likely to have been hammered.
4. **media.superdrug.com** - Tier 1 and live; a media origin with transform parameters is the shortest route to a server-side fetch.
5. **www.superdrug.com** - the flagship Tier 1 storefront; cart, coupon and price logic pay without needing a second victim.
6. **api.aiven.io** - the same object-access question as the console, plus a per-org host name (`digitalocean-org4249cc60304.api.aiven.io`) that says the API routes by tenant.
7. **ccs.superdrug.com** - live customer-care host; care consoles are the classic IDOR surface in retail, and it is Tier 5 money for Tier 1 effort.
8. **admin-uk.onlinedoctor.superdrug.com** - an admin interface over telehealth data. One GET decides whether it is worth the hour, which is why it is below the live Tier 1 rows and above the rest.
9. **ai-gateway-eks.cloud.gitlab.com** - the critical band pays $20,000-35,000, and this is GitLab's newest authz surface. Automated reports are out of scope by name, so reading the code and testing once manually is the only route that pays.
10. **saml-authentication.vercel.com** - in scope by `*.vercel.com`, and SSO assertion handling is where platform payouts sit. High duplicate risk, so only a clean assertion flaw counts.

---

## 4. Rows that are paper only, and why

- **Every GitLab row.** "Automated scanning reports of any kind" is out of scope on the programme. A hostname is worth reading about there, never pointing a tool at. Any request to gitlab.com needs a test account with a @wearehackerone.com alias, and DoS is never testable on gitlab.com.
- **Every mattermost row, if one existed.** The domain is excluded, so all 886 names are untestable on this programme. The payable surface is the server and the 13 bundled plugins, installed locally - which is a different lane with a different asset list, not this one.
- **Every shopify row.** Until the 24-asset list is read, no shopify.com subdomain can be called in scope. The one named non-host asset the estate holds, `supplier-portal.shopifycloud.com`, carries no bounty and no submission.
- **All aiven rows except the five named hosts.** The estate holds 143 aiven.io names; 138 of them are not named assets, and three (`video`, `uptime`, `aquarium`) are named as out. `identity.aiven.io`, `iam.aiven.io`, `internal.aiven.io` and `atlas.internal.aiven.io` are the most interesting names in the set and the least usable: excluded, and an internal name on a certificate is not a target.

---

## 5. What would move this number tomorrow

1. **Commit the fetcher and its output.** `scripts/zt_fetch.py` is not in the repo, so the 06:10 job fails at its guard and no hostname is ever stored. Until that is fixed the daily number is 2,431 pulled and 0 nameable, whatever else improves.
2. **Point the fetcher at scope patterns, not roots.** 886 of the 2,039 subdomains belong to a domain the programme excludes, and 200 of shopify's 200 live names are noise. Filtering by each programme's own asset patterns would cut the haul by roughly two thirds and lose no eligible asset.
3. **Give the radar an asset row.** The radar sends programme and CVE alerts (1,388 sent, 0 opened) and cannot produce an asset; this file produces assets and has no sender. One board that emits "new host + programme + in-scope verdict + class" is the join that is missing, and this file is its first hand-built copy.

---

## Sources

- `_shared/FETCH-LOG.md`, `_shared/FETCH-TARGETS.md`, `.github/workflows/fetch.yml` (Tawffik/bounty-targets, read 2026-12-06)
- `radar-data/board.json`, generated 2026-12-05T21:14+02:00 (Tawffik/radar-data)
- `VulnRadar/data/monitor/<domain>/` and `output/monitor_summary.md`, run 2026-12-05T23:18Z
- Scope records in the estate: `programmes/aiven/SCOPE.md`, `programmes/gitlab/scope.md`, `programmes/mattermost/scope.md`, `programmes/shopify/scope.md`, `programmes/vercel/SCOPE.md`, `programmes/superdrug/00-brief/PROGRAMME.md` and `OUT-OF-SCOPE.md`
- Live policy text read today: hackerone.com/gitlab (Scope and Out of scope sections, 2026-12-06)
- Passive certificate-transparency read for vercel.com and gitlab.com, 2026-12-06 (api.certspotter.com, no request to any target)
- `superdrug-bounty/01-recon/hosts/*.md` for what `api` and `app.superdrug.com` actually run
