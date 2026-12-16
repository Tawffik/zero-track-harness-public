# What we know - Swisscom, as of 2026-12-10 16:26 EET

**The answer in one paragraph.** Sixty-one matrix rows exist, and `CLASS-MATRIX.md` and `BOARD.md` agree on all sixty-one ids with none in one and missing
from the other. Thirty are closed negative, each with the control its own
definition named before the request went out. Eight are closed by exclusion, three are unmeasurable by design, and twenty
are still open. **There is no finding.** What twelve hours bought is a measured negative on every surface that can be
reached without a credential or a customer relationship, and a precise, short list of what a credential or a relationship
would buy next. The target is well defended on exactly the surfaces we could reach: the gates refuse before they route, the
token routes validate before they look up, the wildcard answers one way for 201 of 524 names with the rest classified, and the public collections return
what the public page already shows.

**How to read the tables.** Row state comes from `CLASS-MATRIX.md`, which governs when the board disagrees with it; the
counts below were taken from `BOARD.md` and the matrix at 16:26 and will move as lanes finish. In table 1 the carrier is
the file the matrix cell names for the measurement; where the cell names a pass rather than a file, the column says so
rather than inventing a filename. Table 2's third column is a resource, not a task. Table 3 is what no amount of lane
effort clears.

---

## 1. Closed tonight - 30 rows, and the sentence each one earns

