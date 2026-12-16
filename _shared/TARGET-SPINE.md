# Target spine

**Rejected by him on 2026-12-06 at 02:31** (voice note 66038347). The ten were drawn from the same 22 programmes already in this repo, which is rearranging rather than choosing; his words are that the targets are bad and that better ones sit on small platforms, in self-hosted programmes and on surfaces nobody has worked. This file is being replaced by a list chosen on reachability, thin coverage and evidence of payment, not on advertised size. Until that lands, treat every row below as rejected rather than current.

Written 2026-12-06. This is the one living list of the ten targets we work. It is the ten we work, not a map of the world, and everything else on the board either feeds one of these rows or is not work. The ten are current work, chosen by decision, and they change by decision: a better target is not forbidden. The failure is abandoning a half-finished target, not adding a good one. A target leaves the list when it is closed with a written negative result, or when it stops paying. Ten is a starting frame for a month or two, not a rule, and a fresh target that lands in front of us is not refused. Figures are from each programme's own page on the date shown. Where something was not checked, the row says UNCONFIRMED.

## How to think about picking a target

Ask three plain questions and write the answer in one or two lines: does it actually pay (the real paid count and average, not the advertised cap), is it crowded, and what do researchers say about it. Then add the scope, the classes we would bring, and whether we can watch it for new endpoints, subdomains or services. The order below is a first guess from those answers, not a scoreboard, and the rows are an example of the thinking. Monitoring state is `not instrumented` for every row today. "Monitoring" below says CONFIRMED when the source was opened and UNCONFIRMED when it is only expected from the asset type. Certificate and DNS watching (crt.sh) works for any wildcard scope. Before a finding gets more than its first hour of work it needs a DUPECHECK (see DUP-PLAN).

