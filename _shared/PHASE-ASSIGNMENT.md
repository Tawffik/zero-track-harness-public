# Phase assignment: how a target's split is decided, and the split for every target we hold

**Written 6 December 2026. Version 1.0.** This is the application layer `_shared/METHOD-LAYER.md` §1 asks for and does
not contain: the six types exist there, the rule that assigns a real target to one of them and turns its budget into
numbers on a sheet does not. It supersedes nothing. Where it and METHOD-LAYER disagree, METHOD-LAYER owns the phase
vocabulary and the per-type defaults, and this file owns the assignment.

Grades as in METHOD-LAYER: **[V]** read in the source that owns the fact, **[R]** one organisation's report, **[J]** my
judgement, argued and falsifiable, **[I]** our own record, path given.

---

## 0. The thing that was still uniform, and where it lives

METHOD-LAYER v2.0 replaced the ten-stage pipeline with six budgets, and the budgets are per type. The uniform
distribution survived anyway, in the instrument the work is actually tracked in: **the coverage grid**.

Every live programme walks an `assets × classes` grid, and every cell in it weighs the same. Read from
`programmes/_INDEX.md` §1c and §3, 6 Dec 2026:

| Programme | Cells with a verdict | Cells total | What that means |
|---|---|---|---|
| `superdrug` | 9 | 442 | 2.0% walked, all four findings dead or parked, 433 cells unmeasured |
| `wordpress-plugins` | 12 | 442 | 2.7% walked, 430 never touched |
| `vercel` | 8 | 247 | 3.2% walked, closed after four surfaces |
| `mattermost` | 0 | 260 | no class verdict at asset level |
| `litellm` | 0 | 364 | not started |

A grid walked in row order is a uniform distribution with extra steps: it says the 13th class on the 1st asset is worth
as much as the 1st class on the 20th, and it cannot say that `superdrug` P4 outranks `superdrug` P1. That is the same
objection the owner made to the ten-stage pipeline, one level down, and the six budgets did not reach it.

**The rule this file adds for grids.** A grid is walked in **phase order, not row order**: every cell belonging to the
target's decider phase is walked before any cell belonging to a floor phase, across all assets. A lane that finds itself
walking asset 1 class 1 to asset 20 class 13 in order is not covering the target, it is reading it.

---

## 1. The rule that decides the split

Four questions, asked in this order, each answered in writing at the top of the per-target sheet. The fourth answer is
the split.

**Q1. What is the object that carries the bug?** One of: a document or file the estate shipped (W1); a record that belongs
to somebody (W2); an operation the product declares (W3); a handler in code a customer runs (W4); a boundary where an
integration crosses a permission (W5); an invariant with a number attached (W6). The object decides which phase can pay
at all, because a phase that cannot reach the object cannot produce a finding about it.

**Q2. What does the payer accept as proof?** A local reproduction (W4, W5), a two-account request pair (W2, W3), a
request that does not authenticate (W1), a fork test with numbers (W6). This question sets the floor on P7 and it kills
targets outright: a type whose proof needs two identities on an estate that has one is a type we cannot finish, which is
why METHOD-LAYER §2 works W4 then W3 then W2.

**Q3. Where is the crowd already?** The published spec, the storefront, the plugin repo, the programme's disclosed
reports. The phase the crowd has already covered is a floor, whatever its type default says. On a spec-first API the
documented 400 operations are the crowd's map and pay nothing; the money is the operation the spec forgot.

**Q4. The decider takes the largest share, and every other phase is a floor capped at its number.** The decider is the
phase where the object from Q1 and the proof from Q2 meet. The other phases keep the type's numbers as **caps**, not
targets: METHOD-LAYER §2 already says a floor is a cap, and this file holds lanes to it.

**The tie-breaks, in order.** (a) When two types fit, the type that owns the *scope's own wording* wins: a page listing
340 hosts and a bounty table is W1 even if it also ships an SDK. (b) When the proof step cannot be run on our box, the
type moves down the working order rather than the budget changing quietly. (c) When neither fits, the target gets one
sheet per shape, not one averaged sheet: `automattic` is a hosted multi-tenant product and a distributed plugin estate at
the same time, and averaging those two budgets produces a plan that is wrong on both halves.

