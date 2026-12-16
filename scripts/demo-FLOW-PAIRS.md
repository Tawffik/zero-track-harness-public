# Flow pairs - demo

4 flow(s), 6 pair(s) sharing an asset or an identity, 6 with a check one side enforces and the other does not.

## Start here

**password-reset** vs **invite-accept** (asset app.demo.example, identity account)

invite-accept does not check authn where password-reset does (POST /reset/confirm); invite-accept does not check ownership where password-reset does (POST /reset/confirm); invite-accept does not check reverification where password-reset does (POST /reset/confirm). invite-accept reaches the shared object with no authentication step at all.

Before the first request: confirm both flows still behave as the inventory says, then prove the
difference the way the gate wants it, one variable at a time.

## Ranked pairs

| # | Pair | Shared object | The gap | Weaker side | Score |
| --- | --- | --- | --- | --- | --- |
| 1 | password-reset vs invite-accept | asset app.demo.example, identity account | invite-accept does not check authn where password-reset does (POST /reset/confirm); invite-accept does not check ownership where password-reset does (POST /reset/confirm); invite-accept does not check reverification where password-reset does (POST /reset/confirm). invite-accept reaches the shared object with no authentication step at all | invite-accept | 22 |
| 2 | sign-in vs invite-accept | asset app.demo.example | invite-accept does not check authn where sign-in does (POST /login); invite-accept does not check reverification where sign-in does (POST /mfa/verify). invite-accept reaches the shared object with no authentication step at all | invite-accept | 16 |
| 3 | connect-account vs invite-accept | asset app.demo.example, identity account | invite-accept does not check authn where connect-account does (POST /connect). invite-accept reaches the shared object with no authentication step at all | invite-accept | 13 |
| 4 | connect-account vs password-reset | asset app.demo.example, identity account | connect-account does not check ownership where password-reset does (POST /reset/confirm); connect-account does not check reverification where password-reset does (POST /reset/confirm) | connect-account | 10 |
| 5 | sign-in vs password-reset | asset app.demo.example | sign-in does not check ownership where password-reset does (POST /reset/confirm) | sign-in | 5 |
| 6 | sign-in vs connect-account | asset app.demo.example | connect-account does not check reverification where sign-in does (POST /mfa/verify) | connect-account | 4 |

## How the score reads

10 if one side reaches the shared object with no authentication step at all, plus the weight of each
missing check (ownership 5, re-verification 4, scope 3, authentication 2), plus one per extra shared
object. A pair where the weaker side is unauthenticated outranks one where both need a session,
which is the point: the cheaper the attacker's position, the more the gap is worth.

A pair is a hypothesis. The gate proves it, or the pair stays a guess.

