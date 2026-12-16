# Scoring method for the target list

Lane: the scorer. Owner: this file is the method the ranked list is built with, so a score can be checked rather than argued with.

## The gap I named

The six-part score had no anchors. "Out of 100 across six parts" with no definition of what earns 15 rather than 8 means two candidates can be scored by the same person on different nights and come out differently, and nobody reading the table can see why. That is the exact failure the owner described: a list that looks like a judgement but cannot be checked.

Closing it exposed a second hole, reported separately below: monitorability, one of the owner's four filter requirements, has no home in the six parts.

## Anchors

Each part scores against fixed anchors. A part with no evidence is not scored as zero; it is scored at the midpoint and marked UNVERIFIED, with the line that would confirm it.

### 1. Payment evidence (25)

| Score | Anchor |
|---|---|
| 25 | Live total paid published, plus a recorded average or maximum actually paid, and the average is not trivial (roughly $300 or more per accepted report, or a total of $30k or more) |
| 20 | Recorded average or maximum actually paid, no total published |
| 14 | Reward grid published and at least one paid figure visible, but nothing on totals |
| 7 | Reward grid or advertised cap only, no evidence any money moved |
| 3 | Credits, swag or points only |
| 0 | No reward, or a reward that costs the researcher to claim (paid submission credits) |

UNCONFIRMED: 12 (middle of the band), marked, with what would confirm it: a recorded payout on the programme page, a disclosed report with a bounty, or a researcher saying they were paid.

### 2. Competition (20)

| Score | Anchor |
|---|---|
| 20 | Under 150 reports received and 2 or fewer in the last week |
| 16 | 150 to 400 reports |
| 12 | 400 to 700 |
| 8 | 700 to 1,200 |
| 4 | Over 1,200 |
| -2 | More than 10 reports in the last week |
| -1 | The same handful of names on both the recent contributors and the leaderboard (a closed circle) |

Where a platform hides reports received, use accepted submissions and the acceptance rate to estimate, and mark the estimate as an estimate.

### 3. Reachability from Egypt without a card (20)

| Score | Anchor |
|---|---|
| 20 | Free public programme, free account, self-registration, no card, no identity documents, Egypt not on any barred list |
| 14 | Free but needs a working account on the product (self-signup, free plan, test credit) |
| 8 | Needs a real customer account in the vendor's market, or an invite we do not hold |
| 4 | Needs a card, a paid plan or paid submission credits |
| 0 | Needs residency, tax identity or documents we cannot produce, or the country is barred |

This part also acts as a gate. A candidate scoring well on money and 8 or below here goes in the separate call-out whatever its total, because that is the class that costs a week.

### 4. Scope quality (15)

| Score | Anchor |
|---|---|
| 15 | 5 or more in-scope web or API assets with a real auth surface, wildcards or API docs, and a stated focus area |
| 11 | 3 or 4 such assets |
| 7 | 1 or 2, or mostly mobile apps with no web surface |
| 3 | A single marketing site |
| -2 | Most of the listed surface is marked no bounty |

### 5. Surface freshness (10)

Two axes, both dated, and the part scores the higher of the two. Record both: age answers whether the surface is
still unpicked, change answers whether there is new code on it.

**5a. Programme age, from the first-seen date.**

| Score | Anchor |
|---|---|
| 10 | First seen by us 90 days ago or less |
| 8 | 91 to 365 days |
| 4 | More than 365 days |
| 5 | Not known yet, marked UNVERIFIED, with the line that would give it: the programme's launch announcement, its first disclosed report, or the platform's joined date |

**5b. Change since we last looked.**

| Score | Anchor |
|---|---|
| 10 | Terms or scope changed in the last 3 months, with assets added |
| 7 | Changed in the last 6 months |
| 4 | Changed in the last 12 months |
| 2 | Nothing added in 12 months |
| 5 | Not checked yet, marked UNVERIFIED, with the date on the page as the confirming line |

> **Why age is scored and not a tiebreaker.** Every published account of a first accepted report is a
> target-selection story: one app you can map in an afternoon, roles to test across, and a programme new enough
> that nobody has picked the surface over. A new programme is the one window where a hunter with no reputation
> is not queuing behind thousands of identical pipelines. So a programme two weeks old that pays $2,000 outranks
> one four years old that pays $7,000. Do not fix this back toward payout.
>
> **Freshness does not override reachability.** A brand-new programme we cannot get into is worth nothing. The
> reachability gate in the next section is applied first, and freshness ranks only what survived it.

### 6. Reputation (10)

| Score | Anchor |
|---|---|
| 10 | Independent positive mentions about payment or triage in the last year, no complaints |
| 7 | Searched and found nothing either way (programme pages, platform marketing and stat mirrors do not count as independent) |
| 4 | Mixed: slow payment, downgrades, duplicate disputes |
| 0 | Credible reports of non-payment or bait and switch |
| 5 | Not searched yet, marked UNVERIFIED |

Every reputation score records where it looked. A vendor case study or an aggregator that copies programme data is not evidence.

