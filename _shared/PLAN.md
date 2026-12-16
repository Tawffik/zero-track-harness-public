## Part two - today

**Date:** 2026-12-15 (Tuesday). Rewritten 16:30 EET. Runs to the end of the day. This block replaces the 12 December
one, which is kept in full below under its own heading rather than deleted.

**The plan is not written here twice.** `programmes/cloudinary/PLAN-2026-12-15.md` is today's plan for both targets,
written from the tree by the Cloudinary/Aiven plan lane: two hard constraints, the ownership correction, what the two
scope reads found this morning, and the open items in the order they should run. This block names the targets and
records what the day has done; where the two disagree, the plan file is the plan and this block is the record.

### 1. Cloudinary

The month's programme, and the one that carries the day. Done this morning, per the plan file: the scope read and its
dated read, the debt owner correction, the klaw argument. Open, in order: the rotation cell (does rotating the API
secret invalidate a signature issued before the rotation, with a 401 control on the same asset), the coverage claim on
the three unheld queue rows, and one cheap hand-paired cell on the delivery surface - the programme prohibits scanners,
so a control-and-test pair is the only shape available. The strongest thing the tree holds here is a signed URL that is
a capability on a name rather than on a revision. Nothing filed.

### 2. Aiven

Worked alongside, second. The programme page was re-read live today, 34,236 rendered characters, and the re-read found
no change. Open: one of the two flow pairs that carry a gap, measured with its control, and the Changelog tab
reconciled against the 2026-12-06 transcription.

Neither target is blocked on a decision of his except the money routes.

**Why this block is dated today.** It was rewritten at 16:30 EET on 2026-12-15 because `day-scope` refused to judge the
day from a block dated 2026-12-12: a block that is not today's date is stale by its own words, and the fix belongs in
the block, not in the gate.

## The 2026-12-12 plan, closed, and kept for the record

**Date:** 2026-12-12 (Saturday). Rewritten 11:10 EET. Runs to the end of the day. Every line is landed, next, or blocked with the blocker named.

**The words, because they stopped meaning the same thing at 11:00.**

The queue now sets `state: done` by one rule, written in its own header: "files that exist are `done`, absent files are `open`". That is a path audit, not a measurement audit. So on this plan:

- **landed** = the out file exists at head. This is what the queue calls done.
- **measured** = the file carries a request, its response and a control.
- **designed, not run** = the file is a pair or a chain written to be run, and says so.

Eleven of eleven out files are landed on both targets. That is not the same as twenty-two steps measured, and the table below says which is which.

#### Cloudinary - worked and closed today

**All eleven out files landed.**

| Step | Out file | Carries | Note |
| --- | --- | --- | --- |
| 1. Recon | `RECON.md` | measured 10:35, GETs on all six host rows | five-host allowlist only |
| 2. Path analysis | `PATHS.md` | document read plus today's route probes | ten routes, each with what it is keyed by |
| 3. Fuzzing | `FUZZING.md` | two attempt files behind it: normalisation pairs, delimiter pairs | authorization half UNMEASURED: needs a second identity |
| 4. Into the target | `ATTEMPTS.md` | five attempt files, one per question measured this morning | folder-role hypothesis refuted with a control pair |
| 5. JavaScript | `JS-READ.md` | one anonymous GET plus the bundle read | found the mediaflows bundle path defect |
| 6. Model | `TARGET-MODEL.md` | this lane, 10:56. No request: built from the nine files | seven nodes, six objects, four assumptions |
| 7. Services | `SERVICES.md` | eight curl GETs, header-level capture | 401/404 split confirmed at header level |
| 8. Trust boundaries | `TRUST-BOUNDARIES.md` | measured, invented-identifier controls | `res` is the authority on cloud existence, `api` never is |
| 9. Endpoint to endpoint | `CHAINS.md` | measured on our own cloud `q6bucujl`, ten cells | the signature is bound to the asset, not the path |
| 10. Attack chain | `ATTACK-CHAINS.md` | zero requests; assembles 1-9 | chains A and B measured, C closed, D no edge, E a hole |
| 11. Continue | `LIFECYCLE.md` | rewritten in place | four classes with status, two CLOSED-NEGATIVE with controls |

**Furthest point.** The delivery signature property (asset-bound, survives rename and destroy) is the strongest measured result on either target, with a control at every cell. Nothing filed.

#### Aiven - worked and closed today

**All eleven out files landed, plus klaw at 12, which is open.**

| Step | Out file | Carries | Note |
| --- | --- | --- | --- |
| 1. Recon | `RECON.md` | **zero requests**, reading of the programme record | says so in its own first paragraph |
| 2. Path analysis | `PATHS.md` | the OpenAPI document, 367 paths, 521 operations | 2,192,262 B, read 2026-12-12 |
| 3. Fuzzing | `FUZZING.md` | **24 requests**, measured pairs | the validator passes `SELECT 1; DROP TABLE zz` |
| 4. Into the target | `ATTEMPTS.md` | the anonymous pass, 30 requests, four control arms | no credential held, and the file says so first line |
| 5. JavaScript | `JS-READ.md` | **4 requests**, paced | the count is measured, not read second-hand |
| 6. Model | `TARGET-MODEL.md` | measured model plus the console capture | the console never calls `api.aiven.io` |
| 7. Services | `SERVICES.md` | **1 request**, 6.6 MB `service_types` | four types carry a free-tier plan |
| 8. Trust boundaries | `TRUST-BOUNDARIES.md` | **7 requests**, headers only | a fourth in-scope host: `regatta.aiven.io` |
| 9. Endpoint to endpoint | `CHAINS.md` | **zero requests**, reading of the document | six chains, each with its gate named |
| 10. Attack chain | `ATTACK-CHAINS.md` | **zero requests**, assembles 9 against the system map | no link run end to end, and it says so |
| 11. Continue | `LIFECYCLE.md` | rewritten in place | 18 class rows, 11 at hypothesis or beyond |
| 12. klaw | `findings/klaw-cross-tenant/` | **open** | PREPARED and duplicate-checked; needs a live reproduction |