**What the rule refuses to do.** It does not assign a type from the payout table, from what the programme advertises, or
from the class a lane happens to enjoy. Those are Q1's inputs at best. A target classified from its money is a target
classified from the last thing that paid on it.

---

## 2. The three shapes in the owner's own instruction, worked

The owner's instruction of 6 December names three shapes that must not share a split: a SAP Commerce estate, a WordPress
plugin pool, and an AI product. Each is below with its numbers and the evidence for them.

### 2a. A platform estate: `superdrug` (SAP Commerce, Intigriti, 28 assets in tiers 1, 4 and 5)

**The object (Q1):** a record behind the OCC API, and a document behind the storefront. **The proof (Q2):** a request
pair, or a request that does not authenticate. **The crowd (Q3):** the published OCC spec, which is 351 paths, of which
the storefront bundles reference 98, leaving **238 in-scope endpoints the web UI never calls** [I,
`Tawffik/superdrug-bounty` README, read 6 Dec 2026]. The crowd works the spec.

**The platform modifier, which is the new part.** When the in-scope surface is a **known commercial platform** (SAP
Commerce, Magento, Sitecore, WordPress core plus a plugin set), the vendor's own defaults, sample configuration and
advisory trail are not background reading, they are a phase, and it sits above P6. The reason is our own record: the
best finding on this target, F9, was `SAP Commerce Cloud sample OAuth2 client credentials, default credentials`, and the
advisory that killed it, CVE-2026-44761, named the mechanism exactly while four target-anchored queries came back empty
[I, `programmes/DUP-PLAN.md` §2 Step 0c]. On a platform estate the product's own shipped default is a candidate before
anything bespoke is.

| Phase | Budget | What the hours buy here |
|---|---|---|
| P4 Access and logic | **30%** | anonymous cart GUID against numeric code, order ownership across two accounts, the `client_credentials` mint from the storefront bundle |
| P2 Contract | **25%** | the 351-path spec against the 98 the storefront calls, plus the platform's own documented auth model |
| P6 Code and diff | 15% | the Spartacus storefront bundles, and the vendor's sample code and shipped defaults |
| P5 Server-side | 10% | Spring filter behaviour, the OCC parsers, the MVNO portal's price handling |
| P3 Duplicate | 8% | the vendor advisory trail first, then the programme's disclosures |
| P7 Proof | 5% | the request pair, read back |
| P1 Surface | 5% | wildcard hosts and the non-OCC surfaces: `www.superdrugmobile.com` answers unauthenticated and appears in no `api-docs` [I, same README] |
| P0 Gate | 2% | SD-EX clauses, verbatim |

Compare with the thin-API default in METHOD-LAYER W3: P4 40, P2 25, P5 12, P6 5, P1 5. The platform version moves 10
points out of P4 and 5 out of P5 into P6 and P1, because on a platform estate the code and the non-spec host are where
the crowd is not. That is the whole difference between "a spec-first API" and "a commerce platform", and it is the
difference the owner asked for.

### 2b. A pool: `wordpress-plugins` (Wordfence, 3,097 targets, 442-cell grid)

**The object:** a handler in code we can run. **The proof:** a local reproduction at a pinned version. **The crowd:** the
advisory feeds, Patchstack and Wordfence, which publish the fix before the finding is worth having.

The pool is not a package. The type default (W4: P6 55, P5 15, P4 10, P3 8, P2 4, P1 3, P7 3, P0 2) is right per unit and
wrong per day, because on a pool the **band choice is the decider's equal**: Patchstack pays $125 to $250 at 1K to 5K
installs and $300 to $600 at 10K to 50K [I, `_shared/MONEY-MAP.md` §3]. A pool split therefore spends its P1 hours on
band selection and its P3 hours on the advisory screen, and it treats a package whose stack cannot run here as a skip,
not a lead (METHOD-LAYER W4 fix 2).

