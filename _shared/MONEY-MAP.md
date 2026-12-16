# MONEY MAP

Built 2026-12-06, 01:05-01:35 EET. Read-only: nothing filed, nothing tested, no accounts created, no request to any in-scope host.

> **What this file is, and where it lives.** Cross-programme strategy, not target data. It is filed in `_shared/` because it ranks lanes and money across programmes; it is not a programme's scope, assets, recon, evidence or findings, and it is not a finding. Committed here on 2026-12-06 from the file the money-map lane delivered; nothing in it has been filed with any programme, and every money figure carries the date its source was read.


**Corrected 2026-12-06, Mattermost only.** The map was written at 01:05 and carried the 2026-11-30
state of the Mattermost lane: closed, five candidates, all negative. `programmes/mattermost/STATE.md`
was corrected later the same day and records a second pass on 2026-12-04 that produced four
submission-ready reports on a live cloud instance, none filed, worth about $900 together. The old
lines are kept below, marked, because a map that quietly changes its mind is worse than one that
shows where it changed. Nothing else on this map was rewritten.

Every money claim below has a source I opened today, with the URL and the date read. A programme whose payment record I could not read sits in section 6, not on the ranked list. Where a platform publishes only counts, I say what the count does not tell us.

---

## 0. The answer

**The best money-per-hour we have is the WordPress/npm package bounty lane paid by Patchstack, and the freshest part of it is the npm surface that opened five days ago.**

Why this and not the big platforms: it is the only lane where our finding rate is measured rather than hoped for (two candidates from a handful of plugin audits, one locally reproduced), the surface is free to reach and reproducible on our own machine, duplicate pressure on a zero-CVE plugin is close to nil, and the payer's amounts are published with a record of real awards. GitLab and Shopify pay far more per accepted report, but we have one candidate in that lane after weeks, and it is held on a design question. That is what "hard to convert" looks like in practice.

Two honest corrections to that position, both of which cost money if ignored:

- **Per-report money in this lane is small.** Patchstack's own all-time figures: 16,158 reports, $457,285 paid, about $28 a report on average. The lane pays through volume and through zeroday payouts on high-install targets, not through single big wins. Big-platform bounties pay roughly $1,700 an accepted report; this lane pays $28 to $600 for most of what we would find.
- **The single best hour available this week is not in this lane.** It is filing the GitLab report we already built (`maven-virtual-registry`), which is drafted, duplicate-checked and held on one design question. One hour there is worth more than one hour here.

If the question is "where does the next week of hunting go": Patchstack, npm first, WordPress plugins second, with Wordfence as the same surface and the payer we can use today. If the question is "what is the highest-value hour": the GitLab filing, or the four Mattermost
filings that the correction of 2026-12-06 put back on the table (see 4.5) - four reports worth about
$900 together against a 9-day decision, where GitLab pays more per report and takes two months and a
week to a bounty.

---

## 1. How to read this map

- **Verified payment** means I read, today, either a payout table with amounts on the programme's own page, a Hall of Fame or leaderboard with awarded amounts and dates, or the platform's per-programme statistics. Dates of the figures are stated. A payout table without a date is treated as a claim, not a fact.
- **Competition** is measured three ways, and I say which one I used for each target: distinct researchers visible in recent acceptances; whether one person dominates recent acceptances (farming); and the ratio of reports received to assets in scope over 90 days.
- **Surface** means: in scope, reachable with a free account, testable without spending money, and reproducible locally. Where a licence is required I say so.
- **Our state** comes from `Tawffik/bounty-targets` (read today, `programmes/_INDEX.md` and the five dossiers the owner attached) plus the duplicate checks for gitlab, shopify, automattic, mattermost and wordpress-plugins.
- Numbers marked *(estimate)* are arithmetic I did on top of the published figures. They are labelled because the platforms do not publish the underlying split.

---

## 2. The money tracks, separated

| Track | Who pays | What the money actually is | Our position |
| --- | --- | --- | --- |
| **T1. WordPress and npm package bounties** | Patchstack, Wordfence | Per-vulnerability payouts by install count, plus a monthly contribution pool | Ready finding, 3,097-plugin census, local lab |
| **T2. Platform bounties on large SaaS** | HackerOne (GitLab, Shopify, Automattic, WordPress core), Bugcrowd (Mattermost, Cloudinary) | Per-report bounty by severity; large ceilings, heavy duplicate pressure | One drafted GitLab report and four submission-ready Mattermost reports; nothing filed |
| **T3. Audit contests** | Cantina, Code4rena, Sherlock | Fixed prize pool split among findings in a time-boxed contest | No skill base, no contest history |
| **T4. Web3 bounty platforms** | Immunefi | Per-critical payouts on smart contracts | One recon row (SSV), no record of payment |
| **T5. AI-agent challenges** | huntr | Prize pot for breaking a sandboxed agent, ranked on a leaderboard | Adjacent, different job, no track record |

Tracks that look like money and are not: mVDP and CVE-only routes (mcp-use: advisory and CVE, no bounty), swag-only programmes (Rocket.Chat), and programmes that have suspended payment while leaving their historical totals on the page (Nextcloud, section 7).

