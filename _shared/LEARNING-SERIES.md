# Zero Track Practicum: the series plan

6 December 2026. 14 episodes, 9 buildable from tonight's repo.

A security series built only from work we have already done: our findings, our labs, our repos. Each episode starts at the finished artefact, runs backwards to the first observation, then he does it himself. No course has this material, because it is ours.

## Why it is not a course

- Every episode opens on something that exists in the repo tonight: a report waiting on his signature, a plugin diff, a lab run, a closed verdict. Nothing is staged for teaching.
- The failures are in it: the XSS that died at storage, the Mattermost sweep that found nothing, the six Zoho rejections. A course shows finished work only.
- Where the artefact does not exist, the episode is marked waiting and names what would unlock it. It is never replaced with a teaching example.
- The exit test is his own run, committed to the repo. An episode is finished when his reproduction is in the folder, not when the video renders.
- It compounds: each episode closes a cell in the catch/miss map, so the series is a curriculum and a benchmark at the same time.

## The method, the same in every episode

1. **0:00 The artefact.** The real thing, unedited: the report, the diff, the lab output, the verdict. No logo, no intro.
2. **0:03 Reverse it.** Claim, then evidence, then the test, then the hypothesis, then the first observation that started it. Every step on the real file.
3. **0:08 The decision.** The fork where it could have gone wrong, and what we almost did instead.
4. **0:11 The method, named.** One page he can reuse on the next target.
5. **0:14 Forward: he does it.** The task, the acceptance test, and the trap to avoid.
6. **0:21 The limit.** What the result does not prove, in the terms a triager uses.
7. **0:23 The gap.** Which cell of the catch/miss map it closes, and the next episode.

The only thing that changes between web, mobile and cloud is the artefact in beat one.

## Track W: Web (7, all buildable tonight)

**W1 · The fix that never reached the old door.** Buildable tonight. Teaches how a paid-tier hardening left a legacy handler open, and how to prove the write without the paid plugin. Built on the wc-vendors folder: draft, DUPECHECK, both plugin versions, authz_scan.py, SIMULATION. He hashes the shipment region himself, replays both vectors with a labelled stub, and writes the dupcheck line for CVE-2026-81427.

**W2 · Logout is not logout.** Buildable tonight. Teaches session lifecycle as a state machine, and why proving the negative (the access token really dies) is what makes the positive land. Built on Superdrug F12. He reproduces it on his own two accounts, rebuilds the lifecycle table, and adds one row we never measured: a password change.

**W3 · The control before the claim.** Buildable tonight. Teaches that a verdict is real only when the legitimate actor succeeds first, and that a bare 200 is not proof. Built on the evidence-bench lab, four authz cases with canaries and a self-check, then Superdrug F1 as the live candidate. He runs the bench, breaks one control on purpose to watch INCONCLUSIVE come back, then writes F1's control before touching F1.

**W4 · The bug that died at storage.** Buildable tonight. Teaches testing the storage step instead of the sink, and that a scope rule can kill a real bug. Built on the unlimited-elements folder, closed 2026-12-05 when Elementor kses stripped the payload at save. He stores the payload as a Contributor, reads what actually landed, and writes the closing note in our format.

**W5 · When the vendor meant it.** Buildable tonight. Teaches telling a bug from a documented access model, and what to do when the duplicate check finds intent. Built on the GitLab Maven virtual registry candidate and the 18.9 access model its dupcheck found. He re-runs the cross-group jar download, then writes the strongest and the weakest version of the design question and picks one, with the reason.

**W6 · The docs said auth.** Buildable tonight. Teaches documentation against behaviour as a class of its own, and what an advisory-only outcome is worth, which here is nothing. Built on the mcp-use SSE write-up and its local lab. He stands the server up, connects with no credentials, and writes the advisory text a maintainer could act on.

**W7 · Thin impact.** Buildable tonight. Teaches the consequence gate: an unauthenticated read is not a finding until it names whose data and what it enables. Built on Superdrug F9 and DUP-PLAN step 0b, where the hosts behind it return a platform denial. He runs the request, writes the consequence paragraph, fails it against our own gate, then tries to rescue it.

