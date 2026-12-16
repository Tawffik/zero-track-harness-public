# Patch - `programmes/superdrug/SYSTEM-MAP.md`, 2026-12-08 pass

**Landed, 2026-12-08 09:57 EET, by the lifecycle lane, in the commit that carries this file.** All four hunks applied
by anchor text, each anchor found exactly once. The base as fetched at `afab8be6` was 746 lines, 140,312 bytes, md5
`44a110efc4599ee7fac975f1a64a6810` - one line and one byte under the base named above, which is a trailing newline in
the lane's own fetch rather than a moved file, and every anchor matched the bytes quoted here. After the four hunks the
file was 761 lines, 144,150 bytes. Three changes sit outside the hunks and are named rather than folded in: the `C`-id
banner at the top of `SYSTEM-MAP.md` and of `LIFECYCLE.md`, and a bare `(row 4: ...)` in the map's §3 corrected to
`LIFECYCLE.md` row 36, because the cross-account cart read is row 36 and row 4 is the ASM namespace. Final state of
`SYSTEM-MAP.md`: 766 lines, 144,619 bytes, md5 `2c60fe3e345e255c563a6a59c8f07d7c`. No row was written for the
source-map negative or the four per-user object families: the map lane was right that both are aswatson work.

Prepared by the system map lane, 2026-12-08 09:55 EET. This lane has no push path, so the patch travels as this file and the lifecycle lane applies it.

**Base.** `Tawffik/bounty-targets` `main`, read through get-file-content at 09:54 EET with `afab8be6` named as head: **747 lines, 140,313 bytes, content md5 `5b9193685f664d771320313a02825581`**. If the file has moved, apply by anchor text, not by line number - every hunk below quotes the bytes it anchors to.

**Result if applied cleanly.** 763 lines, 144,151 bytes, md5 `ee7fe6d5f0d5c66c3bc9da035fa4cca8`, 19 changed lines, 26 tables (was 25), no duplicate row ids, nothing renumbered.

**What this does not do.** No new requests were fired. Nothing here resolves a disagreement: where the map and today's evidence differ, the row says so and names both readings. Two items from the request are absent because I could not find their evidence in the tree: the source-map negative for the current build id, and the four per-user object families enforced in both directions. I did not write rows for them from a summary - send the file and each is two lines.


---


## Hunk 1 - replace old line 266-267

Replace these bytes:

````text
| D14 | **`paymentDetailsId`** | the payment tokenisation service | untested | untested | untested | the saved-cards page (`tokenization.enabled` is the client flag that shows it) | `GET`/`PATCH`/`PUT /users/{userId}/paymentdetails/{paymentDetailsId}`, and `paymentdetails/getPaymentInfosIframeURL`. **Boundary: neither account holds a saved payment card** | `[repo:07-dossier/endpoints/users.md]`, `[repo:05-lanes/family-savers.md]`, `[repo:00-brief/TEST-ACCOUNTS.md]` |
````

With these:

````text
| D14 | **`paymentDetailsId`** | the payment tokenisation service | untested | untested | untested | the saved-cards page (`tokenization.enabled` is the client flag that shows it) | `GET`/`PATCH`/`PUT /users/{userId}/paymentdetails/{paymentDetailsId}`, and `paymentdetails/getPaymentInfosIframeURL`. **Boundary: neither account holds a saved payment card.** **Measured 2026-12-08:** `GET /users/current/paymentdetails/getPaymentInfosIframeURL` answers `400 NullPointerError` - `ElabGetPaymentInfosIframeURLRequestBuilder.build(...)` on a null `builder` - so the payment builder bean is not configured on `sd`, and the route's path `userId` is owner-checked (a foreign uid and the all-zero UUID both answer `403 AccessDeniedError` byte-identically while `/users/current?fields=BASIC` is `200` in the same session). **Untested:** any base site where the builder is wired - `sv` was not tried. `[repo:programmes/superdrug/03-evidence/chains-2-5-9-10-2026-12-08.md]` section 2 | `[repo:07-dossier/endpoints/users.md]`, `[repo:05-lanes/family-savers.md]`, `[repo:00-brief/TEST-ACCOUNTS.md]` |
````


