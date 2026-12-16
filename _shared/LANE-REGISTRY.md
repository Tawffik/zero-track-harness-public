# LANE-REGISTRY

**The registry.** One generated file, one rule, one count. "How many lanes are there, and how many are working" has one answer and it is in the counts below. Every other file that describes itself as the lane registry points here and carries no count of its own: `_shared/AGENT-TASKS.md` is the task table, `_knowledge/LANES.md` is the per-project map, `_shared/NEXT.md` is the next-action table, and `AGENTS.md` and `_knowledge/CONTRACT.md` name this file and no other.

**The rule, and it is the whole rule.** A row is a **lane** when something re-arms it: it names a wake, a subscription or a standing condition that brings it back, or its agent is main, which is on every channel and is re-armed by the owner's own messages - or when the estate registered it as a lane in `_knowledge/lanes-registered.json`. Every other row is a **task**: work with one result, carried by a todo, finished when the result lands. `_shared/AGENT-ROSTER.md` already states this rule for agents ("an agent with no wake and no subscription is a task rather than a lane"); this applies it to every row instead of to agents alone. No row is classified by hand: `scripts/registry.py` reads the cell and applies the rule.

**Live** means two things at once: the row's own state cell says `open` in `_shared/AGENT-TASKS.md` (or its registration carries no `not_in_use`), and the agent the row names is on `_shared/AGENT-ROSTER.md`, which is the scheduler's own answer. `not live` is the estate's own word for a row that is dormant, stopped, retired, withdrawn or parked, and it is not a count of failures: a lane parked with a written condition is doing what it was told. A row whose agent the roster no longer holds is `not live` even when its cell still says `open`, which is the dead-id case the roster exists to catch.

**Run it, do not edit it.** `python3 scripts/registry.py --repo . --write` rebuilds this file from `_shared/AGENT-TASKS.md`, `_knowledge/lanes-registered.json` and `_shared/NEXT.md`; `python3 scripts/registry.py --repo . --check` exits 0 only when the copy on disk is what those sources produce. `python3 scripts/registry-counts.py --repo .` fails when any file that calls itself a registry states a lane count that is not this file's.

## The counts

- **72 lane(s)**, 0 live, 0 unknown, 0 ended, 72 not live.
- **13 task(s)**, 0 live, 0 unknown, 0 ended, 13 not live.
- **85 row(s)** in all, on **47 agent(s)**.
- **21 agent(s) the scheduler holds with no row in this file**, beside **47 agent(s)** this file names.

**The reading.** `live` is read from `_shared/SCHEDULER-READ.json` and from nothing else: read at 2026-12-15T11:28:35+02:00, from this scope, quoted: "All task agents visible from the main agent of this Instinct. The main agent is not a task agent and does not appear as a row; it is the reader. Every row below was returned by the scheduler in this same call. No agent under another Instinct or another parent is visible from this seat, so absence from this file means absent from this estate, not absent from the platform.". A cell that says `live` carries the scheduler row id it rests on. A cell that says `unknown` carries the reason. `ended` carries the row and the time it ended. Nothing in this file can say a lane is live without a row behind it.

**A zero from code search is not evidence of absence.** On 2026-12-15 at 09:29 UTC the connector's code search returned 0 results for `filename:SCHEDULER-READ.json` in this repository while the control query `filename:LANE-REGISTRY.md` returned 1 with a real path in the same second. The file existed and was committed at that moment. So a search that finds no record is a fact about the index, not about the tree - the same lesson as a check that looks for `SCOPE.md` and reports that the scope page was never read.

**Absence is not a value.** The same shape appeared four times in one day, in four instruments: a scope page reported "never read" because the file was named `SCOPE.md` and not `scope.md`; a register that certified nine lanes live from a photograph of agents that had since gone; gate checks that pass when the evidence is missing rather than when it is right; and this renderer, whose liveness lookup was guarded on the agent cell being non-empty, so a row with `none` in that column skipped the lookup and kept `live`. Any state added here has to answer the same question first: what does this cell say when the thing it names is not there.

