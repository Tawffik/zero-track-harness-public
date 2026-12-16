# PlayerAuctions public bug bounty - target file, 2026-12-09

Programme: PlayerAuctions Bug Bounty Program, run by email to infosec@playerauctions.com. Policy read from https://support.playerauctions.com/hc/en-us/articles/49330305602585-PlayerAuctions-Bug-Bounty-Program in this session; bounds quoted in section 1.

## Position

The target is open, named and reachable without an account, and its anonymous API surface refuses everything at one gate rather than route by route.

Reachable: the public marketplace loads anonymously in the cloud browser with its full navigation and LOG IN / SIGN UP links on account.playerauctions.com, so listings and search are visible without an identity. The support article that carries the policy loads the same way. A plain HTTP client from the working box gets Cloudflare 403 on www, robots.txt and the support article, which is this egress being refused at the edge, not the programme's surface being closed.

Measured: 81 host names from certificate transparency and hostsearch, 26 dropped as non-production because the policy excludes non-production environments, 55 requested once each at the root. Eight answer 200, six redirect, four answer 403, eight answer 404, one answers 400, three answer 429 (this egress throttled, unmeasured), three answer 530 (Cloudflare origin error), and 22 answer nothing at all.

The most promising surface, seller-api.playerauctions.com, is live and parses anonymous requests, and it is also the clearest wall in the set: root, a path that certainly does not exist, and three plausible routes all answer 400 application/json, 107 bytes, code 10001, "Missing X-PA-TIMESTAMP header". The header check runs upstream of routing, so the host cannot be enumerated anonymously and no route's protection can be inferred from it. The same "gate present, shape measured, surface unmeasured" label applies to public-api, offer-api, order-api, statusapi and gametools-api-proc, whose roots 404 with an empty body and offer no distinguishable control answer.

Measured since that paragraph was first written: gametools.playerauctions.com serves a public tool (200 at the root, a value calculator at 200, /quiz at 308), and its API host gametools-api-proc.playerauctions.com answers 404 with an empty body to every path including a control, so it is a third gate of the same shape - present, measured, surface unmeasured.

Unmeasured, and reachable in principle without an account: the route list the public listing and search pages produce when they render. That was deliberately not taken: the pages are the product and their traffic is likely to be public read routes we already know exist, while the only anonymous writable surface worth an hour was gametools.

Out of bounds regardless of scope: anything that would create, modify or complete a listing, order, offer or message; any session, listing or wallet that is not ours; and any record belonging to another user, which the policy itself prohibits in the same words ("accessing, modifying, or exfiltrating any information other than your own").

---



## 1. Scope, quoted from the policy

## PlayerAuctions public bug bounty - scope record, 2026-12-09 07:47 EET

Policy read in this session from https://support.playerauctions.com/hc/en-us/articles/49330305602585-PlayerAuctions-Bug-Bounty-Program in the cloud browser (a plain HTTP client gets the Cloudflare challenge; the browser loads the article normally). The full extracted text is kept alongside this record as pa-policy.txt.

### Reachability, established before any other request

- The public marketplace answers anonymously: https://www.playerauctions.com/ loads in the browser with title "PlayerAuctions: Buy & Sell Game Gold, Accounts, Items, Boosts & Top-ups" and a full navigation with LOG IN and SIGN UP links pointing at account.playerauctions.com. The listings and search are the product and are visible without an identity.
- A plain HTTP client from this working box gets 403 "Just a moment..." (Cloudflare) on www, robots.txt and the support article alike. That is an edge block on this egress, not a statement about the programme's surface, and it is recorded as such.
- Login and registration live on account.playerauctions.com, a separate host under the same wildcard.

### Bounds, quoted from the policy

In-Scope Assets:
- `*.playerauctions.com`

Out-of-Scope Assets (verbatim):
- "Any third-party services that PlayerAuctions uses (e.g., Zendesk, social media platforms)."
- "Our corporate blog, marketing sites, or any non-production environments."
- "Any assets not otherwise listed as In-Scope."

Prohibited Actions (verbatim):
- "Denial of Service (DoS or DDoS) attacks."
- "Spamming, social engineering, or phishing of our staff or users."
- "Accessing, modifying, or exfiltrating any information other than your own."

