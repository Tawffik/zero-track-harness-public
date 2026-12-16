# Closure register

**What this is.** One row per programme: when it closed, why, what remains, and the file that says so. It exists because the submissions ledger carried eight rows as awaiting a reply when seven were answered, never delivered, or closed without a route to a verdict (`submissions/OUTCOMES.md`, read 2026-12-13). The data was there; no single file answered "is this programme still open, and on what".

**How to read `closed_on`.** A date means a file states that closure, and `source_file` names the file. `-` means no file states a closure: the programme is open, whatever its tier says. A date with no source file is not a closure, and WPScan is the one row where that distinction is load-bearing.

**The rule.** A closure is a fact about a file, not about a conversation. Where the only record is a message, the row says so instead of borrowing the authority of a file.

**Counts at 2026-12-13, `main` at `b5ed5761a`.** 50 programme folders carrying a `STATE.md`, and 55 rows here: 17 closed, of which 16 carry a date in a file and one is marked as resting on a word; 19 open with work behind them; 19 with no attempt file and no lifecycle row at all. Five closed targets have no folder and are here because they were filed and answered.

## Closed, with the reason

| Programme | closed_on | why | what_remains | source_file |
| --- | --- | --- | --- | --- |
| swisscom | 2026-12-11 | Two measured negatives with controls in both directions, the anonymous read and the cross-tenant read on one route; SW-M-AZ-04 closed on evidence. | Four gaps, named in the register rather than smoothed: the sixth object surface `STATE.md` counts is unnamed (a citation gap, not a measurement one); the cross-tenant closure is wider than its evidence, one route in one direction against a claimed five in both; the club console pair (SW-M-AZ-11) is unmeasured and needs an authorised club; the board still prints SW-M-AZ-04 as `negative`. | `programmes/swisscom/LIFECYCLE.md` rows 1 to 4 |
| gitlab | 2026-12-11 | Closed on the 2026-12-06 Maven measurement and again after the 11 December run: negative at Guest and Reporter across 60 attempts, no trial report spent. | The 11 December closure is UNPROVEN: it is a sentence in `STATE.md`, the folder has never had an `attempts/` directory, and the commit that recorded it (`9e2ca222a`) touched `STATE.md` alone. The source-read file behind the deactivated-service-account path is in `/downloads/` and not in the tree. `_SUBMITTED.md` S-016 still says filing status `unknown`, so the unspent trial report is the estate's word. | `programmes/gitlab/LIFECYCLE.md` rows 1 and 4 |
| mattermost | 2026-12-09 | Closed as a programme on his decision (MM-5 prepared and not filed), not on the class dying: two filings came back Not applicable, one of them also marked duplicate. | The Playbooks authorization class is OPEN, not spent: three CVEs from Mattermost's own CNA this year, none of them ours, the run-owner-field one a write across a channel boundary fixed after our filing. MM-2 to MM-6 await his word (`BO-09`), and a fourth submission has to settle which platform the programme is on first. | `programmes/mattermost/LIFECYCLE.md` rows 1 to 4 |
| okx | 2026-12-07 | NO-GO: all three filings returned duplicate and every screened class is dead. | The Aptos fee-payer verifier has not been screened. | `programmes/okx/STATE.md` |
| plaid | 2026-12-11 | DEAD on Plaid's own Signal 1.0 bar, not on a measurement: the programme is trial-reports-only until a past-year Signal exists, and his account holds three trial reports across every programme with that bar. | A past-year Signal, or his decision to spend one of the three here. The scope is now written (`scope.json`, 2026-12-12, seven in-scope hosts) and none of it is measured; `_shared/WEB-MEASURED.md` said the folder had no scope object and was corrected on 2026-12-13, the table being the stale side. | `programmes/plaid/LIFECYCLE.md` rows 1 and 2 |
| cloudinary | 2026-12-13 | Class queue exhausted: C09 and C11 closed negative, the fuzzing matrix closed 17 of 18 cells, and the authenticated row closed out of scope on 2026-12-12. | C1 and C2 are PREPARED and wait on his hand to file. | `programmes/cloudinary/LIFECYCLE.md` |
| doctolib | 2026-12-13 | The unauthenticated surface closed negative on all three qualifying classes. | The authenticated surface is blocked on two accounts; the tier is paused, not dead. | `programmes/doctolib/STATE.md` |
| tiktok | 2026-12-12 | The anonymous surface is dead: the signing gate fails closed. | Nothing. | `programmes/tiktok/LIFECYCLE.md` row 1 |
| reddit | 2026-12-12 | Private profile listings closed negative. | Nothing. | `programmes/reddit/LIFECYCLE.md` row 1 |
| soundcloud | 2026-12-12 | Date-of-birth read through the API closed negative. | Nothing. | `programmes/soundcloud/LIFECYCLE.md` row 1 |
| google-vrp | 2026-12-06 | Closed without a test: scope read, no test surface reached. A documented dead end, not a verdict on the target. | A direct-object-reference demonstration would need two identities. | `programmes/google-vrp/STATE.md` |
| vercel | 2026-12-06 | Four surfaces mapped and closed on evidence, no candidate, and no request went to a Vercel host. The middleware report never left: Gmail blocked the executable file twice. | Nothing on this class. | `programmes/vercel/STATE.md`, `submissions/OUTCOMES.md` O-26 |
| spectra-blocks | 2026-12-08 | Reproduced and fixed: release 1.0.18 carries the fix. | Nothing. | `submissions/OUTCOMES.md` O-14 |
| homebase | 2026-12-11 | Closed with no route to a verdict. | Nothing. Re-open only if a route appears. | `submissions/OUTCOMES.md` O-23 |
| redline fire watch | 2026-12-11 | Closed with no route to a verdict. | Nothing. | `submissions/OUTCOMES.md` O-24 |
| drivuno | 2026-11-30 | Never delivered: both publisher addresses returned 550. | Nothing; the address is dead. | `submissions/OUTCOMES.md` O-25 |
| wpscan | 2026-12-12 | Credited, submission #68799, request 12071477. | **Closed on a mailbox sweep's word and not on a file.** No row exists in this repository, so this line is the only record. | todo update 2026-12-12 11:27, no repo file |

