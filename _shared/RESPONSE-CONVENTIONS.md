# RESPONSE CONVENTIONS - where the answer lives, per host

Built 2026-12-11 00:20-00:21 EET by the infra lane, from measurement, not from reading. **One anonymous request
and, where a second state was obtainable, one request in a state we knew**; the table records which field actually
differed. Where no second state could be had, the row says `status-only, unverified` rather than guessing.

**Why this file exists.** `SYSTEM-MAP.md` A4 was a reader taking one field of a response and drawing a conclusion
the rest of the response contradicted. Two of tonight's findings are the same shape: a host whose status is chosen
by User-Agent, and a host where the status is `200` and the body says `404`. This file is the lookup that stops the
next one: before a row is closed on a status, check what that status means **on that host**.

## The four places an answer can live

1. **The status code.** Only trustworthy where a control path that cannot exist returns a different status. Every
   row below marked `status` was measured that way.
2. **The body.** Two `200`s can be a pass and a refusal, and on two hosts below the body contradicts the status
   outright.
3. **A header.** `www-authenticate` on the mcp namespace carries the OAuth resource metadata inside a 401
   (`SYSTEM-MAP.md` E8), and `allow:` distinguishes the renovero gate from the open host
   (`attempts/2026-12-10-sw-m-as-05-control.md`). A status alone loses both.
4. **The redirect target.** `my.mycommerce.shop` sends a live `ownerid` to a login URL that carries the id back and
   an invented one to a 404, so the pair is the decision and the target is the evidence.

## The table

`invented` is always `/this-path-cannot-exist-8f3a1q`, one request, no payload, marker UA, unless the row says
otherwise. Measured 2026-12-11 00:20 EET.

| host | a real request | the control | where the answer lives |
| --- | --- | --- | --- |
| `www.localcities.ch` | `/` 302 Apache | invented 404, 13,618 bytes | **status** |
| `info.localcities.ch` | `/` 200, 1,111,984 bytes **with the marker**; **403, 9,159 "Checking Your Request" with a browser UA** | invented 404, 2,044 | **status, and the status itself is User-Agent selected** - read it with the marker or not at all |
| `club-admin.localcities.ch` | `/` 302 Apache | invented 404, 817 | **status**; 817 bytes is this application's own 404 |
| `municipality-admin.localcities.ch` | `/` 302 Apache | invented 404, 817 | **status** |
| `app.localclubs.ch` | `/` 200, 878 bytes (S3) | invented **200, 878 bytes, byte-identical** | **nowhere.** The bucket answers 200 to any path. A 200 here means the bucket answered, not that the object exists |
| `form.localclubs.ch` | `/` 200, 878 bytes (S3) | invented **200, 878 bytes** | **nowhere**, same as above |
| `community.localclubs.ch` | `/` 200 Vercel | invented 404, 10,700 | **status** |
| `localclubs.ch` | `/` 200 Apache | invented 404, 355 | **status** |
| `mylocalina.ch` | `/` 200 | invented 404, 129 | **status**; a 129-byte 404 is the smallest in the estate and the easiest to mistake for a proxy error |
| `my.mycommerce.shop` | `/edit-starter-site?ownerid=100489072` **302** to `/cp/?return_url=...ownerid%3D100489072` | `ownerid=999999999` **404**, 21 bytes | **status, and the redirect target carries the id** |
| `imgproxy.renovero.ch` | `/` 200 | invented 404, 11 bytes | **status**; an 11-byte body is imgproxy's own 404, not the product's |
| `rest-api.renovero.ch` | invented path 401, 0 bytes | a second invented path 401, 0 bytes; `OPTIONS` on `www.renovero.ch` answers `allow: GET,HEAD` | **status plus header.** The gate is uniform, which is why AS-05 needed the `allow:` control on the other host |
| `www.renovero.ch` | invented path 404, 42,637 bytes, Google Frontend | - | **status**; the body is a full styled page, so a 404 here looks like content |
| `search.ch` | `/` 200 Apache | invented 404, 21,907 | **status**, full styled body |
| `api.search.ch` | `/` 200 Apache | invented 404, 18,924 | **status**, full styled body |
| `login.search.ch` | `/login` **200, 19,774 bytes, a sign-in form**; 19,766 under a browser UA | invented 404, 14,226 | **the body.** A 200 here means "here is a form", never "you are signed in". The 8-byte gap between the two UAs is the `ua-os-*` class list, not a difference in access |
| `placeproxy.localsearch.ch` | `?input=<real phone>` **200**, 3,435 bytes, carries a banner URL | `?input=<invented>` **200**, 3,659 bytes, "Der Eintrag wurde nicht gefunden" | **the body only.** Two 200s; the status carries nothing |
| `bookingwidget.local.ch` | `POST .../places/<real slug>/widget-configuration` **200**, 5,789 bytes of JSON | `POST .../places/this-place-cannot-exist-8f3a1q/...` **200**, 58 bytes, body `{"message":"The resource could not be found","status":404}` | **the body, and it contradicts the status.** The HTTP status is 200 and the application status in the body is 404. A row closed on "200" here is closed on nothing |
| `auth.localsearch.ch` | `/` 302 to `/login` | invented **302 to `/login`** | **nowhere on a path.** This host redirects anything to its login, so a 302 to `/login` is a route miss, not an access decision. Its access answers are at the authorize endpoint: 400 on a foreign `redirect_uri`, and the error delivered to the registered URI |
| `auth.local.ch` | `/` 302 to `/login` | invented **302 to `/login`** | **nowhere on a path**, same |
| `auth.staging.local.ch` | `/` 302 to `/login` | invented **302 to `/login`** | **nowhere on a path**, same |
| `digitalone.ch` | `/` 200 Apache | invented 404, 21,435 | **status**, full styled body |
| `s.localcities.ch` | `/` **403 `AccessDenied` from MinIO with the marker**; **307 to `http://s.localcities.ch:9001` from Apache with a browser UA** | invented bucket 403 with the caller's own name echoed back | **status, User-Agent selected, and the body echoes the caller's input.** Two fronts; see `FRONT-READING-2026-12-11.md` |

