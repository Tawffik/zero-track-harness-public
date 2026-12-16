# Scope schema

`programmes/<slug>/scope.md` is the human record. It is not the machine authority.

**The machine authority is `BugBountyCI/scope/authoritative_scope.yaml`** (222 lines, read by ScopeGuard and
`check_lanes.py`). It stays in that repo because the workflow reads its own checkout and uses no cross-repo token. This
repo cites it by path and commit and never keeps a second editable copy.

`scope.md` must carry:

1. **Header** - platform, programme name, programme URL, and `Scope read: YYYY-MM-DD` for the date the policy page was
   actually fetched. A date that was copied rather than read is marked `unverified`.
2. **In scope** - the assets as the programme names them, one per line, keeping the programme's own qualifiers
   (`*.example.com` does not cover `example.com`, and the reverse is not implied).
3. **Out of scope** - the exclusions, specific enough to be checked against a request.
4. **Non-host assets** - source repos, mobile apps, third-party apps. The scope checkers ignore these, so without a
   line here they get dropped silently.
5. **Rules that change what we may do** - scanner bans, rate limits, test-account requirements, disclosure terms,
   whether a local install is allowed.
6. **Payouts** - as published, with the date, marked `nominal` where the page shows ranges.
7. **Provenance** - the URL fetched and the date, so a stale scope is visible rather than assumed.

## Repository assets, in the machine record

A programme whose asset is code rather than a host cannot be written as `in_scope_hosts` without inventing a host it
never named. The record carries it in `repo_assets` instead, one object per repository branch:

| Field | What it is | Why the rule needs it |
| --- | --- | --- |
| `kind` | `source_repository` | tells a reader the asset is code |
| `owner`, `repo` | the repository as GitHub names it | the pair the prose page has to name |
| `ref` | the branch the programme scopes, as the programme writes it (`master`) | a report is reproduced against a branch, not a repository |
| `resolved_commit` | the 40-character commit `ref` pointed at on `resolved_on` | the programme asks for the exact commit, so the record pins one |
| `resolved_on` | `YYYY-MM-DD` | a branch moves; the date says when this one did |
| `licence`, `language` | as the repository states them | says what may be read and what a lane needs to build |
| `url`, `covers`, `band` | where it lives, what it covers in the programme's words, the published band | the same three things a host asset row carries |

**The coverage rule is the hosts' rule.** Every repository in `repo_assets` has to be named in the programme's prose
page, `owner/repo` and the `ref` both, and every field above has to be filled. `scripts/scope-record-consistency.py`
fails a record that is missing a field or whose prose page never names the repository, and its `--prove` runs planted
cases for both. A record whose only assets are repositories sets `host_coverage` to say so in words and leaves
`in_scope_hosts` empty: an empty host list is the honest value, and a host invented to fill it is a scope the programme
never published.

**A record can say it is a candidate.** `"state": "candidate"` means the scope page was read so the shape could be
proven, and no lane is open on it. `radar/radar_board.py` prints those records in their own section and never ranks them,
because a ranked row is read as work a lane may open.

Caveat carried from the authoritative file: its entries were generated from legacy scope files and labelled
`legacy_label_copied_unverified`. The programme's own page is the only thing that authorizes work on it.