| Phase | Budget | The pool's version |
|---|---|---|
| P6 Code and diff | **50%** | the auth surface, then the sinks, then the last two releases |
| P5 Server-side | 15% | proven locally only |
| P4 Access and logic | 10% | capability and nonce checks on state-changing handlers |
| P3 Duplicate | 10% | raised from 8: the advisory feed is the pool's whole duplicate surface |
| P2 Contract | 4% | changelog and cadence, to aim the diff |
| P1 Surface | 5% | raised from 3: band selection is a surface decision on a pool |
| P7 Proof | 4% | local reproduction, version pinned |
| P0 Gate | 2% | WF-EX clauses; WF-EX-10 and WF-EX-11 already killed one row |

### 2c. An AI product: `litellm` (HackerOne VDP), `mcp-use` (GHSA), `open-webui` (GHSA)

**The object:** a key or a tenant's document inside a proxy or a retrieval store, and a tool call that crosses a trust
boundary. **The proof:** a request pair across two keys or two teams, or a local reproduction. **The crowd:** the
OpenAI-compatible spec and the framework's own README, which is where every scanner starts.

No seventh type is created here, and the reason is stated rather than assumed: the six types already separate these
three products correctly, and they separate them into **different** types, which is the point. `litellm` is a proxy with
a documented OpenAI-compatible API and SDKs, so it is W3. `mcp-use` and `apify-mcp-server` ship as packages, so they are
W4. `open-webui` is software the customer runs, so it is W5. An AI product's split differs from a WordPress pool's
because the object differs, not because the word "AI" changes the arithmetic.

What does change, inside whichever type owns it, is one substitution and one addition:

- **P4 is raised on every AI product**, because the paying class is virtual-key and team scoping in a proxy, and tenant
  isolation in a retrieval store. On `litellm` the split is P4 35, P2 20, P6 15, P5 12, P3 8, P7 4, P1 3, P0 3, against
  W3's default P4 40, P2 25, P5 12, P6 5: five points move from P5 to P6 because the source is public and the read is
  cheap, and the proof step stays the request pair.
- **Prompt injection is not a phase.** It is a P5 technique with an impact condition attached: it is a finding when the
  injected text reaches a tool call that writes, spends or reads another tenant's data, and it is a conversation when it
  does not. A lane that files a prompt injection with no tool-call consequence is filing the F9 shape of this class, an
  exposure with nothing behind it.

**The honest caveat.** The AI-product numbers are the least evidenced in this file: `litellm` has 0 of 364 cells carrying
a verdict and `mcp-use` has one candidate, an SSE auth bypass, that is not filed [I, `programmes/_INDEX.md` §3]. The
split is a plan with a falsification test attached, not a measurement, and the test is METHOD-LAYER W3's own.

---

## 3. Every target we hold, assigned

One row per target in `_registry.md` and `programmes/_INDEX.md` §3. "Decided by" quotes the line the assignment rests on.
Where the scope was never read into the repo the row says **UNCONFIRMED** and names the one read that settles it, rather
than guessing a shape from a domain name.