---

## 3. The ranked list

Short on purpose. Only three targets deserve a week of hunting: Patchstack npm, Patchstack WordPress, and Wordfence. GitLab is one filing, not a week. Shopify is one duplicate check. Bugcrowd is nothing to hunt this week, but it is four filings:
the four Mattermost packages in section 4.5 are ready and unfiled, and they are the largest
unfiled money on this map (corrected 2026-12-06, see 4.5). The list runs in the order I would spend hours, not in the order of what pays most per report.

**1. Patchstack, npm surface.** Five days old, so almost no duplicate history exists on it, and supply-chain reports are not limited to their package list: any npm package with 100,000+ weekly downloads is eligible. Payout tiers map to weekly downloads instead of installs, and the eligibility floor is 100,000 weekly downloads, so the rows that apply start at $1,300 authenticated and $2,600 unauthenticated. That mapping is my reading of the bounty page; the full rules sit on their Discord, which I did not join. Least competition of anything we can reach, and it matches the JavaScript work we already do. First action: read the Bug Bounty Guidelines & Rules and the npm package list, then pick three packages from the auth, MCP and rich-text buckets and audit them locally. Research only until 9 Dec, when the account restriction lifts.

**2. Patchstack, WordPress plugins.** The lane we are already good at. 1,997 of our zero-CVE plugins sit in the 1K-5K install band, which pays $125 for a subscriber-level finding and $250 unauthenticated, and 474 sit at 10K-50K, which pays $300 to $600. Competition is thin in the middle of the leaderboard and concentrated at the top. Corrected on 2026-12-06 after the cross-lane review: `wc-vendors` is a subscriber-level finding, not unauthenticated, so $125 and not $250, and because the vulnerable path loads only for WC Vendors Pro subscribers the band may be set by Pro sales, which are not public. First action: file `wc-vendors` on 9 Dec only if the Pro component can be exercised first, then take the next plugin from the 10K-50K band.

**3. Wordfence, same plugins, different rules.** The payer we can use today: account already exists, no gate, and a Hall of Fame with real awarded amounts from $4,095 to $15,600. It ranks below Patchstack because it pays less for the classes we find fastest, and because its out-of-scope list bars missing authorization, IDOR, CSRF and business logic, which is exactly what our ready finding is. First action: take the five zero-CVE plugins in the 10K-50K band and hunt the High Threat classes only (RCE, auth bypass, arbitrary file upload or delete, privilege escalation), which are in scope at 25 installs even for a Standard researcher.

**4. GitLab.** The largest verified money per report of anything on this map: $7,873,959 paid in total, $682,582 in the last 90 days, average bounty $1,000-$1,370, and a first response time of one hour. It ranks fourth because 5,091 reports arrived in 90 days and the programme is fully picked over, and because our one candidate has been held for days on a design question. First action: settle the design question and file `maven-virtual-registry`, or close it. Do not start a new GitLab hunt this week.

**5. Shopify.** Highest ceiling on the map: $134,797 average for a critical, $1,320,687 paid in 90 days, and the freshest in-scope assets of any programme we hold (Sidekick, shop.com, Shop Minis and help.shop.app all show 0 resolved reports, added 10 Nov 2026). It ranks fifth because we have no candidate, no duplicate check, and the programme takes 11 months and 3 weeks on average to resolve. First action: write the Sidekick duplicate check that does not exist yet.

**6. Bugcrowd: Cloudinary, then Mattermost.** Cloudinary's average payout is the highest per-programme number I read today ($3,750 over the last three months) but its scope panel reads 1 out of 4 where Mattermost's reads a 4 out of 4 scope rating, and the page has not been updated since 27 Jan 2025. Mattermost pays $329.41 on average with 75% of submissions validated within 9 days, which is fast, but its best features need an Enterprise licence we do not have. First action: ~~none this week~~ **corrected 2026-12-06** - file the four Mattermost packages listed
in 4.5, about $900 in total if all four are accepted, with a 9-day median to a decision. Keep the rest
of the lane warm for a release-driven re-open, as the index already says.

Not on the list, deliberately: audit contests (section 5) and everything in sections 6 and 7.

---

## 4. The evidence behind each target

### 4.1 Patchstack (WordPress + JavaScript/npm)

**Payment record.** The programme page carries a full payout table by active installs: 1K+ $125 subscriber / $250 unauthenticated; 5K+ $200 / $400; 10K+ $300 / $600; 50K+ $700 / $1,400; 100K+ $1,300 / $2,600; 500K+ $2,450 / $4,900; 1M+ $3,600 / $7,200; 3M+ $5,040 / $10,800; 5M+ $7,200 / $14,400; 10M+ $12,000 / $24,000; 15M+ and core $16,500 / $33,000. A guaranteed minimum monthly pool of $10,000 is distributed by share of contribution; 1% of contribution is $100, 20% is $2,000. Payouts run by PayPal from $50 to $499 and by bank transfer from $500 up, with fees covered by Patchstack.
Sources: https://patchstack.com/bug-bounty/ (read 2026-12-06); https://patchstack.com/database/leaderboard/december-2026 (read 2026-12-06); https://patchstack.com/database/leaderboard/all (read 2026-12-06).

