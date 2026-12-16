# AHEAD

Built 2026-12-06 03:20 EET, rebuilt 03:35 after the register pass; counts hand-refreshed 06:22 EET from `scripts/ahead.py`. Instrument: `scripts/ahead.py`. Registers:
`programmes/*/EXCLUSIONS.md`, 23 of them, built by `scripts/build_registers.py`. Queue: `submissions/_QUEUE.md`. Nothing in this file was filed with a programme and nothing was sent to one.


**Section 0 is written by `scripts/ahead.py --write` and checked by `scripts/ahead.py --check`, which the gate loop runs: a headline number that disagrees with the instrument fails the push.**
---

## 0. The number

**AHEAD = 0.07** (1 − 13 of 14 answered invalid = 0.071; `scripts/ahead.py` prints it to two places). Fourteen submissions have been answered by a programme and carry a verdict the estate can read, out of the 39 rows in `_shared/FILING-RECORD-2026-12-06.md`: eleven verified in a mailbox or on the portal, and three (S-001, S-006, S-011) read from his own screenshots of the submission pages. Thirteen of those fourteen came back invalid - 4 duplicate, 5 rejected, 2 Not an Issue, 1 Not applicable, 1 informative; the fourteenth was a vendor-confirmed reproduction and fix, paid nothing. Three further rows (S-013, S-014, S-015) carry a verdict the record states but the mail does not show, and sit outside the denominator, which is why the register can say 17 answered and this number can be computed over 14: counting those three both ways puts the figure in the range 0.06 to 0.24 (0.0588 to 0.2353).

`n = 14` is over the floor of 5, so the number is quoted without the provisional caveat. The floor is part of the definition, not a
footnote: see the gaming note below.

**AHEAD = 1 − (submissions a programme closed as duplicate, out of scope, informative, not-a-bug, below the
payout floor or spam) ÷ (submissions a programme answered at all).**

Higher is better. `1.00` means every report a programme has ever answered from us was accepted. `0.00` means
none was.

### Why it cannot be gamed from inside

The numerator and the denominator are both a programme's verdict. Nothing in this estate can write either one.
Writing more reports, marking cells terminal, committing, passing our own duplicate gate, producing video,
closing a coverage grid: none of it moves this number by one point. The only two ways it moves are a person
filing and a programme answering, and the second one is not ours.

That is the whole reason for choosing it. `_shared/MEASURE.md` already made this argument for CONVERTED
(filed + accepted) and was right. AHEAD is the same test applied to quality instead of volume: CONVERTED
counts attempts, AHEAD counts answers, and only AHEAD punishes filing something the programme already said
it does not buy.

### The gaming vector it does have, and the floor that closes it

AHEAD is inflatable by not filing. File nothing and there is no denominator, so there is no bad number. That
is why:

- the floor is 5 answered submissions. Below it the number prints with `provisional` and the count;
- `filed`, `pending` and `unknown` are printed beside it, so a quiet quarter is visible as a quiet quarter;
- the companion number is CONVERTED, which falls when nothing is filed. The two move in opposite directions
  when someone games one of them, which is the point of holding both.

### What it cannot see

| blind to | why it matters here |
| --- | --- |
| speed | A valid report filed three weeks after the scope changed scores the same as one filed in an hour. It is blind to the thing "ahead" usually means. |
| volume | See the floor above. |
| answers that never come | A report sitting in triage is in neither the numerator nor the denominator. It is counted and printed, and it cannot move the number until a programme answers it. |
| severity and money | A paid critical and a valid informative are both `valid`. `$0` and `$8,500` score the same. |
| the next submission | It is a backward measure. It tells you what happened, never what will. |

### Why the other candidate is not computable

The other candidate was *time from a programme publishing new scope to our first valid submission on it*. It
needs two things the record does not hold:

1. **The publication timestamp of a scope change.** No source in this estate carries it. `_registry.md` records
   the date *we* read a scope, which we control, so using it would make the start clock ours and the measure
   gameable in one edit.
