# Submission rules - the programme's own terms, where a lane drafting a report will read them

**What this is.** The rules a programme publishes about how a report may be sent and what happens when one is wrong, in
that programme's own terms, with the page and the date they were read. A programme appears here when its terms can cost
more than a rejected report: a ban, a forfeited bounty, or an account.

**What it is not.** Not our policy, and not a substitute for the programme's page. Where this file and the page disagree,
the page wins and this file is the thing that is wrong. Every entry carries the URL and the date it was read, so a stale
entry is visible rather than assumed.

**How a lane uses it.** Before drafting a report for a programme with an entry here, read the entry and check the draft
against each line. The estate's own defect class, a number carried by a file reference that does not exist, is a
permanent ban under the first entry below, which makes this file the cheapest thing in the repository to read.

## SR-01 - Firo: AI disclosure, identity-wide bans, three open submissions

**Source.** https://firo.org/guide/bounty-program.html, read 2026-12-12, together with
https://raw.githubusercontent.com/firoorg/firo/master/SECURITY.md. The record is `programmes/firo/scope.json`
(`state: candidate`) and `programmes/firo/SCOPE.md`.

- **AI use must be disclosed in the report itself**, naming which tools were used and for what purpose. Undisclosed AI,
  where evident, is treated as material misrepresentation and may forfeit the bounty and earn a ban.
- **A reference to code that is not in `master`, a fabricated proof of concept, or mass submission is a permanent ban.**
  The page's words for the first two: submissions that cite non-existent files, functions or line numbers are rejected as
  invalid, and repeated submissions of that type result in a ban from the program.
- **Penalties escalate per identity**, and the identity set is named: email, PGP key, GitHub handle and payout address.
  First invalid report is a warning and the lowest review priority; second is a 12-month ban; the permanent cases above
  skip the ladder. A ban follows every identity the submitter is known to use, and evading it extends it permanently.
- **At most three open submissions** under review at a time, and a submitter with prior invalid reports can be
  rate-limited to one.
- **Every report carries** the exact `master` commit hash, file paths and line numbers for each claim, a working proof of
  concept an engineer can run, observed versus expected behaviour, and the submitter's own impact analysis. Pseudocode
  and prose descriptions do not count as a proof of concept.
- **One channel.** PGP-encrypted email to reuben@firo.org, key fingerprint `0186454D63E83D85EF91DE4E1290A1D0FA7EE109`.
  Reports through issue trackers, social media, Telegram or web forms are ignored.
- **Disclosure** follows HackerOne's Disclosure Guidelines. No timeline is stated on the page.

**Why this one is written out in full.** It is the strictest set of terms on file in this estate, and the two failure
modes it punishes hardest are the two this estate has produced: a claim carried by a reference nobody opened, and work
produced by a model without saying so. A lane that drafts for Firo reads this before it writes a sentence.