**What the record shows.** The all-time leaderboard states 16,158 total reports and $457,285 in all-time payouts, which is about $28.30 per report *(estimate)*. The December 2026 leaderboard, five days into the month, shows 189 validated reports, 55 researchers ranked, and a top two who hold 105 of them (AndrewN 62 with a 25.3% rejection rate, Santh 43 with 10.42%). The third place has 12.

**One discrepancy to carry, not resolve.** The December page states $559,435 in all-time payouts; the all-time page states $457,285. Same site, same day. Treat the total as a range until Patchstack explains it, and do not quote either figure as precise.

**Competition, measured.** 55 researchers with at least one validated report in the first five days of December, against 189 reports. Two people take 56% of the validated volume. The middle of that leaderboard is 1 to 12 reports a month. That is a programme where attention is concentrated at the top and thin below it, which is the shape we want: the competition is real but it is not thousands of people.

**Surface.** Free. Every plugin is downloadable from the WordPress.org repository; the lab is local; nothing needs a licence. Our census gives 3,097 plugins with zero published CVEs above 1,000 installs, split by install band as: 1K-5K 1,997; 5K-10K 469; 10K-50K 474; 50K-100K 78; 100K-500K 66; 500K-1M 6; 1M+ 7. 69 of them were added in 2026. Source: `Tawffik/bounty-research`, `census/zero_cve_1k_plus.csv`, read 2026-12-06 through the connected GitHub account.

**The npm surface.** Patchstack extended scope to JavaScript/npm on 1 December 2026. Two report types: package vulnerabilities (a defined list covering Next.js, React, TanStack Start, Express, Hono, Supabase, authentication, databases, MCP and rich-text editors) and supply-chain reports (malicious packages, publishing weaknesses, dependency confusion), where any package with 100,000+ weekly downloads qualifies and the reporter must evidence the download count. It has its own monthly competition and leaderboard, sharing the $10,000 pool during the testing period, with a split planned for January 2027. Source: https://patchstack.com/articles/beyond-wordpress-patchstack-bug-bounty-program-expands-to-javascript-npm/ (published 2026-12-04, read 2026-12-06).

**Our state.** `wc-vendors-mvdp-unauth-order-write` is marked ready to file: gate passed, duplicate check written 2026-12-05, locally reproduced against the free 2.7.4 with a stub standing in for Pro. Two corrections from the cross-lane review, both accepted: the finding needs a self-registering vendor role, so it is subscriber-level and $125 at 3,000 installs rather than $250; and the vulnerable path loads only for WC Vendors Pro subscribers, so the real component was never exercised and the band may be set by Pro sales, which are not public. The Pro diff strengthens the duplicate position (the shipment region is byte-identical in 2.7.4 and CVE-2026-138501 is not that handler) and weakens the oracle position at the same time. The Patchstack account is restricted until 2026-12-09 17:22:47 EET, which is what sets the filing date. I could not find the reason for the restriction in the repo or on the public pages; that is a question for the owner, and it matters because a restriction that is actually a strike changes the value of this whole lane. **Corrected 2026-12-09:** that is not the state. The candidate is closed on the queue's gate refusal
(WF-EX-10, WF-EX-11), the report was never sent (the submit lane stopped with the consent box unticked), and its filing
status in `submissions/_SUBMITTED.md` is `unknown`. The Patchstack restriction is the account's own expiry and lifts
nothing.

**The gate nobody should miss.** You join Patchstack by having one valid report accepted; there is no open signup. So the first accepted report is the entry ticket, and everything after it is the business. That also means the npm surface is only reachable after the WordPress side produces one accepted finding, or after whatever caused the restriction clears.

**First action.** Two tracks in parallel until 9 Dec: read the Bug Bounty Guidelines & Rules and the npm package list (both linked from the programme page, rules partly hosted on their Discord, which I did not join), and prepare `wc-vendors` for filing. On 9 Dec, file it.

**Corrected 2026-12-09:** "On 9 Dec, file it" was wrong and it is the sentence that made 9 December read as a filing
date. The 9 December 17:22:47 EET date is the Patchstack account restriction's own expiry, the account was never
finished, and the candidate is closed on the queue's gate refusal. Nothing is filed on 9 December.

### 4.2 Wordfence Intelligence

**Payment record, with dates.** A Hall of Fame of actually awarded bounties, each with CVE, CVSS and date. The top of it: $15,600 for Elementor Pro unauthenticated arbitrary file upload (CVE-2026-32475, 31 Jul 2026); $8,100 for Forminator (CVE-2025-6463, 30 Jun 2025); $7,800 for Post SMTP (CVE-2025-11833, 31 Oct 2025); $6,436 for Kirki (CVE-2026-8206, 14 May 2026); $5,761 for All-in-One WP Migration (CVE-2026-19949, 31 Aug 2026); $5,500 for LayerSlider (CVE-2024-2879, 29 Apr 2024); $5,200 for UpdraftPlus (CVE-2026-10795, 14 Jun 2026). Rewards run to $31,200 for Standard researchers and $32,760 for the 1337 tier, with a minimum of $5. Source: https://www.wordfence.com/threat-intel/bug-bounty-program/ (read 2026-12-06).

