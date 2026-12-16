# Temu estate-record corrections - 2026-12-10

Two facts for the estate, not for this lane's working notes. Both were read from the
programme's own pages at the times stated. Land them where lanes actually read.

---

## Correction 1 - the partner API exclusion note is wrong and has been steering lanes away

**Strike this from the estate record:**

> Temu partner shop API IDOR/BOLA excluded since 2024-03-12

**Record this instead:**

> Temu, partner.temu.com: **in scope, maximum severity Critical, bounty eligible, in scope
> since 2026-09-28** (CSV `created_at` 2026-09-28 08:23:37 UTC), **0 resolved reports** as of
> the read. Source: hackerone.com/temu/policy_scopes, "View changes (Last updated on September
> 28, 2026)", read 2026-12-10 07:06 EET. No partner-API exclusion appears anywhere on the live
> scope page, the CSV, or the programme's out-of-scope lists.

Why it matters: partner.temu.com is the newest in-scope surface on this programme and the only
one added inside the last 90 days. The stale note has been turning lanes away from it.

The related live facts, same read:

| Asset | In scope since | Resolved reports |
| --- | --- | --- |
| www.temu.com | 2023-11-03 | 22 (59%) |
| com.einnovation.temu (Android) | 2023-11-22 | 5 (14%) |
| 1641486558 (iOS) | 2023-11-22 | 1 (3%) |
| seller.temu.com | 2025-06-26 | 8 (22%) |
| ads.temu.com | 2026-07-09 | 0 (0%) |
| partner.temu.com | 2026-09-28 | 0 (0%) |

Six assets, all Critical, all bounty eligible. `hackerone.com/teams/temu/assets/download_csv.csv`,
6 rows, read 2026-12-10 07:06 EET.

---

## Correction 2 - state the unscoped-subdomain rule as a rule, not as today's list

**The rule:**

> An unscoped subdomain is not an authorised target. Only the assets listed on the scope page
> are authorised. The programme's sentence "Ask the program team before submitting
> vulnerabilities on unscoped subdomains" is a **submission** rule, not a permission: it tells
> you what to do if you ever find something on an unscoped host, and it does not make that host
> a lawful target. A host that appears inside a shipped bundle is not in scope because the code
> path is shared; the application being the same is exactly the trap.

Read 2026-12-10 07:05 EET at hackerone.com/temu, section "Program Rules". It sits next to two
other binding rules quoted here so the rule is read in context:

> Only interact with accounts you own or with explicit permission of the account holder.

> Social engineering (e.g. phishing, vishing, smishing) is prohibited.

**Hosts the rule catches today** (all named inside the partner or seller bundles, none among the
six in-scope assets):

- partner-us.temu.com
- partner-eu.temu.com
- seller-eu.temu.com
- agentseller-us.temu.com
- app.temu.com
- agentseller.temu.com

The next hostname that turns up inside a bundle follows the same rule without needing a new
note. Check it against the six-asset list before a request, every time.

Note also what the rule does *not* cover: the bundles themselves are served from
static.kwcdn.com and bstatic.kwcdn.com, which are not Temu assets at all. Reading a public
bundle that an in-scope page loads is passive collection; no finding is ever filed against
those CDNs.
