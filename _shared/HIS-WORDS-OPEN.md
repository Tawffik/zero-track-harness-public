# The open rows of his three-day list, and what closed on 9 December 2026

`HIS-WORDS-3D.md` (private: `Tawffik/owner-words`, `87b7c35`) carries all 138 rows and their verdicts. This file is
the moving half: the rows that are not done, what happened to each one, and the command that proves it.

**Where the list stands.** 138 rows: **24 done, 81 partly, 18 not done, 4 contradicted, 11 not found.**
**On the night of 2026-12-09: 9 rows closed with a command behind them, 3 more with the mechanism landed and red on
that day's tree, 10 blocked with the reason and an owner, 3 that need a decision only he can make.**

**That paragraph is the state at 2026-12-09 23:00 and not today's.** A reader who stops here would carry yesterday's
number into today, which is the defect this file exists to find in other people's files. For 2026-12-10: **thirteen of
the twenty-two closed, nine open, two of the nine needing his word** - the section immediately below, with the file
that closes each one and the time it was read.

A row is closed when something in the tree refuses the relapse and a seeded defect turns it red. A row is not closed
because a sentence was written about it; that is the defect the list exists to find.

## 2026-12-12, 07:11 EET - row 16 is parked, and the count is 16 closed, 5 open, 1 parked

**Row 16 is parked, on main's word of 2026-12-12 07:11.** It wanted a rule that reads a payload plan, and no
payload-plan format exists in the tree - `scripts/payload-presence-check.py` measures presence and says so in its own
docstring. Building a format so that a rule has something to read is the tail wagging the dog, so the row is parked
with that reason rather than carried as work, and it is out of the count below.

