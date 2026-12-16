# The method layer, v2.0: phase distribution per target type

**Written 6 December 2026. Supersedes `hunt-method-layer-v1.2.md` (5 December 2026).**

v1.2 answered "what is the order of stages?" and answered it once, for every target: ten stages, walked in the same
order, on a WordPress plugin and on a multi-tenant SaaS alike. That is the part the owner rejected on 6 December, in his
own words: *"لكل تارجت: اعرف سكوبه وأنسب أنواع الثغرات للشغل عليه بالظبط، لأنها بتختلف من تارجت للتاني ومن سكوب للتاني ومن
حجم للتاني"* (voice note `66019366`, 6 Dec 2026 02:25 EET, transcribed in `_shared/OWNER-RULES.md` rule 00).

v2.0 keeps v1.2's rules that survived contact with our own record (programme gate first, duplicate screen before the
first hour, baseline then one mutation then read-back, `lead / no_oracle`, one drop line per closed branch). It replaces
the single pipeline with **six target types, each with its own phase budget, its own first day, its own evidence gates,
and its own abandon numbers.** The budget is the method. The stage list was never the hard part.

Grades used throughout, the three `WORKING-STANDARD.md` allows plus one for our own record:

- **[V]** verified: read in the source that owns the fact, date given.
- **[R]** one organisation's report: published, not independently checked.
- **[J]** judgement: mine, argued, and falsifiable by the evidence named beside it.
- **[I]** internal record: a file in this repo, path given.

---

## 0. What changed, and the evidence that forced it

| v1.2 | v2.0 | Why |
|---|---|---|
| One ten-stage pipeline for every target | Six target types, six phase budgets | A pipeline that cannot say "skip recon here" spends the first day on the wrong phase. On a thin spec-first API, host discovery is 5% of the work and the spec read is 25%. On a wildcard web estate it is the reverse. |
| Abandonment defined by coverage states | Abandonment defined by numbers per type, written before the first hour | The failure log's own row: *"A lane stopped with no successor … NO GUARD - nothing fails when a target is abandoned quietly"* [I, `_shared/FAILURE-LOG.md`]. A stop rule with no number is a mood. |
| Class order fixed (authz first, injection later) | Class order per type, with the sourced prior that justifies it | Authz is the paying class on multi-tenant products and near-worthless on a plugin that has no objects. One order cannot be right for both. |
| Per-target sheet, edited as evidence arrives | Same sheet, plus the type's gate checklist as a hard block | v1.2 already had the sheet. What it lacked was a gate that says "do not leave P1 until these three rows exist". |

**The claim v2.0 rests on, stated so it can be wrong.** The money in a target is concentrated in the phases that match
its shape, and hours spent on the phases that do not match it convert at close to zero. Two pieces of evidence, one
external and one ours:

- Externally: HackerOne's 9th Hacker-Powered Security Report (data 1 Jul 2024 to 30 Jun 2025) reports $81M in bounty
  payouts, an average bounty of $1,090, and 84.9K valid reports [R,
  https://raw.githubusercontent.com/jacobdjwilson/awesome-annual-security-reports/main/Annual%20Security%20Reports/2025/HackerOne-Hacker-Powered-Security-Report-2025.pdf,
  read 6 Dec 2026]. An average of about $1,090 per valid report against a median programme ceiling near $6,500 means the
  distribution is a long tail: most valid reports pay little, and a small number of clean, high-impact ones pay most of
  it. Spending the budget on the phase that produces the tail class is the whole game.
- Internally: the spec-vs-behaviour sweep read ten in-scope API targets' specifications (413 operations on Superdrug,
  521 on Aiven) and produced no finding, but settled a question the estate had been guessing at [I,
  `_shared/spec-vs-behaviour-sweep-2026-12-06.md`]. On a spec-first target that sweep is the right first hour. On a
  WordPress plugin it is meaningless, because there is no spec.

**What v2.0 refuses to be.** Not a seventh methodology document. It is the same six-move thinking model
(`_shared/THINKING-MODEL.md`) with a per-type budget bolted to it, and it deletes the stage list that duplicated the
thinking model's own vocabulary.

---

## 1. Classifying a target in twenty minutes

Do not ask "what does this programme pay". Ask "what shape is this surface". Six questions, each answerable from the
programme page and one `curl`, with the answer written down and dated.

| # | Question | Answer that sends you to |
|---|---|---|
| 1 | Is the scope a wildcard over a brand's web estate, or a named list of assets? | wildcard → W1 or W2; named list → W3 or W5 |
| 2 | Does a real user log in to a product with roles, tenants or organisations? | yes → W2 |
| 3 | Is the primary in-scope surface a documented API with machine clients (spec, SDK, partner docs)? | yes → W3 |
| 4 | Is the in-scope code shipped to customers as a download, a package, a plugin or an app? | yes → W4 |
| 5 | Is the in-scope thing software a customer installs and runs themselves? | yes → W5 |
| 6 | Is the in-scope thing a deployed contract, a chain, a bridge or a protocol? | yes → W6 |