| row | verdict | carrier | what it establishes |
| --- | --- | --- | --- |
| SW-M-AZ-01 | negative | `TENANT-MAP-2026-12-10.md` | There is no anonymous route to a tenant's theme or configuration: a non-existent id answers **404** and a live one answers **200** with the fields the public page already prints. |
| SW-M-AZ-02 | negative | `TENANT-MAP-2026-12-10.md` | A review token we do not hold answers **400 before any lookup**, so the review route validates its token before it reads anything. |
| SW-M-AZ-03 | negative | `AUTHZ-2026-12-10.md` §3 | Draft and edit-context reads on digitalone.ch answer **401** while published pages answer **200**: unpublished state is not anonymous. |
| SW-M-AZ-04 | negative | `SYSTEM-MAP.md` E8, `attempts/2026-12-10-SW-M-UD-02.md` | The `mcp` namespace publishes OAuth metadata because metadata is meant to be published, and every endpoint it names refuses **401**: no second handler behind one namespace. |
| SW-M-AZ-05 | negative | `attempts/2026-12-10-SW-M-AZ-05.md` | The storefront's `ownerid` is an existence oracle for storefronts - every live id gives the same **302** with an empty body, the invented id gives `CODE:404` - and not a way into the panel. |
| SW-M-AZ-08 | negative | matrix cell (path-walk pass) | A traversal past the club bundler answers **404** where the plain bundle answers **200**: the file read stays inside the bundle root. |
| SW-M-AZ-13 | negative | `attempts/2026-12-10-sw-m-az-13-support-namespace.md` | The support namespace answers **403** to a roleless bearer token and **401** to no token: it refuses before it authenticates. This also answers the cheapest check `CLIENT-CHECKS.md` named (§7 Check 2, the support account listing): that exact route
answers **403** to a roleless token and **403** to no token, so the hidden menu entry is not the only barrier. |
| SW-M-AZ-14 | negative | `attempts/2026-12-10-sw-m-az-14-public-change-status-oracle.md` | The public change-status route gives the same zero-byte **400** to a right-shape wrong token, a second one, a wrong-shape token and a different restaurant id, and **404** only when the token segment is missing: no oracle, no cross-tenant write. |
| SW-M-AS-05 | negative | `attempts/2026-12-10-sw-m-as-05-control.md` | The renovero gate answers **401 on every path including ones that cannot exist**, with a 404/200 control on the host without the gate: it refuses before it routes, so a 401 there is not a hit. |
| SW-M-AS-06 | negative | `IDENTITY-2026-12-10.md` §3 | Five registration-shaped paths answer **302 with 0 bytes** when the email step is removed, against the same paths with it present: registration cannot complete without its own step. |
| SW-M-AS-07 | negative | `attempts/2026-12-10-SW-M-AS-07.md` | The staging twin answers the same authorize request with **identical status and identical refusal vocabulary**, differing only in issuer and hostname strings: no twin drift. |
| SW-M-AS-08 | negative | matrix cell (`IDENTITY` §6) | A foreign `redirect_uri` gets a **400** envelope and an unregistered scope gets `invalid_scope` at the registered URI: exact-match redirect and per-client scope hold. |
| SW-M-IN-01 | negative | matrix cell (family-3 pass) | A quote and comment marker in the path answers the **same 404 as an invented uuid**: no SQL error surface. |
| SW-M-IN-02 | negative | matrix cell (family-3 pass) | Array-typed and JSON-body parameters answer the **same refusal as their scalar forms**: no type confusion. |
| SW-M-IN-03 | negative | matrix cell (family-3 pass) | `__proto__` through a JSON body produced no observable polluted prototype. |
| SW-M-IN-04 | negative | matrix cell (family-3 pass) | A conflicting `Content-Length`/`Transfer-Encoding` closed the connection with no smuggled prefix visible on the next request: no desync at the edge. |
| SW-M-IN-05 | negative | matrix cell (family-3 pass) | Template payloads come back **literally echoed**: no server-side template evaluation. |
| SW-M-IN-06 | negative | matrix cell (family-3 pass) | CRLF payloads arrive **encoded**: no header or filename injection. |
| SW-M-BL-02 | negative | `attempts/2026-12-10-sw-bl-02-booking-widget-api.md` | The booking widget's place configuration answers **200 / 5,789 bytes** for a real place and the same shape for two further foreign ids, with no elevation: the anonymous widget API does not hand over a foreign tenant's data. |
| SW-M-UD-01 | negative | `AUTHZ-2026-12-10.md` §3 | digitalone's public collections return **published fields only**, matching what the public page shows: nothing unpublished rides along. |
| SW-M-UD-02 | negative | `attempts/2026-12-10-SW-M-UD-02.md` | The `mcp` metadata document names only the three routes already counted and every endpoint it names refuses **401**: the metadata is not a map to anything open. |
| SW-M-UD-03 | negative | `attempts/2026-12-10-SW-M-AZ-05.md` | A live `ownerid` answers **302** and an invented one `CODE:404`, five ids each: the difference is by existence only, and it discloses nothing about the storefront. |
| SW-M-UD-05 | negative | `attempts/2026-12-10-SW-M-UD-05.md` | A malformed body gets the **same generic page as its well-formed twin** modulo a request id: the framework's error envelope does not change shape under attack. |
| SW-M-UD-06 | negative | `HOSTS-2026-12-10.md` | **201 of 524** wildcard names answer the same 302 as the invented name, and all 524 are classified: the wildcard is an estate map with one answer, not an inventory of live tenants. |
| SW-M-XS-01 | negative | matrix cell (reflected-input pass) | Both measured inputs return the payload **encoded or absent**, with the plain value as control: no reflected XSS. |
| SW-M-XS-06 | negative | `attempts/2026-12-10-sw-m-xs-06-cors-rerun.md` | CORS is **deny-by-default** for an unlisted origin on both renovero twins, with the no-`Origin` control: no credentialed cross-origin read. |
| SW-M-IF-01 | negative | matrix cell (wildcard pass) | A name the wildcard answers for answers the **same 302 as an invented name**: no vhost confusion. |
| SW-M-IF-03 | negative | `attempts/2026-12-11-sw-m-if-03.md` | MinIO answers **403 or 307 with no bucket name** to anonymous callers and an invented bucket answers the same: no bucket enumeration. |
| SW-M-IF-04 | negative | matrix cell (`SYSTEM-MAP` E15/E16) | `placeproxy` answers in **0.23 s** for a supplied URL against **0.62-0.70 s** for a real entry: it does not fetch what the caller supplies, and the timing control is the evidence. |
| SW-M-IF-06 | negative | `attempts/2026-12-11-sw-m-if-06.md` | No client secret in either public bundle: the only matches are the literal method name `client_secret_basic` and Apple's public client id. |

**Eight more rows are closed by exclusion, not by measurement**, and should never be counted as coverage: `SW-M-BL-03`,
`SW-M-UD-04`, `SW-M-XS-04`, `SW-M-XS-05`, `SW-M-CA-02`, `SW-M-TR-01`, `SW-M-TR-02`, `SW-M-IF-05` are `out-of-scope` in
`CLASS-MATRIX.md`. **Three are unmeasurable by design**: `SW-M-AZ-11`, `SW-M-AS-04`, `SW-M-BL-01` each need an identity the
programme cannot buy.

---

## 2. Still open - 20 rows, with the resource that would unblock each

