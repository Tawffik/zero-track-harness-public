# Recon and OSINT playbook

**Written 6 December 2026. Version 1.0. Sits inside `_shared/METHOD-LAYER-v2.0.md`: every vector below names the target
type and the phase it feeds, because a vector that does not change where an hour goes is a hobby.**

The owner's correction of 6 December 2026 (voice `66101990`) is the standard this file is held to: the vectors he named
are a demonstration of how to think, not the list. So his three are here, marked as his, each pushed one step past where
he left it. Everything else is mine, and every sheet carries a real example with a source or says plainly that the
example is missing.

**The standard a vector has to meet to be in this file.** A named source of information, reachable by us with no
account we do not already hold, that produces something a normal recon pass does not, and that most hunters do not go
to. If it fails any of the four, it is cut, and section 7 lists what I cut and why.

Grades: **[V]** verified in the source that owns the fact, **[R]** one organisation's report, **[J]** my judgement,
**[I]** our own record. Where an example was read only as a search excerpt and not fetched, the row says
`excerpt only` and the vector may not be used as proof in a report until someone opens it.

---

## 1. The rules that decide whether a vector is legal, before yield

Every vector here is passive unless marked active. The programme's own wording governs, and these five rules sit above
any programme's silence:

1. **Scope is the asset list, not the brand.** An employee's personal GitHub, a public Postman workspace, a leaked
   archive: none of them is an in-scope asset. They are sources of *leads* about in-scope assets. Testing happens on the
   in-scope asset or it does not happen.
2. **A credential found is never a credential used.** Not in a public repo, not in an archived bundle, not in a dump.
   Using it is acting as somebody else, which no programme authorises and which our own hard line forbids [I,
   `WORKING-STANDARD.md` rule 6]. The finding is the exposure, proven without authenticating.
3. **No real people in the record.** No names of private individuals, no personal addresses, no scraped profiles. An
   employee is a lead to a repo, never a data subject [I, same rule].
4. **No contact, no pretexting, no fake accounts.** OSINT here is reading public material. Anything that requires
   talking to a person is social engineering and is out.
5. **Passive first, rate-limited always.** CT, passive DNS, archives and code search cost the target nothing. Active
   probing follows the programme's rate limits, and a signed-in account is polled no faster than hourly.

One more, learned from our own record: **a lead is not a finding.** Every vector below produces leads. The gate in
`_shared/METHOD-LAYER-v2.0.md` §3 (baseline, one mutation, read-back, `lead / no_oracle`) decides what a lead becomes.

---

## 2. The vector table

Scores are the four axes from `_shared/RESEARCH-SKILL.md` §2, applied to a vector: **reach** (what it can find that
pays), **cost** (hours to first usable lead), **FP** (false-positive rate: leads that survive to a test), **legal**
(passive / active-but-permitted / not permitted). Ranked by reach × fit ÷ cost, which is the same scale the harness
uses, labelled as judgement like every other use of it.

| # | Vector | Reach | Cost | FP | Legal | Type / phase |
|---|---|---|---|---|---|---|
| R1 | Archived JS bundles and source maps, diffed against live | high | 1–2h | low | passive | W1 P6, W3 P2 |
| R2 | Certificate transparency, with SAN and expiry analysis | high | 0.5h setup, then free | medium | passive | W1 P1, all types |
| R3 | Historical DNS to the origin behind a CDN/WAF | high | 1h | low | passive, then active on scope | W1 P1, W3 P1 |
| R4 | Public Postman / API workspaces | high | 1h | low | passive | W1 P6, W3 P2 |
| R5 | Code search for the target's domain inside other people's repos | high | 1h | low | passive | all types P6 |
| R6 | Public CI logs and workflow files | high | 2h | low | passive | W4 P6, W5 P6 |
| R7 | Package-registry graph: maintainers, SDKs, internal hostnames | medium | 2h | medium | passive | W3 P2, W4 P1 |
| R8 | Trademark and product-name registers | medium | 1h | medium | passive | W1 P1 (new surface) |
| R9 | SEC Exhibit 21 and corporate filings → subsidiaries and domains | high | 1h | low | passive | W1 P1, W2 P1 |
| R10 | Acquisition history (Crunchbase, press, filings) | high | 1h | low | passive | W1 P1, W2 P1 |
| R11 | DNS records read as a vendor and maturity map (SPF, DMARC, CNAME) | medium | 0.5h | low | passive | all types P1 |
| R12 | Public Jira, Confluence, Zendesk, help centres | medium | 1h | low | passive | W1 P1, W5 P2 |
| R13 | Status-page incident corpora as an architecture map | medium | 1h | medium | passive | W1 P1, W2 P2 |
| R14 | Mobile app bundles (APK/IPA) | high | 2h | low | passive | W4 P6, W3 P2 |
| R15 | Favicon and asset-hash pivots | medium | 0.5h | medium | passive | W1 P1 |
| R16 | Dangling CNAMEs and takeover candidates | high | 1h | low | passive check, active claim never without owner go | W1 P1 |
| R17 | Employee LinkedIn → personal GitHub → forks and dotfiles (his, pushed) | medium | 2h | medium | passive | W4 P6, W5 P6 |
| R18 | Conference material (his, pushed) | low–medium | 2h | high | passive | W4 P2, W6 P2 |
| R19 | Web archive of the estate's own published surface (his, pushed) | high | 1h | low | passive | W1 P1/P6 |
| R20 | Programme scope history and platform APIs | high | 0.5h, then continuous | low | passive | all types P0/P1 |

