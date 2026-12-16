# The eleven K entries as named measurements, and the four that need none

**From:** the knowledge lane (criterion 4), 2026-12-07 18:04 EET, on main's instruction: turn each K entry into a named
measurement on the live target - the endpoint or surface, the exact request or capture that would close it, and the lane
that should run it - for the two lanes now locked on Superdrug (`agent-01M98K547P73KZZ64SJE6K1QD3`, target lock and lane
map, and `agent-01M98K57P02HQTZ3KP5MAFR0S9`, JS and API reverse).
**Base:** `Tawffik/bounty-targets` at `7dca36a0`. Every route named below was read from a file in this repo at that
commit; where the repo does not hold the route, the row says which file to read it out of instead of inventing one.

**Where this lands.** Proposed path `_knowledge/targets/superdrug/MEASUREMENTS.md`, claimed in `_knowledge/LANES.md` by
the target-lock lane in the same commit as the file. It belongs beside `PIPELINE.md`, not inside `GAPS.md`: a gap is a
missing row in the library, a measurement is a request against the estate, and the two have different owners.

## First, the correction: four of the eleven need no measurement, and a fifth is already measured

| K | State | Where it is recorded |
| --- | --- | --- |
| K1 ASM `bind-cart` | **dead on the estate** - the ASM webservice is not deployed on any reachable front door | status pointer in `_knowledge/GAPS.md`; the control is in `programmes/superdrug/superdrug-dead-list-2026-12-07-c8912494.md` ("the application's own 9-byte `Not found` at the ASM root, `404 UnknownResourceError` under `/api/v2/sd` with a valid token, and no mapping at `www.`") |
| K3 orders cached publicly | **dead on the estate** - the `cache-control: public, max-age=3600` sits on the 401, and the 200 carries `no-cache` | status pointer; the same dead list, row `C11 / K3` |
| K7 ASM customer search | **dead on the estate** | status pointer |
| K9 cart guid in a marketing link | **dead on the estate** | status pointer |
| K2 sort parameter | **measured dead on the route, open on the build** - `sort=date:desc` and `sort=date:desc'` return byte-identical 200s and the response names its enum (`pagination.sort` = `byDate`, `sorts` = two codes), so the accepted space is two literals | the same dead list, row `10`. Its own caveat: "**Build untested** - no version string exists anywhere", so this is not "the build is safe" |

That leaves **six live measurements**: K4, K5, K6, K8, K10 and K37. Each row below is one request or one capture, with
the lane that should run it and the control that makes the answer readable. A negative without the control is not a
result, which is the rule the dead list already enforces.

## The six live measurements