## The three ways a status lies on this estate

1. **A 200 that is a catch-all.** `app.localclubs.ch` and `form.localclubs.ch` answer 200 to a path that cannot
   exist, byte-identical to the root. `bookingwidget.local.ch` answers 200 to a path that cannot exist with the
   application's own 404 inside the body. On those three, a 200 is not an answer.
2. **A 200 that is a form.** `login.search.ch/login` is 200 with a sign-in prompt, and it is 8 bytes different
   under a browser UA. A row that reads "200" there as "reachable" has it backwards: 200 means the caller is not
   signed in.
3. **A status chosen by User-Agent.** `s.localcities.ch` answers 403 or 307 for the same path in the same minute
   depending on the UA, and `info.localcities.ch` answers 200 or a 403 challenge. Both are recorded in
   `FRONT-READING-2026-12-11.md`. **A status on either host without its UA is not evidence.**

And one that is not a lie but a trap: `www.renovero.ch`, `search.ch`, `api.search.ch`, `digitalone.ch` and
`placeproxy` all return full, styled, content-sized pages on a path that cannot exist. Body size is a fingerprint of
which application answered, never a signal that something was found.

## The rule this file asks a lane to follow

Before a row is closed on a status, that row states which of the four carriers its host uses and the control that
proves it. Where the answer is in the body, the row quotes the body field, not the status. Where the status is
User-Agent selected, the row names the UA. Where there is no control path - `app.localclubs.ch` is the case - the row
says the host cannot answer the question and does not close on it.

## What this file does not cover, and what would change it

- Every row is **anonymous**. `status-only, unverified` applies to any row that needs an authenticated second state
  and could not get one; none of the rows above was measured with an account, and this lane has none.
- A host whose answer lives in a header beyond `www-authenticate` and `allow:` was not found. If one turns up, it
  belongs here with its request.
- A fourth front, or a host that changes carrier between requests, would make the table unsafe: it is a snapshot of
  one hour on 2026-12-11, and the reverser for any row is a control request that returns the same thing the real
  request did.

## `mylocalina.ch` - the framework and the application are separable

Added 2026-12-10 16:26 EET. This host answers in **eight** distinguishable shapes and the status alone never decides.
`server: Google Frontend` / `via: 1.1 google` on `/api/*`, `server: UploadServer` on `/`, so the edge is transparent -
it forwards invented paths and arbitrary POST bodies to the application. What matters is which layer spoke:

- `{"timestamp","status":404,"error":"Not Found","path":...}` = **framework**, no handler matched. A route miss. The
  `path` echoes the caller's own request, so it is not evidence of anything about the object.
