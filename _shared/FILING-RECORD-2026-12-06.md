# Filing record: evidence, not a filing queue

Corrected 2026-12-06 from live Gmail in both connected mailboxes and all six Zoho portal reports. This record is the input for AHEAD and MEASURE; their parsers must preserve the evidence boundaries below. A mailbox activity notice is not a verdict. Absence of mail is not proof of non-submission.

**An exclusion is not a zero.** The three Intigriti rows are excluded from the answered denominator because their verdict text was not inspected. The same applies to the four Zoho Open rows and the four direct sends with no verified reply: they are unread, not unpaid, and never fold into a total or a zero.

## Count after source verification

| State | Rows |
| --- | --- |
| Sent, final verdict verified | 11 |
| Sent, no final verdict verified | 7 |
| Intigriti final verdict unverified | 3 |
| Sent, bounced, never delivered | 2 |
| Not sent, still open or held | 13 |
| Dropped or closed before filing | 3 |
| **Total register rows** | **39** |

The 11 verified answers are 3 duplicate, 5 rejected, 2 Not an Issue (Z-01 and Z-02, with the reviewer's reason quoted in the row), and 1 vendor-confirmed reproduction/fix. No payout is evidenced. The 7 without a verified final verdict are 4 Zoho Open/Pending and 3 direct emails whose SENT labels are verified but whose vendor receipt is not. Do not call all 7 acknowledged. The four Zoho rows are acknowledged on the portal (1 and 2 December) and undecided; an acknowledgment is not a verdict.

Actor provenance is not recorded. Programme receipts prove submission under the account, not who pressed Submit. Historical reports, including August and March reports, must not be attributed to this estate merely because they were later added to this register. The blanket claim that nothing has ever been filed is false; the narrower claim that the estate itself never submitted is not established or disproved by mail receipts alone.

## Unverified Intigriti verdicts (excluded from the answered denominator)

These three platform activity messages prove that submissions exist, not the final classifications claimed by the old record. Inspect the actual portal verdict before counting them as answered. Physical submitting actor remains unverified.

| Row | Programme | Id | Filed | Claimed verdict, not verified | Mail |
| --- | --- | --- | --- | --- | --- |
| S-013 | Intigriti | ASWATSON-WPZ9803V | 2026-08-13 | **out of scope per the record, not per the mail.** The platform's change notice is in the mailbox; the verdict text is behind the Intigriti login, which was not opened | 19ffab183d383294 |
| S-014 | Intigriti | ASWATSON-BD2NXC1X | 2026-11-11 | **out of scope per the record, not per the mail**, same reason | 1a1cb1549e6378dd |
| S-015 | Intigriti | ASWATSON-M9P25ZSJ | 2026-03-31 | **informative and withdrawn at his request per the record, not per the mail**; the mail shows the message and the change notice, and Intigriti support told him on 2026-03-30 to ask for the close | 19d3daa2cd5954ff, 19d4396b355e12f9, 19d43973c8fcc73a |

## 1. Sent, verdict received (14 rows: 11 verified, 3 read from screenshots)

The table below has fourteen rows. Eleven carry a verdict read in a mailbox or on the portal, which is the number the counts
table above uses; the other three (S-001, S-006, S-011) carry a verdict read from a screenshot on Telegram with no platform id,
and they are counted here as rows and not as verified. Fourteen is the row count, eleven is the verified count, and neither is
the other.

| Row | Programme | Id | Filed | Verdict | Mail or live source |
| --- | --- | --- | --- | --- | --- |
| S-016 | HackerOne / OKG | #4184635 | 2026-11-09 10:30:51Z | duplicate of #3982920, 4 minutes after filing | 1a1bfdc5a0295777, 1a1bfdf63c5989ac |
| S-017 | HackerOne / OKG | #4221874 | 2026-11-20 12:25:01Z | duplicate of #3740178 | 1a1f8ead78b7b375, 1a1f8f23eba813bd |
| S-018 | HackerOne / OKG | #4221973 | 2026-11-20 13:07:13Z | duplicate of #4008893 | 1a1f91175d36e3a7, 1a1f916e6b216d07 |
| S-020 | Patchstack | 44313282-b267-4453-b3fa-5cc27cbc4a67 | 2026-12-02 15:13:15Z | rejected, rule 4.2; appeal answered, AC:H stands, out of scope rule 4.12 | 1a237512b5daec45, 1a2375e2c04962a8, 1a237770230db658, 1a237947bfc95d09 |
| S-021 | Patchstack | 60b38122-27dd-4cfd-9e40-832e5e24e398 | 2026-12-02 15:17:19Z | rejected, rule 3.9 | 1a23754f5b1029db, 1a2375a2792d8339 |
| S-022 | Patchstack | 0195bcaa-5b4a-4afd-b5c7-343a2efcc4bb | 2026-12-02 15:19:20Z | rejected, rule 3.9 | 1a23756c9262977f, 1a2375ae856f449b |
| S-023 | Patchstack | 49dacb33-ef24-4178-8e7c-4036d9b9c67b | 2026-12-02 15:20:47Z | rejected, rule 3.9 | 1a237581ae7b894d, 1a2375a0dd9a0f0a |
| S-024 | Patchstack | e1020c23-ee6b-4f06-9782-be5c0bb21fe8 | 2026-12-02 15:22:00Z | rejected, rule 3.9 | 1a237594037e69ba, 1a2375a3f6dd6cff |
| S-025 | Brainstorm Force (direct) | ticket #1618020 | 2026-12-03 05:24:48Z | reproduced, fix shipped in 1.0.17.1, verified by him 2026-12-04 | 1a23a5cc965e1542, 1a23fdafd12ebe10, 1a241a7ac824d07f |
| Z-01 | Zoho, security@zohocorp.com then the Zoho bug bounty portal - **Zoho Invoice: task delete ignores the project in the URL and deletes another project task** (the report this id actually is; until 2026-12-09 this row was read as the Desk cross-department attachment read) | ZVE-2026-18328; portal 101000009950268 | 2026-11-30 05:10:35 EET, resubmitted via portal 2026-12-01 | Not an Issue; bounty Not eligible. The portal's activity log reads "Sabari N changed Status from Open to Not an Issue" and "BugBounty marked the bug as Not eligible for bounty" at 2026-12-01 13:26:19, and the status chip renders "N/A". Reviewer's reason, quoted: "Upon reviewing the reported behavior, we confirmed that the delete operation enforces permissions based on the project to which the task actually belongs. Although the API accepts a different project ID in the URL, the deletion is permitted only if the user is authorized to access the actual project (or has permission to view all projects). As the reported behavior does not allow deletion of tasks beyond the user's existing permissions, it does not pose a security risk. Hence, we are marking this report as not an issue." - Sabari N, 2026-12-01 13:26:14. Read live 2026-12-09 | https://bugbounty.zohocorp.com/bb/#/bug/101000009950268 |
| Z-02 | Zoho - **Zoho Books: task delete ignores the project in the URL, deleting another project's task** (the report this id actually is; until 2026-12-09 this row was read as the CRM note-attachment read) | ZVE-2026-18330; portal 101000009950276 | 2026-11-30 05:17:09 EET, resubmitted via portal 2026-12-01 | Not an Issue; bounty Not eligible. Activity log: "Sabari N changed Status from Open to Not an Issue", "BugBounty marked the bug as Not eligible for bounty" at 2026-12-01 13:24:57; the status chip renders "N/A". Reviewer's reason, quoted: "Upon reviewing the reported behavior, we confirmed that the delete operation enforces permissions based on the project to which the task belongs. Although the API accepts a different project ID in the URL, the deletion is permitted only if the user is authorized to access the actual project associated with the task (or has permission to view all projects). As the reported behavior does not allow deletion of tasks beyond the user's existing permissions, it does not pose a security risk. Hence, we are marking this report as Not an issue." - Sabari N, 2026-12-01 13:24:51. Read live 2026-12-09 | https://bugbounty.zohocorp.com/bb/#/bug/101000009950276 |
| S-001 | Bugcrowd / Mattermost | id unknown | 2026-12-05 | Not applicable, $0 - no security impact; a public playbook's URL is retrievable by design and the playbook can be made private, which the programme treats as a configuration option that mitigates it | Telegram 80118909 (his own Bugcrowd card); estate summary of the triager's answer 2026-12-07 11:19 |
| S-006 | Bugcrowd / Mattermost | id unknown | 2026-12-07 06:32:48 GMT+0 | Not applicable, and marked a duplicate of an existing report titled "IDOR in Playbooks Plugin allows unauthorized access to Private Channel status updates via getStatusUpdates API"; VRT set to BAC > IDOR > Modify/View Sensitive Information (Complex Object Identifiers GUID/UUID) | Telegram 80118910 (his own Bugcrowd activity) |
| S-011 | Intigriti / Superdrug | id unknown | 2026-12-06 | Informative, by design - the programme team confirmed the loyalty search endpoint's behaviour is intended | Telegram 80118909 (report page, triager's message signed peaches) |