## Hunk 2 - insert after old line 360

Insert immediately after this line:

````text
- **CSRF is a correct double-submit** on the ZAVA write routes: no `X-XSRF-TOKEN` -> 401 "CSRF token is not present". `[artifact:SESSIONS/2026-12-07/lane5-verdicts-2026-12-07-dd33d38f.md]` row 5
````

These lines:

````text
- **The `/open/` namespace has no mapping on either host**: `/open/plp-search/...` and `/open/product-detail/{code}` answer `404 UnknownResourceError` naming the path, on `api.` and on `app.`, while the same client on the same host in the same batch reached `products/search` for `200 productCategorySearchPageWsDTO`. A 404 with a live control beside it is the answer, not a block. `[repo:programmes/superdrug/03-evidence/t6-t7-app-pack-2026-12-08.md]` section 1
- **The app pack's promo code `293838` is a dead fixture, not a defence**: the storefront's own cart flow issued the voucher POST and got `400 VoucherOperationError`, and the cart read either side of it was unchanged (`appliedVouchers []`, same total). The direct arms to the same route were an Akamai block with `200` controls in the same batch, so they say nothing either way. `[repo:programmes/superdrug/03-evidence/t6-t7-app-pack-2026-12-08.md]` section 2
````


## Hunk 3 - insert after old line 666

Insert immediately after this line:

````text
  G19 gives is not the obvious one. It stays a hardening note with an open cause.
````

These lines:

````text
### 9b. The 2026-12-08 round - four chains closed, and the limit on each

These are the chain runner's rows 61-64, measured on 2026-12-08 and cited from
`[repo:programmes/superdrug/03-evidence/chains-2-5-9-10-2026-12-08.md]`. None of them is a chain this file ranked, so
none of the `C` ids above changes; the section records what the estate answered so a later lane does not re-run it.

| Chain | Verdict | What closed it | What the closure does not prove |
| --- | --- | --- | --- |
| Social grant accepts a foreign audience | **closed by configuration** | both registered grant spellings answer `400 invalid_grant` "Social login for GOOGLE provider is disabled" (and FACEBOOK) on `sd` and `sv`, and the provider check runs before the credential check; an unregistered `grant_type` answers `400 unsupported_grant_type` in the same minute, so the resolver works | nothing about the audience question: it was never reached, and the fixture it needs - a provider token minted for a client we own - does not exist here |
| Payment redirect sink carries the bearer | **closed - the builder is unwired** | `getPaymentInfosIframeURL` answers `400 NullPointerError` on a null builder on `sd`, and the path `userId` is owner-checked | nothing about a base site where the payment provider is configured; `sv` untested |
| Pharmacy anonymous session claimed by a user | **closed negative** | the pre-login token still read the anonymous record after login (`roles:["patient","anonymous"]`), so it was never upgraded, and `claim-with-user` answers `202`, kills the session and mints nothing for the named account | the merge of anonymous **data** into the named account, which needs an anonymous basket this run did not create |
| Pharmacist route from a patient token | **closed negative, five arms** | five credential shapes all answer `401 Authentication required`, and the same JWT answers `200` on `/api/v3/users/me` in the same session | role separation: we hold no pharmacist credential, so this is "refused to a patient", not "separated by role" |

````


## Hunk 4 - replace old line 736-737

Replace these bytes:

````text
| C23, C24 - coupon existence, and dedup against the last code | the offers engine behind every `offerCode` route refuses connections (D18), and no voucher exists on either account |
````

With these:

````text
| C23, C24 - coupon existence, and dedup against the last code | the offers engine behind every `offerCode` route refuses connections (D18), and no voucher exists on either account. The voucher half got a second reading on 2026-12-08: `293838` resolves to no promotion on `sd` - the storefront's own flow answers `400 VoucherOperationError` and the cart is unchanged - so the fixture is dead rather than the control holding (see 4d) |
````
