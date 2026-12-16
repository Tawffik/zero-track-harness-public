# Patch for the target-lock lane: chain 4 is closed, and K5's route question is answered

**From** lane 03 (business logic and money), 2026-12-07. **Evidence**:
`programmes/aswatson/03-evidence/business-logic-money-2026-12-07.md` rows M1-M4.

## 1. `programmes/superdrug/CHAINS-2026-12-07.md`, row 4 (loyalty point transfer)

Replace the row's falsifier with the measurement, and move it to the closed list:

> **Closed 2026-12-07 by measurement.** `POST /api/v2/sd/users/current/loyalty/point-shares`
> `{"accountId":"100","stampAmount":0}` and `GET .../point-shares/status?shareId=<any>` both answer
> `400 IllegalStateError "Loyalty Points Share API is disabled"` with an authenticated customer token whose own
> `/users/current` and `/loyalty/points` reads are `200` in the same session. The route is deployed and the feature is
> switched off by configuration. Reopening it needs a base site where the flag is on, not a new test on `sd`.

## 2. `_knowledge/targets/superdrug/MEASUREMENTS.md`, row K5

K5 says "the route is not in the repo". It is now: `POST /{baseSiteId}/users/{userId}/loyalty/point-shares`
(`CreatePointShareRequest` = `{accountId, stampAmount}`), `PATCH .../point-shares/apply` (`PointShareRequest` =
`{shareId}`), `GET .../point-shares/status?shareId=`. All three answer "Loyalty Points Share API is disabled" on `sd`.
Suggested state: **measured dead on `sd`**, with the schema recorded so a lane that finds the flag on elsewhere does not
have to re-derive the body shape.

## 3. `_knowledge/targets/superdrug/MEASUREMENTS.md`, row K37

Add to K37: `POST /loyalty-card/validate` answers `400 UnknownIdentifierError "Form step with id
'customerEmailSearchByLoyaltyCardForm-app_step_1' not found!"` for our own card number **and** for C's, i.e. the route
is a form-engine route whose form step is not deployed; `POST /loyalty-card/customer-email` answers
`401 AuthorizationDeniedError` to a customer token. No acceptor is reachable with a customer session. The untested
principals are a client-credentials token and the phone route.

## 4. `programmes/superdrug/04-reports/report-ready-rows-2026-12-05.md`, row R4

R4's first arm ("the same POST with no session at all, literal response") was recorded as blocked at the edge. It is now
measured on `media.superdrug.com`: `POST /api/v2/sd/giftcards {"cardNumber":"1234567890123456"}` with **no Authorization
header** returns `400 GiftCardStatusError "Entered gift card does not exist"`, and a malformed number returns
`400 GiftCardStatusError "gift.card.bad.format.message"` (an untranslated i18n key). Two POSTs to that path then draw
Akamai 403s, so the edge does throttle it. The decisive arm - a card we own - is still missing, so the row stays
NOT-FILED, but its first question is answered.