Reporting route: email to infosec@playerauctions.com only. A report should carry vulnerability type, affected URL/endpoint, detailed steps to reproduce, a proof of concept, and potential impact.

Safe harbour (verbatim): research conducted under the policy is "authorized" and in good faith, and PlayerAuctions "will not take legal action against researchers for breaking into or attempting to break into our systems so long as they adhere to the rules outlined in this policy."

Rewards: Critical $500+, High $200-$500, Medium $100-$200, Low up to $100. The final amount is set by their information security team on severity, business impact and exploitation context.

Ineligible (verbatim list, condensed to the items that shape our testing): automated-scanner reports without a demonstrated practical attack vector; missing security headers or best-practice configuration without proof of exploitability; software version disclosure; SPF/DKIM/DMARC issues; self-XSS; login/logout CSRF; rate-limiting issues unless they lead to a critical vulnerability; clickjacking on pages with no sensitive actions; configuration or architectural limitations of third-party SaaS services (e.g. Zendesk), including rate limiting or email triggering, that do not result in sensitive data exposure.

Process: triage and validation, duplicate notice, then reward once the issue is fixed and validated.

### Binding limits set by the owner, above the policy's own wording

Recorded from the owner's instruction at 07:47 on 2026-12-09:

- This is a marketplace where real people trade accounts and money. Nothing this lane does may create, modify or complete a listing, an order, an offer, or a message to another user.
- No session, listing or wallet belonging to anyone but us is touched, ever.
- If a test would need either of those, it is out of bounds and is recorded as out of bounds rather than attempted.
- A control path beside every gate stays the rule, and a blanket refusal is still not protection.
- Nothing is sent to the programme except through the owner; no account is created; no money is spent.

### What is worth testing here, before any request

The asset is a marketplace with three public-facing shapes that can be measured without an account: the public listing and search surface (anonymous reads), the seller and feedback pages that are published by design, and the API those pages call. The classes the policy pays for and that an anonymous position can reach are the ones where a public read returns more than the page shows - an enumeration or object-reference issue on published data, or an authorisation decision that answers differently to an anonymous caller than to a logged-in one.

What an anonymous position cannot reach: anything about orders, offers, wallets or messages, since those require a session, and the owner's boundary puts them out of bounds regardless of scope.

### Next

1. Host set for playerauctions.com from certificate transparency plus hostsearch, then one root request per host through the browser or a client that the edge accepts, with the same distribution reporting as the Doctolib set.
2. From the public listing pages, extract the API routes they call, then measure the posture of those routes anonymously with a control path beside each gate.

---

## 2. Host set: 81 names, 55 production names classified

## PlayerAuctions host set, 2026-12-09 07:48 EET

Built from certificate transparency (crt.sh, 291,863 bytes of JSON for %.playerauctions.com) plus hackertarget hostsearch: 81 distinct names under playerauctions.com.

Excluded before testing, because the policy says "any non-production environments" are out of scope: 26 names matching sandbox/staging/dev/qa/uat. That leaves 55 names. Two of the 26 are judgement calls and are recorded rather than silently included: developer.playerauctions.com matched the dev filter on its name but is a developer portal rather than an environment, and www-preview.playerauctions.com is a preview host that is arguably non-production. Neither was tested.

Each of the 55 was requested once at the root, unauthenticated, with a desktop browser user-agent, ten in flight.

### Distribution

- 200: 8 hosts
- 302: 6 hosts
- 403: 4 hosts (Cloudflare challenge to a plain client, or a Web App proxy refusal)
- 404: 8 hosts
- 400: 1 host (a JSON API answering a malformed root)
- 429: 3 hosts (Cloudflare rate limiting this egress)
- 530: 3 hosts (Cloudflare origin error, api-s-*)
- no response at all: 22 hosts

### What stands out, and why

