# Capabilities

**What this is.** The capabilities we need to do the work we already do: the strongest thing that exists for each,
the gap between that and what we hold, and what it takes to close it. Not a list of markets, not a reading list. A
capability earns a row only if something we already do gets better with it.

**The machine, measured.** The box we work on is 1 vCPU (Xeon Platinum 8375C), about 1 GB of RAM, no `/dev/dri` and
no `nvidia-smi`. There is no GPU and there is barely enough memory to run a browser. Every recommendation below is
therefore tagged:

- **[BOX]** runs on this machine.
- **[API]** a paid call to someone else's compute, priced per use.
- **[RENT]** needs a rented machine with a GPU or more memory, priced per hour or month.
- **[PHONE]** runs on his phone, not here.

"Free and open source" is only free if the hardware exists. On this box, that rules out local models, local music
generation, local rendering beyond short clips, and transcription beyond short clips.

**How it was read.** Licences from each project's own `LICENSE` file at the commit shown. Activity from the tip commit
date in the repository's own history, not a star count. Prices from the vendor page on 2026-12-06. Nothing installed,
nothing run, nothing pointed at a target.

**What "we have" means.** Held, not named. A tool in a playbook table is a reading list; a tool that ran and produced
something is a capability. Several of our playbooks already name the right tools while the work still does not exist,
which is why this file separates the two.

**Each domain is read in three layers:** the daily driver, the tool for the part we are weak at, and the edge, meaning
the thing almost nobody in our field uses and we would gain from. Where no tool closes the gap, the section says so and
says what would.

---

## 1. Security

**What we have now.** The strongest thing we own, and the only machinery in the estate: the closure gate
(`scripts/zt_gate.py`), the duplicate guard (`zt_dupe.py`), the proof gate (`zt_prove.py`), the adversarial validator
(`zt_validate.py`), the fixture corpus (`zt_corpus.py`), a CI workflow that refuses to be green if its own scripts are
missing, and the evidence-video harness (`tools/video-harness/`). Behind it, 22 programmes and a compiled ledger. In
front of it, nothing: zero filed, zero accepted, zero paid (`_shared/BUILD.md` section 5, 2026-12-06).

**Daily driver [BOX].** The harness scripts, standard library only, plus `tools/video-harness` for evidence. That pair
is the work: a cell gets a verdict, a candidate gets a proof, the proof gets a video. Nothing else in our estate runs
on every session.

**The part we are weak at: judgement and API surface.**

| Tool | What it does for the weak part | Licence | Tip commit | Class |
|---|---|---|---|---|
| Schemathesis | reads an OpenAPI schema and generates property-based tests from it, including stateful sequences | MIT | 2026-12-04 | [BOX] |
| RESTler | stateful REST API fuzzing from a spec, finds sequences a hand-written probe misses | MIT | 2026-02-12 | [BOX] |
| semgrep | pattern-based static analysis across many languages, usable on source-available targets | LGPL-2.1 | 2026-12-02 | [BOX], memory-heavy on 1 GB for large repos |
| mitmproxy | interception, replay, and the evidence log the video harness already uses | MIT | 2026-12-05 | [BOX] |

The gap this closes is the one `_shared/BUILD.md` names as "hunt: half": our cells are filled by hand-written probes,
and an API asset with a schema can be tested exhaustively by machine. Schemathesis is the single highest-yield addition
in this domain because it converts a documented API into a coverage grid we can actually run.

**The edge: differential testing with a machine behind it.** Our flow-pair axis already asks the right question, does
one flow check what the other checks. What almost nobody does is run that question as a differential test with a
schema: same object, two identities, two flows, assert the answers differ. Schemathesis phases plus RESTler give the
plumbing, and our `zt_prove.py` one-variable discipline gives the proof. No other open project in the integration map
combines them.

**The gap no tool closes.** We have no labelled corpus: no candidate we know is a duplicate, no proof we know is
false. Every test of the guard so far was written by the person who wrote the guard
(`_shared/LANE-GAP-harness.md`). What closes it is not software: replay the seven findings we already hold, reworded
mechanically by `zt_corpus.py`, and publish caught over total. `_shared/INTEGRATION-MAP.md` build 1.

---

## 2. Web

**What we have now.** Two different things called web. As a target surface: 22 programmes, recon sheets, and a cloud
browser with his real sessions, which is strong for authenticated reach. As our own surface: a storefront, a blog and
an app, each in its own repository, each with its own habits.

