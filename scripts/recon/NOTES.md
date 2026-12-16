# Notes for the next run

## The cloudinary archive corpus is an artifact, not a cache

`out/cloudinary/raw/cdx.txt` holds 8,000 URLs (Wayback CDX, `matchType=domain`, statuscode 200, limit 8000)
collected 2026-12-10 04:16 EET, **before** archive.org began serving its "Temporarily Offline" page for CDX
queries. A rerun tonight does not reproduce it: four of four per-host prefix queries returned that page instead
of data, while a one-line query for example.com still answered 200.

- sha256: `fd5cca7ce05acbd44706a275345f9e61aab88d29718f3244416b8933c786a80a`
- mode: 0444, read-only. Do not overwrite it with a rerun's output; copy it if a run needs to consume it.
- the corpus is 7,999 cloudinary.com apex URLs and 1 apex URL with a query string. **None of the 8,000 is inside
  the five-asset allowlist**, because the programme scopes cloudinary.com only under /console. That is a result,
  not a bug in the collection.

## Capital numbers are frozen as measured

368 hosts enumerated (subfinder 353 + certspotter 93, union), 353 admitted, 15 refused, 14 seeds, 7 answering,
18 paths, 18 fuzz targets, 0 parameters, 33 active requests, recon-gate CLEAN. The archive stage did not run:
CDX and waybackurls returned archive.org's offline page, recorded as `archive_degraded`. A later pass must not
describe that run as archive-mined, even if a rerun returns data.

## What is proved, and what is not

| tool | state | evidence |
| --- | --- | --- |
| subfinder 2.17.0 | proved | 5,888 hosts for cloudinary.com, 353 for capital.com |
| certspotter (curl + jq) | proved | 297 names for cloudinary.com |
| httpx 1.13.0 | proved | seeded lab: 200 + title RECON-FIXTURE; live: 5 cloudinary assets, 14 capital seeds |
| katana 1.9.0 | proved | seeded lab: found /js/app.js from /; live: 335 URLs cloudinary, 19 capital |
| js_bundle_miner | proved | seeded lab: /api/v1/orders, param accountId, mutation:createAsset, /graphql, https://internal.example.net |
| scope_gate | proved | refuses the same server by IP when the scope names only localhost; 6 live refusals |
| recon_gate | proved | 5 planted cases PASS; live outputs CLEAN |
| clean_urls | proved | offline page -> `archive_degraded`, not zero URLs |
| gau 2.2.4 | UNMEASURED | returned 0 URLs on both programmes; wayback provider degraded tonight |
| waybackurls 0.1.0 | partial | 52 URLs for cloudinary, 0 for capital (degraded) |
| kiterunner 1.0.2 | UNMEASURED | `kr brute -u` is wrong: INPUT is positional (`kr brute http://host -w words.txt -x 404`). Fix and prove before trusting it. |
| amass 5.1.3 | installed, not used | passive enum is covered by subfinder + certspotter tonight |
| dnsx 1.3.1 | installed, not used | the gate filters hosts before resolution, so resolution was not on the path |

## Next run, in order

1. Prove kiterunner on the seeded lab (`fixtures/lab.py`), then use it against the admitted paths only.
2. Archive mining when archive.org is healthy: per-host prefix CDX, `clean_urls` already rejects the offline page.
3. A wildcard programme with a working archive is where "new paths" is measurable; capital is the candidate.
4. Land the lane in the repo as `scripts/recon/`; the two annotated held files replace the cloudinary endpoint lists.