## Open, with what remains

| Programme | tier | why | what_remains | source_file |
| --- | --- | --- | --- | --- |
| ably | live | Four passes closed negative, each with a control that passed first: Control API cross-account read, capability matcher, signed cross-app token, realtime metachannel. | The fifth pass is running and has no verdict yet. | `programmes/ably/STATE.md` |
| vinted | live | Cross-member listing comparison blocked: selling needs a phone and the second account auto-locked. | `test-escalations.vintedgo.com` is the next surface, as the file's own next-steps list says. | `programmes/vinted/STATE.md` |
| shopify | live, one identity behind the login | Four measurements taken: a cross-tenant negative and a closed 2x2. | Four rows are open; a dev store exists and the paid-store half needs his go-ahead. | `programmes/shopify/STATE.md` |
| superdrug | open | Four filings answered (one informative, two out of scope with the verdict unread, one withdrawn); 14 rows closed with the evidence named and 17 open in some form. | 7 open-blocked, 4 open-pending, 10 refused by choice, 2 running. | `programmes/superdrug/LIFECYCLE.md` |
| zoho | open | Four submissions Open with bounty Pending since 2026-11-30, each with one programme holding line; two further reports came back Not an Issue. | The four replies. No chase goes out until the wording is his. | `submissions/OUTCOMES.md` O-18 to O-21 |
| aiven | recon, one candidate package | 9 closed-negative, 4 closed, 2 blocked, 1 unmeasured across 27 rows. | klaw needs one live reproduction; S-004 is filed and its filing status is unknown. | `programmes/aiven/LIFECYCLE.md`, `submissions/_SUBMITTED.md` |
| perlego | recon | 18 attempts; two reports filed on HackerOne, 4290429 and 4290463. | Both unclaimable until the trial claims free up on 2027-02-18, and must be claimed before the invitation expires. | `STATE-NOW.md:54` |
| hubstaff | no tier | 12 attempts; rows 1 and 3 closed with evidence, row 2 closed negative on 2026-12-12. | The no-finding report is still owed, and `_shared/PLAN-REGISTER-2026-12-11.md` section 0 settles which account the saved session is. | `programmes/hubstaff/LIFECYCLE.md` |
| mcp-use | held | One finding sent 2026-12-03, no answer, no acknowledgment. | One follow-up, and only with his wording. | `submissions/OUTCOMES.md` O-22 |
| hookdeck | recon, one measured surface, no account | The payable class is BLOCKED-ON-OWNER, not negative. | The DPA he must sign before an account exists. | `programmes/hookdeck/STATE.md` |
| ovhcloud | recon-only | Four attempts measured, all negative; the signed-header surface is BLOCKED-ON-AUTHORITY. | A credential only he can issue. | `programmes/ovhcloud/STATE.md` |
| make-com | recon-only | 5 measured-not-a-finding, 1 blocked; the 2026-12-09 attempt closed on a second account in its own organisation. | That second account. | `programmes/make-com/STATE.md` |
| iciparisxl | recon-only | Two rows closed negative on a storefront off the Akamai network. | No brand account registered, so the account surface is untouched. | `programmes/iciparisxl/STATE.md` |
| marionnaud | recon-only | Row 3 measured and closed negative on 2026-12-08; the first 32 hex characters differ and the last 16 are identical. | No brand account registered. | `programmes/marionnaud/STATE.md` |
| theperfumeshop | recon-only | Row 7 closed negative and the user-scoped class closed EXCLUDED-BY-CLASS on the programme's own words. | No brand account registered. | `programmes/theperfumeshop/STATE.md` |
| temu | live, no account, no lane | Scope read 2026-12-09; the file replaced a stale recon-only claim on 2026-12-10. | Whether a scripted session can be held at all: the app signs requests with `anti-content` and `_bee`. | `programmes/temu/STATE.md` |
| wordpress-plugins | held | Five filings rejected, four on rule 3.9 and one on rule 4.2 with the appeal answered; `wc-vendors` is reproduced and closed on the queue gate. | Nothing staged. `PAYOUT.md` written 2026-12-05 from the programme's terms. | `programmes/wordpress-plugins/STATE.md` |
| litellm | recon-only | Zero candidates: the one divergence in the parity read is fail-closed and safer than the baseline, so it is a note and not a finding. | Nothing until a lane opens the VDP form. | `programmes/litellm/STATE.md` |
| eternal | closed on the evidence | Referred to as closed on the evidence in Plaid's `STATE.md`; its own file carries no closure date. | Nothing, but the closure rests on a cross-reference rather than its own line. | `programmes/eternal/STATE.md`, `programmes/plaid/STATE.md` |