**Daily driver [BOX].** `tools/video-harness`: Playwright driving the installed Chrome, a mitmproxy capture beside it,
captions burned in, and a verifier that OCRs frames and fails the build on clipping, low contrast, a missing clock or a
pane that never changes. That is a scripted browser that produces evidence, which is more than most teams have.

**The part we are weak at: our own surfaces.** Nothing checks accessibility, performance or visual regression on the
sites we run.

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| axe-core | accessibility rules against a rendered page | MPL-2.0 | 2026-12-04 | [BOX] |
| Lighthouse | performance, accessibility, SEO scores from one run | Apache-2.0 | 2026-12-04 | [BOX], needs a Chrome run |

Both plug into the existing harness: a steps file that loads the page and runs axe is a few lines of JavaScript in an
`eval` step, which the steps format already supports.

**The edge: the reproduction is a file, not a video.** A `steps.json` plus the `proxy.jsonl` beside it is a
reproduction a triager can re-run, and `manifest.json` already carries the sha256 of both. Almost nobody files a report
with a runnable reproduction attached. We have the format and have not used it in a report yet, because nothing has
been filed yet.

**The gap no tool closes.** Our own sites have no deploy or test gate. That is a process decision per repository, not a
tool to install, and the pattern to copy is the CI job `bounty-targets` already runs on itself.

---

## 3. AI

**What we have now.** Nothing in the pipeline. No model runs in the harness: the grid is filled by lanes writing
markdown. `playbooks/ai.md` names eight tools and none has run here. On this box, that is partly forced: a useful local
model needs roughly 4 GB of memory before it needs a GPU, and we have 1.

**Daily driver [API].** A hosted model through Pydantic AI (MIT, tip 2026-12-05) for typed, validated outputs, called
only where a deterministic check can verify the answer afterwards. On this box every model call is an API call. Read
from OpenAI's price page on 2026-12-06, the spread runs from $0.10/$0.50 per million tokens at the cheap tier to
$2.00/$10.00 at the mid tier, so a per-candidate judge costs cents, not dollars.

**The part we are weak at: knowing whether any of it helps.**

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| Inspect AI | eval framework with logs you can diff, datasets, and scorers | MIT | 2026-12-05 | [BOX], models via API |
| promptfoo | YAML-defined prompt and eval cases, good for prompt regression | MIT | 2026-12-04 | [BOX], models via API |
| Langfuse | traces, cost and eval per request | MIT plus paid enterprise files | 2026-12-04 | [BOX] self-host or paid cloud |
| LiteLLM | one interface across providers, with spend tracking | MIT plus paid enterprise files | 2026-12-06 | [BOX] |

**The edge: local embeddings, which do run here.** Semantic duplicate detection does not need a language model. Static
and small embedding models run in tens of megabytes:

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| fastembed | ONNX embeddings, small models, CPU-first | Apache-2.0 | 2026-12-03 | [BOX] |
| model2vec | distilled static embeddings, no transformer at inference | MIT | 2026-12-05 | [BOX] |
| Outlines | grammar and schema-constrained generation, so a model can only emit our row format | Apache-2.0 | 2026-11-25 | [API] or [BOX] with a small model |

That combination is the edge, and it is the one thing in the AI domain that fits this hardware: an embedding index over
the estate's claims and candidates makes the duplicate guard semantic, deterministic and free, and it needs no GPU and
no token budget. The integration map's build 4 assumed an LLM judge; embeddings are the cheaper first version, and the
measurement rig in build 1 can tell us whether they are enough before anyone buys tokens.

**Where the hardware bites.** Local inference [RENT]: RunPod's price page on 2026-12-06 lists GPUs from $2.09 to
$9.29 per hour. Fine-tuning [RENT], same order. Nothing in this domain should be planned as "free" on this box.

**The gap no tool closes.** We have no data: no labels, no history of a judge's decisions, no baseline. What closes it
is the same replay corpus as security, plus storing every judge decision with its input from the first day it runs.

---

## 4. Cloud

**What we have now.** Cloud targets (Aiven, Cloudinary), `playbooks/cloud.md`, and nothing else. No cloud tooling held,
and no cloud account of our own in the record: `_shared/ACCOUNTS.md` lists Bugcrowd and Intigriti only.

**Daily driver [BOX].**

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| Trivy | image, IaC and dependency scanning, one binary | Apache-2.0 | 2026-12-03 | [BOX] |
| cloud_enum | public buckets and cloud resources by domain | MIT | 2026-10-04 | [BOX] |