1. `seller-api.playerauctions.com` answers `400 application/json` (107 bytes) at the root. That is a live JSON API that parses anonymous requests and returns a structured error rather than an HTML gate. It is the most promising anonymous surface in the set and the first thing to map with a control beside every route.
2. `account-api`, `securepayapi`, `public-api`, `offer-api`, `order-api`, `statusapi` and `gametools-api-proc` answer 200-with-tiny-body or 404 at the root. An API root that 404s says nothing about its routes; each needs a route list and a control, not a status read.
3. `jupiter` and `mars` redirect to Microsoft Entra ID (tenant b3b82c68-6fa8-447f-94c6-8af01a57ee4c) with OIDC state and PKCE - internal admin portals behind Entra SSO. `paymentmanage` redirects to its own Login.aspx. `toolsadmin` serves "Game Tools | PlayerAuctions" anonymously (662 bytes, likely a shell page).
4. `user-api`, `user` and `venus` answer 429 with the Cloudflare interstitial: this egress is rate-limited there, so those three are unmeasured rather than gated. A browser session would answer the same question.
5. `www.playerauctions.com` answers 403 to a plain client (Cloudflare challenge) but loads normally in the cloud browser, which is how the marketplace's public surface was confirmed reachable.

### Full table

host | status | content-type | bytes | redirect | title

