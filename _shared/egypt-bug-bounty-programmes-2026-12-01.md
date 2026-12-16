# Bug bounty programmes open to a researcher in Egypt

Checked 1 Dec 2026 (Cairo) from each programme's own published pages. Research and planning only. Nothing here describes testing against a live target, and no testing was done.

Key to marks: VERIFIED = read on the programme's own page today. UNVERIFIED = could not read it from the programme's own page today. I did not use third-party payout trackers for any figure.

## 1. Verification table

| Programme | URL checked | Egypt-based researcher OK? | In scope | Payouts published, recent look | Eligibility restrictions |
|---|---|---|---|---|---|
| Wordfence Bug Bounty | https://www.wordfence.com/threat-intel/bug-bounty-program/ | Page lists no country restriction (VERIFIED absence; no sanctions text found on the page). Terms and Conditions linked from the page were NOT read, so check them before relying on this. | WordPress plugins and themes, free and premium, by install count and researcher tier. Not WordPress core, Automattic, Facebook, Google, SiteGround, Yoast products. | Yes. Public Hall of Fame, all-time $1,105,006 (published vulns only). Recent examples: $15,600 (Elementor Pro, Jul 31 2026), $5,761 (All-in-One WP Migration, Aug 31 2026), $3,900 (Pods, Aug 14 2026). Many top entries are older or promo-period. Payments in bulk on the 1st and 15th. | Must be a registered, logged-in Wordfence researcher. New researchers capped at 15 pending reports (10 in scope). Throttles and bans for false positives and AI-hallucinated reports. Developers cannot claim bounty on own software. Payout method and tax forms: UNVERIFIED. |
| Kagi | https://help.kagi.com/kagi/privacy/bug-bounty-program.html | Page lists no country restriction. Pays by PayPal, Wise or bank in USD. UNVERIFIED whether Egypt works with those rails; Kagi says bank "if your bank supports international transfers". | Kagi Search, Assistant, Translate, News, Maps, Orion browser, browser extension, Android/iOS apps and others named in the reward log. No formal asset list on the page: UNVERIFIED, ask security@kagi.com for exact scope. | Yes. Public reward log with dates. Recent: $150 Translate session hijacking (27 Jul 2026), $150 Assistant stored XSS (7 Sep 2026), $100 Orion UXSS via JS URL (4 Jul 2026), $120 Translate DOM XSS (27 Apr 2026). Matrix: High $500-$1,000, Moderate $100-$500, Low $50-$100. Actual payments often sit below the matrix. Paid after fix is verified. | Own Kagi account only. Manual testing only, no scanners. First reporter only. Report by email to security@kagi.com. |
| Mozilla Client Bug Bounty | https://www.mozilla.org/en-US/security/client-bug-bounty/ and https://www.mozilla.org/en-US/security/bug-bounty/ | Yes in principle. Only bar: US sanctions list or sanctioned country (examples named: Cuba, Iran, North Korea, Crimea, Sudan, Syria). Egypt is not named. | Firefox desktop, Firefox for Android (new app), Firefox for iOS, including Nightly and Beta. Exploit-mitigation bypasses. | Up to $20,000 (sandbox escape, WebExtension install prompt bypass), up to $10,000 (UXSS), up to $3,000 (sec-high in threat model). Individual recent payouts: UNVERIFIED, not published on the pages I read. Bounty can be donated. | Rating must normally be sec-high or sec-critical. Must not have written the buggy code. 48-hour duplicate split. Heavy bar: memory-safety, C++/Rust, JS engine skills. Payout method: UNVERIFIED. |
| Mozilla Web and Services | https://www.mozilla.org/en-US/security/web-bug-bounty/ | n/a | n/a | n/a | PAUSED. No new submissions since 11 Sep 2026, reopens Q1 2027 (VERIFIED). Revisit then. |
| Goldman Sachs (HackerOne) | https://hackerone.com/goldmansachs | Not named as excluded. Rule: no resident of, or submissions from, a US-sanctioned country. Egypt is not under US comprehensive sanctions to my knowledge, but I did not verify that on a government page. 18+. | 39 assets in scope on the HackerOne scope tab (the list is behind the scope tab, which did not render; asset names UNVERIFIED). Mobile apps and web domains owned by GS only. Third-party hosted assets out. | Yes. Stats: $900,108 total, $85,503 in last 90 days, 160 reports in 90 days, average $250. Bands: Low $50-$750, Medium $750-$3,000, High $3,000-$6,000, Critical $6,000-$15,000. Standard Reflected XSS and open redirect $250, HTML injection $125. Note the band table was last updated April 2023, the stats are live. | HackerOne Signal 0.0+ required, trial reports below. Requires @wearehackerone.com addresses, optional headers for a $50 bonus. Rules on AI use: never paste GS hostnames, URLs, responses or screenshots into third-party AI tools. Zero-days and bugs disclosed within 90 days may not pay. |
| Remitly (HackerOne) | https://hackerone.com/remitly | Page text says "this is a private program". I could read the policy page, but whether a new researcher can join without an invitation is UNVERIFIED. No country rule on the page I read. | 73 assets (list not visible). Server-side execution, injection, mobile code execution, privilege escalation, auth flaws, stored XSS, SSRF, CSRF, customer data leak. | Yes, on HackerOne stats. $214,280 total, $72,650 in last 90 days. 90-day averages: Low $70, Medium $513, High $2,120, Critical $9,038. Tiers: $50 / $400 / $2,500 / $9,000. Average time to bounty 5 months (VERIFIED, slow). Summary table was last updated Jan 2025. | Signal 0.0+. Private programme: do not discuss outside the programme. Licence grant on submissions. Slow payment. |
| Vinted (Bugcrowd) | https://bugcrowd.com/engagements/vinted-uab-mbb | UNVERIFIED. The page loaded but showed no policy text. | UNVERIFIED from Vinted's own page. An aggregator lists vinted.com, vinted.net, vintedgo.com and the iOS and Android apps, but I did not use it for anything above. | UNVERIFIED. No payout figures read. | UNVERIFIED. Does not pass the bar today. |
| Wells Fargo (HackerOne) | https://www.wellsfargo.com/privacy-security/fraud/responsible-disclosure-program/ and https://hackerone.com/wellsfargo-bbp | Not excluded by name. Wells states you must not be located in or a resident of a country under US sanctions or restricted-party designations. Egypt not under comprehensive sanctions to my knowledge (not verified on a government page). | HackerOne scope tab did not render: UNVERIFIED. | UNVERIFIED. No payout figures read. | Confidentiality until written approval. Own accounts only. Data stored and transferred to US. Wells may discontinue at any time. Does not pass the "verified payouts" bar today. |
| Reddit (HackerOne) | https://hackerone.com/reddit | Page lists no country restriction (VERIFIED absence). Must use HackerOne and its terms. | All subdomains of reddit.com and snooguts.net unless out of scope. 27 assets. Core vs non-core assets. | Yes. $1,153,925 total, $64,250 last 90 days, 372 reports in 90 days, average $500. Core: Low $500, Medium $1,000, High $7,500, Critical $15,000. Non-core: $250 / $500 / $2,500 / $5,000. Table last updated June 2024. Time to bounty about 3 weeks. | Signal 1.0+ required past year, trial reports otherwise. Reddit employees, recent contractors and their immediate family are excluded. Gold Standard Safe Harbor. No access to other users' data. |

