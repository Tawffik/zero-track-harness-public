# Commit provenance, 2026-12-09

Five commits landed on `origin/main` between 08:12 and 09:29 today that this estate's records describe as coming from
the owner's side rather than from a lane. This file records what each one is, so that a later reader does not have to
infer authorship from a name on a commit.

The author field is not evidence. All five carry the account's GitHub noreply identity, and a commit dated today
carrying either author line is not evidence that he wrote it: he was not at a keyboard, and the pushes came through
this estate's own push route. What the commit says is what the diff says; who it says wrote it proves nothing.

| commit | file | what it is |
| --- | --- | --- |
| `d4e9bf552` | `submissions/LEDGER.md` | every submission on every platform, 26 rows, added as a new file (351 lines) |
| `d59f97c19` | `submissions/BURNED.md` | the burned list and the gate the real answers produce, added as a new file (153 lines) |
| `31ff64966` | `scripts/ahead.py` | a derived verdict that reads its rows, a named id collision, and `OUTCOMES` in the denominator (169 added, 8 removed) |
| `eedb4938d` | `scripts/scope_timeline.py` | follows `derived_verdicts` returning `(verdict, asset)` (4 added, 2 removed) |
| `b4db9db3e` | `scripts/scope_timeline.py` | companion 4/13 = 0.3077 to 4/14 = 0.2857, `not_applicable` joins the answered set (4 added, 1 removed) |

**The rule this file exists for.** One push route. A task agent hands its change over as a patch and does not commit to
`origin/main` itself, so that every commit on the branch has one place it came from and one gate line that judged it.
