# Composite ranking of the radar board, 2026-12-09

**What this is.** A second reading of the same ten programmes `radar/BOARD.md` puts at the top, scored on four
dimensions at once and added up, so the answer to "which one is the best bet" is a total and not a single column.
Every figure carries the page it came from and the date that page was read.

**What it is not.** Not a finding, not an authorisation, and not a change to the board. `radar/BOARD.md` and
`radar/radar_board.py` are untouched by this file. It also does not replace `_shared/SCORING-METHOD.md`, which
scores a single candidate on six parts; this scores ten programmes against each other on four.

**The ten.** `radar/BOARD.md` at head ranks 30 rows. This takes rows 1-10 in the board's own order. The three
owner-refused rows (Aiven, GitLab, WordPress plugins) and the one named-not-ranked row (Automattic) are printed
on the board's face and are not in the queue, so they are not scored here.

## The weights, in one line, so they can be argued with

**Payout 40, competition 25, responsiveness 20, eligibility 15; each dimension scored 0-10 and multiplied, so the
total is out of 100; a published payee or country bar vetoes the row to zero whatever else it scores.**

Why those numbers: payout is weighted highest because it is the only dimension that ends in money reaching him;
competition next because a duplicate is the most common way a good finding pays nothing; responsiveness third
because a programme that answers is the difference between a week spent and a week lost; eligibility lowest
because it is also a gate, and a gate does not need a large weight to do its work. If he disagrees with the
split, the four dimension scores stand on their own and can be re-added under any weights he prefers.

## The scales

| Dimension | 10 | 8 | 6 | 4 | 2 | 0 | No published data |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Payout, realistic ceiling for a web or API finding, ordinary band | $20,000 and up | $10,000-19,999 | $4,000-9,999 | $1,000-3,999 | $300-999 | no web or API asset in scope, so a ceiling of $0 for the class | scored at the midpoint, marked `?` |
| Competition | under 150 reports | 150-400 | 400-700 | 700-1,200 | over 1,200 | - | scored at the midpoint, marked `?` |
| Responsiveness | first response under 1 day | under 3 days | under 1 week | under 2 weeks | slower than 2 weeks | - | scored at the midpoint, marked `?` |
| Eligibility for an Egypt resident | documented route, no extra rail | - | - | KYC-heavy or token-only payout | - | country barred, or a payee status he cannot meet | scored at the midpoint, marked `?` |

Two adjustments, both stated so they can be removed:

- **Competition, recent rate.** Reports in the last week subtract: 3-9 reports, minus 1; 10 or more, minus 2. A
  quiet programme is worth more than its lifetime count suggests.
- **Competition, prior art.** A published list a lane can read before spending a day adds 2 (published known
  issues, an audit list, attributable report rows). Nothing visible subtracts 1, because a duplicate is more
  likely when nobody can see what has already been reported.

**Unknown is scored at the midpoint of its dimension, not at zero and not at a guess.** Every `?` in the table is
a midpoint. Where a programme carries two of them, its total is a ceiling case rather than a settled position,
and the sensitivity paragraph below shows what happens when unknowns are counted as nothing instead.

## The table

| # | programme | platform | payout ceiling, web or API finding, ordinary band | in USD | Payout | Competition | Responsiveness | Eligibility | Total | unknown dims |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Doctolib | YesWeHack | EUR 20,000 Critical, the Medium-asset row | $21,722 | 10 | 1 | 10 | 7 | **73.0** | 0 |
| 2 | Ankr | Immunefi | $10,000 Critical for websites and applications | $10,000 | 8 | 7 `?` | 5 `?` | 8 | **71.5** | 2 |
| 3 | OVHcloud | YesWeHack | EUR 12,500 Critical, the High-asset-value row | $13,577 | 8 | 0 | 8 | 7 | **58.5** | 0 |
| 4 | Marionnaud | Intigriti | not published per severity; $720 average paid | - | 5 `?` | 3 | 8 | 7 | **54.0** | 1 |
| 5 | A.S. Watson | Intigriti | not published per severity; $840 average paid | - | 5 `?` | 2 | 8 | 7 | **51.5** | 1 |
| 6 | LiteLLM | HackerOne VDP form | $1,500, top of P1 | $1,500 | 4 | 5 `?` | 5 `?` | 7 | **49.0** | 2 |
| 7 | Mattermost MBB Public | Bugcrowd | $2,000 P1 | $2,000 | 4 | 4 | 5 | 7 | **46.5** | 0 |
| 8 | Volkis | own programme | A$1,337, top of P1 | $879 | 2 | 4 `?` | 5 `?` | 10 | **43.0** | 2 |
| 9 | ROWI | Standoff 365 | RUB 100,000 Critical | $1,197 | 4 | 5 | 6 | 1 **VETO** | **0** (raw 42.0) | 0 |
| 10 | SSV Network | Immunefi | none: no web or API asset in scope | $0 | 0 | 7 | 5 `?` | 4 | **33.5** | 1 |