**The part we are weak at: identity paths.** The bugs that pay in cloud are not misconfigurations, they are paths: a
role that can assume a role that can read the bucket. Two tools read those paths:

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| CloudFox | AWS enumeration aimed at exploitable paths, actively maintained | MIT | 2026-11-02 | [BOX] |
| PMapper | IAM privilege-escalation graph for AWS, the classic tool for this | AGPL-3.0 | 2022-02-03, dormant | [BOX] |

PMapper is the better model and the worse bet: dormant for nearly four years. Use CloudFox as the daily driver and read
PMapper for the graph idea rather than depending on it.

**The edge: the whole estate as a graph, and a range to practise on.**

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| Cartography | pulls cloud assets into a graph database, so you can ask "what reaches this bucket" across providers | Apache-2.0 | 2026-12-04 | [BOX] for the tool, [RENT] for a box with memory to hold a real graph |
| CloudGoat | deliberately vulnerable AWS scenarios, the practice range | BSD-3 | 2026-11-19 | [RENT] AWS account, costs real money when it leaks |

Cartography is the edge because nobody hunting bounties runs it: it turns a target's cloud footprint into one query
surface instead of a pile of console screenshots. CloudGoat is the range that makes the skill real, and it is also the
honest answer to "what would close the cloud gap": we have never broken a cloud environment of our own.

**The gap no tool closes.** The class is not in the compiler. `scripts/zt_harness.py` compiles thirteen classes and
cloud misconfiguration is not one of them, so a lane doing cloud work cannot show up as coverage even when it does the
work. That is a defect of the same shape as the AI classes. What closes it: add the class to `CLASSES`, give every
programme a grid cell for it, and let the gate refuse a closure that has not measured it. That is a code change in one
file, and it is worth more than every tool in this section.

---

## 5. Network

**What we have now.** Recon sheets, per programme, moved by hand. `_shared/BUILD.md` says it plainly: the fetch link is
"manual. Nothing runs on a schedule." `playbooks/network.md` names eight tools; none of them has run.

**Daily driver [BOX].** The ProjectDiscovery suite is what the field uses, and it is permissively licensed. Each binary
is a single Go executable with a modest memory footprint, so on 1 GB they run one at a time, not in parallel.

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| subfinder | passive subdomain enumeration | MIT | 2026-12-04 | [BOX] |
| httpx | probe and fingerprint what is alive | MIT | 2026-12-05 | [BOX] |
| naabu | port scanning at recon speed | MIT | 2026-12-04 | [BOX] |
| nuclei | template-driven checks, the de facto standard | MIT | 2026-12-04 | [BOX] |
| dnsx | DNS resolution and record queries at scale | MIT | 2026-12-04 | [BOX] |
| interactsh | out-of-band interaction server, the only honest proof for blind bugs | MIT | current | [BOX] client, server is a hosted or rented endpoint |

**The part we are weak at: TLS and protocol level.**

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| testssl.sh | TLS configuration, ciphers, protocol support | GPL-2.0 | 2026-11-25 | [BOX] |
| scapy | packet crafting and protocol tests | GPL-2.0 | 2026-12-01 | [BOX] |
| amass | attack-surface mapping, slow, and needs its datasource list wired before it does anything; measured below | Apache-2.0 | 2026-10-25 | [BOX], slow |
| nmap | service and version detection, NSE scripts | NPSL, not an OSI licence; fine to run, not to redistribute | 2026-11-30 | [BOX] |

amass v5.1.3 is not "deeper than subfinder alone" in anything we measured: on *.superdrug.com (in-scope wildcard, 2026-12-06, no API keys) subfinder returned 621 unique names in 43 seconds, while amass with its datasource list wired by hand was still running at 100 seconds with 46 names, 35 of which subfinder already had. Its value is the 11 names subfinder missed, mostly mail and DNS service records plus one origin host, and its -passive mode still does DNS enumeration and leaves the root domain through reverse DNS. Read it as a small, slow second pass that must be filtered to the scope root, not as the deeper tool, and note that a first run with no datasources.yaml wired returns zero names in ten seconds and exits 0.

**The edge: finding the origin behind the CDN.** This is the classic network edge in bounty work, and almost nobody
automates it well:

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| cdncheck | tells you whether a host is behind a CDN or WAF, so you stop wasting time on the edge | MIT | 2026-12-04 | [BOX] |
| asnmap | maps a domain or IP to its ASN and netblocks, which is how you find the neighbours | MIT | 2026-11-16 | [BOX] |
| Shodan, Censys | certificate and banner search across the internet, the pivot that actually finds origins | proprietary | current | [API], paid subscription |

The combination, cdncheck to know what is fronted, asnmap to find the netblocks, then certificate pivots through a paid
search API, is the single most useful thing in this domain and none of the open agent harnesses in the integration map
does it.

