# The `mylocalina.ch` public API: who answered, and how you can tell

2026-12-10 16:23-16:26 EET, infra lane. Twenty-two anonymous requests, no session, no writes to any object that exists.
Marker UA `zt-recon/1.0 (-bugbounty-tawfiksoliman)`.

Main asked one question of the four public id routes: **is a zero-byte 400 the application talking or the edge?** The
answer is neither, and the distinction turns out to be the most useful thing about this host.

## The short answer

**The edge is transparent, the framework is not, and the framework and the application are separable by body shape.**

- Every `/api/*` answer comes back `server: Google Frontend` / `via: 1.1 google` - Google's front end in front of the
  app. The site root (`/`) is served by a different front, `server: UploadServer`, 1,582 bytes. Two fronts on one
  hostname.
- Google Frontend forwards everything, including invented paths and arbitrary POST bodies: an invented path gets the
  **application's** JSON 404, and a POST with a body reaches the **application's** dispatcher (it answers 405 with
  `Allow:`). So nothing in the family is refused at the edge.
- The zero-byte 400 is **Spring's dispatcher**, not the handler. It means *the JSON body did not deserialize*, and the
  handler never ran.

## The carrier map - eight answers, and which layer each one comes from

| answer | layer | what it means | is the status the carrier |
| --- | --- | --- | --- |
| `{"timestamp","status":404,"error":"Not Found","path":...}` | framework | **no handler matched** - a route miss, including every invented path | no - the **body shape** is, and the `path` it echoes is the caller's own |
| `{"code":401,"message":"Unauthorized access of protected resource...","error":"UNAUTHORIZED"}` | framework (security) | a protected route, no session | body |
| `{"status":400,"message":"This reservation does not exist.","errorKey":null,"context":null}` | **application** | a domain answer: the handler ran and looked the object up | body |
| `{"status":200,"message":"The restaurant doesn't exist or is inactive."}` | **application** | a domain refusal **carried by a 200** | body, emphatically not status |
| zero-byte 400, `content-type: text/html` | framework | **the request body did not deserialize; the handler never ran** | no - and this is the one that gets mistaken for a refusal |
| zero-byte 415, `text/html` | framework | wrong or missing `Content-Type` on a route that requires JSON | status, and it is the **control that proves the route is real** |
| zero-byte 405 with `Allow:` | framework | route is real, method is wrong | the **`Allow` header** |
| zero-byte 200 with `Allow: POST,OPTIONS` (`OPTIONS`) | framework | route is real and registered | the **`Allow` header** |

The rule: **on this host the status alone never answers.** A 404 may be a route miss or a domain answer and only the body
says which; a 400 may be a domain answer (JSON body naming the reason) or a framework parse failure (empty); a 200 may be
a refusal.

## What the four routes actually are, measured

| route | exists? | anonymous answer | who spoke |
| --- | --- | --- | --- |
| `GET /api/v1/public/restaurants/<id>` | **yes** | **200** `{"status":200,"message":"The restaurant doesn't exist or is inactive."}` for an invented id | application - a refusal carried by a 200 |
| `GET /api/v1/public/restaurants/<id>/review-reservation/<token>` | **yes** (nested only) | **400** `{"status":400,"message":"This reservation does not exist."}`, 90 B, for a 16-digit token and for a word; **404 framework** when the token segment is absent | application |
| `POST /api/v1/public/restaurants/<id>/reservations/<reservationId>/<token>/change-status` | **yes** | `GET` -> 405 `Allow: POST`; `OPTIONS` -> 200 `Allow: POST,OPTIONS`; `POST` with no `Content-Type` -> **415**; `POST` with `Content-Type: application/json` -> **zero-byte 400 for every body tried** | framework only - **the handler was never reached** |
| `GET /api/v1/public/restaurants/<id>/button-theme` | **no** | **404 framework** route miss; the same path on the authenticated base `/api/v1/restaurants/<id>/button-theme` answers **401 UNAUTHORIZED**, so the route exists and is protected | framework - there is no public button-theme route |