## Track C: Cloud (2 buildable, 2 waiting)

**C1 · The blocklist that only blocked localhost.** Buildable tonight. Teaches blocklist thinking, loopback encodings, and how to turn an error string into a reachability oracle. Built on the Aiven Valkey finding: report, DUPECHECK, screen sequence, two services. He creates his own free-tier service with the migration set at creation (the status window is about 30 seconds), captures the status string, and builds the port-differential table.

**C2 · How to close ground honestly.** Buildable tonight. Teaches that a negative verdict with evidence is a result, and how to pin versions and write dead so nobody walks the ground again. Built on the Mattermost findings README and five notes at pinned versions. He re-runs one dead row, Boards handleAddMember guest to SchemeAdmin, and writes the verdict in the same shape.

**C3 · The $25,000 sandbox.** Waits. The Aiven CTF needs his go-ahead and a rules read before anything starts, and no attempt exists. There is no episode until there is one.

**C4 · Recon with no candidate.** Waits. Cloudinary, Vercel, Ably and a dozen more are recon sheets only. An episode needs one candidate that survived a duplicate check, and none has.

## Track M: Mobile (3, all waiting)

**M1 · Your own app, attacked.** Waits. The artefact exists: CyberOS v1.1.1 is live and the source is in My-app-. What is missing is the audit, one real session (APK pull, manifest and exported components, keys, network config, deeplinks) written into a findings folder. That audit is the episode. Without it the episode would be a tutorial, which is the thing this series is not.

**M2 · The app and its API.** Waits. Pola Furniture is a real app and a real backend, Expo in pola-furniture-app and the server in pola-furniture-os. No audit exists yet, so there is nothing to reverse.

**M3 · A mobile programme finding.** Waits. No mobile surface has been tested in a live programme. It unlocks the day a mobile asset is in scope and a candidate clears a duplicate check.

Mobile is the one track with real apps and no audit. Three episodes are named above, and each waits on a specific piece of work rather than a lesson. One session on CyberOS, written into a findings folder, unlocks the first one. That is the only new work the first ten episodes need.

## Season 1 order, and what can be published when

Build in this order: W1, C1, W2, C2, W3, W4, W5, W6, W7, then M1 once its audit exists, C3 once he gives the go-ahead, and C4, M2 and M3 as they unlock. Recording is private and can start tonight. Publication follows the finding. The list below is ordered by what can be published, not by what to build.

| Episode | Artefact state | Publish |
| --- | --- | --- |
| W4 · The bug that died at storage | Closed 2026-12-05, nothing left to protect. | Now |
| C2 · How to close ground honestly | Closed, no candidate. | Now |
| W3 · The control before the claim | evidence-bench is public already; keep F1 out of the cut until F1 is filed. | Now, lab only |
| W1 · The fix that never reached the old door | **Closed on the queue's gate refusal (WF-EX-10, WF-EX-11); never sent** - filing status `unknown`. Corrected 2026-12-09; the cell read "Ready to file, unfiled; his Patchstack account is restricted until 2026-12-09 17:22:47 EET", and that date is the account's own expiry, not a filing date. | After filing |
| C1 · The blocklist that only blocked localhost | Report and video exist, unfiled; his file decision is open. | After filing |
| W2 · Logout is not logout | Draft, unfiled. | After filing |
| W5 · When the vendor meant it | Unfiled, and the design decision is open. | Hold |
| W6 · The docs said auth | Unfiled. | Hold |
| W7 · Thin impact | Unfiled, and the impact is still thin. | Hold |

A video about an unfiled bug can burn it, and a duplicate check is worth nothing once the bug is public. Six candidates here are unfiled, so six episodes record now and publish after he files. If he never files, they stay recorded and unpublished, which is an archive, not a loss.

## Episode 1: The fix that never reached the old door

The report was ready for two weeks because the plugin's own fix never touched the file the bug lived in.