**The gap no tool closes.** Two. First, unattended scanning needs scope discipline: a fetch that runs on a schedule
must read `scope.md` and refuse anything not in it, or the estate's own rule 2 is broken by a shell script. Second, 1
vCPU cannot sweep a large estate in useful time. What closes the second is a rented small VPS for sweeps [RENT], and
the honest note is that this is a monthly cost, not a free install.

---

## 6. Video that carries a finding

**What we have now.** More than I expected, and my first draft of this file got it wrong by recommending tools we had
already built. `tools/video-harness/` is a real capability: steps as data, Playwright driving Chrome, a mitmproxy
capture beside it, wall-clock to video-time alignment, captions with a real fit check, compositing in ffmpeg, and an
independent verifier that pulls frames at every caption boundary and OCRs them with tesseract, failing on clipped ink,
contrast under 4.5:1, glyph height under 26px, a missing clock, or a pane that never changes. Every run writes
`manifest.json` with a sha256 per artifact.

Separately, one creative cut exists and is the proof the rest of the path works: the Farha hero video, 33.8s,
1080x1920, H.264 + AAC, rendered with ffmpeg, verified by ffprobe and by eye. It was lost in a sandbox restart and the
Telegram copy is the only survivor (todo `01M8ZBQHF224CAMY3SX0C9WFCZ`, 2026-12-04).

**Daily driver [BOX].** The video harness. Its own README measures the cost: 1080p encode runs at roughly real time on
one core, so a 20-second clip is about 25 seconds of machine time. On this box that is the upper limit of what fits.

**The part we are weak at: creative video, and it is a different pipeline.** The harness records a browser and proves a
claim. It does not narrate, does not lay stills over a bed, does not make a song.

| Need | Tool | Licence | Tip commit | Class |
|---|---|---|---|---|
| narration | Piper | MIT | 2025-08-26 | [BOX], small models |
| narration, higher quality | ElevenLabs | proprietary | current | [API], free tier 10k credits a month, paid from $6/month |
| captions from audio | whisper.cpp (tiny/base) | MIT | 2026-12-01 | [BOX] for short clips only |
| captions from audio, long recordings | faster-whisper or a hosted transcription API | MIT / proprietary | 2026-11-12 | [API] |
| music, local | ACE-Step | Apache-2.0 | 2026-02-15 | [RENT], GPU |
| music, with rights, sung | Suno | proprietary | current | [API], $8/month billed $96/year, 20 downloads a month |
| cut and finish | Kdenlive, Shotcut | GPL-3.0 | 2026-12-05 | [BOX], desktop, not a headless pipeline |
| finishing and grading | DaVinci Resolve | proprietary | current | free version, Studio $295 one-time, [BOX] if the box can run it |
| video as code | Remotion | source-available, not OSI | 2026-12-05 | free for an individual, company licence above 3 employees, [BOX] |

**The edge: the harness's own citation rule.** Its README already says to cite `proxy.jsonl` as the evidence and the mp4
as the demonstration, with a sha256 tying the two together. That is a stronger evidentiary form than any screenshot,
and it has not been used on a filed finding yet because nothing has been filed.

**The gap no tool closes.** Two, and they are plain.

First, a sung Egyptian Arabic track. No free tool on this box can make one: ACE-Step needs a GPU, and I did not test any
local voice for dialect quality. The honest options are $8/month at Suno, a rented GPU at $2.09 or more per hour, or a
human singer. That is a money decision, not a tool decision.

Second, a home for the file. The destination exists and is in use (section 8), so this is a rule, not a purchase: hash
what the harness produces, put it in Drive, and write the hash and the Drive id into the finding. Until that is a rule,
every video is one forgotten folder away from being a memory, and the Farha cut is the proof.

---

## 7. Study

**What we have now.** A complete content delivery for the Laplace exam: voiced explainer v6, a 30-page booklet with ten
predicted questions, a study pack, drills, a combined PDF and handwritten solutions, delivered 2 December. His verdict
on the earlier version was that he understood nothing, and the rebuild added more content
(`01M8WF15AK53AMWJNKCNQ43JE6`).

**Daily driver [PHONE].** Anki (AGPL-3.0, tip 2026-12-04). The reviewing happens on his phone, not on this box; the box
builds the deck. On 1 GB, the desktop client is not something to run here.

**The part we are weak at: knowing what he cannot do.**