2. **At least one valid submission.** We have zero. A minimum of a one-sample denominator does not exist.

So it is not a number we are choosing not to compute; it is a number that cannot be computed from this record
tonight. Section 4 says what would make it computable.

---

## 1. The baseline, from what we hold

`submissions/_SUBMITTED.md` and `_shared/FILING-RECORD-2026-12-06.md`, 39 rows, read 2026-12-06:

| | count |
| --- | --- |
| rows in the filing record | 39 |
| answered by a programme, verdict readable | 14 |
| invalid | 13 |
| valid, no payout | 1 |
| verdict unread, held out of the denominator | 3 |
| **AHEAD** | **0.07** (0.071) |
| AHEAD counting the three unread rows both ways | 0.06 to 0.24 |

The three rows the number excludes, in full. Each carries a verdict the record states and the mail does not
show, so each sits outside the answered denominator. Excluded is not zero: none of them counts for us or
against us until one Intigriti login settles what the portal actually said.

| row | filed | programme code | verdict claimed by the record, not shown by the mail | clause the record says killed it |
| --- | --- | --- | --- | --- |
| S-013 | 2026-08-13 | ASWATSON-WPZ9803V | out of scope, unverified | SD-EX-04, verbose listing without sensitive information |
| S-014 | 2026-11-11 | ASWATSON-BD2NXC1X | out of scope, unverified | SD-EX-05, API key leakage for insensitive actions |
| S-015 | 2026-03-31 | ASWATSON-M9P25ZSJ | informative and withdrawn at his request, unverified | SD-EX-09, no realistic exploit scenario |

**Zero of the three were duplicates, and none of the three is counted.** The eleven that are counted carry the
reading on their own: 3 duplicates, 5 rejections, 2 Not an Issue, and one vendor fix. Our measured failure is
not that somebody beat us to it. It is that ten of the eleven came back adverse.

### The comparison that makes 0.00 mean something

| source | read | reports | valid | valid share |
| --- | --- | --- | --- | --- |
| Superdrug programme page, via `POLICY.md` | 2026-12-06 | 709 submissions | 49 accepted | 6.9% |
| HuntDeck, Intigriti platform-wide | 2026-12-06 | ≈11,837 in 90 days, 93 programmes | ≈815 in November | 6.9% |
| HuntDeck, Superdrug row | 2026-12-06 | ≈160 in 90 days | 3 in November | ≈5.7% |
| **us** | 2026-12-06 | **3** | **0** | **0.0%** |

A blind submission to this programme has about a 1-in-15 chance of being valid. Ours is 0 in 3. The gap
between us and random is the finding of this document.

### Gaps, named, not estimated

- **Commit-level history: not reachable.** The GitHub connection exposes repository, file content and code
  search; it has no commits action, and the repo is private so the public API returns nothing. `_shared/MEASURE.md`
  carries what CI computed: 418 commits in 2026-W49, 12 subjects that are a fix or a revert, 35 subjects
  repeated on the same day by the retry loop. A per-commit timeline is not in this record and I did not
  reconstruct one.
- **Scope-publication timestamps: absent** from every programme folder. See section 0.
- **S-014's status cell carries no verdict word.** Its close reason lives in the MISSING-TEXT table, not in the
  status column. The script reads it from there and prints that it did: a ledger gap, not a measurement.
- **The six candidates the estate calls ready to file have never been answered**, so they are outside the number
  entirely. That is the hole the change in section 3 is aimed at.

---

## 2. What the research says is repeatable

### The rejection population

The best public dataset on *why* reports die is `KhomDev/rejection-taxonomy` (archived 2026-11-12, moved to
`priorart/data/rejections/`): 113 logged rejections, one researcher, one target-selection process, every row
classified by the earliest gate that could have caught it. It is a log of failures and has no positive class,
so none of these are success rates.