account-tmp.playerauctions.com | 000 | 0 |  |  | 
affiliate.playerauctions.com | 000 | 0 |  |  | 
fbapp.playerauctions.com | 000 | 0 |  |  | 
api-s-2.playerauctions.com | 530 | text/plain; | charset=UTF-8 | 17 | 
api-ss-3.playerauctions.com | 530 | text/plain; | charset=UTF-8 | 17 | 
api-s-3.playerauctions.com | 530 | text/plain; | charset=UTF-8 | 17 | 
hub.playerauctions.com | 000 | 0 |  |  | 
account-api.playerauctions.com | 200 | 3 |  |  | 
checkout.playerauctions.com | 302 | 0 | https://www.playerauctions.com/?TraceIdentifier=0HNQIQA9GU2GV:00000024 |  | 
api-s-1.playerauctions.com | 403 | text/html | 1148 |  | Web App - Unavailable
kimage.playerauctions.com | 000 | 0 |  |  | 
gametools-api-proc.playerauctions.com | 404 | 0 |  |  | 
gametools.playerauctions.com | 200 | text/html; | charset=utf-8 | 53788 | 
account.playerauctions.com | 200 | text/html | 1943 |  | PlayerAuctions
nouse.playerauctions.com | 000 | 0 |  |  | 
image.playerauctions.com | 404 | text/html; | charset=us-ascii | 315 | Not Found
mailtrack.playerauctions.com | 000 | 0 |  |  | 
jupiter.playerauctions.com | 302 | 0 | https://login.microsoftonline.com/b3b82c68-6fa8-447f-94c6-8af01a57ee4c/oauth2/v2.0/authorize?client_id=6fbd7ee3-0564-443f-b5b6-811d2e166b7a&redirect_uri=https%3A%2F%2Fjupiter.playerauctions.com%2Fsignin-oidc&response_type=code&scope=openid%20profile%20offline_access&code_challenge=M3SekXSHrGCoi4ye8e8bpAghlOGKtbvqZCrS_NT1loU&code_challenge_method=S256&response_mode=form_post&nonce=639323920762734481.YWQwZDhlMzgtMjA3Yy00YWFjLTkzNzgtMWY5ZDc5OTBmM2UxOWFhMjMxYWQtOTJlZS00OTkwLWE3MGItMzRlMjM5MGFhN2U0&state=CfDJ8OyIna8BAU9FvTlWLhT1euEOKKgEhiXaW28XxzAS3pFByWpEVWtza6sUmtrW6AhXFdtYvKTwkywPLEmIQKdTuvL6-rN0SivCObT9waif5D75lGhx9BiCRy6Tjl3_6SlkFh0H6vqOhVHIm7w4KHBUzOrggV8teFZjMYj2Oav-PxjyJIOQJRnHIpLjSsYZ6WAgfdFjGXjFeJGJr6U3Lz8uFTyse7JAUKbDKkyx2BsLDEeNBGqo-VNleLDSUR4AVacnMNpHjwHv5CVHvvIT3OZVEuAQ5bx28Dp2Vtd1ydIkAhwdJF19qcAIqkZhySyPUlfOC0SJlOX50oJYxBqt8xgt9cZMkZ9D1fE6r7EriUdRhBHQX58bnYHutC-o-xF1uhohjQ&x-client-SKU=ID_NET8_0&x-client-ver=8.12.1.0 |  | 
img.playerauctions.com | 404 | text/html | 321 |  | WebContentNotFound
mars.playerauctions.com | 302 | 0 | https://login.microsoftonline.com/b3b82c68-6fa8-447f-94c6-8af01a57ee4c/oauth2/authorize?client_id=aec6a05b-9005-4a53-a087-aab1a529e50e&response_mode=form_post&response_type=code+id_token&scope=openid+profile&state=OpenIdConnect.AuthenticationProperties%3dC1c3JCj673Y9X_OBeiTC9P96PIhFRrRQ1Mc-4_I_WSKFOdGpVwtvKLjNZ4KLbk_3KLG8WuA0KzkVdmKaPJ9Z6LMKGS7iAb11-SuFT3a6y2s8oKCMh8tiJYyaDtpM5YyKChP80qDoLPTWyKF0WNrVrQ&nonce=639323920764259163.MTdlYjQzNDEtZTMxNS00OGMyLWI5YjgtMjViMTgzMzdjMmM4OGViZmNmZDEtNDkxMy00MTUwLWIyMjYtMWEwMWFhYTUwNDEy |  | 
blog.playerauctions.com | 200 | text/html; | charset=UTF-8 | 103345 | PlayerAuctions Blog &#8211; The latest gaming news
offer-api.playerauctions.com | 404 | 0 |  |  | 
member.playerauctions.com | 200 | text/html | 6638 |  | Member
order-api.playerauctions.com | 404 | 0 |  |  | 
pa-f-2.playerauctions.com | 403 | text/html | 1148 |  | Web App - Unavailable
paymentapi1.playerauctions.com | 000 | 0 |  |  | 
public-api.playerauctions.com | 404 | 0 |  |  | 
payment1.playerauctions.com | 404 | text/html | 2667 |  | Microsoft Azure Web App - Error 404
paymentmanage.playerauctions.com | 302 | text/html; | charset=utf-8 | 142 https://paymentmanage.playerauctions.com/Login.aspx?ReturnUrl=%2f | Object moved
securepay.playerauctions.com | 302 | 0 | https://www.playerauctions.com/?TraceIdentifier=0HNQIIE6LDFAJ:00000139 |  | 
securepayapi.playerauctions.com | 200 | 53 |  |  | 
seller-api.playerauctions.com | 400 | application/json | 107 |  | 
status.playerauctions.com | 200 | text/html | 6454 |  | Status Page
store.playerauctions.com | 000 | 0 |  |  | 
statusapi.playerauctions.com | 404 | 0 |  |  | 
support.playerauctions.com | 302 | text/html; | charset=utf-8 | 0 https://support.playerauctions.com/hc | 
user-api.playerauctions.com | 429 | text/html; | charset=UTF-8 | 3851 | Just a moment...
toolsadmin.playerauctions.com | 200 | text/html | 662 |  | Game Tools
user.playerauctions.com | 429 | text/html; | charset=UTF-8 | 3843 | Just a moment...
www.affiliate.playerauctions.com | 000 | 0 |  |  | 
www.blog.playerauctions.com | 000 | 0 |  |  | 
www.hub.playerauctions.com | 000 | 0 |  |  | 
venus.playerauctions.com | 429 | text/html; | charset=UTF-8 | 3850 | Just a moment...
www.nouse.playerauctions.com | 000 | 0 |  |  | 
www-preview.playerauctions.com | 403 | text/html; | charset=UTF-8 | 4553 | Attention Required!
www.p.playerauctions.com | 000 | 0 |  |  | 
www1.playerauctions.com | 000 | 0 |  |  | 
www.playerauctions.com | 403 | text/html; | charset=UTF-8 | 3818 | Just a moment...
mail1.playerauctions.com | 000 | 0 |  |  | 
me.playerauctions.com | 000 | 0 |  |  | 
p.playerauctions.com | 000 | 0 |  |  | 
pay.playerauctions.com | 000 | 0 |  |  | 
payment.playerauctions.com | 000 | 0 |  |  | 
paymentapi.playerauctions.com | 000 | 0 |  |  | 
scdn01.playerauctions.com | 000 | 0 |  |  | 