**The finding this replaced.** With a skip that ignored roster rows carried forward from an older reading, the register went from 33 live to 0 live and `--check` read CLEAN on that output. A check that passes on a wrong answer is worse than no check, because it certifies: it tested the shape of the output, not the source of the number. The check now tests the source - a `live` cell without a scheduler row id fails it, and a reading with no `read_at` or no `scope` fails it before anything is written.

Read from: `_shared/AGENT-TASKS.md` 62 row(s); `_knowledge/lanes-registered.json` 34 registered lane(s); `_shared/NEXT.md` 15 next action(s), each joined to the row it names; `_shared/AGENTS.json` 15 agent(s), stamped 2026-12-12T17:15:58+02:00, which is what `live` is read against.

**How current `live` is.** Every `live` cell above is a judgement against one photograph: `_shared/AGENTS.json`, stamped 2026-12-12T17:15:58+02:00. `scripts/agent-table.py` refuses a roster more than 24 hours older than the run that reads it, on the ground that "a roster that old cannot say who is live". This file cannot measure its own age against that stamp, because a number computed at write time would differ on every `--check`. So compare the stamp with the commit that carries this file before quoting the live count: if the two are more than 24 hours apart, the count below is what the scheduler held then, not now, and a row that reads `live` on an aged stamp is a row nobody has re-read.

## The lanes

