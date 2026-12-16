# NOT-WORKABLE.md - the fourteen programmes scope-gate names, and what each one needs

**What this file is.** `scripts/scope-gate.py` judges a programme when it holds a scope object and a ledger.
Fourteen of the fifty-one do not, and until 2026-12-12 the gate printed their names in a closing line and
exited 6, so a reader got a list and a red code and no way to tell a target nobody has read yet from one
that has been read and written off. Each row below says what is missing, why (with the file it was read
from), what lifts it, who owns that step, and the date it was recorded. The gate reads this table: a
programme named by the gate and absent here is still a red, because the table is the record.

**Two dispositions, and no third.** Either the live page is read and the scope written, or the programme
is marked not workable with the reason. Six rows are the first, three are the second.

**Ten rows left this table on 2026-12-12** - airwallex, doit, phrendly, riot-games, studocu, classdojo,
eternal, soundcloud, reddit, lido-lend. Their gap was
never the scope read: each held a `scope.json` and no `STATE.md`, so the ledger generator did not treat the
folder as a programme and nothing judged it. `scripts/programme-state.py` writes a `STATE.md` from the scope
object, and each of the six now holds one, a compiled `LEDGER.json` and a `scope-gate` verdict of its own.
classdojo, eternal and soundcloud were the last three: each gained a `scope.json` from the scope lane while this
table was being written, and their gap was then the same missing record, not a missing read. eternal is judged and
red on six hosts under `*.zdev.net` that its scope object does not name - a scope question for the scope lane, not
a missing record, and it is left red rather than marked out of scope by us.

**Owner.** No lane in `_shared/LANE-REGISTRY.md` is live for scope reads: the nearest row is Programme
watch lane (AT-16, not live), which watches a programme for scope changes rather than reading a new one.
The rows say `scope lane` and `programme record` for the work, and routing them is main's.

| programme | what is missing | why | what lifts it | owner | recorded |
| --- | --- | --- | --- | --- | --- |
| candidates | nothing to judge: it is a candidate list, not a programme | `2026-12-11.md`: his 03:54 instruction to screen weak targets, with the six-criterion screen applied to each row; the folder names no target of its own and holds no scope page | a candidate that passes the screen becomes its own programme folder with its own scope read; this folder stays a list | scope lane, on a candidate being taken up | 2026-12-12 |
| github | no scope object | `TARGET.md`: `https://bounty.github.com/` and `https://hackerone.com/github?type=team` read live 2026-12-11, 03:05 to 03:14 EET | write `programmes/github/scope.json` from that read | scope lane | 2026-12-12 |
| plaid | not workable: the programme died on its own policy and the day's second target moved off it | `STATE.md`: named by main 2026-12-11 08:50:49, replaced 09:06 the same morning; `https://hackerone.com/plaid` answers 200 and nothing else was read, and no request, attempt or finding exists | a new decision to work Plaid, starting with a scope read | his decision | 2026-12-12 |
| temu-2fa | not a programme of its own: it is one surface of Temu, whose scope is read under `programmes/temu` | `PLAN.md`: built from `programmes/temu/recon/AUTH_SURFACE.md`; `programmes/temu/scope.json` read 2026-12-09 with five in-scope hosts | the plan runs against `programmes/temu`'s scope, so this folder needs no scope of its own; either fold it into `programmes/temu` or leave it as a surface folder and take it out of the programme glob | scope lane | 2026-12-12 |
