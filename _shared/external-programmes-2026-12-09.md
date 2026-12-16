# External programmes — verification, queue, and the collection question

Built 2026-12-09 00:00–00:05 EET. Every fact below was read from the URL printed beside it, in this session.
Nothing was sent to any programme, no account was created, nothing was bought, and no host outside a
published scope was touched. Where a field could not be read it says `unread`, not a guess.

Owner of this file: the external-programmes lane. It is a record, not an authorisation: a row here does
not widen a scope and does not approve a test.

---

## 1. The 22 forwarded programmes, verified from their own pages

| # | programme | policy page read | in-scope assets (as the policy names them) | reporting route | payout | invite | response-time commitment | verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | PlayerAuctions | https://support.playerauctions.com/hc/en-us/articles/49330305602585-PlayerAuctions-Bug-Bounty-Program | `*.playerauctions.com` | email `infosec@playerauctions.com` | $500+ critical, $200–500 high, $100–200 medium, ≤$100 low | none | acknowledgement within 2 business days | **open, named, cash** |
| 2 | Spendesk | https://www.spendesk.com/.well-known/security.txt | `app.spendesk.com`, `api.spendesk.com` | email `security@spendesk.com` | €2,000 critical, €500 high, €200 medium, €50 low | none | none stated; report within 24h of discovery; scanners forbidden | **open, named, cash** |
| 3 | DoiT | https://help.doit.com/docs/vendor-information/bug-bounty-program | `*.doit.com`, `*.doit-intl.com`, `*.perfectscale.io`, plus mobile apps and browser extensions | email `vulnerability-report@doit.com` | $5,000–10,000 critical, $2,500–4,999 high, $1,000–2,499 medium, $100–999 low | none | none stated; no test accounts provided | **open, named, cash, non-web scope** |
| 4 | PubNub | https://www.pubnub.com/bug-bounty-policy/ | Platform/API infrastructure, Admin Portal, pubnub.com, official SDKs and client libraries | email `support@pubnub.com`, subject `Security Vulnerability Report – <desc>` | not stated on the page I read | none | none stated | open, named, payout `unread` |
| 5 | Spreaker | https://help.spreaker.com/en/articles/5123644-bug-bounty-program | `*.spreaker.com` web services **and mobile applications**, except the excluded subdomains listed there (`elasticemail.`, `report.`) | email `security@spreaker.com` | $100–$1,000, PayPal only, account must be able to receive from the US | none | none stated | open, named, cash, non-web scope — **PayPal/US-receiving is a payout gate for Egypt** |
| 6 | Perlego | https://security.perlego.com/VRP.pdf (route from https://perlego.com/.well-known/security.txt) | `*.perlego.com`, `*.perlego.ai`; APIs, web apps, **mobile apps, browser extensions** | email `security@perlego.com` (security.txt also lists a form at https://perlego.com/security-form) | $1,000+ critical, $100–1,000 high, $50–100 moderate, $10–50 low | none | Critical 2, High 5, Moderate 10, Low 15 working days | open, named, cash, non-web scope; already a live external target |
| 7 | HaasOnline | https://haasonline.com/bug-bounty, route confirmed on https://haasonline.com/bug-bounty-report (HTTP 200) | `haasonline.com`, `app.haasbot.com`, `api.haasbot.com` | **web form** at `haasonline.com/bug-bounty-report`, no address and no account | money only for 4 named classes (ATO, cross-account data, server compromise, credential exposure) | none; the form is open, but app/API testing needs a licence they offer on request | none stated | open, named, form route, narrow payout |
| 8 | Cleeng | https://developers.cleeng.com/docs/vulnerability-disclosure | none named ("any Cleeng service") | email `security@cleeng.com` | monetary, amount by internal severity, no figures | none | ack 2 bd, triage 10 bd, bounty decision 5 bd, payout 10 bd after invoice | scope unnamed — cannot test without naming a host |
| 9 | Aquanow | https://www.aquanow.com/legal/responsible-disclosure | none named ("entire Aquanow corporate structure") | email `bugbounty@aquanow.com` | no amount on the page I read | none | response within 2 business days | scope unnamed |
| 10 | Red Sift | https://docs.redsift.com/security/responsible-disclosure/ | none named ("only test systems that are in scope", no list) | email `security@redsift.com` | discretionary, no amount | none | automatic acknowledgement only | **drop: no named scope** |
| 11 | GoBright | https://gobright.com/responsible-disclosure-policy/ | none named | email `support@gobright.com` | discretionary, "typically start at a €50 gift card" | none | 3 working days | drop for money: gift card, scope unnamed |
| 12 | Lenskart | https://www.lenskart.com/vulnerability-disclosure-policy | lenskart.com, .us, .ae, johnjocobseyewear.com, lenskartacademy.com, aqualens.in, **Android app, iOS app** | email `security@lenskart.com` | **none** — "does not have a bounty/cash reward program" | none | none stated | **drop: no money** |
| 13 | TalentLMS | https://www.talentlms.com/vulnerabilitypolicy | not listed | email `security@talentlms.com` | up to $100 | none | none stated | low value |
| 14 | Swisscom | https://www.swisscom.ch/en/about/security/bug-bounty.html and https://hubstaff.com/.well-known/security.txt-equivalent at https://swisscom.ch/.well-known/security.txt | portal-managed | register and submit on https://bugbounty.swisscom.ch; `bug.bounty@swisscom.com` for non-programme reports | CHF by bank transfer (per the estate's earlier record) | no invite, but **portal registration = an account** | none stated | **decision: needs an account** |
| 15 | Ory | https://www.ory.com/docs/ecosystem/security | Ory products, via the private programme | HackerOne private programme; access requested by email to `security@ory.com` | on the HackerOne programme | **yes — private programme** | none stated | **decision: invite-gated** |
| 16 | FJDynamics | https://www.fjdynamics.com/bug-bounty-program | hardware and firmware, authentication mechanisms | email — the address is obfuscated on the page as `[email protected]` | monetary by severity, paid 1–3 months after acceptance | none, but an **NDA must be signed** | 7 business days after rating | **decision: NDA + unreadable address** |
| 17 | Expensify | https://www.expensify.com/security.txt | n/a | email `security@expensify.com` | `Bug-Bounty: False` | n/a | n/a | **drop: no bounty** |
| 18 | Whatbox | https://whatbox.ca/policies/security | in-scope systems per the policy | email `security@whatbox.ca` | **none** — "we no longer offer rewards" | none | initial response promised, no duration | **drop: no money** |
| 19 | Plain | https://plain.com/.well-known/security.txt points its Policy line at https://help.plain.com/article/security, which returns **HTTP 200 with the body "Article not found / 404 Page not found"** (soft 404); https://plain.com/security is a 308 to https://www.plain.com/security, which is a hard **404** | — | the security.txt Contact is `https://help.plain.com`, a help centre, not a security contact | — | — | — | **drop: its own security.txt names a policy page that does not exist** |
| 20 | LinkDM | no policy page found (site carries DPA and terms only) | — | — | — | — | — | **drop: no public policy, no verifiable contact** |
| 21 | Klook | no public policy found; https://hackerone.com/klook is a profile page with no readable policy | — | — | — | — | — | **drop: no public policy** |
| 22 | LithicBlue | https://www.lithicblue.com/docs/security is a marketing security page, not a disclosure policy | — | — | — | — | — | **drop: no public policy** |
| 23 | Make.com (already in the registry) | https://www.make.com/bounty | `eu1.make.com`, `eu2.make.com`, `us1.make.com`, `us2.make.com` | per the registry | per the registry | none | none stated | open, named |

