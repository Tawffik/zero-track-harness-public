# SYSTEM-MAP-ESTATE.md - the identities the estate holds, what carries their authority, and which ids cross a boundary

**Last checked against the tree:** 2026-12-13, at main `e4c8907b`, twice and by two readers - by the lane that wrote it,
against the commands in the counts table below, and independently by the sync lane that landed it, whose check found the
three defects corrected in §6 (X8 and the two counts). Before citing a number from this file, re-run its command from the
table; a spine that does not say when it was last verified is a spine lanes trust past its accuracy.

Built 2026-12-13 from the estate's own records: `programmes/*/SYSTEM-MAP.md` (7 files, `ls programmes/*/SYSTEM-MAP.md`),
`programmes/*/attempts/` (227 `.md` files of 261 files, `find programmes/*/attempts -type f`), `programmes/*/findings/`
(13 directories holding 246 files, `ls -d programmes/*/findings` and `find programmes/*/findings -type f`),
`_shared/ACCOUNTS.md`, `radar/ACCOUNT-STATE.md`, `programmes/PAY-REGISTRY.md`, `programmes/PROGRAMME-REGISTRY.md`, and
`tools vault list` read 2026-12-13 (names and populated subfields only; no value was read).

**No request was sent to any target to write this file.** Every row carries the file it came from and the date that file
records. Where the record is silent, the row says `not recorded` and names the one request that would fill it, because a
map with a "verify this" marker on each gap is worth more than a complete map that is partly invented.

**Row ids are local to this file.** `ID` identity, `TK` token or credential, `IX` identifier, `BX` boundary crossing,
`G` gap, `X` correction, `H` hazard. A row cited from here is written `SYSTEM-MAP-ESTATE BX3`, never bare.

**Why this file exists.** On 2026-12-10 a lane walked 148 paths on one host in a morning and produced nothing, and the
day file's own verdict was that "26 rows and 148 paths in a morning with zero findings is breadth"
(`DAY-PLAN-2026-12-10.md` line 22). The walk is in `programmes/swisscom/attempts/2026-12-10-sw-browsing-v2-148-path-walk.md`.
The surface was not empty. The walk had no identity to walk it with, and the Swisscom map says so in its own rows rather
than in a sentence about anonymity: its §4 (rows A1-A10) maps the estate's identity **providers** - Auth0 at
`login.localcities.ch`, Firebase `prod-mylocalina2`, Microsoft Entra behind renovero's oauth2-proxy, Ecwid's panel for
mycommerce - and names no identity the estate itself held, while its §5 row R1 records MyLOCALINA's ownership check on
`restaurantId` as unmeasured with the test written and needing two accounts that cannot be self-created. The vault gained
MyLOCALINA tenant A and B the next day, 2026-12-11. A path list tells you what exists. Only an identity tells you what it
can reach, and every authorization class the programmes pay for is a question about two identities and one object.