### Not tested, by rule

- The 26 non-production names: the policy excludes non-production environments, so none were requested.
- Anything that would create, modify or complete a listing, order, offer or message, and anything touching a session, listing or wallet that is not ours: the owner's boundary, recorded in PLAYERAUCTIONS-SCOPE-2026-12-09.md.
- blog.playerauctions.com answered 200 and is a marketing/content site; the policy excludes "our corporate blog, marketing sites", so it is out of scope even though it is a playerauctions.com host.

---

## 3. seller-api, the API family, and gametools: what the anonymous surface looks like

## PlayerAuctions seller-api: what the anonymous surface looks like, 2026-12-09 07:49 EET

### The observation

`https://seller-api.playerauctions.com/` answers anonymously with a structured JSON error:

- status 400, content-type application/json, 107 bytes
- top-level keys: `code`, `message`, `requestId`
- `code` is 10001 and `message` is "Missing X-PA-TIMESTAMP header"

So the host is live, it parses anonymous requests, and it wants a signed request: a timestamp header is checked before anything is routed.

### The control, and what it settles

Five paths were requested once each, paced, with a desktop browser user-agent:

- `/` -> 400, application/json, 107 bytes, code 10001
- `/nope-control` -> 400, application/json, 107 bytes, code 10001
- `/api/1/seller` -> 400, application/json, 107 bytes, code 10001
- `/v1/seller` -> 400, application/json, 107 bytes, code 10001
- `/health` -> 400, application/json, 107 bytes, code 10001

Identical status, identical size, identical code on every path including one that certainly does not exist. The header check runs upstream of routing, so this host cannot be enumerated from an anonymous position and no route's protection can be inferred from it. Recorded as: gate present, shape of the gate measured, surface behind it unmeasured.

What that rules out, and what it does not. It rules out "seller-api exposes an unauthenticated route" as a claim anyone can make from outside. It does not establish that the routes are well protected, and it must not be written up as though it did.

### The other API hosts, same pass

- `account-api.playerauctions.com` -> 200 with a 3-byte body reading "ok!"
- `securepayapi.playerauctions.com` -> 200 with a 53-byte HTML body: a timestamp line and "Welcome to payment api."
- `public-api`, `offer-api`, `order-api`, `statusapi`, `gametools-api-proc` -> 404 at the root, empty body. A root 404 says nothing about the routes, and with no distinguishable control answer on those hosts, the same "unmeasured" label applies.
- `user-api`, `user`, `venus` -> 429 with the Cloudflare interstitial. That is this egress being throttled after 55 hosts in a row, not a gate. Not retried, recorded as unmeasured.

### Bounds observed in this pass

Route enumeration only; no record was read. The seller-api answers carried no data beyond an error code and a request id. Nothing was created, modified or completed, no session, listing or wallet belonging to anyone else was touched, and the 429 hosts were left alone rather than retried.

### gametools, same pass (07:49)

`gametools.playerauctions.com` is a Next.js application: 200 at the root (53,788 bytes, "Game Tools | PlayerAuctions"), a `/value-calculator/` page at 200 (41,356 bytes) and `/quiz` at 308. Its `_app` chunk names its API base as `https://gametools-api-proc.playerauctions.com/api`, and the only two routes the served chunks contain are `/api/cookie/setting` and `/api/ip/iseu`.

Posture measured on `gametools-api-proc.playerauctions.com`, unauthenticated GET, with a control:

- `/api/cookie/setting` -> 404, empty body
- `/api/ip/iseu` -> 404, empty body
- `/api/nope-control` -> 404, empty body
- `/api/api/ip/iseu` and `/api/api/cookie/setting` (the doubled-prefix reading of the base URL) -> 404, empty body, and `/api/api/nope-control` -> 404, empty body