Most real programmes are a mix. Classify by **where the scope's own wording puts the money**: if the page lists 340
hosts and a bounty table, it is W1/W2 even if it also ships an SDK. If the page lists one API and a rate-limit policy,
it is W3 even if the brand has a marketing site. Write the type at the top of the per-target sheet, with the sentence
from the scope page that decided it.

**Mixed-target rule.** One type owns the phase budget. A second type can be run inside it as a bounded sub-lane with its
own budget, never as a parallel rewrite of the whole plan. If a target is genuinely two types at once, it is two sheets.

---

## 2. The six types

Each table is the budget for the first twenty hours of real work on that target. Percentages are of effort, not
wall-clock, and they are the numbers a lane defends when asked why it spent Tuesday where it did. The phase names are
the only phase vocabulary in this document; v1.2's A–J letters are retired.

**One phase decides the money in each type, and it gets the hours.** Every table names it, gives it the largest share,
and says in one sentence why that phase and not another. Every other phase is either a feeder or a floor. **A floor is a
cap, not a target:** a lane that spends more than the floor on a non-decider phase has spent it on comfort, and the
budget has been broken even if the day felt productive.

**Every percentage here is judgement [J], not measurement, and every table carries its own falsification test.** The
test has one shape: run the first N targets of that type, record hours and actionable findings per phase, and compare
the decider's rate against the best floor phase. If the decider does not beat it by the margin the table states, the
points move and the table is rewritten with the measurement. Until a table has been through its test, a reader should
treat its percentages as a plan, and a lane should record the two numbers the test needs (`p6_rate`, `p4_candidates`,
and so on, as each table names them) in the per-target sheet as it goes. That is the only way the next version of this
file stops being judgement.

**Working order, given what the estate can do today.** W4, then W3, then W2. Not because W2 pays least, it pays most,
but because W2's proof step needs two identities in one repeatable browser session, and the estate has one identity and a
session that has to be minted by hand. The software is not the gap, and an earlier version of this paragraph said it was:
Playwright and mitmproxy run together in `tools/video-harness`, which drives Chrome with a mitmproxy capture beside it and
fails the run if the recording does not verify [I, `tools/video-harness/README.md`, read 6 Dec 2026]. A signed-in session is
repeatable there too: `storage_state` loads a saved Playwright session, `storage_state_out` writes it back, and
`require_signed_in` stops the run instead of recording a login page [I, same README, "Signed-in sessions"]. That shape has
run against a real target, signed in as a GitLab Guest of one group [I, `tools/video-harness/steps/gitlab-maven.json`].
What is missing is the second identity: one storage state per account, and a login that needs a person, a code or a
captcha still needs a recorded login run first [I, same README]. So the first targets worked under this file are the two
types whose proof does not depend on a login, and W2 opens when two storage states exist for one target.

**P0 Gate** programme rules, class exclusions, eligibility, residency, payout rail, safe harbour.
**P1 Surface** hosts, endpoints, apps, versions, whatever the surface is made of.
**P2 Contract** the written promise: spec, docs, changelog, advisory, source, invariants.
**P3 Duplicate** the human five-source screen in `programmes/DUP-PLAN.md`, before the first hour of testing. The lexical
guard is a backstop, not the screen (fix 3: `_shared/CAPABILITIES.md` §1 calls it "a lexical duplicate guard" and
`_shared/BUILD.md` §1 records that it warns rather than fails).
**P4 Access and logic** who may do what to whose object, and what the state machine allows.
**P5 Server-side** injection, SSRF, desync, file handling, template, deserialisation.
**P6 Code and diff** reading source, bundles, patches, release deltas.
**P7 Proof** replay, impact, recording, report.

### W1: Public web estate, unauthenticated, wide

Signature: a wildcard scope over a brand, dozens to thousands of hosts, most of them marketing, docs, status, careers,
support, regional sites, no login on the majority.

**The decider: P6, code and archive.** On this type the money is in what the estate shipped and forgot: a key removed
from today's bundle and never revoked, an endpoint that exists in an archived bundle and still answers, a source map
that publishes the pre-minification source. Host discovery is the feeder, not the decider: a host list with no code read
is an inventory, and an inventory pays nothing.

| Phase | Budget | What the hours buy |
|---|---|---|
| P6 Code and diff | **40%** | every bundle and `.map` on the top hosts, plus the archived version of each, diffed against live |
| P1 Surface | 20% | CT, passive DNS, host triage, forgotten hosts and takeover candidates: the feeder for P6 |
| P4 Access and logic | 15% | admin panels, preview and staging hosts, unauthenticated exports, ids in URLs |
| P5 Server-side | 10% | proxies, image resizers, PDF generators, webhooks, SSRF sinks, edge desync |
| P3 Duplicate | 5% | the screen on the three candidates that survived |
| P7 Proof | 5% | replay from a clean session, impact in the programme's words |
| P0 Gate | 3% | the class-exclusion sentences, copied verbatim |
| P2 Contract | 2% | the estate's own published claims, read only to know what it promises |