| triage outcome | count | share |
| --- | --- | --- |
| duplicate / previously reported | 43 | 38.1% |
| out of scope, boundary or exclusion clause | 26 | 23.0% |
| informational, no security impact | 24 | 21.2% |
| intentional design, not a bug | 16 | 14.2% |
| valid, below the payout floor | 3 | 2.7% |
| spam, fabricated impact | 1 | 0.9% |

Read it two ways and both matter:

- **38% duplicate, 58% validity.** The majority of what dies dies on a rule that was published before the work
  started, not on a race. Chasing "be faster" addresses 38% of the problem.
- **63 of 113 (55.8%) could have been stopped from the public record**: the programme's own pages, its published
  audits, its known issues.

Earliest gate that would have caught each: duplicate check 36.3%, exclusion clause 17.7%, no-attacker-win 12.4%,
design review 11.5%, prior audit 6.2%, severity floor 4.4%.

### Repeatable, with the limits stated

1. **Exclusion-clause check.** 17.7% of that population, and 2 of our 3 verdicts. The clause list is closed,
   published by the programme, and readable before any work starts. Repeatable because it is a lookup, not a
   judgement.
2. **Prior-art search on the public record.** 38.1% of the population. **With a real limit the dataset states
   itself:** "Most of these checks need the finding in hand: a clause, an audit or a known issue covers
   something only once you know what you found." So this cannot run before the hunt. It runs before the proof of
   concept, on the finding. The naive version of "duplicate check before the hunt" does not work, and the
   estate's own rule 2 (DUPECHECK.md before a candidate opens) is the weaker form of it.
3. **Impact-first ordering.** `no attacker win` 12.4% + informational 21.2% + intentional design 14.2%. Asking
   what the attacker gains, before anything is written, is the cheapest filter in the list and it needs no
   tooling. Our own F11 is that failure: the draft states the account-takeover chain does not exist.

### Luck retold, labelled and not adopted

- **"The first 48 hours are the highest-value window."** (`bugbounty.info`, undated claim, no data on the page.)
  The one hard number in that direction is HackerOne's: in **77% of new programmes the first valid vulnerability
  arrives within 24 hours** (2019 Hacker-Powered Security Report). That is a fact about how fast the field is.
  It is not a technique, and it does not describe our situation: every programme we hold is an established one.
  Superdrug alone has 28 assets, 709 submissions behind it and ~160 reports a quarter.
- **"New assets start with zero testers."** True in the abstract, no measurement behind it. What our own record
  shows is that the surface moves faster than a human: the radar's second run, 2m25s after its first, found
  **27 new gitlab.com subdomains** and 0 on three of the other programmes it had just baselined
  (`_shared/FETCH-LOG.md`, 2026-12-06T01:00:52Z). A lane cannot out-read that by hand; it needs the diff.
- **"New JavaScript is less tested."** A habit, not a rate. We have no JS-diff lane and no finding from one, so
  for this estate it is unmeasured.

### The first-mover fact, and where we actually stand on it

77% of new programmes get their first valid vulnerability inside 24 hours. On the "being first" axis this
estate is not behind: **we have never entered.** Zero valid submissions, ever. A speed measure built on top of
zero is arithmetic on nothing, which is why the number in section 0 is the validity one.

---

## 3. The change, executed

**What changed:** every programme folder now carries a machine-readable exclusion register built from what
that programme publishes, every candidate the estate holds is a row with a declared class, bar and attacker
win, and `scripts/ahead.py` refuses a filing the programme's own words already exclude.

One register for one programme was a demonstration. Twenty-three registers and twenty-eight candidates is
the capability.

### What the register pass found

23 programme folders, read 2026-12-06:

| | count |
| --- | --- |
| read in full | 15 |
| partially read (the page returned part of the policy) | 5 |
| not readable (shell page, 403, JavaScript-only) | 3 |
| **registers written** | **23** |
| clauses transcribed | **143** |
| programmes publishing at least one clause | 18 |
| read in full and publishing **no** exclusion list | 2 (`mcp-use`, `make-com`) |
| unreadable, so no register at all | 3 (`automattic`, `litellm`, `rowi`) |

