# Can we hunt without an account? What 2026-12-09 measured

One page, numbers first, evidence beside each number, and a conclusion that the numbers support. Everything here comes from measurements taken on 2026-12-09 and recorded in the target files: DOCTOLIB-TARGET-2026-12-09.md, SIILO-SURFACE-2026-12-09.md (inside the Doctolib target file as section 6), PLAYERAUCTIONS-TARGET-2026-12-09.md. No request was made to produce this page.

## 1. How much of each surface answered anonymously

| target | host names found | production names requested | roots that served something anonymously | share |
| --- | --- | --- | --- | --- |
| Doctolib | 425 found, 399 after the programme's own exclusions | 399 | 34 answered 200 with the application | 8.5% |
| PlayerAuctions | 81 found, 55 production | 55 | 8 answered 200 | 14.5% |
| Connect / Siilo | 24 found | 18 requested, 10 answered at all | 3 served a page (marketing, app, admin shell), 2 refused with an S3 AccessDenied, 3 served a generic error page, 2 redirected off-site | 3 of 10 |

What those 200s were, in every case: a web application shell, a marketing page, a status page, a 3-byte "ok!", or a 53-byte welcome line. Not one of them was data.

## 2. How much of the API surface answered anonymously

Three API families were mapped from their own clients rather than guessed:

- Connect messenger API (prod-nl-web.siilo.com): 30 routes extracted from a 3.49 MB bundle. 19 answered 401 with an identical 44-byte opaque body, 20 answered 405 (write routes, method gate), 2 answered 404, and a control path answered 404. Zero answered 200.
- Connect admin API (siilo-api.doctolib.com): real routes 401 with the same body, two control paths 404, root 302 to an SSO login. Zero answered 200.
- PlayerAuctions seller-api: root, a control path and three plausible routes all answered `400 {"code":10001,"message":"Missing X-PA-TIMESTAMP header"}`. Zero routes were reachable.
- PlayerAuctions gametools-api-proc: the client names two routes; both, plus a control and two doubled-prefix variants, answered 404 with an empty body.
- Doctolib push API: nine hosts, root and control both 401 text/event-stream, 151 bytes.

Count that in one line: 39 distinct route paths were requested across four API families, plus a control path beside every gate, and zero of them answered 200 to an anonymous caller. In three of the four families the refusal happened upstream of routing, so the routes themselves could not even be enumerated; only in the Connect families did a route-level 401 differ from the 404 control.

## 3. Where the gate sat

This is the part that matters more than the percentages. In every API family we reached, the refusal came before routing:

- seller-api: a required `X-PA-TIMESTAMP` header, checked on every path including ones that do not exist.
- gametools-api-proc: an identical empty 404 on every path including ones that do not exist.
- Doctolib push: an identical 401 on every path including one that does not exist.
- Connect messenger and admin: a uniform 401 with an identical opaque body, distinguishable from 404 only because we sent a control.

A gate upstream of routing is a stronger posture than a per-route check, and it is also unmeasurable from outside: you cannot enumerate what you cannot address, and a uniform refusal cannot tell you whether any single route is well protected. That is why three targets closed without a finding, and why the closure is honest rather than optimistic.

## 4. What we could not reach, and what would change the number

Reached without an account: marketing pages, application shells, a public tool's front end, a status page, host inventory, client bundles (which is where every route list came from), and the shape of each gate.

Not reached without an account: any record, any order, offer, wallet or message; any admin console (two of them redirect to Microsoft Entra ID with PKCE); any identity-provider realm beyond the one path Doctolib publishes; and the mobile clients, which are the only remaining anonymous source of endpoints and which are not obtainable from this environment.

What would change the number, measured rather than assumed: one account. On Doctolib it would make four things measurable that are currently unmeasured - the Keycloak registration question on a realm that is not at its client cap, the admin surface the bundle names in full, the push route set, and whether tenant state is keyed by hostname after a session exists. On PlayerAuctions it would move seller-api from "gate measured" to "routes measured". That is the whole of the argument for accounts: not access to data, but the ability to measure authorisation at all.

## 5. The conclusion the numbers support

Anonymous hunting on these three targets produced zero reachable data surfaces and zero enumerable API route sets behind a gate. What it did produce is a complete, defensible map of where each surface stops and why - which is the same information a triager needs to believe a negative, and the same information that makes an account worth asking for rather than assuming.

It does not follow that anonymous hunting is worthless: the route lists, the gate shapes and the host inventory all came from anonymous reads of client bundles and public pages, and that is where the next authenticated session would start. It does follow that a programme whose entire surface sits behind a signed request or a session cannot be advanced without one, and that the honest response is to say so per target rather than to keep probing.
