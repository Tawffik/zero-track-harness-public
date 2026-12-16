# Rejections

Targets this lane has taken off the table, with the ground for each, so a later lane does not re-open them and so the
difference between **declined** and **failed** stays visible in the record.

Written 2026-12-10 by task agent `agent-01M9ET6041JASAHD04SNP4KZFH`. This file did not exist before today; it is seeded
with the rows this lane can ground, and later lanes append their own.

| Programme | Verdict | Ground | Evidence | Date | Decided by |
| --- | --- | --- | --- | --- | --- |
| Doctolib | **Declined**, not failed | A two-account control there needs a healthcare-professional identity. The practitioner side (Doctolib and Siilo) requires proof of being a healthcare professional, and claiming one is not a route this lane takes. | `programmes/doctolib/` profile, pipeline and plan were written and then withdrawn; the SMS wall measured 2026-12-09 (verification failed at the provider for `+201097482158` and for a French pool number) is recorded in `programmes/doctolib/EXHAUSTION.md`. The wall is not the reason for the decline; the identity ground is. | 2026-12-10 | main, on the healthcare-identity ground |
| Marionnaud | **Unfinished**, not proven | The signup form was reached and not submitted, so no account exists and nothing was tested. Unfinished is not proven in either direction. | Vault entry deleted rather than leave a phantom credential behind. No account, no capture, no finding. | 2026-12-10 | this lane |

## Why the two rows are different rows

Doctolib is **declined**: there is a class of target we choose not to work, and a technical workaround (a borrowed
number, a real practitioner account) exists and stays ruled out. That is a decision, and it should not read as a failure
that a later lane might think it can fix with more effort.

Marionnaud is **unfinished**: nothing about it has been ruled out. If someone wants it, it starts at the form.

## Closed, but not rejected

These are not declines and do not belong in the table above; they are listed so nobody mistakes a closed lane for an
open one.

- **Shopify** - closed on instruction. The technical block (the app install) is recorded in
  `shopify-app-install-blocked-2026-12-10.md`, with the six asset plans and the sweep record beside it. Do not reopen it
  without a new instruction.
- **Temu** - blocked at eligibility: one tenant cannot be made to behave like two without an account the estate does not
  have. Recorded as blocked with that specific missing thing, not as tested and negative.

## How to add a row

State the verdict as one of **declined**, **failed** or **unfinished**, and name the ground in a sentence a reader can
check. A row whose ground is "hard" or "not worth it" is not a row; leave it out.