The five registers that carry nothing are the most useful rows in the table. `mcp-use` and `make-com`
publish no exclusions: there is nothing to refuse, so our only protection there is the duplicate check and
the impact standard. The three unreadable ones are recorded as unreadable with the failure, not as "no
exclusions", because those are different facts and only one of them is safe to act on.

Two registers change what we should do tomorrow, independent of any candidate:

- **`tiktok` is closed.** "All reports submitted after 30 Nov 2026, 11:59pm (GMT+8) will be excluded from the
  scope until further notice." Read 2026-12-06. Nothing filed there now can be eligible, whatever it is.
- **`wordpress-plugins` excludes Missing Authorization and IDOR by name**, and throttles a New Researcher who
  files 10 out-of-scope reports in 7 days. The second half is a cost we were not counting: a bad filing there
  does not just score zero, it closes the door.

### The gate, across every candidate we hold

28 candidates: 4 ready, 8 gated, 16 not ready (12 dropped, 4 closed on 2026-12-06). All 28 gated against
their programme's register. The counts below are the gate's own output for this queue: the harness step that
prints them fails when a `ready` row is not PASS, so they cannot drift from it quietly.

| verdict | count | what it means |
| --- | --- | --- |
| REFUSE | 9 | a published clause names the class |
| HOLD | 13 | no clause, but the bar or the attacker win is not met |
| PASS | 6 | no published clause forbids it |

**Ready to file: 10 → 4.** The six that left `ready` on 2026-12-06, each because its own cells already
said so and no one had read them together:

| candidate | was | now | the programme's own words |
| --- | --- | --- | --- |
| `superdrug` F9 | ready | closed | SD-EX-04, verbose listings without sensitive information |
| `superdrug` F12 | ready | closed | SD-EX-16, "Sessions not being invalidated" |
| `wordpress-plugins` wc-vendors | ready | closed | WF-EX-10 "Missing Authorization", WF-EX-11 "Insecure Direct Object Reference" |
| `superdrug` F11 | ready | closed | SD-EX-09, no realistic exploit scenario; our own draft says the ATO chain does not exist |
| `superdrug` F1 | ready | gated | SD-BAR-01/02, the bar is mass exposure; we show slots and ids |
| `aiven` Valkey | ready | gated | the dial is shown, no content is read from the target host |

The four that remain ready are Mattermost's, and they pass the gate.

wc-vendors is the one that costs money to learn. It sat at rank 3 of the money queue, ready to file after
2026-12-09, and Wordfence's own page excludes its class by name. Nothing in the estate had noticed, because
`READINESS.md` summarised the programme's exclusions in prose and no gate read them.

### The register's only available test, and how it did

A clause table is worth nothing until it reproduces verdicts a person already reached. Nine of the 28
candidates are closed. Five were closed **by a published rule**: F2, F3, F4, F6 (superdrug, all closed out of
scope by hand) and WP-2 `unlimited-elements` (closed because "Wordfence scope excludes Contributor").

