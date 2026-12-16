# AGENT-ROSTER

Read from the task scheduler at 2026-12-15T22:42:10Z. Written by `scripts/agent-table.py --roster-from <json>` from
the scheduler's own answer to `tools tasks list --json`; never hand-edited, and never typed from memory.

**This is a photograph, and the stamp is the edge of it.** It is what the scheduler held at 2026-12-15T22:42:10Z, not what it holds
now: when an agent stops or a lane is deleted, this file is stale rather than wrong, and a check that reads it will name
the agents that just left. Refresh both photographs in the same run - `agents.py --tasks <json> --write` and
`agent-table.py --repo . --roster-from <json> --write` - before believing a red about a dead wake. (Main, 2026-12-12
15:42, after `agents.py --check` reported three dead wakes that were only the previous photograph.)

**Why this file exists.** `_shared/AGENT-TASKS.md` binds every lane to an agent, and on 2026-12-09 nine
of its rows named agent ids that had been deleted - every one of them still saying `open`. The check
that was supposed to catch that compared the rows against `_knowledge/LANES.md`, which named the same
dead ids, so the table read staffed while nobody was on nine lanes. A row naming an agent the scheduler
does not have is a lane that has stopped silently, which is the thing this whole table exists to stop.

**How the gate reads it.** `scripts/agent-table.py` alarms on a row whose agent this list does not
carry, and on an agent on this list that has a wake or a subscription and no row in the table. A roster
older than 24 hours is named rather than trusted, because a snapshot that old cannot say who is
live; the alarm says so once and no per-row judgement is made from it. An agent with no wake and no
subscription is a task rather than a lane - its record is its todo - and is not expected to have a row.
A platform agent's schedule is held by the platform, so it needs no row either.

**How to refresh it.** `python3 scripts/agent-table.py --repo . --roster-from <the json the task list
returned>` and commit the result. The lifecycle lane owns the refresh; the alarm on a roster over its
bar is the thing that asks for it.

**The timeline.** Every agent on this list reads the timeline at `_shared/TIMELINE.md`, and that is the
only path to it: `_shared/TIMELINE-PATH.json` names it once, `scripts/timeline-path.py --repo . --show`
prints it with the id of the Drive copy, and `scripts/timeline-path.py --repo . --check` fails when this
paragraph stops naming it. The Drive copy is uploaded from that file; the file is the authority.