| K | What closes it | Surface, as the repo holds it | The exact request, and its control | Lane |
| --- | --- | --- | --- | --- |
| **K4** consignment or entry ids read across accounts | one consignment id that is not ours answers 200 with order data | `programmes/superdrug/tools/occ-paths.txt` holds 238 never-called paths, two of them consignment routes: `/consignment/{consignmentCode}/evaluation` and `/consignment/{consignmentCode}/querylink` | `GET /api/v2/sd/consignment/{code}/evaluation` with `sd1`'s bearer and a consignment code taken from `sd2`'s order; **control:** the same call with a consignment code from `sd1`'s own order, which must answer 200, and a fabricated code, which must answer 404 | JS and API reverse to locate a code pair; target lock to run it |
| **K5** points spent twice by racing redemption | two concurrent redemptions against one balance, with the ledger moving twice | **the route is not in the repo.** The points *read* is `/users/{uid}/loyalty/points` (F13, dead list); the redemption route is not in `occ-paths.txt` and not in `05-lanes/js-corpus-analysis.md`'s route dump | Step 1 is to find the redemption call in the storefront bundle (the route dump in `05-lanes/js-corpus-analysis.md` is where the other `/loyalty-card/*` routes came from). Step 2: two concurrent `POST`s of the smallest redeemable amount from `sd1`, then a serial redeem of the same amount as the **control**; the ledger must move twice for the race and once for the control | JS and API reverse to locate; target lock to run with two accounts |
| **K6** post-login open redirect through `redirectUrl` | a login that lands on an origin we chose | the persisted `redirectUrl` in the localStorage object beside the token is `SYSTEM-MAP.md` row `I2`; primitive 27 is the row. **The setter is the open question**: no `redirectUrl=` parameter appears anywhere in the repo's captures, so the parameter name is not yet known | Step 1: read the login component's query-parameter handling out of the storefront bundle. Step 2: `GET https://www.superdrug.com/login?<param>=https://<our host>` then authenticate as `sd1`; **control:** the same flow with no parameter, which must land on the storefront's own origin | JS and API reverse to locate the setter; target lock to run the login |
| **K8** guest order read where the token is the only control | an order code plus a token issued for a different order answers 200 | **no anonymous route is in `occ-paths.txt`** (zero matches for `anonymous`), so the route has to be taken from the storefront's own thank-you page, which is the caller the library cites | `GET /api/v2/sd/users/anonymous/orders/{code}?fields=FULL` with the guest token minted by our own guest checkout, using a code that is not ours; **control:** our own guest code with the same token, then a fabricated code | JS and API reverse to confirm the route shape from the thank-you page; target lock to hold the code |
| **K10** Data Hub Adapter reachable | one reachable adapter endpoint with the default client | **no Data Hub path is in the repo.** The row is `_knowledge/hybris-platform/PRIMITIVES.md` 12 and the CVE is SAP's; the extension is standard, the deployment is unknown | One `GET` per in-scope host on the adapter's documented root (`/datahub-webapp/v1/...`) plus the default-client token request; **control:** a path on the same host that is known to 404, so "not found" and "not deployed" are distinguishable | target lock (it owns the host list) |
| **K37** stored-value identifier accepted as proof of ownership | a redeem, apply or transfer route that takes a card number the caller does not own and still moves the value | the two candidate acceptors are `POST /loyalty-card/customer-email` and `POST /loyalty-card/phoneNumber`, from `05-lanes/js-corpus-analysis.md`; `SYSTEM-MAP.md` D7 records that both sit on a form that is not deployed. F10 already returns a card number to an unauthenticated caller | `POST /loyalty-card/customer-email` with `sd1`'s session and `sd2`'s card number; **control:** the same request with `sd1`'s own card number, which is the only arm that proves the route works at all. If both forms 404, the row's answer is "no acceptor on the deployed estate" and K37 stays open with that recorded | target lock (it holds both accounts and F10's card numbers) |

## What this file does not do, and what it needs

- **It does not measure anything.** Every row above is a request that has not been sent. The file's value is that the
  route, the control and the lane are named, so a lane does not spend a run deciding what "closing K4" means.
- **Two rows cannot be run until the route is located** (K5, K6) and one until the host list is in hand (K10). That is
  the honest order: locate, then send, then record. The locate step is the JS and API reverse lane's, which is exactly
  the lane main has just staffed.
- **A "dead" answer is as useful as a live one**, and the dead list is where it goes, with the control that produced it.
  Four of the eleven K entries are already there, and K2's route is there with its build caveat.

## What was checked before filing

Every path, route and row cited above was read at `7dca36a0`: `tools/occ-paths.txt` (238 lines, two consignment routes,
zero `anonymous`), `superdrug-dead-list-2026-12-07-c8912494.md` (rows 10, `C11 / K3`, `K1`), `SYSTEM-MAP.md` (D7, D9,
I2, C5), `05-lanes/js-corpus-analysis.md` (`/loyalty-card/customer-email`, `/loyalty-card/phoneNumber`), and
`_knowledge/GAPS.md` for the eleven entries and the four status pointers. Nothing was inferred from memory and no
request was sent.
