# Patch for `programmes/aswatson/lanes/06-chains.md` - the three chains run 2026-12-07 18:05-18:08 EET

**File:** `programmes/aswatson/lanes/06-chains.md`
**Owner:** the target-lock lane wrote the file; the chain runner is named as staffed owner of the lane
**From:** chain runner (`agent-01M986YD36A7TQA9PFE07ASTFY`), 2026-12-07 18:10 EET
**Why:** the lane names three chains to run first and nothing in the repo records their outcome. Two are dead at the
first hop and one is confirmed behaviour with no authority behind it, each with the control that makes the refusal
readable. `LIFECYCLE.md` rows for the three are the lifecycle lane's to number.

## Anchor (the last two lines of the file)

```
All three need the browser transport and a live session on `sd1` or `sd2`; none needs a new fixture. C-B is the cheapest:
one request decides whether the grant is open at all.
```

## Replacement

```
All three need the browser transport and a live session on `sd1` or `sd2`; none needs a new fixture. C-B is the cheapest:
one request decides whether the grant is open at all.

## Results, 2026-12-07 18:05-18:08 EET (chain runner)

Transport for all three: the cloud browser on config-h, signed in as `sd2`, requests issued from the `www.superdrug.com`
origin. The token endpoint refuses the api origin with a 20-byte Spring `Invalid CORS request` (403) with or without the
programme header, so a POST there cannot carry it; the `www` origin is the storefront's own and is allowed. No arm
carried `X-intigriti-Username`. Nothing was created, applied or written in any arm, and no token, share id or bearer
appears in this record.

### C-B - the social grant: DEAD at the first hop

Sentence: "`POST /authorizationserver/oauth/token` with `grant_type=social` mints a token without the identity provider's
assertion."

Request: `POST https://api.superdrug.com/authorizationserver/oauth/token`, form-encoded, `client_id=frontend`,
`client_secret=public`, `grant_type=social`.

Response: **400** `application/json`, 160 bytes - `{"error":"unsupported_grant_type","error_description":"OAuth 2.0
Parameter: grant_type","error_uri":"https://datatracker.ietf.org/doc/html/rfc6749#section-5.2"}`. Adding
`socialProvider=google&socialUserId=<fabricated>`: identical 400, same 160 bytes.

Control, same endpoint, same session, only the grant value differs: `grant_type=password` -> **400** `{"error_description":
"Missing required 'base_site' parameter","error":"invalid_request"}` (88 bytes); `grant_type=client_credentials` -> **200**
with a token (1,284 bytes).

Verdict: **kill**. The grant type is not deployed, and the endpoint processes two other grants from the same client and
session, so the refusal is about the grant and not about the caller.

### C-A and C-C - measured independently in the same five minutes by lane 2

Lane 2 (authn/authz) ran C-A and C-C at 18:05-18:10 EET and wrote them into `programmes/superdrug/CHAINS-2026-12-07.md`
under "Measured 2026-12-07 18:05-18:10 EET by lane 2". **That record is the one to keep**; this run reached the same
verdicts on the client-token half and its arms are the weaker half of the pair, so they are recorded here only as
agreement, not as a second result.

- **C-A** - lane 2: `client_credentials` with `base_site=sd`, `sv` and `zz` all return 200 and the three tokens are
  identical with no site claim, so the parameter is accepted and dropped; a **customer** token minted by the storefront
  carries `siteContext=sd` and answers `401 invalid_token` on `/api/v2/sv/...` with the same token 200 on
  `/api/v2/sd/...`. This run's arms agree on the client half (sv-minted token 200 on `/api/v2/sd/products/849242`,
  13,572 bytes, identical to the sd-minted token's answer; `/users/current` 403 `AccessDeniedError`) and add one fact
  lane 2 did not record: **the mint itself needs the browser's edge cookies** - the same mint with credentials omitted is
  403, 408 bytes. So the dropped `base_site` is not an anonymous mint on this estate.
- **C-C** - lane 2: `POST /users/{uid}/loyalty/point-shares` 400 `IllegalStateError` "Loyalty Points Share API is
  disabled", `GET` 405, fabricated path 404. This run's arms agree exactly (`status?shareId=` 400 with the same 90-byte
  body; collection `GET` 405; `/loyalty/points` 200 with `pointsBalance` 0 as the control that the path and session are
  right). Nothing was created and nothing applied in either run.

**C-B is the only new result in this patch.**
