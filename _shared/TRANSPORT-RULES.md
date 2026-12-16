# Transport rules

Constraints on what a browser can send, measured rather than assumed. A lane that plans a request through a transport
this file rules out is planning something that cannot happen, and the failure looks like a finding until it is read.

## TR-01 - `api.superdrug.com`: a custom header kills the call, so auth-only rows there are authenticated but unattributed

Measured 2026-12-09 on `api.superdrug.com` (source: `programmes/superdrug/03-evidence/AUTH-ONLY-OPS-2026-12-09.md`,
from the daily attempts lane's commit 49e4eed).

**The measurement.** The same URL, with the same bearer token, in the same second:

- `Authorization` alone: **200**, 47,416 bytes.
- The same request with `X-Intigriti-Username` added: **`TypeError: Failed to fetch`**. The request never leaves the
  browser.

**Why.** Adding a custom header makes the request non-simple, so the browser sends a CORS preflight (`OPTIONS`) for that
header. The API does not allow `X-Intigriti-Username` in `Access-Control-Allow-Headers`, so the preflight fails and the
browser never sends the real request. There is no server-side refusal to read: the call does not happen.

**The consequence for the record.** Every auth-only row on that host is **authenticated but unattributed**. **In the lane's own words.** "on api.superdrug.com the attribution header and the session are mutually exclusive in page context: a tab on the api origin can set the header but holds no bearer token, a www tab holds the token but the preflight rejects the header."

**What a lane must not assume.** That it can carry the attribution header and the token in one request on this host. It
cannot, and a proof written as though it did is a proof of something else.

## TR-02 - `www.superdrug.com`: a `DELETE` carrying `Content-Type: application/json` never leaves the browser

Measured 2026-12-12 on the anonymous cart route of `www.superdrug.com` (reported by the owner in his message of 12:18 EET;
the successful delete is row 4 of `programmes/superdrug/notes/2026-12-12-gwp-retention-attempt.md`, which records the 200
but not the failed attempt before it).

**The measurement.** The same `DELETE /carts/{guid}/entries/0`, twice:

- with `Content-Type: application/json` on the request: **`TypeError: Failed to fetch`**, and the request never leaves the
  browser.
- with only `Accept` and `X-Anonymous-Consents`: **200**, and the entry is gone from the cart.

**Why.** `Content-Type: application/json` is not a CORS-safelisted value, so the browser preflights the `DELETE`, and the
route's `Access-Control-Allow-Headers` does not carry that header. The preflight fails and the real request is never sent.
This is TR-01's mechanism on a different header, and the server-side reading of it is empty: nothing refused, because
nothing arrived.

**What a lane must not assume.** That a `DELETE` with a JSON content type is the natural way to send it here. Send the
`DELETE` with `Accept` and the programme's own consent header, and no content type. A lane that sends the content type
reads a bare `Failed to fetch` and cannot tell a dead route from a live one.

## TR-03 - `api.cloudinary.com` provisioning: a `429` there is a duplicate-request throttle, not a budget

Measured 2026-12-12 by the lane that took G5 (source `programmes/cloudinary/notes/2026-12-12-provisioning-edges.md`,
rows 4 to 7 of its read table).

**The measurement.** Seven single requests, no sweep, on `POST /v1_1/provisioning/clouds`:

- the identical body sent again at 12:20:12: **429 `ip_rate_limit_exceeded`**.
- the same request with one parameter changed, a second later: **200**.
- the identical `claimed:true` body again at 12:20:42: **429 `ip_rate_limit_exceeded`**.
- that one with a changed body: **200**.

Two for two: the pair that repeated got 429, the pair that changed got 200.

**What a lane must not assume.** That a 429 here means the route is exhausted for the day and the fix is a wait. It means
the request was a repeat. Waiting burns the slot the change would have used; the fix is a different request. A lane that
records "rate limited" as the reason a route could not be tested has recorded its own repetition as a wall.

## TR-04 - `api.cloudinary.com` destroy: an API delete does not invalidate the derived URLs unless the caller passes `invalidate=true`

Measured 2026-12-12, both arms side by side (source `programmes/cloudinary/notes/2026-12-12-derived-after-delete.md`,
sections 1b and 1c).

**The measurement.** One uploaded image, ten derived URLs, then `DELETE /v1_1/<cloud>/resources/image/upload`:

- without the flag: **10 of 10 still serving real PNG bytes at 2,003 s (33.4 min)**, and **0 of 10 at 2,978 s
  (49.6 min)**, every one a 404 with `desc=hit`.
- with `invalidate=true`: **0 of 10 at 197 s (3.3 min)**.

So the survival is the edge cache and the flag is the remedy, not a delay in the delete.

**What a lane must not assume.** That `200` from a delete means the object is gone. The console's own delete path sets the
flag for you; an API delete does not unless the caller passes it. A lane that reads "deleted" out of an API response as
"gone" gets the half hour, and a privacy claim written on that reading is wrong for thirty minutes.