## 2. Sent, no verdict yet (7 without a verified final verdict)

| Row | Programme | Id | Sent | Where it stands | Evidence or boundary |
| --- | --- | --- | --- | --- | --- |
| S-026 | mcp-use, security@manufact.com | - | 2026-12-03 | SENT label verified, mail 1a23c7c3b5560eab; no reply found in either mailbox; vendor receipt unconfirmed | Followed up 2026-12-09 03:46:17 EET on the same thread, now two messages; still no reply |
| S-027 | Homebase, bugbounty@joinhomebase.com | - | 2026-08-02 | SENT label verified, mail 19fbfde1de702e0b; no reply found in either mailbox; vendor receipt unconfirmed | No follow-up authorized by this audit |
| S-028 | REDLINE Fire Watch, info@redlinefirewatch.com | - | 2026-08-01 | SENT label verified, mail 19fbb5ee7b11eabf; no reply found in either mailbox; vendor receipt unconfirmed | Followed up 2026-12-09 03:46:23 EET on the same thread, now four messages; still no reply |
| Z-03 | Zoho, Zoho Desk cross-department attachment read | ZVE-2026-18331; portal 101000009950279 | 2026-11-30 04:44:27 EET | Open; bounty Pending; checked live 2026-12-09; followed up 2026-12-09 03:46:41 (comment 101000009974328), still Open with bounty Pending after the post | https://bugbounty.zohocorp.com/bb/#/bug/101000009950279 |
| Z-04 | Zoho, Zoho CRM note-attachment missing authorization | ZVE-2026-18326; portal 101000009950256 | 2026-11-30 04:46:18 EET | Open; bounty Pending; checked live 2026-12-09; followed up 2026-12-09 03:46:57 (comment 101000009974330), still Open with bounty Pending after the post | https://bugbounty.zohocorp.com/bb/#/bug/101000009950256 |
| Z-05 | Zoho, Zoho CRM DELETE on note attachments | ZVE-2026-18327; portal 101000009950261 | 2026-11-30 06:03:19 EET | Open; bounty Pending; checked live 2026-12-09; followed up 2026-12-09 03:47:08 (comment 101000009974332), still Open with bounty Pending after the post | https://bugbounty.zohocorp.com/bb/#/bug/101000009950261 |
| Z-06 | Zoho, Zoho CRM read-only user deletes note attachments | ZVE-2026-18332; portal 101000009950284 | 2026-11-30 06:19:01 EET | Open; bounty Pending; checked live 2026-12-09; followed up 2026-12-09 03:47:17 (comment 101000009974334), still Open with bounty Pending after the post | https://bugbounty.zohocorp.com/bb/#/bug/101000009950284 |