| row | what the matrix says would open it | resource, stated as a resource |
| --- | --- | --- |
| SW-M-AZ-06 | two registered businesses, each reading the other's object | **two tenants** |
| SW-M-AZ-09 | one merchant account reading a second merchant's starter site | **two merchants** |
| SW-M-AZ-10 | a session minted by the panel app that ignores `ownerid` | **one merchant account** |
| SW-M-AZ-12 | the panel behind the 302, with a session | **one merchant account** |
| SW-M-BL-04 | one merchant's starter site edited under a second merchant's session | **two merchants** |
| SW-M-CA-01 | two tenant ids on one cached path, keys compared | **two tenants** |
| SW-M-AS-01 | the `f` return value held server-side against `state` | **one account, fresh context** (throttled tonight) |
| SW-M-AS-02 | session fixation through the pre-auth cookie | **one account, fresh context** (throttled tonight) |
| SW-M-AS-03 | one cookie scope over a parallel beta estate | **one account, fresh context** (throttled tonight) |
| SW-M-AS-09 | the post-login residual on the authorize request | **one account, fresh context** (throttled tonight) |
| SW-M-AS-10 | the consumer email-then-password-set flow | **a mailbox we control** (two already held; the captcha is the blocker) |
| SW-M-BL-05 | the open consumer registration and its hidden `Token` | **a third mailbox or a hand-run at the captcha** - his call, because it means answering a challenge |
| SW-M-BL-06 | the widget's API with a session | **one account** (throttled tonight) |
| SW-M-XS-03 | a tenant-scoped write with `X-XSRF-TOKEN` removed | **one MyLOCALINA account** - self-serve signup exists; registering is his decision |
| SW-M-XS-02 | the `f` value as it reaches client code | **nothing** - `filing gap`: the work is a write-up, not a request |
| SW-M-XS-07 | a hostname branch that decides the API path and the login state | **nothing for the resolution half**; one of the four in-scope names resolving for the rest |
| SW-M-AZ-15 | the authenticated `button-theme` namespace, twin of AZ-01 | **nothing** |
| SW-M-AZ-16 | the public widget path outside `/api/v1`, keyed by restaurant id, no credential | **nothing** |
| SW-M-XS-08 | per-origin CORS on `mylocalina.ch`, two requests | **nothing** |
| SW-M-IF-07 | the banner URL the proxy returns, fetched on a later call | **a host we control for the callback** |

**Four of these twenty need no resource at all** - `SW-M-XS-02`, `SW-M-AZ-15`, `SW-M-AZ-16`, `SW-M-XS-08` - and none of the
four carries a verdict tonight. Whether that is a scheduling gap or a deliberate hold is not recorded anywhere I can find,
and it is the one place where the record's own explanation is thinner than the record.

---

## 3. The walls - not blocked by effort, blocked by a decision or an external limit