| Target | What it is | Type | Decider | Split (P4/P2/P6/P5/P3/P7/P1/P0) | Decided by | Abandon number |
|---|---|---|---|---|---|---|
| `superdrug` | SAP Commerce estate, 28 assets, Intigriti | W3 + platform modifier | P4 | 30/25/15/10/8/5/5/2 | 351-path OCC spec, 98 referenced by the storefront [I, superdrug README] | METHOD-LAYER W3: declaration uniform across 20+ ops, park |
| `wordpress-plugins` | Plugin pool, 3,097 targets, Wordfence | W4, pool rule | P6 | 10/4/50/15/10/4/5/2 | 442-cell grid, 12 walked; WF-EX-10/11 exclude the class one row died on [I, `_INDEX.md` §3] | 3 packages in band with no candidate, change band |
| `gitlab` | Multi-tenant SaaS plus self-managed, H1 | W2 | P4 | 55/15/3/5/5/10/5/2 | "a real user logs in with roles, tenants" [I, METHOD-LAYER §1 Q2] | 6h P4, no object-level difference between two identities, park |
| `shopify` | Multi-tenant commerce SaaS, H1 | W2 | P4 | 55/15/3/5/5/10/5/2 | 34 asset rows, staff and shop object model [I, TARGET-SPINE] | as W2 |
| `mattermost` | Self-hosted server plus plugins, Bugcrowd | W5 | P4 | 40/7/25/12/8/4/2/2 | "five areas reviewed, five negative verdicts" at pinned versions [I, `playbooks/security.md` §6] | 4h, no reachable privilege boundary, park |
| `aiven` | Managed services, console and API, Bugcrowd | W3 | P4, with P5 raised | 35/20/8/18/8/5/3/3 | 521-operation spec, 27 with no `security` key [I, `_shared/spec-vs-behaviour-sweep-2026-12-06.md`] | as W3 |
| `cloudinary` | Media API, five in-scope hosts | W3 | P4 | 40/25/5/12/5/5/5/3 | five assets, documented API, fetch-URL SSRF excluded [I, TARGET-SPINE] | as W3 |
| `automattic` | WordPress.com, Jetpack, WooCommerce, H1 | W2 owns, W4 sub-lane | P4 | 45/15/12/5/5/10/5/3 | hosted product plus shipped plugins: two shapes, one owner [I, METHOD-LAYER §1 tie-break (c)] | as W2 |
| `okx` | Exchange SaaS plus `go-wallet-sdk`, H1/okg | W2 owns, W4 sub-lane | P4 | 45/12/15/5/5/10/5/3 | wallet SDK in scope as its own asset [I, TARGET-SPINE §8] | as W2; folder quarantined on programme terms |
| `capital` | Wildcard `*.backend-capital.com`, Intigriti | W1 | P6 | 15/2/40/10/5/5/20/3 | wildcard over a brand's estate [I, TARGET-SPINE §7] | W1: 4h P1, no non-public path, rotate |
| `temu` | Commerce marketplace, 6 assets | W2 | P4 | 55/15/3/5/5/10/5/2 | account objects, XSS excluded [I, TARGET-SPINE §10] | as W2 |
| `tiktok` | Multi-tenant SaaS, H1 | W2 | P4 | 55/15/3/5/5/10/5/2 | mass-ATO and cross-tenant IDOR named as the paying classes [I, TARGET-SPINE §5] | as W2 |
| `litellm` | LLM proxy, OSS plus hosted, H1 VDP | W3, AI substitution | P4 | 35/20/15/12/8/4/3/3 | OpenAI-compatible API and SDKs; 0 of 364 cells walked [I, `_INDEX.md` §3] | as W3 |
| `make-com` | SaaS automation platform, self-run | W2 | P4 | 45/18/10/7/5/10/3/2 | multi-tenant scenarios and connections, no published bands [I, `_INDEX.md` §3] | as W2 |
| `mcp-use` | Python MCP framework, GHSA | W4 | P6, with P4 raised | 20/6/45/12/8/4/3/2 | ships as a package; SSE auth bypass candidate [I, `_INDEX.md` §3] | as W4 |
| `apify-mcp-server` | npm package, GHSA | W4 | P6 | 10/4/55/15/8/3/3/2 | package, intake only [I, `_registry.md`] | as W4 |
| `mobile-mcp` | Package, GHSA | W4 | P6 | 10/4/55/15/8/3/3/2 | package, intake only [I, `_registry.md`] | as W4 |
| `open-webui` | Self-hosted app, GHSA | W5 | P4 | 40/7/25/12/8/4/2/2 | software the customer runs [I, `_registry.md`] | as W5 |
| `vercel` | OSS bounty over 20 assets, H1 | W4 | P6 | 12/6/50/15/8/5/2/2 | in-scope thing is the open-source project; proof is local [I, `_INDEX.md` §1b] | as W4 |
| `ssv` | Staking protocol, Immunefi | W6 | P5 | 15/20/7/40/8/2/5/3 | deployed contracts and a chain [I, TARGET-SPINE] | all contracts read once, no invariant, park |
| `ankr` | Smart-contract audit material, 135 files | W6 | P5 | 15/20/7/40/8/2/5/3 | contract material, open question whether an audit is a target [I, `_INDEX.md` §3] | as W6; the open decision is his |
| `volkis` | Small security consultancy | W1 | P6 | 15/2/40/10/5/5/20/3 | brand estate, small programme [I, TARGET-SPINE reserves] | W1 |
| `ably` | Realtime messaging API, email-only filing | W3 | P4 | 40/25/5/12/5/5/5/3 | documented API, machine clients [I, TARGET-SPINE reserves] | as W3 |
| `doctolib` | Health booking SaaS | W2 | P4 | 55/15/3/5/5/10/5/2 | patient and practitioner objects, multi-tenant [I, TARGET-SPINE dropped section] | as W2 |
| `rowi` | **UNCONFIRMED**: 15 recon sheets, no scope read | UNCONFIRMED | UNCONFIRMED | not assigned | nothing in the repo states its shape [I, `_registry.md`] | the one read: the programme page, then §1 |