The Zoho portal submissions all date to 2026-11-30. Dec 1 and Dec 2 were programme comments/status changes, not new resubmissions. Z-01/Z-02 email helpdesk cases 16137764/16137782 are not the four other reports' ticket numbers. Each portal report has its own ZVE number and internal numeric ID, now recorded above. All six were opened live on 2026-12-06. The portal renders timestamps without an explicit timezone, so portal clock values are not relabelled EET here.

## 3. Sent, bounced, never delivered (2)

| Row | Target | What happened |
| --- | --- | --- |
| S-029 | drivuno.com, hello@drivuno.com after security@drivuno.com bounced | sent 2026-11-30, never delivered: both addresses the domain publishes answer `550 5.1.1 ... undeliverable address` (DSNs 2026-11-29 23:07:06 and 2026-11-30 06:12:51 -0800). **drivuno never received it.** The route is dead, not silent: `/.well-known/security.txt` names the address that bounces |
| S-030 | Vercel, Next.js 16.4.5 middleware authz bypass | sent twice on 2026-12-03; Gmail refused the PoC attachment both times and returned the message. **Vercel never received it.** Closed as a chase on 2026-12-09: he reports the finding was already filed on HackerOne from another account and closed as a duplicate - his statement, not confirmed in this record, and no PoC link is needed |

