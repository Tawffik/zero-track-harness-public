# ENTRY-PATH-STATE-2026-12-12 - the three questions, their answers, and the monitor that re-asks them

**Updated 2026-12-15: the locations below are as of 12 December.** Two things named in this record have moved since. The precedence block is no longer inside `_shared/START-HERE.md`; it is `AGENTS.md`'s section "Which file wins when two disagree". And `STATE-NOW.md` stopped carrying state on 2026-12-14 and is now a pointer to `_shared/STATE.md`. Every line below reads as what was true when it was checked, not as where to look now.

**A dated snapshot, not a start.** `AGENTS.md` is the entry point and the one read order is `_shared/START-HERE.md`.
This page says what the entry path looked like when it was checked, and what to re-run. It is true as of the times
written next to each line and it will go stale; where it disagrees with the file it describes, the file wins.

**Why it exists.** On 2026-12-12 the entry path was verified three times - once red, twice green - and every one of
those checks lived in a chat message. A chat is not a record. This page is the record of the check, so that a lane
waking into a wiped conversation knows what was true, when, and how to find out whether it still is.

## 1. The three questions, and their answers at 14:30 EET

**Q1. Can a reader who has not opened `_shared/START-HERE.md` reach the three files that matter?**
Yes, from one file. `AGENTS.md:31` says the three-file list is "the one place that names all three:
`_shared/OWNER-RULES.ADDITIONS.md`, `STATE-NOW.md` and `_shared/AGENT-TASKS.md`", `AGENTS.md:90` carries the
owner-record list again, and `AGENTS.md:37` names `STATE-NOW.md` as work file 0. All three resolve. This was not true
before 12:03: `AGENTS.md` then named two of the three and the third came only from `_shared/READ-FIRST.md:23`.

**Q2. Does `_shared/START-HERE.md` carry a precedence block?**
Yes, at line 42, headed "**Which file wins when two disagree**", six bullets, opening with "The first four lines are the
estate's own sentences, quoted with the path and line they live at. The last two are written here because nothing states
them." Its citations, checked at 14:30: `AGENTS.md` line 40 (where the sentence starts), `MEMORY.md` line 348,
`BOOT.md` line 10 - all three exact. At 11:23 all three citations were wrong (21-22, 346, 8); they were corrected by
12:04, and the `AGENTS.md` one moved from 41 to 40 by 12:59.

**Q3. Does `scripts/one-entry.py` enforce the read order it claims?**
Yes, and it is green at head. Run at 14:30 against a reconstruction of the files it reads: `one-entry CLEAN one entry
point (AGENTS.md, `entry-point: yes`), 13 front-door file(s) pointing at it, 19 tracked markdown file(s) scanned`,
exit 0. The procedure is `_shared/GATES-WITHOUT-A-TOKEN-2026-12-12.md`; the script is 8,641 bytes.

## 2. What it looked like when it was red

At 11:48 the same run returned exit 1:

```
one-entry  FAIL  1 defect(s)
  - `_shared/LANE-BRIEF.md` is in the read order and does not name AGENTS.md in its first 25 lines, so a lane that starts there is not sent to the entry point
```

`_shared/LANE-BRIEF.md` contained the string `AGENTS` zero times, at any line, while `scripts/gate-loop.py:288` runs
one-entry as a blocking gate. The fix landed inside the hour: the file now opens at line 7 with "**The entry point is
`AGENTS.md` at the repo root.**"

The lesson worth carrying: the gate had been failing at head for at least forty minutes before anyone ran it against the
real files, and the fixture runs that passed in the morning proved the script's logic, not the tree's state.

## 3. The monitor, and how to recreate it

A 90-minute cadence wake watches six files and fires only when one of them changes size, measured as the byte count of
the file after `tools github get-file-content --json | jq -r .content > FILE` and then `wc -c FILE`. Baselines at 14:30:

| File | Bytes |
| --- | --- |
| `AGENTS.md` | 8,793 |
| `_shared/START-HERE.md` | 357,950 (2,933 documents) |
| `_shared/OWNER-RULES.md` | 140,501 |
| `_shared/OPERATING-RULES.md` | 16,926 |
| `_shared/DAILY/2026-12-12.md` | 9,092 |
| `_shared/LANE-BRIEF.md` | 7,826 |

It also fires on a day rollover, because document three of the read order is `_shared/DAILY/<today>.md` and a new day is
a new file. **A wiped chat loses the schedule itself**, so a lane that finds this page and no wake should recreate it
with these six baselines and the three questions above as the prompt, and should take fresh baselines rather than these
ones, because they are hours old by the time anyone reads this.

Two defects found in the monitor on its first two fires, both fixed and both worth knowing before writing another:
a baseline taken from the API's content length and compared against `wc -c` of the saved file is off by one, so the
trigger must name its measurement method; and a trigger that watches six files will fire on the busiest of them, so the
interval should be set against how often they actually move.

## 4. What this page does not say

- It does not say the entry path is correct in substance, only that the three checks pass. Whether the read order is the
  right order is a judgement, and it lives in `_shared/START-HERE.md` and `_shared/OWNER-RULES.md`.
- It does not cover the 2,933 documents behind the index. The run sees 19 markdown files, not the tree.
- It does not replace a run. If the monitor fires, re-run the three; do not read this page and assume.