Not added: I did not verify any extra programme beyond the eight asked. Ask if you want another sweep.

## 2. Pass / fail against the bar

Bar used: published scope or rules, no stated block on Egypt, public payout record.

| Programme | Result | Why |
|---|---|---|
| Wordfence | Pass | Open, public rules, public payouts. Read the Terms page once. |
| Kagi | Pass | Open, public rule set and public reward log. Confirm payout rail for Egypt first. |
| Mozilla Client | Pass | Open, public bands. Individual payouts not published. High skill bar. |
| Reddit | Pass, gated by Signal | Public bands and stats. Needs Signal 1.0+ (trial reports otherwise). |
| Goldman Sachs | Pass, gated by Signal | Public bands and stats. Needs Signal 0.0+. Confirm sanctions position yourself. |
| Remitly | Hold | Described as private. Confirm invite status in your HackerOne account. Payments slow. |
| Wells Fargo | Hold | Scope and payouts unverified. |
| Vinted | Hold | Nothing verified from their own page. |
| Mozilla Web | Closed | Paused until Q1 2027. |

## 3. One-page plans

Study means reading documentation, public advisories, source code you run on your own machine, and published write-ups. Nothing below is an instruction to test any live system. Act only inside what each programme's own page allows, and only after you read its current policy on the day.