**Furthest point.** The pg validator accepts a DDL statement behind `SELECT 1;` while refusing it alone, with a control at every step - a measured inconsistency, not access. Three findings sit PREPARED: mcp-aiven blocklist bypass, klaw cross-tenant, valkey host filter.

**Record from before the set changed.** cloudinary (worked and closed today: eleven queue rows, three class rows closed out of scope, C1 and C2 prepared), aiven (worked and closed today: eleven queue rows, C11 exhausted across six repos, the klaw package prepared), superdrug (worked 2026-12-12: five requests from the page context and a registered attempt, `programmes/superdrug/sessions/2026-12-12-recon-q01.md`, `Q-superdrug-01`; recorded here rather than named as a target, because a file landing at 11:40 is not him naming a target and the set is his), zoho (worked 2026-12-11, closed today after four measured failures), perlego (the LLM work placed on the night of 2026-12-11), swisscom (closed measured, prerequisite attempt dated 2026-12-11), gitlab (closed measured, nothing filed), plaid (record only), doctolib (surface-and-transport record landed 2026-12-12, blocked on our own tooling), soundcloud (the date-of-birth negative landed 2026-12-12, record only), reddit (private-profile listing cross-account record, record only), tiktok (unauthenticated-surface hand pass, verdict dead), vinted (anonymous-surface record, record only, no testing claimed), mattermost (stopped by his word at 09:45, no further runs), hubstaff (recon and DNS page landed, the account half still unmeasured). None of them is named as a target above.

### 1. Shopify

Three rows done (`RECON.md`, `ENDPOINTS.md`, `STRUCTURE.md`), four open, and the one that pays is blocked on a paid
store: the merchant-content half of the agentic surface cannot be reached from a dev store, and buying one is his
decision. `programmes/shopify/QUEUE.md` carries the rows.

### 2. Standoff 365

Exhausted without an account: the scope record and the band are in `programmes/standoff-365/`, and the programme is
ranked on the board. Nothing on it moves until an account exists.

### 3. Superdrug

The day's real finding: the wishlist default resolver, prepared and not fileable until the cache question is repeated
(`programmes/superdrug/findings/PREPARED-wishlist-idor-2026-12-12.md`). Three attempts registered, one class closed in
both directions, the anonymous half closed negative.

### Next, in order

1. **The class rows.** 34 rows cut, one class per row: Cloudinary 17 (12 placed, 5 open), Aiven 17 (12 placed, 5 open). These are the rows that use the four lanes that were dry on the target.
2. **The route rows.** **185** undocumented Aiven routes - the re-cut number, from `programmes/aiven/ROUTE-RECUT-2026-12-12.md`;
   the 151 in `HIDDEN-ROUTES-2026-12-12.md` was one source's cut. Of the 185, 143 were asked by the sweeps and the
   remaining 42 were asked on 2026-12-12 (`programmes/aiven/sessions/2026-12-12-never-asked-42.md`): 21 served and
   refused, 19 not served at the path the bundle names, 2 that validate before they authenticate. All placed: aiven surface 88 (2 optimiser routes first, with a duplicate check, then 13 pre-cut batches of 7), cld console settings 23, aiven api objects 17, recon owner 15 (console-only), aiven object sweep 8.
3. **Q-aiven-12, klaw.** One live reproduction, then the finding is filing-ready.
4. **Cloudinary 3's authorization half** once a second identity exists.

### Blocked, with the blocker named

- **Cloudinary class rows open (5):** race and XSS need a lane that does not exist; OAuth fixation leaves the allowlist at the OIDC hop; account takeover and vertical role sit on the console, which is out of scope at the first redirect.
- **Aiven class rows open (5):** OAuth fixation needs an Okta employee session; account takeover needs a second address we control; race, smuggling and upload need a lane; flink is an N/A row nobody has written.
- **Money routes** (billing and trial, 7 rows): read-only until his word. No lane clicks a money action on Aiven.
- **klaw** needs a live reproduction; nothing else stands between it and filing.
- **Nothing on either target is blocked on a decision of his except the money routes and filing the three PREPARED findings.**

### Open, and unowned

- **Soundcloud's attempt counter.** `programmes/soundcloud/sessions/2026-12-12-cross-account-unmeasured.md` carries two
  fields `scripts/zt_measure.py --strict` cannot read: its verdict cell reads `unmeasured`, which is not one of holds,
  dead or blocked, and its lead cell reads "hold - not a finding until a second principal answers", which is neither yes
  nor no. Both are counted as an attempt still open, so the scoreboard reads lower than the record does. No lane holds
  Soundcloud, so this belongs to whoever takes it next. The line is theirs to fix: a plan that edits another lane's
  attempt record to make a counter agree with it has broken the record to make the instrument look right.

### Two defects in the record, not in the work

1. **The landed Part two has two empty headings** - "### 1. Cloudinary" and "### 2. Aiven" sit above the rule with no body under either, and the body that follows is the 10:40 text. This file replaces it.
2. **The queue's `done` rule changed at 11:00** from "a step is done when its evidence is in hand" to "the path exists". Every row on both targets went to done in the same minute. The rule is defensible as a landing audit; it is not a measurement audit, and a reader who takes `done` at face value will believe 22 steps were measured. This plan uses the words above instead.
