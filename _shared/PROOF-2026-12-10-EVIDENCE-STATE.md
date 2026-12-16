# Evidence state, per plan: what each step actually stands on

Written 2026-12-10, after `ground_kind` landed in the generator. The kinds are the closed vocabulary: **response** (a
response in hand for that step), **record** (the estate's own written record of an earlier measurement), **published
case** (a third-party public report), **static reading** (source, bundle or document read with no observation), and
**unstated** (prose that names no source at all). A step whose ground mixes kinds is recorded at the weakest one.

No step's content was changed while labelling. Checked mechanically against the plans as they were emitted before the
field existed: zero lines removed in all three, and the only added lines are one `ground_kind:` per step plus the
three-line note in section 3 that tells a reader the field exists.

| plan | steps | runnable | static reading | record | published case | unstated | on a static reading or on nothing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gitlab | 7 | yes | 4 | 2 | 1 | 0 | **4** |
| shopify | 8 | yes | 0 | 8 | 0 | 0 | **0** |
| temu | 7 | yes | 1 | 6 | 0 | 0 | **1** |
| temu-2fa | 3 | yes | 3 | 0 | 0 | 0 | **3** |
| superdrug | 8 | unknown | 0 | 7 | 0 | 1 | **1** |
| swisscom | 8 | unknown | 0 | 2 | 0 | 6 | **6** |
| **all six** | 41 | 4 yes / 2 unknown | 8 | 25 | 1 | 7 | **15** |

**Runnable** is the gate, not the count: the generator prints `**Runnable:** yes` only when every step names a ground
kind, and `--check` refuses a plan whose header claims `yes` over a step that names nothing. A plan with no header line
reads `unknown` - which is what the two plans I do not own read today, and what every plan landed before this morning
will read until its owner regenerates it. The swisscom plan carries a `**Verdict.** unmeasured - unbuilt` line on each of
its six steps on nothing, added 2026-12-10 at main's instruction; the steps are kept for their shape and cannot be read as
steps with grounds.

The four plans I emitted carry the field in the file. `superdrug` and `swisscom` do not: their plans are not mine to
edit, so the last two rows are my reading of their `ground:` lines, marked per step below as `assessed`. If their owners
add `ground_kind` to a profile and regenerate, the numbers move to the filed column.

## gitlab

| step | kind | what the ground names | filed or assessed |
| --- | --- | --- | --- |
| 1. The control: the normal Maven group endpoint refuses a non-member | static reading | app/finders/concerns/packages/finder_helper.rb:36-60 projects_visible_to_reporters, which is the check the virtual path does not use | filed |
| 2. The same file through the virtual registry's local upstream | static reading | check_service.rb:12-15 and :73-78; finder :56-58; handle_file_request_service.rb:201-207 | filed |
| 3. The attach-time check, and what it lets through | static reading | local/upstreams/base_service.rb:52-68 and app/policies/packages/policies/group_policy.rb:15-22 | filed |
| 4. The duplicate read, before any report is written | record | notes/gitlab-authz-reading.md: 258 disclosed reports in the third-party index, fetched 2026-12-01; the programme discloses 90 days after fix | filed |
| 5. H2: the catalog item version read by id | static reading | ee/app/services/ai/duo_workflows/mcp_config_service.rb:146-150 against the sibling check at :356-362; ee/lib/api/ai/duo_workflows/workflows.rb:951 | filed |
| 6. H3: the token that outlives the state change | published case | the four paid disclosed reports on this edge: 497047, 1285226, 1192460, 310185 | filed |
| 7. Production confirmation, last and gated | record | assets.md records one reproduction on 2026-12-03; the programme requires a reproduction artefact from an instance we control | filed |

## shopify

| step | kind | what the ground names | filed or assessed |
| --- | --- | --- | --- |
| 1. The caller arm: a full administrator against a POS-limited staff member, same op | record | playbooks/idor-object-level.md Part 1a row 2 and its arm 'vary the caller, hold the object'; the identities are I1 (+guest) and the store administr... | filed |
| 2. The object arm on the tenant-carrying operations, blocked on a scope question | record | playbooks/idor-object-level.md row 3 'vary the object, hold the caller', which requires a second shop we own, and the worked example it records: Se... | filed |
| 3. The re-read: the object must be absent from our own list route | record | playbooks/idor-object-level.md Part 2 step 4 and the false positive it names: an id that aliases to your own object | filed |
| 4. The cache exclusion, before any 200 is read as data | record | playbooks/idor-object-level.md Part 3 step 3: the estate filed and then reversed an IDOR because a public, max-age=3600 response let the browser se... | filed |
| 5. The owner session, and the permission precedent it unlocks | record | SYSTEM-MAP G1: three browser configs were spent on the owner login on 2026-12-08, hCaptcha each time; the programme pays for a staff escalation to ... | filed |
| 6. The customer arm on the consumer assistant | record | SYSTEM-MAP S9 (anonymous creation closed, 2026-12-08) and S10 (reading another identity's conversation, untested); G4 names the missing piece | filed |
| 7. The duplicate read before any report | record | the programme's own N/A list already closes staff access to shop.json, settings/general.json, users.json, users/:id.json, users/current.json and se... | filed |
| 8. Stop at one object | record | playbooks/idor-object-level.md stop condition: one object, read once, on an account you own, with the re-read done | filed |

## temu

| step | kind | what the ground names | filed or assessed |
| --- | --- | --- | --- |
| 1. The buyer account, created by him with the programme alias and held in the vault | record | STATE.md section 6 item 1: nothing authenticated can be tested without it | filed |
| 2. Capture the app's own account call, and replace the JS hypotheses with a measure | static reading | recon/AUTH_SURFACE.md: 80 endpoints recovered from JavaScript on 2026-11-23, none verified; the two bounded observations are the 403 error 40003 an... | filed |
| 3. The second buyer identity | record | the skill's caller arm needs two identities in the same system; without one the object arm has no control | filed |
| 4. The object arm on the account info read | record | playbooks/idor-object-level.md Part 2: own identifier as control, the second identity's identifier in the same position, then the re-read from the ... | filed |
| 5. The seller licence question, before the seller portal | record | STATE.md section 4: if a self-signed-up seller needs a business licence, seller.temu.com is out, and that is where the settlement money is | filed |
| 6. The partner portal, the newest asset with no resolved reports | record | the scope page shows 0 resolved reports and a last update of 2026-09-28, so nothing here has been tested by anyone who filed | filed |
| 7. The duplicate read before any report | record | STATE.md section 2: the sheets name findings of their own and none has had a duplicate check | filed |

## temu-2fa

| step | kind | what the ground names | filed or assessed |
| --- | --- | --- | --- |
| 1. The arm: a ticket requested in one session, replayed from another | static reading | the static reading of the bundle (recon lane, 2026-12-10; recon/AUTH_SURFACE.md, 2026-11-23): the ticket is server-issued in the login response and... | filed |
| 2. The control: the same session replays its own ticket | static reading | the same static reading, used the other way round: this step is what makes step 1's result readable. The published case the estate captured on 2026... | filed |
| 3. The read: a permission refusal is not a binding refusal | static reading | playbooks/idor-object-level.md Part 1a's four refusal sources, applied to a session instead of an object; the measured edge refusal is 403 error 40... | filed |

## superdrug

| step | kind | what the ground names | filed or assessed |
| --- | --- | --- | --- |
| 1. the object-key walk on the ten customer-owned routes | record | TEST-ACCOUNTS.md - a named record of the two accounts | assessed |
| 2. the same object through a parent route | unstated | "step 1's answers" - a dependency, no source | assessed |
| 3. the guest order code where the token is the only control | record | K8 in _knowledge/targets/superdrug/MEASUREMENTS.md | assessed |
| 4. the 238 paths the front end never calls | record | "the path list the estate already holds" - a record, unnamed by path | assessed |
| 5. the coupon route, checked for existence and not for redemption | record | stack row 33 - a named library row | assessed |
| 6. points credited on a status that does not imply payment, and the redemption race | record | K5 and K37 - measured rows in the measurements file | assessed |
| 7. what a client token can reach | record | a measurement of 2026-12-08 with the response body quoted | assessed |
| 8. the search term in the page's own data block | record | the library row C66 | assessed |

## swisscom

| step | kind | what the ground names | filed or assessed |
| --- | --- | --- | --- |
| 1. the control case on the hosting node | record | the scope entry *.i-web.ch - the estate scope record | assessed |
| 2. the same path, the other tenant | unstated | "step 1's answer" - a dependency, no source | assessed |
| 3. the cookie's scope | unstated | "step 1's Set-Cookie, if there is one" - conditional on a response that does not exist | assessed |
| 4. the write band | unstated | "steps 1-3" - a dependency, no source | assessed |
| 5. the per-instance CMS read | unstated | four hostnames named as the subject; no file or measurement behind them | assessed |
| 6. the collapsed test fleet | unstated | three hostnames named as the subject; no file or measurement behind them | assessed |
| 7. the two-account sub-lane | record | the gate register in SCOPE.md section 5 - a named file | assessed |
| 8. the developer tooling, last | unstated | two hostnames named as the subject; no file or measurement behind them | assessed |