**The monthly bonus is real money too.** $35 for 5 valid submissions in a month, $75 for 10, $200 for 20, $300 for 30, then $600, $1,000 and $1,200 at 40, 50 and 60 with high-threat minimums. Bonuses are not cumulative and are paid on the 1st and 15th, on the same schedule as bounties. Only five vulnerabilities per calendar year count per CWE and authentication combination, which caps the volume play at roughly five repeats of any one class per year.

**Scope, and why it decides the ranking.** High Threat classes (RCE, auth bypass to admin, privilege escalation to admin, arbitrary PHP file upload/read/delete, arbitrary options update) are in scope at 25 active installs for every tier. Stored XSS and SQL injection are in scope at 500 installs. Everything else needs 50,000 installs for a Standard researcher, 10,000 for Resourceful, 500 for 1337. Out of scope, explicitly: CSRF, missing authorization, IDOR, SSRF, open redirect, reflected XSS, all denial of service, business logic including payment and pricing abuse, and anything requiring an administrator, editor, shop manager or contributor role. Pending-triage caps: 10 open reports for Standard, 25 for Resourceful, 50 for 1337.

**Consequence for us.** Our ready finding is a missing-authorization issue on a WooCommerce multivendor plugin. Wordfence's out-of-scope list names missing authorization and IDOR explicitly, so that finding cannot be filed here at any price. The classes we can file here are the High Threat list at 25 installs, which is the least-attended paying surface on this whole map: tiny plugins, high-impact classes, no tier gate.

**Competition.** Wordfence publishes no submission volume, so I cannot measure it the way I measured Patchstack. What the Hall of Fame shows is that every top award sits on a plugin with tens of thousands to millions of installs. The 25-install High Threat carve-out has no visible award history at all. That is not proof of low competition; it is the absence of evidence either way, and it should be treated as an unknown we can cheaply test with one submission.

**Our state.** The owner's own researcher account exists (per `programmes/wordpress-plugins/STATE.md`, read 2026-12-06). No restriction is recorded.

**First action.** Take five plugins from the 10K-50K band in the census with no published CVE and a High Threat surface (file upload handlers, option updates, authentication paths), reproduce locally, file one.

### 4.3 GitLab (HackerOne)

**Payment record, with dates.** $7,873,959 paid in total; $682,582 in the last 90 days; average bounty range $1,000-$1,370; top bounty range $10,000-$36,500; 2,315 reports resolved; 1,379 hackers thanked; 19 assets in scope. Response efficiency 86%, average time to first response 1 hour, average time to bounty 2 months 1 week. The per-severity 90-day averages (last updated 22 Nov 2021, so old): Low $602 across 27.04% of submissions, Medium $1,385 across 46.23%, High $10,589 across 21.38%, Critical $29,685 across 5.34%. Source: https://hackerone.com/gitlab/hacktivity (read 2026-12-06); https://hackerone.com/gitlab (read 2026-12-06).

**Competition, measured.** 5,091 reports received in 90 days against 19 assets, which is 268 reports per asset per quarter. On the first page of Hacktivity I could read 18 reporter handles, and every one of them is a different person (alardi_io $2,450; sunnybounty $11,320; lucasfutures $1,520; go7f0 $1,680; pwn2day $740; harukiya $620; 54v4n7 $460, plus resolved cards with no amount). No single person is farming the front page. The competition here is broad and deep, not concentrated.

**A gate to note.** GitLab requires a past-year Signal of 1.0 or higher, with trial reports allowed below it. That limits how many reports a fresh account can push until signal accrues.

**Surface.** Free to test: GitLab.com accounts and the open-source code are both reachable at no cost, and our candidate is reproducible locally.

**Our state.** `maven-virtual-registry` is drafted and its duplicate check is closed (258 reports, advisories, patch diff, tracker, own record; CVE-2026-112203 and CVE-2026-16545 are the nearest neighbours and differ in mechanism). It is held on one design question: whether the behaviour is a defect or intended. Burned classes, from the duplicate check read today: GraphQL field and scope enforcement and API IDOR; confidential metadata through caches and redaction bypasses; markdown and render XSS with CSP bypasses; denial of service in render and parse paths; account takeover through auth-linking and second factors; bundled-component CVEs.

**First action.** Decide the design question. If the answer is "defect", file. If not, close the folder and stop spending hours here.

### 4.4 Shopify (HackerOne)

**Payment record, with dates.** $10,875,616 paid in total; $1,320,687 in the last 90 days; average bounty range $500-$900; 2,585 reports resolved; 1,233 hackers thanked; 24 assets. Per-severity 90-day averages (rewards summary last updated 10 Feb 2026): Low $605 across 32.92% of submissions, Medium $3,956 across 56.21%, High $24,100 across 8.33%, Critical $134,797 across 2.54%. Bands $500-$1,000 / $1,000-$14,000 / $14,000-$50,000 / $50,000-$200,000. Average time to first response 3 days 9 hours, to triage 3 weeks 8 hours, to bounty 2 weeks, to resolution 11 months 3 weeks. Sources: https://hackerone.com/shopify (read 2026-12-06); https://hackerone.com/shopify/hacktivity (read 2026-12-06); https://hackerone.com/shopify/policy_scopes (read 2026-12-06).