**Floor rule.** P0, P2, P3 and P7 are floors: they are capped at those numbers and are not where an extra hour goes. A
lane that spends a second day on host discovery has broken the budget, not extended it.

**Falsification.** First five W1 targets. If P6 findings per ten hours are not at least double P1's, the twenty points
move from P6 to P1 and the table is rewritten with the measurement. Recorded in the per-target sheet as
`p6_rate`, `p1_rate`.

**Skipped on purpose:** tenant isolation (no tenants), deep state-machine logic (no state), account-takeover chains that
need a real user population. Do not build an account matrix on a marketing site.

**First day, hour by hour.**
1. P0: copy exclusions, read the wildcard sentence, check the payout rail. Twenty minutes.
2. P6: every bundle on the ten highest-value hosts, every `.map` beside them, and the archived version of each since
   2019. Three hours, and it comes before the host list is finished, because it changes which hosts matter.
3. P1: CT and passive DNS into one host list; triage by title, server header, non-standard ports. Two hours.
4. P1: the forgotten-host pass: no inbound links, certificate expiring inside 30 days, CNAME to a service the brand no
   longer uses. One hour.
5. P3 on the candidates P6 produced. One hour.
6. P4 and P5 on the best candidate, chosen from the list, not from a class list.

**Evidence gates before leaving P1.** A host inventory with a date and a "why this host" column; every host whose CNAME
target is a third-party service, with the service named; the archived bundle URLs, one row each.

**Abandon numbers.** Four hours of P1 with no host that answers a non-public path, and no host that appeared since the
dated CT snapshot taken at the start of the target: rotate. Twelve hours with no candidate that has a control case:
rotate and write the drop line. A programme level kill at P0 is immediate and does not need the twelve hours.

*Fix 4, from `_shared/BUILD.md` §1: the fetch link is manual and nothing runs on a schedule, so a "new host in the last
30 days" test cannot be evaluated. The snapshot is taken by hand on day one and dated in the sheet; the trigger is then
"nothing new since the snapshot", which is a fact a lane can read.*

**Class focus, with the prior.** Disclosure through shipped and archived code first, then subdomain takeover, then auth
bypass on forgotten admin surfaces, then SSRF on any server-side fetcher. This type's objects are documents and files,
not records, so the classes that pay are the ones that turn a document into a door [J].

### W2: Authenticated product, multi-tenant

Signature: a login, roles, organisations or workspaces, and objects that belong to somebody. This is where the largest
verified money on our map sits: GitLab at $1,000 to $1,370 average bounty and $682,582 paid in 90 days, Shopify at
$1,320,687 in 90 days [I, `_shared/TARGET-SPINE.md`, read 5 to 6 Dec 2026].

**The decider: P4, access and logic.** Every paid outcome on this type is one sentence: a principal reached an object or
a function that was not theirs. Nothing else on the target pays at the same rate, and no amount of surface mapping
substitutes for it. P2 exists to build the role matrix that P4 breaks.

**Fix 1, corrected 6 Dec 2026: the browser is not the blocker, the second identity is.** Playwright and mitmproxy run in
`tools/video-harness`, and a signed-in session survives between runs through `storage_state` [I,
`tools/video-harness/README.md`]. What this type's proof step needs and does not have is two of them loaded in one run, so
one object can be read by one identity and changed by the other inside one verified recording. Until that pair exists, a
cross-tenant read is proved by a written manual replay and labelled as one. The work is still worth doing, because the
candidate and its evidence are the expensive part. See the working order in §2.

| Phase | Budget | What the hours buy |
|---|---|---|
| P4 Access and logic | **55%** | two identities, two tenants, every object type, every representation, every state transition |
| P2 Contract | 15% | the documented permission model and the role matrix, before testing it |
| P7 Proof | 10% | two-account replay, read-back, impact in the programme's words |
| P3 Duplicate | 5% | per class, on disclosed lists and the public tracker |
| P5 Server-side | 5% | where the product takes a URL, a file, a template or a query |
| P1 Surface | 5% | enough hosts to find the API and the app, then stop |
| P6 Code and diff | 3% | only where source is in scope |
| P0 Gate | 2% | exclusions, especially intended-behaviour clauses and role carve-outs |

**Floor rule.** P1 and P6 are floors on this type. Host enumeration past the first ten assets and source reading past
the in-scope repository are both ways of avoiding P4.