Currency conversions at the rate read 2026-12-09 from `open.er-api.com/v6/latest/USD`: EUR 0.920685, AUD
1.521058, RUB 83.544288 per USD. Converting is this file's own arithmetic, not the programmes' words, which is
why the native figure is printed beside it.

## The dimension evidence, row by row

| programme | Payout: the band and why that is the realistic ceiling | Competition: what is published, and whether prior art is visible | Responsiveness: what is published | Eligibility for him |
| --- | --- | --- | --- | --- |
| Doctolib | Grid row "Medium" asset value reads Low EUR 0, Medium EUR 0, High EUR 4,000, Critical EUR 20,000. The EUR 50,000 card is the special-scenario band ("game over", "One shot") and the page says so: "50 000 EUR (instead of 20 000 EUR)". EUR 20,000 is the ordinary ceiling. Read 2026-12-09 | Hacktivity panel: 1,866 reports, 2 in the last week. No attributable report rows: the programme's own activity tab shows only its Hall of Fame, so no class-level prior art is visible. Count visible, prior art not | "1st response < 1 day" | YesWeHack pays by bank transfer through MangoPay, whose country table lists Egypt under "No restrictions"; KYC-verified profile, SCA and a billing mandate first; paid in EUR. Read 2026-12-06 |
| OVHcloud | High-asset-value row (api.ovh.com, www.ovh.com): EUR 100 / 300 / 1,000 / 12,500. The page's own "Max reward" reads EUR 12,500. The Low-value row (*.soyoustart.com) is EUR 3,000, so 12,500 is the ordinary ceiling for its main assets. Read 2026-12-09 | Hacktivity panel: 1,867 reports, 4 in the last day, 12 in the last week, 16 this month. The busiest of the ten. No attributable report rows | "1st response < 3 days"; the page also commits to progress updates at least every five working days | Same YesWeHack route as Doctolib. Read 2026-12-06 |
| ROWI | Critical RUB 100,000 (range 50,000-100,000), High 50,000, Medium 15,000, Low 5,000. Read 2026-12-09 | 225 submitted, 7 accepted, page stats read 2026-12-06. No report rows published; the page today reads "Not enough reviews" for a programme rating. Prior art not visible | The FAQ says reports are reviewed internally and "we try to process within two weeks"; the measured figures read 2026-12-06 are average response 6.6 days, average time 7.7 days, last 90 days | **Veto.** The page's own banner: "Rewards are paid to individual entrepreneurs and self-employed persons." No documented route for an Egypt resident, and payment is in roubles. Read 2026-12-09 |
| Volkis | P1 A$512-1,337, P2 A$256-512, P3 swag. Rewards are in Australian dollars. Read 2026-12-09 | No report counts published and no platform to publish them. Nothing visible either way | Nothing published. The 60-day fix commitment is a fix time, not a triage time, so it is not scored as responsiveness | Pays internationally by bank transfer, Wise, PayPal or crypto; no KYC published. The cleanest rail of the ten |
| Ankr | Websites and Applications: Critical up to $10,000, High $5,000, Medium $2,000. The $500,000 headline is the smart-contract band and is not reachable by a web or API finding. Read 2026-12-09 | Immunefi publishes no report counts. Prior art partly visible: the page names the audit reports at ankr.com that are excluded from reward, so a lane can read what is already documented | Nothing published on the page: no triage time, no first-response figure | No KYC required for payout; paid in ANKR, USDT or USDC. Immunefi's own Terms of Use list the Prohibited Jurisdictions (Belarus, Burma, Cuba, DRC, Iran, Liberia, North Korea, Sudan, Syria, Zimbabwe); Egypt is not among them. Read 2026-12-09 |
| Mattermost MBB Public | P1 $2,000 / P2 $750 / P3 $300 / P4 $150 for core components and bundled plugins. Read 2026-12-09 | 261 vulnerabilities rewarded, page read 2026-12-09. Submissions received are not published; Bugcrowd discloses no report details, so prior art is not visible | "Validation within 8 days: 75% of submissions are accepted or rejected within 8 days in last 3 months" | Bugcrowd pays by SWIFT or PayPal; the PayPal-Egypt route needs a linked US bank account or Visa credit card, and a W-8BEN is required. Documented, with a condition. Read 2026-12-06 |
| SSV Network | **No web or API asset in scope.** The scope tab is two smart contracts plus the Primacy of Impact placeholder, so the ceiling for the class he works is $0 whatever the contract band says ($250,000 max, $50,000 floor). Read 2026-12-09 | No report counts. Prior art is unusually visible for a contract programme: seven accepted known issues are published with dates, and two Quantstamp audits are named and excluded | Nothing published | KYC required: government identification document and proof of address before payment; paid in SSV tokens by the Grants Committee. Read 2026-12-09 |
| LiteLLM | P1 unauthenticated proxy access $500-1,500 is the realistic ceiling; P0 $1,500-3,000 needs a compromise of BerriAI's own CI/CD, which is out of reach, and P2 pays nothing by the policy's own words. Read 2026-12-09 | No public programme page and no counts; the VDP form routes to HackerOne triage. Three "known non-issues" are published, so partial visibility | Nothing published | HackerOne pays by USDC from $15 with no bank, after a Veriff ID check and a W-8BEN. Read 2026-12-06 |
| A.S. Watson | Per-severity tier table with min/max columns that do not render without signing in, so the ceiling is unknown. The platform's own figures: $103,295 paid, 120 accepted, average $840. Read 2026-12-09 | 868 submissions received, 120 accepted, page read 2026-12-09. Intigriti discloses no report details, so prior art is not visible | Validation times published: Exceptional 3 working days, Critical 3, High 7, Medium 15, Low 15 | Intigriti pays by Payoneer (or wire), after an Onfido ID check. Read 2026-12-06 |
| Marionnaud | Same per-severity table, no rendered figures, so the ceiling is unknown. Platform figures: $11,519 paid, 16 accepted, average $720. Read 2026-12-09 | 550 submissions received, 16 accepted. Prior art not visible | Same validation table, plus a measured "avg. time first response < 1 week" | Same Intigriti route. Read 2026-12-06 |

