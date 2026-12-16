# STATE.md - <programme>

`tier: active | held | recon-only | closed` - this line first; the registry reads it.

`active` = work running. `held` = a candidate exists and waits on a decision. `recon-only` = sheets, no work
running. `closed` = finished or stopped, kept for the record.

## IN FLIGHT

What is running right now: the lane, what it is trying to settle, and the exact next step if it is interrupted.
Nothing here is a hope. An entry closes in the same commit as its evidence.

| Lane | Agent | Goal | Next step if interrupted |
| --- | --- | --- | --- |

## 1. What we hold

Scope, assets, recon, evidence, findings, notes: what exists and what is missing.

## 2. Findings index

One row per candidate: name, state (candidate, gate passed, filed, dead, informational), and the folder.

## 3. Live accounts

What access exists, whose it is, and where it is recorded. Never the credentials themselves.

## 4. Open questions

The decisions waiting on someone, and who they are waiting on.

## 5. Family index - where the detail lives

Which file holds which part of the programme.

## 6. The work queue

Ordered, with the reason for the order.

## 7. Lane index

Who owns what here, and the working rule where two lanes overlap.
