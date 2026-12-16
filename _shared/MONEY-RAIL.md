# MONEY-RAIL — can an Egypt resident actually be paid?

**Routes verified: 8 of 8 platforms checked.** HackenProof was read 2026-12-12, 05:24-05:26 EET, from its own two docs pages; Cantina at 06:09-06:11 EET, from its payout and KYC pages. Every row has at least one route whose two legs are both documented: the platform's own page says it offers the method, and the receiving rail's own document says it works from Egypt (or publishes no country restriction). Five of the eight need no PayPal at all — HackerOne (crypto), Intigriti (Payoneer), YesWeHack (bank), HackenProof (USDC), Cantina (USDC). The other three run through a PayPal account registered in Egypt, which carries one condition of its own: a linked US bank account or Visa credit card.

Read 2026-12-06, 05:48–05:52 EET, from the platforms' own pages. Read-only pass: nothing signed up, no personal detail entered anywhere, no support contacted. Every figure below carries the page it came from.

## One row per platform

| Platform | Methods offered | Egyptian bank account can receive? | Payoneer / similar | Tax form, withholding | Minimum payout | After acceptance | Before the first payment | **Paid?** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **HackerOne** | Bank transfer (Currencycloud), PayPal, BTC or USDC wallet | USD only. EGP is not one of the 37 currencies; "a workaround for this is to receive your payment in US dollars". SWIFT (priority) 1–10 business days, intermediary bank fees deducted | Not offered. A Payoneer USD receiving account is a US account in his own name and may pass the bank form, which requires the holder name to match — untested | W-8BEN (non-US individual), renewed every 3 years, approved within ~72 business hours. No withholding rate is published anywhere | Crypto $15; bank transfer $50 local / $100 SWIFT; PayPal minimum not stated | Crypto 1–2 days (paid daily 23:00 UTC); bank 1–10 days; PayPal 1–2 days; FAQ says "about 7–10 days" | Veriff ID check, valid 12 months; tax form approved; one payment method on file | **YES** |
| **Bugcrowd** | Bank transfer (ACH/SEPA/SWIFT), PayPal, Bitcoin on select programmes | SWIFT wire is supported; their minimum table is written by *merchant* region, not destination, and Egypt is not named. Not disproved, not documented | Not offered | W-8BEN substitute form for non-US individuals. No withholding rate published | Bank: "SWIFT wire: $20.00"; PayPal minimum not published | Bank 1–2 business days; PayPal same day (up to 24h) | Payment method plus approved tax form. KYC not stated in the researcher docs | **YES** (via PayPal) |
| **Intigriti** | Wire transfer, PayPal, Payoneer, UPI (India only), invoice | IBAN or account number plus BIC/SWIFT. "the transaction and exchange fees incurred on our side are borne by Intigriti"; his own bank's and intermediary fees are his | **Yes.** "provide a valid Payoneer e-mail address"; "no additional fees will be charged"; a payment request goes to finance@intigriti.com with the submission code; "can take more than a week" | No US form. Self-billing invoice generated for wire, PayPal, Payoneer and UPI | Not published anywhere in the help centre | 1–3 working days in Belgium, 3–5 international; Payoneer over a week | Onfido ID check, plus valid payout details, before a payout leaves the Error state | **YES** (via Payoneer) |
| **YesWeHack** | Bank transfer from the e-wallet, through MangoPay — the only withdrawal route their help centre describes | Yes. MangoPay's country table lists **Egypt under "No restrictions"** — pay-ins, users, recipients and payouts all OK | Accepted if the bounty is in EUR and he holds a EUR receiving account; a Wise multi-currency account is also accepted | Billing mandate (monthly self-billing invoice). TIN required only for European hunters | Not published | Invoices issued on the last day of the month; withdrawal timing not published | KYC-verified profile, SCA enrolment, bank account in his verified name | **YES** |
| **Wordfence** | PayPal only: "Currently, all reward payments are sent through PayPal" | No | No | None published | None published | Paid in bulk on the 1st and 15th of each month | A PayPal email address on the researcher profile | **YES**, but only through PayPal Egypt |
| **Patchstack** | PayPal for bounties of $50–$499; bank transfer for $500 and above | For $500+; country support not published | No | None published; "Each researcher is responsible for managing and paying any applicable taxes" | PayPal from $50, bank from $500 | Monthly pool payouts; no per-award timing published | Account setup complete (his is not) plus payment details | **YES** (small bounties via PayPal Egypt) |
| **Cantina** | USDC on Ethereum mainnet only, sent from the platform's multisig; the balance is withdrawn from the account after judging or after a finding is Confirmed. No PayPal, no bank transfer | No. There is no fiat route, so an Egyptian bank account is not part of this one | Not offered | W-8BEN for non-US researchers, separate from KYC and required before a withdrawal | Not published. Competitions pay a share of a published pot by final score | After judging (competitions) or after Confirmed (bug bounties); statuses run planned, scheduled, submitted, executed, and a sponsor who has not paid Cantina delays the payout | Persona KYC, a verified Ethereum mainnet wallet confirmed by email, and the tax form | **YES**, subject to Persona accepting an Egyptian passport: no country table is published and there is no fiat leg to check |
| **HackenProof** | USDC only. The bounty is credited to the HackenProof account in USDC and withdrawn to a wallet; the withdrawal form asks for currency, network, wallet and amount. No PayPal, no bank transfer, no Payoneer | No. There is no fiat route at all, so an Egyptian bank account is not part of this one | Not offered | No US form. An invoice is available only on request and only for crypto, and KYC is required before withdrawing if he is an EU tax resident, if the company asks for it, or for programmes that grant code access only after KYC. Egypt is in none of those three by default | 100 USDC | Credited on acceptance; withdrawal processed within 48 business hours of the request | A wallet address on the profile, 2FA enabled (withdrawal is impossible without it), and the address must be a wallet and not a smart contract | **YES** (USDC to a wallet, no country table published and no bank involved) |