| Tool | What it does | Licence | Tip commit | Class |
|---|---|---|---|---|
| py-fsrs | the scheduling algorithm on its own, so a deck can be generated and scheduled without the app | MIT | 2026-11-29 | [BOX] |
| SymPy | checks a transform result symbolically, which is the difference between a worked solution and a claim | BSD | 2026-12-06 | [BOX] |
| Typst | the booklet and the one-page cram sheet, faster than LaTeX and easier to regenerate | Apache-2.0 | 2026-12-03 | [BOX] |

**The edge: a diagnostic before any more content.** Twenty questions across lectures 1, 6 and 7, marked, tells us which
topics fail. Nothing in the file is more valuable than that, and it costs an hour.

**Where the hardware bites.** Manim (MIT, tip 2026-11-30) is the right tool for the one animation that would explain a
transform, but rendering on 1 vCPU is minutes per second of output. Short scenes at low resolution [BOX]; anything else
[RENT].

**The gap no tool closes.** We produced content and called it teaching. The evidence on what works is old and
replicated: practice testing and distributed practice are the two techniques rated high-utility, while rereading and
highlighting are rated low (Dunlosky et al., 2013,
https://journals.sagepub.com/doi/10.1177/1529100612453266). What closes it is a deck built from material we already
hold, a schedule that fits his exam date, and the diagnostic above. All free; the cost is design.

---

## 8. The record

**What we have now.** Git for text, a rule that the repo is the record (`WORKING-STANDARD.md` section 1), and a
store that is already in use: Google Drive holds at least twenty evidence videos from the last five days, including the
Aiven Valkey sequence and the two Mattermost finding runs (2026-12-06), the Next.js i18n and mcp-use PoCs (2026-12-03),
the popup-builder PoC (2026-12-02), and the three Data Science exam-review renders (2026-12-05). So the destination
exists and lanes are using it. What does not exist is the rule around it: no naming standard, no hash recorded in the
finding, no link back from the finding to the file, and the one creative artifact, the Farha cut, never went there at
all.

**Daily driver [BOX].** Git for text, Drive for media, and the sha256 manifests the video harness already writes. That
is the whole design; it is being followed by hand and not by rule.

**The part we are weak at.** Nothing ties a file to a claim. A video in Drive with no hash and no path in the repo is a
file someone remembers, not evidence.

**The edge.** The video harness already emits `manifest.json` with a sha256 per artifact. Record that hash and the Drive
id in the finding's README, and a claim becomes checkable from the repo alone. rclone (MIT, tip 2026-12-04) makes the
upload scriptable if we want it out of a person's hands; a paid bucket [API] is only worth it if Drive's sharing model
gets in the way, which it has not.

**The gap no tool closes.** Right now, the Farha cut. It is in a Telegram message and nowhere else: Drive has no file
matching either spelling of the name, the repo has none, and my sandbox has none. One forward from him closes it, and
then it goes to Drive with its hash recorded. No tool fetches it from here.

---

## 9. What I looked at and left out

- **Design and UI.** Inside web; `playbooks/design.md` and `playbooks/ui-ux.md` exist. No separate tool decision.
- **3D and CAD.** Nothing we do needs it. Blender (GPL, tip 2026-12-05) appears only as a headless renderer in the
  motion row, which is the only part our work touches, and on this box it is [RENT].
- **Fuzzing and patching binaries.** Real, and a different bug class from our targets. Parked in
  `_shared/INTEGRATION-MAP.md` section 5 rather than repeated here.
- **A general agent framework.** Every one of the eleven projects in the integration map is one, and none was worth
  taking whole. What we lack is a loop and a measurement, not a framework.
- **Local model inference.** Left out on measurement, not taste: 1 GB of RAM does not hold a useful model, so it is
  [RENT] or nothing.

---

## 10. The three I would close first

1. **Network fetch, scheduled and scope-checked.** The first link of our own chain, the only capability whose absence
   makes every other one stale, free to install, and it runs on this box. The design work is the scope guard, not the
   tools.
2. **A rule that ties media to claims, and the Farha file back.** The store exists and lanes already use it; what is
   missing is the hash and the link in the finding, which is a habit and a line in `WORKING-STANDARD.md`, not a
   purchase. The Farha cut needs one forward from him to exist again.
3. **The duplicate-guard replay corpus.** No model, no GPU, no money, and it tests the one claim we make most often.
   `zt_corpus.py` already generates the reworded variants; nothing grades them against a known answer.

Fourth, and deliberately not in the list: the AI eval rig. It is the right next step and it depends on the security
build order in `_shared/INTEGRATION-MAP.md`. It also needs a decision this file cannot make: tokens per candidate are
cents, but on this box there is no other way to run a model at all.
