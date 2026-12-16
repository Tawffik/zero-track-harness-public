# Review

**The single source for "are we on track". Notion shows it; it does not hold a copy.** Source: his voice note, Telegram
`66090351`. The five sections are his, in his order. Section 0 is his addition of 2026-12-06 (voice `66093966`): the
big plan and today's plan are two different things and both move daily, so today sits above the verdict.

Rules for this file, so it stays a review and not a diary: every line carries a number or a path, and a line with
neither is deleted rather than softened. A section may say "nothing to report" and that is better than filler. If a
section outgrows its lines, the detail goes in the file it links and the review keeps the verdict. One page.

Two rules for the daily read. If nothing moved, the review says nothing moved; a daily file that manufactures
progress reads as jumping from place to place, which is the thing he named as the risk. And section 0 is a header,
not a sixth verdict: it says what is being worked today, the five sections below say whether we are right.

Last reviewed 2026-12-06 11:10 EET against `main` at `b200f00`. Rebuilt from `_shared/BUILD.md`, the harness run
`47629295243` on `f8eec59`, `_shared/FILING-RECORD-2026-12-06.md`, `_shared/MEASURE.md`, `_shared/AHEAD.md` and
`scripts/ahead.py`. Nothing here is copied from a summary of those files.

## 0. Today - Sunday 6 December 2026

| # | Today's line | Lane that owns it | The number that shows it moved | Carried over, and why it did not close |
| --- | --- | --- | --- | --- |
| 1 | Fetch: one scheduled job that pulls endpoints and subdomains and commits what it found | harness lane | **closed 2026-12-06.** `.github/workflows/fetch.yml` runs daily at 04:10 UTC; the first run committed 2,039 subdomains from certificate transparency and 392 endpoints from robots.txt of scope-listed hosts, with `_shared/FETCH-LOG.md` carrying one row per source per run including the zeros | Carried from the 02:52 review. Closed. Caveat kept: crt.sh failed on every root and certspotter carried four of six, so the link is one source away from failing quietly |
| 2 | CVE: name the holder for the CVE and KEV picture and point it at a feed | no lane yet, and naming one is the work | 0 holders, 0 feeds, 0 refreshes (`_shared/BUILD.md` section 1) | Carried from the 02:52 review. Did not close: nothing in the repo assigns it, so it has no owner to move |
| 3 | Hunt: get 1 finding in as a ledger row instead of prose | programme lanes, starting with superdrug | 0 findings arrived as ledger rows; superdrug stands at 9 of 442 cells (2.0%), 10 of 34 assets terminal (`_shared/BUILD.md` section 5) | Carried from the 02:52 review. Did not close: findings still come back as prose in `findings/`, not as the rows `scripts/zt_harness.py` compiles |
| 4 | Gate: get the harness green on `main` again | harness lane | **red.** The ten most recent harness runs all failed; `47629295243` on `f8eec59` died in "Refuse a credential in a tracked file" with 5 hits | New today. It is line 4 because nothing above it can be read as clean while the gate that compiles the numbers is red |

## 1. Right and wrong

**Right**

- The filing record was rebuilt from both mailboxes and all six Zoho portal reports, not from prior summaries:
  39 rows, 11 with a verified verdict, 8 sent with no verdict, 3 Intigriti verdicts excluded as unread, 13 never
  sent, 3 closed before filing, 1 bounced (`_shared/FILING-RECORD-2026-12-06.md`).
- The exclusion is written as an exclusion and not a zero: the three Intigriti rows sit outside the answered
  denominator until a login settles what the portal said, and the four Zoho Open rows are unread, not unpaid.
- `_shared/MEASURE.md` says "rows with a send behind them: 22" and never "filed 22", and prints its accepted count
  as 1 with the payout beside it, because accepted and paid are different words.
- AHEAD = 0.09 on 11 answered submissions, and the three unverified rows put 0.07 to 0.29 around it
  (`_shared/AHEAD.md` section 0; the range is computed from the rows in `scripts/ahead.py`).

**Wrong**