---

## 3. The vector sheets

Each sheet: what it actually yields, what it costs, the legality line as a programme's rules are written, the
false-positive rate and what causes it, and one real example with a source.

### R1: Archived JS bundles and source maps, diffed against live

**Yields.** Internal hostnames, staging and admin URLs, API base paths, feature flags, GraphQL operation names,
hardcoded keys that were removed from the live bundle but never revoked, and endpoints that exist only in the archive.
**Cost.** One to two hours per estate with `waybackurls`/`gau` plus a diff script. **FP rate.** Low, because a hit is a
string in a file you can read; the false positive is treating an old endpoint as live, which one `curl` settles.
**Legal.** Passive: archive.org and the target's own CDN. Using a key you find is not permitted (rule 2 above); report
the exposure, prove it with a request that does not authenticate.

**Example.** A private-programme write-up published 9 Dec 2025 reports $5,000 from exactly this: current bundles plus
archive.org snapshots from 2020 onward; a 2022 snapshot carried API keys, the 2023 snapshot had them removed, and the
keys were still active and usable in production, which the author proved with `curl` against production data. The same
pass then used `gau`, `waybackurls` and `subjs` to find archived JS that was no longer on the live app but still
reachable on CDNs. Source: https://mokhansec.medium.com/how-i-made-5-000-4-49-lakh-in-just-1-hour-by-scanning-javascript-files-18428e9184d9
(fetched 6 Dec 2026; the page reports a private programme, so the target is unnamed and the payout is the author's own
claim, [R]). The author credits Frans Rosen's BSides Ahmedabad talk for the "check old snapshots of the docs" habit.

