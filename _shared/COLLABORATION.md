# The collaboration route - a blocked payout does not lose the work

**His ask.** 2026-12-06 02:45 (`01M94CZS9G6M8NZMKAPYZTHPQ8`): if a platform demands something he does not have, a friend or partner submits it as a collaboration rather than the programme being lost.

**The rule, enforced by `scripts/collab-route.py --check`.** A route names the blocker with the file it was read in. A route with a collaborator carries his word (the message id) and the platform's own rule on a third party submitting, quoted; an `unread` platform rule is not a route a lane may use. A route with no collaborator says why, so an empty field is a statement rather than a blank.

**Routes: 2 open, 0 ready to submit through a partner, 0 dropped.**

| programme | what the estate cannot provide | collaborator | platform rule | his word | state |
| --- | --- | --- | --- | --- | --- |
| `ssv` | KYC is required before a reward is paid: "The provision of KYC is required to receive a reward for this bug bounty program", with a government identit | none named | unread | none | open - no route exists yet: no collaborator is named and the platform's rule on delegated submission has not been read |
| `make-com` | Payment is by bank transfer only, to a checking account (no savings, no PayPal); Wise is recommended | none named | unread | none | open - no route exists yet: a partner with a checking account would receive the payout, and neither the partner nor his word exists in the record |

**What this file is not.** It does not register an account, name a partner on his behalf, or send anything. A route becomes usable when he names the person and says yes, and when the platform's own rule has been read; until then the row is a record of what is blocked and what would unblock it.

**Sources.** `_shared/COLLABORATION.json` (the routes), and the file each blocker quotes.