**Reading the table.** Eleven rows are W2 or W2-owned, which is where the largest verified money on our map sits and
where the proof step is most expensive. Five are W4, which is where the volume is. Two are W6. One is unassigned
because nobody has read its scope. That distribution is itself a finding: our target list is weighted toward the type we
cannot currently finish, which is the second reason METHOD-LAYER's working order is W4, then W3, then W2.

---

## 4. What a lane writes at the top of the per-target sheet

Six lines, before the first hour, and they are the whole of this file applied to one target:

```
Shape:      <the object, in one phrase>
Type:       W<n> (+ modifier, if any)
Decider:    P<n>, because <the sentence from Q1/Q2/Q3>
Split:      P4 .. P0, with the two phases that moved and why
Abandon:    <the number from METHOD-LAYER's ledger, copied, not invented>
Reopen:     <what would reopen it>
```

A sheet without those six lines is a target nobody has classified, and a lane working it is choosing its own uniform
distribution by accident.

---

## 5. What is unsourced, and what would settle it

- **Every percentage in this file is [J].** The type defaults are METHOD-LAYER's judgement with falsification tests
  attached; the modifiers are mine, and the shifts they make (10 points from P4 to P6 on a platform estate, 5 from P5 to
  P6 on an AI proxy) are argued from single cases: F9 and CVE-2026-44761 for the platform, and nothing but the shape of
  the object for the AI proxy. The platform modifier has one case behind it and needs three.
- **The grid-order rule has no measurement.** It rests on the observation that five programmes have walked between 0%
  and 3.5% of their cells, which is a fact about coverage, not proof that phase order beats row order. The test: take one
  programme, walk its next ten cells in phase order, and record findings per ten hours against the row-order rate that
  produced the current numbers.
- **`rowi` is unassigned on purpose.** Fifteen recon sheets and no scope read is not a shape, and a shape guessed from a
  domain name is the error this file exists to prevent.
- **The pool's band numbers** come from `_shared/MONEY-MAP.md` §3, read 5 to 6 December 2026. They are a payer's
  published tiers and they change.
- **`mattermost`'s licence gate** is priced at zero hours here and is not: three Agents items sit behind an Enterprise
  Advanced licence, and whether that licence is worth buying is an open decision of the owner's [I, `_INDEX.md` §3].

---

## 6. Sources

| Claim | Source | Date read | Grade |
|---|---|---|---|
| Six types, per-type budgets, floors as caps, abandon ledger | `_shared/METHOD-LAYER.md` | 6 Dec 2026 | [I] |
| 351 OCC paths, 98 referenced by the storefront, 238 uncalled; MVNO portal unauthenticated; cart GUID | `Tawffik/superdrug-bounty` README | 6 Dec 2026 | [I] |
| F9 was sample OAuth2 default credentials; CVE-2026-44761 named the mechanism | `programmes/DUP-PLAN.md` §2 Step 0c | 6 Dec 2026 | [I] |
| Patchstack bands $125-$250 at 1K-5K, $300-$600 at 10K-50K | `_shared/MONEY-MAP.md` §3 | 6 Dec 2026 | [I] |
| 521 operations on Aiven, 27 with no `security` key | `_shared/spec-vs-behaviour-sweep-2026-12-06.md` | 6 Dec 2026 | [I] |
| Cell counts and walked percentages per programme | `programmes/_INDEX.md` §1c, §3 | 6 Dec 2026 | [I] |
| Target list, platforms, scope-read dates | `_registry.md` | 6 Dec 2026 | [I] |
| The ten-target spine is rejected by the owner | `_shared/TARGET-SPINE.md` header | 6 Dec 2026 | [I] |