## No attempt file, no finding, no lifecycle row

These are not closures and are not dead. They are the programmes where nothing has been measured, so there is no state to contradict and nothing to prune. Listed so that "not in the register" never means "not a target".

| Programme | tier | source_file |
| --- | --- | --- |
| airwallex | no tier | `programmes/airwallex/STATE.md` |
| aswatson | active | `programmes/aswatson/STATE.md` |
| automattic | recon-only | `programmes/automattic/STATE.md` |
| bitwarden | no tier | `programmes/bitwarden/STATE.md` |
| capital | recon-only | `programmes/capital/STATE.md` |
| classdojo | no tier | `programmes/classdojo/STATE.md` |
| doit | no tier | `programmes/doit/STATE.md` |
| firo | no tier | `programmes/firo/STATE.md` |
| github | no tier | `programmes/github/STATE.md` |
| intigriti | recon-only | `programmes/intigriti/STATE.md` |
| lido-lend | no tier | `programmes/lido-lend/STATE.md` |
| phrendly | no tier | `programmes/phrendly/STATE.md` |
| riot-games | no tier | `programmes/riot-games/STATE.md` |
| rowi | recon-only | `programmes/rowi/STATE.md` |
| ssv | recon-only | `programmes/ssv/STATE.md` |
| studocu | no tier | `programmes/studocu/STATE.md` |
| temu-2fa | no tier | `programmes/temu-2fa/STATE.md` |
| volkis | recon-only | `programmes/volkis/STATE.md` |
| ankr | recon-only | `programmes/ankr/STATE.md` |

## Three that cannot be checked from this repository

| Item | state | why it cannot be checked |
| --- | --- | --- |
| The HIS-WORDS list, eighteen and four, items 39, 72, 87, 89 and 114 among them | unverified | `HIS-WORDS-3D.md` lives in `Tawffik/agent-reference`, not here. Neither confirmed nor denied. |
| Intigriti L-04 and L-05 | unverified | Blocked on a six-digit code from an authentication app; the vault holds no Intigriti secret and nothing was enrolled or guessed. |
| Perlego's claim window | unverified in the record | The two filings are in `STATE-NOW.md:54`, but the "cannot claim before 2027-02-18" date exists only in a todo update. |

