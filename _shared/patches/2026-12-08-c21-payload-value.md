# Patch: C21's payload value is one digit off its source, 2026-12-08

Found by the same check that found C35: take the payload a `Shape` cell states and grep the capture it cites for it. C21's cell
says `{"points": 999999}`. The lab capture X23 prints the request body as
`{"full_name":"","email":"[email protected]","address":"test","phone":"test","points":99999}` and repeats the value in the prose:
"Points balance was overwritten to 99999." Six nines in our cell, five in the source.

**Severity: low, and the grade does not move.** The field is bound to the entity either way, so a lane that copies our number
still overwrites the balance and still gets the flag. The harm is to the record, not to the run: a reader who quotes our cell
into a report or a programme writeup states a value the source never printed, and this is the second row tonight whose stated
payload was not in its source, which is the reason to fix it rather than shrug.

The anchor added is the sentence that proves the write, chosen because it carries no double quotes and so needs no escaping
inside the anchor's own quotes. The existing anchor on the binding claim stays where it is.

Checked against the capture for X23: the replacement body string and the new anchor fragment are both byte-verbatim in
`captures/x23-cafe-club-loyalty.md`.

Read at HEAD on 2026-12-08, 23:35 EET. Not applied by the lane that wrote it.

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    with `{"points": 999999}` beside the intended name and phone fields; the balance is written.
replace:   with the body the lab prints, `{"full_name":"","email":"[email protected]","address":"test","phone":"test","points":99999}`, beside the fields the app expects; every field is bound, so the balance is written and the success message carries the flag inline [A: X23 "Points balance was overwritten to 99999" captures/x23-cafe-club-loyalty.md].
why:       the balance in the cell is six digits; the source prints five, in the request body and again in the prose that
           records the overwrite.
```