**Fresh surface, verified today.** On the live scope table: Sidekick (added 10 Nov 2026, 0 resolved, Critical max, bounty eligible); shop.com (10 Nov 2026, 0 resolved); shop.app (10 Nov 2026, 65 resolved, 3%); Shop Minis (10 Nov 2026, 0 resolved, Medium max); help.shop.app (10 Nov 2026, 0 resolved, Medium max).

**Competition, measured.** 1,984 reports received in 90 days against 24 assets, 83 reports per asset per quarter. The front page of Hacktivity shows many distinct reporters with mostly small amounts ($50, $500, $550, $1,000) and the occasional large one ($6,350, $132,000). Broad participation, no visible farmer.

**Gates.** Signal requirement of 1.0 past-year, trial reports below it. Average resolution is nearly a year, so this is not a lane for cash flow.

**Our state.** No candidate, no duplicate check. Burned classes from the check read today: permission and scope escalation on staff and app credentials (the most-reported family); XSS on admin, help and marketing surfaces; account takeover through email-verification and confirmation flows; token and HMAC handling; IDOR on merchant and order data.

**First action.** Write the Sidekick duplicate check. It is the only one of the four fresh assets with a Critical ceiling, and it has no duplicate history because nothing has been accepted on it yet.

### 4.5 Bugcrowd: Cloudinary and Mattermost

**Cloudinary.** 217 vulnerabilities rewarded; average payout $3,750 over the last three months; the scope panel shows 1 out of 4 (the same field Mattermost renders as "Scope rating 4 out of 4", which I read as a breadth rating, not a target count); page last updated 27 Jan 2025. In-scope classes are XSS, CSRF, IDOR, injection, authentication, server-side code execution, privilege escalation and significant misconfiguration; external SSRF via the documented fetch feature is out of scope. Source: https://bugcrowd.com/cloudinary (read 2026-12-06).

**What that number does not tell us.** Bugcrowd publishes rewards and average payout but not submissions received, so the average payout cannot be turned into an acceptance rate, and a $3,750 average on a panel that reads 1 out of 4 may mean a handful of large payouts on a very small surface. The page being 22 months stale is also a warning: the programme may be alive but unattended, or dormant.

**Mattermost.** 261 vulnerabilities rewarded; 75% of submissions accepted or rejected within 9 days over the last three months; average payout $329.41; scope rating 4 out of 4; testing ongoing since 6 Nov 2024; last updated 26 Nov 2026. Source: https://bugcrowd.com/engagements/mattermost-mbb-public (read 2026-12-06).

**Our state.** ~~Mattermost is closed on our side: five candidates, all negative, one informational.~~

**Corrected 2026-12-06 against `programmes/mattermost/STATE.md`.** The five-negative pass was a source
and local-lab review that ended 2026-11-30, and it is true of that date only. A second pass on
2026-12-04 audited the Playbooks plugin on `https://bugcrowd-tawfik-2026.cloud.mattermost.com`
(Mattermost Server 12.1.1, Playbooks 2.12.1, two accounts, `tawfiksoliman` system_admin and
`zzmember3` system_user), which is the instance pattern the programme's own accepted-submission cards
name. It produced four reports, all submission-ready and none filed:

| package | report | band | state |
| --- | --- | --- | --- |
| MM1 | `programmes/mattermost/findings/MM-1-webhook-url-from-public-playbook/REPORT.md` | P3, $300 | filed 2026-12-06 on his friend's Bugcrowd account; Not Applicable 2026-12-07 - worth nothing as it stands, and the rebuttal is the only thing that could change that |
| MM2 | `programmes/mattermost/reports/finding-2-private-run-read/REPORT.md` | P3, $300 | ready for the owner's decision |
| MM3 | `programmes/mattermost/reports/finding-3-status-updates-private-run/REPORT.md` | P4, $150 | ready, acceptance risk stated, roughly 60/40 |
| MM4 | `programmes/mattermost/reports/finding-4-file-after-removal/REPORT.md` | P4, $150 | ready, severity arguable |

That is about $900 if all four are accepted, and it is the largest unfiled money on this map. The
Enterprise-licence reason still holds for the rest of the lane: it is why these four are Playbooks
findings on a cloud instance and not server-core findings. One gap worth naming: each package carries
its own duplicate search inside it, but none has a `DUPECHECK.md` file, so the estate's gate does not
count them as ready to file until one is written for each. Cloudinary has 85 recon sheets and no
candidate.

---

## 5. Adjacent opportunities, and why they are not the answer this week

**Audit contests (Cantina, Code4rena, Sherlock).** Real, large, and verifiable money. Cantina reports $57.4M paid out across 8,553 vulnerabilities and 26,807 researchers, with current competitions of $50,000 (Revert v4lend) and $400,000 (Morpho Midnight Adapter, ended 3 Dec 2026). Code4rena's active list shows $22,000 (Monetrix), $135,000 (K2), $101,000 (LayerZero Stellar endpoint) and $65,000 (Chainlink Payment Abstraction). Sherlock lists 302 contests with pools such as 1,388,500 DAI. Sources: https://cantina.xyz/competitions, https://code4rena.com/audits, https://audits.sherlock.xyz/contests (all read 2026-12-06).