**Source maps, separately.** A source map served in production with `sourcesContent` is the pre-minification source
code, including comments. One 2026 write-up on three production apps of a large logistics platform reports a hardcoded
credential and a full map of the internal API surface from `.map` files served beside the bundles [R, excerpt only:
https://dkryptsecurity.com/writeups/shipping-source-maps-to-production-full-source-code, dated 7 Aug 2026]. A lab
write-up (BugForge's Copypasta, a challenge application, not a live programme) shows the same path to an IDOR: the
developer comment in the recovered source names the secondary read endpoint [R, fetched:
https://hackerbadger.dev/writeups/copypasta-idor-source-map/]. Label the lab as a lab.

**First action.** For every host: pull the current bundle list, then `robots.txt`, `sitemap.xml` and the bundle list as
archived each year since 2019. Diff. One page of output.

### R2: Certificate transparency, with SAN and expiry analysis

**Yields.** Every hostname a certificate was ever issued for, including internal names that leaked into a SAN, hosts
that exist only for one deploy, and hosts whose certificate is about to expire (a forgotten host, in practice).
**Cost.** Half an hour to instrument `crt.sh` for a wildcard scope, then free and continuous. **FP rate.** Medium: wildcard
issuance produces noise, and a hostname in a certificate is not a live service. **Legal.** Fully passive.

**Example.** Certificate transparency as a monitoring source is documented in a tool release from 2019 whose stated
purpose is exactly this: scheduled `crt.sh` queries per company, DNS resolution to keep the live ones, notification on
the new ones [R, https://medium.com/@yassineaboukir/automated-monitoring-of-subdomains-for-fun-and-profit-release-of-sublert-634cfc5d7708,
10 Mar 2019, excerpt only]. A 2026 practitioner tool describes the same loop as one of its three signals, with a liveness
check and a takeover check on every new host [R, excerpt only: https://dev.to/seek3r/i-automated-the-boring-part-of-bug-bounty-hunting-8ge].

**First action.** `crt.sh` for `%.target.com`, one row per unique name with first-seen date. Sort by first-seen
descending. That list, not the scope page, is the day-one surface.

### R3: Historical DNS to the origin behind a CDN

**Yields.** The origin IP, and from it every virtual host on the same server, including staging and admin. It converts a
WAF-protected surface into a naked one. **Cost.** One hour. **FP rate.** Low: either the IP answers for the hostname or
it does not. **Legal.** Passive lookup; then active requests to the origin only if the origin is in scope. An origin IP
is usually in scope when the hostname is, but the scope wording decides, and it is read first.

**Example.** A published write-up reports a $1,000 bounty from this route: SecurityTrails historical DNS showed
pre-Cloudflare IPs, the origin answered on `https://<ip>/` with a 404 until the `Host` header was set, and the WAF was
bypassed entirely [R, excerpt only: https://0xbartita.com/blog/bypass-waf-simple-trick, 3 Sep 2023].

**First action.** For the three most valuable hostnames: historical A records from at least two passive-DNS sources,
then a `Host`-header request to each candidate IP. One page.

### R4: Public Postman and API workspaces

**Yields.** Live tokens, refresh tokens, third-party API keys, environment variables, and the full request catalogue of
an internal API including hosts and paths. **Cost.** One hour per target name. **FP rate.** Low: a token either works or
it does not, and you do not test it by using it (rule 2). **Legal.** Reading a public workspace is passive. Using a
credential found there is not permitted.

**Example.** CloudSEK's year-long investigation reports more than 30,000 publicly accessible Postman workspaces
disclosing sensitive information, including an athletic-apparel brand's Okta IAM credentials and access tokens (with
invoices, shipment and commercial data reachable through them) and a healthcare firm's active Zendesk administrator
credentials [R, fetched: https://www.cloudsek.com/blog/postman-data-leaks-the-hidden-risks-lurking-in-your-workspaces,
23 Dec 2024]. The brand names are withheld in the source, which is why this is a base rate and not a target.

**First action.** Search the public workspace index for the brand, the product name and the API hostname. Record hits by
description and hash only, per `WORKING-STANDARD.md` rule 6.

### R5: Code search for the target's domain inside other people's repositories

**Yields.** Config files, `.env` examples with real values, terraform state, Postman exports, mobile app configs and
integration scripts, all in third-party repos that mention the target's hostnames. **Cost.** One hour.
**FP rate.** Low: the string is either in the file or not. **Legal.** Passive; the repo belongs to someone else, so the
finding is reported to the target, never acted on.

**Example.** GitGuardian's 2025 report: 23,770,171 new secrets detected in public GitHub commits in 2024, +25% on the
previous year; 69.6M public repositories scanned, at least 4.61% containing a secret; 70% of secrets leaked in 2022 still
valid [R, fetched: https://www.gitguardian.com/state-of-secrets-sprawl-report-2025]. That is the base rate for this
vector: one in twenty public repos carries a secret, and the target's hostname is the filter that finds the ones that
matter to us.

**First action.** Query the target's apex and its API host across a public code index, excluding the target's own orgs.
One page, one row per hit, with the repo and the file.

### R6: Public CI logs and workflow files

**Yields.** Environment variables printed into build logs, internal hostnames in workflow steps, registry and cloud
credentials, deploy targets. **Cost.** Two hours. **FP rate.** Low. **Legal.** Passive; the logs are public because the
repo is.

**Example.** After the `tj-actions/changed-files` compromise in March 2025, a researcher enumerated 14,699 dependent
repositories, pulled the workflow runs from the compromise window, and read the logs: several exposed environment
variables including credentials for AWS, Google Cloud and npm [R, excerpt only:
https://raa.ms/posts/exposed-ci/cd-secrets-from-compromised-github-action/]. The vector is not the compromise; it is
that public logs are a readable output stream nobody reads.

**First action.** For every public repo in the target's orgs, list workflow runs with a retention window, grep for
`https://`, `_HOST`, `_URL`, `TOKEN`, `SECRET`. One page.

### R7: The package-registry graph

**Yields.** The target's published packages and their maintainer identities, internal hostnames baked into SDK defaults,
test fixtures with real endpoints, and the personal accounts behind them. **Cost.** Two hours. **FP rate.** Medium:
default hostnames are often placeholders. **Legal.** Passive.

**Example.** A 2026 supply-chain incident shows what internal hostnames are worth to an attacker: a package published to
npm ran a probe that resolved and connected to 17 hardcoded internal Twilio hostnames and the instance-metadata
endpoint, gated to Twilio's own build sandbox [R, excerpt only:
https://secure.software/npm/packages/tw-pkgprobe-7731/malware/1.1.0, published 2026-08-14]. Read it the other way round
and it is a recon result: the internal hostname list was the objective, and it was assembled before the package existed.

**First action.** Enumerate the org's packages on npm and PyPI; read `README`, default config and test fixtures; collect
maintainer emails; pivot each to a personal GitHub account (R17).

### R8: Trademark and product-name registers

**Yields.** Product names months before launch, which become hostnames, certificates and marketing microsites. It is the
only vector here that finds a surface before it exists, which is the owner's rule 0 in its purest form.
**Cost.** One hour per brand. **FP rate.** Medium: filings are often defensive and never ship. **Legal.** Passive,
public register.

**Example.** A 2026 analysis of USPTO filings across five AI companies maps filing-to-launch gaps and names the
applications: CLAUDE MYTHOS filed 8 Jun 2026 (application 99872437) with the product live the next day; MACROHARD filed
1 Aug 2025 (99314877) with a public announcement 21 days later; MODEL CONTEXT PROTOCOL filed 6 Feb 2025, months before
widespread awareness [R, excerpt only: https://signa.so/blog/what-ai-trademark-filings-reveal, 14 Jul 2026]. In bounty
terms: a filing date is the earliest date a new hostname can exist, and a CT query for the name from that date finds the
surface while it is empty of researchers.

**First action.** USPTO TSDR search for the brand owner; list marks filed in the last 12 months that match no known
product; for each, query CT and DNS for the name.

### R9: SEC Exhibit 21 and corporate filings

**Yields.** Every significant subsidiary, by jurisdiction, which becomes a domain map: a subsidiary in Italy is a
`brand.it` candidate, and the parent's scope often covers it. **Cost.** One hour. **FP rate.** Low.
**Legal.** Passive, legally mandated disclosure.

**Example.** A public tool documents Exhibit 21 as its first and highest-quality source: for US-listed companies the
10-K carries a legally required subsidiary list, which the tool parses and turns into TLD-pattern domain guesses,
supplemented by certificate transparency because Exhibit 21 lists only significant subsidiaries [R, excerpt only:
https://github.com/gtmlayer/enterprise-domain-mapper]. The vector is uncommon because the obvious route is Crunchbase
(R10), which is a marketing database; the filing is a legal one.

**First action.** EDGAR full-text search for the parent, latest 10-K, Exhibit 21; one row per subsidiary with
jurisdiction; CT for each generated domain.

### R10: Acquisition history

**Yields.** Old brands, old stacks, smaller teams, and infrastructure the acquirer's security programme never touched.
**Cost.** One hour. **FP rate.** Low, with one caveat: the acquired domain is in scope only if the scope says so.
**Legal.** Passive.

**Example.** A 2026 practitioner guide states the case plainly and reports finding critical SQLi, SSRF and account
takeovers on acquired infrastructure with no bug-bounty history [R, fetched:
https://bugbounty.info/Recon/Acquisitions, 24 Apr 2026]. It names Crunchbase, press releases and `site:businesswire.com`
dorks as the routes.

**First action.** Crunchbase acquiree list plus press releases for the last five years; for each acquired brand, CT and
one homepage fetch to fingerprint the stack; then check the scope wording before anything else.

### R11: DNS read as a vendor and maturity map

**Yields.** The email stack (SPF includes), the customer-facing tools (CNAMEs to Zendesk, Statuspage, ReadMe, Ashby),
and a maturity read from the DMARC policy. Each vendor is a candidate takeover target if its CNAME is dangling.
**Cost.** Half an hour. **FP rate.** Low. **Legal.** Passive.

**Example.** A 2026 write-up documents the technique with the record types and what each vendor looks like in SPF, and
the maturity read: `p=none` means configured and never finished, `p=reject` means someone inventoried every sender
[R, excerpt only: https://seeto.ai/blog/competitor-dns-records-vendor-stack, undated on the page].

**First action.** `dig` for TXT/SPF, `_dmarc`, MX, and CNAME on every discovered host; one table, vendor per row.

### R12: Public Jira, Confluence, Zendesk, help centres

**Yields.** Internal project names, ticket titles, customer names, runbook content, and the vocabulary an internal
system uses, which is the same vocabulary that appears in hostnames. **Cost.** One hour. **FP rate.** Low.
**Legal.** Passive reading of a public page; no authentication, no enumeration of real people.

**Example.** A January 2026 write-up reports $500 for unauthenticated Jira dashboard and filter pages exposing filter
names, dashboard names, internal project references and internal tickets [R, excerpt only:
https://medium.com/@swarooppatil3125/how-i-earned-a-500-bug-bounty-for-a-p5-informational-vulnerability-a20e2c68e3d4,
22 Jan 2026].

**First action.** For each host: `/.well-known/`, `/status`, `/help`, `/secure/Dashboard.jspa`, `/<project>/browse`.
Record what is readable without a session.

### R13: Status-page incident corpora

**Yields.** The dependency graph, not the target: which upstream provider's outage broke which feature, which reveals
auth vendors, payment processors and CDNs that appear nowhere in the marketing site. **Cost.** One hour.
**FP rate.** Medium: vendors name providers inconsistently. **Legal.** Passive.

**Example.** A public collector reads the status pages of 369 vendors several times a day and holds 42,878 incidents,
with a documented method for attributing knock-on incidents to an upstream provider by name and timing [R, fetched:
https://sevanalysis.com/methodology/, undated]. That corpus is the proof that status pages are a structured, machine-
readable architecture source rather than a marketing page.

**First action.** The target's status page feed, last 12 months: incident titles, the providers named, and the features
named. One table.

### R14: Mobile app bundles

**Yields.** Endpoints the web app never calls, hardcoded keys, GraphQL operation names, feature flags, certificate
pinning choices, and internal hostnames in config resources. **Cost.** Two hours. **FP rate.** Low: a string is a lead,
and the code that consumes it is readable. **Legal.** Passive on a public store download.

**Example.** A 2026 research note on APK API discovery documents the layers (resources, DEX strings, native libraries,
assets) and the rule that matters: a hit is evidence a string exists, not that a request uses it, so every hit is read
against the code that builds the request [R, excerpt only: https://sreverse.simpalabs.com/research/api-discovery].

**First action.** Unpack the app, extract every URL and host, dedupe against the host list you already have, and keep
what is new. The new rows are the interesting ones.

### R15: Favicon and asset-hash pivots

**Yields.** Other instances of the same product, including customer-hosted and staging instances that share a favicon
or a build hash. **Cost.** Half an hour. **FP rate.** Medium: shared frameworks collide. **Legal.** Passive search.

**Example.** The technique is documented with the exact mechanics, including the mmh3 hash over the base64-encoded
favicon and the Shodan/FOFA syntax, in HackTricks' external recon methodology [R, excerpt only:
https://hacktricks.wiki/en/generic-methodologies-and-resources/external-recon-methodology/index.html]. The tool it names
is `favihash.py` by @m4ll0k2.

**First action.** Hash the favicon of each in-scope host, pivot, and keep only results whose certificate or title ties
them to the brand.

### R16: Dangling CNAMEs and takeover candidates

**Yields.** A hostname the brand owns pointing at a service nobody claims, which is a reportable misconfiguration and,
with the owner's go, a demonstration. **Cost.** One hour. **FP rate.** Low if the check is "does the CNAME target return
a provider's unclaimed-resource page", high if it is "the CNAME looks odd". **Legal.** The check is passive; the claim is
active and needs the owner's explicit go, because it takes control of a hostname.

**Example.** Two 2025 write-ups report paid results: a KuCoin subdomain takeover through a dangling CNAME to a
deprecated external service, submitted as a passive proof of concept without claiming the service [R, excerpt only:
LinkedIn post dated 10 Oct 2025], and a Fastly takeover paid a four-figure bounty [R, excerpt only:
https://medium.com/@sohailahmed0x0/fastly-subdomain-takeover-leading-to-bounty-reward-5fff711d0518, 7 Oct 2025]. The
passive-PoC discipline in the first is the model: prove the dangling record, do not take the asset.

**First action.** Resolve every host; for each CNAME to a third-party service, fetch it and check for the provider's
"not found / unclaimed" page. One table.

### R17: Employee LinkedIn → personal GitHub → forks and dotfiles (his vector, pushed one step)

**His vector:** employee LinkedIn accounts as the route to their data, then their GitHub.
**What it yields.** Personal repos that mirror work: dotfiles with internal hostnames, forks of the employer's public
repo with commits that never landed upstream, side projects calling internal APIs, and the person's other packages.
**Cost.** Two hours per org. **FP rate.** Medium: most personal repos are noise. **Legal.** Passive reading of public
profiles and public repos. No scraping at scale, no contact, no personal data in the record (rule 3).

**The step past his version.** Do not start from the person. Start from the artefact and walk to the person: take the
email in a package's `package.json`, a commit author address in a public repo, or a name in an advisory's credits, then
find the personal account, then read its forks. The artefact-to-person direction has a much lower false-positive rate
than person-to-artefact, because the artefact already proves the connection.

**Example.** The base rate for the pivot's endpoint: 4.61% of 69.6M public repositories contained a secret in 2024 [R,
GitGuardian, fetched, URL in R5]. For the fork-specific case, the vector is documented in the GitGuardian report's own
scope; the individual finding I would want (a fork carrying an internal hostname) is not something I have a public
example for, and I am not going to invent one. **Marked: example missing.**

### R18: Conference material (his vector, pushed one step)

**His vector:** conferences to analyse.
**What it yields.** Three different things, and only one of them is worth two hours: (a) technique transfer, (b) the
speaker-to-employer graph, (c) product announcements before documentation. **Cost.** Two hours per event, mostly reading.
**FP rate.** High for (b) and (c), low for (a). **Legal.** Passive.

**The step past his version.** Read the CFP system, not the talks. A conference's pretalx/session pages carry the
speaker's employer, the abstract, and often the internal system the talk is about, months before the video is published.
That is a structured index of "who works where on what", which is the LinkedIn graph without the scraping problem.

**Example, for (a) technique transfer.** A 2026 conference abstract from an Immunefi triager describes the year's
largest crypto payouts, with the root causes and what made the reports qualify for top-tier rewards [R, fetched:
https://darkmode.securityalliance.org/darkmode-2026/talk/P8GGKC/]. That is a class prior with a named source, and it is
what a conference is actually good for: knowing which invariant breaks, before reading a single contract.
**Example missing for (b) and (c).** I have no public case of a bounty that came from a speaker list or an unreleased
product named in a talk. Until there is one, those two uses stay at the bottom of the table.

### R19: The archive of the estate's own published surface (his vector, pushed one step)

**His vector:** the web archive for material that was once public and is now removed.
**What it yields.** Removed documentation pages (an endpoint that was documented and then pulled), removed `robots.txt`
disallow lines, removed sitemap entries, removed status incidents, removed job posts naming internal tools, and old
versions of the security page whose claims changed.
**Cost.** One hour. **FP rate.** Low. **Legal.** Passive.

**The step past his version.** Diff the *documentation* by version, not just the pages. A docs site that removed a
parameter, an endpoint or a scope from its API reference is telling you what was deprecated and, usually, what is still
running. Pair the removed doc page with a live `curl` to the removed path: if it answers, the doc was removed before the
code was.

**Example.** The same private-programme write-up in R1 used archive snapshots as its primary source and reports $5,000
[R]. For the documentation-diff case specifically, the closest sourced statement I have is a researcher's own account
of checking documentation snapshots from different years to see how things evolved (Frans Rosen, cited inside the R1
write-up). **Marked: second-hand, no primary source fetched.**

### R20: Programme scope history and platform APIs

**Yields.** New assets within hours of appearing, removed assets (a signal about where the programme got burned), and
new programmes on small platforms. It is the owner's radar, as a method. **Cost.** Half an hour to instrument, then
free. **FP rate.** Low. **Legal.** Passive.

**Example.** A 2026 tool describes the exact loop: pull every programme and scope, flatten, diff against the previous
snapshot, announce additions, removals, pauses and resumes, then check CT for new subdomains on wildcard scopes and
fingerprint the frontend to catch a fresh deploy [R, excerpt only:
https://dev.to/seek3r/i-automated-the-boring-part-of-bug-bounty-hunting-8ge].

**First action.** Snapshot every in-scope programme's scope page today; diff weekly; treat "new asset" as the top of the
next day's queue.

---

## 4. The three vectors I think nobody is using

Chosen on one criterion: each finds something no other vector in this file finds, and each has evidence that the source
is real and structured. All three are passive.

### 4.1 Trademark filings as a surface clock (R8)

Every other vector finds a surface that already exists, which means someone else has had the same chance to find it. A
trademark application is the earliest public trace of a product name, and it is filed months before the hostname, the
certificate and the docs exist. The evidence that the lead time is real: USPTO filings precede launches by one day to
months, with named application numbers and dates [R, signa.so, 14 Jul 2026, excerpt only]. The evidence that it is
underused: no bounty methodology document I found in this pass treats the trademark register as a recon source, and the
practitioner guides in R10 and R11 do not mention it at all [J].

What it costs: an hour per brand, and a CT query per name, run weekly. What it returns: the first test on a surface
before the crowd, which is rule 0 as the owner wrote it. What makes it fail: defensive filings that never ship, which is
why the CT query is the filter and the filing is only the lead.

### 4.2 SEC Exhibit 21 as a domain map (R9)

The obvious route to a company's other brands is Crunchbase (R10). The uncommon one is the 10-K's Exhibit 21, which is a
legally mandated list of significant subsidiaries by jurisdiction, and which nobody in bounty reads. A public tool
documents it as the highest-quality source of the four it uses, precisely because it is legally required and therefore
comprehensive [R, enterprise-domain-mapper README, excerpt only]. The gap the same tool names is the honest limit:
Exhibit 21 lists only *significant* subsidiaries, so certificate transparency fills the rest.

What it returns that nothing else does: the jurisdiction, which converts directly into a TLD candidate list
(`brand.it`, `brand.co.jp`), and a legal-entity name that appears in WHOIS, filings and procurement documents. For any
programme whose scope is "the company and its subsidiaries", this is the scope-expansion vector.

### 4.3 Status-page incident corpora as a dependency map (R13)

Status pages are read by customers during an outage and by nobody else. Collected, they are a machine-readable record of
which upstream provider failed, when, and which product surface broke with it. A public collector already holds 42,878
incidents across 369 vendors with a documented attribution method [R, sevanalysis.com/methodology, fetched]. For recon
the value is the vendor graph: an auth provider, a payment processor and a CDN named in incident text are third-party
hosts in the target's trust chain, and each one is a CNAME to check (R16), an SSO flow to map, and a supply-chain
question the marketing site never answers.

What makes it fail: vendors that never name the provider, which the collector's own method flags as a known blind spot
[R, same page]. So it produces leads at a medium rate, and it produces them about systems that appear in no scope
document, which is the point.

---

## 5. How a lane runs this file

**One vector decides per target type, the rest are floors.** A floor here is a cap: run it, write the page, move on. The
decider is where the extra hour goes.

| Type | The decider | Floor vectors | Why that one |
|---|---|---|---|
| W1 | R1, archived bundles and source maps | R20, R2, R11, R16 | the money on a wide estate is in what it shipped and forgot, and the archive is the only place the forgotten version survives |
| W2 | R10 and R9, acquisitions and subsidiaries | R20, R2, R11, R12 | the least-tested surface of a large product is the one it bought |
| W3 | R4 and R5, public workspaces and third-party repos | R20, R2, R7 | a spec-first API's credentials and calls leak through the people who integrate with it, not through its docs |
| W4 | R6 and R7, CI logs and the package graph | R2, R20 | the build pipeline prints the environment, and the package registry prints the internal hostnames |
| W5 | R5 and R12, third-party repos and public trackers | R20, R2, R11 | a self-hosted product's integrations are documented by its customers' misconfigurations |
| W6 | R9 and R10, filings and acquisitions | R2, R13 | the protocol's operators and their other deployments come from the corporate record, not from the chain |

1. **P1 of every type:** R20 (scope diff), R2 (CT), R11 (DNS map). Half a day, once, then continuous.
2. **P1 of W1/W2:** R3 (origin), R10 (acquisitions), R9 (subsidiaries), R8 (trademarks) if the brand files them.
3. **P6 of W1/W3/W4:** R1 (archives), R4 (Postman), R5 (code search), R6 (CI logs), R14 (mobile), R7 (packages).
4. **P2 of every type:** R12 (public trackers and help centres) and R13 (status pages) to learn the vocabulary the
   internal systems use.
5. **Never:** any vector's output tested on an asset the scope does not name, and any credential used.

Each run writes one page: the vector, the query, the date, what came back, and the drop line for what did not. A vector
run with no output is a result and gets the same page.

---

## 6. What a vector must never produce

- A list of real people. Names are leads to repos, and the repo is what gets written down.
- A credential in the record. Description and hash, per `WORKING-STANDARD.md` rule 6.
- A test on an out-of-scope host because the vector found it. The vector finds; the scope decides.
- A finding whose only evidence is the vector. Every finding still needs the baseline, the mutation and the read-back.

---

## 7. Vectors I checked and cut

| Vector | Why cut |
|---|---|
| Job postings as a stack map | Common, and the yield is a technology name the headers already gave you. Kept only as a tiebreaker. |
| Shodan/Censys full-estate sweeps | High volume, low conversion, and it is the most crowded passive surface there is. Kept as a targeted pivot (R15), not a sweep. |
| Leaked-credential dumps and combolists | Using them is barred (rule 2), and possessing them creates a data-handling problem the repo's hard line forbids. The exposure can be reported from the vendor's own disclosure, not from a dump. |
| Social media of employees (personal accounts, photos) | Personal data, high false-positive rate, and the yield is almost always available from the repo or the CFP instead. |
| Subdomain brute force with big wordlists | It is the definition of the crowded surface the owner rejects, and it finds hosts CT already found. |
| Reverse WHOIS for lookalike domains | Finds domains the brand does not own, which is brand protection, not our scope. |
| Third-party breach-search services | Same problem as dumps, plus a subscription cost with no measured return. |
| AI-generated "OSINT report" services | Nothing verifiable behind the output. A lead with no source is not a lead. |

---

## 8. Unsourced, and what would close it

- **The false-positive rates in the table** are [J], from the shape of each source, not from a measured run. The first
  ten runs of each vector should record leads → tests → findings, and the column gets replaced with our own numbers.
- **R17's fork example and R18's speaker-list example** are missing. Both need one real case before a lane spends two
  hours on them. Until then they rank below the vectors with an example.
- **R19's documentation-diff example** is second-hand (a researcher cited inside another write-up). One primary case
  would upgrade it.
- **The trademark lead time** is one company's analysis of five AI companies. It is not a law; it is a reason to run the
  query.

---

## 9. Sources

| Vector | Source | Date | Grade |
|---|---|---|---|
| R1 | mokhansec, $5,000 from archived JS (private programme) | 9 Dec 2025, fetched | [R] |
| R1 | dkryptsecurity, source maps on three production apps | 7 Aug 2026, excerpt only | [R] |
| R1 | hackerbadger, source map → IDOR (lab) | fetched | [R] lab |
| R2 | Sublert, CT-based subdomain monitoring | 10 Mar 2019, excerpt only | [R] |
| R2 | bounty-watch, CT + fingerprint + deploy diffing | excerpt only | [R] |
| R3 | 0xBarTIta, historical DNS to origin, $1,000 | 3 Sep 2023, excerpt only | [R] |
| R4 | CloudSEK, 30,000+ public Postman workspaces | 23 Dec 2024, fetched | [R] |
| R5 | GitGuardian State of Secrets Sprawl 2025 | fetched | [R] |
| R6 | raa.ms, exposed env vars in public CI logs | excerpt only | [R] |
| R7 | ReversingLabs, tw-pkgprobe probing 17 internal hosts | 14 Aug 2026, excerpt only | [R] |
| R8 | signa.so, USPTO filing-to-launch timelines | 14 Jul 2026, excerpt only | [R] |
| R9 | enterprise-domain-mapper, Exhibit 21 as first source | excerpt only | [R] |
| R10 | bugbounty.info, Acquisitions | 24 Apr 2026, fetched | [R] |
| R11 | seeto.ai, DNS as vendor and maturity map | undated, excerpt only | [R] |
| R12 | Jira filters and dashboards, $500 | 22 Jan 2026, excerpt only | [R] |
| R13 | sevanalysis, 369 vendors / 42,878 incidents | fetched | [R] |
| R14 | sreverse.simpalabs, API discovery in an APK | excerpt only | [R] |
| R15 | HackTricks, favicon hash pivot | excerpt only | [R] |
| R16 | KuCoin dangling CNAME takeover; Fastly takeover | 10 Oct 2025; 7 Oct 2025, excerpt only | [R] |
| R18 | Immunefi, largest 2025 payouts (conference abstract) | fetched | [R] |
| R20 | bounty-watch, programme and scope diffing | excerpt only | [R] |
| Hard lines on people, credentials, data | `WORKING-STANDARD.md` rule 6 | 6 Dec 2026 | [I] |
| Owner's correction on how to read his vectors | voice `66101990`, relayed by main | 6 Dec 2026 | [I] |