| agent | name | what keeps it alive | platform |
| --- | --- | --- | --- |
| `agent-01M869HCGFD8CDN8ZFG0TVRXVV` | Proactive value creation | recurring every 480 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 2:47:43 AM EET) | yes |
| `agent-01M869HD23HZ0C65SSFWXK74QP` | Agent mail notification manager | nothing: no wake and no subscription, so it is a task and not a lane | yes |
| `agent-01M869HD9DE5PSRG01R2WB14SJ` | Instinct-to-Instinct | nothing: no wake and no subscription, so it is a task and not a lane | yes |
| `agent-01M80KM63GD47E9MXKG17X0HB3` | main (this conversation) | not in the scheduler at 2026-12-15T22:41:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: standing wakes (read by main at 11:16 EET) | no |
| `agent-01M97VT478NPK1G9P2KGM768H7` | WPScan reply watch | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 10080 minutes, platform-chosen fire times (next Tuesday, December 15, 2026, 8:34:57 PM EET); subscription: gmail | no |
| `agent-01M982BSJRQMAR2H3SG253PP2R` | lifecycle owner | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Wednesday, December 9, 2026, 6:05:30 PM EET); recurring every 360 minutes, platform-chosen fire times (next Wednesday, December 9, 2026, 10:55:55 PM EET) | no |
| `agent-01M9B7M82DERYXX22BT7469J88` | daily attempts | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: one-shot "at(2026-12-10T13:00:00)" in Africa/Cairo (next Thursday, December 10, 2026, 1:00:00 PM EET), threshold 30 min; recurring "cron(0 21 * * ? *)" in Africa/Cairo (next Thursday, December 10, 2026, 9:00:00 PM EET), threshold 90 min | no |
| `agent-01M9BPP2E7Q3YZVFNT6S9PZ7DS` | commitments upkeep | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 180 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 1:38:16 AM EET); subscription: gmail | no |
| `agent-01M9C882AMWRTDD46KPDH6SQRQ` | his words: chat to files | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 120 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 2:53:25 AM EET); recurring every 720 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 9:12:32 AM EET) | no |
| `agent-01M9ESS54JMQ5ZGDG8JGYYWB7H` | content pipeline | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring "cron(10 7 * * ? *)" in Africa/Cairo (next Friday, December 11, 2026, 7:10:00 AM EET), threshold 25 min | no |
| `agent-01M9ESS600GP0NB0K0VNCQM3MN` | data science project | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 360 minutes, platform-chosen fire times (next Thursday, December 10, 2026, 1:36:13 PM EET) | no |
| `agent-01M9EVEFWF8VFRGYBPS5MRNFSD` | recon instrument | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 45 minutes, platform-chosen fire times (next Thursday, December 10, 2026, 12:07:58 PM EET) | no |
| `agent-01M9F917SXCM179BDPAPVFTND7` | fuzz and code review | not in the scheduler at 2026-12-12T08:25:04Z - kept because _shared/AGENT-TASKS.md still names it; last known: nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9M0FE0YFKXVPA4HQ7CDQBCD` | كل مشكلة تتقفل | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 15 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:18:16 PM EET) | no |
| `agent-01M9MCB4D7JPGQYMK53REPSDR8` | measure and improve while hunting | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:46:56 PM EET); recurring every 120 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 6:25:51 PM EET); recurring every 360 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 8:27:51 PM EET) | no |
| `agent-01M9MKYT27ENPCZ8T22X238EW7` | paying programme | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 600 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:21:50 PM EET) | no |
| `agent-01M9MM1YS4PKGYC42E8Z8F0M09` | custom fuzzing | not in the scheduler at 2026-12-12T09:39:44Z - kept because _shared/AGENT-TASKS.md still names it; last known: one-shot "at(2026-12-12T11:30:00)" in Africa/Cairo (next Saturday, December 12, 2026, 11:30:00 AM EET), threshold 30 min | no |
| `agent-01M9MM2DES5HYT06F3EY6N11X4` | chat memory | not in the scheduler at 2026-12-12T09:39:44Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 11:43:39 AM EET) | no |
| `agent-01M9MMRSWWZEDX4RE81G71FC4W` | perlego plan | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 720 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 10:04:59 PM EET) | no |
| `agent-01M9MMRTSFVVVJD1A5B2Y54YGV` | hubstaff api | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 360 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:18:30 PM EET) | no |
| `agent-01M9MN3JRCZT3MRMAN0A4X4C8W` | aiven access | not in the scheduler at 2026-12-12T08:41:28Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 45 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 10:52:37 AM EET) | no |
| `agent-01M9MN78FGSQ4194C6B3YB4930` | harness build | not in the scheduler at 2026-12-12T09:39:44Z - kept because _shared/AGENT-TASKS.md still names it; last known: one-shot "at(2026-12-12T11:45:00)" in Africa/Cairo (next Saturday, December 12, 2026, 11:45:00 AM EET), threshold 20 min | no |
| `agent-01M9MN8DC1TDS4M099HREJ767Q` | cld claim token | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 45 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:23:25 PM EET) | no |
| `agent-01M9MN8E3TP5MEQP9JZE2BAYK8` | cld credential survival | not in the scheduler at 2026-12-12T09:01:05Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 10 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 10:43:05 AM EET) | no |
| `agent-01M9MN8EVBSK7CENKPNBRX4ZND` | cld private delivery | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:04:03 PM EET); recurring every 10 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:11:48 PM EET) | no |
| `agent-01M9MN8FN2J9V0T5HZAAPTBHT6` | cld signature | not in the scheduler at 2026-12-12T08:41:28Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 30 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 10:59:29 AM EET) | no |
| `agent-01M9MN8GBW7KC94FAE0YS9BBMX` | cld mediaflows | not in the scheduler at 2026-12-12T09:31:45Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 120 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 11:41:57 AM EET) | no |
| `agent-01M9MN8H3DAQVRTKX4HHXG0K92` | cld upload preset | not in the scheduler at 2026-12-12T08:31:02Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 120 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 11:00:35 AM EET) | no |
| `agent-01M9MN8P7YVTYPNY9G9KNHGRCJ` | cld console settings | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:18:45 PM EET) | no |
| `agent-01M9MN8Q13YCB6DTM0PD3F2WFB` | cld dimensions | not in the scheduler at 2026-12-12T15:15:58Z - kept because _shared/AGENT-TASKS.md still names it; last known: nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9MN8QS3XVEHW2GGPB4208AE` | aiven surface | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 45 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:08:07 PM EET) | no |
| `agent-01M9MN8RG3GNG9D7X562E0NEEW` | aiven tenant | not in the scheduler at 2026-12-12T08:41:28Z - kept because _shared/AGENT-TASKS.md still names it; last known: one-shot "at(2026-12-12T10:45:00)" in Africa/Cairo (next Saturday, December 12, 2026, 10:45:00 AM EET), threshold 20 min | no |
| `agent-01M9MN8SBA7AH33E3RH7NRT8W7` | aiven api objects | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:16:04 PM EET) | no |
| `agent-01M9MP4J9PNE2PG2DHT41JC0J4` | his 18 undone | not in the scheduler at 2026-12-12T09:01:05Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 30 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 11:01:20 AM EET) | no |
| `agent-01M9MP5ZW4FM5F931ZCBFBRW4T` | lane keeper | not in the scheduler at 2026-12-12T09:39:44Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 30 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 11:38:57 AM EET) | no |
| `agent-01M9MPG5ERSEW7MMK9EZBE5ABV` | class knowledge | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 360 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 7:50:34 PM EET) | no |
| `agent-01M9MPGCV0ZSJ9VG15NPXK3SVF` | recon owner | not in the scheduler at 2026-12-12T09:39:44Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 11:45:29 AM EET) | no |
| `agent-01M9MPGE049SV5F8YXPDC63EZ5` | 24h plan | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 60 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:17:38 PM EET); recurring every 45 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:32:54 PM EET) | no |
| `agent-01M9MPGME6GFXSMCDQQZ1S1YZV` | knowledge quality filter | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 120 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 7:09:15 PM EET) | no |
| `agent-01M9MPQ1TEC8N8759K7WXJNHXA` | aiven object sweep | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 45 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:15:58 PM EET) | no |
| `agent-01M9MSE1GH67A5HNJJ89QT936A` | payout rail | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 45 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:37:46 PM EET) | no |
| `agent-01M9MSN2J45QT803EMHKT9TCDT` | shopify first row | not in the scheduler at 2026-12-15T09:16:00Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 30 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 5:29:40 PM EET) | no |
| `agent-01M9MT39M59DNJHDR6Q09TNYY5` | agents room: groq and watchdog | not in the scheduler at 2026-12-12T13:42:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: recurring every 240 minutes, platform-chosen fire times (next Saturday, December 12, 2026, 12:05:06 PM EET) | no |
| `agent-01M9PE35CM614P7H8CQCNM6X73` | Web series production Ep0-1 | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9PQCHKBF7AX4DGBSVSB1MNP` | Re-cut Ep 7-9 | one-shot "at(2026-12-16T00:40:00)" in Africa/Cairo (next Wednesday, December 16, 2026, 12:40:00 AM EET), threshold 12 min | no |
| `agent-01M9QA553ECEE4BGEH3P3ZMQJN` | Series lane C: Ep5 | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9QSQBZG0NCHPHBGHHB843F9` | Mechanism episodes s1 s2 s3 s7 s8 s14 | recurring every 60 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 1:30:44 AM EET) | no |
| `agent-01M9VWJS6C498W5BH8PJ0Q2N93` | Series lane E: Ep2 Ep3 Ep10 (continued) | recurring every 45 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 12:38:30 AM EET) | no |
| `agent-01M9W2G3S9TA0AD2B795JZBC05` | Lane: Perlego two reports | not in the scheduler at 2026-12-15T22:41:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: 3 wake schedule(s), as read by main at 11:16 EET | no |
| `agent-01M9WF8FEGA8HZZQTFM0PFK64G` | Entry files lane (long-lived) | not in the scheduler at 2026-12-15T22:41:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: 1 wake schedule(s), as read by main at 11:16 EET | no |
| `agent-01M9WF8M6G70XRRCATMV46A8KV` | Cloudinary + Aiven plan lane (long-lived) | not in the scheduler at 2026-12-15T22:41:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: 1 wake schedule(s), as read by main at 11:16 EET | no |
| `agent-01M9WF8NAHVG32C3MM3SZRS5CA` | Standoff target pick lane (long-lived) | not in the scheduler at 2026-12-15T22:41:01Z - kept because _shared/AGENT-TASKS.md still names it; last known: 1 wake schedule(s), as read by main at 11:16 EET | no |
| `agent-01M9XCVKJARZ3JTG1DWZ34A67D` | new-programme watcher | recurring "cron(0 */6 * * ? *)" in Africa/Cairo (next Wednesday, December 16, 2026, 12:00:00 AM EET), threshold 60 min | no |
| `agent-01M9XD8TSWHFWY9PE24RE1T89K` | asset-delta | recurring every 360 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 3:29:15 AM EET) | no |
| `agent-01M9XEHZZGQ9Y6THGKJC25H61T` | Citation verifier | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XGP2C2P1E3QEAYYVHM8HXD` | MES hunt from his kit | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XK9NT6ZPK0DNVKNWDDJFNS` | harness first measured run | recurring every 120 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 12:38:19 AM EET); one-shot "at(2026-12-16T01:15:00)" in Africa/Cairo (next Wednesday, December 16, 2026, 1:15:00 AM EET), threshold 45 min | no |
| `agent-01M9XKCVTW6V3S1NN2721SZV6J` | ep1 voice takes | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XPXHKPBK1V6V5BZ3V2AGBB` | Add email-normalisation ATO skill | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XR09641QCB6DBR4P9RV4B2` | The series: every episode to passing | one-shot "at(2026-12-16T00:40:00)" in Africa/Cairo (next Wednesday, December 16, 2026, 12:40:00 AM EET), threshold 15 min; recurring every 90 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 1:47:30 AM EET) | no |
| `agent-01M9XR58RTVCK7MTJ2SYD4EYRF` | Five error classes: make them refusable | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XR5FA500W1QKAVG44VANJR` | Bug bounty: permanent | recurring every 120 minutes, platform-chosen fire times (next Wednesday, December 16, 2026, 12:45:52 AM EET) | no |
| `agent-01M9XSZ7YQHKNBEE8TSRR8PB48` | The eight blocked modules | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XVC0YH6AKCAZQJET73F5JS` | Take down video 5jf6vdJxnJk | nothing: no wake and no subscription, so it is a task and not a lane | no |
| `agent-01M9XX62F4ZQY7MS1TE9FDJ098` | Find the Mechanism publisher | nothing: no wake and no subscription, so it is a task and not a lane | no |
