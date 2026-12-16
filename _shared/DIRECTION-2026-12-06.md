# Direction, 2026-12-06: five decisions, and what each one stops

**Read this before planning anything in this repo.** These are decisions taken on 2026-12-06 with the owner, not notes on a conversation. Where an older file in this repo describes the learning curriculum, the video kits or the memory copies differently, this file is the newer decision and the older description is superseded.

## 1. The learning content is rebuilt from zero

Written day pages he executes, foundation stage first. The eleven lessons are the advanced stage, and the advanced stage is entered only after a passable exit test. The source-derived curriculum structure is replaced, not kept beside the new one - the old PLAN.md and SOURCES.md are history, not a parallel option. His reason, in his words: he does not study, so the plan has to remove the choosing. A page that offers a menu has failed at the first line.

## 2. The register is engineer to engineer

Declarative. No animation, no effects. Screen, terminal, real code. One accent colour. Every claim carries its source on screen or is not said. He rejected the first video kit on exactly this ground, so this is not a preference to be re-litigated: a claim without its source on screen is a claim we do not make.

## 3. The standard is work, not talk

It has to be stronger than the courses, the books, the blogs and the research by being work rather than talk. Every lesson ends in an artefact that exists - a request that returned 200 with content it should not have, a patch that closes it and a revert that reopens it, an advisory with his name on it. A lesson whose artefact is missing has not finished, however much was watched. The measure after the eleven lessons is one sentence: what can he do then that he cannot do today. If the answer is words, it failed.

## 4. What exists as of the morning of 2026-12-06

- **The Spectra lab**, packaged and forwarded to him: `spectra-lab.tar.gz`, `setup.sh` prints "ready in 43s", `probe.sh` runs the six requests (Contributor 200 with the private post and the editor draft, Subscriber 403, anonymous 401, core REST private `[]`, core read private 403, permalink 404), `fix/apply-fix.sh` closes it and `--revert` reopens it. No root, no Docker, no account.
- **Lesson 1's code-path task**, handed to him in his own words: the route, the ability registration, the readonly gate on `edit_posts`, and the query that takes `post_status` from a list instead of checking the post.
- **The Mattermost fixture**, up locally: server 12.1.1 with Playbooks 2.12.1 on PostgreSQL 17.6, the run living in a private channel, `member1` already observed at 403 on the channel and 200 on the run's status updates with the marker text. Being packaged as `setup.sh` / `probe.sh` / `teardown.sh`.
- **Lesson 1's cold open**, voiced, 81.7 s.
- **The rejection autopsy**, `_shared/REJECTION-AUTOPSY-2026-12-06.md`, committed at `fdc77cf`: every one of the eleven invalid filings, the reviewer's own sentence with its message id, what the report claimed, and the single change that would have avoided it.
- **The CVE advisory**, submit-ready: `executeautomation/mcp-playwright`, DNS rebinding on the SSE transport, with the transcript of a foreign-Host session and the 403 from `@playwright/mcp` as the control.

## 5. What is deliberately not being built

- **Lesson 1's full video kit** before he has judged the 82-second sample. A wrong verdict costs 4,200 words of narration and 47 shots a second rewrite; the sample is the cheap test.
- **The three-copy memory sync.** The repo copy is the one the next agent reads. The Drive copy and the published page cost a pass each every few hours and nobody opens them. Both are frozen at the 2026-12-06 06:31 generation and are not to be trusted after that; the live memory is `chat-memory/INDEX.md` on `Tawffik/agent-reference`, branch `chat-memory-seed`.
- **Any further audit of the playwright, chrome-devtools, mongodb and kubernetes MCP servers.** All four are already hardened or already reported on this exact class, so a day there produces confirmed negatives and nothing assignable. The MCP lane works on servers with an HTTP surface, real installs and no security policy.

## Why this file is at the top of the repo

Because the next agent reads `STATE.md` first and does not know which of the older files is still current. That is the whole point of writing it down as decisions: the alternative is a repo where every reader has to reconstruct which instruction was live on which day.
