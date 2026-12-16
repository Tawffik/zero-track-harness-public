# What the fetch link sent out of scope, 6-7 December 2026

Written 2026-12-15 from files in this tree. No request was sent to any host to produce this: everything below is
arithmetic over `_shared/FETCH-LOG.md`, the pre-fix `scripts/zt_fetch.py`, and the scope pages as they stood.

## The answer

**Seven hosts across three programmes** received requests that their own scope record forbids.

| programme | host | runs | requests | first | last |
|---|---|---:|---:|---|---|
| aiven | `aivencloud.com` | 8 | 16 | 2026-12-06T13:27:11Z | 2026-12-07T15:18:49Z |
| aiven | `aquarium.aiven.io` | 8 | 16 | 2026-12-06T13:27:11Z | 2026-12-07T15:18:49Z |
| aiven | `uptime.aiven.io` | 8 | 16 | 2026-12-06T13:27:11Z | 2026-12-07T15:18:49Z |
| aiven | `video.aiven.io` | 8 | 16 | 2026-12-06T13:27:11Z | 2026-12-07T15:18:49Z |
| cloudinary | `support.cloudinary.com` | 3 | 6 | 2026-12-07T00:58:25Z | 2026-12-07T15:18:49Z |
| cloudinary | `wiki.cloudinary.com` | 3 | 6 | 2026-12-07T00:58:25Z | 2026-12-07T15:18:49Z |
| mattermost | `mattermost.com` | 8 | 16 | 2026-12-06T13:27:11Z | 2026-12-07T15:18:49Z |

92 requests, all `GET`, unauthenticated, two per host per run (`/robots.txt` and `/sitemap.xml`), user agent
`bounty-recon/1.0 (researcher 0xtefasoliman; scope-read, passive CT and robots only)`. No account, no authentication,
no application request, nothing derived.

The scope lines that put them out of scope:

- aiven - `programmes/aiven/SCOPE.md:15-17` (as it stood): out of scope are `video.aiven.io`, `uptime.aiven.io`,
  `aquarium.aiven.io` and "any `aivencloud.com` service we did not create"; and `:23`, "Any domain/property of Aiven not
  listed in the targets section is out of scope."
- cloudinary - `programmes/cloudinary/scope.md:33-34` (Out of scope table: `support.cloudinary.com`, `wiki.cloudinary.com`)
  and `:38-39`, "Any domain/property of Cloudinary not listed in the targets section is out of scope."
- mattermost - `programmes/mattermost/scope.md:19`, "`mattermost.com` and its subdomains".

## How it was established

The log records counts, not names. So the names were rebuilt, not read off:

1. `scripts/zt_fetch.py` at `82e99a87^` - the commit before the fix - is 271 lines and contains `scope_hosts()`, which
   reads the programme's own `scope.md`/`SCOPE.md` and takes every token matching `\b((?:[a-z0-9-]+\.)+[a-z]{2,})\b`
   that passes `HOST_RE` and does not end in `.md`/`.py`/`.json`. `main()` probes `sorted(hosts)`, two requests each,
   until the budget (`--max-endpoint-hosts` x 2) runs out.
2. That function was copied verbatim and run offline over each page as it stood: aiven's `SCOPE.md` at `24009bd1`
   (4,529 bytes - the later 7,312-byte version names two hosts more and does not match the log), the others at
   `82e99a87^`.
3. The reconstruction reproduces the recorded request count on **8 of 8** programmes: aiven 14 hosts/28 requests,
   gitlab 3/6, superdrug 30 capped at 25/50, mattermost 4/8, shopify 5/10, vercel 11/22, cloudinary 8/16, vinted 17/34.
   It also reproduces the alphabetical 25-host cap on superdrug and the two non-host strings the regex admitted
   (`published-scope-2026-12-06.tsv`, `dist-tags.latest`).

The rule was not fitted to the counts. Matching them is what makes the host names usable.

## The window, and the two runs that cannot be named

The schedule was declared on 2026-12-06 (`_shared/BUILD.md:20`) and commented out on 2026-12-09
(`.github/workflows/fetch.yml`; commits `6641f1d6` and `82e99a87`, `ASKED-VS-DONE-2026-12-09.md` row 97). It never
produced a run: no fetch row sits at the 04:10Z the cron names, and `gates.yml:3-9` records that this repository could
not get a runner. The exposure above comes from hand and harness runs, not from the schedule.

The two runs at 2026-12-06T00:58:27Z and 01:00:52Z probed only two hosts each, because the pages were still being
written that day. What they touched can be bounded but not named:

- `mattermost.com` was **not** among them. Its `sitemap.xml` returns a loc under its own host, and `sitemap.txt` gained
  that loc at 13:27:11Z, not before. The 00:58 and 01:02 rows both record 0 sitemap locs parsed.
- For aiven, `endpoints.txt` held four routes after both early runs and twelve after 13:27:11Z. At most one of the four
  out-of-scope aiven hosts could have been in that pair, and if one was, its total rises by four requests. Which two
  they were cannot be named: before 2026-12-09 the log counted routes parsed, not routes added, so the four early routes
  cannot be attributed to a host from the log alone.
- Cloudinary had no run before 2026-12-07T00:58:25Z, so its window is exact.

Any disclosure should therefore say "between 00:58 and 15:18" and, for aiven, "at least sixteen" - not a false precision.

## What is not exposure, and why

- **vinted** - `programmes/vinted/scope.md:54` (as it stood): "The one wildcard the programme does list is
  `*.integrations.vintedgo.com`, so subdomains of that name are **in scope**." The two integrations hosts probed are in
  scope. The current `scope.json` lists that wildcard as out-of-scope; that is a misparse of the same sentence.
- **shopify** - its out-of-scope section then (`scope.md:31-34`) was the Core Ineligible Findings list, no hosts.
  `supplier-portal.shopifycloud.com` became out-of-scope only on the later re-read, after these runs.
- **vercel** - out-of-scope section is class exclusions, no hosts. `vercel.com`, `v0.app`, `v0.dev` and `vercel.app`
  are in its asset table. The current `scope.json` excludes them; that is a misparse too, and it is why the fetcher now
  refuses to probe vercel at all.
- **gitlab** - out-of-scope is classes only (`scope.md:14-22`).
- **superdrug** - `SCOPE.md:11`: "programme's out-of-scope list is empty".

Separately, and not a scope violation but the same conduct: requests also went to hosts no programme authorised -
`bugcrowd.com`, `bugcrowdninja.com`, `hackerone.com`, `wearehackerone.com`, `gmail.com`, `github.com`,
`app.intigriti.com`, `fly.io`, `nextjs.org`. Nine third-party hosts, walked because the page named them.

## The docstring's 26

`scripts/zt_fetch.py` says "26 hosts a published scope row forbids received requests". That figure is not reproducible
from any record and is wrong by a factor of nearly four. The nearest arithmetic that yields 26 is the sum of the whole
probe sets of the three affected programmes (14 + 8 + 4) - hosts probed, not hosts forbidden. A docstring gets quoted;
this one should be corrected to seven, with a pointer to this file.

## Gate spec: `fetch-schedule`

The weakness that will bite again is that nothing in the tree fails if the cron is uncommented. The fix is a comment
and a person's memory. This is what a gate on it should check - `scripts/fetch-schedule-gate.py`, run by `gate-loop.py`
as `fetch-schedule`, reading no network and three inputs: `.github/workflows/*.yml`, `_shared/harness-links.json`, and
`_shared/FETCH-LOG.md`.

1. **A live schedule on a link that leaves the estate.** Parse each workflow's `on:` block with a YAML parser, not a
   substring search - the current `fetch.yml` has its cron commented out and a grep would call it live. If a workflow
   with a live `schedule:`/`cron:` invokes a link whose `third_party` is true, and does not pass an explicit `--scope`,
   that is red. A schedule is the one caller that cannot name a scope, because nobody is there to name it.
2. **A live schedule in a repository that cannot get a runner.** This repository has no runner (`gates.yml:3-9`), and
   `gates.yml` carried a schedule that sat at zero runs until it was removed on 2026-12-07. A live cron in a repository
   whose recorded runner state is "none" is red whatever it runs: a schedule that cannot fire is a claim in the
   repository that the work happens by itself, which is the same sentence as a green gate that never ran.
3. **A live schedule that produces no evidence.** For any live cron, the link's own artifact must carry a row inside the
   cron's interval plus a grace period - for a daily job, a row per day within the day after. Zero rows over three
   intervals is red. This is the one that catches what actually bit: a schedule declared on 6 December that produced no
   run at 04:10 on any day, while manual runs kept the file looking fresh.
4. **A verdict that covers a run which never named its scope.** Already live as `harness-scope-gate.py`: a state file
   carrying a `fetch` verdict whose `named_links` is false is red.

All four are checkable from files the estate already writes, and none of them needs a person to remember anything. The
current control - a commented-out cron and a paragraph in a workflow header - fails all four silently the moment
somebody uncomments six lines.

## Status

Nothing has been sent to any programme, triager or inbox. The disclosure decision is with the owner.