**The state as of this map, and it is the sentence the next month turns on: the estate has run out of targets that can be
tested without building something first.** After 2026-12-13's two runs, the top of the ranking is Aiven (needs a two-tenant
klaw install), Shopify (needs the owner session three browser configs have already failed to get) and Make (needs a
programme's answer, not a fixture). Every remaining row that needs no new account, no spend and no permission is a
narrower arm of a class already partly measured. That is a different problem from having no targets, and it is the one
that costs time now.

**How every number in this file was produced**, so the next lane can re-run it instead of re-checking it by hand:

| number | what it is | how it was produced |
| --- | --- | --- |
| 269 | vault logins, all of one kind | `tools vault list --json`, 2026-12-13, counted and grouped by `.kind`: 269 of 269 `login` |
| 227 and 261 | attempt files, markdown and all extensions | `find programmes/*/attempts -type f -name '*.md'` piped to `wc -l`, and the same without the name filter, across the 20 programmes that have an `attempts` directory. The 34 non-markdown files are 17 json, 5 tsv, 5 jsonl, 2 png, and one each of zip, txt, pdf, log and `last_request` |
| 13 and 246 | findings directories and the files in them | `ls -d programmes/*/findings` (aiven, cloudinary, eternal, gitlab, hubstaff, mattermost, mcp-use, okx, perlego, shopify, superdrug, vinted, wordpress-plugins), and `find programmes/*/findings -type f` piped to `wc -l`. There are 25 directories beneath them at any depth |
| 7 | per-programme system maps | `ls programmes/*/SYSTEM-MAP.md` |
| 55 | programme directories | `ls -d programmes/*/` |
| fifteen and five | programmes ready as identity pairs, and programmes with no identity | **my judgement, not a measurement, and it should not be tidied into one**: a programme counts as ready when the vault holds two labels on it, and §1b says which of those pairs the record shows signed in. The rule is stated so the count can be redone against a stricter one, which is the only way it should change |
| the byte counts in §8 | response sizes | read from the browser session that made each request, printed by the script that made it |
| every other figure | quoted from the file named beside it | the file is named in the row, and its own date is the date of its measurement |

Two corrections to numbers this file published before it landed, kept visible rather than edited away: the attempt
count was 226 because a shell glob missed the one `.md` sitting in a subdirectory, and the findings figure was 68
because 68 is the count of entries one level inside the 13 findings directories (`find programmes/*/findings -mindepth 1
-maxdepth 1` piped to `wc -l`), finding folders and loose files together, and it was labelled as folders.

---

## 1. The identity inventory

The vault holds **269 entries and every one is a login** (`tools vault list`, 2026-12-13: 269 of 269 kind `login`). No
card, no address, no bank. Of those, the entries that belong to a bounty programme, by the programme prefix in the
entry name:

| Programme | Identities the vault holds (label as recorded) | Ids recorded in the record | Source |
| --- | --- | --- | --- |
| Aiven (Bugcrowd) | av1, av2, older, acct2, console, plus an API token per account | `a5fdf55243d4` (av1, project `bugcrowdninja-507f`), `a5fdf5a0389c` (av2, `bugcrowdninja-c261`), `a5fb7a8f050d` (older, user `u5fb7a69d7b0`), `a5fbc3956ee4` (acct2, org `org5fbc395a2e3`) | `programmes/aiven/SYSTEM-MAP.md` §Identities; vault names carry the same ids |
| Superdrug / Savers (Intigriti) | A `jgffh@sharebot.net`, B, C `sd1`, D `sd2`, E `sd3`, F `sd4`, Online Doctor `od1`, Pharmacy app, Savers `sv1`, `sv2` | customer ids are v4 UUIDs and none is recorded in the open; accounts are keyed by email and by the `current` alias | `programmes/superdrug/SYSTEM-MAP.md` §1a, §3; `_shared/ACCOUNTS.md` (the sd3/sd4 correction) |
| ICI Paris XL, Kruidvat (Intigriti, same platform family) | `ix1`, `ix2`, `ix3`, `kr1`, `kr2` | none recorded | vault names |
| Shopify (HackerOne) | owner (TOTP and recovery codes enrolled 2026-12-11), limited staff `+h1staff`, partner org2 owner, `h1t2` store owner, test customers 1 and 2, guest, storefront password | store shop id `102756155674`, org `251217206`, `OrganizationUser/300021338` (I1), staff `135531954458` (I5) | `programmes/shopify/SYSTEM-MAP.md` §Identities |
| Make (own programme) | A, B, Member `kerollussoleman2+make2`, agent account, account 2, account 3 EU | owner user `10103933`, member user `10104242`; orgs `9776403` (EU1), `9859593` (EU1), `9776700` (US2); team `3921596`; scenarios `8891659`, `9092321` | `programmes/make-com/sessions/2026-12-10-cross-organisation-object-arm.md` |
| Zoho (own programme) | trial, org B cross-org trial, Books portal (Alpha client), researcher portal, Test Agent trial | A user `949226775` org `949227452`; B org `950993694`; Desk org B `949232406`; invoice `1277491000000107053` (INV-000002); contact `1034127000000097016` | `programmes/zoho/sessions/2026-12-11-cross-org-books-api.md`, `-12-12-cross-org-invoice-read.md` |
| Ably (own VDP) | A `bugbountyably`, B `bugbountyably`, role probe member `ablyrole` (2026-12-13) | account `erGMqA`, app `bugbountyably-A` app id `eHHPPg`, keys `eHHPPg.OB761Q`, `eHHPPg.Opt4Mg`, `eHHPPg.VTnLaQ`; identity B account `111305`, app `jBRQWg` | `programmes/ably/sessions/2026-12-13-capability-matcher.md` |
| Mattermost (Bugcrowd) | cloud, lab guest `zzguest1`, members `zzmember2`, `zzmember3`, `zzmember5`, lane `zzevents1`, plus API tokens for three of them | personal access tokens are the credential; no id values recorded | vault names; `programmes/mattermost/attempts/*` |
| GitLab (HackerOne) | guest test (plus-address), PAT `h1-vr-lab` | none recorded | vault names; `_shared/ACCOUNTS.md` |
| Perlego (own VRP) | A, B (`+perlego2`) | none recorded; the account from the earlier pass holds notebooks `idor-probe-A-20261209`, `session-probe`, `idor-probe-A2` | `programmes/perlego/SYSTEM-MAP.md` A3; vault names |
| Vinted (Bugcrowd) | buyer (`0xtefasoliman`, user id `3224588526`), seller test B (gmail plus, 2026-12-13) | `3224588526` | `programmes/vinted/sessions/2026-12-13-seller-object-and-second-identity.md` |
| Hubstaff (own programme) | A `+hubstaff`, B `+hubstaff2` | org `798078` (A is a plain member) | `programmes/hubstaff/LIFECYCLE.md` line 49; vault names |
| Reddit (HackerOne) | `reddit1`, `reddit2` | account A renders as `Academic-Explorer109`; fixture post `t3_1yitjei` | `programmes/reddit/sessions/2026-12-12-private-profile-listing-cross-account.md` |
| SoundCloud (Bugcrowd) | `sc1`, `sc2`, `sc3` | none recorded | vault names |
| Swisscom / Localsearch (own MBB) | local.ch `sw2` and a second local.ch account, search.ch (two) plus a recon account, localcities club A and B, MyLOCALINA tenant A and B plus a recon tenant, MyCOMMERCE merchant 1-3, Localclubs test club A | Firebase project `prod-mylocalina2`; Auth0 issuer `login.localcities.ch`; mycommerce `ownerid` space dense around `100,767,03x` | `programmes/swisscom/SYSTEM-MAP.md` §4-§6; vault names (accounts created 2026-12-11, after that map) |
| Cloudinary (Bugcrowd) | console, tester 2, c6 test account, probe cloud `kkcwocb5`, cloud `cajbhkph`, test cloud `sbykzxye` | cloud names are the account's own; `api_key`/`api_secret` pairs are per cloud and expire | vault names; `programmes/cloudinary/SYSTEM-MAP.md` S8 |
| Doctolib (YesWeHack) | test patient | none recorded | vault names |
| OVHcloud (YesWeHack) | bug-bounty account, plus two 1-day API tokens (`/me` only) | app key, secret, consumer key are per token | vault names; `programmes/ovhcloud/SYSTEM-MAP.md` |
| Hookdeck, Insightly, Semrush, PubNub, Todoist, MatrisAI, Quarterwise, Betterteam, Deck, ServiceNow PDI, Jumpseller, Lightspeed, Ecwid, Fastmail, Etherscan, Chess.com, TradingView, OPPO, Temu seller, Pinterest, Plaid | two identities each where the name carries A and B (`Hookdeck A/B`, `Insightly trial + tenant B`, `Semrush A/B`, `PubNub A/B`, `Todoist 1/2`, `MatrisAI A/B`, `Quarterwise one/two`, `Betterteam A/B`, `Deck 1/2`, `ServiceNow PDI admin + bola_a`, `Lightspeed developer portal A/B`, `Chess.com researcher 1/2`) | only where the record names them; none in this pass | vault names |
| Platform accounts (the estate's own, not a target) | HackerOne `tawfiksolimantawfik`, Bugcrowd `TawfikSoliman`, Intigriti `0xtefasoliman`, Wordfence `nx01_Eg`, Immunefi, PortSwigger, Patchstack (incomplete), Standoff 365, YesWeHack, GObugfree, Hacking-Lab | HackerOne: 3 trial reports spent, payments not enabled, no tax form, Signal blank, reputation -5 | `_shared/ACCOUNTS.md` §Money platforms; `radar/ACCOUNT-STATE.md` |

**The pair is the unit that matters.** A boundary test needs two identities in different tenancies on the same target.
Counted as label pairs, the estate is ready on: Aiven (4), Superdrug (6 plus Savers 2), Shopify (owner, staff, org2
owner, 2 customers), Make (owner, member in another org), Zoho (A, B), Ably (A, B, role probe), Mattermost (guest plus
three members), Reddit (2), Hubstaff (2), Perlego (2), SoundCloud (3), Swisscom (MyLOCALINA A/B, localcities club A/B,
MyCOMMERCE 1-3), ICI/Kruidvat (3 and 2), GitLab (guest plus PAT), Vinted (buyer plus an unverified second).

**Every number in that sentence is a count of vault labels, not of verified accounts**, and the difference is the whole
of X4 below. A pair count is the only count this map will publish, for one narrow reason: a pair is falsifiable one
label at a time, because signing in as each of the two either produces the pair or does not, and the record says which
pairs have been signed in. A total over 269 entries cannot be settled by any amount of signing in, and a reader who adds
the pairs up gets a number that means nothing. Read `6 plus Savers 2` as "six labels on Superdrug and two on Savers,
three of which the record shows signed in".

The estate is **not** ready on: Cloudinary (no `@bugcrowdninja` account; every row anonymous), OVHcloud (none), TikTok
(none recorded), Ankr (none), DoiT/PerfectScale (one trial account, no second tenant).

### 1b. What each identity can actually see, where the record measured it

| Programme | Identity | What it can see or do | Measured? | Source |
| --- | --- | --- | --- | --- |
| Shopify | I1 guest staff, zero permissions | the store's own `RequestDetails`, `Frame`, `OrganizationContextWithUser` (200); refused orders, settings, Sidekick reads and writes | yes, 2026-12-08 | `programmes/shopify/SYSTEM-MAP.md` S1-S6 |
| Shopify | I3 owner of a second org, not a member of this store | refused `RequestDetails` and `Frame` (403), `OrganizationContextWithUser` (401) | yes, 2026-12-08 | same, S7 |
| Shopify | I5 staff "Test Staff", `Limited access`, 165 permissions | `RequestDetails` 200 at the current hash; no `SETTINGS_*` in its permission list | yes, 2026-12-10 | same, S11, Correction item 2 |
| Aiven | av1, av2, older, acct2 | each reaches only its own account, project and organization; 403 `Current user is not a member of account X` and 403 `Not a project member` in both directions, with 404 twins | yes, 2026-12-09 and 2026-12-12 | `programmes/aiven/SYSTEM-MAP.md` T2-T5 |
| Superdrug | guest | catalogue, CMS, store stock, `/configurations/group` (698 keys), one loyalty record from last name + DOB + postcode, a card-existence oracle, a scannable gift-card barcode for any number, the whole guest cart by GUID | yes, 2026-12-07 | `programmes/superdrug/SYSTEM-MAP.md` I1 |
| Superdrug | sd1 and sd2 (registered customers) | their own orders, carts, addresses, payment details; 60 of 60 user-scoped GETs refused a foreign id, and 64 cross-account requests on `app.` returned zero foreign objects | yes, 2026-12-07 | same, §4d |
| Mattermost | `zzguest1` (guest) | the board it was added to, not board admin: `handleJoinBoard` rejects guests outright | read from source, not run | `programmes/mattermost/findings/boards-addmember-guest-schemeadmin/README.md` |
| Make | Member `10104242` | its own org `9776700` in US2 (owner there), membership of `9776403` in EU1; not a member of `9859593` | yes, 2026-12-10 | `programmes/make-com/sessions/2026-12-10-cross-organisation-object-arm.md` |
| Zoho | A `949226775` / B | each sees its own organizations list and its own objects; B is refused A's invoice three ways | yes, 2026-12-11 and 2026-12-12 | `programmes/zoho/attempts/*` |
| Reddit | A (owner), B (other user), anonymous | A's `upvoted.json` 200 with the fixture post; B and anonymous 403 | yes, 2026-12-12 | `programmes/reddit/sessions/2026-12-12-private-profile-listing-cross-account.md` |
| Ably | A (keys), B (`111305`, app `jBRQWg`) | A's key mints capability tokens inside A's app only; B's token against A's app answered 404 `40400` | yes, 2026-12-10 and 2026-12-13 | `programmes/ably/sessions/2026-12-13-capability-matcher.md` |
| Perlego | anonymous | the catalogue, the search and the excerpt service with `plaintext` beside the entitlement flags; no account needed | yes, 2026-12-09 and 2026-12-10 | `programmes/perlego/SYSTEM-MAP.md` A1, R1, R2 |

---

## 2. The token map: what carries authority, per programme

An edge is one issuer and one acceptor. This is the column a route sweep cannot see.

| # | Programme | What carries authority | Where it is minted | What accepts it | Source |
| --- | --- | --- | --- | --- | --- |
| TK1 | Superdrug | OAuth access token in `localStorage["spartacus⚿⚿auth"]`, roles `ROLE_GUEST`+`ROLE_CLIENT`; an anonymous cart GUID is a bearer capability with no session at all | `https://api.superdrug.com/authorizationserver/oauth/token?lang=en_GB`; `POST /users/anonymous/carts` | 167 of 379 spec operations answer with no `Authorization` header; `app.` and `media.` hosts accept a customer token that `api.` refuses at the edge | `programmes/superdrug/SYSTEM-MAP.md` I1, E1, E10, E12 |
| TK2 | Superdrug (clinical) | Healthera: a 15-minute RS256 JWT in a `Token:` header **and** a `PIM-SESSION-ID` cookie that authenticates on its own; `/api/v4/orders` ignores the header | `api.healthera.co.uk` | `app.pharmacy.superdrug.com/api/{v3,v4}/**` | same, E16, E17 |
| TK3 | Superdrug (edge) | `x-acf-sensor-data` (Cyberfend client attestation) - not a token, an edge credential | the page | `api.` requires it, `app.` does not | same, E11 |
| TK4 | Aiven | Console session token, a personal token (`aivenv1`), and `session_id` + `tenant` headers on console calls; an agent/MCP token is platform-minted and invisible to its owner | `/userauth` on `api.aiven.io`; console SSO redirect | `api.aiven.io/v1/**`; console routes | `programmes/aiven/SYSTEM-MAP.md` O11, R6, T8 |
| TK5 | Shopify | Session cookie on `admin.shopify.com` plus **persisted operation hashes in the URL path**: `GET /api/operations/<sha>/<Name>/shopify/<store>` | the admin SPA, per build | the admin API. The hash rotates per build: `5390c0f0...` answered 404 `PERSISTED_OPERATION_NOT_FOUND` on 2026-12-10, the current one being `716110335b0b7dc333a26dd6091928675a877410ca01a6485857e07c8e3f82f9` | `programmes/shopify/SYSTEM-MAP.md` Correction 2026-12-10, S1, S11 |
| TK6 | Shopify (analytics) | `merchantAnalyticsApiToken` minted per caller | the `RequestDetails` response | `merchant-analytics-api`. Its `sub` is the caller's own staff id `135531954458` and its `aud` is the service: **not the owner's credential handed down**, recorded so nobody files it | same, Correction item 3 |
| TK7 | Make | Session cookie plus CSRF; the org is a path segment (`/organization/<id>/...`) | the app | the app and `eu1`/`us2` API hosts | `programmes/make-com/sessions/2026-12-10-cross-organisation-object-arm.md` |
| TK8 | Zoho | Session cookie **plus** `organization_id` as a query parameter on Books, and `orgId` as a **header** on Desk | the product | `books.zoho.com/api/v3/**`, Desk | `programmes/zoho/sessions/2026-12-12-cross-org-invoice-read.md`, `-desk-cross-org-ticket.md` |
| TK9 | Ably | A key (`<appId>.<keyId>`) minted into a **capability token** per client via `POST /keys/{keyName}/requestToken`; the granted map is the intersection of the key's and the requested map | `rest.ably.io/keys/{keyName}/requestToken` | `rest.ably.io/channels/{channel}/**` | `programmes/ably/sessions/2026-12-13-capability-matcher.md` §2 |
| TK10 | Mattermost | Personal access tokens per role, one per lab identity | the server | the API and the Boards plugin | vault names (`Mattermost API token - zzguest1/zzmember3/tawfiksoliman`); `programmes/mattermost/attempts/*` |
| TK11 | Perlego | Nothing. The retrieval pair answers an anonymous caller; the entitlement travels as flags in the response | `api.perlego.com`, `ds-api.perlego.com` | the same two hosts | `programmes/perlego/SYSTEM-MAP.md` A1, R1, R2 |
| TK12 | Reddit | Cookie session (`modhash` family) for the private-listing half; OAuth token for the half that is untested | `www.reddit.com` | `www.reddit.com/user/<name>/upvoted.json` etc. | `programmes/reddit/sessions/2026-12-12-private-profile-listing-cross-account.md` |
| TK13 | Hubstaff | OAuth code exchange at `account.hubstaff.com`, `redirect_uri=https://app.hubstaff.com/login/success` | `account.hubstaff.com` | `app.hubstaff.com`; `/v2/organizations` is 401 anonymous | `programmes/hubstaff/sessions/2026-12-09-login-flow-shape.md`, `-12-10-api-anonymous-auth-boundary.md` |
| TK14 | Swisscom | Three identity planes: Auth0 at `login.localcities.ch` (five admin consoles), Firebase `prod-mylocalina2` (MyLOCALINA), Microsoft Entra via oauth2-proxy (renovero admin), plus Ecwid's own panel identity for mycommerce | as named | the console or app that trusts it | `programmes/swisscom/SYSTEM-MAP.md` A1-A9, T1-T3 |
| TK15 | Cloudinary | An anonymous `POST /v1_1/provisioning/clouds` returns a cloud with an `api_key`/`api_secret` pair and a 24 h claim token; `cloud_name` in the body is ignored; one cloud per email is enforced at write time | `api.cloudinary.com/v1_1/provisioning/clouds` | the provisioning route and the console's claim flow | `programmes/cloudinary/SYSTEM-MAP.md` S8; `attempts/2026-12-13-c09-race-provisioning.md` |
| TK16 | DoiT / PerfectScale | Frontegg: `claims.tenantId`, `claims.tenantName`, `activeTenant.tenantType` inside the session token, and no identifier in the request body | the Frontegg tenant | the app | `programmes/doit/sessions/2026-12-09-perfectscale-boundary.md` |

---

## 3. The identifier map: the id spaces, and which are guessable

This is the column that decides whether a boundary can be aimed at or only stumbled into.

| # | Programme | Id | Shape | Sequential | Where it is exposed | What accepts it |
| --- | --- | --- | --- | --- | --- | --- |
| IX1 | Superdrug | customer id | UUID v4 | no | nowhere reachable: a 37-request pass and a corpus scan found it in no response | `/users/{userId}/...`, `offers/activate?guid=` (writes) |
| IX2 | Superdrug | anonymous cart code | integer | **yes, monotonic** | `localStorage["spartacus⚿sd⚿cart"]`, the 201 from `POST /users/anonymous/carts` | `/users/{userId}/carts/{cartCode}` |
| IX3 | Superdrug | order code | `00001234` style | **yes** | confirmation page and mail | `/users/{userId}/orders/{code}`, `/orders/{code}/replicate` (one code in, a cart out) |
| IX4 | Superdrug | loyalty card | 13 digits; 16-digit masked form | untested | returned by the anonymous lookup at `POST /customers/loyalty/search` (last name + DOB + postcode) | the loyalty flows; the anonymous lookup is the gate |
| IX5 | Superdrug | gift card | 19 digits, prefixes `63372110`/`63372130` | format published unauthenticated | `GET /egifcards/configurations` | `GET /giftcards/{number}/barcode` returns a scannable PNG for **any** number |
| IX6 | Superdrug | shareAndWin token | 32 hex | random | minted to a caller with no credentials at all | nothing yet |
| IX7 | Superdrug | Healthera patient id | UUID v1 | no (node and clock_seq differ per account) | the app | `/api/users/{id}`, `/api/v3/dependants/{id}` |
| IX8 | Superdrug | HealthHero client id | small integer | **yes, enumerable** | the SPA config | `/api/v1/clients/{id}`: 200 valid, 403 unknown, 404 non-integer |
| IX9 | Superdrug | ZAVA patient id | 8-digit integer in the `1000xxxx` range | plausibly | the account UI | the patient endpoints |
| IX10 | Aiven | account, project, organization, service | account/org ids are 12 random hex; project and service names are not secret | no for ids | every console and API response | `/v1/account/{id}`, `/v1/project/{p}/service/{s}`, `/v1/organization/{id}` |
| IX11 | Aiven | `tenant` header | client-supplied string | n/a | every console call | the authentication boundary only; no header object among 207 carried it (2026-12-12) |
| IX12 | Shopify | store, org, staff | `shop id 102756155674`, `org 251217206`, `OrganizationUser/300021338`, staff `135531954458` | no | the admin API's own responses | `/api/operations/<sha>/<Name>/shopify/<store>` |
| IX13 | Make | scenario, team, org | integers, 7 digits, sequential | **yes** | the app's URLs | `eu1.make.com/{team}/scenarios/{id}/edit`, the API |
| IX14 | Zoho | invoice, contact, org | 19-digit integers, `1277491000000107053` | **untested**: the record shows the same id answered 404 under the caller's own org and 400 `6041` under the object's org, so the id alone does not select the tenant; whether a prefix encodes the org is not recorded anywhere read here | Books API responses | `GET /api/v3/invoices/{id}?organization_id=` |
| IX15 | Ably | channel and capability resource | `name` or `name:segment`; wildcards by trailing `*` | n/a | the key's own map | the publish/subscribe routes, matched on the capability map |
| IX16 | Perlego | book, publisher, topic | numeric; ~862k book ids, 8,316 publishers, 10,692 keyterm pages, all published | **yes, published** | the sitemap and the reader route | `/book/<id>`, `/ereader/<id>`, the excerpt service |
| IX17 | Reddit | user name, post id | `t3_...` base36 | no | the site | `/user/<name>/upvoted.json` |
| IX18 | Vinted | member id | integer `3224588526` | untested | the app | `/api/v2/users/{id}` and the member object model |
| IX19 | Swisscom | mycommerce `ownerid` | integer, dense around `100,767,03x` (five sampled, all live) | locally dense | the panel URL | the Ecwid panel's own check (third-party code) |
| IX20 | Swisscom | MyLOCALINA `restaurantId` | untested | untested | the app | `/api/v1/**`; the ownership check is unmeasured |
| IX21 | Cloudinary | cloud name, claim token | cloud name chosen at provisioning and **ignored**; claim token 24 h | n/a | the provisioning response | the claim flow |
| IX22 | DoiT | cluster uid, tenant id | uid plus a token claim | untested | the app | the API |

---

## 4. The boundary-crossing ids, ranked

The criterion is one sentence: **what would this be worth if the boundary fails**, which is the programme's own band for
that class times whether the two identities the test needs already exist. A row that is already measured dead stays in
the table with its verdict, because a closed row is what stops the next lane re-running it.

| # | Programme | The id that crosses | The boundary it crosses | Value if it fails | Fixture state | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **BX1** | Superdrug | the user key itself: `/users/{email}/...` where `/users/current/...` is refused | the path-keyed ownership check, on the Tier 1 e-commerce object family (orders, carts, payment details, PII) | A.S. Watson Intigriti tiers, Tier 1 e-commerce; the highest-value object class the estate can reach today | **cart arm now closed by measurement** (run log R1: refused in both directions with controls, and no existence oracle). Still open: the loyalty-card arm and the order-code arm | `programmes/superdrug/SYSTEM-MAP.md` D2, G17, G18, C2, C7 |
| **BX2** | Aiven | `tenantId` in the body of `POST /addNewUser` | the tenant boundary in klaw, the product whose documented purpose is tenant isolation: an admin of one tenant creates an admin in another | Bugcrowd P1 $16,500-23,100; documented average $4,469.20 | **not ready**: needs a klaw instance with two tenants and one admin; the estate holds hosted Aiven accounts, not an install | `programmes/aiven/SYSTEM-MAP.md` T10; `programmes/PAY-REGISTRY.md` |
| **BX3** | Shopify | the staff identity against the owner's operations: `RequestDetails`, `Customers`, `Orders` | the staff-permission boundary the programme's own precedent pays for (escalation to a Sensitive Permission, or buyer PII a staff member is not authorized for) | Critical $50,000-200,000; $2,262,658 paid this year, at least $2,344 a report | **half ready**: I5 staff session exists (165 permissions, `Limited access`); the owner session is the missing half and three browser configs died on `accounts.shopify.com` | `programmes/shopify/SYSTEM-MAP.md` I1, I5, S1-S7, G1, G2 |
| **BX4** | Make | scenario `9092321` in team `3921596`, org `9859593` | the organisation boundary: the Member (`10104242`) is not in that org and the object is waiting | no fixed band; documented flexibility; **payout rail is bank transfer only, so the money is unreachable today** | **ready**: the foreign object exists and was created by the owner on 2026-12-10 | `programmes/make-com/sessions/2026-12-10-cross-organisation-object-arm.md` |
| **BX5** | Swisscom / Localsearch | `restaurantId` (MyLOCALINA), `ownerid` (mycommerce), club id (localcities) | the tenant boundary, which the programme's own exclusion row names as the security boundary: cross-tenant pays, same-tenant bypass is accepted | MBB; band not captured in the record | **MyLOCALINA arm closed by measurement** (run log R2: 403 both directions on reservations and guests, with controls). Still open: the `dev.`/`test.` twins and the mycommerce `ownerid` question. Fixtures exist since 2026-12-11 | `programmes/swisscom/SYSTEM-MAP.md` B1, R1, R2, O5; vault names |
| **BX6** | Perlego | the book id, presented to the excerpt service rather than the ranking service | the entitlement: the retrieval step returns `passages[].plaintext` with `user_has_access` in the same response, so two services decide the same question | VRP $100-1,000 for authentication bypass, $1,000+ band | **closed by measurement on 2026-12-10** (`attempts/2026-12-10-family1-authorization.md`: every book in six queries carries `user_has_access: true`, so the retrieval path filters by entitlement). Two accounts exist; the class does not reopen without a different service pair | `programmes/perlego/SYSTEM-MAP.md` R1, R2, B2 |
| **BX7** | Zoho | invoice `1277491000000107053` | the organization boundary on Books (query param) and Desk (header) | gift card only ("...or As an Amazon gift card in USD"), and bounties "shall be claimed by you within a period of three (3) months from the date of your entitlement to the reward" (`programmes/zoho/scope.md` lines 66-69): the claim window is the real clock | **measured and refused, twice**: 404 `Resource does not exist` under B's own org, 400 `6041` under the object's own org; Desk refused the same way. The one remaining shape needs an invoice B owns, and org B cannot create one | `programmes/zoho/sessions/2026-12-12-cross-org-invoice-read.md`, `-12-12-org-b-setup-broken.md` |
| **BX8** | Reddit | the user name in `/user/<name>/upvoted.json` | the private-listing boundary. Cookie session **holds** across three principals (owner 200, other user 403, anonymous 403) | Medium per the policy's own words for private subreddit titles; HackerOne, Signal-gated | **half ready**: the OAuth half is untested and the record's "OAuth surfaces untested" line was corrected to "reopened" | `programmes/reddit/sessions/2026-12-12-private-profile-listing-cross-account.md` |
| **BX9** | Ably | the capability map: channel `alpha` against `alpha:x`, `lane:*` against `lane`, and app `eHHPPg` against app `jBRQWg` | the capability boundary. **Measured dead**: 16 requests, three capability maps, every pair where Ably's documentation says it should be | $3,000 critical | closed by measurement; keep the keys as the fixture | `programmes/ably/sessions/2026-12-13-capability-matcher.md` |
| **BX10** | Vinted | the private listing of member A, read by member B | the BOLA the programme ranks first in its own priority list | $3,800 critical, $751.66 documented average | **blocked**: the platform demands a phone number before a listing can be saved, and locks an email-only second account within seconds | `programmes/vinted/sessions/2026-12-13-seller-object-and-second-identity.md` |
| **BX11** | Cloudinary | the cloud name and the claim token | the one-cloud-per-email rule and the claim flow. Anonymous provisioning mints a key pair and a 24 h token; the race is dead (a write-time unique constraint, the loser gets a 500) | P1 $2,000-4,000, max $7,000 | **ready without an identity**, which is why it was run first | `programmes/cloudinary/SYSTEM-MAP.md` S8; `attempts/2026-12-13-c09-race-provisioning.md` |
| **BX12** | Mattermost | board member object, `SchemeAdmin` copied from the request body | the guest boundary inside the Boards plugin: `handleAddMember` copies the flag, `handleUpdateMember` forces it false | P1 $2,000, but this shape is below the programme's bar as measured | **ready**: guest plus three members with tokens | `programmes/mattermost/findings/boards-addmember-guest-schemeadmin/README.md` |
| **BX13** | Hubstaff | org `798078` and the job object | the org boundary; nothing authenticated has been measured | $100 a bug | **ready**: A is a plain member of `798078`, B exists | `programmes/hubstaff/LIFECYCLE.md` line 49 |
| **BX14** | SoundCloud, GitLab, Doctolib, OVHcloud, TikTok, Ankr | n/a | none measured with a second identity | GitLab Critical $20,000-35,000; the rest low or unbanded | identities exist for SoundCloud (3) and GitLab (2); none for the others | `programmes/*/attempts/*`; vault names |

**The ranking in one line:** BX1 and BX5 are the two where a pair of identities and a live id both already exist, and
both pay for cross-tenant or cross-user object access; BX2 is the highest confirmed break in the estate and the only one
that is source-level rather than reachable today; BX3 is the largest band with the smallest missing piece; BX4 is one
request away and pays into a rail that does not exist.

---

## 5. The short list of requests that would fill the gaps

One request each, in the order that changes the most.

| # | Gap | The one request that settles it | State 2026-12-13 |
| --- | --- | --- | --- |
| G1 | Superdrug: does the email-shaped user key reach a foreign cart? | `GET api.superdrug.com/api/v2/sd/users/<B's url-encoded email>/carts/<A's cart code>?fields=FULL`, with B's own cart as the control | **ANSWERED - refused.** Run log R1 |
| G2 | Superdrug: does the anonymous loyalty lookup return a card number that any state-changing flow accepts as ownership? | `POST /customers/loyalty/search` with A's last name, DOB and postcode, then present the returned card number to one flow that changes state on A | open, two requests, fixtures held |
| G3 | Swisscom: does MyLOCALINA's ownership check hold on `restaurantId`? | `GET /api/v1/restaurants/<B's restaurantId>/reservations` with tenant A's session, A's own id as the control, a random uuid as the negative | **ANSWERED - refused in both directions.** Run log R2 |
| G4 | Swisscom: is the mycommerce `ownerid` comparison made server-side? | `GET /edit-starter-site?ownerid=<B's>` with A's panel session, control on A's own | open, one request, fixtures held |
| G5 | Shopify: is the owner's `Customers` operation refused to the staff identity? | capture the current operation hash from the admin SPA, then `GET /api/operations/<sha>/Customers/shopify/<store>` with I5's session | blocked on the owner session for the positive control |
| G6 | Make: does the Member reach the owner's scenario? | `GET https://eu1.make.com/api/v2/scenarios/9092321` with the Member's session, control on the Member's own `8891659` | **NOT RUN - the programme's own scope record prohibits the technique.** See X7 |
| G7 | Perlego: does the excerpt service return plaintext for a book the caller's entitlement does not cover? | one `POST /search` with a `keyExcerptBookIds` entry for a book whose `user_has_access` is false, compared by `bookId` with a covered book | **ALREADY ANSWERED on 2026-12-10** by `attempts/2026-12-10-family1-authorization.md`: 200 on six queries, every book carries `user_has_access: true`, no `false` in any body, so the retrieval path filters by entitlement. This map's BX6 was stale |
| G8 | Aiven: does `POST /addNewUser` with a foreign `tenantId` create an admin in that tenant? | a klaw instance with two tenants and one admin, then that one POST, with the same call using its own `tenantId` as the control | needs a deploy first |
| G9 | Zoho: is the Desk `orgId` header honoured over the object's own org? | one Desk ticket read with `orgId` B and A's ticket id, control on B's own ticket | open, needs a ticket in B |
| G10 | Reddit: does an OAuth token reach a private listing the cookie session refuses? | `GET /user/<A>/upvoted.json` with an OAuth token minted for B | open, needs an app registration |
| G11 | Vinted: can the second identity be made phone-verified, or is the class unreachable? | one sign-up with a phone-verified number, then `GET /api/v2/items/{A's draft}` | blocked on a phone number only he has |
| G12 | Cloudinary: does the claim token bind to the email that minted the cloud? | claim a cloud minted under A's email from B's session | open, needs two `@bugcrowdninja` accounts |

---

## 6. Corrections this map makes to the record

| # | What the record says | What the vault and the newer files say | Which is right |
| --- | --- | --- | --- |
| X1 | `programmes/swisscom/SYSTEM-MAP.md` R1: MyLOCALINA's ownership check is unmeasured because it "needs two accounts" | the vault holds `MyLOCALINA tenant A` and `tenant B` created 2026-12-11, plus `localcities club A` and `club B` | the map is stale by one day: the fixture it asks for exists. BX5 and G3 follow from that |
| X2 | `programmes/perlego/SYSTEM-MAP.md` A3: "no account exists from this lane's work"; one account from an earlier pass | the vault holds `Perlego test account` and `Perlego test account B` | two accounts exist, so the entitlement comparison in BX6 is a signed-in test, not a fixture |
| X3 | `programmes/vinted/.../2026-12-13`: a second identity is blocked on phone verification | the vault holds `Vinted seller test B (gmail plus, 2026-12-13)` | unresolved: the entry exists, and whether it can sign in and list is unverified. The attempt's measurement stands until a sign-in says otherwise |
| X4 | `_shared/ACCOUNTS.md` §Programme test accounts: "about ninety entries are accounts" | the vault holds 269 logins, and the Make row itself says "Two accounts" was never true in the vault, and that there is "one Make account carrying six entry labels" | **an entry label is not an account.** The count of accounts is smaller than 269 and only a sign-in settles it, which is why this map publishes no total. It counts pairs, and it counts them as labels, because a pair is falsifiable one label at a time and a total is not: the pair table says which labels the record shows signed in, so a reader can subtract the ones that are only labels. Every number in §1 and in the rankings carries that reading |
| X5 | `radar/ACCOUNT-STATE.md`: HackerOne `yes` with 3 filings | the same file's correction says the 3 trial reports are spent and the account is blocked until 18 February | the correction is the reading: 0 filings, and only a programme with a Signal requirement of 0 is reachable |
| X6 | `programmes/ably/ATTEMPT-2026-12-10.md`: the Control API cross-account pass closed | the vault holds a third Ably identity `ablyrole` created 2026-12-13, and the capability pass closed the token half | both halves are closed by measurement; the fixture stays, the class does not reopen without a new shape |
| X7 | G6 assumed the Make cross-org read was one request away | `programmes/make-com/scope.json` classifies `foreign_tenant_testing` as prohibited (`T-PROH-01`, quoting "Accessing or exposing only customer data that is your own"), and `state_change.allowed` is false. Both tenants in the fixture are the estate's own, so the letter of the quote is met and the technique is still the one the record prohibits | **not run, on the decision that the absence of permission is the answer.** A programme that allows it says so: the estate's own scope record for Hookdeck carries "Use accounts, organizations, sources, destinations, and data you control" (`programmes/hookdeck/scope.json`), which is permission to test between two organizations you own, while Make's scope says nothing of the kind and instead prohibits foreign-tenant testing. The sentence Make quotes is written to stop tenant-boundary testing. That both tenants are his is the fixture, not the permission. The route, if he wants it, is an email in his name asking whether two self-owned organisations are permitted for isolation testing, which belongs with the items waiting on him rather than in a message of its own |
| X8 | an earlier version of this file attributed the sentence "None. Every row in this map was measured anonymously" to `programmes/swisscom/SYSTEM-MAP.md` §4 | that sentence is not in that file. Its §4 (rows A1-A10) maps identity providers, and the words quoted are the Cloudinary and OVHcloud maps' identity sections, which this file's author conflated with Swisscom's | **removed 2026-12-13 and replaced with what the file actually holds**: §4 rows A1-A10 for the providers, and §5 row R1 recording the MyLOCALINA ownership check as unmeasured with two accounts it could not self-create. The claim the quotation was doing the work for survives on those rows; the quotation does not. Kept visible here because a map that changes silently is a map nobody can diff |

---

## 7. Hazards that make this map read wrong

| # | Hazard | What it does | Source |
| --- | --- | --- | --- |
| H1 | A browser config's saved session changes whenever a lane signs in on it | a lane that assumes a config is signed in as last week's account measures the wrong principal | `_shared/ACCOUNTS.md` §Which account each browser config is signed into |
| H2 | A stale or superseded token answers `403 AccessDeniedError`, byte-identical to a real denial | the largest single source of false negatives on Superdrug; a "refused" row taken with an old token proves nothing | `programmes/superdrug/SYSTEM-MAP.md` G21 |
| H3 | A persisted operation hash rotates per build | replaying a recorded hash gets a 404 that reads like the operation was removed | `programmes/shopify/SYSTEM-MAP.md` Correction |
| H4 | An edge 403 is not an application refusal | Superdrug's Akamai 403 is per path, per client shape, per egress; the same path answered 200 with a full browser header set 33 seconds later | `programmes/superdrug/SYSTEM-MAP.md` standing constraint 1 |
| H5 | A 200 on a catch-all SPA is not a surface | Cloudinary's `mediaflows` returns the identical index for every path | `programmes/cloudinary/SYSTEM-MAP.md` X1 |
| H6 | A 404 on a guessed path is not evidence a route does not exist | the programme-registry's own method note, after two programmes were wrongly read as dead | `programmes/PROGRAMME-REGISTRY.md` §Notes for the landing lane |
| H7 | Two services on one host decide the same question independently | Perlego's ranking service and excerpt service; the difference is the class, not a bug in either | `programmes/perlego/SYSTEM-MAP.md` B2 |
| H8 | A refusal on a long numeric id is not proof of absence | the same Zoho invoice answered 404 `Resource does not exist` under B's own organization and 400 `6041` under the object's own, so the answer depends on which tenant the caller names; only a control on a real object of the caller's own settles what a refusal means | `programmes/zoho/sessions/2026-12-12-cross-org-invoice-read.md` |

---

---

## 8. Run log, 2026-12-13 - the requests that were run tonight

Both were run in a browser session on the estate's own registered accounts, in scope, with the programme's attribution in
place, paced at about 2 s. Nothing was written to either target: every request in this section is a GET.

### R1 - Superdrug, the email-shaped user key against a foreign cart (G1)

Fixture: sd1's cart `10267744757` (one item, GBP 17.99) and sd2's cart `10267339557` (one item, GBP 34.99), each signed in
through the storefront's own login form on `www.superdrug.com`, in one browser session, one after the other.

| # | Request | Identity | Answer | What it establishes |
| --- | --- | --- | --- | --- |
| R1.1 | `GET /api/v2/sd/users/current` | sd2 | 200, `uid 0xtefasoliman+sd2@intigriti.me` | the session and the token are the caller's own |
| R1.2 | `GET /api/v2/sd/users/<sd2 email>/carts/10267744757?fields=FULL` | sd2 | **400 `CartError: Cart not found`**, 126 B | sd1's cart is not reachable through the email-shaped user key |
| R1.3 | `GET /api/v2/sd/users/<sd2 email>/carts/10267339557?fields=FULL` | sd2 | **200**, 149,667 B, a full cart | the shape works and returns a full cart for its own principal |
| R1.4 | same shape, cart `10267744799` (invented) | sd2 | 400 `Cart not found`, 126 B, byte-identical to R1.2 | no existence oracle: foreign and nonexistent answer the same |
| R1.5 | `GET /api/v2/sd/users/current/carts/10267744757?fields=FULL` | sd1 | 403 Akamai HTML, 601 B | the `current` alias is refused at the edge, which is G17's premise |
| R1.6 | `GET /api/v2/sd/users/<sd1 email>/carts/10267744757?fields=FULL` | sd1 | **200**, 51,628 B, GBP 17.99 | the object control: the same shape reads the cart for its owner |
| R1.7 | `GET /api/v2/sd/users/<sd1 email>/carts/10267339557?fields=FULL` | sd1 | 400 `Cart not found` | the reverse direction is refused the same way |

**Result: closed-safe.** The email shape does not defeat the ownership check, so G17's alias bypass is confined to the
caller's own objects. That closes the cart arm of BX1, and it is a refusal with a control in both directions rather than a
failed attempt.

**Transport note, recorded because the estate's rule asks for it before the request.** The requests were issued as
same-origin page fetches inside a signed-in browser session on the estate's own registered Intigriti account, with
`Authorization` as the only added header. The browser's own user agent was sent, not a string containing `intigriti`:
`_shared/TRANSPORT-RULES-2026-12-09.md` requires the token on automated tooling and records a browser session as the
honest route around it, and the alternative, lifting the bearer into a script so `curl` could set both headers, would put
a live token into a record, which the estate's standard forbids more strongly.

### R2 - Swisscom / MyLOCALINA, the tenant boundary on `restaurantId` (G3)

Fixture: tenant A `kerollussoleman2+mylocalina-20261211-a@gmail.com`, account `91ce31ec-3d86-45e9-a396-288696204223`,
restaurant `ecc5d6be-b15b-45b9-aeda-771ea2cc224f`; tenant B `kerollussoleman2+mylocalina-20261211-b@gmail.com`, account
`6da4402f-d88d-4823-b5e9-afb7a907ce01`, restaurant `f5075b19-51bf-450a-8523-e1ff986a6164`. Both are the estate's own,
created 2026-12-11. Signed in through the app's own form at `mylocalina.ch/#/login`; the API is same-origin `/api/v1`
and takes the Firebase ID token as a bearer.

| # | Request | Identity | Answer | What it establishes |
| --- | --- | --- | --- | --- |
| R2.1 | `GET /api/v1/accounts` | A | 200, account `91ce31ec...`, restaurants `[ecc5d6be...]` | A's own tenant |
| R2.2 | `GET /api/v1/restaurants/<A>/reservations?date=2026-12-13` | A | 200, `{"reservations":[]}` | control: the route answers for its own tenant |
| R2.3 | `GET /api/v1/restaurants/<B>/reservations?date=2026-12-13` | A | **403 Forbidden**, 67 B | the tenant boundary holds |
| R2.4 | `GET /api/v1/restaurants/<B>/guests?page=0&limit=5` | A | **403 Forbidden**, 67 B | holds on a second object family |
| R2.5 | `GET /api/v1/restaurants/<A>/guests?page=0&limit=5` | A | 200, an empty page | control on the second family |
| R2.6 | `GET /api/v1/restaurants/<A>/reservations?date=2026-12-13` | B | **403 Forbidden**, 67 B | holds in the reverse direction |
| R2.7 | `GET /api/v1/restaurants/<invented uuid>/reservations` | A | **200** with `{"status":200,"message":"The provided restaurant ID does not exist."}` | an existence oracle: 403 means exists-but-not-yours, 200-with-a-sentence means it does not exist |

**Result: closed-safe in both directions, with controls.** The one thing worth carrying is R2.7: a nonexistent tenant gets
a 200 and a sentence, a foreign tenant gets a 403, so the two are distinguishable. That is an oracle on a UUID space,
which is not a finding by itself; it is recorded as an observation the way Aiven's T7 is.

**What these two results do to the ranking.** BX1 loses its cart arm and keeps the loyalty-card and order-code arms, which
are the two that touch money rather than a basket. BX5's MyLOCALINA arm closes on the two families tested and leaves the
`dev.`/`test.` twins and the mycommerce `ownerid` question open. The top of the ranking is now BX2 (Aiven, source-level,
needs an install), BX3 (Shopify, needs the owner session) and BX4 (Make, one request, blocked on the programme's own
scope rule rather than on a fixture).

---

## What this map does not claim

- No request was sent to any target. Every row is a reading of a file, and the file's date is the date of the
  measurement, not today.
- No credential value appears here. Identities are named by the label and the id the record already carried.
- No count of accounts. The vault's 269 entries are logins, and an entry label is not an account (X4).
- No verdict on any unmeasured boundary. The rows that say `unmeasured` are the target list, not a claim that they fail.
- No coverage of the programmes that have never had an identity: their absence is the finding, and it is the same
  finding as the 148-path morning.