### Wordfence
- Asset classes: free and premium WordPress plugins and themes. Tier decides install-count floor (Standard 50,000, Resourceful 10,000, 1337 500 for "other" bugs). High-threat classes need only 25 installs, XSS and SQLi need 500.
- Weakness categories worth studying: unauthenticated or Subscriber-level arbitrary file upload, file deletion, options update, privilege escalation to admin, auth bypass to admin, RCE, SQL injection, stored XSS, PHP object injection with a usable gadget. These pay most per their own text.
- Their rules: register and be logged in; Wordfence must be the only place you report; keep confidential until they publish; first valid proof of concept wins duplicates; one bounty for bugs needing multiple CVEs; no developer self-claims; pending limits (new researchers 15, with 10 in scope).
- Do not submit (their stated out-of-scope/false positives): reflected XSS, CSRF, missing authorization, IDOR, open redirect, SSRF, DoS, anything needing admin, editor or contributor, rate-limit gaps, headers, clickjacking, username enumeration, CVSS below 4.0 without higher impact.
- Evidence they need: valid working proof of concept, affected plugin and version, authentication level, CVSS-style impact, code location. AI-hallucinated reports (code that is not in the codebase) cause 30-day throttle at 2, ban at 4.
- Payment: bulk on 1st and 15th. Streak bonuses exist, with a 5-per-year-per-CWE-and-auth cap.

### Kagi
- Asset classes: Kagi Search, Assistant, Translate, News, Maps, Summarizer, FastGPT, Orion browser (macOS, iOS), Android app, browser extension, Kagi Zero, Prism. From the reward log. Formal scope list UNVERIFIED.
- Categories: browser UI spoofing and URL-bar issues, UXSS, XSS on their web products, access control on shared threads, SSRF in proxies, CSRF with impact, misconfigurations in apps and extensions. These are what the log shows being paid.
- Their rules: your own Kagi account; no third-party accounts; manual testing only; no scanners; first reporter; reproduce in a clean environment more than once; not related to cached data.
- Excluded: DoS, brute force, rate limiting, social engineering, self-XSS, scanner output, clickjacking without impact, missing security headers, version disclosure, missing 2FA. (Log shows a few rate-limit items paid, treat as exceptions.)
- Evidence: step-by-step reproduction, technical description, affected URLs/parameters, impact, environment (browser, OS), plus at least one of screenshots, screen recording, GIF or PoC code.
- Payment: after fix verified; PayPal, Wise or bank in USD.

### Mozilla Client
- Asset classes: Firefox desktop, Firefox for Android (the new app), Firefox for iOS; Nightly, Beta, release. Exploit mitigations (wasm-sandboxed libraries, parent-process CSP, eval ban, ReadOnlyPage and others).
- Categories: memory-safety bugs in Gecko and IPC, sandbox escape, UXSS, WebExtension prompt bypass, GPU-process memory corruption, parent/content information disclosure. Study via Mozilla source, fuzzing literature, past sec-high Bugzilla reports that are public.
- Rules: Bugzilla account; file through the client bug bounty form; one issue per bug; do not set severity keywords or CVSS; be available to help engineers; duplicates within 48 hours split; not for EOL or third-party addon bugs.
- Evidence they need: a simple reproducible test case plus either an ASAN stack trace or crash dump, or root-cause analysis. A full exploit is not required. Reports that cannot be identified or fixed from the report are not paid.
- Payment: committee discretion, up to $20,000, can be donated. Sanctioned-country bar applies.