**Falsification.** First five W2 targets. If P4 produces no candidate with a control case inside its budget, while P2
keeps producing documented-vs-actual gaps, the fifteen points move from P2 to P4 or the target is parked, not the
budget changed quietly. Recorded as `p4_candidates`, `p2_gaps`.

**Skipped on purpose:** host enumeration past the first ten assets, marketing-surface content discovery, scanner sweeps.
The product's permission model is the map.

**First day.**
1. Two tenants (or two organisations) and the lowest role that can still create an object. One hour, not optional:
   without it every later test is a guess.
2. P2: the role matrix from the docs, then corrected against the UI. Two hours. The gap between documented and actual is
   itself a candidate list.
3. Object types from the API calls the UI makes. One hour.
4. P4: for each object type, the two-door test: same object id, two sessions, and the second representation of the same
   object (JSON vs PDF vs CSV vs export). Four hours, and this is the part that repeats until it is done.
5. P3 before the first request that touches another tenant's data.
6. P4: the state machine, if there is one: invitations, transfers, refunds, approvals, sharing.

**Evidence gates.** Two identities with a documented role each; one object owned by each; the role matrix written and
dated; the list of representations per object type.

**Abandon numbers.** Six hours of P4 with no object-level difference between two identities and no documented-vs-actual
permission gap: park. Two days without a candidate carrying a control case: park and write the line. A programme whose
exclusions kill authz at the accepted privilege level: kill at P0 (the Wordfence lesson: its out-of-scope list bars
missing authorization and IDOR by name [I, `_shared/MONEY-MAP.md` §4.2]).

