# The report gate passed over an empty queue

Written 2026-12-16 by the reports lane. For `_shared/`, beside `DUPECHECK-GATE-2026-12-08.md`.

This is the same defect as the six switched-off instruments of 2026-12-15, in the one place that decides whether a
report is allowed to exist: a check that reported a pass on a night it had nothing to judge.

## 1. What it printed

`scripts/ahead.py` is the report gate. It refuses a `ready` row that cannot state an attacker win with its
measurement, a control through the sanctioned path, a prior-art search, and the `_knowledge` row it is built on with
the dead submission it is not repeating. It is the best-tested instrument in the estate: 15 planted cases, 11 distinct
refusal classes, and `--prove` fails when a check is removed.

Run against `submissions/_QUEUE.md` as it stood at 00:50 on 2026-12-16 - 30 rows, none of them `ready` - it printed:

    ready to file: 0 -> 0 after the gate
    DUPE-GATE: every ready row carries a duplicate check beside its draft
    CLAIMS: 0 ready row(s), each carrying an attacker win with its measurement, a control through the sanctioned
    path, a prior-art search, and the knowledge row it is built on with the dead submission it is not repeating

and exited 0. The two sentences are universals over an empty set. Both are true. Neither was measured. A reader
summarising either line reports the report gate as green, and the run's exit code agrees with them.

## 2. Why it matters more here than elsewhere

Every other instrument in the estate produces a measurement a lane reads. This one produces the permission to file.
A green line from it is the sentence that turns a candidate into a submission under the owner's name, so a green
line that means "nothing was judged" is the most expensive false pass in the pipeline - and it is indistinguishable,
in a summary, from a real one.

The estate already has the rule this broke: a zero must say which zero. This was a zero that said "every".

## 3. The fix

Both lines now name their subject and their denominator:

    DUPE-GATE: NO SUBJECT - 0 ready rows among 30 queue rows, so no duplicate check was judged. This is not a pass
    CLAIMS: NO SUBJECT - 0 ready rows among 30 queue rows, so no claim was judged. This is not a pass

**The exit code stays 0, deliberately.** A queue with nothing to file is a legitimate state, and a gate that fails
on it would be turned off within a day - the failure this whole note is about is a gate nobody reads, not a gate
that is too permissive. What changed is the sentence, not the status: the sentence is what a summariser reads and
what a lane quotes in its report, and a sentence that names its denominator cannot be mistaken for a measurement.

Landed in `Tawffik/bounty-targets`, commit message "ahead: a gate with no ready row says NO SUBJECT, not a pass".

## 4. The proof, and how it was made to fail

`scripts/ahead.py --prove` grew a sixteenth case, "no ready row at all: the gate has no subject, and says so". The
case builds a tree whose only queue row is `gated` and asserts two things about the run: that the output contains
`NO SUBJECT`, and that it does not contain `every ready row carries a duplicate check`. The refusal set alone could
not express this - a vacuous pass raises no refusal at all - so the proof harness now accepts `expect` and `reject`
strings per case.

The case was run against the script with the two print fixes reverted, which is the only thing that makes it a
proof rather than a decoration:

    FAIL  no ready row at all: the gate has no subject, and says so: refused by nothing
    FAIL: the case requires the gate to print 'NO SUBJECT' and it printed no such line
    FAIL: the case requires the gate not to print 'every ready row carries a duplicate check' and it printed it
    16 case(s), 2 failure(s), 11 distinct refusal(s) produced

and against the fixed script:

    16 case(s), 0 failure(s), 11 distinct refusal(s) produced

## 5. What else to read the same way

Any summary line in the estate that is a universal over a set - "every X carries Y", "all N rows do Z", "each row
has ..." - is a claim about a denominator. Check the denominator before believing the sentence. The two lines above
were true for a week because nobody counted the set they ranged over.