### Reddit
- Asset classes: reddit.com and snooguts.net subdomains, ads and business surfaces, mobile apps. Core assets pay more than non-core.
- Categories (their own severity examples): authentication and account-takeover bugs, authorization on private subreddits and moderator permissions, CSP-bypassing XSS, CSRF that reaches another user's data, 2FA bypass, ads/business account privilege escalation, SSRF with sensitive data exposure, LLM prompt injection with sensitive data exposure.
- Rules: good faith (no other users' data, no disclosure, no pivoting, no copies of production data as proof, no availability impact); HackerOne for all submissions; Reddit User Agreement; use @wearehackerone.com aliases.
- Out of scope examples: account oracles, missing headers, self-XSS only low, rate limits with no platform impact, logic bugs that do not expose security or financial data, DoS, 0-days in open-source products.
- Evidence: reproducible steps, test account IDs, screenshots (videos discouraged), crafted files as attachments. Early reports of unproven but serious impact are welcome.
- Needs Signal 1.0+ (or trial reports).

### Goldman Sachs
- Asset classes: GS-owned web domains and mobile apps (iOS and Android) only. 39 assets. Asset list UNVERIFIED (scope tab did not render).
- Categories (their own impact classes): server-side injection and SQLi (critical), SSRF, LFI, XXE, significant auth bypass (high), RFI, IDOR, stored XSS (medium), reflected XSS, open redirects, HTML injection (low, fixed $250/$250/$125), subdomain takeover ($750 standard, up to $1,500 on named domains). Mobile: auth and authorization bypass, hard-coded secrets, misconfigured SDKs.
- Rules: only your own accounts or those approved by GS; 60 requests per second automation cap; no pivoting; no reading sensitive files; stop and email bugbounty@gs.com on PII; no third-party assets; no AI tool may receive GS hostnames, URLs, responses or screenshots; zero-days and bugs disclosed in last 90 days may not pay.
- Evidence: URL and parameters, browser/OS/app version, perceived impact, reproducible steps; one vuln per report; subdomain takeover needs a PoC page with your HackerOne username. Optional $50 bonuses for X-Bug-Bounty header and for AI methodology disclosure.
- Needs Signal 0.0+. Confirm sanctions position on a government page before relying on it.

### Remitly, Wells Fargo, Vinted
No plan yet. Remitly: private, confirm access first. Wells Fargo and Vinted: scope and payouts not verifiable from their own pages today. Revisit once you can see them logged in on HackerOne/Bugcrowd.

## 4. Reusable report template

```
Title: [Class] in [component] allows [attacker] to [impact]

Programme / asset: [name, exact in-scope asset, version or build]
Reporter handle and platform alias: [HackerOne/Bugzilla/Wordfence handle, alias email if required]
Date found: [date]    Tested only against: [own account / local copy]

Summary (2-3 sentences): what is wrong, where, who is affected.

Severity (your view): [impact in plain words; add CVSS only if the programme wants it. Mozilla asks you NOT to set severity or CVSS.]
Weakness type: [CWE or programme category]
Required privileges and user interaction: [none / Subscriber / own account / victim click]

Steps to reproduce:
1. ...
2. ...
3. ...
Expected result:
Actual result:

Evidence:
- Screenshots / short recording / GIF: [files]
- Proof-of-concept code or request, minimal: [attachment]
- Crash trace or ASAN output (memory bugs): [attachment]
- Root-cause: [file, function, line, why it is reachable] (code-level programmes)

Impact: what an attacker gains, realistic attack scenario, what data or action is reachable. Say what you did NOT do (no other users' data, no pivot).

Environment: browser/OS/app version, plugin version, local setup.

Why this is in scope: [quote the programme's scope line]
Why this is not a known excluded class: [quote and distinguish]
Duplicates checked: [what you searched]

Suggested fix (optional): ...
Disclosure: I will keep this confidential until [programme] allows disclosure.
AI use: [none / what, per programme rule; no target details given to third-party AI tools]
```

## 5. Pre-submission checklist

Built from what these programmes actually say.

1. I re-read the programme's current policy today, and the asset I found is on its in-scope list.
2. The issue is not on their out-of-scope or false-positive list (Wordfence list, Kagi exclusions, Reddit agnostic list, Goldman informational class).
3. Impact is real and shown, not theoretical. Wordfence rejects CVSS below 4.0 without a higher chain.
4. I used only my own accounts, aliases and local copies. I did not touch other users' data.
5. I stopped at proof. No pivoting, no reading sensitive files, no data copies, no availability impact.
6. Steps reproduce from a clean environment more than once (Kagi asks for multiple confirmations, not a cache effect).
7. One issue per report, unless chaining is needed for impact.
8. Evidence attached: screenshots or recording, minimal PoC, trace or root cause where the programme asks for it.
9. Versions, environment and exact affected URL/parameter/endpoint are written down.
10. For code-review programmes (Wordfence): the code I cite exists in the current version. Hallucinated code means throttle and ban.
11. I checked for duplicates and know first-reporter rules (Wordfence, Kagi, Mozilla 48-hour split, GS, Reddit).
12. I did not set severity keywords or CVSS where Mozilla forbids it.
13. AI tools received no target identifiers (Goldman rule) and I verified every claim myself.
14. Only the programme receives it. No third party, no public post, until they allow it.
15. Platform requirements met: HackerOne Signal level, alias email, Bugzilla form, Wordfence login.
16. Payout rail checked for Egypt (PayPal, Wise, bank, HackerOne payout method), and tax-form needs known.
17. Sanctions statement on a US-linked programme read and accepted truthfully.

## 6. Unverified, in one list

- Wordfence: Terms and Conditions, payout method, any country restriction beyond the page.
- Kagi: formal scope list, whether PayPal/Wise/bank works from Egypt.
- Mozilla: individual recent payouts, payment method.
- Goldman, Reddit, Remitly: asset lists (scope tabs did not render). Remitly: whether new researchers can join.
- Wells Fargo and Vinted: scope, rules, payouts.
- Egypt's status under US sanctions: stated from general knowledge, not read on a government page.
- Dollar figures in the HackerOne "rewards summary" tables carry their own last-updated dates: Goldman Apr 2023, Remitly Jan 2025, Reddit Jun 2024. Stats blocks (totals, 90-day paid) are live.

## 7. Addendum (1 Dec 2026, 03:05): HOLD items re-checked from public pages

Remitly (https://hackerone.com/remitly/policy_scopes, https://hackerone.com/remitly):
- Scope tab rendered. Critical-severity assets include remitly.com, login.remitly.com, auth.remitly.com, access.remitly.com, api.remitly.com, api.remitly.io, rewire.com, app.rewire.to, the Android and iOS apps, and wildcards *.int.remitly.com. High: *.dev.remitly.com, webhook and sandbox hosts. Medium: a long list of parked or brand domains. All shown as In scope and bounty Eligible. Resolved-report counts are highest on remitly.com (99) and api.remitly.io (12).
- Still UNVERIFIED: the policy text says "private program". The page is readable without login, so I cannot tell whether a new researcher can submit without an invitation. Check inside his HackerOne account. No country rule seen on the page.
- Payouts: stats and tiers as in section 1 (Jan 2025 summary table). Time to bounty about 5 months.

Wells Fargo (https://hackerone.com/wellsfargo-bbp/policy_versions, https://www.wellsfargo.com/privacy-security/fraud/responsible-disclosure-program/):
- Scope tab did not render its rows (asset names UNVERIFIED), but the policy-versions page shows 14 assets in scope.
- Rewards (HackerOne page, snapshot of the policy-versions view, may lag): Low $100-$600, Medium $300-$4,000, High $2,000-$7,500, Critical $4,000-$15,000. Stats: $300,500 total, $22,950 last 90 days, average $500, launched Oct 2024, response efficiency 84%. Treat as indicative until seen logged in.
- Wells's own page: sanctions-country bar, confidentiality, own accounts only, safe harbor. Egypt not named.
- Status: now closer to pass than before. Still needs scope names and a live check of the stats date.

Vinted (https://www.vinted.com/.well-known/security.txt, https://bugcrowd.com/engagements/vinted-uab-mbb):
- Vinted's own security.txt names the Bugcrowd engagement above and security@vinted.com as contacts. This confirms the programme is real and is Vinted's. The Bugcrowd brief did not render (scope, rules, rewards, country terms all UNVERIFIED). No payout figure stated.
- Status: Hold. He needs to read the brief logged in at Bugcrowd.

Reddit scope tab (https://hackerone.com/reddit/policy_scopes) rendered: 29 rows incl. gql.reddit.com, sh.reddit.com, new.reddit.com, mod.reddit.com, strapi.reddit.com, matrix.redditspace.com, m.reddit.com marked Core asset, plus a "Non-Core Assets" row. Last updates shown Jun 2024.
