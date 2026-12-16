# Techniques: the programme's own rules, as a machine record

One rule for every programme: what a programme's page allows is read from the page, written into
that programme's `scope.json`, and enforced by the stage before a request leaves. The page is the
authority. This file is the schema and the vocabulary; the code that enforces it is
`scripts/technique_gate.py`, and `scripts/techniques_audit.py` names every programme that does not
carry the record yet.

## Where it lives

`programmes/<slug>/scope.json` gains one key, `techniques`, beside `in_scope_hosts`:

```json
"techniques": {
  "schema": 1,
  "source": {"url": "https://bugcrowd.com/engagements/cloudinary",
             "read_on": "2026-12-12",
             "how": "rendered page in a browser, anonymous",
             "page_last_updated": "2025-01-27"},
  "allowed":    [ {"id": "T-ALLOW-01", "technique": "single_request", "max_requests_per_cell": 1, "note": "..."} ],
  "prohibited": [ {"id": "T-PROH-01", "technique": "automated_scanner",
                   "quote": "Use of automated scanners", "applies_to": ["mutation", "sweep"]} ],
  "stage_rules": { "mutation": {"allowed": false, "rule": "T-PROH-02", "reason": "..."} },
  "rate": {"id": "RATE-NONE-PUBLISHED", "max_requests_per_second": null, "note": "..."},
  "state_change": {"allowed": false, "id": "STATE-REFUSED", "quote": "..."},
  "account": {"required": true, "quote": "..."},
  "in_scope_classes": ["..."],
  "out_of_scope_classes": ["..."]
}
```

## The fields

| field | type | what it decides |
| --- | --- | --- |
| `schema` | int | must be `1`; a stage refuses a block it does not understand rather than guessing |
| `source` | object | the URL read, the date, how it was read, the page's own "last updated". A block whose `read_on` is missing or older than the page's last update is stale and must be re-read |
| `allowed` | array | techniques the page names as permitted, each with an id, an optional `max_requests_per_cell` cap, and a note |
| `prohibited` | array | techniques the page names as prohibited, each with an id, the page's own `quote`, and `applies_to` stages when the ban is narrower than "everywhere" |
| `stage_rules` | object | a whole stage refused by name, with the rule id and the reason a reader can act on |
| `rate` | object | the published ceiling as requests per second, or `null` with the note that the page publishes none. `null` means the interval in `_shared/PACING.json` applies (2.0 s today), and the record names the file it read |
| `state_change` | object | whether anything may change state; default and usual value is `false` |
| `account` | object | whether the programme requires a specific account identity, quoted |
| `in_scope_classes`, `out_of_scope_classes` | arrays | the vulnerability classes the page names, so a filing can be refused before it is written |

## The vocabulary

Stage code asks in these words, so a page line maps onto one of them:

`single_request`, `control_test_pair`, `passive_recon`, `header_read`,
`automated_scanner`, `payload_fuzz`, `webshell_upload`, `persistent_connection`,
`data_beyond_proof`, `feedback_widget`, `third_party_service`, `support_system`, `dos_spam`,
`foreign_data`, `ssrf_external`.

A technique that is not in this list is refused (`DEFAULT-DENY`). Adding a word is a code change
and a schema note, not a free-form string in a record.

## What the gate does with it

```python
import technique_gate as gate
scope = gate.load("programmes/cloudinary/scope.json")

gate.stage_allowed(scope, "mutation")                 # refused: T-PROH-02
gate.decide(scope, "sweep", "single_request")         # allowed: T-ALLOW-01
gate.decide(scope, "probe", "control_test_pair", 2)   # allowed: T-ALLOW-02, cap 4 per cell
gate.decide(scope, "sweep", "payload_fuzz")           # refused: T-PROH-02
gate.pacing(scope)                                    # 2.0 s, source "PACING.json default" (the file, not a constant)
gate.state_change_allowed(scope)                      # refused: STATE-REFUSED
```

A stage wrapper calls it before the first request and once per request, and writes the returned
`rule_id` into the request log. A refusal is a logged result with a rule id, not a silent skip.

## Fail closed

A programme with no `techniques` block is not "unrestricted". It allows exactly one paced request
per row and refuses everything else with `NO-BLOCK-REFUSE-01`, which says the page was never read
for techniques. That is why `scripts/techniques_audit.py` exits 6 and names those programmes: the
gap is visible, and the run that touches one is small and honest rather than wide and unauthorised.

## How a page line becomes a rule

1. Read the programme page live, rendered, anonymous unless the page requires otherwise, and date it.
2. Copy the sentence, not a summary, into `quote`. A rule without the page's words is a guess.
3. Give it an id (`T-PROH-nn`, `T-ALLOW-nn`), name the technique from the vocabulary, and list the
   stages it binds.
4. If the page names a rate ceiling, put the number in `rate.max_requests_per_second`; if it names
   none, leave it `null` and say so in the note.
5. Re-read on a schedule, not on trust: a block whose `read_on` predates the page's last update is
   stale, and a stale block is re-read before the next run.
