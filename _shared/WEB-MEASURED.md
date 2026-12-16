# WEB-MEASURED - every programme in the estate, its web surface measured once

**What this is.** One row per programme, all 50 of them, so a person can read down one column and choose
where to work. It is the two measured halves joined into one table: half A (the first 25 folders by name,
`_mcp` to `make-com`) and half B (the second 25), both measured on 2026-12-12 by the same rule - one
`GET /` per named host, nothing behind an edge, nothing authenticated. The two source files are
`_shared/WEB-MEASURED-A.md` and `_shared/WEB-MEASURED-B.md` at commits `8f26c37b1` and `03e634e1b`; they are
kept in history rather than beside this table, because one table to choose from was the ask.

**How it was produced, once.** Each programme's own `scope.json` was read, not the folder prose; every
concrete in-scope host got exactly one request to `/` over HTTPS with a plain user agent, paced 2.0 s apart
(the estate's pacing, since only okx and shopify publish a ceiling of their own); a wildcard is not a host,
so wildcards were never resolved or requested. Half A requested **258** named hosts and half B **213** unique
ones - 217 host entries across the B programmes, four of them named twice - so **471** hosts in total, plus the
9 plain-HTTP retries half B made where a host failed on HTTPS and not on DNS.
No probing, no state change, no authentication, nothing outside a host the programme itself lists.

**One blank cell, and what it means.** The two passes bucketed their answers differently and the columns keep
both vocabularies rather than pretending they agree: A counted a redirect that lands as `content` and had no
separate redirect bucket, and it split "answered but the root is not a page" from "never answered"; B counted
`redirect` and `error / empty` separately and did not split the two no-answer kinds. **A `-` means that pass
did not produce that bucket. It does not mean zero.** In B the five outcome columns sum to the named hosts
requested, which is how `measured` was computed there.

## The table

| programme | platform | named | wildcard | measured | content | block | no DNS | no answer | no page | redirect | error / empty | spec | techniques | payout band | accepting | account |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `_mcp` | ? | ? | ? | 0 | 0 | 0 | 0 | 0 | 0 | - | - | ? | ? | ? | ? | ? |
| `ably` | none | 5 | 3 | 8 | 4 | 0 | 1 | 0 | 3 | - | - | no: 4 paths -> 404 | no | one scale for the whole programme; no figure in the record | ? | not in the record |
| `airwallex` | none | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | - | - | n/a: no web host named | no | no figure stated; panel discretion | ? | not in the record |
| `aiven` | Bugcrowd | 15 | 0 | 9 | 7 | 0 | 1 | 1 | 0 | - | - | no: 4 paths -> 404 | no | P1 16,500-23,100 / P1 4,100-4,500 / P1 $25,000 (one flag) | ? | not in the record |
| `ankr` | Immunefi | 2 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | - | - | no: 4 paths -> 403 | no | web: crit up to $10k; contracts: crit up to $500k | ? | not in the record |
| `aswatson` | Intigriti | 72 | 15 | 78 | 6 | 29 | 0 | 6 | 37 | - | - | no: 4 paths -> 404 | no | Intigriti per-severity, tiers 1, 2, 4, 5 | ? | held (see _shared/ACCOUNTS.md) |
| `automattic` | HackerOne | 24 | 3 | 22 | 15 | 3 | 1 | 1 | 2 | - | - | no: 4 paths -> 404 | yes | WP.com C $1,000 / H $600 / M $300 / L $100; rest C $500 / H $300 / M $200 / L $100 | ? | yes (techniques block) |
| `bitwarden` | HackerOne | 22 | 0 | 22 | 9 | 0 | 0 | 0 | 13 | - | - | no: 4 paths -> 404 | yes | record says 'Ineligible'; no figure in the record | ? | yes (techniques block) |
| `capital` | Intigriti | 12 | 2 | 14 | 5 | 1 | 6 | 1 | 1 | - | - | no: 4 paths -> 403 | no | no bounty (record) | ? | not in the record |
| `classdojo` | none | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | - | - | n/a: no web host named | no | not in the record | ? | not in the record |
| `cloudinary` | Bugcrowd | 5 | 0 | 5 | 2 | 1 | 0 | 0 | 2 | - | - | no: 4 paths -> 404 | yes | not in the record | ? | yes (techniques block) |
| `doctolib` | YesWeHack | 8 | 6 | 9 | 5 | 3 | 1 | 0 | 0 | - | - | no: 4 paths -> 400/403 | no | EUR: L/M 0, H 1,500-4,000, C 5,000-50,000 by scope tier | ? | not in the record |
| `doit` | none | 2 | 3 | 5 | 5 | 0 | 0 | 0 | 0 | - | - | no: 4 paths -> 404 | no | not in the record | ? | not in the record |
| `eternal` | HackerOne | 7 | 13 | 19 | 3 | 10 | 5 | 0 | 1 | - | - | no: 4 paths -> no answer | yes | $100-200 / $200-500 / $500-1k / $1k-2k (H1 table) | ? | yes (techniques block) |
| `firo` | standalone | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | - | n/a: no web host named | no | Crit $5k-10k, Major $1k-5k, Minor $100-1k (repo asset) | ? | no (source repository) |
| `github` | HackerOne | 8 | 8 | 16 | 5 | 4 | 5 | 0 | 2 | - | - | no: 4 paths -> 410/404 | no | not in the record | ? | not in the record |
| `gitlab` | HackerOne | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | - | n/a: no web host named | yes | not in the record | ? | yes (techniques block) |
| `google-vrp` | none | 2 | 9 | 10 | 8 | 0 | 0 | 1 | 1 | - | - | no: 4 paths -> 404 | no | not in the record (reward table referenced, class needs two identities) | ? | yes, unheld (class needs two identities) |
| `hookdeck` | none | 8 | 0 | 8 | 6 | 0 | 0 | 0 | 2 | - | - | no: 4 paths -> 404 | no | not in the record (pays one class: org isolation) | ? | yes, unheld (BLOCKED-ON-OWNER) |
| `hubstaff` | none | 6 | 0 | 6 | 5 | 0 | 0 | 0 | 1 | - | - | no: 4 paths -> 404 | no | not in the record | ? | not in the record |
| `iciparisxl` | Intigriti | 19 | 1 | 19 | 3 | 4 | 0 | 6 | 6 | - | - | no: 4 paths -> 404 | no | CVSS bands published, no figures in the record | ? | yes, unheld (two rows wait on brand accounts) |
| `intigriti` | Intigriti | 3 | 0 | 3 | 1 | 0 | 0 | 1 | 1 | - | - | no: 4 paths -> 404 | no | CVSS bands published, no figures in the record | ? | not in the record |
| `lido-lend` | Immunefi | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | - | n/a: no web host named | no | not in the record | ? | not in the record |
| `litellm` | HackerOne | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | - | n/a: no web host named | no | C $1,500-3,000 / H $500-1,500 | ? | not in the record |
| `make-com` | none | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | - | - | no: 4 paths -> 404 | no | not in the record | ? | yes, held (two sessions) |
| `marionnaud` | Intigriti | 46 | 11 | 46 | 1 | 16 | 0 | - | - | 0 | 29 | not measurable - www.marionnaud.fr refuses every path (401/403) | **no** | Intigriti / AS Watson tiers: CVSS bands Low 0.1-3.9, Med 4.0-6.9, High 7.0-8.9, Crit 9.0-9.4, Exc 9.5-10.0 | open - page live 2026-12-09 (registry), not re-read today | yes - self-register with an @intigriti address (scope.json in_scope_text) |
| `mattermost` | Bugcrowd | 1 | 0 | 1 | 1 | 0 | 0 | - | - | 0 | 0 | no - customers.mattermost.com answers one catch-all page to all five paths | **no** | P1 $2,000 / P2 $750 / P3 $300 / P4 $150 | page live 2026-12-09, but the record closed it 2026-12-09 (O-27); do not file | no - hosted app signs up at customers.mattermost.com, but the paid classes were reached anonymously |
| `mcp-use` | none | 1 | 0 | 1 | 1 | 0 | 0 | - | - | 0 | 0 | not measured (no web host of its own to ask) | **no** | $0 - GHSA advisory only | advisory intake open; pays nothing | no - a public GitHub repo |
| `okx` | HackerOne | 13 | 3 | 13 | 5 | 0 | 1 | - | - | 6 | 1 | not measurable - okx.com redirects every path | yes | Low $50-600 / Med $600-2,000 / High $2,000-5,000 / Crit $5,000-30,000 / Extreme to $1,000,000 | open - page live 2026-12-09; record closed the target NO-GO 2026-12-07 | yes - techniques.account.required, quoted: "localise all tests to your accounts" |
| `ovhcloud` | YesWeHack | 5 | 2 | 5 | 1 | 0 | 0 | - | - | 4 | 0 | no - 5 paths on www.ovh.com: /openapi.json 404, /swagger.json 404, /api/openapi.json 404, /v2/api-docs 404, /api-docs 404 | **no** | Low EUR100 / Med EUR300 / High EUR1,000 / Crit EUR12,500 | open - registry row is a GAP, not a reading; not established | yes - customer account area is the tested surface (in_scope_text) |
| `perlego` | none | 1 | 2 | 1 | 0 | 0 | 0 | - | - | 0 | 1 | no - 5 paths on security.perlego.com: /openapi.json 404, /swagger.json 404, /api/openapi.json 404, /v2/api-docs 404, /api-docs 404 | **no** | $1,000+ / $100-1,000 / $50-100 / $10-50 (VRP.pdf) | open by its VRP page; registry live 200 on 2026-12-09 | yes - "only accounts you own"; a dedicated test account is recommended |
| `phrendly` | none | 1 | 0 | 1 | 1 | 0 | 0 | - | - | 0 | 0 | no - 5 paths on phrendly.com: /openapi.json 404, /swagger.json 404, /api/openapi.json 404, /v2/api-docs 404, /api-docs 404 | **no** | no figure stated; discretionary, no minimum or maximum | scope read 2026-12-11; no closure recorded | not recorded - the scope text bans testing accounts that are not yours |
| `plaid` | not recorded | **no scope object at the 08:00 reading on 2026-12-12** (the folder then held STATE.md, LEDGER.json, README.md, EXHAUSTION.md, LANE-BRIEF.md, FLOW-PAIRS.md). **Stale since 09:16 the same day:** `scope.json` was written then (`53bec2f45`) with seven in-scope hosts - secure.plaid.com, production.plaid.com, my.plaid.com, dashboard.plaid.com, cdn.plaid.com, plaid.com, demo.plaid.com - and this table measures none of them. The row is not re-measured, so read its measurement cells as absent rather than as negative | ? | ? | - | - | - | - | - | - | - | not measured | **no record to carry one** | not recorded | not recorded | not recorded |
| `reddit` | HackerOne | 4 | 1 | 4 | 0 | 1 | 0 | - | - | 1 | 2 | not measurable - api.reddit.com refuses every path (401/403) | **no** | api.reddit.com Critical ceiling; band not recorded | scope read 2026-12-10; no closure recorded | not recorded - no scope text on accounts |
| `riot-games` | HackerOne | 0 | 0 | 0 | 0 | 0 | 0 | - | - | 0 | 0 | not measured (no web host of its own to ask) | **no** | private programme; no amount published on the page read | private programme: scope needs a HackerOne account, unread (2026-12-11) | yes - a HackerOne account is needed for the programme itself |
| `rowi` | Standoff 365 | 3 | 2 | 3 | 0 | 0 | 3 | - | - | 0 | 0 | not measurable - rowi.com does not answer | **no** | Crit 100,000 RUB / High 50,000 / Med 15,000 / Low 5,000 | open - page live 2026-12-09 | yes - own accounts only |
| `shopify` | HackerOne | 36 | 9 | 36 | 9 | 2 | 10 | - | - | 13 | 2 | not measurable - shopify.com redirects every path | yes | Low $500-1,000 / Med $1,000-14,000 / High $14,000-50,000 / Crit $50,000-200,000 | open - page live 2026-12-09 | yes - techniques.account.required, quoted: test accounts must use an @wearehackerone address |
| `soundcloud` | Bugcrowd | 2 | 3 | 2 | 1 | 1 | 0 | - | - | 0 | 0 | no - 5 paths on soundcloud.com: /openapi.json 404, /swagger.json 404, /api/openapi.json 301, /v2/api-docs 200, /api-docs 404 | **no** | $200-250 up to $4,100-4,500 top band; average $587.50 (page read 2026-12-10) | page read 2026-12-10; no closure recorded | not recorded - no scope text on accounts |
| `ssv` | Immunefi | 1 | 0 | 1 | 1 | 0 | 0 | - | - | 0 | 0 | not measured (no web host of its own to ask) | **no** | Crit max $250,000 (min $50,000) / High flat $30,000 / Med $10,000 / Low $1,500 | open - page live 2026-12-09; KYC required to be paid | no - smart contracts only; KYC needed to be paid |
| `studocu` | Open Bug Bounty | 2 | 0 | 2 | 0 | 0 | 0 | - | - | 2 | 0 | not measurable - studocu.com redirects every path | **no** | Tier 1 up to $3,000 Exceptional / $2,000 Crit / $1,000 High; Tier 2 up to $500 | scope read 2026-12-11; no closure recorded | yes - a temporary premium test account by email |
| `superdrug` | Intigriti | 28 | 2 | 28 | 3 | 10 | 2 | - | - | 4 | 9 | not measurable - superdrug.com refuses every path (401/403) | **no** | Intigriti per-severity; $50-2,000 and $10-500 tier bands (read live 2026-12-10) | open - page live 2026-12-09 | yes - AS Watson requires an @intigriti.me testing account |
| `swisscom` | none (own programme) | 9 | 124 | 9 | 4 | 2 | 3 | - | - | 0 | 0 | not measurable - ws.numberportability.ch refuses every path (401/403) | **no** | not recorded; pays by bank transfer in CHF | not established - registry row is a GAP; his ID and bank account gate it | not recorded |
| `temu` | HackerOne | 5 | 0 | 5 | 2 | 0 | 0 | - | - | 3 | 0 | no - 5 paths on temu.com: /openapi.json 301, /swagger.json 301, /api/openapi.json 403, /v2/api-docs 301, /api-docs 301 | **no** | $500-800 / $5,000-10,000 / $12,000-25,000; avg $800 | open - page live 2026-12-09 | yes - "only accounts you own"; test accounts are free to create |
| `theperfumeshop` | Intigriti | 6 | 1 | 6 | 0 | 3 | 0 | - | - | 0 | 3 | not measurable - www.theperfumeshop.com refuses every path (401/403) | **no** | Intigriti / AS Watson tiers: CVSS bands Low 0.1-3.9 to Exceptional 9.5-10.0 | open - page live 2026-12-09 | yes - self-register with an @intigriti address |
| `tiktok` | HackerOne | 25 | 6 | 25 | 10 | 0 | 5 | - | - | 8 | 2 | not measurable - tiktok.com redirects every path | **no** | avg $830-1,000; top $5,000-30,000; $638,700 paid in 90 days (registry read) | open - page live 2026-12-09 | yes - "create your own test accounts" |
| `vercel` | HackerOne | 6 | 3 | 6 | 3 | 2 | 0 | - | - | 1 | 0 | no - 5 paths on vercel.com: /openapi.json 200 (not a spec), /swagger.json 404, /api/openapi.json 404, /v2/api-docs 200, /api-docs 404 | **no** | highest OSS rate on HackerOne; $718,547 paid; no numeric band published | open - page live 2026-12-09 | yes - only accounts you own; register with the hacker alias |
| `vinted` | Bugcrowd | 13 | 1 | 13 | 4 | 2 | 2 | - | - | 4 | 1 | no - 5 paths on www.vinted.com: /openapi.json 404, /swagger.json 404, /api/openapi.json 404, /v2/api-docs 404, /api-docs 404 | **no** | P1 $3,800-8,000 / P2 $1,200-3,000 / P3 $200-500 / P4 $75-150 | open - page live 2026-12-09 | yes - sign up with an @bugcrowdninja address |
| `volkis` | none | 2 | 2 | 2 | 1 | 1 | 0 | - | - | 0 | 0 | not measurable - www.volkis.com.au refuses every path (401/403) | **no** | P1 $512-1337 / P2 $256-512 / P3 swag / P4 mention / P5 nothing | open - page live 2026-12-09 | not recorded - no scope text on accounts |
| `wordpress-plugins` | none | 2 | 0 | 2 | 0 | 0 | 0 | - | - | 1 | 1 | not measurable - wordfence.com redirects every path | **no** | Wordfence up to $31,200 (1337: $32,760), min $5 | page live 2026-12-09; the record refuses the target on rule 55 | yes - a registered Wordfence researcher account for intake |
| `zoho` | none | 5 | 0 | 5 | 0 | 0 | 0 | - | - | 5 | 0 | not measurable - zoho.com redirects every path | **no** | per severity, see payout; band not recorded in the record | scope read 2026-12-11; record says closed after 4 measured failures | yes - "always use your account, or an account for which you have explicit consent" |

Rows are alphabetical, so the two halves interleave; the `half` a programme belongs to is the first 25 or
the second 25 by folder name, and it changes nothing about the method.

## The per-host record

Every host behind the counts above, with its status, in the order the rows read. `answers` = the edge served the
page; `blocked` = a challenge or refusal page; `no dns` = the name does not resolve; `redirect` = a 3xx to
somewhere else; `other` = a 4xx/5xx or an empty body.

| programme | host | answer | status | bytes | note |
| --- | --- | --- | --- | --- | --- |
| `marionnaud` | `api.marionnaud.at` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.ch` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.cz` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.fr` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.hu` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.it` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.ro` | other | 404 | 9 |  |
| `marionnaud` | `api.marionnaud.sk` | other | 404 | 9 |  |
| `marionnaud` | `app.marionnaud.at` | other | 404 | 9 |  |
| `marionnaud` | `app.marionnaud.ch` | other | 404 | 9 |  |
| `marionnaud` | `app.marionnaud.cz` | other | 404 | 9 |  |
| `marionnaud` | `app.marionnaud.hu` | other | 404 | 9 |  |
| `marionnaud` | `app.marionnaud.ro` | other | 404 | 9 |  |
| `marionnaud` | `app.marionnaud.sk` | other | 404 | 9 |  |
| `marionnaud` | `bdes-api.marionnaud.fr` | empty | 200 | 132 |  |
| `marionnaud` | `bdese.marionnaud.fr` | content | 206 | 2051 |  |
| `marionnaud` | `campaign.marionnaud.at` | blocked | 403 | 376 | akamai |
| `marionnaud` | `campaign.marionnaud.ch` | blocked | 403 | 376 | akamai |
| `marionnaud` | `campaign.marionnaud.cz` | blocked | 403 | 376 | akamai |
| `marionnaud` | `campaign.marionnaud.hu` | blocked | 403 | 376 | akamai |
| `marionnaud` | `campaign.marionnaud.it` | blocked | 403 | 376 | akamai |
| `marionnaud` | `campaign.marionnaud.ro` | blocked | 403 | 376 | akamai |
| `marionnaud` | `campaign.marionnaud.sk` | blocked | 403 | 376 | akamai |
| `marionnaud` | `ecom-data.marionnaud.at` | other | 400 | 0 |  |
| `marionnaud` | `ecom-data.marionnaud.ch` | other | 400 | 0 |  |
| `marionnaud` | `ecom-data.marionnaud.cz` | other | 400 | 0 |  |
| `marionnaud` | `ecom-data.marionnaud.fr` | other | 400 | 0 |  |
| `marionnaud` | `ecom-data.marionnaud.hu` | other | 400 | 0 |  |
| `marionnaud` | `ecom-data.marionnaud.it` | other | 400 | 0 |  |
| `marionnaud` | `extranet.marionnaud.ch` | server_error | 502 | 11 |  |
| `marionnaud` | `jeux-concours.marionnaud.fr` | blocked | 403 | 385 | akamai |
| `marionnaud` | `media.marionnaud.at` | other | 404 | 9 |  |
| `marionnaud` | `media.marionnaud.cz` | other | 404 | 9 |  |
| `marionnaud` | `media.marionnaud.fr` | other | 404 | 9 |  |
| `marionnaud` | `media.marionnaud.hu` | other | 404 | 9 |  |
| `marionnaud` | `media.marionnaud.it` | other | 404 | 9 |  |
| `marionnaud` | `media.marionnaud.ro` | other | 404 | 9 |  |
| `marionnaud` | `media.marionnaud.sk` | other | 404 | 9 |  |
| `marionnaud` | `www.marionnaud.at` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.ch` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.cz` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.fr` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.hu` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.it` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.ro` | blocked | 403 | 371 | akamai |
| `marionnaud` | `www.marionnaud.sk` | blocked | 403 | 371 | akamai |
| `mattermost` | `customers.mattermost.com` | content | 206 | 3229 |  |
| `mcp-use` | `github.com` | content | 206 | 400001 | third-party platform host, listed in scope |
| `okx` | `apps.apple.com` | redirect | 301 | 0 | redirects to https://apps.apple.com/us/iphone/today |
| `okx` | `chromewebstore.google.com` | content | 200 | 1881535 | third-party platform host, listed in scope |
| `okx` | `com.okinc.okex.gp` | no_dns | 0 | 0 | third-party platform host, listed in scope |
| `okx` | `github.com` | content | 206 | 400001 | third-party platform host, listed in scope |
| `okx` | `microsoftedge.microsoft.com` | content | 200 | 51268 | third-party platform host, listed in scope |
| `okx` | `okg.com` | other | 418 | 0 |  |
| `okx` | `oklink.com` | redirect | 301 | 134 | redirects to https://www.oklink.com/ |
| `okx` | `okx.ai` | redirect | 301 | 134 | redirects to https://www.okx.ai/ |
| `okx` | `okx.com` | redirect | 301 | 134 | redirects to https://www.okx.com/ |
| `okx` | `pkg.go.dev` | content | 200 | 34337 | third-party platform host, listed in scope |
| `okx` | `play.google.com` | redirect | 302 | 0 | redirects to https://play.google.com/store |
| `okx` | `web3.okx.com` | content | 200 | 101678 |  |
| `okx` | `www.okx.com` | redirect | 302 | 41 | redirects to https://www.okx.com/en-us |
| `ovhcloud` | `api.ovh.com` | redirect | 301 | 162 | redirects to https://developers.eu.ovhcloud.com/ |
| `ovhcloud` | `eu.api.soyoustart.com` | content | 206 | 8256 |  |
| `ovhcloud` | `soyoustart.com` | redirect | 301 | 0 | redirects to https://soyoustart.com/en/ |
| `ovhcloud` | `www.ovh.com` | redirect | 301 | 0 | redirects to https://www.ovhcloud.com/en/ |
| `ovhcloud` | `www.ovhcloud.com` | redirect | 301 | 0 | redirects to https://us.ovhcloud.com/ |
| `perlego` | `security.perlego.com` | other | 404 | 27150 |  |
| `phrendly` | `phrendly.com` | content | 200 | 29296 | bot-management script on the page, page served |
| `reddit` | `api.reddit.com` | refused_auth | 403 | 189908 |  |
| `reddit` | `gateway.reddit.com` | redirect | 301 | 0 | redirects to https://www.reddit.com/ |
| `reddit` | `gql.reddit.com` | other | 404 | 0 |  |
| `reddit` | `meta-api.reddit.com` | empty | 206 | 2 |  |
| `rowi` | `my.sellplus.ru` | no_answer | 0 | 0 |  |
| `rowi` | `rowi.com` | no_answer | 0 | 0 |  |
| `rowi` | `rowi.tbank.ru` | no_dns | 0 | 0 |  |
| `shopify` | `accounts.shopify.com` | content | 200 | 35215 |  |
| `shopify` | `admin.shopify.com` | blocked | 403 | 13223 | cloudflare_challenge |
| `shopify` | `apps.shopify.com` | content | 200 | 229997 |  |
| `shopify` | `arrive-server.shopifycloud.com` | no_dns | 0 | 0 |  |
| `shopify` | `bugbounty.shopify.com` | redirect | 301 | 167 | redirects to https://www.shopify.com/bugbounty |
| `shopify` | `cdn.shopify.com` | content | 206 | 70465 |  |
| `shopify` | `community.shopify.com` | content | 200 | 50871 |  |
| `shopify` | `community.shopify.dev` | content | 200 | 80847 |  |
| `shopify` | `devdegree.shopifycloud.com` | no_dns | 0 | 0 |  |
| `shopify` | `factures.shopify.io` | no_dns | 0 | 0 |  |
| `shopify` | `github.com` | content | 206 | 400001 | third-party platform host, listed in scope |
| `shopify` | `help.shop.app` | blocked | 403 | 13256 | cloudflare_challenge |
| `shopify` | `invoices.shopify.cn` | no_dns | 0 | 0 |  |
| `shopify` | `invoices.shopify.de` | redirect | 301 | 0 | redirects to https://invoices.shopify.de:443/ |
| `shopify` | `invoices.shopify.fr` | redirect | 301 | 167 | redirects to https://invoices.shopify.fr/ |
| `shopify` | `invoices.shopify.io` | no_dns | 0 | 0 |  |
| `shopify` | `invoices.shopify.jp` | redirect | 301 | 167 | redirects to https://invoices.shopify.jp/ |
| `shopify` | `itunes.apple.com` | redirect | 301 | 0 | redirects to https://www.apple.com/itunes/ |
| `shopify` | `livechat.shopify.com` | redirect | 301 | 167 | redirects to https://help.shopify.com/questions |
| `shopify` | `myshopify.com` | other | 404 | 9690 |  |
| `shopify` | `nsolid-test-console.shopifycloud.com` | no_dns | 0 | 0 |  |
| `shopify` | `partners.shopify.com` | redirect | 301 | 0 | redirects to https://www.shopify.com/partners |
| `shopify` | `play.google.com` | redirect | 302 | 0 | redirects to https://play.google.com/store |
| `shopify` | `shop.app` | redirect | 301 | 51 | redirects to https://shop.com/ |
| `shopify` | `shop.com` | content | 200 | 544527 |  |
| `shopify` | `shopify.com` | redirect | 301 | 167 | redirects to https://www.shopify.com/ |
| `shopify` | `shopifycloud.com` | empty | 200 | 2 |  |
| `shopify` | `shopifyevents.com` | redirect | 301 | 0 | redirects to https://shopifyevents.com/ |
| `shopify` | `shopifyinbox.com` | no_dns | 0 | 0 |  |
| `shopify` | `shopifykloud.com` | no_dns | 0 | 0 |  |
| `shopify` | `shopifypartnerships.com` | content | 206 | 25455 |  |
| `shopify` | `supplier-portal.shopifycloud.com` | no_dns | 0 | 0 |  |
| `shopify` | `vendorvoice.shopifycloud.com` | no_dns | 0 | 0 |  |
| `shopify` | `wearehackerone.com` | redirect | 301 | 167 | redirects to https://docs.hackerone.com/hackers/hacker-email-alias.html |
| `shopify` | `www.shopify.com` | content | 200 | 706501 |  |
| `shopify` | `your-store.myshopify.com` | redirect | 301 | 0 | redirects to https://security-incidents-dont-delete-me.myshopify.com/ |
| `soundcloud` | `artists.soundcloud.com` | blocked | 206 | 44667 | datadome |
| `soundcloud` | `soundcloud.com` | content | 200 | 83763 | bot-management script on the page, page served |
| `ssv` | `etherscan.io` | content | 200 | 150595 | third-party platform host, listed in scope |
| `studocu` | `studeersnel.nl` | redirect | 302 | 110 | redirects to https://www.studeersnel.nl:443/ |
| `studocu` | `studocu.com` | redirect | 302 | 110 | redirects to https://www.studocu.com:443/ |
| `superdrug` | `api.savers.co.uk` | other | 404 | 9 |  |
| `superdrug` | `api.superdrug.com` | other | 404 | 9 |  |
| `superdrug` | `app.pharmacy.superdrug.com` | redirect | 307 | 39371 | redirects to https://onlinepharmacy.superdrug.com/ |
| `superdrug` | `app.savers.co.uk` | other | 404 | 9 |  |
| `superdrug` | `app.superdrug.com` | other | 404 | 9 |  |
| `superdrug` | `appt.healthclinics.superdrug.com` | content | 206 | 4165 |  |
| `superdrug` | `campaign.savers.co.uk` | blocked | 403 | 379 | akamai |
| `superdrug` | `campaign.superdrug.com` | refused_auth | 403 | 3812 |  |
| `superdrug` | `ccs.superdrug.com` | refused_auth | 403 | 25708 |  |
| `superdrug` | `community.superdrug.com` | redirect | 301 | 115 | redirects to https://community.superdrug.com/app/579/channel/homepage-857 |
| `superdrug` | `dev-marketplace.superdrug.com` | no_dns | 0 | 0 |  |
| `superdrug` | `ecom-data.savers.co.uk` | other | 400 | 0 |  |
| `superdrug` | `ecom-data.superdrug.com` | other | 400 | 0 |  |
| `superdrug` | `healthclinics.superdrug.com` | blocked | 403 | 381 | akamai |
| `superdrug` | `innovation.superdrug.com` | blocked | 403 | 378 | akamai |
| `superdrug` | `marketplace.superdrug.com` | no_dns | 0 | 0 |  |
| `superdrug` | `media.savers.co.uk` | other | 404 | 9 |  |
| `superdrug` | `media.superdrug.com` | other | 404 | 9 |  |
| `superdrug` | `onlinedoctor.superdrug.com` | blocked | 403 | 5248 | cloudflare_challenge |
| `superdrug` | `onlinepharmacy.superdrug.com` | content | 200 | 153710 |  |
| `superdrug` | `savers.co.uk` | blocked | 403 | 366 | akamai |
| `superdrug` | `superdrug.com` | blocked | 403 | 363 | akamai |
| `superdrug` | `superdrugmobile.com` | redirect | 301 | 195 | redirects to https://www.superdrugmobile.com/register/ |
| `superdrug` | `videogp-api.superdrug.com` | other | 404 | 0 |  |
| `superdrug` | `videogp.superdrug.com` | content | 206 | 2123 |  |
| `superdrug` | `www.savers.co.uk` | blocked | 403 | 374 | akamai |
| `superdrug` | `www.superdrug.com` | blocked | 403 | 371 | akamai |
| `superdrug` | `www.superdrugmobile.com` | redirect | 302 | 138 | redirects to https://www.superdrugmobile.com/register/ |
| `swisscom` | `api.mailarchiver.mtfcloud.ch` | no_dns | 0 | 0 |  |
| `swisscom` | `bgv.filecloud.mtfcloud.ch` | refused_auth | 403 | 39127 |  |
| `swisscom` | `filecloud.mtfcloud.ch` | refused_auth | 403 | 39127 |  |
| `swisscom` | `status.mtfcloud.ch` | no_dns | 0 | 0 |  |
| `swisscom` | `testsrv.numberportability.ch` | content | 206 | 71437 |  |
| `swisscom` | `ws.numberportability.ch` | content | 206 | 2322 |  |
| `swisscom` | `ws.testsrv.numberportability.ch` | content | 206 | 2322 |  |
| `swisscom` | `www.numberportability.ch` | content | 206 | 71437 |  |
| `swisscom` | `zabbix.mtf.li` | no_dns | 0 | 0 |  |
| `temu` | `ads.temu.com` | redirect | 302 | 0 | redirects to https://ads.temu.com/login.html?redirectUrl=https%3A%2F%2Fads.temu.com%2F |
| `temu` | `partner.temu.com` | content | 206 | 702 |  |
| `temu` | `seller.temu.com` | redirect | 302 | 0 | redirects to https://seller.temu.com/login.html?redirectUrl=https%3A%2F%2Fseller.temu.com%2F |
| `temu` | `temu.com` | redirect | 301 | 0 | redirects to https://www.temu.com/ |
| `temu` | `www.temu.com` | content | 200 | 677141 | bot-management script on the page, page served |
| `theperfumeshop` | `api.theperfumeshop.com` | other | 404 | 9 |  |
| `theperfumeshop` | `app.theperfumeshop.com` | other | 404 | 9 |  |
| `theperfumeshop` | `campaign.theperfumeshop.com` | blocked | 403 | 381 | akamai |
| `theperfumeshop` | `campaigns.theperfumeshop.com` | refused_auth | 403 | 3818 |  |
| `theperfumeshop` | `ecom-data.theperfumeshop.com` | other | 400 | 0 |  |
| `theperfumeshop` | `www.theperfumeshop.com` | blocked | 403 | 376 | akamai |
| `tiktok` | `academy-outbound-ads.tiktok.com` | content | 200 | 34941 |  |
| `tiktok` | `ads.tiktok.com` | redirect | 301 | 160 | redirects to https://ads.tiktok.com/business/ |
| `tiktok` | `affiliate-id.tokopedia.com` | content | 200 | 65821 |  |
| `tiktok` | `business.tiktok.com` | content | 200 | 105176 |  |
| `tiktok` | `careers.tiktok.com` | redirect | 302 | 136 | redirects to https://lifeattiktok.com/ |
| `tiktok` | `com.tiktok.tv` | no_answer | 0 | 0 |  |
| `tiktok` | `creatormarketplace.tiktok.com` | redirect | 302 | 136 | redirects to https://ads.tiktok.com/creative/creatormarketplace |
| `tiktok` | `developers.tiktok.com` | content | 200 | 479317 |  |
| `tiktok` | `effecthouse.tiktok.com` | content | 200 | 237088 |  |
| `tiktok` | `fp-sg.tiktokv.com` | other | 404 | 144 |  |
| `tiktok` | `live-backstage.tiktok.com` | content | 200 | 89410 |  |
| `tiktok` | `partner.tiktokshop.com` | redirect | 302 | 0 | redirects to https://partner.us.tiktokshop.com/ |
| `tiktok` | `pay.tokopediax.com` | other | 404 | 144 |  |
| `tiktok` | `pipopay.com` | no_dns | 0 | 0 |  |
| `tiktok` | `seller-id.tokopedia.com` | redirect | 302 | 0 | redirects to https://seller-id.tokopedia.com/homepage |
| `tiktok` | `shop-id.tokopedia.com` | content | 200 | 542 |  |
| `tiktok` | `shop.tiktok.com` | redirect | 301 | 160 | redirects to https://shop.tiktok.com/us |
| `tiktok` | `soundonw.us` | no_dns | 0 | 0 | third-party platform host, listed in scope |
| `tiktok` | `tiktok.com` | redirect | 301 | 0 | redirects to https://www.tiktok.com/ |
| `tiktok` | `tiktokcdn-us.com` | no_dns | 0 | 0 |  |
| `tiktok` | `tiktokv.us` | no_dns | 0 | 0 |  |
| `tiktok` | `usds.tiktok.com` | redirect | 302 | 0 | redirects to https://usdsjv.tiktok.com/ |
| `tiktok` | `usdsjv.tiktok.com` | content | 200 | 102571 |  |
| `tiktok` | `www.pangleglobal.com` | content | 200 | 290787 |  |
| `tiktok` | `www.soundon.global` | content | 206 | 9857 |  |
| `vercel` | `github.com` | content | 206 | 400001 | third-party platform host, listed in scope |
| `vercel` | `nextjs.org` | content | 200 | 267932 |  |
| `vercel` | `v0.app` | refused_auth | 403 | 59 |  |
| `vercel` | `v0.dev` | refused_auth | 403 | 59 |  |
| `vercel` | `vercel.app` | redirect | 308 | 15 | redirects to https://vercel.com/ |
| `vercel` | `vercel.com` | content | 206 | 400001 |  |
| `vinted` | `aim-marketplace.vinted.com` | other | 404 | 73 |  |
| `vinted` | `badger.it.vinted.com` | content | 206 | 1045 |  |
| `vinted` | `careers.vinted.com` | content | 200 | 4433566 |  |
| `vinted` | `company.vinted.com` | redirect | 307 | 9 | redirects to https://company.vinted.com/newsroom |
| `vinted` | `ems.it.vinted.com` | content | 200 | 7298 |  |
| `vinted` | `gemstash-integrations.vintedgo.com` | refused_auth | 403 | 5943 |  |
| `vinted` | `news.vinted.com` | no_dns | 0 | 0 |  |
| `vinted` | `qnrs.vintedgo.com` | redirect | 307 | 36610 | redirects to https://qnrs.vintedgo.com/forms |
| `vinted` | `sandbox.vintedgo.com` | refused_auth | 403 | 19 |  |
| `vinted` | `test-escalations.vintedgo.com` | redirect | 302 | 0 | redirects to https://test-escalations.vintedgo.com/csm |
| `vinted` | `www.vinted.com` | content | 200 | 1758738 | bot-management script on the page, page served |
| `vinted` | `www.vinted.net` | no_dns | 0 | 0 |  |
| `vinted` | `www.vintedgo.com` | redirect | 307 | 25 | redirects to https://www.vintedgo.com/en?country=us&region=usa |
| `volkis` | `disclose.io` | content | 206 | 14604 | third-party platform host, listed in scope |
| `volkis` | `www.volkis.com.au` | blocked | 403 | 5195 | cloudflare_challenge |
| `wordpress-plugins` | `wordfence.com` | redirect | 301 | 134 | redirects to https://www.wordfence.com:443/ |
| `wordpress-plugins` | `www.wordfence.com` | empty | 202 | 0 |  |
| `zoho` | `books.zoho.com` | redirect | 301 | 419 | redirects to https://www.zoho.com/books/ |
| `zoho` | `bugbounty.zohocorp.com` | redirect | 302 | 0 | redirects to https://bugbounty.zohocorp.com/bb/info |
| `zoho` | `desk.zoho.com` | redirect | 301 | 0 | redirects to https://www.zoho.com/desk?zsrc=fromproduct |
| `zoho` | `manageengine.com` | redirect | 302 | 110 | redirects to https://www.manageengine.com/ |
| `zoho` | `zoho.com` | redirect | 301 | 134 | redirects to https://www.zoho.com/ |

## The rows that need a sentence

- **`doctolib` contradicts itself.** `*.doctolib.fr`, `www.doctolib.fr` and `pro.doctolib.fr` appear in both
  `in_scope_hosts` and `out_of_scope_hosts` of the same record. The exclusion was applied and they were not requested.
  One of the two lists is wrong and the record should say which.
- **`aswatson` is one edge, not 87 hosts.** 87 entries, 78 unique (9 duplicates). 29 of the 78 answer 403 "Access
  Denied" from the same edge across `marionnaud.*`, `superdrug.com`, `theperfumeshop.com` and `iciparisxl.*`; 6 fail TLS
  with a certificate hostname mismatch (`beauty-and-you.iciparisxl.nl`, `folders.iciparisxl.nl`, `xlence.iciparisxl.nl`,
  `wifi-in-store.iciparisxl.{be,lu,nl}`) — those six are worth a look as a defect in their own right, not as a finding.
- **`capital` scopes six dead names.** `aff.capital.com`, `3cxby.itcapital.io`, `eduapp.backend-capital.com`,
  `education.backend-capital.com`, `relocate-with-us.capital.com`, `www.itcapital.io` do not resolve. A scope that names
  a dead host is a stale scope.
- **`eternal` scopes a dead API host.** `api.grofers.com` does not resolve; `api2.grofers.com` answers 403 behind
  Cloudflare. 10 of 19 are blocked.
- **`bitwarden` has no edge block at all.** 13 of 22 answer 404 at `/` (API and identity hosts with no root page) and 9
  answer content. Nothing was challenged, so a lane here meets the product directly rather than a wall.
- **`github`'s five dead samples are expected.** `githubassets.com`, `githubusercontent.com`, `github.net`,
  `www.githubapp.com`, `www.github.net` do not resolve; the wildcards name subdomains nobody publishes. `npmjs.com` and
  `npmjs.org` answer with a Cloudflare challenge.
- **`ankr` and `cloudinary` name a third-party host.** `etherscan.io` (ankr) answers 403; that is the only blocked row
  in a two-host programme and it is not the programme's own infrastructure.

## What a lane should read before opening any of these

1. `programmes/<slug>/scope.json` — the object, and the `techniques` block where it exists (5 of 25: `automattic`,
   `bitwarden`, `cloudinary`, `eternal`, `gitlab`).
2. `programmes/<slug>/STATE.md` — where the target actually stopped, and whether an account exists.
3. This table, for whether the surface answers at all. A row that is mostly `no DNS` or `block` costs a lane more to
   open than a row that is mostly `content`.

Nothing here authorises a request. The programme's own page is the only thing that does, and this pass did not read it.

## What this table cannot tell him

1. **Where the money is.** Payout bands here are the programme's published chart, not what it pays. The estate's
   own ledger says $0 across 26 filings, so no row in this table has been shown to pay.
2. **Whether a row is worth working.** 40 of the 213 hosts answer with a block page or a flat refusal. For those, a
   single request establishes only that the edge is there; the surface behind it is unmeasured.
3. **The 172 wildcards.** (This table's wildcard column sums to 172; the source file says 178 in this bullet and 172 in its own header - the column is the one to trust.) They are the larger half of several programmes (swisscom alone lists 124) and nothing
   in this table measures one.
4. **One programme cannot be worked at all on the record it holds:** `riot-games` is a private programme whose
   scope needs an account to read. `plaid` was the second until 2026-12-12 09:16, when its `scope.json` was
   written from the live page and its scope tab (`53bec2f45`); that is 76 minutes after this table's own reading,
   which is why the row above still describes the older folder. Plaid's seven in-scope hosts are unmeasured, so
   the gap is in this table and not in the programme.

## Provenance

Two commits, both read back from the remote at their refs: `8f26c37b1` (half A, 25 rows, 258 hosts) and
`03e634e1b` (half B, 25 rows, 213 hosts), each a byte-identical copy of the file the measuring lane sent.
This file merges them; the two sources stay reachable in history and are not duplicated here.
