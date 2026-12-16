# Scope - Cloudinary (Bugcrowd)

**Commits to:** `programmes/cloudinary/scope.md`

- Platform: Bugcrowd
- Programme: https://bugcrowd.com/engagements/cloudinary
- **Scope read: 2026-12-07 02:46 EET**, live, from the rendered programme page itself.
- Programme page last updated 2025-01-27. 217 vulnerabilities rewarded, average payout $3,750 over the last three months.

## In scope - Tier I

Bands as published: P1 $7,000 / P2 $2,000-4,000 / P3 $500-2,000.

| Asset | Category |
| --- | --- |
| https://cloudinary.com/console | Ruby on Rails website |
| https://api.cloudinary.com | API, JSON |
| https://res.cloudinary.com | API, JSON |

## In scope - Tier II

Bands as published: P1 $500-1,000 / P2 $0-500.

| Asset | Category |
| --- | --- |
| https://mediaflows.cloudinary.com | API, AWS, website |
| https://dimensions.cloudinary.com | API, website |

## Out of scope

| Asset |
| --- |
| https://support.cloudinary.com |
| wiki.cloudinary.com |

## The clause that decides this programme

> Testing is only authorized on the targets listed as In-Scope. Any domain/property of Cloudinary not listed in the
> targets section is out of scope. This includes any/all subdomains not listed above.

This is a five-host allowlist, not a wildcard. A name that certificate transparency returns under cloudinary.com is out
of scope unless it is one of the five hosts above, so the join must drop it and the recon sheets that carry 2,330
enumerated names are surface, not scope.

## Rules of engagement

- The account must be created with an `@bugcrowdninja` address. The estate holds such an address for Aiven and
  Bugcrowd generally; whether one exists that Cloudinary accepts is not recorded here.
- Submission needs a full description with exploitability and impact, a manual step-by-step guide, and the evidence
  set the programme asks for.