- `{"status":400,"message":"...","errorKey":null,"context":null}` = **application**, a domain answer.
- `{"status":200,"message":"The restaurant doesn't exist or is inactive."}` = **application**, a refusal carried by a 200.
- zero-byte 400 `text/html` = **framework**, and **its cause is unreadable from outside**. The handler did not run, and that is the whole of what it says: a missing required query parameter, a malformed body, an empty body, and a valid body that does not bind all answer it identically, because Spring answers both `HttpMessageNotReadableException` (missing body and parse error alike) and a missing parameter through `sendError(400)`, and this application's error advice does not cover them. Four witnesses on four different causes in `programmes/swisscom/attempts/2026-12-10-widget-public-api-seven-routes.md` rows 21, 29, 30 and 22-28, plus thirteen from `change-status`. **Do not build a reading on the difference between two empty 400s: there is none to read.**
- zero-byte 415 = **framework**, wrong `Content-Type` on a JSON route; this is the control that proves a route is real. **Measured on two routes**: `change-status` and `POST /api/v1/public/restaurants/{id}/reservations` (rows 7 and 31 of the widget attempt), so the content-type gate sits ahead of every other check on this family, including the tenant lookup.
- zero-byte 405 with `Allow:` = **framework**, route real, method wrong.
- `{"code":401,...,"error":"UNAUTHORIZED"}` = **framework security**, protected route, no session.

Full table and the twenty-two requests: `_shared/MYLOCALINA-CARRIER-MAP.md`. A row on this host names the body, not the
status, and says which layer answered.

## Does the route exist? - the question a 401 cannot answer

Written 2026-12-10 16:35 EET from a retraction on `mylocalina.ch`. Three lines, then the worked example that produced them.

1. **A 405 means the route exists.** The framework emits it only when a handler matched the path and refused the method.
   This file's mylocalina section already asks for the `Allow:` header as the control; the two witnesses below did not
   capture it, so treat a bare 405 as weaker evidence than a 405 with `Allow:` and say which one you saw.
2. **A 404 with the framework body means no handler matched any method.** On `mylocalina.ch` that body is
   `{"timestamp","status":404,"error":"Not Found","path":...}`.
3. **A 401 on a prefix behind an authentication filter is not evidence of anything about existence.** The filter answers
   before routing, so every path under that prefix gets 401 - with a handler, without one, with a typo in it. A 401 there
   tells you the prefix is protected and nothing else.

**The corollary, which is where the retraction actually came from: two requests at different auth levels are not a
control.** If one is anonymous and the other is authenticated, the difference in their answers may be the filter, the
routing, or the handler, and nothing in the pair separates them.

### The worked example: `mylocalina.ch` `/restaurants/{id}/payments/*`, 2026-12-10

A lane read `GET /restaurants/{id}/payments/account` answering **401** anonymously as "the route exists and wants a
credential", and wrote up three routes as live on production that no client calls. The control it used was
`GET /api/v1/zzz-not-a-route-tawfik` answering **404** anonymously, which looked like proof that routing precedes
authentication.

Both readings were wrong, and the reason is one sentence: **`/api/v1/restaurants/**` is behind the auth filter and
`/api/v1/zzz-...` is not.** The control was measuring a different regime from the request it was controlling.

With an authenticated admin token on a restaurant that caller administers:

| request | status | bytes | reading |
| --- | --- | --- | --- |
| `GET /restaurants/{R1}/payments/account` | **404** | 161 | no handler for any method - **not deployed** |
| `GET /restaurants/{R1}/payments/account-links` | **404** | 167 | same |
| `GET /restaurants/{R1}` (PUT-only route) | **405** | 0 | handler matched, method refused - the witness for line 1 |
| `GET /public/restaurants/{R}/reservations/{R2}/{token}/change-status` (POST-only) | **405** | 0 | the second witness |

The same lane's comparison of the same path across two hosts **at the same auth level** did hold, and it is the shape to
copy: `GET /api/v1/support/restaurants/{id}/impersonation-roles` answered **404 route-miss on production and 403 on dev**,
both anonymous, which means a handler exists on one host and not the other. `GET /api/v1/public/help/{language}/categories`
answered **404 on production and 200 on dev**, both anonymous. Neither comparison ever depended on the filter.

**What the rule costs a lane:** one authenticated request instead of one anonymous one, on an object you are entitled to
read. That is the whole price, and it is smaller than the price of the retraction.
