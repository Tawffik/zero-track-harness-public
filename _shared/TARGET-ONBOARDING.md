# TARGET-ONBOARDING.md - the four gates every new target passes before any work starts

**Written 2026-12-11 23:55 EET.** A target enters the estate through this file and nowhere else. Each gate produces a
file; a gate with no file is a gate not passed, and the target sits in the register (`_shared/OPEN-PROBLEMS.md`) with
the missing gate named. No recon, no sweep, no report before all four.

## G1 - Scope, in the generated shape

The record is `programmes/<target>/scope.json`, `schema: 1`. Its fields, taken from the two files on disk
(`programmes/okx/scope.json`, `programmes/zoho/scope.json`):

| field | what it must hold |
| --- | --- |
| `schema` | `1` |
| `programme`, `slug`, `platform` | the programme's own name, the folder slug, the platform or `none` |
| `read_on` | the date the programme page was read, `YYYY-MM-DD` |
| `authorisation_reference`, `authorisation_reference_kind` | the URL the scope was read from, and `published` or the kind that applies |
| `host_coverage` | `hosts` or the form the programme publishes |
| `in_scope_hosts` | every in-scope host, one per row |
| `out_of_scope_hosts` | every excluded host, one per row, and `[]` is a claim that there are none |
| `in_scope_text` | the permitting sentences, each quoted, with `Read: YYYY-MM-DD` as its own row |
| `assets` | one row per asset: `covers`, `tier`, `band` |
| `source_file`, `source_sha256` | the markdown the json was generated from, and its hash |

**Refuses entry when:** a quoted sentence has no read date; an in-scope host has no sentence that authorises it; or the
wildcard question is unanswered (`wildcard` or `named list`). The human-readable twin is `programmes/<target>/scope.md`,
and `programmes/<target>/TARGET.md` carries the S0 narrative; the json is what a lane reads.

## G2 - The duplicate floor, recorded

Before a candidate is worked, one `DUPECHECK.md` exists for that asset and that class, carrying the sources searched
(a to g) with the date of each search and the verdict. The okx record is the shape: one candidate of two has a
`DUPECHECK.md` and is dead on the duplicate floor; the other has none and is not worked.

**Refuses entry when:** the candidate has no `DUPECHECK.md` and the ledger records no search that was run.

## G3 - Two independent identities, recorded before S4

Each identity is a row in `_shared/ACCOUNTS.md`: the mailbox it lands on (K `kerollussoleman2@gmail.com` or T
`tawfiksoleman77@gmail.com`, plus-tagged), the role name, where the account lives, the browser config it is signed in
on, the date last proven, and the vault entry name. The credentials themselves stay in the vault.

**Refuses entry when:** the target has one identity or none. One identity is recorded as `one identity` and the target
may not file. The count per target is the number P-09 asks for.

## G4 - The stage it is actually at

`_knowledge/targets/<target>/PIPELINE.md`, first line `**Stage: S0 ... S6**`, with the per-stage table from
`_knowledge/METHOD.md` and, in each row, the number that proves the stage. Zoho has no such file at `10fb08d` (404);
that is P-14, and it is why the first Zoho hunt has not started.

**Refuses entry when:** the file is absent, the stage line names two stages, or a stage marked done has no number.

## What a passing target gets

1. A row in `_shared/OPEN-PROBLEMS.md` for anything still open, with the gate named.
2. A lane in the registry (`_knowledge/LANES.md` is generated from `_shared/AGENT-TASKS.md`; the lane binding is
   written there first).
3. The first session on its own text, in the round-two shape: the text in the prompt, one decision, the sentence quoted,
   the split recorded.
