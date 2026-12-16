# Capital.com - scope

Source: the Capital.com programme page on Intigriti, https://app.intigriti.com/programs/capitalcom/capitalcom/detail,
read live 2026-12-09 from a signed-out fetch. Quoted lines are the page's own words.

- Programme: https://app.intigriti.com/programs/capitalcom/capitalcom/detail
- Platform: Intigriti
- Read: 2026-12-09

## Assets in scope

The page's asset list did not render with its tiers attached. What it rendered is recorded here as rendered, and the
missing tier column is named rather than filled in: two wildcard rows carry "Tier 3", two named rows carry "No bounty",
and the remaining named hosts appear without a tier label in this read.

| Asset class | Covers | Band |
| --- | --- | --- |
| Wildcard | *.capital.com | Tier 3 |
| Wildcard | *.itcapital.io | Tier 3 |
| Named host, no bounty | aff.capital.com, careers.capital.com | No bounty |
| Named host, tier not rendered | go.capital.com, register.capital.com, help.capital.com, relocate-with-us.capital.com, 3cxby.itcapital.io, texis.itcapital.io | tier not rendered |
| Wildcard, tier not rendered | *affiliates.backend-capital.com, *eduapp.backend-capital.com, *education.backend-capital.com | tier not rendered |

A reader should treat the last two rows as hosts the page names, not as hosts it ranks. Re-reading the page in a browser
that keeps the tier column is the way to settle them.

## Out of scope and not eligible

The page states no host-level out-of-scope list in the text this read rendered. What it does publish is a long class list,
grouped on the page, and the parts that shape a decision here are:

- "Reports generated solely by automated vulnerability scanners or tools without manual validation, clear reproduction
  steps, and demonstrated security impact".
- Information disclosure that does not expose sensitive data: version banners, metadata, directory listings, usernames,
  debug messages, `/metrics`, `/status`, `.htaccess`, endpoint names, OpenAPI references, operational metrics.
- API keys, tokens or credentials that are not sensitive or cannot be used to reach sensitive data or privileged actions,
  including properly restricted third-party keys such as Google API keys or Sentry keys.
- CORS misconfigurations unless a browser-based PoC shows access to sensitive data or authenticated actions; reports that
  rely on curl or on manually added or stolen headers are not valid, and the page explains that its authentication uses
  custom headers browsers do not send.
- Clickjacking without proof of a sensitive action, CSRF without meaningful state change, open redirects without token
  theft or auth bypass, host header injection without exploitability, request smuggling without impact, SSRF that cannot
  reach internal systems or metadata, subdomain takeover without proof of claim, content injection that does not change
  executable HTML or JavaScript, self-XSS, reflected file download without impact, file upload without proof of upload and
  accessibility.
- Hardening gaps: missing headers, missing CSRF tokens, missing cookie flags, reverse tabnabbing, autocomplete, password
  policy, rate limiting without demonstrated abuse, XML-RPC, version disclosure, TLS-version-only reports, missing
  certificate pinning.
- Anything previously identified internally, already tracked, publicly disclosed or reported by another researcher; public
  0-day or 1-day issues may be treated as duplicates for weeks while Capital.com remediates.
- Credentials from third-party breaches or from purchased or traded leaks. "Purchasing or obtaining leaked data from
  illicit sources is considered a violation of the program's code of conduct."
- Known issues the page lists as at 02/03/2026: the YouTube API token, and enabling 2FA without email verification.

## Payout, as the page caps it

Bounties are capped per vulnerability type and asset tier, and the page says the cap holds "regardless of CVSS score".
Its maximum caps, in euros:

| Vulnerability | Tier 1 | Tier 2 | Tier 3 |
| --- | --- | --- | --- |
| RCE | 15000 | 7500 | 2250 |
| Server-side injections (SQLi or similar) | 9000 | 6000 | 1500 |
| Read local file content (LFR, XXE) without restrictions | 9000 | 6000 | 1500 |
| RCE in dev infrastructure or an isolated process | 5000 | 2500 | 750 |
| LFR or XXE in dev infrastructure | 900 | 600 | 150 |
| Full-read SSRF | 5000 | 3000 | 1000 |
| XSS | 100 | 100 to 1000 | 50 to 500 |
| IDOR / broken access control | 4500 | 1500 | 500 |
| Business logic | 50 to 1000 | 50 to 1000 | 50 to 500 |
| Subdomain takeover | 100 | 100 | 100 |
| Direct access to production origin bypassing the Imperva WAF | 50 to 100 | 50 to 100 | 50 |

Bounties for mycapital.capital.com are "set at a lower level and assessed on a case-by-case basis". The page's own
overall stats record 1,300 submissions, 106 accepted, an average payout of EUR 733 and EUR 64,446 paid in total.

## Rules that constrain a report

- By participating you agree to respect the Community Code of Conduct, the Researcher Terms and Conditions, the scope, and
  to "Not discuss or disclose vulnerability information without prior written consent (including PoC's on YouTube and
  Vimeo)".
- Not eligible to participate: current Capital.com employees, employees of partner companies, and former employees who left
  less than one year ago.
- Rules of engagement, as rendered: "@intigriti.me: Not applicable", "User agent: Not applicable", "Automated tooling:
  max. 10 requests /sec", "Request header: Not applicable".
- Accounts: self-registration is allowed; Capital.com cannot provide extra demo credits.
- Fix verification bonus: up to EUR 50 for verifying a resolved issue, when requested, at Capital.com's discretion.
- Safe harbour: the rules-of-engagement block this read rendered carries no safe-harbour statement, where the sibling
  A.S. Watson pages on the same platform state "Safe harbour for researchers is applied". Absence recorded, not resolved.

## Automation

"Automated tooling: max. 10 requests /sec" is the whole automation clause: automated tooling is permitted inside that
rate, with no user-agent requirement and no human-in-the-loop condition. Scanner output without manual validation and a
demonstrated impact is excluded, which constrains what a scan can produce, not whether one may run.

