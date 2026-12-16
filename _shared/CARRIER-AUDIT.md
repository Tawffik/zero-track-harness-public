# CARRIER AUDIT - what each closed verdict read, and whether that carrier is reliable on that host

2026-12-10 16:21-16:23 EET, infra lane. One row per closed verdict in `CLASS-MATRIX.md` (every row whose status is
`negative`), asked two questions: **what did the verdict read**, and **is that carrier reliable on that host** - the
second answered from `_shared/RESPONSE-CONVENTIONS.md`, which was measured host by host.

**What this is not.** Not a re-measurement. Not one verdict is reopened as a measurement, because the requests behind
them may well have been made correctly and read correctly. Where a defect turned up it is in **how the measurement is
described**, and the fix is a correction to the description, not a new request.

**The headline.** Twenty-five closed verdicts audited. **Every verdict survives.** Three defects found, all of them in
the sentence that says how the verdict was reached: one request path that is not the route that was measured, one
control stated as a byte count when the real control was a different body, and one carrier that is not in the four the
conventions file lists. That is the same defect as A4 in miniature - the attempt file is careful and the summary is
what drifts.

## The table

`carrier` is what the verdict actually turned on: **status**, **body**, **header**, **redirect target**, or a fifth kind
where the answer is not in the response at all (latency, DNS, file content). `reliable` is the audit's answer.

| row | host | carrier it read | reliable on that host | audit |
| --- | --- | --- | --- | --- |
| SW-M-AZ-01 | `mylocalina.ch` | status + body: 404 for an invented uuid against 200 for the live id | **no - the route does not exist publicly; the 404 is a framework route miss** - see `_shared/MYLOCALINA-CARRIER-MAP.md` | **reopened as unverified** 2026-12-10 16:26 |
| SW-M-AZ-02 | `mylocalina.ch` | status: 400 | **the cell's request path is not the route** - see finding 1 | sound verdict, **cell corrected** |
| SW-M-AZ-03 | `digitalone.ch` | status: 401 gated, 200 public | yes - invented path 404/21,435 | sound |
| SW-M-AZ-04 | `digitalone.ch` | status + **header**: 401 `mcp_unauthorized` with `www-authenticate` metadata | yes, and the header is the informative carrier | sound |
| SW-M-AZ-05 | `my.mycommerce.shop` | status + **redirect target**: 302 to the panel for live, `CODE:404` for invented | yes - re-measured 2026-12-10: live 302 carrying the id in `return_url`, invented 404/21 | sound |
| SW-M-AZ-08 | `search.ch` `itjs` | status: 404 traversal, 200 plain bundle | yes - invented path 404/21,907 | sound |
| SW-M-AZ-13 | `mylocalina.ch` | status: 403 roleless, 401 with no token, 403 on a role-gated route | yes | sound |
| SW-M-AS-05 | `rest-api.renovero.ch` | status: 401 on every path, `OPTIONS` 500; control `allow:` on the open host | **the status is a constant on that host, and the row says so** - this is the model case for the whole audit | sound |
| SW-M-AS-06 | `login.search.ch` | status: 302/0 on five registration paths | yes - invented path there is 404/14,226, so 302/0 discriminates | sound |
| SW-M-AS-07 | `auth.staging.local.ch` | status + body: identical statuses and identical 193-byte refusals | yes | sound |
| SW-M-AS-08 | `auth.localsearch.ch` | status + **redirect target** + body: 400 on a foreign URI, `invalid_scope` delivered to the registered URI | yes - and note a bare path on that host 302s to `/login` whatever it is, so only the authorize endpoint answers | sound |
| SW-M-IN-01 to IN-06 | four hosts | status/body comparison against each row's own control | yes, and each row's claim is an indistinguishability claim, which is the right shape | sound |
| SW-M-BL-02 | `bookingwidget.local.ch` | **body**: 58-byte `{"message":"The resource could not be found","status":404}` for the invented id against 5,776 bytes of form schema for a foreign id | **the status on that endpoint is a constant 200** - see finding 2 | sound verdict, **cell corrected** |
| SW-M-UD-01 | `digitalone.ch` | body: 200 carrying public fields only | yes | sound |
| SW-M-UD-02 | `digitalone.ch` | status + header + body: published metadata, every endpoint 401 | yes | sound |
| SW-M-UD-03 | `my.mycommerce.shop` | status + body: 302 live, `CODE:404` invented | yes - confirmed by the same pair tonight | sound |
| SW-M-UD-05 | four hosts | body: the malformed answer against its well-formed twin | yes | sound |
| SW-M-UD-06 | `*.clubs.localcities.ch` | status: 201 of 524 answer the same 302 as an invented name | **the 302 is a catch-all there, and the row says so** | sound |
| SW-M-XS-01 | `search.ch`, `placeproxy` | body: payload encoded or absent | yes | sound |
| SW-M-XS-06 | renovero | **header**: no `ACAO`, with a no-`Origin` control | yes | sound |
| SW-M-IF-01 | `*.search.ch` | status: same 302 as the invented name | yes | sound |
| SW-M-IF-03 | `s.localcities.ch` | status + body + **User-Agent** | yes, because tonight's re-run recorded the UA on every request | sound |
| SW-M-IF-04 | `placeproxy.localsearch.ch` | **latency** - not one of the four carriers | a timing baseline is a carrier of a fifth kind and needs its own baseline, which the row has | sound, and **superseded by SW-M-IF-07's listener** |
| SW-M-IF-06 | seven hosts | **file content**: the bundles, the source map, the discovery documents | yes, with a positive control that hit in every corpus | sound |
| SW-M-XS-07 | four names | **DNS**: none of the four resolves | yes, and it is a carrier of its own kind | sound |

