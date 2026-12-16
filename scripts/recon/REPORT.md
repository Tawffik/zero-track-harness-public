# Recon run: cloudinary, 2026-12-10

One programme, run end to end. Scope read today from the estate's record of the programme's own page
(`programmes/cloudinary/scope.md`, scope read 2026-12-07), cross-checked against
`BugBountyCI/scope/authoritative_scope.yaml`. Admission is the intersection, fail closed.

## Numbers

| measure | value |
| --- | --- |
| hosts enumerated (subfinder 5,888 + certspotter 297, union) | 6,125 |
| hosts admitted by the scope gate | 5 |
| hosts refused | 6,120 |
| hosts probed | 5 |
| live hosts | 5 (mediaflows 200, res 301, console 302 -> /users/login, api 403 Cloudflare, dimensions 404) |
| paths recorded with provenance | 96 |
| paths that answer | 3 (the three roots) |
| paths that are noise | 91 (api.cloudinary.com serves the marketing 404 page for every path) |
| rows the gate dropped as out of scope | 1 |
| parameters | 0 |
| active requests | 140, serial at 1/s |

## What the gate did to the estate's own record

The held endpoint list for this programme is 167 lines (`programmes/cloudinary/endpoints.txt`, 56 lines, plus
`recon/extracted/js/endpoints.txt`, 114 lines, minus comments). **93 of those 167 lines name a host the programme's
own page does not scope**, including `support.cloudinary.com`, which the same scope.md names as an exclusion, and
`bugcrowd.com`:

    analytics-api-s.cloudinary.com, bugcrowd.com, cloudinary.com (apex paths outside /console),
    dev.cloudinary.com:3002, production-code-snippets.cloudinary.com, support.cloudinary.com,
    training.cloudinary.com, video-analytics-api.cloudinary.com

74 held lines are in scope. A fuzz lane reading the held file as-is would send requests at an explicitly excluded
host on the first pass.

## New against what we already held

- new paths not in the held set: 66, **all of them the 404 error-page links on api.cloudinary.com**
- new paths that answer: **0**

The archive corpus is the reason. Wayback CDX returns 8,000 URLs for the apex and **none of them are in scope**,
because the five-asset allowlist admits `cloudinary.com` only under `/console`. A prefix query per asset gives the
in-scope archive: console 4, res.cloudinary.com 14, api.cloudinary.com 0, mediaflows.cloudinary.com 43,
dimensions.cloudinary.com 28 (85 URLs). Those are not ingested yet; that is the next run's first job.

## Honest reading

The console is behind a login (302 -> /users/login), the API answers 403 from Cloudflare, and the one open host
(mediaflows) is a CloudFront app. Unauthenticated recon of this programme produces three answering roots and no
parameters. That is a property of the programme, not of the instrument: the instrument found 6,125 names and the
scope admits 5.