## The PayPal-Egypt condition, since three rows depend on it

PayPal's own agreement for Egypt (updated 22 September 2026) says an Egyptian account can receive, but: "In order to receive payments into your PayPal account, you must link your US bank account or Visa credit card"; "All payments that you receive will be subject to an initial 30 day hold period"; automatic transfers run "within the first 3 days of each month"; a manual transfer to the Visa card costs "$5.00 USD"; and "You may not use your PayPal balance or US bank account to send payments." So a PayPal Egypt account is a receive-and-sweep pipe, not a wallet, and it needs a Visa **credit** card or a US bank account behind it.

## What he has to set up, in order

1. **Payoneer.** Egypt is on Payoneer's own supported list, and Payoneer's Arabic page names Egypt among the first countries where transfer to a local bank account launched. Costs: 1% (minimum $1) to receive in a currency that is not his local one; 1.2–4% to withdraw with conversion; a $29.95 annual fee only if the account receives under $6,000 in 12 months. Unlocks Intigriti and YesWeHack outright, and gives a USD receiving account for bank-transfer forms elsewhere.
2. **A PayPal account registered in Egypt, plus a Visa credit card** — only if he can get the card. This is the single gate on Wordfence, Patchstack under $500 and Bugcrowd's PayPal leg.
3. **A USDC (ERC-20) wallet.** HackerOne's cheapest route: $15 minimum, no bank, no PayPal, no country table. A Binance deposit address works.
4. **An Egyptian bank account reachable by SWIFT.** HackerOne $100+, Intigriti wire, YesWeHack, Bugcrowd SWIFT from $20, Patchstack from $500.
5. **Then the per-platform onboarding:** Veriff ID (HackerOne), W-8BEN (HackerOne, Bugcrowd), Onfido (Intigriti), KYC plus billing mandate (YesWeHack).