## Monitorability gate

The owner's filter has four parts and the six scoring parts cover three. Monitorability (a new asset reaches us) is not one of them, so it is a gate, not points:

- PASS: the scope list is visible without signing in, and the programme publishes a change history or an updated date we can diff.
- FAIL: scope is only visible inside an account, or the programme has no change history and no updated date.

A FAIL drops the candidate one tier and is stated in its row. It does not zero the score.

## Filter order, then tiers

The order is fixed, and it is not the order of the totals.

1. **Reachability gate.** Part 3 is a gate before it is a score. Anything at 8 or below leaves the ranked list and
   goes in the call-out, whatever its total. A fresh programme we cannot reach is a call-out, not a rank.
2. **Freshness, among the reachable.** Part 5 sets the order of what is left, before payment evidence is looked at.
3. **Payment evidence, then the rest.** Parts 1, 2, 4 and 6 order candidates that are equally fresh.

## Tiers

Tier 1, confirmed payers, first. Tier 2, UNCONFIRMED payment, after. No cross-tier leapfrog, whatever the total. The list is therefore not in pure score order, and the header of the delivered list says so.

**One exception, because a new programme cannot have a payment history.** A candidate 90 days old or less that scores 7 or more on payment evidence - a published reward grid, no proof anyone was paid - sits at the top of the list, above Tier 1, and its row says NEW. Below 7 it stays in its tier. Freshness beats the size of a payout; it does not beat the question of whether anyone pays at all.

Ties break toward the candidate we can start today without spending.

## Calibration run, five candidates I already had data for

Run 2026-12-06 to test whether the anchors produce a defensible order. Scores are the sum of the six parts.

| Candidate | Pays | Comp | Reach | Scope | Fresh | Rep | Total | Tier |
|---|---|---|---|---|---|---|---|---|
| InnoGames (Intigriti) | 25 | 8 | 20 | 15 | 5 | 7 | 80 | 1 |
| SimScale (Intigriti) | 25 | 16 | 20 | 5 | 5 | 7 | 78 | 1 |
| PDQ.com (Intigriti) | 25 | 12 | 14 | 11 | 5 | 7 | 74 | 1 |
| Cloudways by DigitalOcean (Intigriti) | 25 | 8 | 8 | 15 | 5 | 7 | 68 | 1 |
| Ooredoo QPSC (YesWeHack) | 18 | 6 | 8 | 15 | 2 | 7 | 56 | 1 |

Evidence behind each score, all read 2026-12-06:

- InnoGames: 888 submissions, 173 accepted, average EUR 482, total EUR 80,455. Five assets (backend plus four games). Self-registration in the games with 250,000 diamonds of test credit. No card.
- SimScale: 53 accepted, average EUR 748, total EUR 45,575. Submissions received shown as N/A, so the competition score is an estimate from accepted volume. Only the API and the platform pay; forum and website are marked no bounty.
- PDQ.com: 662 submissions, 121 accepted, average EUR 459, total EUR 56,375, first response under 4 days. Four in-scope URLs (auth2, library, portal, app). Needs an account on the portal to test properly, which is why reachability is 14 not 20. Programme bars residents of US sanctions-list countries; Egypt is not on that list.
- Cloudways: 904 submissions, 95 accepted, average $610, total $58,522. Six assets including api and platform. Reachability 8 because testing needs a Cloudways account and the programme forbids hosting real sites on it, so a free trial has to be confirmed before we rely on it.
- Ooredoo: average $499.74 paid, maximum $15,000 paid, 872 reports, 17 last week, first response under 1 day. Five scopes. Last update on the page 2025-03-04, so freshness 2. Reachability 8 because the scope is the Qatar customer portal and app, which needs a Qatari subscriber account to test with any depth.

Reputation: five searches, one per candidate, found nothing independent either way. The only results were the programme pages, a YesWeHack customer story about Ooredoo (vendor marketing), and huntdeck.io, which mirrors programme data. All five score 7.

## What closing the gap changed

- Ooredoo looked like the strongest candidate on the numbers alone: the highest maximum paid of the five, the fastest first response, a real average. It finishes last, because it needs a Qatari subscriber account and its terms have not changed in 21 months. Without anchors, a list ordered by "money" would have put it first.
- Cloudways looked second best by total paid. It finishes fourth, because 904 submissions and an account requirement outweigh the $58,522.
- InnoGames and SimScale, which carry no headline cap and would be easy to skip, come out on top: both pay well per accepted report, and both can be tested tonight from a free account.
- The ordering now moves on evidence, not on the advertised maximum, which was the owner's complaint about the old list.

## Open points

1. Monitorability is a gate here because the six approved parts do not include it. Confirm or overrule.
2. Freshness and reputation are UNVERIFIED (midpoint 5) for four of the five above, because I read programme pages only. When real candidate tables arrive I run one reputation query and read one updated date per candidate, and both parts stop being midpoints.
3. Competition on Intigriti cannot use reports received when the page shows N/A. The estimate from accepted submissions is marked as an estimate rather than presented as a count.