## The best of the ten

**Doctolib.** It wins on the two dimensions that decide whether a month of work becomes money, and it wins them
outright rather than by default: the highest realistic ceiling of the ten at EUR 20,000 for a Critical on the
ordinary Medium-asset scope, and the fastest published first response at under one day, which is the only
sub-day figure on the board. Both are fully evidenced, so its total carries no midpoint: every one of its four
scores rests on a page read today. Its weakness is the one the board cannot show: 1,866 reports is the second
heaviest history of the ten, and nothing about the programme's prior art is publicly attributable, so the dupe
risk is real and unmeasurable. That is the trade he is taking, and it is a better trade than any other row
offers, because a programme that answers in a day tells him quickly when he has lost.

## The runner-up, and the case for it

**Ankr**, on 71.5, and the case is narrow but real: no KYC on payout, crypto settlement to a wallet he can hold
from Egypt, Egypt absent from Immunefi's own prohibited-jurisdiction list, and a web/app Critical band of
$10,000 that is a live ceiling rather than a headline. It is also the only row here whose prior art a lane can
actually read before spending a day, because the excluded audit reports are named. The honest caveat is that
Ankr holds second place on two midpoints, not on two facts: Immunefi publishes no report counts and no triage
time, so competition and responsiveness are both unknown and both scored at the midpoint. Count those two as
nothing instead and Ankr falls to 44, behind OVHcloud on 58.5. So the runner-up slot is contested: **Ankr if
unknowns are given the benefit of the doubt, OVHcloud if they are not**, and OVHcloud's case is that it is the
only other row with no midpoint at all: EUR 12,500, under three days to first response, a real API surface on
api.ovh.com. OVHcloud's problem is the opposite of Ankr's: its competition score is zero, 1,867 reports and 12 in
the last week, the most crowded programme of the ten.

## Where this order and the board's order disagree, and why

| programme | board position | composite | the reason for the gap |
| --- | --- | --- | --- |
| SSV Network | 7 | 10 | The board ranks a band, and its band is the largest on the page. For a web or API finding the programme has no in-scope asset at all, so the money is unreachable by the work he does |
| Ankr | 5 | 2 | The board reads the $500,000 headline. A web or API finding caps at $10,000, and the row still climbs because its eligibility is the best of the paying rows |
| ROWI | 3 | 9, vetoed | The board ranks the rouble band. The programme pays only individual entrepreneurs and self-employed persons, which is a payee bar before any finding exists |
| Marionnaud, A.S. Watson | 10, 9 | 4, 5 | The board marks both "no figure stated" and places them low. Both publish a real average paid and a real validation time, so they are not empty rows, only rows with an unpublished ceiling |
| LiteLLM, Mattermost, Volkis | 8, 6, 4 | 6, 7, 8 | All three have small ceilings and all three are cheap to reach. They fall to the middle, which is where a small certain payout belongs |

