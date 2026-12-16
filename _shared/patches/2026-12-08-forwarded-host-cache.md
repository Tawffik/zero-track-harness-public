# Patches for the forwarded-host cache row, 2026-12-08

Three edits into files that already exist, plus one file I wrote and am sending whole. The gap: the estate holds the
technique and cannot reach it from the method. `C11`'s precondition is a header mirrored into a response header; this one
is a header the origin consumes to build the page, which is a different fingerprint and a different close. No row carries
it, `METHOD.md` stages S2 to S5 never mention a cache key, and `knowledge/CACHE-DESYNC.md` is true and unreachable
because no stage points at it.

Read at HEAD on 2026-12-08, 19:00-19:10 EET. Nothing here was applied by the lane that wrote it. All four changes were
put into a checkout with the real `scripts/knowledge-lint.py` and the real captures, and the gate reports rows 103,
anchors 126, L1 to L9 at zero. The gate found one real defect in the first draft and it is fixed here: an `F` row may not
anchor a key that carries no URL, so the tips file is cited in the Source cell and not anchored.

---

## P1 - to the lifecycle lane: two register keys, `X78` and `X79`

`sources/SOURCES.md` allocates the `X` space from this lane, so this is a request for a contiguous block rather than a
number taken. `X77` is the last row at HEAD.

```
file:      _knowledge/sources/SOURCES.md
anchor:    | X77 |
replace:   the X77 row unchanged, followed by these two rows.
why:       the new class row quotes a request from X78, and the estate already holds the same technique as X79, which
           nothing reads because the repo sits under Archive in ESTATE-REGISTER.md row 23.
```

| X78 | PortSwigger Research, "Practical Web Cache Poisoning" | https://portswigger.net/research/practical-web-cache-poisoning | 2018-08-09, fetched 2026-12-08 | O | `X-Forwarded-Host` consumed for an Open Graph meta tag, the canary-then-payload order, `Age: 32707` with `X-Cache: Hit from cloudfront` as the stored copy, and the `X-Forwarded-Scheme` and `X-Forwarded-Server` variants | `captures/x78-portswigger-practical-web-cache-poisoning.md` |

| X79 | bug-bounty-tips-skills, "Cache Poisoning via Unkeyed Headers (X-Forwarded-Host / X-Forwarded-Scheme)", the estate's own copy of the tips repo | no public URL - the Notion page it was exported from is not public, and the repo is listed under Archive in ESTATE-REGISTER.md row 23 | fetched 2026-12-08 | O | the technique as a tip, with `X-Forwarded-Host`, `X-Forwarded-Scheme: http` and `X-Original-URL: /evil` in one payload block and no request line | `captures/x79-bug-bounty-tips-unkeyed-headers.md` |

The two captures travel with this patch as
`_knowledge/sources/captures/x78-portswigger-practical-web-cache-poisoning.md` and
`_knowledge/sources/captures/x79-bug-bounty-tips-unkeyed-headers.md`.

---

## P2 - to the Class axis lane: `C63`, in a part of its own

The cache rows are `C9`, `C10` and `C11`, in Part 1, and inserting `C63` between them would break the id order the part
keeps. `C62` set the precedent of a row in a part of its own. The argument for admission test 2 is written under the row,
because the row has to say what a lane still learns when a scanner already covers the technique.

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    ## What this axis is not
replace:   Part 8 below, then the heading unchanged.
why:       the forwarded-host shape has no row; C11's precondition is a header mirrored into a response header, this one is
           a header consumed to build the page, and X69 states steps with no request line so it cannot carry an F row alone.
```

## Part 8 - the cache key beside the request

| C63 | A header the cache does not key on is consumed by the origin to build the page | cache / edge | An edge that stores a response for a path we can request with no session, and an origin, or an upstream proxy the edge sits in front of, that reads `X-Forwarded-Host`, `X-Forwarded-Scheme` or `X-Forwarded-Server` to build an absolute URL, a `Location`, a cookie domain or a meta tag. The stored copy has to reach a second client, or there is no victim and no row | The canary first, then the payload, then the second client. Quoted from the writeup: `GET /en?cb=1 HTTP/1.1` with `Host: www.redhat.com` and `X-Forwarded-Host: canary`, and the canary comes back inside an Open Graph meta tag; the payload is the same request with `X-Forwarded-Host: a."> alert(1)`. The stored copy is shown by a second host answering with `Age: 32707` and `X-Cache: Hit from cloudfront`, and the same header family reaches a `Location` through `X-Forwarded-Scheme` [A: X78 "GET /en?cb=1 HTTP/1.1" captures/x78-portswigger-practical-web-cache-poisoning.md] [A: X78 "X-Forwarded-Host: canary" captures/x78-portswigger-practical-web-cache-poisoning.md] [A: X78 "X-Cache: Hit from cloudfront" captures/x78-portswigger-practical-web-cache-poisoning.md] | F | X78 O 2018-08-09, X79 O fetched 2026-12-08 - the writeup carries the request and its URL, the tip carries the header set and no request line and no public URL, so the row does not rest on it for the shape | - | - |