| lane | agent | live | what it is for | sources |
| --- | --- | --- | --- | --- |
| 24h plan | agent-01M9MPGE049SV5F8YXPDC63EZ5 | not live | the day plan, rewritten when the day changes rather than on a cadence of its own - the lane the scheduler fires every 60 minutes | AGENT-TASKS.md AT-37, lanes-registered.json |
| agents room: groq and watchdog | agent-01M9MT39M59DNJHDR6Q09TNYY5 | not live | Name where @groq's start path stops, from its own boot log line, and write the supervisor watchdog. | AGENT-TASKS.md AT-67 |
| aiven access | agent-01M9MN3JRCZT3MRMAN0A4X4C8W | not live | Get working access to Aiven without asking him for anything. | AGENT-TASKS.md AT-40 |
| aiven api objects | agent-01M9MN8SBA7AH33E3RH7NRT8W7 | not live | Aiven class: API objects keyed by caller-controlled ids. | AGENT-TASKS.md AT-58 |
| aiven object sweep | agent-01M9MPQ1TEC8N8759K7WXJNHXA | not live | The Aiven programme is in scope on api.aiven.io and console.aiven.io, its page rates broken access control conditional, and it says that where the interface and the API d. | AGENT-TASKS.md AT-63 |
| aiven surface | agent-01M9MN8QS3XVEHW2GGPB4208AE | not live | Aiven surface: map it the way Cloudinary was mapped. | AGENT-TASKS.md AT-41 |
| aiven tenant | agent-01M9MN8RG3GNG9D7X562E0NEEW | not live | Aiven class: tenant isolation. | AGENT-TASKS.md AT-59 |
| Aswatson estate map | - | not live | The map of the same Superdrug and Savers estate. It has a lane of its own so its rows stop being read as the programme's; no agent is live on it. | lanes-registered.json |
| chat memory | agent-01M9MM2DES5HYT06F3EY6N11X4 | not live | Keep the durable state readable: STATE plus the open todos must agree. Absorbed AT-22 (Chat memory keeper) on | AGENT-TASKS.md AT-42 |
| chime preflight | - | not live | The pre-flight for Chime, ranked first in the estate's programme scan and the next target after the Shopify run: written scope, every in-scope asset class, the platform-c. | lanes-registered.json |
| Class axis | - | not live | the class rows, the map per target and the library index - measured weekly since | AGENT-TASKS.md AT-05, lanes-registered.json |
| Class knowledge | agent-01M9MPG5ERSEW7MMK9EZBE5ABV | not live | the nine class files, their index and the measure page, from the class axis's sources | AGENT-TASKS.md AT-06, NEXT.md |
| cld claim token | agent-01M9MN8DC1TDS4M099HREJ767Q | not live | Cloudinary class: claim token in the page address. | AGENT-TASKS.md AT-43 |
| cld console settings | agent-01M9MN8P7YVTYPNY9G9KNHGRCJ | not live | Cloudinary class: cloud settings. | AGENT-TASKS.md AT-44 |
| cld credential survival | agent-01M9MN8E3TP5MEQP9JZE2BAYK8 | not live | Cloudinary class: the key pair surviving the claim. | AGENT-TASKS.md AT-45 |
| cld dimensions | agent-01M9MN8Q13YCB6DTM0PD3F2WFB | not live | Cloudinary class: dimensions.cloudinary.com. | AGENT-TASKS.md AT-46 |
| cld mediaflows | agent-01M9MN8GBW7KC94FAE0YS9BBMX | not live | Cloudinary class: mediaflows.cloudinary.com. | AGENT-TASKS.md AT-47 |
| cld private delivery | agent-01M9MN8EVBSK7CENKPNBRX4ZND | not live | Cloudinary class: private asset delivery. | AGENT-TASKS.md AT-48 |
| cld signature | agent-01M9MN8FN2J9V0T5HZAAPTBHT6 | not live | Cloudinary class: signature handling. | AGENT-TASKS.md AT-49 |
| cld upload preset | agent-01M9MN8H3DAQVRTKX4HHXG0K92 | not live | Cloudinary class: upload presets. | AGENT-TASKS.md AT-50 |
| Clinics and booking | - | not live | appt.healthclinics.superdrug.com and the appointment and booking flows. [ | lanes-registered.json |
| Closer: one finished report | - | not live | Finishes one attacker win on the programme instead of measuring another cell. [ | lanes-registered.json |
| cloudinary aiven plan | agent-01M9WF8M6G70XRRCATMV46A8KV | not live | Build one plan covering the two programmes he chose for today: Cloudinary and Aiven. | AGENT-TASKS.md AT-51 |
| code review instrument | - | not live | Installs and proves the code-review toolchain in the workspace, so every programme lane can read code. Estate infrastructure, not a programme lane. [ | lanes-registered.json |
| Commitments upkeep | agent-01M9BPP2E7Q3YZVFNT6S9PZ7DS | not live | keep the commitments and the finish lines true: what he asked for, what closed, and what is still owed - the lane the scheduler keeps alive at 180 minutes | AGENT-TASKS.md AT-24 |
| Content and search | - | not live | The content, catalogue, search and CMS classes on the OCC layer and the storefronts. [ | lanes-registered.json |
| Content pipeline | agent-01M9ESS54JMQ5ZGDG8JGYYWB7H | not live | the content path worked by hand and its closure recorded - the lane the scheduler fires on a 07:10 cron, and the one that closed the Perlego content path on | AGENT-TASKS.md AT-39, lanes-registered.json |
| custom fuzzing | agent-01M9MM1YS4PKGYC42E8Z8F0M09 | not live | Land patch 0003 (the generator learning the target shape) with the landing lane, then hold. | AGENT-TASKS.md AT-52 |
| Daily attempts | agent-01M9B7M82DERYXX22BT7469J88 | not live | the daily attempt: one host, worked against the class library rather than against instinct, recorded whether or not it finds anything. | AGENT-TASKS.md AT-20 |
| Data science project | agent-01M9ESS600GP0NB0K0VNCQM3MN | not live | the ds-lifecycle-2026 project: its README, its data and one run with its result - the lane the scheduler fires every 360 minutes. | AGENT-TASKS.md AT-38, lanes-registered.json |
| Entry files | agent-01M9WF8FEGA8HZZQTFM0PFK64G | not live | the entry point a fresh agent reads first, kept true after a reset; it changes when the rules change rather than on a cadence, which is why its bar is a week | AGENT-TASKS.md AT-18 |
| From finding to paid | agent-01M9C882AMWRTDD46KPDH6SQRQ | not live | the money path produces results and cannot sit dormant, and it now has an owner of its own rather than a second lane on the pool agent. | AGENT-TASKS.md AT-08 |
| harness build | agent-01M9MN78FGSQ4194C6B3YB4930 | not live | The big project itself, zero-track-harness: keep it green and keep it honest, and build nothing new. | AGENT-TASKS.md AT-60 |
| Harness gate | - | not live | the chain runs locally, refuses a link that produced nothing, and leaves its state | AGENT-TASKS.md AT-03, lanes-registered.json |
| header-asserting transport | - | not live | Gets a request to the application carrying a header the app reads (Host, X-Forwarded-Host, X-Forwarded-Proto, Forwarded) and proves it reached the app. | lanes-registered.json |
| his 18 undone | agent-01M9MP4J9PNE2PG2DHT41JC0J4 | not live | Of 138 instructions he gave, 24 are done, 81 partly, 18 not done, 4 contradicted. | AGENT-TASKS.md AT-61 |
| hubstaff api | agent-01M9MMRTSFVVVJD1A5B2Y54YGV | not live | Hubstaff api.hubstaff.com: read the existing programme files and say what the plan already says about the API surface, which objects it names, and what a token or a sessi. | AGENT-TASKS.md AT-53 |
| Immunefi lane scan | - | not live | A ranked shortlist of Immunefi programmes worth attacking, for a researcher reading open-source code on a box with limited egress. | lanes-registered.json |
| Knowledge quality audit | agent-01M9MPGME6GFXSMCDQQZ1S1YZV | not live | the audit of the library and the patches it needs - measured weekly since | AGENT-TASKS.md AT-09 |
| lane keeper | agent-01M9MP5ZW4FM5F931ZCBFBRW4T | not live | Every lane in this estate is created with a 24-hour expiry, and they were all created within a few minutes of each other, so they all die within the same few minutes tomo. | AGENT-TASKS.md AT-62 |
| Lifecycle and push | agent-01M982BSJRQMAR2H3SG253PP2R | not live | its benchmark was retired and the join gate `lane-register-join` holds its result instead. land every lane's output and keep the lane registry true. **Benchmark retired | AGENT-TASKS.md AT-02 |
| Make.com authorised test | - | not live | A live agent measuring an indexed programme with no lane row. Registered so the gate is not red on the day it lands. [ | lanes-registered.json |
| measure and improve while hunting | agent-01M9MCB4D7JPGQYMK53REPSDR8 | not live | He wants this running all day, not once: measure the system while it hunts, find what is weak, fix it, and prove the fix with numbers. | AGENT-TASKS.md AT-54 |
| Method and target pipeline | - | not live | the class-wiring insert into _knowledge/METHOD.md is the lifecycle lane's item, because that insert is what the pipeline files read, and it goes in by hand at the **How.*. | AGENT-TASKS.md AT-13, NEXT.md, lanes-registered.json |
| methodology generator | - | not live | A methodology custom to each target's nature, with the knowledge rows, the harness and the tools wired in. It serves every programme, so it belongs to none. [ | lanes-registered.json |
| Money paths | - | not live | Gift cards, vouchers, loyalty points, payment methods and card authentication, on every in-scope host. [ | lanes-registered.json |
| object sweep 130 | - | not live | 130 non-GET object rows on api.superdrug.com that the record shows as never measured. [ | lanes-registered.json |
| Okx lane | - | not live | the okx programme: its scope, its recon and its attempts | AGENT-TASKS.md AT-15, lanes-registered.json |
| Owner directives | agent-01M80KM63GD47E9MXKG17X0HB3 | not live | keep his instructions as the dated record every lane reads before it acts | AGENT-TASKS.md AT-01 |
| paying programme | agent-01M9MKYT27ENPCZ8T22X238EW7 | not live | Answer one question from what the estate already holds. | AGENT-TASKS.md AT-55 |
| payout rail | agent-01M9MSE1GH67A5HNJJ89QT936A | not live | which platform can actually pay him from Egypt, named, and the row that answer moves | AGENT-TASKS.md AT-64 |
| Perlego filing | agent-01M9W2G3S9TA0AD2B795JZBC05 | not live | file the Perlego reports on HackerOne and record each report id with its programme - the lane the scheduler holds on a one-shot at 12:28 on | AGENT-TASKS.md AT-33, lanes-registered.json |
| perlego plan | agent-01M9MMRSWWZEDX4RE81G71FC4W | not live | Perlego is one of the two open programmes. | AGENT-TASKS.md AT-56 |
| read four Zoho report bodies | - | not live | Reads four filed reports in his own Zoho bug bounty portal and reports what is written in them. Read-only: no submission, no comment, no status change. [ | lanes-registered.json |
| Recon instrument | agent-01M9EVEFWF8VFRGYBPS5MRNFSD | not live | the instrument the recon lanes run, kept working rather than remembered - the lane the scheduler fires every 45 minutes | AGENT-TASKS.md AT-36, lanes-registered.json |
| Recon owner: complete map per target | agent-01M9MPGCV0ZSJ9VG15NPXK3SVF | not live | one complete system map per target it owns, from the tree rather than from a remembered shape - the lane the scheduler holds on a one-shot at 12:00 on | AGENT-TASKS.md AT-35 |
| Savers API | - | not live | api.savers.co.uk, the Savers brand of the same OCC layer. [ | lanes-registered.json |
| Savers app | - | not live | app.savers.co.uk, the Savers customer application. [ | lanes-registered.json |
| schema fuzzing instrument | - | not live | Installs and proves the schema-fuzzing tooling in the estate and answers whether it is worth installing for bounty work generally. [ | lanes-registered.json |
| shopify and temu | - | not live | One of the two rows for this lane: project shopify. One lane, one agent, one gate. | lanes-registered.json |
| shopify first row | agent-01M9MSN2J45QT803EMHKT9TCDT | not live | First row on Shopify, and the owner's priority is a strong non-duplicate rather than volume. Absorbed AT-21 (Shopify candidate lane) on | AGENT-TASKS.md AT-65, NEXT.md |
| skills wave 2 | - | not live | The second wave of class skills, taking the library from 12 to at least 32 in the format playbooks/INDEX.md fixes. The library serves every lane, so it is estate work. [ | lanes-registered.json |
| Small tasks pool | - | not live | the secondary work that never becomes a project: small tasks taken as they come, by his ask on | AGENT-TASKS.md AT-23, lanes-registered.json |
| Stack library | - | not live | the agent id this row named (agent-01M986HA0MXZN2Y75YF4S8YCYB) is not in the live list at 18:44, checked against all 20 live task agents, and nothing has moved its files. | AGENT-TASKS.md AT-04, lanes-registered.json |
| standoff target pick | agent-01M9WF8NAHVG32C3MM3SZRS5CA | not live | Pick and rank the targets worth working on Standoff 365, on the grounds that it is less contested than the western platforms. | AGENT-TASKS.md AT-66 |
| Superdrug and Savers storefronts | - | not live | www.superdrug.com and www.savers.co.uk and the calls their own bundles make. [ | lanes-registered.json |
| Superdrug API authz | - | not live | The SAP Commerce OCC layer on api.superdrug.com and api.savers.co.uk. [ | lanes-registered.json |
| Superdrug app session | - | not live | app.superdrug.com: the customer account and session layer. [ | lanes-registered.json |
| Superdrug evidence pack | agent-01M982BSJRQMAR2H3SG253PP2R | not live | the app order pack under `programmes/superdrug/03-evidence/` | AGENT-TASKS.md AT-19 |
| Superdrug health hosts | - | not live | videogp-api, app.pharmacy and the Savers equivalents. [ | lanes-registered.json |
| Superdrug OAuth and client family | - | not live | Named as a lane by the owner. No live agent carries it: the token endpoint sits inside the app session lane and the OCC authz inside the api lane, so it is registered wit. | lanes-registered.json |
| WPScan reply watch | agent-01M97VT478NPK1G9P2KGM768H7 | not live | watch the WPScan thread and record the vendor's reply, or the dated absence of one - the lane the scheduler keeps alive on a gmail subscription | AGENT-TASKS.md AT-26 |

## The tasks

| task | agent | live | what it is for | sources |
| --- | --- | --- | --- | --- |
| Agent mail notification manager | agent-01M869HD23HZ0C65SSFWXK74QP | not live | the agent that carries a notice from the mail account to main: it wakes on a message, decides whether the notice is for him, and forwards what is. | AGENT-TASKS.md AT-29 |
| Chain runner | agent-01M9B7M82DERYXX22BT7469J88 | not live | take a proven finding to a filed-ready package, the one lane that turns proof into a report | AGENT-TASKS.md AT-10 |
| Estate memory audit | - | not live | the audit of the estate's memory: that the files a reader is told to read exist, say what they claim, and are not contradicted by the tree beside them. | AGENT-TASKS.md AT-32 |
| Instinct-to-Instinct | agent-01M869HD9DE5PSRG01R2WB14SJ | not live | the agent that carries a request or a report between his Instinct and another person's, and returns the answer to the conversation it came from. | AGENT-TASKS.md AT-30 |
| Mailbox reply sweep | - | not live | read the mailbox each morning and answer, or record what needs him - the lane the scheduler keeps alive at 09:00 daily | AGENT-TASKS.md AT-25 |
| Proactive value creation | agent-01M869HCGFD8CDN8ZFG0TVRXVV | not live | the lane the scheduler fires every 480 minutes with platform-chosen fire times: find something that makes his day better before he asks for it, land it, and say what it w. | AGENT-TASKS.md AT-28 |
| Programme watch lane | - | not live | watch a programme for scope changes and keep its record current. Assigned | AGENT-TASKS.md AT-16 |
| Radar board | - | not live | the ranked board of what to hunt next, and why that order | AGENT-TASKS.md AT-14 |
| Submissions ledger | - | not live | the ledger of what was submitted, to whom, when, and what came back: one file per submission under `submissions/`, each naming its programme and its state. | AGENT-TASKS.md AT-31 |
| Superdrug fixture lane | agent-01M9F917SXCM179BDPAPVFTND7 | not live | the Superdrug candidate rows F1 to F14 and F17, kept current in the queue | AGENT-TASKS.md AT-17 |
| Superdrug target lock | agent-01M9EVEFWF8VFRGYBPS5MRNFSD | not live | the measurements that keep one target held to depth instead of hopping | AGENT-TASKS.md AT-12 |
| System map | agent-01M9EVEFWF8VFRGYBPS5MRNFSD | not live | the target's own system map: which service talks to which, and what is handed to whom | AGENT-TASKS.md AT-11 |
| كل مشكلة تتقفل | agent-01M9M0FE0YFKXVPA4HQ7CDQBCD | not live | You own closing the problems that are still open, one at a time, until they are closed. | AGENT-TASKS.md AT-57 |

## Findings

- `_shared/NEXT.md` carries a next action that names no task-table row, so no lane behind it is on record: الهارنس والأجنتس والأتمتة — `_shared/HARNESS-STATE.md`، `_shared/AGENT-TASKS.md`.; مراجعة الكلاسات — ليه الفايندنجز بتتسجّل by-design أو duplicate; مسار الكتابة والـpush — `scripts/push.py`، `scripts/gate-loop.py`، `.githooks/`; البرامج الخارجية — `programmes/_INDEX.md`، `programmes/hubstaff`، `programmes/pe.; البلوج والبورتفليو — ريبو `Tawffik.github.io` / `Tawffik/blog`; الاستيراد وخريطة المصادر — `_ingest/**`; الديون — العشرين بند اللي طلبها (`_shared/OWNER-CORRECTIONS.md` الجزء الثالث); دروس الكورس — `_shared/LEARNING-SERIES.md`; إعادة إنتاج MM-2 — `programmes/mattermost/reports/finding-2-private-run-read/`; مشروع الداتا ساينس — `Tawffik/ds-lifecycle-2026`; Lifecycle وملف الدورة — `programmes/superdrug/LIFECYCLE.md`; خريطة النظام — `programmes/superdrug/SYSTEM-MAP.md`