| wall | what it holds shut | who could clear it | what clearing it would cost |
| --- | --- | --- | --- |
| **A merchant / tenant identity** | AZ-06, AZ-09, AZ-10, AZ-12, BL-04, CA-01, XS-03, and every authenticated check in `CLIENT-CHECKS.md` §7 | **him.** The line is already drawn: no invented business identity, no payment details, stop at a tax id or company number. A personal-name signup is inside it; a fabricated company is not | A real signup with a real identity, on a merchant platform that will verify it. It is also the binding constraint on the whole target, not on two steps |
| **A Swiss identity for the MyCOMMERCE Free-plan funnel** | AZ-09, AZ-10, AZ-12, BL-04 - the merchant rows, **if that funnel is the only route** | **him**, and it is a different question from the one above. Measured 16:32 (`attempts/2026-12-10-mycommerce-merchant-fixture.md`): the Free-plan form requires a **Swiss or Liechtenstein phone number and street address**, verified against Swiss Post's address service, and **files a sales lead in Swisscom's Salesforce CRM** under his name and email. It has no password field at all | His Swiss address and phone, if he has them and is willing to put them in front of Swisscom sales, plus acceptance that it creates a sales enquiry and a callback expectation rather than an account. **But this may not be the only route:** `attempts/2026-12-11-SW-M-BL-04-prerequisite.md` reached the panel's own register view - name, email, password, store after - on **config-b** at 16:22, and the same view is unreachable on config-h. The open check is whether that form submits; it is not a decision and not an identity  **Settled 2026-12-10 16:34: it is not the only route.** The panel's own register view submits on config-b with a name, an email and a password and created Store ID 146259252 with no Swiss identity at all. This funnel is the route a real customer is sent down and a fact about the product; it is not the way in |
| **The MyCOMMERCE register Turnstile, per network** | the second merchant tenant of our own: AZ-09, AZ-10, AZ-12, and the cross-tenant read that is the whole point of holding two. One merchant account is **held** (Store ID 146259252, 16:34) | **nobody tonight.** Four attempts measured it: config-b profile A with address 1 created the account; config-b profile A with a plus-address was refused; config-c, a fresh profile, was refused on its first attempt; config-b profile A with a second, different mailbox was refused with the widget verifying and the application rejecting the token. Profile ruled out, address ruled out | A different network, in the morning. One registration per network is the reading; the cost of clearing it is that the second tenant is not obtainable from this one tonight by any route a lane may take |
| **`login.search.ch`'s daily login limit** | AS-01, AS-02, AS-03, AS-09, BL-06 | **time.** It answered "Too many requests today" at 16:15-16:20 and a 07:00 wake is set to resume | Nothing but the wait. Working around it with a second context was ruled out and stays ruled out - that is how an account gets flagged |
| **One host: `login.search.ch`** | **six of the rows still unmeasured** - AS-01, AS-02, AS-03, AS-09, AS-10 and BL-05 - each of which needs a completed login or a completed registration on that one host. BL-06 sits beside them: it needs a session plus a place id we own. That is not six walls, it is one wall with six rows behind it, and it is the single largest block on the open board | **time** for the login half (a daily limit answered "Too many requests today" at 16:15-16:20, 07:00 wake set), and **nobody, by rule**, for the registration half | The wait costs nothing. The registration half costs a decision that has now been made and refused: main, 2026-12-10 17:14 - no hand-run on the captcha, tonight or later, because a person reading a sum for us is still us defeating a challenge. The sum is recorded as an observation about the register arm, not as a route to work around |
| **The registration captcha** | AS-10, BL-05 | **nobody.** Main, 2026-12-10 17:14: no hand-run on the captcha, tonight or later - a person reading a sum for us is still us defeating a challenge, and the plan says it is not in the plan | Nothing to gain by clearing it. It is written down as an observation about the register arm - the consumer registration is gated by a server-enforced arithmetic sum - and not as a route to work around |
| **A real guest review token** | confirming the review and change-status flows beyond their 400/404 shapes | **him**, or a tenant | A reservation at a Swisscom customer's restaurant. That is a write to a third party, which the programme's own constraints forbid - so this wall is closed by rule, not by effort |
| **A support or sales role** | the sharpest client-only item in `CLIENT-CHECKS.md` (§6 item 4, the `?accountId=` switch) | **nobody.** It is an internal role | Not purchasable at any price. AZ-13 measured the server refusing a roleless token, so the row is closed anyway; the observation is handed over, not worked |
| **Two console sessions, a registered OAuth client, an Entra-backed renovero account** | AZ-11, AS-04, BL-01 | the vendor, or a partner identity | Not obtainable from outside. These are the three rows the matrix calls unmeasurable by design |

---

## 4. The negative, stated plainly

A well-defended target produced **thirty closed negatives and no finding**. The negatives are not a thin result dressed up:
each carries the control its definition named in advance, and several are the kind that would have been findings on a
weaker target - an id-keyed public route that answers 404 for a non-existent id, a token route that validates before it
looks up, a support namespace that refuses before it authenticates, a wildcard that answers 524 names one way.

What is left is a target that is defended on everything reachable without a credential, and twenty open rows that are open
for one of two reasons: four need nothing and are unwritten, and sixteen need a resource - mostly the same one, a merchant
or tenant identity, which is his decision and not a lane's. **The binding constraint on this programme tonight is one
decision about one signup, and it is the same decision that gates the client-side permission inventory and both merchant
rows - with one exception that is a check rather than a decision.** The MyCOMMERCE Free-plan funnel needs a Swiss address
and phone that nobody has supplied and files a sales lead rather than creating an account, so that route is closed on
identity grounds. But the panel's own register view - name, email, password, store afterwards - was reached on config-b at
16:22 and is unreachable on config-h, so the merchant rows may be one config and one unsubmitted form away from a session.
That is the cheapest open thing on the target that needs no decision from him, and it is the first thing to try.

Two things worth his attention that are not rows: the estate's own count of runnable steps does not reconcile (`BOARD.md`
carries both readings rather than an average), and the four open rows that need no resource are the only place where more
lane hours would buy something tonight without a decision from him.