**Class focus.** Object-level authorization, then tenant isolation, then sibling representations, then export and
aggregate routes, then business logic. The external prior agrees: valid IDOR reports rose 29% in a year and 116% over
five, while XSS flatlined [R, https://www.hackerone.com/blog/ai-security-trends-2025, read 6 Dec 2026].

### W3: Spec-first API, thin surface

Signature: few hosts, a published specification, machine clients, partner docs, an SDK. Our two worked examples are
Superdrug (413 operations, uniform OAuth2 declaration, three operations serving without a token) and Aiven (521
operations, 27 with no `security` key) [I, `_shared/spec-vs-behaviour-sweep-2026-12-06.md`].

**The decider: P4, declared against enforced, on the operation the spec forgot.** The spec is the crowd's map, so the
documented 400 operations are the least valuable thing on the target. What pays is the operation whose declaration and
behaviour disagree, and the operation that exists in the clients and not in the spec. P2 is the instrument that finds
them; P4 is where they are proven.

| Phase | Budget | What the hours buy |
|---|---|---|
| P4 Access and logic | **40%** | declared-vs-enforced per operation, ownership on every id, scope creep in tokens |
| P2 Contract | 25% | operation inventory, auth declaration table, version history, operations with no spec entry |
| P5 Server-side | 12% | parsers, filters, bulk endpoints, webhooks, file upload |
| P3 Duplicate | 5% | per operation class |
| P7 Proof | 5% | the request pair, read-back, impact |
| P1 Surface | 5% | confirm the hosts the spec names, then stop |
| P6 Code and diff | 5% | SDKs and client libraries, which carry the calls the spec omits |
| P0 Gate | 3% | exclusions, and whether the spec itself is in scope |

**Floor rule.** P1 is a floor: on this type, host work is confirming the spec's own hostnames. P6 is a floor unless the
SDK is the only place an operation appears.

**Falsification.** First five W3 targets. If the declaration table shows uniform enforcement across 20 or more
operations, P2 is doing its job and P4 has nothing to break, which is a park, not a budget change. If instead the
undocumented-operation pass (P2/P6) yields more candidates per hour than the declaration test (P4), the 25 points move
toward P2 and the table is rewritten. Recorded as `declared_vs_enforced_hits`, `undocumented_hits`.

**Skipped on purpose:** content discovery, host brute force, UI testing, anything that assumes a browser.

**First day.**
1. P2: pull the spec and every older version you can find; build the operation inventory. Two hours.
2. P2: the auth declaration table: operation, declared scheme, scope, and the one request that tests it. Two hours.
3. P4: run the declaration test across the table, cheapest first. Three hours. On ten targets this produced a negative
   result, and a negative here is a finished piece of work [I, `_shared/spec-vs-behaviour-sweep-2026-12-06.md`].
4. P2/P6: the undocumented-operation pass: endpoints the clients call that the spec does not describe. Two hours.
5. P3 on whatever the table flags.

**Evidence gates.** Operation inventory with a count; auth declaration table with a row per operation and its test
result; a written list of operations with no spec entry.

**Abandon numbers.** Spec enumerated and the declaration table uniform across 20 or more operations: park. 25% of the
budget spent on P2 with no operation that differs from its neighbours: park. A paid account needed to reach any object:
that is a P0 cost decision, not a P4 problem.

**Class focus.** Declared-vs-enforced authorization, then object ownership on every id in a path or body, then bulk and
export operations, then injection in filters and parsers.

### W4: Distributed code (plugins, packages, SDKs, mobile apps)

Signature: the in-scope thing is a zip, a package, an app bundle. Patchstack and Wordfence pay here, and the money is
small per unit: Patchstack's all-time figures are 16,158 reports and $457,285 paid, about $28 a report, with tiers rising
to $1,300 to $2,600 on the npm surface by weekly downloads [I, `_shared/MONEY-MAP.md` §0, §3].

**The decider: P6, the read.** There is no other phase. The bug is in code you can open, on a machine you own, and every
hour spent anywhere else is preparation for the read. P3 protects the read from being wasted; P7 is five percent because
the oracle is local.

**Fix 2, from `hunt-method-layer-v1.2.md` §2.F and the failure log: the oracle is not reliably local.** The first step
on any W4 package is an oracle check on its stack (can PHP, MySQL, Docker or the runtime it needs run on this machine?).
If the stack cannot run here, the package is skipped rather than read, because a package read without a way to reproduce
produces a parked lead and consumes the budget the next package needed.

| Phase | Budget | What the hours buy |
|---|---|---|
| P6 Code and diff | **55%** | the auth surface, the sinks, and the last two releases' delta |
| P5 Server-side | 15% | the sink classes proven locally: upload, path, SQL, include, deserialise, template |
| P4 Access and logic | 10% | capability and nonce checks on state-changing handlers |
| P3 Duplicate | 8% | CVE, advisory, changelog, our own drop lines |
| P2 Contract | 4% | changelog and release cadence, read to aim the diff |
| P1 Surface | 3% | version, install band, dependency set |
| P7 Proof | 3% | local reproduction, version pinned |
| P0 Gate | 2% | the payer's class exclusions |

**Floor rule.** P1 is a floor: the version and the install band, nothing more. There is no host recon on this type and
there is no browser.

**Falsification.** First ten packages. If packages where the release delta was read first produce findings at a lower
rate per hour than packages read whole, the 55 points split between whole-read and delta-read, with the split set by the
measurement. Recorded as `delta_first_rate`, `whole_read_rate`. **And a low yield with an oracle failure is an
environment number, not a method number** (fix 2): the two are recorded in separate columns, so the first ten packages
cannot read as the read phase failing when it was the box.

**Skipped on purpose:** host recon, browser testing, anything live against a customer install.

**First day.**
1. P1: pick by install band, not by fame. 1K to 5K pays $125 to $250 a finding on Patchstack; 10K to 50K pays $300 to
   $600 [I, `_shared/MONEY-MAP.md` §3]. One hour.
2. P3: advisory, CVE, changelog, our own drop lines. One hour. F9 died in twelve minutes of reading an advisory and a
   spec, and that was the cheapest hour of the week [I, `_shared/RESEARCH-SKILL.md` §4.3].
3. P6: the auth surface first (capability checks, nonces, `current_user_can` equivalents), then the sinks. Four hours.
4. P6: the release delta, last two versions. Two hours. A fix is a map of where the class lives.
5. Sibling search: the same code in a sibling plugin, a vendored copy, a premium edition. One hour.
6. P7: stand it up locally and reproduce, or label `lead / no_oracle` and park it.

**Evidence gates.** Version and install band recorded; advisory and CVE screen written with dates; a file:line for every
claim; an oracle or an explicit `no_oracle` label.

**Abandon numbers.** Three packages in the chosen band with no candidate: change band, not target. A class the payer
excludes by name: kill at P0 and do not read the code. A candidate with no oracle after two hours of trying to build
one: park with the requirement named.

**Class focus.** Privilege escalation, auth bypass, arbitrary file upload or delete, SQLi, then object injection and
deserialisation. On npm: install-time code, credential handling, supply-chain surface.

### W5: Self-hosted server product

Signature: open source or licensed software the customer runs. Mattermost is the worked case: five areas reviewed, five
negative verdicts, one informational, and the review was pinned to one release [I, `playbooks/security.md` §6].

**The decider: P4, the permission boundary where a plugin or integration crosses it.** The product's own roles are
usually correct, because they have been reviewed by everyone. The boundary between the core and an integration is not,
and it is where the paid findings on this type live. P6 is the second-largest budget because reading the integration
code is how the boundary is found.

| Phase | Budget | What the hours buy |
|---|---|---|
| P4 Access and logic | **40%** | team, role and channel boundaries; plugin isolation; API against UI parity |
| P6 Code and diff | 25% | the integration's code, and the last release's delta |
| P5 Server-side | 12% | import and export, webhooks, file handling |
| P3 Duplicate | 8% | advisories and the project's own tracker |
| P2 Contract | 7% | admin docs, permission model, plugin API |
| P7 Proof | 4% | two-account replay on your own instance |
| P1 Surface | 2% | the running instance you own |
| P0 Gate | 2% | licence tier: does the paying surface need a licence we do not hold |

**Floor rule.** P1 is a floor: you already own the instance, so there is nothing to discover.

**Falsification.** First three W5 targets. If the licence gate kills the paying surface on two of the three, the type is
mis-priced on our map and the 40 points belong to P6 on licence-free products instead. Recorded as `licence_kills`,
`boundary_candidates`.

**Skipped on purpose:** the vendor's hosted SaaS (different type, different scope), and any surface behind a licence tier
the payer does not accept as reachable.

**First day.** Stand the product up; map the permission model from docs then from the API; find the boundary where a
plugin or integration crosses a permission; diff the last release.

**Evidence gates.** A running instance with a recorded version; a permission matrix from docs and from observed
behaviour; the plugin or integration boundary named.

**Abandon numbers.** No reachable boundary between a low-privilege user and a protected object in four hours: park. The
paying surface behind a licence we cannot obtain: park with the licence named.

**Class focus.** Cross-team reads through plugin APIs, private-channel content reached by id, permission gaps between the
UI and the API.

### W6: Web3

Signature: deployed contracts, a chain, a bridge, a protocol, and an off-chain keeper or frontend.

**The decider: P5, the economic and logic invariant.** The money on this type is one broken invariant with a number
attached. Access control on privileged functions is the second-largest budget because it is the other way to the same
outcome, and audits usually cover it. P2 is where the invariant is written down before anything is tested.

| Phase | Budget | What the hours buy |
|---|---|---|
| P5 Economic and logic | **40%** | rounding, share inflation, oracle assumptions, liquidation edges, reentrancy |
| P2 Contract | 20% | the protocol's invariants: what accounting must hold, what a share is worth, who may mint |
| P4 Access and logic | 15% | privileged functions, role assignment, upgrade and initialisation paths |
| P3 Duplicate | 8% | audits, advisories, the project's own disclosures |
| P6 Code and diff | 7% | verified source against the audited commit |
| P1 Surface | 5% | addresses, chains, proxies, deployer, admin keys |
| P0 Gate | 3% | which addresses and chains are in scope, and what is excluded |
| P7 Proof | 2% | fork-test reproduction with numbers |

**Floor rule.** P1 is a floor: the addresses come from the scope, not from discovery.

**Falsification.** First two W6 targets. If P5 produces no invariant candidate while P4 produces privileged-function
candidates, the 40 points move to P4 and the table is rewritten. Recorded as `invariant_candidates`,
`privileged_candidates`.

**Skipped on purpose:** host recon on the frontend unless the frontend is in scope as its own asset.

**Abandon numbers.** Every in-scope contract read once with no invariant violation candidate: park. An issue the
project's own audit already names: kill and write the line.

**Class focus.** Accounting invariants, access control on privileged functions, upgrade and initialisation paths, oracle
and price assumptions. Money context: Immunefi paid close to $11M in 2025 for critical crypto vulnerabilities [R, talk
abstract at https://darkmode.securityalliance.org/darkmode-2026/talk/P8GGKC/, read 6 Dec 2026].


---

## 3. The invariants that do not vary by type

Eight rules survive every type, because each one has cost us something measurable.

1. **P0 before anything.** The only live candidate this project had was killed on one buyer's class-exclusion sentence
   after the review was finished [I, `hunt-method-layer-v1.2.md` §2.A]. The exclusion list, not the payout table, is
   the real scope document.
2. **P3 before the first hour of testing.** The screen is the human five-source check in `programmes/DUP-PLAN.md`; the
   lexical guard is a backstop that catches an exact repeat, not a screen that can rule a class in (fix 3, from
   `_shared/CAPABILITIES.md` §1 and `_shared/BUILD.md` §1). A duplicate check is ten minutes; a duplicate finding is a
   week, and it is the one error that costs him credibility he does not have spare.
3. **Baseline, one mutation, read-back.** Write what should happen if the system is correct, then change one thing. A
   bare 200 is not evidence; a canary or a read-back is [I, `evidence-bench` README].
4. **No oracle means `lead`, never `confirmed`.** Most of our sandboxes cannot run PHP, MySQL or Docker; the label is
   the honest option [I, `hunt-method-layer-v1.2.md` §2.F].
5. **Every closed branch gets one drop line** (what, why, what settled it, what would reopen it) [I,
   `_shared/RESEARCH-SKILL.md` §4.1]. The line goes in one of three places, and nowhere else (fix 5, restoring what
   v1.2 §4.2 named): the programme's `STATE.md` dropped table for a candidate dropped inside a programme;
   `KNOWN-CLASS.md` beside the finding it kills for a class dropped for good; `_shared/FAILURE-LOG.md` when the drop
   exposes a gap in our method rather than in the target.
6. **Yield is a ratio.** Actionable findings per ten hours, per type. Raw counts invert: Project Zero measured Big Sleep
   at 95 vulnerability types against Fuzzilli's 178, but 45 versus 37 once only actionable results were counted [R,
   https://projectzero.google/2026/10/fuzzing-v-AI.html].
7. **The absence of a `nopriv` registration is not proof that authenticated low-privilege access is safe.** On WordPress,
   `wp_ajax_nopriv_{$action}` fires for logged-out requests and `wp_ajax_{$action}` fires for logged-in ones [V,
   https://developer.wordpress.org/reference/hooks/wp_ajax_nopriv_action/ and
   https://developer.wordpress.org/reference/hooks/wp_ajax_action/, read 6 Dec 2026]. A handler registered under
   `wp_ajax_` alone proves one thing: an anonymous request does not reach it. It says nothing about a Subscriber or a
   Contributor, because the hook fires for every logged-in user and the capability check inside the handler is a separate
   question. Walk through the other door as the lowest role the product has.
8. **A raw SQL string is not proof of exploitability.** A string-built query in source is a sink, not a finding. Four
   things stand between it and a report, and each must be shown: the value is attacker-controlled, no escaping layer sits
   between input and sink, the route is reachable at the privilege we hold, and the database grants allow the read or write
   we claim. On WordPress the escaping layer is real: `wp_magic_quotes()` slashes the four superglobals on every request,
   so a string-quoted interpolation cannot be closed unless something unslashes it, while unquoted contexts and JSON bodies
   are not slashed [I, `playbooks/security.md` §3b]. A row missing any of the four is a `lead`, and labelled one.

---

## 4. The abandon ledger

One table per target, filled before the first hour, so that stopping is a decision and not a drift. Columns: phase,
number that triggers a stop, what the stop means (rotate, park, kill), what would reopen it.

| Type | Stop trigger | Meaning | Reopen if |
|---|---|---|---|
| W1 | 4h P1, no non-public path, no host new in 30 days | rotate | a new host appears in CT, or the scope page adds assets |
| W1 | 12h, no candidate with a control case | rotate | a new bundle version ships, or an archived bundle yields a live key |
| W2 | 6h P4, no object-level difference between two identities | park | the product ships a new object type or sharing feature |
| W2 | 48h, no candidate with a control case | park | a new release, or a new role/permission in the docs |
| W3 | spec enumerated, declaration uniform across 20+ ops | park | a new API version, or an operation with no spec entry appears |
| W4 | 3 packages in band, no candidate | change band | the payer changes tiers, or a new package ships |
| W4 | class excluded by the payer by name | kill | the payer's rules change |
| W5 | 4h, no reachable privilege boundary | park | a new plugin or integration ships |
| W5 | paying surface behind an unobtainable licence | park | the payer accepts a licence-free path |
| W6 | all in-scope contracts read once, no invariant candidate | park | a new deployment, upgrade, or a changed oracle |

The ledger is not decoration. The failure log's worst row is the lane that stopped with no successor: *"work ended
because the lane ended, not because the target was done"* [I, `_shared/FAILURE-LOG.md`]. A stop with a number and a
reopen condition is the only thing that prevents it.

---

## 5. The money layer, per type

Where the money is, what to focus on, and what one finding is actually worth. Every figure below carries the date it was
read; the full ranking and its arithmetic are in `_shared/MONEY-MAP.md` (built 6 Dec 2026) and are not restated here.

| Type | Track | What one finding is worth | Where the competition is thin | Focus |
|---|---|---|---|---|
| W1 | T2 platform bounties, mid-size brands | $200–$2,000 typically; takeover and SSRF classes pay at the top of that | forgotten hosts, archived bundles, takeover on CNAMEs nobody watches | disclosure through shipped code, takeover, SSRF |
| W2 | T2 large SaaS | $1,000–$1,370 average on GitLab, $500–$900 on Shopify, criticals far higher | fresh assets added in the last 90 days with 0 resolved reports (Shopify's Sidekick, shop.com, Shop Minis, help.shop.app, added 10 Nov 2026) [I, `_shared/MONEY-MAP.md` §3] | object-level authz, sibling representations, export endpoints |
| W3 | T2/T3, partner and platform APIs | $500–$3,750 (Cloudinary's 3-month average is $3,750, on a stale page) | operations with no spec entry, deprecated versions still live | declared-vs-enforced, object ownership, bulk endpoints |
| W4 | T1 Patchstack, Wordfence | $125–$600 on WordPress bands; $1,300–$2,600 on npm bands | zero-CVE plugins in the 1K–50K install band; the npm surface is five days old | privilege escalation, auth bypass, upload, SQLi |
| W5 | T2 self-hosted programmes | $329 average on Mattermost; more on larger projects | plugin and integration boundaries | cross-team reads, private content by id |
| W6 | T4 Immunefi | high five to seven figures for criticals; the distribution is brutally skewed | contracts deployed recently with no audit | accounting invariants, upgrade paths |

**The one-hour question, answered for this week.** The best single hour on the map is not a hunt: it is filing the
GitLab `maven-virtual-registry` report that is already drafted, duplicate-checked and held on one design question
[I, `_shared/MONEY-MAP.md` §0]. The best *lane* is Patchstack npm, because it is the only place our finding rate is
measured rather than hoped for, and the surface is five days old [I, same file, §3]. v2.0 does not change that ranking;
it changes what a lane does with the hours after the filing.

**What "make money from it" means per type, in one line each.**
- W1: one takeover or one live key in an archived bundle pays more than a month of host enumeration.
- W2: one cross-tenant read with a read-back is the whole quarter; two-account discipline is the only route to it.
- W3: the money is in the operation the spec forgot, not in the 400 it documents.
- W4: the money is volume at small unit price, so the band choice matters more than the bug class.
- W5: the money is at the plugin boundary, where the permission model is thinnest.
- W6: the money is one invariant, and it is worth more than every other row combined, at a much lower hit rate.

---

## 6. What I cut from v1.2, and why

| Cut | Why |
|---|---|
| The ten-stage A–J order as a universal pipeline | It is the thing the owner rejected. Kept as phase names inside each type's budget. |
| The "seam table" mapping stages to harness artefacts | It described plumbing that has since been built or abandoned; it taught a lane nothing about where to spend an hour. |
| "Readability is a gate" as a universal rule | It is a gate for W4 and a non-issue for W1/W2/W3, where the invoice BFLA case was found by comparing routes, not by reading code. |
| The six-item "intended, never built" table | It is history, not method. It lives in `_shared/DESIGN.md`. |
| Clocks as abandonment (5 min/host, 20/endpoint, 45/parameter, 6h first pass) | Recorded, never measured, and they contradict the owner's depth rule. Replaced by the per-type abandon ledger, which is a coverage condition plus a number. |
| The single "pick" (documented-boundary depth) as the differentiator | Kept as one class focus inside W2 and W3 rather than as a team-wide bet, because it only applies where there is a documented boundary to test. |

---

## 7. What is unsourced, and what would settle it

- **The percentage budgets.** They are [J]. They come from our own hour counts on Superdrug (spec read paid off, host
  work did not) and Mattermost (source read paid off, host work was irrelevant), and from the phase costs recorded in
  v1.2. Each table now carries its own falsification test and the two numbers that feed it, so the first targets worked
  under this file turn the percentages into measurements rather than arguments. None of them has been measured yet, and
the tables should be read as a plan until one has.
- **The W1 abandon number (four hours).** Judgement. No measurement behind it. The first three W1 targets should record
  hours-to-first-candidate so it can be replaced with a number we own.
- **The per-type payout bands.** Read from programme pages on 5–6 December 2026 and recorded in `_shared/MONEY-MAP.md`.
  They go stale; the date is the guard.
- **The class priors.** IDOR +29% and IAC +18% are HackerOne's own figures for its own platform [R]. They are a prior
  about where the crowd is finding bugs, not a guarantee about our targets.
- **Web3 hit rate.** We have one recon row (SSV) and no record of payment. The W6 budget is the least evidenced table in
  this document and should be treated as a hypothesis until one contract set is worked end to end.

---

## 8. Sources

| Claim | Source | Date read | Grade |
|---|---|---|---|
| $81M payouts, $1,090 average bounty, 84.9K valid reports | HackerOne 9th Hacker-Powered Security Report (data Jul 2024–Jun 2025), PDF via awesome-annual-security-reports | 6 Dec 2026 | [R] |
| IDOR valid reports +29% YoY, +116% over five years; IAC +18%; XSS flat | https://www.hackerone.com/blog/ai-security-trends-2025 | 6 Dec 2026 | [R] |
| Immunefi paid close to $11M in 2025 | https://darkmode.securityalliance.org/darkmode-2026/talk/P8GGKC/ | 6 Dec 2026 | [R] |
| Actionable-count inversion (45 vs 37) | https://projectzero.google/2026/10/fuzzing-v-AI.html | 6 Dec 2026 | [R] |
| Ten-target spec-vs-behaviour negative result | `_shared/spec-vs-behaviour-sweep-2026-12-06.md` | 6 Dec 2026 | [I] |
| Programme payout bands and competition | `_shared/MONEY-MAP.md`, `_shared/TARGET-SPINE.md` | 5–6 Dec 2026 | [I] |
| Wordfence class exclusions | `_shared/MONEY-MAP.md` §4.2, quoted from the programme page | 6 Dec 2026 | [I] |
| Lane-stopped-with-no-successor failure | `_shared/FAILURE-LOG.md` | 6 Dec 2026 | [I] |
| The owner's per-target instruction | `_shared/OWNER-RULES.md` rule 00, voice `66019366` | 6 Dec 2026 | [I] |