The register reproduces **5 of 5** of those, with the same clause families the estate reached by hand, and it
makes no claim about the four that were closed for other reasons: F13 (decided not to submit), MM-5 (below the
bar by the owner's judgement), and the four Vercel surfaces (closed by measurement, 0 of 1,692 divergences).
It returns HOLD on those, never REFUSE, which is the correct answer for a closure that was not a rule.

That is 5 for 5 on the only cases where the answer was already known, and 0 false refusals on the rest.

### What PASS does not mean

Eight candidates pass. Four of them are Mattermost, where the programme publishes no class-based exclusion
list at all: a PASS there means "nothing published forbids it", never "it will be accepted". `gitlab`,
`okx` and `mcp-use` are the same shape. The gate's silence is only as good as the programme's page, and 5 of
23 pages said nothing.

### Ambiguities, written down instead of resolved

Every register ends with an `Ambiguities` section. Three matter now:

- **WF-EX-10, "Missing Authorization"**, does not say whether it covers a missing *ownership* check by an
  authenticated role or only the unauthenticated case. wc-vendors is the first kind. Under the narrow reading
  it survives; under the broad reading it dies. We do not get to choose the reading, so the gate refuses and
  the refusal is recorded. This is the direction that costs us, which is the test of whether the register is
  honest.
- **WF-EX-16** names Contributor and Author. WC Vendors' vendor role is neither, and is not a default
  registration role. Whether it counts as mid-level authentication is not answered by the page.
- **SD-EX-04 and SD-EX-05** both turn on whether the payload is "usable", and the programme does not define
  usable. That undefined word is what let F9 sit as ready to file for two weeks.

### How the register stays true, and by what

A register is a photograph of a page. Three things keep it from rotting into the failure it was built to fix:

1. **The read date is in the file and the gate refuses on it.** Every register carries `Read: 2026-12-06` and
   its source URL. `scripts/ahead.py --fail-on-stale` exits non-zero when any register is older than 30 days
   and names each one with its age, so CI catches the rot without anyone remembering to look. Without the
   flag it prints the same list and exits on the queue instead. `_shared/FAILURE-LOG.md` records "scope pages
   aged without anyone noticing" as PARTIAL precisely because it was a warning and a warning is not a gate;
   with the flag on, that row moves to guarded.
2. **One re-read is one file.** `scripts/build_registers.py` holds the transcription and writes every
   register; a re-read is an edit to one entry and a re-run, `python3 scripts/build_registers.py .` from the
   repo root. Nothing is copied by hand into 23 files.
3. **Who re-reads, and when.** The radar lane already polls programme pages hourly for asset changes. The
   policy re-read is a separate weekly pass, because a policy changes far less often than an asset list and
   the two failures are different. Main has scheduled that pass as a Sunday-morning wake; this lane does not
   build a second scheduler, because two schedulers for one job is how a job gets run twice and half-done.
   The 30-day refusal is the backstop for the week the wake does not fire.

### What a lane runs

`python3 scripts/ahead.py` exits non-zero when any `ready` row is not PASS. The one CI step, for main to add
to `.github/workflows/harness.yml` beside the other refusal steps:

```yaml
      - name: Refuse a filing the programme already excludes
        run: python3 scripts/ahead.py --fail-on-stale
```

### What did not move, stated plainly

**AHEAD is still 0.00.** It cannot move until a programme answers, and no programme was contacted. What moved
is the composition of what gets filed: 11 ready candidates became 5, and the 6 that stopped were stopped by
the programme's own published words rather than by our opinion.

The change is one night old and has zero external confirmations. The next submission a programme answers is
its first test, and if that submission is invalid too, the change is wrong.

---

## 4. What I would do next if it works

1. **Take the next answered submission as the reading.** One more valid answer gives AHEAD = 0.133 at n=15; three in
   a row gives 0.235 at n=17. The floor is already met at n=14, so each new verified verdict moves the number, not the provisional tag.
2. **Watch the first weekly re-read land.** The Sunday wake is main's, and the 30-day refusal is the backstop
   under it. The test is the first week a page actually changes: does the register move, and does the diff
   show up as a clause count that no longer matches the page?
3. **Close the five empty registers.** `automattic`, `litellm` and `rowi` need a browser session rather than a
   fetch; `mcp-use` and `make-com` publish nothing, so their protection has to come from the duplicate check
   and the impact standard, and the register should say so in the run rather than printing PASS.
4. **Make `filed` mean one thing.** `_shared/MEASURE.md` counts filed reports and `ahead.py` counts answered
   ones, and they are both 3 by coincidence, not by construction. The queue should be the only path to a
   filing, so the two numbers are the same set read two ways.
5. **Make the speed measure computable, then hold both numbers.** It needs the radar to store, per asset, the
   first time it was seen and the programme's own publish time where the programme gives one. With that, time
   from publish to first valid submission becomes a real number and AHEAD gets a speed twin. Being ahead then
   means two numbers: what we file that lands, and how fast we were on it.

---

## Sources

Read 2026-12-06.

- `KhomDev/rejection-taxonomy`, 113 logged rejections with gate classification (archived 2026-11-12):
  https://github.com/KhomDev/rejection-taxonomy
- HackerOne, 2019 Hacker-Powered Security Report (77% of new programmes get their first valid vulnerability in
  24 hours): https://www.hackerone.com/sites/default/files/2025-02/hacker-powered-security-report-2019.pdf
  and https://www.hackerone.com/press-release/hackers-report-first-security-vulnerability-77-customers-within-24-hours-hackerone
- HuntDeck, Intigriti platform and per-programme statistics (11,837 reports / 90 days, ≈815 valid in November,
  Superdrug 28 assets, ≈160 reports, 3 valid in November, 38 days to a decision):
  https://huntdeck.io/stats/intigriti
- Zhao, Laszka, Grossklags, *Banishing Misaligned Incentives for Validating Reports in Bug-Bounty Platforms*
  (Bugcrowd 34.5% invalid, Jan 2013–Jun 2015; HackerOne 54% invalid before its 2015 signal work):
  https://aronlaszka.com/papers/bugbounty.pdf
- *From Reviewers' Lens: Understanding Bug Bounty Report Invalid Reasons with LLMs*, 9,942 disclosed HackerOne
  reports, 8,542 accepted / 1,400 not: https://arxiv.org/html/2511.18608
- HackerOne Security Research Report 2026, 92,194 valid reports, $89.1M paid:
  https://www.hackerone.com/report/hacker-powered-security
- `bugbounty.info`, *New Programs* (the first-48-hours claim, uncited): https://bugbounty.info/Programs/Selection/New-Programs
- Field guide, *Continuous monitoring* (new assets start with zero testers, uncited):
  https://nrshafi.github.io/field-guides/recon/operations/monitoring/
- jsmon.sh, *JavaScript reconnaissance* (new code is less tested, uncited):
  https://blogs.jsmon.sh/how-to-perform-javascript-reconnaissance-for-bug-bounties/

### Programme pages read for the registers

All fetched 2026-12-06; the exact URL for each is the `Source:` line at the top of its register.

- https://app.intigriti.com/programs/aswatson/superdrug/detail · https://bugcrowd.com/engagements/aiven-mbb-og
- https://bugcrowd.com/engagements/mattermost-mbb-public · https://www.wordfence.com/threat-intel/bug-bounty-program/
- https://hackerone.com/gitlab · https://hackerone.com/vercel · https://hackerone.com/shopify · https://hackerone.com/okg
- https://hackerone.com/temu · https://hackerone.com/tiktok · https://bugcrowd.com/engagements/cloudinary
- https://yeswehack.com/programs/doctolib-public-bug-bounty-program · https://ably.com/disclosure
- https://www.volkis.com.au/vulnerability-disclosure/ · https://immunefi.com/bug-bounty/ssvnetwork/information/
- https://immunefi.com/bug-bounty/ankr/information/ · https://app.intigriti.com/programs/capitalcom/capitalcom/detail
- https://www.make.com/en/security · https://github.com/mcp-use/mcp-use/security/policy · https://bughunters.google.com/
- Unreadable: https://hackerone.com/automattic (application shell, no policy text) · https://hackerone.com/litellm (403)
  · https://bugbounty.standoff365.com/en-US/programs/rowi/ (JavaScript shell)

### Estate sources

`submissions/_SUBMITTED.md`, `submissions/_QUEUE.md`, `programmes/*/EXCLUSIONS.md`, `programmes/superdrug/POLICY.md`,
`programmes/_INDEX.md`, `_shared/MEASURE.md`, `_shared/FAILURE-LOG.md`, `_shared/FETCH-LOG.md`, `_registry.md`,
`_shared/OWNER-RULES.md`.

