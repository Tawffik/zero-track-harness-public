# CASA pack: built and measured, 6 Dec 2026

The instrument exists and has been run end to end. This is what it cost and what that does to the estimate we ranked on.

## What was built

`/downloads/casa-pack/` — four scripts and one complete run:

- `extract_requirements.py` turns the published CASA Test Guide into data: 55 numbered tests, each with the evidence the guide asks the client for, the test procedure and the pass condition, copied verbatim and stamped with the source file's sha256.
- `casa_audit.py` is the runner: 40 mapped checks across the requirements that can be decided from source, file-and-line evidence for every verdict, MANUAL plus the client artifact request for the rest.
- `merge_report.py` folds a human pass into the automated output.
- `runs/connectivity-app/` is one real run on a real app (Google's open-source Connectivity app sample, 393 lines: `index.js`, `oauth2-flow.js`, `database.js`, `app.yaml`). `report-final.md` is what a client would receive.

## The measured numbers

| Stage | Measured | Note |
|---|---|---|
| Instrument runtime, 55 requirements | **1.0 s** | 22 auto-decided, 2 flagged, 31 to human review |
| Instrument on 245 files | **3.6 s** | the automated stage is seconds at any size tested |
| Human pass, 393 lines | **~17 min** (estimate, broken down per requirement in the report) | 33 adjudications, heaviest: dependency triage 3 min, authorization review 2 min, false-positive check 1.5 min |
| Build of the instrument | one session | extractor, runner, 40 checks, merger, one full run |

## What the run found, which is the point

Nine failures on a 393-line app, all with file and line:

- **3.1.1, 3.1.2, 3.1.4** — the app takes the acting user's identity from the request body (`index.js:49`) and uses it as the database key (`database.js:44-48`), with nothing verifying the request came from Google Chat. A forged event naming another user reads and writes that user's stored OAuth credentials.
- **3.1.5** — the OAuth `state` is base64 JSON, unsigned and not tied to a session (`oauth2-flow.js:99`, `:116-121`).
- **5.1.2** — open redirect: `res.redirect(state.configCompleteRedirectUrl)` with no allowlist (`oauth2-flow.js:161`).
- **7.1.2, 7.2.1, 7.2.3** — the inbound event endpoint has no signature verification and no replay protection (`index.js:46-49`).
- **6.1.1** — 52 known-vulnerable versions across 267 locked packages (OSV), confirmed as a list, not yet a reachability verdict.

And one honest miss: **the instrument's only automated FAIL that a human checked was a false positive** (6.5.1, "credentials in logs" — the regex matched a log message containing the word "token", not a token). One for one. That is the most useful number in this document, because it is exactly what a $499 automated checklist sells as an assessment.

## Does the option stand, and does 8-12 hours hold

The estimate holds for a client app, but for a different reason than we assumed, and the split matters for pricing:

- The **instrument** is seconds. It will never be the cost.
- The **human pass** scales with code the reviewer must read: ~17 minutes for 400 lines, so a 5,000-line add-on is 3-4 hours, and a 20,000-line one with real infrastructure is 10-15 hours.
- The **client's own artifacts** (policies, MFA screenshots, DNS records, production SBOM) are outside both numbers, and they are where a real engagement's calendar time goes. We cannot measure that without a client.

So: **8-12 hours is right for a real app and wrong for a small one.** A 400-1,000-line add-on is 2-4 hours, which at $750 is $190-375/hr; a mid-sized app is 8-12 hours, which is $63-94/hr as ranked. The price does not need to change; the *segmentation* does — small add-ons are the better business per hour, and there are more of them.

Two corrections to what we had:

1. **The spec has 55 numbered tests, not 48.** Relaticle's 48 was their assessment scope. A pack built on 48 would be auditable as stale on day one. Ours carries the guide version and sha256 so the client can diff.
2. **Automation is a candidate generator, not an auditor.** One flag, one false positive. Any competitor selling a scan without a named human pass is selling the thing that failed here.

## What I would do next with it

1. Run it on three more real add-ons of different sizes and record the human pass each time. That turns ~17 minutes per 400 lines into a measured curve instead of one point, and it is the number that prices the product.
2. Turn `requirements.json` into the client-side request sheet (it already holds the exact evidence list per requirement), so the client knows on day one what to hand over. That sheet is most of what a buyer is paying for.
3. Nothing else until those two exist. No outreach, no listing, no contact — per rule 14.