Why they are not ranked: the work is smart-contract security, the pools are split among every valid finding in a fixed window, and the competition is 26,807 researchers deep. Nothing in our repo shows a contest submission. This is a track to enter deliberately with study time, not a way to earn next week.

**Immunefi (web3).** The bounty table is published with max bounty, total paid and median resolution time per programme, updated daily with a two-week lag. SSV Network, one of our recon rows, shows a $250,000 max bounty and **Total Paid: Private**, last updated 24/11/2026. "Private" means there is no payment record to read, so SSV cannot sit on the ranked list. Source: https://immunefi.com/bug-bounty/ (read 2026-12-06).

**huntr (AI/ML).** The site now presents itself as a challenge arena: the current headline challenge has a $15,000 pot with 28 days left. The traditional open-source bounty model is reported to have closed to new submissions on 30 June 2026 and locked on 31 July 2026, per a third-party write-up (https://losec.io/blog/the-final-days-of-huntr-oss, read 2026-12-06); I could not confirm that from huntr's own pages, whose FAQ renders as collapsed headings. Treat the closure as second-hand and the arena as a competition, not a bounty programme.

**Algora.** The site that used to list open-source cash bounties now sells recruiting ("Hire frontier & physical AI engineers"). No bounty board was reachable. Excluded: this is lead generation, which is exactly the category the owner asked to keep off the map. Source: https://algora.io (read 2026-12-06).

---

## 6. Unverified: payment not established

These have a programme, sometimes a scope, but no payment record I could read today. They are not ranked, and none of them should get hours until the missing line is filled.

| Programme | What exists | What is missing |
| --- | --- | --- |
| Aiven | 139 recon sheets; HackerOne hacktivity returned HTTP 403 | No readable payout page, no payment record |
| Ably | 81 recon sheets; Bugcrowd page returned empty | Platform and payout unknown |
| Doctolib | 73 recon sheets; no Bugcrowd engagement found | Platform and payout unknown |
| Capital.com | 30 recon sheets | Nothing read |
| Rowi | 15 recon sheets | Nothing read |
| Temu, TikTok, Volkis | 4, 5 and 10 recon sheets | Nothing read |
| Ankr | 135 recon files; audit source only | Not a programme |
| SSV Network (Immunefi) | Max bounty $250,000 | Total paid listed as "Private" |
| Make.com | Self-run programme at bounty@make.com, "no minimum or maximum" | No payout table, no record |
| LiteLLM (HackerOne) | VDP with partial rewards, P0 $1,500-3,000 | Whether the source asset pays at all is unresolved |
| mcp-use | Advisory and CVE only | No money at all: keep off the list, not in it |

The owner's correction applies throughout: an empty payout band in the index means not verified yet, not "does not pay". That is why these sit here rather than in the excluded section.

---

## 7. Excluded, with the reason

| Programme | Reason | Evidence |
| --- | --- | --- |
| **Nextcloud** | Paid bounty programme suspended. The page states plainly that no monetary bounties are paid "due to the large amount of AI-generated illegitimate reports", regardless of severity, while the statistics table still shows $153,513 paid in total and $16,820 in the last 90 days. A programme that reads as a payer and is not is the exact trap this map exists to catch. | https://hackerone.com/nextcloud (read 2026-12-06) |
| **Bitwarden** | All 53 in-scope assets are marked Ineligible for bounty on the live scope table, so the programme is a VDP with reputation only. Worth naming because 122 reports arrived in 90 days and 153 hackers are thanked, which means people are working it for free. | https://hackerone.com/bitwarden/policy_scopes (read 2026-12-06); https://hackerone.com/bitwarden/hacktivity (read 2026-12-06) |
| **Rocket.Chat** | No bounty. The policy talks about "eligibility under our swags", and the statistics table has no bounty figures at all: 30 reports in 90 days, 5 assets. | https://hackerone.com/rocket_chat (read 2026-12-06) |
| **Algora** | Now a recruiting site, no bounty board. Paid in exposure of a different kind. | https://algora.io (read 2026-12-06) |
| **huntr OSS** | Model reportedly closed mid-2026; current site is a paid challenge arena. | https://huntr.com/challenges (read 2026-12-06); secondary write-up cited in section 5 |
| **mcp-use** | Advisory and CVE only, no payment. Our own index already says the only return is an advisory. | `programmes/_INDEX.md`, section 1 |
| **WordPress core (HackerOne)** | Not excluded for dishonesty but for economics: 2,280 reports in 90 days against $25,000-$30,000 paid, an average bounty of $150, and 23 assets. Too many people for too little. | https://hackerone.com/wordpress/hacktivity (read 2026-12-06) |
| **Automattic** | Pays, but nominally: $100-$1,000 per report by severity, average $100-$150, 1,438 reports in 90 days. The effort to reach a WooCommerce or Jetpack bug is worth more at Wordfence or Patchstack, which cover the same code. | https://hackerone.com/automattic (read 2026-12-06) |

---

## 8. What the numbers imply, and where I could be wrong

**The money-per-hour arithmetic, stated so it can be argued with.** Patchstack: $457,285 across 16,158 reports is $28.30 a report; the top December researcher produced 62 validated reports in five days, which at that average is about $350 a day *(estimate, and it ignores zeroday payouts on big installs, which is where the real money in this lane sits)*. GitLab: $682,582 in 90 days against roughly 400 accepted reports implies about $1,700 each *(estimate; HackerOne does not publish the count of paid reports)*. So the lane choice is not about per-unit price. It is about how many valid findings we can produce per hour, and that is the one number we have measured on the WordPress side and nowhere else.

**Where the ranking would change.**

- If the Patchstack restriction turns out to be a strike rather than a cooldown, T1 loses its primary payer and the ranking collapses back to Wordfence plus GitLab. This is the single most load-bearing unknown on the map.
- If the GitLab design question resolves as "defect", one hour there beats a week here, and GitLab should move to first for that week.
- If Wordfence's 25-install High Threat surface turns out to be contested (one submission tests it), its position rises or falls immediately.
- If Cloudinary's page updates and the programme is actually active, its $3,750 average deserves a second look, because a 1-out-of-4 panel with that average is either a trap or an opening.

**What I could not read.** Patchstack's full rules (hosted partly on their Discord, which I did not join). Bugcrowd's submission volumes (not published). HackerOne's Signal mechanics for a brand-new account (policy text only). Wordfence's per-install payout curve (interactive estimator, not readable as text). huntr's own closure announcement. Whether the same vulnerability may be submitted to both Patchstack and Wordfence; that matters for the ready finding and I did not establish it.

**What I did not do.** No accounts created, no requests to any in-scope host, nothing filed, nothing tested, no browser lease taken. Every page above was read through the fetch tool.

---

## 9. Cross-lane check: does the pipeline cut change this map?

A parallel lane diagnosed the Zero Track pipeline and proposed cutting it to four things: the superdrug lanes, bounty-targets, the duplicate-check discipline and the local reproduction tooling. Its core finding is that the promotion gate needs an oracle, oracles come from live execution, live execution waits on the owner's authorisation, and the queue that was meant to ask for that authorisation is the thing being gated. That is a closed loop with no entry, and the diagnosis is right.

**What I endorse, with evidence of my own.** BugBountyCI is 1,246 recon runs and 625 sheets across 12 programmes with no candidate; a line that produces recon instead of findings is not a production line. exposure-intelligence's 85 Cloudinary sheets produced nothing, and my own read today found Cloudinary's programme page stale since 27 Jan 2025, so cutting the pipeline is right on money grounds as well as output grounds. zero-track-harness's own status says no verified improvement. The correction to my #2 entry is accepted and is in section 4.1: subscriber-level, $125, and the component is the premium plugin.

**Where it is wrong.**

1. **It optimises for "filed", and filing mcp-use earns nothing.** mcp-use is an advisory and CVE route with no bounty; our own index says the only return is an advisory. Filing it would satisfy the proposed "submissions filed per week" metric while moving revenue by zero. A metric that a zero-dollar action satisfies is the wrong metric for a money question.
2. **It misses that GitLab can move now.** The claim that mcp-use is the only candidate that can move is wrong. The GitLab report is drafted, duplicate-checked, and its only blocker is a design question, not an external gate or an authorisation. That is a candidate with a $1,000-$2,500 expected payout and one decision standing in front of it.
3. **Keeping superdrug as the surviving production line keeps the lane with the least verified money and the most gated oracle.** I read the Superdrug programme today (https://app.intigriti.com/programs/aswatson/superdrug/detail, 2026-12-06): it gives severity bands by CVSS and a Tier 1 to Tier 5 asset structure, and no amounts I could read. Our index records its payout band as "not recorded in repo". So the lane the cut protects is the one where I cannot state what a finding pays, and where every candidate needs live execution against a third party's production site, which is precisely the authorisation that the closed loop says is missing. Cutting to four things and keeping the most blocked, least-priced one is the cut reproducing the disease.
4. **The 7-day guardrail will fire on external blocks.** wc-vendors is blocked to 9 Dec by the account restriction and would sit ready-to-file for four days by design. A guardrail that cannot tell "blocked outside our control" from "not filed" either forces the abandonment of good work or rewards filing worthless things to keep the light green. It needs a third state: blocked-external, with the blocker named and a date.
5. **It treats "ready-to-file" as if it meant the oracle was met.** For wc-vendors it was not: the vulnerable path loads only for WC Vendors Pro subscribers, the local reproduction used a stub, and real Pro 2.1.0 was never exercised. Pro is a paid plugin, so exercising the real oracle has a licence cost that no one in the cut list has priced. The gate passed on a stub. That is the closed loop again, one level down: the thing we call ready is ready against a stand-in.

**The one thing it should add, and it is the only structural advantage we have.** The closed loop is a property of live-target work. It is not a property of open-source work. A WordPress plugin or an npm package is downloadable and runs on our own machine, so the oracle is free and we mint it ourselves; no authorisation, no third party, no queue. That is why the money lane and the pipeline fix point the same way: cut the live-target tooling, and put the hours into the two lanes whose oracle we own.

**What the money-per-hour becomes under the cut.** With superdrug as the only live production line and WordPress done by hand:

- **Superdrug: zero until the authorisation exists**, and unverified money even then. Not a money lane this week.
- **Hand-run WordPress audits: the only lane that can produce filed work after 9 Dec.** $125-$600 a finding, free oracle, near-zero duplicates. One operator doing hand-run audits realistically produces 2-4 filed reports a month, which is $250-$2,400 plus a share of the $10,000 monthly pool. That is the ceiling the cut leaves us, and it is a labour business, not a pipeline business.
- **npm is the same lane with a better price**: $1,300/$2,600 at the eligibility floor, five days of duplicate history, same free oracle.

So the answer to "which track has the best money-per-hour" does not change, and it gets sharper: **the WordPress/npm package lane, because it is the only lane left after the cut where found can become filed without asking anyone.** What changes is the expectation: under the cut, the honest monthly number is hundreds of dollars, not thousands, until a second operator or a second payer is added.

**What I would change in the cut list.** Keep the local reproduction tooling, and treat it as the oracle for the two lanes that pay rather than as support infrastructure. Move superdrug from "keep" to "keep only with a filing deadline this week", because a lane with unverified money and a gated oracle is the definition of the activity trap the cut is trying to escape. Replace "one open candidate at a time" with "one candidate per payer at a time": Patchstack, Wordfence and GitLab are separate queues with separate clocks, and forcing one global slot would idle two payers to protect one.

---

## 10. Sources, with the date read

All read 2026-12-06 EET unless stated.

- https://patchstack.com/bug-bounty/ - payout table, monthly pool, payout mechanics, join-by-report rule
- https://patchstack.com/database/leaderboard/december-2026 - 189 validated reports, 55 researchers, $10,000 pool, $559,435 all-time figure
- https://patchstack.com/database/leaderboard/all - 16,158 reports, $457,285 all-time payouts, top researchers
- https://patchstack.com/articles/beyond-wordpress-patchstack-bug-bounty-program-expands-to-javascript-npm/ - npm scope from 2026-12-01 (published 2026-12-04)
- https://www.wordfence.com/threat-intel/bug-bounty-program/ - tiers, scope and exclusions, Hall of Fame amounts with dates, monthly bonuses, pending caps
- https://hackerone.com/gitlab - response and bounty timing, severity averages, reward bands
- https://hackerone.com/gitlab/hacktivity - $7,873,959 total, $682,582 in 90 days, 5,091 reports, 2,315 resolved, 1,379 hackers, recent awards with handles
- https://hackerone.com/shopify - timing, severity averages, bands
- https://hackerone.com/shopify/hacktivity - $10,875,616 total, $1,320,687 in 90 days, 1,984 reports, 2,585 resolved
- https://hackerone.com/shopify/policy_scopes - fresh assets with resolved counts and 10 Nov 2026 dates
- https://hackerone.com/automattic - nominal reward table, $270,000+ total, 1,438 reports in 90 days
- https://hackerone.com/wordpress/hacktivity - $210,000+ total, $25,000-30,000 in 90 days, 2,280 reports, average $150
- https://hackerone.com/nextcloud - suspension of monetary bounties, historical totals
- https://hackerone.com/rocket_chat - swag-only policy, 30 reports in 90 days
- https://hackerone.com/bitwarden/policy_scopes - 53 assets, all Ineligible for bounty
- https://hackerone.com/bitwarden/hacktivity - 122 reports in 90 days, 111 resolved, 153 hackers thanked, no bounty figures
- https://bugcrowd.com/engagements/mattermost-mbb-public - 261 rewarded, $329.41 average, 75% within 9 days
- https://bugcrowd.com/cloudinary - 217 rewarded, $3,750 average, scope 1 of 4, last updated 27 Jan 2025
- https://cantina.xyz/competitions - $57.4M paid, 26,807 researchers, current pools
- https://code4rena.com/audits - active contest pools
- https://audits.sherlock.xyz/contests - 302 contests, pool sizes
- https://immunefi.com/bug-bounty/ - SSV max bounty $250,000, total paid "Private"
- https://huntr.com/challenges - $15,000 pot challenge
- https://losec.io/blog/the-final-days-of-huntr-oss - secondary account of the huntr OSS shutdown
- https://algora.io - recruiting site, no bounty board
- https://app.intigriti.com/programs/aswatson/superdrug/detail - Superdrug severity bands and Tier 1-5 structure, no readable amounts
- `Tawffik/bounty-targets`, `programmes/_INDEX.md` - 21 programmes, money facts, work state (read via the connected GitHub account)
- `Tawffik/bounty-research`, `census/zero_cve_1k_plus.csv` - 3,097 zero-CVE plugins, install band distribution computed here
- Owner-attached dossiers and duplicate checks: shopify, gitlab, mattermost, automattic, wordpress-plugins (read from /downloads/)