The plain statement the brief asked for: **the top of the board is also the best combined score, so there is no
upset at the top.** The finding is one row down and further: the board's order is not the money order. Its
number three is vetoed, its number seven cannot pay for the class of work it ranks, and its number five pays a
fiftieth of what the board's cell suggests for a web finding.

## What is unknown, and what would settle each

| Unknown | Rows affected | What would settle it |
| --- | --- | --- |
| Report counts on Immunefi and on a VDP with no public page | Ankr, SSV, LiteLLM | nothing public: Immunefi does not publish per-programme counts. Treat as permanently unknown and say so |
| Published triage or first-response time on Immunefi, on Volkis and on the LiteLLM VDP | Ankr, SSV, LiteLLM, Volkis | a first report's own timestamps, once one exists. Until then this dimension cannot be measured for these rows |
| Per-severity payout ceiling at Intigriti without signing in | A.S. Watson, Marionnaud | the tier min/max columns on the programme page once signed in, or a first accepted report |
| Whether an Egyptian resident can be paid by Standoff 365 | ROWI | one question to bug-hunters@tbank.ru. Until answered the row stays vetoed |
| Whether Bugcrowd's PayPal leg clears an Egyptian Visa credit card | Mattermost | the test transfer `_shared/MONEY-RAIL.md` already lists as outstanding |

## Sources, all read for this file

| Page | Read | What it supplied |
| --- | --- | --- |
| https://yeswehack.com/programs/doctolib-public-bug-bounty-program | 2026-12-09 | reward grid and both bands, Hacktivity counts, first response |
| https://yeswehack.com/programs/ovh | 2026-12-09 | both asset-value rows, Max reward, Hacktivity counts, first response |
| https://bugbounty.standoff365.com/en-US/programs/rowi/ | 2026-12-09 | rouble bands, the payee banner, the two-week answer aim |
| https://www.volkis.com.au/vulnerability-disclosure/ | 2026-12-09 | P1-P5 bands, AUD, payout rails, absence of a KYC condition |
| https://immunefi.com/bug-bounty/ankr/ | 2026-12-09 | smart-contract and websites-and-applications bands, no-KYC statement, audit exclusion |
| https://immunefi.com/bug-bounty/ssvnetwork/ | 2026-12-09 | contract-only scope, KYC requirement, known-issues table, token settlement |
| https://bugcrowd.com/engagements/mattermost-mbb-public | 2026-12-09 | P1-P4 grid, 261 vulnerabilities rewarded, validation within 8 days, average payout |
| https://security.litellm.ai/vdp | 2026-12-09 | P0-P2 classes and amounts, eligibility sentence, known non-issues |
| https://app.intigriti.com/programs/aswatson/watsons/detail | 2026-12-09 | submissions, accepted, average and total paid, validation times |
| https://app.intigriti.com/programs/aswatson/marionnaud/detail | 2026-12-09 | submissions, accepted, average and total paid, validation times, first response |
| https://immunefi.com/terms-of-use/ | 2026-12-09 | the Prohibited Jurisdictions list |
| https://immunefi.com/rules/ | 2026-12-09 | the KYC obligation for payment |
| https://open.er-api.com/v6/latest/USD | 2026-12-09 | the three conversion rates |
| `_shared/MONEY-RAIL.md` | 2026-12-06 | the Egypt payout route per platform: HackerOne, Bugcrowd, Intigriti, YesWeHack |
| `programmes/rowi/READINESS.md` | 2026-12-06 | 225 submitted, 7 accepted, 6.6-day response, 7.7-day resolution |
| `programmes/*/scope.md`, `SCOPE.md` | 2026-12-09 | the scope and policy facts the board's cells were built from |
| `radar/BOARD.md` at head | 2026-12-09 | the ten rows, their order, and the four excluded programmes |

The four payout-route rows carry a 2026-12-06 date because that is when `_shared/MONEY-RAIL.md` was read. Three
days old is old enough to say so rather than print today's date beside someone else's read.

## What a row here does not say

It does not say a finding exists, that a class is in scope on the programme's exclusions, or that a lane can
reach the surface. Those are the gates a lane still has to pass, and this file names the dimension it could not
answer rather than filling it.