## 1. GitLab
- Scope: HackerOne, https://hackerone.com/gitlab
- Does it pay: yes. $7,873,959 paid in total, 2,315 resolved, $682,582 in the last 90 days, page average range $1,000-$1,370 (page, 2026-12-05). First response 1 hour, bounty about 2 months.
- Crowded: very. 5,091 reports in 90 days (about $134 paid per report received, my arithmetic). A 2026-08-24 Reddit thread: a month on GitLab.com found nothing, and replies say crowded programmes are a poor place to learn (https://www.reddit.com/r/bugbounty/comments/1vwvbgp/gitlabcom_vs_selfmanaged_for_bug_bounty_hunting/).
- Researchers say: no non-payment complaint found. A 2026-06-21 reply recommends it for access-control work (https://www.reddit.com/r/cybersources/comments/1uazwcd/hackerone_wide_scope_program_recommendation/). Read 2026-12-06.
- Classes: authorization and access control, SSRF, injection, CI and runner paths, import and export.
- Monitoring: scope page diff CONFIRMED possible. Release notes, public issue tracker, advisories UNCONFIRMED.
- Proved so far: none.

## 2. Shopify
- Scope: HackerOne, https://hackerone.com/shopify
- Does it pay: yes, the most of any row. $10,875,616 total, 2,585 resolved, $1,320,687 in the last 90 days, page average range $500-$900 (page, 2026-12-05). About $666 paid per report received (my arithmetic). Slow: triage 3 weeks, resolution about 11 months.
- Crowded: 1,984 reports in 90 days. Saturation by class UNCONFIRMED.
- Researchers say: negative. 2026-03-23: bounties came in 15 and 47 days, both downgraded, three valid bugs unpaid, long silence after a retest, one says they put it on their avoid list (https://www.reddit.com/r/bugbounty/comments/1s1qo38/experiences_with_shopify_on_h1/). 2024-12-11: access-control reports closed as intended behaviour, but "they did payout" (https://www.reddit.com/r/bugbounty/comments/1hbxp87/any_researcher_who_found_bugs_in_shopify/). Read 2026-12-06.
- Classes: access control and IDOR across shops and staff, auth bypass, anything on core assets (non-core impact is capped).
- Monitoring: scope page lists 34 asset rows, diff CONFIRMED possible. Changelog and advisories UNCONFIRMED.
- Proved so far: none.

## 3. Aiven
- Scope: Bugcrowd, https://bugcrowd.com/engagements/aiven-mbb-og (the HackerOne programme is paused).
- Does it pay: yes. 173 rewarded, average $4,469.20 over 3 months (page, 2026-12-06). Validation about 5 days, but payment takes 8 to 10 weeks (announcement 2026-09-28).
- Crowded: UNCONFIRMED. The page shows rewards, not submissions.
- Researchers say: UNCONFIRMED. A Reddit and X search (2026-12-06) found only customer posts about the service. No chatter is not good news.
- Classes: cross-client data access, orchestration-plane pivots, RCE on services not meant for it, console and API access control. Kafka Connect and Grafana RCE are already disclosed.
- Monitoring: Bugcrowd page and its announcements CONFIRMED. GitHub orgs Aiven-Open and Aiven UNCONFIRMED.
- Proved so far: none.

## 4. Wordfence Intelligence (WordPress plugins)
- Scope: Wordfence Intelligence Bug Bounty Program; details in programmes/wordpress-plugins/READINESS.md.
- Does it pay: yes, but small per bug. The cap is $31,200, the real average is far lower: February 2026 had 257 submissions and $24,651 paid, average $95.92 (https://www.reddit.com/r/wordfence/comments/1sa1hgs/february_bug_bounty_report_24651_awarded_across/); March 2026 had 318 and $62,174 (https://www.reddit.com/r/wordfence/comments/1tu989e/wordfence_bug_bounty_program_monthly_report_for/). Paid on the 1st and 15th.
- Crowded: yes, and rising. January 2026: 897 submissions from 151 researchers (https://www.reddit.com/r/wordfence/comments/1rabwfd/wordfence_bug_bounty_program_monthly_report/).
- Researchers say: good on payment. A researcher reported about 300 bugs for about $27k (https://sec.stealthcopter.com/splashing-around-in-the-shallow-end/, 2024-07-22). No unpaid thread found. Read 2026-12-06.
- Classes: privilege escalation, auth bypass, arbitrary file upload, SQLi in high-install plugins.
- Monitoring: dated Patchstack advisories seen (2026-12-03) CONFIRMED. Plugin release feeds UNCONFIRMED.
- Proved so far: none.

## 5. TikTok
- Scope: HackerOne, https://hackerone.com/tiktok/policy_scopes
- Does it pay: yes. $4,673,626 total, 1,683 resolved, $518,700 in the last 90 days, page average range $750-$1,000 (page, 2026-12-06). About $413 paid per report received. First response 3 hours, bounty about 2.5 weeks.
- Crowded: 1,256 reports in 90 days. Many classes are closed to bounty (CSRF, Partner Shop IDOR and others).
- Researchers say: mixed to negative. Reports fixed then closed without bounty (2023-09-02, https://www.reddit.com/r/bugbounty/comments/167okr6/hacker_one_didnt_pay_me_and_just_closed_the_bug/; 2023-09-16, https://www.reddit.com/r/bugbounty/comments/16jtgya/bounty_problem_with_tiktok/) and a slow first payout that was low (2025-03-02, https://www.reddit.com/r/bugbounty/comments/1j20lta/my_opinion_on_tiktoks_bug_bounty_program/). Single accounts. Read 2026-12-06.
- Classes: mass account takeover, cross-tenant IDOR with sensitive data, exposed secrets, production RCE.
- Monitoring: scope and exclusions change often (2026-11-30, 2026-12-02), diff CONFIRMED useful. Asset CSV UNCONFIRMED.
- Proved so far: none.

## 6. Mattermost
- Scope: Bugcrowd, https://bugcrowd.com/engagements/mattermost-mbb-public
- Does it pay: yes, small. 261 rewarded, average $329.41 over 3 months (page, 2026-12-05). 75% decided within 9 days.
- Crowded: UNCONFIRMED. Open source, so many readers.
- Researchers say: UNCONFIRMED. Nothing relevant found (2026-12-06).
- Classes: authorization, plugin and integration boundaries.
- Monitoring: public GitHub repo and releases UNCONFIRMED. Page update date (2026-11-26) CONFIRMED.
- Proved so far: none. Main reports two paste-ready reports are held (not verified by me), with no recorded duplicate screen.

## 7. Capital.com
- Scope: Intigriti, https://app.intigriti.com/programs/capitalcom/capitalcom/detail
- Does it pay: yes, modestly. 106 accepted of 1,294 submitted (8.2%), EUR 64,446 total, average EUR 733 (page, 2026-12-06). Caps are much higher than what is paid. Decisions take over 3 weeks.
- Crowded: steady new submissions most days (feed 2026-12-03 to 12-05).
- Researchers say: UNCONFIRMED. Reddit hits were about the broker, not the bounty (2026-12-06).
- Classes: Tier 1 `*.backend-capital.com` injection, file read, RCE, then IDOR and access control.
- Monitoring: wildcard scope, crt.sh and DNS work. Intigriti updates tab UNCONFIRMED.
- Proved so far: none.

## 8. OKX
- Scope: HackerOne, https://hackerone.com/okg/policy_scopes
- Does it pay: yes, but little per report. Over $290,000 total, 230 resolved, $25,000-$30,000 in the last 90 days, page average range $400-$584 (page, 2026-12-06). The $1,000,000 tier is discretionary and no payment of that size is shown. About 3.5 weeks to first response and to bounty.
- Crowded: 1,072 reports in 90 days. The wallet SDK source is the less crowded part.
- Researchers say: UNCONFIRMED. No clear complaint or praise found (2026-12-06).
- Classes: wallet signing and key handling in `github.com/okx/go-wallet-sdk`, extensions and apps, `*.okx.com`.
- Monitoring: SDK repo is in scope, commits UNCONFIRMED. crt.sh for `*.okx.com`.
- Proved so far: none.

## 9. Cloudinary
- Scope: Bugcrowd, https://bugcrowd.com/engagements/cloudinary
- Does it pay: yes. 217 rewarded, average $3,750 over 3 months (page, 2026-12-06), but the page was last updated 2025-01-27, so the figure may be old.
- Crowded: UNCONFIRMED. HackerOne hacktivity needs a login.
- Researchers say: UNCONFIRMED. One 2026-03-10 write-up is titled as a $100 bug (https://zer0figure.medium.com/100-bug-the-hidden-cost-of-unsigned-uploads-exploiting-cloudinary-for-denial-of-wallet-a2c0d6c74890, title only), which hints at low payouts for that class.
- Classes: IDOR, access control, injection, server-side code execution. Fetch-URL SSRF is out of scope.
- Monitoring: only five hosts in scope, so crt.sh adds little. SDK repos UNCONFIRMED.
- Proved so far: none. Weakest row.

## 10. Open slot
Held for Temu once its scope page is re-captured (the page says 6 assets, 2 were captured). Temu's own numbers (page, 2026-12-06): $82,760 paid in total, 37 resolved, $5,454 in the last 90 days, 270 reports in 90 days, first response 1 hour, bounty about 2 weeks, reflected and DOM XSS excluded. It pays but thinly. A fresh good target can take the slot instead. Cloudinary is replaced only after Temu's four uncaptured assets are read.

## Dropped, and reserves
- Doctolib is dropped for now: the YesWeHack page shows no average or maximum reward paid (read 2026-12-06), so there is no evidence of real payments. Low and Medium severities pay EUR 0. The dossier stays in the repo.
- Reserves, scope tabs not captured or payments unchecked: Ably (fixed $500 to $3,000, email only), Ankr and SSV Network (smart contracts, Immunefi), Automattic (nominal $100 to $1,000), Volkis (small), ROWI (payee rule for Egypt unread).
- Not read this pass: superdrug, mcp-use, litellm, make-com.