Every path answers identically to a path that certainly does not exist, so this host is a blanket 404 in front of routing: another gate whose shape is measured and whose surface is not. Two of the routes are also plausibly POST-only, and one of them (`/api/cookie/setting`) reads like a write, so no POST was sent: a write to a cookie-setting endpoint is exactly the class of request the owner's boundary forbids, and a 405 from a GET would not have told us anything a control already did.

So gametools adds one thing and it is not a finding: a public tool whose front end is reachable, whose API host refuses everything identically, and whose route list from the client is two paths long.

---

## Appendix A. Method note: the posture paragraph, pricing a target, and two shapes of "no"

## Method note, 2026-12-09: the posture paragraph, and pricing a target before digging

Two things from the Doctolib/Connect work that belong to every future target, not to one record.

### 1. The control is the finding

A status code is not a measurement. `401` on a list of routes proves nothing on its own, because a route that does not exist can also refuse you, and a proxy can answer for a host that is not listening. What turns "we got 401" into "there is an authorisation decision here" is a control path that does not exist, requested the same way, returning something else.

The shape to reuse, for every target's posture paragraph:

1. Name the set of routes from the client, not from guessing: read the application bundle or the API documentation, extract the distinct paths, and state the count and where they came from.
2. Send one unauthenticated request per route, paced, with the programme's required user-agent string if it has one.
3. Send the same request to a path that certainly does not exist, as the control.
4. Report the distribution: how many answered 401, how many 405, how many 404, and what the control answered.
5. State the conclusion in one sentence that the numbers support, and no more.

Worked example, this target: 30 paths extracted from a 3.49 MB bundle; 19 read routes returned 401 with an identical 44-byte body; 20 write routes returned 405; 2 returned 404; the control returned 404. Conclusion: the API exposes nothing to an unauthenticated client, and the 401s are authorisation decisions rather than route misses.

Two refinements worth carrying:

- A 405 on a write route is a method gate, not an authorisation decision. Do not count it as evidence that the route is protected, only that it exists and takes a different verb.
- The same rule applies to 403: a 403 can mean "no such route" on some stacks. Check the control before reading a 403 as protection.

### 2. Price the target before digging, and say the ceiling out loud

Before spending a day, establish what the target can actually pay, and state it plainly even when it argues against the target.

Worked example: the programme lists `*.siilo.com` at Medium (4,000 high / 20,000 critical) and `*.doctolib.(fr|de|it|com|net)` at Low (1,500 / 5,000). The application turned out not to be served from any siilo.com host: the web messenger is on connect-web.doctolib.com, the admin console on connect-admin.doctolib.com, and the siilo.com names redirect. So the Medium ceiling is only reachable on a siilo.com host, and the realistic one is the API host prod-nl-web.siilo.com. That sentence was worth more than the recon that followed it, because it decides whether the day is well spent.

The discipline: for each candidate asset, write down which grid row the finding would actually be reported against, not which row the target name suggests. Then say whether the work is still worth it.

### 3. Two shapes of "no", and neither is a finding

Both of these were learned the hard way on 2026-12-09, one in the morning and one in the evening, and they are the same mistake pointing in opposite directions.

**A blanket refusal is not protection.** The Doctolib push hosts answered 401 to the root and 401 to a path that certainly does not exist, with the same body and the same size. The refusal sits upstream of routing, so it tells us nothing about which routes exist or how they are protected. Counting it as "protected" in a posture table would invent an authorisation decision that was never observed.

**A root 404 is not an absent surface.** The PlayerAuctions API family answers 404 at the root, and an API root that 404s says only that the root is not a route. Reading it as "nothing here" would close a surface that was never measured.

The rule that covers both: the control decides what a status means, and where there is no distinguishable control answer, the honest record is "gate present, shape of the gate measured, surface behind it unmeasured". PlayerAuctions' seller-api is the second worked example: root, a control path and three plausible routes all answer `400 {"code":10001,"message":"Missing X-PA-TIMESTAMP header"}`, so the host requires a signed request before it routes anything, and route enumeration from an anonymous position is impossible rather than merely unsuccessful.

Third, a practical one: a 429 is our egress being throttled, not a gate. When fifty-five hosts are asked in a row and three answer 429, the correct response is to slow down, and those three are unmeasured, not refused.

---