**Why `C63` passes admission test 2.** Nuclei ships cache-poisoning templates and every CDN vendor documents the header, so the first half of the test is against this row. What a template cannot do is tell a lane which of a host's inputs the origin actually reads, or whether the edge keys the one it reads: the template sends a canary and reports that the canary came back. The row is admitted because it carries the order that turns a reflection into a verdict, canary, then the stored copy read by a second client, then the payload, and because its falsifier closes the class in one request when the canary never reaches the stored copy. A lane that runs the template learns that the template fired. A lane that runs this row learns whether the host can be poisoned, what a second client would have received, and where to stop. The request shapes and the reach table are in `knowledge/CACHE-DESYNC.md` (`CACHE-1` to `CACHE-5`), which is where a lane goes next.

---

## P3 - to the method lane: the cache key as a field of the sweep

Two edits in `METHOD.md`. S5 gains the field and the enumeration table that decides what to fill it with; S3's row fields
gain the column, so `ENDPOINTS.md` has one definition of its columns rather than two. S5 is the stage where the answer is
produced, which is why the table is there and not in recon: recon produces hosts, S5 produces a result per row, and the
cache key is a property of a row.

```
file:      _knowledge/METHOD.md
anchor:    each row carries method and path, where it was found, what it takes to call it, what it returns, and the last test with
             its date and status;
replace:   the same sentence with the cache-key clause appended.
why:       the field S5 fills has to land somewhere in ENDPOINTS.md, and the columns are defined in S3.
```

```
file:      _knowledge/METHOD.md
anchor:    **Produces.** A result per row per identity, and leads that name the other rows they connect to.
replace:   the same sentence, then the cache-key field as its own paragraph.
why:       the field is an output of the sweep, not a note the lane keeps in its head.
```

```
file:      _knowledge/METHOD.md
anchor:    - no lead is filed from this stage.
replace:   a done-when bullet for the cache-key field, then this bullet unchanged.
why:       a field with no done-when is a suggestion; this makes an empty cell on a CDN-hosted asset a stage that is not
           done, and `no shared cache, checked <date>` the legal way to say the question does not apply.
```

```
file:      _knowledge/METHOD.md
anchor:    **How.** `_shared/METHOD-LAYER.md` section 3 rules 3 and 4, and the class order per type in section 2. Authn and authz
replace:   the enumeration table below, then this paragraph unchanged.
why:       the reel's one transferable part is the table of what the origin reads against what the cache keys. It is written
           here against two sources that state the inputs (X78, X79) rather than from the video.
```

The table:

| What the origin may read | The question the field answers | The cheapest test |
| --- | --- | --- |
| `Host` | does the origin build absolute URLs from the host it is asked for | one request with a `Host` the edge routes and the origin echoes |
| `X-Forwarded-Host` | is it consumed for a `Location`, a cookie domain, a meta tag or an asset URL | one canary request, then the same path from a second client with the header absent |
| `X-Forwarded-Scheme`, `X-Forwarded-Server` | is the scheme or the server name rewritten from a header | the same canary, one header changed at a time |
| `X-Original-URL`, `X-Rewrite-URL` | does the origin route on it while the edge keys the path | a path the edge caches against an origin route the edge does not key |
| path normalisation and delimiters | do the edge and the origin disagree about where the path ends | the delimiter set in `knowledge/CACHE-DESYNC.md` `CACHE-2` |
| cookies, and `Vary` | is a response stored per user when it should not be | a second client reading the first client's stored copy |

---

## P4 - the file I wrote, sent whole

`_knowledge/classes/knowledge/CACHE-DESYNC.md` is mine, so it travels as a file rather than a patch. Two changes: a fifth
row, `CACHE-5`, which is the forwarded-host shape with its anchors and its falsifier, and a reach row for a host behind a
CDN whose origin builds absolute URLs. The tips file is cited there by key and by path, so the file that states the
technique stops being invisible.

| File | Change | Why |
| --- | --- | --- |
| `knowledge/CACHE-DESYNC.md` | `CACHE-5` added to section 2, and the tips file named in it | the shape had no row in the file that a lane loads before a cache claim, and the tips file that states it is archived and read by nothing |
