# Programme ranking — one question, one order

**What this file is.** The single artefact for the question "which programmes do we work, in what order, for information disclosure, OSINT and data exposure". Before this file the answer existed in three places that disagreed: the lane's comparison document (first order), its addendum (revised order), and the decision taken at 03:12 (a different three). One artefact, one order, with the changes and their dates written in rather than footnoted.

Read 2026-12-11 between 02:28 and 03:13 EET. Every figure below comes from a programme's own page read that night; the source line on each block says which read.

---

## 1. The order that stands

| # | Programme | Why it stands there | Rejected on the way |
| --- | --- | --- | --- |
| 1 | **GitHub** | Pays the class on a flat severity table with the disclosure tier examples written out (Low $250 / Medium $2,000 / High $5,000 / Critical $10,000 public; $1,000 / $7,500 / $20,000 / $30,000+ private), a real $100,000 payout on record (2026-03-04, CVE-2026-3854), and a scanner policy that bans volume rather than tools | — |
| 2 | **Eternal** (formerly listed as Zomato) | The only programme read that authorises observing publicly accessible data exposure by name, with a published data-protection programme and per-tier bands (Tier 1 critical $2,000–$4,000; ceiling $4,000 at CVSS 10.0). Money is small: 71% of its submissions land under $500 | It was fifth in the first order, tenth in the revised one, and only took this slot when Cloudflare's page was read |
| 3 | **Shopify** | The highest ceiling on either platform ($200,000 at a calculator score of 10.0) and a committed award for discovered leaked credentials. **On this class it pays one band only**: Shopify's own leaked secrets, $0–$10,000 | Second in the revised order until its own policy file was read at 03:12, then demoted here and re-scoped |

**The three chosen, in the order they are worked:** GitHub first, Eternal second, Shopify third (`tg:93971370`, his decision at 03:10 to take three; the order settled at 03:12–03:13).

**What each of the three is actually for, now that the pages have been read.** GitHub and Eternal buy the class. Shopify buys one band of it and pays better on a different class (the permission boundary inside one store), so on Shopify the plan's phase 0 routes to that boundary rather than to the generic exposure hunt. A lane that runs the disclosure playbook unchanged on Shopify would spend its hours on shapes the policy dismantles by name.

## 2. The rest of the order, for the record

4 Reddit · 5 Robinhood · 6 Vinted · 7 Optus · 8 Chime · 9 GitLab · 10 Eternal (as it stood before it was promoted). Cut at the second pass: Klaviyo, Ozon, Acronis, TikTok, Uber, Bumble. Sources: `chat:2026-12-11 02:42:19` (the revised order) and `chat:2026-12-11 03:12:14` (the Cloudflare rejection).

## 3. What this file said before, and when it changed

| Order | When | What it said | Why it changed |
| --- | --- | --- | --- |
| First | 2026-12-11 02:41 | 1 Cloudflare, 2 GitLab, 3 Klaviyo, 4 Optus, 5 Zomato, 6 Shopify, 7 Chime, 8 Robinhood, 9 Reddit, 10 Vinted — built, in its own words, "by fit for the exposure classes and by pay" | Eligibility had not been read. GitLab bans automated scanning reports outright; Cloudflare bans scanner output without a PoC; Klaviyo excludes automated tool reports; Zomato excludes stack traces and caps leaked credentials |
| Revised | 2026-12-11 02:42 | 1 GitHub, 2 Shopify, 3 Cloudflare, 4 Reddit, 5 Robinhood, 6 Vinted, 7 Optus, 8 Chime, 9 GitLab, 10 Zomato | Re-ranked on eligibility first, money second |
| Corrected | 2026-12-11 03:12 | Cloudflare out of the working set: read live, it pays disclosure only as the outcome of an exploit and excludes by name most of what wins in the class (open redirect, subdomains, email configuration, scanner output without a PoC). Eternal takes the slot | The programme's own page |
| Corrected | 2026-12-11 03:12 | Shopify demoted from second to third and re-scoped: its policy pays the class in one band only (Shopify's own leaked secrets, $0–$10,000); CDN data is public by design, GraphQL introspection is intended, standalone SSRF is Informative | The programme's own policy file, 622 lines, read that minute |

**Why this section exists rather than a footnote.** The order changed three times in thirty minutes, each time because a page was read that had not been read before. A reader who finds only the final table cannot tell whether the ranking is a judgement or a reading. It is a reading, and these are the readings that moved it.

## 4. What is not settled here

- The lane's comparison document, a working file that is not in this repository, still carries the first order in its body, with the revised order in an addendum. This file is the order; that document is the evidence gathering behind it.
- No programme's last terminal substate was read for Eternal (HackerOne hacktivity is client-rendered), so the column that would price the night is blank rather than guessed.
- Signal eligibility gates all three: the owner sits below 1.0 with three trial reports for the month, so a filing is a single shot per programme.