- Zero payout evidenced anywhere. Ten of the eleven answered submissions came back adverse: 3 duplicate, 5
  rejected on programme rules, 2 closed Not an Issue. The eleventh was a vendor-confirmed reproduction and fix
  that paid nothing (S-025, Brainstorm Force ticket #1618020).
- The gate is red on `main`. Harness run `47629295243` failed at the secret scan with 5 hits in tracked files:
  `programmes/superdrug/01-recon/hunt-probes-2026-12-06.md:32`,
  `programmes/wordpress-plugins/findings/wc-vendors-vendor-role-order-write/evidence/wcv-repro/legacy_probe.sh:23`,
  the same folder's `probe.sh:27` and `setup.sh:103`, and
  `programmes/wordpress-plugins/hunts/plugin-read-2026-12-06.md:133`.
- `_shared/BUILD.md` section 5 still reads "nothing filed yet, zero accepted, zero paid" and "Gate: CLEAN, 22
  programmes compiled". The filing record contradicts the first and the run above contradicts the second.

## 2. Are we on track

Measured against the six links in `_shared/BUILD.md` section 1, not against effort.

- **Data**: working. `.github/workflows/harness.yml` compiles the ledger, the lane brief and the flow pairs on every
  push and commits them back.
- **Fetch**: working since 2026-12-06, with the crt.sh caveat above.
- **Duplicate guard**: working as a gate since `0819476`. `scripts/zt_dupe.py` exits non-zero on DUPLICATE or
  UNKNOWN-CLOSED; it held 8 candidates at 02:36 and 1 at 02:45 today. Its false-negative replay blocked 21 of 21
  variants across 3 findings, 0 misses, and the file says plainly that this is a count and not a rate.
- **Report**: manual by design (rule 1). Nothing is sent by an agent.
- **Hunt**: half. Verdicts reach the ledger only in the shape the compiler reads.
- **CVE**: missing. No holder, no feed, no refresh.

Verdict: 3 links working (data, fetch, duplicate guard), 1 manual by design (report), 1 half (hunt), 1 missing (CVE).
The number that decides it did not move: 0 paid.

## 3. What needs adjusting

- **The 5 secret-scan hits are closed, and none of them was a credential.** All five were the scanner's own
  assignment rule reading an `&`-separated form field or a `::` scope operator as a value: a malformed probe token,
  three `curl -d` bodies, and the PHP name `AccessToken::requestHasValidToken()`. Fixed in `scripts/secret_scan.py`
  at `20e7841` with no allow-rule, and the gate has been green since run `47634409144`.
- **`_shared/BUILD.md` section 5** was regenerated from the filing record and MEASURE at `168c2d1`, and its gate
  paragraph now names the green run `47634409144`. Owner: harness lane.
- **Superdrug F9, F11 and F12 are dead** on SD-EX-04, SD-EX-09 and SD-EX-16, and **F1 is parked** until one
  customer field appears in the anonymous schedule (`programmes/_INDEX.md` rows 154 to 157). None of the four waits
  on him any more. **F10** still does: it needs a run from his own connection with the programme headers
  (`programmes/_INDEX.md` row 158). Owner: ours for the four, his for F10.
- **The mcp-use advisory** (SSE auth bypass, verified locally) waits on his explicit go; the file also records that
  the precedent advisory id it once cited, GHSA-7fcv-4hr6-54fw, does not resolve, and that nothing leans on it.
  Owner: his.
- **The exam material and study files** row is parked with no delivery recorded and no date (`programmes/_INDEX.md`
  row 277). Owner: his.

## 4. What is useful, and where to take ideas from

Nothing new today. The standing list, with the source for each line, is `_shared/RESEARCH-SKILL.md`; the method
additions are `_shared/METHOD-ADDITIONS-2026-12-06.md`.

## 5. Where we are falling short

- **The zero line**: 0 paid, and 10 of the 11 answered submissions adverse. That is the number that counts.
- **litellm**: 0 of 364 cells, no `scope.md`, so no grid at all.
- **mattermost**: 0 of 260 cells; 5 of 20 assets carry verdicts the grid cannot hold.
- **aiven**: 0 of 221 cells; 2 claims open and 1 disputed, blocking its only terminal cell.
- **wordpress-plugins**: 430 of 442 cells untouched.
- **15 programmes**: coverage `unknown`, each because no `scope.md` exists.
- **The gate**: 10 consecutive harness runs failed, and 5 tracked files hold credential-shaped strings.