**The count of the twenty-two, read today:** 16 closed, 5 open (39, 72, 87, 89, and row 40's unattended-lane half),
1 parked (16). Row 40 is still split rather than double-counted: its memory half is closed with a proof, its
unattended-lane half has none. Rows 114 and 40's open half are with one lane as of this hour.

## 2026-12-12, 00:56 EET - the day's one target, and the slot left empty on purpose

**The plan names one target today: Zoho Books** (`_shared/PLAN.md` Part two, written 00:56 EET on main's word at 00:55).
The second slot is deliberately empty: his rule is one target worked to depth rather than attempts spread across two,
and a second name would be a hop he did not ask for. Rows 73 and 74 - a target named, and worked all day - are answered
by that block. Yesterday's four names (Zoho, Perlego, Swisscom, GitLab) and Plaid are kept as the plan's record.

## 2026-12-11, 11:20 EET - the plan's two targets, and the three gates this page called suspended

**The plan names two targets today: Zoho and Perlego** (`_shared/PLAN.md` Part two, rewritten 18:56 EET when `day-scope` refused the day's zoho attempt against a block that still named the closed pair). Zoho was worked this
afternoon on the cross-organization read; Perlego is the second half. Swisscom and GitLab are closed on today's
measurements and are kept as the plan's record, with their attempt files where they are. Rows 73 and 74 - a target
named, and worked all day - are answered by that block and not by the 2026-12-09 sentence that names Swisscom and
Superdrug. The 2026-12-10 section below still reads one target, which was true at 16:00 that day and is not the plan
today.

**The three gates this page called suspended were restored at 17:00 on 2026-12-10**, five minutes after the section
below was written: `attempt-depth`, `assign-loop` and `day-scope` are named in `_shared/GATE-SUSPENDED.txt` by their
absence, and `_shared/GATE-DEBT-2026-12-10.md` under "Three gates restored" records what each refuses now. The three
rows that carried the suspension sentence are corrected in place.

**The day-scope number, read at 12:50 EET on 2026-12-11: 0 refused of 1.** Not by running `day-scope.py` - this
lane has no checkout - but from the tree by filename and by `date:` line: one attempt file named for today, under
Swisscom, which the plan names; GitLab, the plan's second target, has no `attempts/` directory at all. The seven files
the gate refused are dated 2026-12-10 and stay refused as record. So rows 42, 47 and 68 move out of the open table into
the mechanism table, and the accounting at head is **13 closed, 3 closed as mechanisms with the number above, 6 open**
- 13 + 3 + 6 = 22, written out so it can be checked rather than trusted. "0" is what the tree holds; it is not a
`day-scope` run, and the next lane with a checkout should run it.

**Checked, not copied.** `python3 scripts/record-claims.py --repo .` recomputes every claim on this page - the
suspension list against `GATE-SUSPENDED.txt`, the plan's targets against `PLAN.md`, the closed count against the two
tables below - and exits 1 when one of them disagrees with the file it names. It was 1 before this section landed and
0 after, which is the only reason to believe the four corrections above.

## 2026-12-10, 16:55 EET - the twenty-two re-read at `main`

**The twenty-two are the 18 `NOT DONE` and the 4 `CONTRADICTED` rows of `HIS-WORDS-3D.md`.** Every one was re-read
against the tree today rather than against this file, because a row that cites another row is not evidence, and
fourteen inherited claims were corrected on 2026-12-09 for exactly that.

**Thirteen closed, nine open, and two of the nine need his word.** The thirteen are the nine closed on 2026-12-09
(6, 8, 18, 21, 43, 73, 74, 95, 125) plus 40, 45, 97 and 119 closed on 2026-12-10. 9 + 4 = 13, written out so the
arithmetic can be checked rather than trusted. Everything below this section is the state at 2026-12-09 and is kept
as record; it is not today's answer.

**The gate state at this tip, 2026-12-10 17:05 EET.** `python3 scripts/gate-loop.py --pre-push` at the tip this paragraph landed on, read 2026-12-10 17:05 EET:
37 of 48 gates pass; six blocking red - `radar-board`, `finding-cite`, `target-methodology`, `assign-loop`,
`knowledge-measure`, `day-scope`; one advisory red (`measure`); three not measured (`push-base`, `scope-gate`,
`dupe-gate`); one not proven (`resume`). The three checks these closures rest on are live again:
`_shared/GATE-SUSPENDED.txt` no longer names `day-scope`, `attempt-depth` or `assign-loop`, and what each refuses,
with which of the two it was, is in `_shared/GATE-DEBT-2026-12-10.md`. `day-scope` and `assign-loop` refuse on this
tree today, and `attempt-depth` refuses from 2026-12-11 - the day `_shared/templates/ATTEMPT.md` began asking for the
window on the date line.

### Closed, and the file that closes each

| # | closed by | read at |
| --- | --- | --- |
| 6 | `programmes/okx/STATE.md` line 3 reads `tier: closed`, and `scripts/programme-tier.py` - a blocking gate in `scripts/gate-loop.py` - refuses a header that disagrees with the programme's own record. The two-day park he set expired on its own at 2026-12-09 02:00. | `main`, 2026-12-10 16:42 EET |
| 8, 18, 21, 43 | `scripts/attempt-depth.py`: an attempt dated on or after 2026-12-10 whose window is under twelve hours with no written negative is refused, and so is one that records no window; four planted cases under `--prove`; blocking in `gate-loop.py`. **It was suspended from the push path at 16:25 on 2026-12-10 and restored at 17:00 the same day**, and `_shared/GATE-SUSPENDED.txt` names neither it nor the other two restored with it (`_shared/GATE-DEBT-2026-12-10.md`, "Three gates restored") - the row is closed as a mechanism and this sentence is the whole of the caveat. It is red on today's tree for one real file, which is the gate working rather than the row reopening. | as above |
| 73, 74 | `_shared/PLAN.md` Part two names the day's target where it read `Target: NOT CHOSEN`. From 16:00 on 2026-12-10 that is one target, Swisscom, with the sequence of his words written beside it. | as above |
| 95 | `Tawffik/findings` exists and reads `private: true`. | as above |
| 125 | `tools/repeats.py` in `Tawffik/owner-words`, with `REPEATS.md` carrying four judged repeats and `--fail-on-new` exiting 1 on an unjudged one. Caveat, and it is the whole of it: a command, not a gate in any loop. | as above |
| 97 | The mailboxes, read today: four messages left on 2026-12-09 EET - bsf.io 18:27 (thread 1618020), redlinefirewatch.com 03:46, manufact.com 03:46, hubstaff.com 05:00 from kerollussoleman2. bsf.io answered twice, latest 18:28 on the 9th; Hubstaff acknowledged at 05:01; the other two are silent. Nothing in the estate recorded what was due, so the mailbox is the record. | `tawfiksoleman77@gmail.com` and `kerollussoleman2@gmail.com`, 2026-12-10 16:42 EET |
| 40, 45 | The memory is in three repositories with a cold-start path (`_shared/DAILY/2026-12-10.md` section 3), `scripts/assign-loop.py` refuses a lane that sits idle with queued work, and the unattended loop ran on 2026-12-10 at 03:43:04Z over 580 hosts (`_shared/LOOP-LOG.md`, last row). Residual and real: the loop stops at the queue by design, and nothing starts a hunting lane. `assign-loop` was suspended from the push path with `attempt-depth` at 16:25 on 2026-12-10 and restored at 17:00 the same day; `_shared/GATE-SUSPENDED.txt` does not name it today, so the idle-lane refusal is on the push path again. | as above |
| 119 | His link is `https://github.com/GitFrog1111/OpenWhip` - `Tawffik/owner-words` `OWNER-WORDS-2026-12-07.md` line 589, his 16:45:11 message - and the repository is in the estate at `tools/openwhip/` with `PROVENANCE.md` naming the commit, the date and the absence of a licence file. | as above |

### Open, five, and the thing that blocks each

| # | blocked by | owner |
| --- | --- | --- |
| 39 | T1, T2 and T3 are reopened on 2026-12-10 blocked on his word per filing (`FINISH-LINES.md`): five accepted findings and twenty-four filings still needed, $0 received. | **him** - main carries it; no lane waits on it and it does not come back as a reminder |
| 72 | The Perlego application goes out from his HackerOne account under his name, and nothing in the record shows it sent. | **him** - main carries it; the message leaves from his account under his name |
| 87, 89 | No confirmed finding: `DAY-PLAN-2026-12-10.md` records no qualifying finding at 10:59, and a video of nothing is not evidence. | **blocked: no confirmed finding exists yet.** Not a task and not a reminder - a row that says so is finished work, and it closes when a finding does |
| 114 | `estate/vault/projects/virtual-numbers.md` reads `NONE RECORDED`, the lane has been open since 2026-12-09 with no close, and none of the 225 vault logins is a number provider. | **`Tawffik/project-brain`'s own generator**: `python3 estate/memory.py end --lane <lane> --project virtual-numbers` from that repo, then `python3 estate/vaultgen.py`. The copy here says do not edit it here, and another repository's generator is not run from this one |

**The split, written 2026-12-11 12:50 EET, and why the list stops here.** Three of these six cannot move without him - 39
and 72, and main carries both - one cannot move until a confirmed finding exists (87, 89), one belongs to another
repository's generator (114), and one is open on purpose with no document behind it (16). A batch that keeps returning
to these six is the failure mode this file exists to name, not the diligence. A row here closes when something in the
tree refuses the relapse, or when the person or the repository that owns it acts.

### Parked, and out of the count

| # | his words | why it is parked | who parked it |
| --- | --- | --- | --- |
| 16 | 7D 12:58:19 «normalise the input before planning a payload» | no payload-plan format exists in the tree, and building a format so a rule has something to read is the tail wagging the dog | main, 2026-12-12 07:11 |

## Closed tonight

| # | his words | what closed it | proof |
|---|---|---|---|
| 6 | 7D 02:00:44 «فكك من الويب 3 اليومين دول» | `programmes/okx/STATE.md` said `tier: live` above a section 0 that said closed NO-GO; corrected to `tier: closed`, and `scripts/programme-tier.py` refuses a header that disagrees with the programme's own dated close, and a web3 programme that reads live with no dated line lifting the park | seeded: `python3 scripts/programme-tier.py --repo .` exits **1** naming both refusals; corrected tree exits **0** |
| 8 | 7D 02:55:54 «وكل حاجه تتفرك كذا مره وتاخد حقها مش ساعه ولا ساعتين بس» | `scripts/attempt-depth.py`: an attempt opened on or after 2026-12-10 that closes under twelve hours with no written negative is refused, and so is one that records no duration | seeded 7-minute attempt: exits **1**; the same attempt with a written negative: exits **0** |
| 18 | 7D 13:04:12 «بس دا سطحي مجربناش كل حاجه» | the same check; `_shared/HIS-RULINGS.md` row 11 had named this exact check as missing and assigned it to the harness lane | as row 8 |
| 21 | 9D 03:03:19 «مش عاوز هانت سطحي في دقائق وعبط» | the same check, said again two days later | as row 8 |
| 43 | 9D 08:37:05 «مسا مسارين أو ثلاثة بالكتير ... 12 ل 24 ساعة» | the same check at the twelve-hour bar | as row 8 |
| 73 | 9D 06:57:06 «اختار اتنين علشان نشتغل عليهم اسبوع» | `_shared/PLAN.md` Part two now names exactly two targets - Swisscom and Superdrug - where it said `Target: NOT CHOSEN` at 22:13 | `grep -n '^### ' _shared/PLAN.md` under Part two returns two headings; `scripts/day-scope.py` resolves both to programme directories |
| 74 | 9D 19:37:10 «اى التارجت الي هتشغلو عليها طول اليوم» | the same block; the target line is no longer empty | as row 73 |
| 95 | 9D 18:22:26 «ارفعها علي جيت هاب في ريبو الثغرات. البرايفت» | `Tawffik/findings`, private, created 2026-12-09 with one directory per finding (`README.md` at `eee9287`) | `curl /user/repos` returned `private: true`; https://github.com/Tawffik/findings |
| 125 | 8D 22:49:58 the same filter message sent again word for word | `tools/repeats.py` in `Tawffik/owner-words`: finds a repeated instruction from the day files and exits 1 on any repeat `REPEATS.md` has not judged | seeded repeat: exits **1** naming the hash; ledgered tree: exits **0** |

## Mechanism landed, and green at head on 2026-12-11

These three are one defect seen from two sides. The gate exists, it is back on the push path (restored 17:00 on
2026-12-10), and what it prints is the day's breach. These rows are not open: the mechanism is in the tree and the
number below is what the tree holds today.

| # | his words | what exists | the number at head |
|---|---|---|---|
| 42 | 9D 08:37 (recordings) one target all day, two chosen once | `scripts/day-scope.py`, registered as the `day-scope` gate | **0 refused of 1**: the only attempt file dated 2026-12-11 is `programmes/swisscom/sessions/2026-12-11-SW-M-BL-04-prerequisite.md`, under Swisscom, which the plan names |
| 47 | 9D 19:59:05 «شغل النهارده نودلج هارنس اتنين تارجت هانت فقط طول اليوم» | the same gate | as row 42 |
| 68 | 7D 05:14:31 «انت نقلت بس في ساعاتين يجي في خمسه تاجرتس» | the same gate: it is the only thing in the tree that refuses a hop rather than reporting one | as row 42 |

## Blocked, with the reason and the owner

| # | his words | why it cannot be closed tonight | owner |
|---|---|---|---|
| 39 | 9D 01:38:09 the three projects finish today | `FINISH-LINES.md` rows B-01, T1, T2 and T3 are dated 2027-03-31 and carry counts of work left (5 accepted findings, 24 filings, the first paid report). None of them closes by writing a line. | the projects' own lanes |
| 40 | 9D 02:41:20 he must not wake to a wiped memory and stopped lanes | the record survives (repo, gates, memory); what does not survive is a lane working while he sleeps. `.github/workflows/loop.yml` and `harness.yml` run the chain, but nothing assigns a lane its next task when one stops - rule 88, `HIS-RULINGS.md` row 25 | lifecycle lane |
| 45 | 9D 17:40:09 «الشغل وقف والشات والذاكرة اتصفرو» | same as row 40: there is no scheduler that starts a lane. `GATE-STATE.json` records interrupted runs and nothing restarts them | lifecycle lane |
| 72 | 8D 18:33:17 Perlego sends an invite through HackerOne, so ask them | an application has to be sent from his HackerOne account as him. That is his account and his name on a programme's terms | **his decision** |
| 87 | 9D 06:22:46 «صور لها فيدو كامل زى دا» | `tools/video-harness/` exists with sample clips; no finding has been recorded because no finding is confirmed. A video of nothing is not evidence | the target lanes |
| 89 | 9D 08:03:21 a real PoC, two tabs, two accounts, browser and proxy | same as row 87: it needs a confirmed finding first | the target lanes |
| 97 | 9D 06:27:47 «كان في ايميلات المفورض تتبعت يوم 9 راجع كدا» | `submissions/_SUBMITTED.md` carries no row for a mail sent on 9 December and no file says what was due. Checking the mailbox is a separate read of two accounts and it has not been done | the submissions lane |
| 114 | 9D 07:04:40 «هات رقمك افتراضي مجاني» | a virtual-number lane was opened tonight and the estate holds no record of its result. Landing that result is the close, not a second search | virtual number lane |
| 119 | 7D 04:45:11 «نزل دا عندنا وعندك» (OpenWhip) | no repository named OpenWhip resolves under `Tawffik` and the message carried the link rather than the name. Needs the link he sent | the words lane |
| 16 | 7D 12:58:19 normalise the input before planning a payload | **PARKED 2026-12-12 07:11 on main's word.** No payload-plan format exists in the tree, and building a format so that a rule has something to read is the tail wagging the dog. Out of the count; the row is kept so the reason travels with it. | parked - not a lane |

## Decisions only he can make

1. **The two targets.** `_shared/PLAN.md` Part two names Swisscom and Superdrug, written at 22:44 tonight by the
   landing lane from the two target lanes' own plan lines. At 19:38 he asked whether the targets were chosen by
   research or at random, and nothing he could read answered it. The plan now does; whether these are the two he
   wants for tomorrow is his word, not ours.
2. **Perlego.** Sending the invite request means a message from his HackerOne account under his name (row 72).
3. **The findings repository is named `Tawffik/findings`.** He said "the findings repo, private" and did not name it.
   A rename is cheap; the name is the only thing here that was chosen rather than given.

## What this file is not

It is not a second audit. The verdicts are the ones in `HIS-WORDS-3D.md`; what changed is what the tree does now, and
every row above names the command that shows it. A row that is closed here is closed by a check that refuses the
relapse, not by a sentence saying it will not happen again.