## Finding 1 - SW-M-AZ-02's request cell is not the route that was measured

The cell records `GET /api/v1/public/review-reservation/<token>`. That path **does not exist**: it answers 404 with a
Spring body that echoes the caller's own path, for every shape - 16 digits, a word, `abc`, 20 digits, and no token at
all. Measured 2026-12-10 16:21 EET, five requests.

The route in `SYSTEM-MAP.md` E2 is nested: `/api/v1/public/restaurants/{restaurantId}/review-reservation/{token}`, and
on that route the cell's 400 **reproduces exactly**: `{"status":400,"message":"This reservation does not exist."}`, 90
bytes, for both a 16-digit token and a word. With no token the nested route answers 404, so the 400 is not a constant
and the status does discriminate.

So the verdict is right, the measurement behind it was right, and the cell lost the `restaurants/<id>/` segment on the
way into the summary. The danger is what a reader does with it: re-running the cell's path gives a 404, and 404 on that
host means "no such route", which is one step away from writing down "the endpoint is gone" or "404 means the token is
invalid". Corrected in `CLASS-MATRIX.md`'s annotation block.

One more thing the pair establishes: `abcdefghijklmnop` gets the same "does not exist" as a 16-digit token, so the
handler does not validate the token's shape. The row's negative is a **lookup** refusal, not a format refusal, and the
cell should say lookup.

## Finding 2 - SW-M-BL-02's control is a body, not a byte count, and the status there is a constant

The cell records the control as "200 / 5,789 bytes". On `bookingwidget.local.ch` a 200 is a constant: an invented
`placeId` also answers **200**, with a 58-byte body that says `{"message":"The resource could not be found","status":404}`.
So the status carries nothing and a byte count alone is not a control either - it is a size.

The attempt file (`attempts/2026-12-10-sw-bl-02-booking-widget-api.md`, request 6) has this right: it records the
58-byte body for the invented id and reads the object half on the body. The verdict stands. The cell is what a reader
trusts, and the cell states the one field that cannot decide it. Corrected in the annotation block: the control is the
58-byte body, and the status on that endpoint is a constant.

## Finding 3 - two carriers that are not in the four

SW-M-IF-04 closed on **latency** and SW-M-XS-07 closed on **DNS resolution**. Both are legitimate carriers and neither is
a status, a body, a header or a redirect target. `RESPONSE-CONVENTIONS.md` lists four because four is what the hosts
showed; the audit found two more in the rows themselves. A row using either owes its own baseline - IF-04 has one
(0.23 s against 0.62-0.70 s) and XS-07 has one (four lookups against a control pair), which is why both survive.

## The three checks main asked for, answered

- **Anything closed on a 200 at `bookingwidget.local.ch`:** one row, SW-M-BL-02. Verdict sound, cell's control corrected
  (finding 2). **SW-M-BL-06, the authenticated half, is still `unmeasured`** in the matrix - no lane closed it, and no
  lane should: an anonymous response cannot close an authenticated row.
- **Anything closed on a 200 at `app.localclubs.ch` or `form.localclubs.ch`:** **no row in the matrix targets either
  host.** Nothing to audit. The finding that a 200 there is byte-identical to the root is now recorded so that the first
  row to touch them cannot misuse it.
- **Anything on `login.search.ch` that read a 200 as accessible:** **none.** Every row on that host is `unmeasured`
  (AS-01, AS-02, AS-09, XS-02) or reads a 302/404 (AS-06). The 200 on `/login` is a sign-in form and no verdict treats
  it as anything else.

## What is owed, and by whom

- **Every row above is anonymous.** No verdict in this audit was measured with an account, and the authenticated
  second state that SW-M-AS-01, AS-02, AS-03, AS-09, AZ-10, AZ-12, BL-06, BL-05, XS-03 and the whole identity family
  need is owed by whichever lane holds a portal identity. This table cannot be read as complete until those are taken.
- **`CLASS-MATRIX.md` carries three corrections** in a dated annotation block rather than edited cells, because the
  matrix is the programme's shared record and a lane annotates what it did not write.
- **The general rule this audit argues for:** a cell's control field names the **carrier**, not the number. "Control:
  the 58-byte 404 body" cannot be misread. "Control: 200 / 5,789 bytes" was misread by the next reader, who was this
  lane.

## Addendum 16:26 EET - one row did not survive, and the reason is the audit's own rule

The first pass answered the carrier question from `RESPONSE-CONVENTIONS.md`, which records what each host answers. It did
not ask whether the row's recorded request reached a handler at all. Twenty-five requests against the four public
`mylocalina.ch` routes did, and **SW-M-AZ-01 fails that second question**: the public button-theme path is a framework
route miss, the same path on the authenticated base answers 401, and the client bundle contains no public button-theme
template. Full carrier map in `_shared/MYLOCALINA-CARRIER-MAP.md`.

So the audit needed a third question, which is now the rule: **did the recorded request reach a handler, or did it only
reach the framework?** On this host the two are separable by body shape - a `{"timestamp",...}` 404 is the framework
saying "no such route", a `{"status","message",...}` body is the application answering - and one row was closed on the
first while reading it as the second.

## What would change this file

A verdict that turns on a carrier the conventions file marks unreliable for that host - none did. A host whose carrier
changes between requests. Or an attempt file whose recorded request does not match its own request log, which is finding
1's shape and the one worth looking for in the rows this audit did not open: every row above was read from its cell and
its attempt file, not from its raw request log.
