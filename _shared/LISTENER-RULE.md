# LISTENER RULE - an out-of-band listener proves nothing until it is proven to hear

Added 2026-12-11 by the infra lane, from SW-M-IF-07 (`programmes/swisscom/attempts/2026-12-11-sw-m-if-07.md`).
For any row whose verdict is "the target did not contact a host we chose".

## The ordering, which is the whole rule

1. **Create the listener.**
2. **Prove it hears, before the arm is run.** Send one request to it yourself and read it back in the listener's own
   inbound list. Record that request in the evidence file as its own line.
3. **Run the arm.**
4. **Read the inbound list again.** It must contain the request from step 2 and nothing else.
5. **Say which of those two counts you are reporting.** "Zero inbound" on its own is not a measurement; "one inbound,
   and it is the one I sent" is.

## Why the ordering and not just the result

A listener that was never tested has two explanations for an empty inbound list: the target did not call, or the
listener does not log. Only step 2 separates them. The same failure mode produced four arms tonight that looked like
they ran and measured nothing, and a void arm recorded as a negative is worse than no arm, because the next lane
trusts it and stops looking.

## What this rule does to the existing rows

- **SW-M-IF-04** closed on a **timing baseline** - 0.23 s for every URL shape against 0.62-0.70 s for a real entry.
  That is an inference from a clock, and it is a good one, but it is not a direct observation of absence.
- **SW-M-IF-07** closed on a listener that was tested in both directions. Same conclusion, stronger evidence. Where
  a row can be re-taken with a listener for the same request count, the listener is the evidence to keep.

## What a listener row must carry

The listener's own identifier, the request that proved it hears, the time both reads were taken, and the reverser -
"any inbound request I did not send" - written before the arm, not after.

## Where a listener cannot be placed, the row closes blocked

Not negative. If the mechanism gives the caller no input that could reach a host we control, the row is blocked on
the control, and that is a different statement from "the target did not call us". SW-M-IF-03's existence-oracle half
is the worked example of the same discipline on a row that is not about listeners at all.