Two rows were given to this lane as already settled and were not re-derived: **Hubstaff** (https://hubstaff.com/bug-bounty and https://hubstaff.com/.well-known/security.txt — $100 USD per accepted unique bug, up to 14 business days, email `security@hubstaff.com`, no invite) and **Perlego**.

**A correction to the Perlego route.** Perlego's own `security.txt` gives the contact as `https://perlego.com/security-form` and the policy as the VRP PDF; the PDF itself says to report to `security@perlego.com`. Both routes are on Perlego's own surface, so the email route stands, but the form is the one their security.txt prefers and that is worth knowing before a report is composed.

**Counts from the 24 rows above (23 in the table plus Hubstaff):** 8 open with a named in-scope surface and a cash payout (PlayerAuctions, Spendesk, DoiT, Spreaker, Perlego, PubNub, Make, HaasOnline with four eligible classes), plus Hubstaff = 9. 3 open with no named scope (Cleeng, Aquanow, GoBright). 3 need a decision before any work (Swisscom account, Ory invite, FJDynamics NDA). 9 dropped for a stated reason (Red Sift, Lenskart, Expensify, Whatbox, Plain, LinkDM, Klook, LithicBlue, GoBright on money).

---

## 2. The queue, ranked with the non-web directive applied

His directive at 00:00 on 9 December: rank a mobile, Web3 or desktop programme with fewer hunters above a
crowded web programme of the same payout. Crowding is not measured for any of these rows, so the ordering
below uses the two things that are measured: **is the scope named and open with no account, and does the
scope include a non-web asset.** Ties break on the payout ceiling.

| rank | programme | why here | the one asset to start on |
|---|---|---|---|
| 1 | **DoiT** | open, named, no account, cash to $10,000, and its scope names mobile apps and browser extensions | `*.doit.com` — the web estate first, because the mobile apps are a later stage and the domain list is the named surface |
| 2 | **Spreaker** | open, named, cash $100–$1,000, and mobile applications are explicitly in scope | `*.spreaker.com` |
| 3 | **Perlego** | open, named, cash, mobile apps and extensions in scope, and it is already a live external target | `www.perlego.com` |
| 4 | PlayerAuctions | open, named, cash grid, fastest stated acknowledgement | `*.playerauctions.com` |
| 5 | Spendesk | open, named, cash to €2,000, but web-only and it forbids scanners | `app.spendesk.com` |
| 6 | PubNub | open, named, SDKs and client libraries in scope, payout unread | `pubnub.com` |
| 7 | Hubstaff | open, named by encouragement only, $100 flat | `hubstaff.com` |
| 8 | Make.com | open, named, already in the registry | `eu1.make.com` |
| 9 | HaasOnline | open, named, form route with no account, but money only for four classes and app/API need a licence | `haasonline.com` |

Nothing below rank 9 is queued: the rest are dropped, gated on a decision, or have no named scope.

**Web3: zero.** None of the 23 names a smart contract, a chain, a wallet or an on-chain asset in its scope.
FJDynamics is hardware and firmware, which is the closest thing to a non-web target on the list and it is
behind an NDA.

**Non-web in the list:** 6 of 23 name a non-web asset in scope — DoiT (mobile apps, browser extensions),
Spreaker (mobile applications), Perlego (mobile apps, browser extensions), Lenskart (Android, iOS),
FJDynamics (hardware, firmware), PubNub (SDKs and client libraries). 1 more has a desktop product that the
policy does not name: HaasOnline's TradeServer client, with only the three domains in scope.

---

## 3. The collection question: where the 3,000-plus programmes are

**Where it is.** `_ingest/scopes/` in `Tawffik/bounty-targets`. It is fed from the third-party mirror
`arkadiyt/bounty-targets-data`, `data/<platform>_data.json` — the source is named in `_ingest/INDEX.md`
("Scopes: `github get-file-content --owner arkadiyt --repo bounty-targets-data --path data/<platform>_data.json`")
and registered four times in `_ingest/sources.json`.

**How many rows it really holds: 188.** Not 3,000-plus.

| source | file | size on the mirror | rows landed in the estate |
|---|---|---|---|
| scope:intigriti | `data/intigriti_data.json` | 556,845 B | **138** |
| scope:yeswehack | `data/yeswehack_data.json` | 113,357 B | **50** |
| scope:hackerone | `data/hackerone_data.json` | 18,775,756 B | **0 — blocked** |
| scope:bugcrowd | `data/bugcrowd_data.json` | 1,222,439 B | **0 — blocked** |

**Why the two big ones hold nothing, concretely.** The GitHub contents API refuses any file over 1 MB and
`github get-file-content` returns an empty body instead of an error. Reproduced tonight:
`get-file-content --owner arkadiyt --repo bounty-targets-data --path data/hackerone_data.json` returns
`{"content":""}`. That is the same wall `_ingest/INDEX.md` records in one line ("The GitHub contents API
returns an empty body for those two files (over 1 MB, needs the raw media type)"). The two that landed are
the two under the limit. So the estate is not holding 3,000 programmes with 188 visible; it is holding
**188, and the largest two dumps — the ones that would take it past 3,000 — never arrived.** I could not
count the HackerOne dump from here: `web_fetch` truncates it at about 50 KB, so I will not put a number on
it. What is certain is that it is 18.8 MB, roughly 34 times the largest dump that did land.

**What fields a row carries.** The estate's record contract is
`{source_id, record_id, fetched_at, url, content_hash, data}`, and `data` for a scope row is
`{handle, name, platform, status, url, min_bounty, max_bounty, target_count, targets:{in_scope, out_of_scope}}`.
That is enough for payout, status and named assets. It is **not** enough for three of the six fields this
lane was asked to establish:

- **Access / invite required.** The upstream intigriti dump carries `tacRequired`, `twoFactorRequired` and
  `confidentiality_level`; the flatten dropped all three. The estate's 138 intigriti rows therefore cannot
  say whether an invite is needed. yeswehack survives only because `status` happens to be `public`/`private`.
- **Response-time commitment.** Absent for both platforms. The HackerOne dump carries
  `average_time_to_first_program_response`, `average_time_to_report_resolved` and
  `response_efficiency_percentage` — the fields that would answer it at scale — and those are in the file
  that never landed.
- **A join key.** Platform handles (`1passwordbugbountyprogram`) and estate folder names (`hubstaff`,
  `make-com`) share no identifier. A normalised-name join matches **0 of 188** rows against the programme
  folders in the repo.

**Why the radar does not read it.** Not a stale-data problem and not a different repo. Two mechanical reasons
and one design reason:

1. `radar/programme_board.py` reads three named files — `radar/sources/target-ranking-2026-12-06.md`,
   `radar/sources/sentiment-2026-12-06.md`, `radar/holdings.csv` — and nothing else. `_ingest/` was built a
   day later, on 2026-12-08 at 18:54, and no script in the repo reads `_ingest/scopes/`.
2. The two sources that hold the volume are at zero records, so even a wired reader would have found almost
   nothing until the fetch is fixed.
3. The schemas are different shapes: the board's input is a hand-kept markdown ranking with 65 rows; the
   scope snapshots are one JSON object per programme with a targets array. Nothing converts one to the other.

**What I did about it rather than making a third list.** I wrote `radar/scope_board.py` (delivered beside
this file) which reads `_ingest/scopes/<platform>/*.jsonl` and emits `radar/SCOPE-BOARD.md` and
`radar/scope-board.json`, in the same shape as `programme_board.py`: regenerate, never hand-edit, `--check`
fails on drift, and a source holding zero records is printed on the face of the board with its reason
instead of being counted as clean. Run against the real snapshots it reports:

```
rows 188 | pays (max bounty > 0) 105 | access stated open 50 | access missing 138
joined to an estate folder 0 | sources live 2 | sources blocked 2
```

The 138 `access missing` are the intigriti rows and they are missing because of the flatten, not because the
upstream lacks the field. **To make this collection actually useful it needs one re-pull that keeps
`tacRequired`, `confidentiality_level`, `twoFactorRequired`, and the HackerOne dump's three response-time
fields — and that needs a git clone or a raw fetch with a token, which is the same token the push lane is
already waiting on (COMMITMENTS #12, #50).** That is a decision for him, not a tool I can buy.

---

## 4. The non-web census, and whether the estate can test it

**In the 188 rows the estate actually holds:** 56 programmes (30%) carry a mobile target in scope (Android
31, iOS 30, mobile-application 4 — with heavy overlap); 13 carry a device, appliance or challenge target;
46 carry an `other` target the snapshot does not classify; only 2 are mobile-only with no web target at all
(BMW Group Automotive, Skoda Auto). **Web3: none.** Neither dump carries a smart-contract or chain asset type.

**In the 23 programmes verified above:** 6 name a non-web asset; 0 name Web3.

**Can the estate test any of it? No — and this is the gap, named rather than assumed.**
`Tawffik/security-stack` `CATALOGUE.md` carries the right tools — MobSF, frida, objection, RMS, apktool,
lamda for mobile; Ghidra, angr, Triton for binaries — and every one of them is marked *not installed or run*.
The catalogue says so itself in one line: "the mobile, cloud, binary, hardware and API tables: catalogued from
search metadata, none installed or run." There is no wallet, chain, Solidity or Foundry tooling in the
catalogue at all, so Web3 is not a gap in installation, it is a gap in the catalogue. The 86 stack rows in
`_knowledge/*/PRIMITIVES.md` are hybris, WordPress, Mattermost, Meddbase and four others — all web. The one
non-web primitive in the 62-row class library is C40, cross-chain messaging, which is a logic class and not
tooling.

So the honest position: the estate can rank mobile, device and Web3 programmes, and cannot test one of them
today. Making that real is a tooling and environment decision (mobile instrumentation needs a device or an
emulator and a signing path; desktop needs the binaries and a lab; Web3 needs chain access and wallet
tooling), and it is not something this lane should buy or sign up for.

---

## 5. What was started, in the estate's attempt shape

Two attempt files, both on the two programmes that are already authorised external targets, both read-only,
both on published in-scope assets, no account, no purchase, no email:

- `programmes/hubstaff/attempts/2026-12-09-cert-san-estate-map.md` — primitive C37, TLS certificate SAN read.
- `programmes/perlego/attempts/2026-12-09-cert-san-estate-map.md` — primitive C37, TLS certificate SAN read.

Each carries `map_missing` (neither programme has a `SYSTEM-MAP.md`), the transport named per section, the
status code beside every header row, the falsifier, and the control.

**What they produced.** Hubstaff's certificate names eleven hosts, four of which the policy page never
mentions: `account.`, `talent.`, `webhooks.`, `developer.`, `client-api.hubstaff.com` and `tasks.new`. Perlego's
names `countrycodeworker.perlego.com`, an internal-looking worker host on the public certificate. Neither is a
finding. Both are surface the policy page does not list, which is the material a scope decision needs: the
policy says "focus on" four Hubstaff products, and the certificate says the estate is at least eleven hosts.

---

## 6. Decisions needed from him

1. **The 22 forwarded domains were never given a per-domain yes.** `_shared/READ-FIRST.md` is absolute —
   "Never test a domain he has not authorised" — and records that the 22 "still need his yes before any
   work". Tonight's approval was for opening external-programme lanes generally, not a per-domain list. I
   have read their policies, which is public reading, and I have touched only Hubstaff and Perlego, which
   were already taken as live targets. **Which of the 23 may be tested, by name?** Without that the queue is
   a reading list.
2. **Swisscom needs an account** (portal registration). **Ory is a private HackerOne programme** (access
   requested by email). **FJDynamics needs an NDA signed and its contact address is obfuscated on the page.**
   Each is a stop, not a step: which, if any, does he want?
3. **Spreaker pays by PayPal and requires an account able to receive US payments.** Perlego excludes
   residents of sanctioned countries only, so Egypt is fine there. Does he have a PayPal that can receive
   from the US? If not, Spreaker drops off the queue.
4. **The token.** The 3,000-plus collection stays at 188 rows until a clone or raw fetch is possible, and
   that is the same GitHub token the push lane has been waiting on. One decision unblocks both.
5. **The non-web directive needs a tooling decision before it can produce a single finding.** Mobile,
   desktop and Web3 are all zero-capability today, catalogued but not installed. Which one is worth building
   first, given that building it is a week of environment work and not a purchase?

## 7. SoundCloud: the two-account rule, and a 404 that means nothing

Read 2026-12-09 from the programme's own page on its platform, with no login. Quotations are verbatim from that page; anything not in quotes is our reading of it. No host is named in this section on purpose: the programme has no directory in this tree, so a host named here would be a host no scope authorises. That absence is itself the finding, and it is why this note sits in the estate's programme notes rather than in a programme folder.

**Why this note exists.** The scope requires two accounts we both own. Out of scope is "Any situation that affects a user that is not expressly yours" and "Any vulnerability the demonstrated impact of which is limited to an account that you already have access to". So the only reportable shape there is one account acting on another's objects, both ours. A lane testing that shape with a single account would get a clean negative and report a clean programme.

**Published payout table:** P1 $4,100-$4,500, P2 $1,500-$1,750, P3 $600-$850, P4 $200-$250. 313 vulnerabilities rewarded; average payout $622.72 over the last three months; 75% of submissions validated within 7 days. A video recording of the steps is required with each submission.

**Closed before we start:** unauthorized access to paid features via direct API access (the artist analytics surface is the example the page gives) is temporarily out of scope, as is content injection in the rendered body of emails. Named focus areas: remote code execution, XSS with automatic replication or "wormability", account takeover, and access to non-streaming optimized audio. Requests to the GraphQL surface must carry the header `apollographql-client-name: bugbounty`, and input testing on real artist pages is forbidden - the page names one designated test page instead.

**The rule for this target that a later reader must not lose:** there, a 404 is two characters whether the router refused or an object was resolved and then refused, so a refusal is evidence of nothing at all. Spreaker told us three different things behind one status code and the prose separated them; SoundCloud tells us nothing behind one status code. The first lane that reads a 404 there will otherwise conclude something.
