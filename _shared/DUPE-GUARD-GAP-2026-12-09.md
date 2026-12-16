# Why the duplicate guard did not stop a closed Mattermost finding coming back

**The question, in main's words:** a finding he says was already closed as duplicate came back as if it were new,
and the closed-vuln register plus the dupecheck step that is supposed to run before any report goes out did not
stop it. Did the dupecheck run and miss it, did it never run, or was the earlier closure never written down?

**The answer, from the files: the closure was written down, and the step that should have read it never looks
there. Two separate breaks, either of which is enough on its own.**

## 1. The register exists and holds the closure

`submissions/OUTCOMES.md` is the closed-vuln register: 26 rows, one per submission a platform answered, with the
state in the platform's words and the reason quoted. Its own introduction says why it exists - "a finished report
was built on a duplicate check whose disclosed-reports column was never read". For Mattermost it carries:

- `O-16`, 05 Dec 2026, "Team member can post into a private channel they cannot read, as the webhook's owner" -
  Not applicable, $0.
- `O-17`, 07 Dec 2026 06:32:48 GMT+0, the Playbooks status-updates read of a private channel (MM-3) - Not
  applicable **and marked a duplicate** of "IDOR in Playbooks Plugin allows unauthorized access to Private
  Channel status updates via getStatusUpdates API".

`submissions/outcomes/bugcrowd-mattermost.md` carries the same two, with the duplicate marking's timestamps.

So the earlier closure was written down. It was not lost.

## 2. `scripts/zt_dupe.py` never reads that register, and never looks at a `reports/` pack

Two facts from the script itself:

- **It reads `submissions/_SUBMITTED.md`, not `submissions/OUTCOMES.md`.** Its history is the filing register -
  what was sent - and the closure register is a different file it does not open. A submission that has been
  answered and closed is invisible to it unless a `_SUBMITTED.md` row happens to say so.
- **Its candidate set is `programmes/<slug>/findings/<name>/` only** (`glob("programmes/*/findings/*/CANDIDATE.md")`
  and `listdir(programmes/<slug>/findings)`). MM-5 sits at
  `programmes/mattermost/reports/finding-5-patch-bypasses-admin-only-edit/`, so no automated duplicate step
  covered it at all. Its `DUPECHECK.md` is hand-written prose that names vendor commits (CF-9 `745f28b7`, CF-4
  `a9703b62`), the CVEs around them and the estate's own F1-F4 - and never names `O-16` or `O-17`, the programme's
  own closures.

That is the exact shape of a check that is green because it was never seeded: the step ran, on a set that did not
include the thing, against a register that did not hold the closure.

## 3. The measured gap, so the fix is not an opinion

Every candidate folder whose `DUPECHECK.md` never names its own programme's closure row - 14 of them, measured
2026-12-09 18:10 by scanning `programmes/*/findings/*/DUPECHECK.md` against `submissions/OUTCOMES.md`:

- `wordpress-plugins`: `spectra-blocks-search-posts-by-block`, `wc-vendors-vendor-role-order-write`,
  `unlimited-elements-stored-xss` (none names `O-14`)
- `superdrug`: `healthera-session-outlives-signout`, `S04-loyalty-search`, `F9-configuration-disclosure`
  (none names `O-15`)
- `mattermost`: `MM-1-webhook-url-from-public-playbook`, `reports/finding-3-status-updates-private-run` and the
  rest of the mattermost set (none names `O-16` or `O-17`)

Note that `finding-3-status-updates-private-run` - the package that *was* closed as the duplicate - does not name
`O-17` either. The record exists in one file and the check reads another.

## 4. The rule this needs, and why it is not landed yet

The step has to refuse rather than pass when it has no record of a finding:

1. `zt_dupe.py` reads `submissions/OUTCOMES.md` as a second history: every closure row for the candidate's
   programme, with its verdict.
2. A candidate whose programme has a closure row must name that row id in its own `DUPECHECK.md` and say whether
   it bears on the candidate. If it does not, the verdict is `UNKNOWN-CLOSED` with that reason, not `CLEAR`.
3. A pack under `reports/` that carries a `DUPECHECK.md` is in the candidate set for this purpose, because that is
   where MM-5 lived while nothing was checking it.

Landing it as it stands tonight would flip those 14 to `UNKNOWN-CLOSED` and red the push, because the missing
half - one grounded line per `DUPECHECK.md` naming the closure row - has not been written. The order that does not
break the estate: write the 14 lines first, then land the rule, then the number it prints is the evidence that the
step now reads the record.
