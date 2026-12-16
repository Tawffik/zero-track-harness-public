# Scope timeline: when a programme's scope changed, and when we first reported on it

Instrument for the two measures the record could not answer on 2026-12-06: the days from a
programme's scope change going live to our first valid report on it, and our duplicate rate.
Read by `scripts/scope_timeline.py`; gated in `.github/workflows/harness.yml`.

**`not recorded` is a result, not a blank.** A date nobody wrote down is written as `not recorded`
with the reason in `basis`. It is never estimated from a commit, a folder mtime, or the day we first
looked. A row that says `not recorded` is the queue of dates we are missing, which is the only thing
that makes the hole closable.

| column | what it holds | who owns it |
| --- | --- | --- |
| `slug` | the programme's folder name, or a stable name when it has no folder | this file |
| `record_name` | the name the filing record uses, matched as a prefix (`Zoho` covers `Zoho, Zoho CRM …`) | this file |
| `scope_effective` | the date the programme says its scope changed, from the programme's own page or notice | the programme |
| `scope_observed` | the date we read that statement | us |
| `source` | `path:line` behind both dates | this file |
| `basis` | why a missing date is missing, and what would fill it | this file |

The report side is **not** a column here. `first report` and `first valid report` are derived by
`scripts/scope_timeline.py` from `_shared/FILING-RECORD-*.md`, which already carries a date and a
verdict for every row. Typing them again here would make two copies of one date, and two copies
drift; the filing record is where a filing is written, so it stays the only place a filing date
lives. What this file adds is the one thing no other file holds: the moment a scope change went
live, and the moment we noticed it.

**A new scope change is a new row.** Append; do not overwrite. A programme that changes scope twice
gets two rows, and the measure is computed per row.

| slug | record_name | scope_effective | scope_observed | source | basis |
| --- | --- | --- | --- | --- | --- |
| `okx` | HackerOne / OKG | 2026-08-31 | 2026-12-06 | `programmes/okx/READINESS.md:5,15` | read from the programme's page: the OKX wallet SDK `github.com/okx/go-wallet-sdk` was added to scope on 2026-08-31 |
| `superdrug` | Intigriti | 2026-08-06 | 2026-12-05 | `programmes/superdrug/plan/02-target-map.md:6` | the target map says "no scope change recorded since 2026-08-06", so 2026-08-06 is the last recorded change, not a change we saw happen |
| `temu` | Temu | 2026-09-28 | 2026-12-06 | `programmes/temu/READINESS.md:5` | read from the programme's page: "scope updated 2026-09-28" |
| `tiktok` | TikTok | 2026-11-30 | 2026-12-06 | `programmes/tiktok/READINESS.md:5` | read from the programme's page: "scope 2026-11-30" |
| `wordpress-plugins` | Patchstack | not recorded | not recorded | - | `programmes/wordpress-plugins/scope.md` is the Wordfence route, read 2026-12-03 and partial; no Patchstack policy page is held, so the date its current scope went live is in no file here. To fill: read the Patchstack programme page and record its own "last updated" line |
| `brainstorm-force` | Brainstorm Force (direct) | not recorded | not recorded | - | direct vendor, ticket #1618020. No programme page and no scope file exist to date a scope change against |
| `zoho` | Zoho | not recorded | not recorded | - | filed through security@zohocorp.com and the Zoho bug bounty portal. No Zoho scope page is held in this repo. To fill: read the portal's programme page and record its own "last updated" line |
| `mcp-use` | mcp-use | not recorded | not recorded | - | `programmes/mcp-use/scope.md` is the GHSA advisory route, read 2026-12-03, and records no scope change date |
| `homebase` | Homebase | not recorded | not recorded | - | direct email to bugbounty@joinhomebase.com; no programme page and no folder |
| `redline-fire-watch` | REDLINE Fire Watch | not recorded | not recorded | - | direct email to info@redlinefirewatch.com; no programme page and no folder |
| `drivuno` | drivuno.com | not recorded | not recorded | - | direct email to hello@drivuno.com; no programme page and no folder |
| `vercel` | Vercel | not recorded | not recorded | - | `programmes/vercel/SCOPE.md` was read live on 2026-12-06 and records the scope as it stands, not the date it changed |
| `mattermost` | Bugcrowd / Mattermost | 2026-11-26 | 2026-11-30 | `programmes/mattermost/scope.md:5` | the programme page said "last updated 2026-11-26" and was read live on 2026-11-30; the scope has not been re-read since, so 2026-11-26 is the last recorded change, not a change we saw happen |

## What this table already says

Of the nine programmes we have sent a report to, three have a recorded scope change (`okx`,
`superdrug`, `mattermost`) and six have none. `temu` and `tiktok` carry a scope date and no filing, so they
cannot move the measure either. The report side exists for exactly one programme with a valid
report (`brainstorm-force`, 2026-12-03) and that programme has no scope date, so the two sides do
not meet anywhere yet. That is why measure 1 prints `undefined` on the day this instrument landed;
the table is what turns the next scope change and the next filing into a number.