No platform pays in EGP. Every route lands in USD or EUR and converts at the receiving bank, so the bank's rate is part of the cost on every row.

## Unclear, and what would settle it

- **Withholding rate.** No platform publishes one. Egypt is a US treaty country on the IRS list, so a W-8BEN treaty claim is available to him — but whether the payer treats a bounty as US-source income, and what rate it then applies, is stated nowhere. Settles with the gross-versus-net figure on the first award, or one support question.
- **HackerOne bank transfer to an Egyptian bank in USD.** EGP is absent from the currency table and Currencycloud's public currency index does not list Egypt. Settles the moment he selects Egypt in HackerOne's payment setup: the form shows whether local or priority delivery is offered at all.
- **Bugcrowd SWIFT to Egypt.** Their minimum table is organised by merchant region, not destination. Settles when the bank details are entered in Bugcrowd's payout form.
- **Intigriti minimum payout.** Not published in the help centre. Settles on the Payouts page after the first acceptance.
- **Whether an Egyptian Visa *credit* card accepts PayPal's sweep, and whether a Payoneer USD receiving account can be linked as PayPal's "US bank account".** Both are plausible and neither is documented. Settles with one small test transfer before any bounty is routed there.
- **Veriff with an Egyptian national ID.** Veriff's coverage table supports Egyptian passports normally; the ID card is "supported in non-Latin script upon request with the Enterprise Plan". Settles by using the passport for HackerOne's ID check.

## Sources (all read 2026-12-06)

- HackerOne, Payment Preferences — https://docs.hackerone.com/en/articles/8395720-payment-preferences
- HackerOne, Payment FAQs — https://docs.hackerone.com/en/articles/8399426-payment-faqs
- HackerOne, Tax Forms — https://docs.hackerone.com/en/articles/8395744-tax-forms
- Veriff, supported countries — https://www.veriff.com/supported-countries
- Bugcrowd, Setting Up Payment Methods — https://docs.bugcrowd.com/researchers/payments/setting-up-payment-methods/
- Bugcrowd, Setting Up Bank Transfer Payment Method — https://docs.bugcrowd.com/researchers/payments/setting-up-payment-methods/setting-up-bank-transfer-payment-method/
- Bugcrowd, Submitting Tax Form for Non-US Person (Individual) — https://docs.bugcrowd.com/researchers/payments/setting-up-payment-methods/submitting-tax-form-for-non-us-person-individual/
- Bugcrowd, Payment Frequency and Threshold — https://docs.bugcrowd.com/researchers/payments/setting-up-payment-methods/setting-up-payment-frequency/
- Bugcrowd, Payment Methods FAQ — https://docs.bugcrowd.com/researchers/payments/frequently-asked-questions-payment-methods/
- Intigriti, Payout methods — https://kb.intigriti.com/en/articles/3379502-payout-methods
- Intigriti, Payout lifecycle — https://kb.intigriti.com/en/articles/3379564-payout-lifecycle
- Intigriti, ID Verification Process — https://kb.intigriti.com/en/articles/5378971-id-verification-process
- YesWeHack, Rewards: billing & withdrawals — https://helpcenter.yeswehack.io/en/articles/376650-rewards-billing-withdrawals
- MangoPay, Country restrictions — https://docs.mangopay.com/guides/users/country-restrictions
- Wordfence, Bug Bounty Program — https://www.wordfence.com/threat-intel/bug-bounty-program/
- Patchstack, Bug Bounty — https://patchstack.com/bug-bounty/
- PayPal Egypt, Receive Funds and Automatic Transfer Agreement — https://www.paypal.com/eg/legalhub/paypal/recpymt-full?locale.x=en_EG
- Payoneer, Pricing — https://www.payoneer.com/pricing/
- Payoneer, Egypt and the Arab world — https://www.payoneer.com/ar/resources/payoneer-in-the-arab-world/
- IRS, United States income tax treaties A to Z — https://www.irs.gov/businesses/international-businesses/united-states-income-tax-treaties-a-to-z