The last row is a correction to the record, not a new negative. The client bundle has exactly **one** `/api/v1/public/`
template in it:

```
`/api/v1/public/restaurants/${e}/review-reservation/${r}`
```

and `saveButtonTheme: e => kpe(`/restaurants/${e}/button-theme`)` where `kpe(e)` is `new URL('/api/v1' + e, origin)` -
an **authenticated** route. So the anonymous theme route in `CLASS-MATRIX.md` SW-M-AZ-01 does not exist in the client at
all, and the 404 the row read was a route miss on a path the product never had.

## The change-status route: why every POST is a zero-byte 400

Thirteen requests, all rejected by the framework before the handler:

| shape tried | answer |
| --- | --- |
| no `Content-Type`, no body | 415 |
| `application/x-www-form-urlencoded` body | 415 |
| `application/json` + `{}` | 400, zero bytes |
| `application/json` + `{` (malformed) | 400, zero bytes |
| `application/json` + `{"updatedStatus":"APPROVED"}` - **the client's own payload shape** | 400, zero bytes |
| `application/json` + `{"updatedStatus":"BOGUS"}` | 400, zero bytes |
| `application/json` + `?status=APPROVED`, `?updatedStatus=APPROVED` | 400, zero bytes |
| with `Origin`, `Referer`, `X-Requested-With` | 400, zero bytes |
| all-numeric ids, numeric restaurant with uuid reservation, uuid restaurant with numeric reservation | 400, zero bytes |

The client's payload, read from the bundle: `ReviewPendingReservation.tsx` sends
`{updatedStatus: <status>}` through `updateReservationStatusByToken(restaurantId, reservationId, token, payload)`, and
the URL template is `` `/public/restaurants/${e}/reservations/${t}/${r}/change-status` ``. So the shape above **is** the
client's shape, and it does not deserialize.

Two readings, and they are distinguishable only by a request we cannot make anonymously:

1. the deployed DTO's `updatedStatus` enum does not use the names the bundle uses (`APPROVED`, `DECLINED`,
   `APPROVAL_PENDING`), so every value we send fails to bind; or
2. the DTO requires another field the bundle's caller does not send, and the deployed client is older or newer than the
   bundle.

Either way: **the route is not an access question we have measured. It is a request-shape question.** A row that records
"zero-byte 400 for everything" as a negative is recording its own malformed request.

## What follows for the rows

- **SW-M-AZ-01 reopens as unverified.** Its verdict read a route miss as a domain answer. The replacement statement is
  stronger than the negative it replaces: *there is no anonymous route to a tenant's theme at all* - the only
  `/api/v1/public/` route in the client is `review-reservation`, and `button-theme` exists only behind 401.
- **SW-M-AZ-02 holds.** The cell's path was wrong (annotated 2026-12-10); the nested route's 400 is a domain answer
  naming the reason, so the negative is real. Any string gets "does not exist", so it is a **lookup** refusal.
- **SW-M-AZ-14 is blocked on request shape, not closed.** It cannot be recorded as a negative while every anonymous
  request shape is rejected by the framework before the handler. What would unblock it: one request whose body the
  deployed DTO accepts - which needs either the deployed bundle, or a session (an authenticated caller's own working
  request, observed in the browser, gives the shape). That is recon's, and it is the same dependency the authenticated
  half of the family already has.
- **Any future row on this host** carries the body, not the status, and names which layer spoke.

## What would change this file

A single POST to `change-status` that gets past the framework - that turns SW-M-AZ-14 from blocked into measurable, and
the answer it gives decides the row. Or a deployed bundle whose `updatedStatus` enum differs from the one we hold, which
picks reading 1 over reading 2. Both need an authenticated caller; neither is available anonymously tonight.
