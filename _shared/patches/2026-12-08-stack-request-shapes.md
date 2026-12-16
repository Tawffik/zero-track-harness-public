# Patch: two stack rows state requests their sources do not print, 2026-12-08

Both found by running the payload-presence check over the stack axis with every capture present locally. Both rows are `D`
and unmeasured, so nothing was ever tested against the shapes they state; the cost of the defect is that the first lane to
try one sends a request that cannot work and records the surface as absent.

**Row 57, `clinical/meddbase`.** The cell states `POST /patientportalapi/anonymousappointmentbooking/registerpatient` and two
siblings. That prefix is not in the capture: it is the section name and the method names lowercased and run together. The
capture prints the real routes in its API index, under a different prefix and hyphenated:
`/patientportalapi/anon-booking/register-patient`, `/anon-booking/book`, `/anon-booking/submit-validation-code`,
`/anon-booking/resend-validation-code`, with the anonymous search family beside them at `/anon-booking`'s sibling
`/anon-appointment/` (services, sites, clinicians, types, proposed-time-slots).

The row is honest about guessing, which makes this worse rather than better: it says "the route prefix is our reading of
it". A reader takes that as permission to guess too, when the source prints the answer. The replacement removes the guess
and anchors on the path the capture prints, byte-verbatim.

**Row 39, `hybris-occ`.** The cell states `GET /api/v2/sd/products/suggestions` twice with `max-age=3600`, anchored on S6,
whose request is `GET https://<sap-commerce-server>/occ/v2/<some-base-site>/users/current/orders` and whose header is
`cache-control: public, max-age=120`. The suggestions path and the 3600 are our own estate measurement of a different path,
and the `Result` cell already says so in full. The row is `F`, so the shape cell has to be the source's request; the estate
control belongs where it already is.

Read at HEAD on 2026-12-08, 23:40 EET. Not applied by the lane that wrote it; both files belong to the stack library lane.

```
file:      _knowledge/clinical/meddbase/PRIMITIVES.md
anchor:    `POST /patientportalapi/anonymousappointmentbooking/registerpatient`, `bookproposedappointment`, `submitvalidationcode`; the vendor's own example calls `auth/config` with only a client key. The operations are in the capture and the route prefix is our reading of it
replace:   `POST /patientportalapi/anon-booking/register-patient`, `.../anon-booking/book`, `.../anon-booking/submit-validation-code` and `.../anon-booking/resend-validation-code`; the vendor's own example calls `auth/config` with only a client key. The paths are printed in the capture's own API index, beside the anonymous search family `anon-appointment` (services, sites, clinicians, types, proposed-time-slots) [A: S64 "/patientportalapi/anon-booking/register-patient" captures/meddbase-patient-portal-api.md]
why:       the stated prefix and path segments are composed from section and method names; the capture prints
           /patientportalapi/anon-booking/register-patient and its siblings, and the row's own hedge invites a reader to
           guess where the source already answers.
```

```
file:      _knowledge/hybris-occ/PRIMITIVES.md
anchor:    `GET /api/v2/sd/products/suggestions` twice (public, `max-age=3600`), then the private path twice and compare `cache-control`, `Age` and HIT/MISS
replace:   `GET https://<sap-commerce-server>/occ/v2/<some-base-site>/users/current/orders` twice, unauthenticated, and compare `cache-control`, `Age` and HIT/MISS against the same path under a session. The source prints the header the 200 carried before the fix, `cache-control: public, max-age=120`
why:       an F row's shape cell states a path and a header value that its only anchor does not contain, and the source's
           header for the same primitive is 120 rather than 3600. The estate measurement that produced 3600 stays in Result.
```

**C22, class axis, so the argument does not come back.** This row is right and the check is right, which is the confusing
case. The capture prints the body three times as `{"message":"negative tips","tokens":-100"}`, with an extra double quote
before the closing brace, so the exact string in our cell occurs zero times and the tool's `ABSENT` is literally correct.
The values are all there. The cell dropped a typo in the source, which is what a lane needs, and the clause below says so in
the row so the next reader does not relitigate it.

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    The request the writeup used: `POST /endpoint` with `{"message":"negative tips","tokens":-100}`.
replace:   The request the writeup used: `POST /endpoint` with `{"message":"negative tips","tokens":-100}` The capture prints that body with a stray closing quote after `-100`; the cell drops it because a lane has to send valid JSON, and that stray quote is the only difference between the cell and the source.
why:       the tool flags the cell as absent because the source prints a stray quote after -100; the row should say which
           of the two it kept and why, rather than leaving a reader to conclude either the tool or the row is wrong.
```