1. **0:00 The artefact.** Cold open on the finding folder: DUPECHECK.md, the two plugin files, the SIMULATION with its mail-log lines. No intro. The line is that this is a report nobody has filed yet.
2. **0:03 Reverse.** Claim, evidence, test, hypothesis, observation, each shown on the real file: the two vectors and the rows they wrote, then authz_scan.py's handler list, then the hypothesis that a paid-tier hardening touched the new controller and left the old one, then the 2.7.4 diff that shows exactly that.
3. **0:08 The decision.** Why a stub stood in for WC Vendors Pro, and what it costs the finding (real Pro 2.1.0 was never exercised). Then the near-miss: filing it as a 2.7.2 bug when 2.7.2.1 never fixed this path either.
4. **0:11 The method, named: diff the lineage, not the version.** For any plugin with a paid tier, find the handler the fix did not touch, prove byte-identity across tags, reproduce with a labelled stub, and state what the stub does not prove.
5. **0:14 He does it.** Pull 2.7.2 and 2.7.4 from the SVN tags, hash the shipment region at lines 84 to 167 and compare it to the recorded hash, run authz_scan.py on both, stand up WordPress with free 2.7.4 and the stub, replay both vectors, capture the mail log, then write the duplicate-check line for CVE-2026-81427 in his own words.
6. **0:21 The limit.** Three thousand installs, Pro unverified, and WC Vendors pays nothing at Patchstack. The episode teaches the method, not a payout.
7. **0:23 The gap.** It closes the legacy-handler cell, and the next episode is the Aiven host filter.

| | |
| --- | --- |
| Length | About 24 minutes, seven beats |
| Artefact | wc-vendors folder, ready to file, unfiled |
| He needs | Local WordPress with free 2.7.4, the plugin SVN tags, the Pro stub in the folder |
| Exit test | His REPRO.md in the finding folder: hash matches, both vectors write, dupcheck line written |
| The trap | Filing on 2.7.2 evidence alone, or claiming Pro without labelling the stub |

## How it gets made

- Screen recording of his own re-run, tooling on screen before recording starts. No stock footage, no re-enactment.
- Arabic voiceover with English technical terms, TTS disclosed, as the channel already requires.
- The repo folder is the episode's source: script, evidence and episode share one folder, so any claim in the video traces to a file.
- Real terminal, real browser, real files. Nothing that looks generated.

## Where each artefact lives

- Web: [wc-vendors](https://github.com/Tawffik/bounty-targets/tree/main/programmes/wordpress-plugins/findings/wc-vendors-vendor-role-order-write), [F12](https://github.com/Tawffik/superdrug-bounty/blob/main/02-findings/F12-refresh-token-survives-logout.md), [evidence-bench](https://github.com/Tawffik/evidence-bench), [unlimited-elements](https://github.com/Tawffik/bounty-targets/tree/main/programmes/wordpress-plugins/findings/unlimited-elements-stored-xss), [GitLab Maven registry](https://github.com/Tawffik/bounty-targets/tree/main/programmes/gitlab/findings/maven-virtual-registry), [mcp-use](https://github.com/Tawffik/bounty-targets/blob/main/programmes/mcp-use/findings/mcp-use-sse-auth-bypass.md), [F9](https://github.com/Tawffik/superdrug-bounty/blob/main/02-findings/F9-configuration-disclosure.md).
- Cloud: [Aiven Valkey](https://github.com/Tawffik/bounty-targets/tree/main/programmes/aiven/findings/valkey-migration-host-filter), [Mattermost findings](https://github.com/Tawffik/bounty-targets/blob/main/programmes/mattermost/findings/README.md).
- Mobile: [CyberOS](https://github.com/Tawffik/My-app-), [Pola app](https://github.com/Tawffik/pola-furniture-app), [Pola server](https://github.com/Tawffik/pola-furniture-os).

Every artefact here was read from the repo on 6 December 2026. No video has been produced. Nothing on this page is filed, sent or published.
