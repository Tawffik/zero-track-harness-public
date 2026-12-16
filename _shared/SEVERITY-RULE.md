# SEVERITY-RULE.md - the report read once as the triager reads it

**What this is.** The rule that decides what a report is worth before it is filed. Before anything goes to a
programme, the draft is read once the way that programme's triager will read it, and the three questions below are
answered in order. The order is the rule, because the first one kills.

**Where it came from.** His question on 2026-12-10 at 05:52 EET, recorded in main's transcript with reply anchor
`88416316`: «ايه رايك في لو انت تريجار» - what would you think if you were the triager. The first draft read that way
was the Cloudinary report, and the three things a triager pushes on there became the three questions here. His words
and main's answer are the source; this file turns them into a step rather than a memory of one conversation.

**What it is not.** Not a severity scale, and not a substitute for the programme's own published bands. It does not
decide what a bug is worth. It decides whether the claim a report makes is one the programme will pay for, before an
hour is spent filing it.

---

## The rule

Before anything is filed, the draft is read once as the programme's triager would read it. Three questions, in this
order, each one able to end the report or change the number.

### 1. Is the asset named the asset listed?

Read the programme's own scope file, `programmes/<slug>/scope.md`, and the report's asset line side by side. The
question is not whether it is the same company or the same product. The question is whether the string the report
names is one of the assets the page lists.

A programme that lists hosts, rather than a wildcard, is an allowlist. Cloudinary's own scope file puts it in one
sentence: "Testing is only authorized on the targets listed as In-Scope. Any domain/property of Cloudinary not listed
in the targets section is out of scope. This includes any/all subdomains not listed above." Five hosts are listed.
A name that certificate transparency returns under the same domain is surface, not scope.

**No here ends the report as written.** There are two honest routes, and arguing is neither: reorder the report onto an
asset the page does name, or close it with a written negative that says which line it died on.

### 2. Is the impact demonstrated rather than inferred?

The finding is what was shown to happen. The impact is what that means for the programme, and the gap between them is
where a triager writes the word that costs the report its severity: theoretical.

The test is one sentence: name the thing an attacker obtains that they could not obtain otherwise, and point at the
request or the response that shows them obtaining it. If that sentence needs "could" or "an attacker might", the
impact is inferred and the report says so in its own text rather than letting the triager find it.

**No here does not kill the report. It prices it.** File at the severity the demonstrated impact supports, and name the
unproven link in the report itself.

### 3. Is the severity claimed one a triager would defend upward?

A claim is defensible upward when a triager could repeat it to their own programme lead without softening it. A claim
that is one band above what the demonstration supports reads as greed, and it costs credibility on the two questions
above it, which are the ones that decide whether the report is paid at all.

**No here lowers the claim before filing.** The claim is the last thing decided, never the first, and it is decided
from the demonstration and the programme's published band, not from what the finding felt like at 3am.

---

## The worked example: Cloudinary, 2026-12-10

The case that produced the rule. Every fact below is from the record, and each carries where it was read.

