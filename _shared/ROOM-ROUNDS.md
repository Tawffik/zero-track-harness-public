# Rounds in the room, and the one number that says whether it works

**Why this file.** "14 lanes alive" and "one lane answering" are both true on the night of 2026-12-12, and neither
tells him whether the room works. This is the number that does: of the lane replies in a round, how many named the
speaker immediately before them. A reply that cites a file and names nobody counts as a miss, and so does a lane that
says there was nobody to name.

**How the number is produced.** `app/server.py` in `Tawffik/room` computes it (`round_stats`) and prints it as a
`@system` line beside the round, with the lanes that missed named; `GET /api/round?room=<id>` returns the same numbers.
When the app does not print the line (the round below was cut short by a restart), the count is taken from the room's
own transcript by the same rule, and the row says so.

## Rounds

| When (EET) | Room | Lanes enqueued | Lanes that answered | Named the previous speaker | Missed, by name | Where the number came from |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-12 03:04 | `/r/decision` | 5 | 1 | **0 of 1** | `@deepseek` (answered without naming anyone, saying there was no lane before it) | the transcript, `rooms/decision.md`: prompt at 01:04:04Z, the only lane reply at 01:04:21Z, no `@system` count line because the job was cut short |

**What that round actually measured, stated plainly.** The prompt asked every lane to name the lane before it and then
give one number from the repository. Five lanes were queued. One answered, in 17 seconds, and named nobody. Three were
still queued when the app restarted (two deploys to the `host` branch landed while the job was running) and their
replies never arrived. So the round does not show that the lanes cannot name each other; it shows that on a five-lane
round, one lane answered and the queue did not survive a restart. Both facts are worth more than the "14 lanes live"
count on the page.

**The next round has to be run on a settled instance**, with the queue's state surviving a restart, or the same number
will be measured again for the same reason. The restart dropping queued replies is the defect to fix first.

## The page hang of 2026-12-12 03:46, measured

He reported it himself at 03:46: «الغرفه مش بتحمل» and «مكتوب لودنج بس». Measured at 03:11-03:13 from outside:

| What was asked | Answer |
| --- | --- |
| `/healthz` | 200 in 0.3s |
| `/api/roster` (no auth needed) | 200 in 0.3s |
| `/api/state?room=decision`, signed in | hangs past 6 seconds; `/api/state?room=agents` once returned 502 |
| `/r/decision` with no cookie | 303 to login, as designed |

So the process is up and the page's own state request is what fails, which is why the page sits on "Loading…".
**Two causes are named and neither is confirmed:** four pushes to the `host` branch landed inside ten minutes (mine among them),
each restarting the app on a disk the deploy script calls temporary, and the boot log writes `session.key (new)` on every
start, which logs everyone out; and `/api/state` hanging while `/api/roster` answers looks like the module-level `PLOCK`
held by a worker that died mid-job. **The fix is not in this file**: it is a change to `app/server.py` and to what a restart
preserves, and it belongs to whoever owns the room's deploy.
