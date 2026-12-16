# Lane moves - the hourly coordinator

**What this is.** His instruction of 2026-12-12 09:47 EET: every hour, unattended, scan the lanes; a lane with no wake, or with no movement in two hours while it still has open work, gets a move message naming the one next action it owns; a lane that has finished gets its todo closed, not a nudge.

**Read at** 2026-12-12T17:17:01+02:00 · scheduler snapshot taken 2026-12-12T17:15:47+02:00 · 13 lane(s) · 0 to move · 1 finished · 9 quiet · 1 stood down · 2 whose row is closed

**It does not send.** An agent may only message its own parent, so each move below is printed and written for the main agent to send, already addressed. A mover that cannot deliver says so rather than counting itself done.

## Finished - close the todo, do not nudge

Each reason was measured against the snapshot named in the header: a lane that has just reported still reads quiet until the next read.

| lane | reason | read at |
| --- | --- | --- |
| class knowledge | no movement in 164 minutes and no open item: finished, close its todo rather than nudge it | 2026-12-12T17:15:47+02:00 |

## The scheduler keeps an agent whose row is closed

Not work: the row says so. What needs stopping is the agent.

| lane | row | reason |
| --- | --- | --- |
| hubstaff api | AT-53 | its row AT-53 is done and the scheduler still keeps the agent: not a move - what needs stopping is the agent, not the row |
| perlego plan | AT-56 | its row AT-56 is stopped and the scheduler still keeps the agent: not a move - what needs stopping is the agent, not the row |

## Stood down - nothing to check and nothing to move

| lane | reason |
| --- | --- |
| standoff target pick | no wake and no open todo: stood down (the rebuild records it as stood down) - a wake would have nothing to check, so this is not a move |

## Every lane, so the quiet ones are visible

| lane | wakes | idle (min) | open items |
| --- | --- | --- | --- |
| كل مشكلة تتقفل | 1 | 10 | 1 |
| measure and improve while hunting | 3 | 25 | 0 |
| shopify first row | 1 | 109 | 0 |
| cloudinary aiven plan | 1 | 9 | 0 |
| 24h plan | 2 | 28 | 0 |
| knowledge quality filter | 1 | 7 | 0 |
| entry files | 2 | 42 | 0 |
| payout rail | 1 | 24 | 0 |
| Proactive value creation | 1 | - | 0 |