**The finding.** A claim token for a Claimable Cloud, minted by `POST https://api.cloudinary.com/v1_1/provisioning/clouds`
and returned in `claim_url`, was carried in the address of the confirmation page,
`https://console.cloudinary.com/users/agent_email_confirmation?token=<token>`. The page's own scripts read that address
through `location.href` and shipped it to third-party analytics and ad-tech endpoints: G2's
`attribution_tracking/conversions/<id>.js` `p=` parameter, AdRoll's `arrfrr`, GA4's `url=`, Parsely's `url=` and
`surl=`, LinkedIn's `px.ads.linkedin.com` `url=`, Facebook's `dl=`, and Marketo's pixel twice, as `_mchHo` and
`_mchQp`. Measured: 170 requests, 60 of them carrying the token, 58 to third parties across 11 hosts. The draft is
`C1-REPORT-DRAFT-1e0bfe86.md`, sha256 `e045f59f`, as sent to him at 05:51 EET (main's transcript, 2026-12-10).

**Question 1, the asset.** `programmes/cloudinary/scope.md`, scope read 2026-12-07 02:46 EET from the rendered
programme page, lists five hosts: `https://cloudinary.com/console`, `https://api.cloudinary.com`,
`https://res.cloudinary.com`, `https://mediaflows.cloudinary.com`, `https://dimensions.cloudinary.com`.
`console.cloudinary.com` is not one of them. The draft argued that the listed apex also serves the page, but the listed
asset is `cloudinary.com/console`, and the page the report names is `cloudinary.com/users/agent_email_confirmation`.
**Answer: no.** This is the line the report bounces on, and it is the first line, not the last.

**Question 2, the impact.** The token leaving the page is demonstrated, request by request, with the endpoints named.
Whether anyone read those third-party logs is not shown, and the draft said so itself. **Answer: partly.** The finding
survives; the impact sentence narrows to what the 58 requests prove.

**Question 3, the severity.** The draft claimed P2. The programme's own published band for Tier I is P1 $7,000, P2
$2,000-4,000, P3 $500-2,000. On a demonstrated leak with a single-use token and a short window, and with the impact
line unproven at the far end, main's reading was P3 as the realistic ceiling with P4 possible. **Answer: no.** P2 as
written reads as greed and would be marked down.

**What the reading changed, before filing.** The asset line moves to `POST /v1_1/provisioning/clouds` on
`api.cloudinary.com`, a target the programme lists word for word, with the confirmation page named as the place the
leak happens rather than the asset that was attacked. That removes the scope dispute instead of arguing it. The claimed
severity drops to P3 as the ceiling. Both changes were made in the draft, not in a reply to a triager.

That is the whole value of the rule: the two things a triager would have said in a week were said here in ten minutes,
while the report was still ours to change.

---

## Where it sits in the path

lifecycle S9 of `_shared/BUG-BOUNTY-LIFECYCLE-2026-12-10.md`. The draft is written at lifecycle S10, read here, revised, and filed at
S11. The pair loops once. If a second reading still changes an answer, the report is not ready and the hour goes
somewhere else.

The reading is recorded where the next lane reads it: the queue row in `submissions/_QUEUE.md`, in the `bar` and
`attacker_win` cells, which already ask what the loss is. The reading adds the asset answer and the severity answer
beside them.

## What is missing

No gate runs this. At `a13b2e58` nothing in the tree refuses a report whose asset line is not in the programme's own
scope file, and nothing records that the reading happened.

Proposed gate, not built: `scripts/triage-read.py`, reading the report's asset line, its claimed severity and
`programmes/<slug>/scope.md`, refusing (a) an asset line whose host is not in the scope file, (b) a claimed severity
with no demonstrated-impact line above it, (c) a report with no reading record in its queue row. Each refusal is a case
this document already carries, because Cloudinary is the seeded example: the draft as written fails (a) and (c) on its
own text.

Until that gate exists, this rule is a step a lane can skip, and a rule a lane can skip is the shape of every hole in
the lifecycle document.

## Every number in this file

| Number | Date | Source |
| --- | --- | --- |
| 170 requests, 60 with the token, 58 to third parties, 11 hosts | 2026-12-10 05:51 EET | main's transcript, the Cloudinary draft as sent to him |
| draft sha256 `e045f59f` | 2026-12-10 05:51 EET | main's transcript |
| five listed hosts, and the allowlist clause | 2026-12-07 02:46 EET | `programmes/cloudinary/scope.md` |
| P1 $7,000 / P2 $2,000-4,000 / P3 $500-2,000 | 2026-12-07 02:46 EET | `programmes/cloudinary/scope.md`, bands as published |
| P3 as the realistic ceiling, P4 possible | 2026-12-10 05:52 EET | main's reading of the draft as triager, relayed to him |
| his question «ايه رايك في لو انت تريجار» | 2026-12-10 05:52 EET | main's transcript, reply anchor `88416316` |
