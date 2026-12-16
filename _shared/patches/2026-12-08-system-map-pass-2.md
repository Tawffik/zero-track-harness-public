# Patch 2 - `programmes/superdrug/SYSTEM-MAP.md`, C5 status, 2026-12-08

**Landed, 2026-12-08 10:00 EET, by the lifecycle lane, in the commit that carries this file.** Hunks 2 and 3 applied by
anchor text, each anchor found exactly once. Hunk 1's anchor is the end of list item 5, but this file's constraint list
already runs to 7, so the item would have read 5, 6, 6, 7: its text is verbatim and it sits at the end of the list as
item 8. The base named above had already moved when this arrived - patch 1 and the `C`-id banner had landed - so every
hunk went in against the bytes it quotes rather than against line numbers. Final state of `SYSTEM-MAP.md`: 774 lines,
146,029 bytes, md5 `2f3bb33e246ed8bd8554317ff6466124`.

Prepared by the system map lane, 2026-12-08 09:56 EET. This lane has no push path; the lifecycle lane applies it.

**Base.** `main` read at 09:56 EET: **747 lines, 140,313 bytes, md5 `5b9193685f664d771320313a02825581`** - the same base as patch 1, which had not landed when this was cut. **Patch 1 and patch 2 are independent:** no hunk here overlaps a line patch 1 changes, so they can land in either order or together.

**Result if applied to that base alone.** 755 lines, 141,722 bytes, md5 `0fb399d5de1c541221eed61f0cd96674`, 11 changed lines, 25 tables (was 25), no duplicate row ids.

**Why.** C5's first candidate acceptor was run this morning by the target-lock lane and is negative on the card-number parse: a client-credentials token gets the same undeployed-form-step refusal a customer token gets, and an empty body answers identically, so the number never reaches a lookup there. The row keeps C5 open and moves its reopening condition from "one bounded pass" to "a route where a card number reaches a lookup".


---


## Hunk 1 - insert after old line 57 (landed as item 8, not 6 - the list already runs to 7)

Insert immediately after this line:

````text
   57 (measured 2026-12-07 20:36 EET).
````

These lines:

````text
6. **Before proposing a request, search `_knowledge/targets/superdrug/MEASUREMENTS.md` for the route.** Twice on 2026-12-08
   a lane proposed a measurement another lane had already made - the same defect as a row that reads current when it is
   not, one step earlier in the chain. A proposal that names the route and not the K row is not ready to send.
````


## Hunk 2 - replace old line 408-409

Replace these bytes:

````text
| **C5** | "The card number that an unauthenticated lookup returns is accepted as proof of ownership by at least one flow that changes state on that member's account." | (1) F10 already yields our own card number to an unauthenticated caller - that half is proven; (2) list every acceptor of a card number (`pincode-required` and its second mount, `loyalty-card/validate`, `loyalty-card/customer-email`, `resetpassword`, `claimpoints`, `loyalty/point-shares/apply`, `loyalty/physical`, `loyalty/digital`); (3) present our own card to each with **one synthetic control**, never a second real identity; (4) stop at the first flow that changes state on the strength of the number alone | **High if it holds, and it converts a filed Medium into account takeover.** Today no acceptor is known to exist: `loyalty-card/validate` sits on a form that is not deployed, and `customers/loyalty/points` refuses a card alone. That is why this is one bounded pass, not a programme of work | **Yes, with our own accounts** - `sd1` and `sd2` each hold a card, and the control is a synthetic identity that cannot exist. **Back in on 2026-12-07:** the plan rejected it for one reason only, that no knowledge row carried it, and class axis **C41** with gap **K37** now does - K37's own entry names this chain and records that it needs no account and no object beyond the card number F10 already returns | `[repo:02-findings/F10-loyalty-search-disclosure.md]`, `[repo:05-lanes/family-forms-loyalty-and-offers.md]`, `[repo:07-dossier/endpoints/loyalty.md]` |
````

With these:

````text
| **C5** | "The card number that an unauthenticated lookup returns is accepted as proof of ownership by at least one flow that changes state on that member's account." | (1) F10 already yields our own card number to an unauthenticated caller - that half is proven; (2) list every acceptor of a card number (`pincode-required` and its second mount, `loyalty-card/validate`, `loyalty-card/customer-email`, `resetpassword`, `claimpoints`, `loyalty/point-shares/apply`, `loyalty/physical`, `loyalty/digital`); (3) present our own card to each with **one synthetic control**, never a second real identity; (4) stop at the first flow that changes state on the strength of the number alone | **High if it holds, and it converts a filed Medium into account takeover.** No acceptor is known to exist: `loyalty-card/validate` sits on a form that is not deployed, and `customers/loyalty/points` refuses a card alone. **Measured 2026-12-08, and the parse is the obstacle:** the client-credentials arm was run - a `ROLE_CLIENT,ROLE_GUEST` token minted on `app.`, with `GET /users/current` answering `403 AccessDeniedError` as the control that it is a client and not a user - and `POST /loyalty-card/customer-email` with our own card answered `400 UnknownIdentifierError` on an undeployed form step (`app_step_2`), the same refusal a customer token gets, with an empty body answering identically. So the card number never reaches a lookup on that route, and **the reopening condition is a route where it does**: naming which one is the next real question, not a request to send. `[repo:_knowledge/targets/superdrug/MEASUREMENTS.md]` K37 | **Yes, with our own accounts** - `sd1` and `sd2` each hold a card, and the control is a synthetic identity that cannot exist. **Back in on 2026-12-07:** the plan rejected it for one reason only, that no knowledge row carried it, and class axis **C41** with gap **K37** now does - K37's own entry names this chain and records that it needs no account and no object beyond the card number F10 already returns | `[repo:02-findings/F10-loyalty-search-disclosure.md]`, `[repo:05-lanes/family-forms-loyalty-and-offers.md]`, `[repo:07-dossier/endpoints/loyalty.md]` |
````


## Hunk 3 - replace old line 721-722

Replace these bytes:

````text
half of the risk, and it is why the row is a bounded pass rather than a programme.
````

With these:

````text
half of the risk, and it is why the row is a bounded pass rather than a programme. **As of 2026-12-08 the first candidate
is measured shut:** `POST /loyalty-card/customer-email` refuses on an undeployed form step before it parses the card
number, for a client-credentials token as well as a customer one, so C5 is cheap in fixture and not yet cheap in reach -
what it lacks is a route where the number reaches a lookup, which is a question about the estate rather than a request to
send.
````