## 4. Not sent (13 still open or held)

These are not 13 ready filings. The causes and boundaries are below. Existing bands are retained as historical claims, not newly priced or approved values.

| Row | Target | Route | Band | State |
| --- | --- | --- | --- | --- |
| S-001 | Mattermost, Playbooks webhook URL disclosure | Bugcrowd, Mattermost MBB | P3 $300 | filed - answered, see section 1 |
| S-002 | Mattermost, bot post into a private run plus private run read | Bugcrowd | P3 $300 | not sent. Filing pack built 2026-12-06 |
| S-006 | Mattermost, status updates from a private run | Bugcrowd | P4 $150 | filed - answered, see section 1 |
| S-007 | Mattermost, file read after removal | Bugcrowd | P4 $150 | not sent. Filing pack built 2026-12-06; the artifact is a sequence of captures, not one continuous take |
| S-033 | Mattermost, PATCH bypasses the admin-only edit lock | Bugcrowd | P4 $150 | not sent. Filing pack built 2026-12-06, live harness reproduces |
| S-034 | Mattermost, broadcast channel removal unchecked | Bugcrowd | P4 $150 | not sent. Filing pack built 2026-12-06; may be intended, stated in the report |
| S-004 | Aiven, Valkey migration host filter (SSRF to metadata) | Bugcrowd, Aiven MBB | P3 $1,650 to $4,620 | not sent. Duplicate check returned UNKNOWN-CLOSED, so it is parked, not ready |
| S-005 | WC Vendors 2.7.4, cross-vendor shipment write | Patchstack Alliance | minimum $50 | not sent. The submit lane stopped with the consent box unticked, the account is restricted to 2026-12-09, and the Vendor-role requirement likely puts it out of scope at Patchstack (rule 3.8) |
| S-003 | Superdrug, unauthenticated Video GP schedule | Intigriti | not priced | not sent. The four requests need re-running on the day |
| S-008 | Superdrug, tenant config and third-party keys unauthenticated | Intigriti | not priced | not sent. Awaiting his severity decision |
| S-009 | Superdrug, updatePhone with no OTP | Intigriti | not priced | not sent. Low 4.3, awaits his go-ahead |
| S-010 | Superdrug, refresh token survives logout | Intigriti | not priced | not sent. Medium 5.4, awaits his go-ahead |
| S-011 | Superdrug, loyalty record by name, DOB and postcode | Intigriti | not priced | filed - answered, see section 1 |

### Why the original 15 were not sent

This is a primary-cause partition of the original 15, not a claim about anyone's motive:

- **9 owner-decision/handoff rows:** six Mattermost rows S-001/S-002/S-006/S-007/S-033/S-034 and three Superdrug drafts S-008/S-009/S-010. The drafting lanes were instructed to stop before submission. Mattermost's current STATE says six packages await the owner's decision. Superdrug's current STATE says F9 awaits his read and F11/F12 are candidates with caveats. This does not make all nine technically ready: Mattermost recording/replay and live-version gaps remain where their own package names them; Superdrug F9's low-impact claim and F11/F12's tested limits remain. No evidence supports calling this lack of nerve. No new filing permission is inferred.
- **4 substantive holds:** S-004 Aiven has UNKNOWN-CLOSED duplicate evidence and unresolved impact/location disputes; S-005 WC Vendors has the Patchstack account restriction to 2026-12-09 plus unresolved role-eligibility and real-Pro versus stub-Pro proof concerns; S-003 Video GP requires a current-day rerun of four requests; S-011 loyalty disclosure needs the owner's own-connection run with programme headers and was transport-blocked on the follow-up check. These are not merely unticked submit buttons.
- **2 dead candidates, removed from the open set:** S-031 unlimited-elements fails reproducibility because save-time filtering strips the payload; S-032 GitLab is documented behaviour under the product's access model. Both current STATE files explicitly close them. Their previous descriptions in this register as route/Signal/permission waits were stale.

Sources checked live: `programmes/mattermost/STATE.md`, `programmes/aiven/STATE.md`, `programmes/wordpress-plugins/STATE.md`, `programmes/gitlab/STATE.md`, `programmes/superdrug/STATE.md`, `submissions/_QUEUE.md`. The queue still marked GL-1 `ready`; its row was corrected to `dropped` in the same pass, so the queue and this record now agree. No STATE band or workflow was changed by this audit.

## 5. Dropped or closed before filing (3)

| Row | What it was | Why |
| --- | --- | --- |
| S-012 | Superdrug, cacheable loyalty balance | dropped 2026-12-05 with the tests recorded. Not money, correctly excluded |
| S-031 | unlimited-elements stored XSS | CLOSED 2026-12-05, not submittable: Elementor save-time kses strips the Contributor payload; current wordpress-plugins STATE and CLOSED-2026-12-05.md own the evidence |
| S-032 | GitLab Maven virtual registry | CLOSED 2026-12-06, documented behaviour, do not reopen; current gitlab STATE section 8 owns the control run and product-banner evidence |

## 6. Measurement limits and AHEAD

The verified answered denominator is **11**, not the old 12. Under the old vendor-valid/answered convention, the positive is S-025, so the ratio is **1/11 = 0.0909**, displayed 0.09. It is not a cash rate or a bounty-accepted rate. The single positive is a vendor fix with no payout. The three unverified Intigriti verdicts are excluded, as are four Zoho Open reports, four unacknowledged direct sends, all unsent rows and the bounced message.

Do not silently add HackerOne #4225887 to this personal-submission denominator. Mail 1a1ffddd27117713 is a collaborator invitation from the account identified as xxssrf; 1a1ffe090658d451 shows Duplicate. Its contribution and ownership provenance are not settled by the invitation. Preserve it as an additional collaborative record needing provenance, not a 40th personal filing by assumption.

The old parser classified prose containing verdict words even when that prose said the verdict was unverified. AHEAD must explicitly exclude unverified verdicts, recognize Not an Issue as adverse, and expose unknown/unparsed rows rather than treating absence as zero. No AHEAD numerical edit is authorized by this record alone.

## Can this account file at all: HackerOne ID verification, read 2026-12-12

https://hackerone.com/tawfiksolimantawfik/clearances, read 2026-12-12, states: "Rules of Engagement and ID
Verification are both required to become ID verified. You'll need to be ID verified to submit reports to bug
bounty programs. Vulnerability disclosure programs aren't changing; they stay open with no verification required."

The account is **not ID verified and has not signed the Rules of Engagement**: that page offers both actions -
"Sign the Rules of Engagement" and "Start Verification" - which it would not offer if either were done. So no
bounty submission can leave this account until those two steps are completed. Both are free, take a few minutes,
are handled by a third-party identity partner rather than by the programme, and the verification renews once a
year. VDP reports are unaffected. Clear, the tier above, additionally needs a background check plus a lifetime
Signal of 4 and impact of 15, and is not the thing standing in the way here.
