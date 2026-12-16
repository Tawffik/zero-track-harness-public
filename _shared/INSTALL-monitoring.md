# INSTALL-MONITORING - what watches the estate, how it was proved, and how to rebuild it

**What this is.** The watching lane: seeing change in time to act, and measuring our own hit rate without lying about
it. One row per tool, each one installed and run against something real; the proof column is what it did, not what it
is supposed to do.

**What it is not.** A second copy of the recon toolbelt. `_shared/INSTALL-recon.md` and `_shared/INSTALL-data.md`
already installed nine of the tools this lane uses, at the same versions. Section 1 names them and what this lane adds
to them. Three tools are new here, and section 2 is where the estate gains something it did not have.

**Where it was proved.** 1 vCPU, Ubuntu 22.04.5, no sudo. It reports 1,993 MB of RAM, not the 1 GB
`_shared/CAPABILITIES.md` records, and `INSTALL-recon.md` measured the same 2 GB, so that figure in CAPABILITIES.md is
the stale one. Proved 2026-12-06, 03:05 to 03:47 EET.

---

## 0. What survives a restart, measured twice

This matters because "install it permanently" is the whole instruction, and the answer changed under me mid-session.

| Observation | What was there |
| --- | --- |
| **03:04, a new box.** The session's first look. | `/downloads` empty. `$HOME` held dotfiles and one migration directory from 01:04. No tool, no state, nothing to inherit. |
| **03:47, a restart from saved files.** The runtime paused the sandbox and started it again. | All twelve binaries still in `~/.local/bin`, `/tmp` intact (the downloads, the 610-name list, the bundle list), `/downloads` intact. Processes and shell state gone: anything that was running was not running any more. |

So there are two different kinds of "restart" and they behave differently. Files can survive one; a new box inherits
nothing. From inside a session I cannot tell which one I will get next, which is why the deliverable is a script rather
than a claim about the disk.

One more thing the restart exposed, and it is the part that would have bitten us in production: `~/.local/bin` is on the
**login** PATH and not on the **non-interactive** one. `bash -lc 'command -v subfinder'` finds it;
`bash -c 'command -v subfinder'` does not. Cron, a workflow step, and any script that shells out will not find a single
one of these tools unless it exports the PATH itself. Every line in section 6 assumes that, and `INSTALL-recon.md` says
the same thing about `$HOME/recon/bin` in its own words.

---

## 1. What this lane does not reinstall, because the other lanes already did

| Tool | Version | Installed by | What this lane adds |
| --- | --- | --- | --- |
| subfinder | 2.17.0 | `INSTALL-recon.md` | The schedule, the passive-only rule, and the proof that it beats a CT-only fetch: 610 names for `superdrug.com`. |
| dnsx | 1.3.1 | `INSTALL-recon.md` | The rule that resolution happens against public resolvers and never against the target, and the 610 to 74 filter that follows from it. |
| httpx | 1.13.0 | `INSTALL-recon.md` | The politeness envelope: 1 request per second, `intigriti` in the UA, stop on 403. And the finding that `www.superdrug.com` answers 403 to a scripted GET. |
| katana | 1.9.0 | `INSTALL-recon.md` | The decision to keep it on demand rather than on a schedule, because the CDN blocks the crawl anyway. |
| gau | 2.2.4 | `INSTALL-recon.md` | The 100-second cap per root and the fact that this is a sample of the archive, not the archive. |
| anew | 0.1.1 | `INSTALL-recon.md` | The append-only contract: sorted, deduplicated, so the git diff of a run is exactly what the run found. |
| duckdb | CLI v2.0.1, python 1.5.6 | `INSTALL-data.md` lists the CLI as already in the image; in this session it was **not on PATH** and I installed the CLI. The Python module was there at 1.5.6. | A version skew worth knowing: the module is 1.5.x and the CLI is 2.x. Files written by one are not guaranteed readable by the other, so a query written against the module can fail in CI. |
| sqlite-utils | 4.2.2 | `INSTALL-data.md` | The FTS5 index over our findings, and the query trap in section 8. |
| delta | 0.23.0 | `INSTALL-data.md` | Nothing. It renders a diff; it was kept because it makes the asset-list diff readable by a person. |

Reinstalling any of these would have been a duplicate, which is rule 7 and rule 00 read the same way. The rebuild script
in section 7 checks for each one first and only installs what is missing.

---

## 2. What this lane installs, and what each one proves

| Capability | Tool | Install | Version proved | Proof (what it did, on what) | Licence |
| --- | --- | --- | --- | --- | --- |
| Diff a programme's policy or scope page over time, and stay silent when nothing changed | **urlwatch** | `python3 -m pip install --user urlwatch==2.29` | 2.29 | Watched `bugbounty.fyi/programs/superdrug` and the live Intigriti page: first run wrote a baseline, second run printed nothing. Then, on a page I controlled, it printed a unified diff the moment one line appeared. | BSD-3-Clause (`COPYING`), free for our use |
| Pull the JavaScript bundle list out of archive history, with zero requests to the target | **subjs** | release tgz, sha256-pinned | 1.0.1 | Ran over 3,662 historical URLs: **76 JS bundles across 7 hosts** (app.pharmacy 35, onlinepharmacy 15, appt.healthclinics 13, pharmacy 9, plus 4 CDN). | MIT |
| Detect scope drift in structured programme JSON, with array positions | **jd** | release binary, sha256-pinned | 2.5.0 | Diffed two versions of the real Superdrug scope array: `+ "new-host.superdrug.com" @ [21]`, `- "www.superdrugmobile.com" @ [28]`. | MIT |
| Ask a server "has this changed?" and pay 0 bytes when it has not | **curl** conditional GET | already present | 7.81.0 | `If-Modified-Since` on the Superdrug mirror returned **304 with 0 bytes**. The server sends `Last-Modified` and no `ETag`, so the date is the validator, not the tag. | curl licence, already in the estate |
| Deliver an alert without a mail server or an account | **ntfy** over plain HTTP | no client needed, `curl` is the client | ntfy.sh, Apache-2.0 server | Published to a topic and read it back: publish 200, poll returned the same body. No account, no card, no app. | Apache-2.0, self-hostable |
| Know what every programme's scope says, one request a day, no platform polling | **arkadiyt/bounty-targets-data** (a source, not a binary) | `curl` the raw JSON | data as of 2026-12-06T01:05Z | Fetched `intigriti_data.json` (548 KB): carries Superdrug with **28 in-scope rows**, 9 of them Savers, plus `*.superdrug.com` and `*.savers.co.uk` wildcards. `hackerone_data.json` is 18.7 MB, so it is fetched only when a HackerOne programme is being watched. | MIT |

Versions of what the estate already had, for the record: `jq` 1.6, `git` 2.34.1, `sqlite3` 3.37.2, `python3` 3.10.12,
`sha256sum` 8.32.

---

## 3. Scored on the one scale, because a list of tools is not a decision

`_shared/RESEARCH-SKILL.md` section 2.2 scores a tool on four axes: **reach** (what it can reach that our current tools
cannot), **fit** (does it answer a question already open in a programme record), **cost** (setup hours plus the
maintenance it will need), **lead** (does it remove a known gap from `_shared/FAILURE-LOG.md`). Score is
`reach x fit / cost + lead`. **Judgement, not a measurement**, the same label the harness prints beside every ranking.

| Tool | Reach | Fit | Cost | Lead | Score | The evidence under each number |
| --- | --- | --- | --- | --- | --- | --- |
| urlwatch | 2 | 2 | 1 | 2 | **6.0** | Reach: nothing in the estate watches a page; the fetch link pulls assets, not policy text. Fit: `SCOPE.md` says in its own words that scope was never re-read from the live page, and section 4 shows the drift that sentence was hiding. Cost: one pip line, one YAML file. Lead: `FAILURE-LOG.md` carries "Scope pages aged without anyone noticing" caught by a warning only, which is not a guard. |
| jd | 1.5 | 2 | 1 | 2 | **5.0** | Reach: `git diff` already shows JSON as text, so the gain is positional and machine-readable, not new information. Fit and lead: same open question as above. |
| subjs | 2 | 1.5 | 1 | 1 | **4.0** | Reach: the bundle list did not exist. Fit: no open programme question names a bundle yet, so the 1.5 is a judgement that three Next.js estates make it likely. Lead: no FAILURE-LOG row names it. |
| The measurement instrument (section 8) | `unknown` | 2 | 2 | 2 | **unknown** | Reach cannot be filled: an instrument reaches nothing, it judges what the others found. Missing input: the first alert that becomes a filed report. Scored `unknown`, never zero, because a zero here would read as "the watching is worthless", which nobody has evidence for. |

The order is the answer to "which of these was worth the hour": urlwatch first, because it closes a warning that the
estate has already been bitten by. That is what got the most of this lane's time.

---

## 4. What we can now see that we could not see before

1. **A real asset inventory for a live target.** 610 hostnames for `superdrug.com`, 74 of them real, in nine seconds,
   passively. The repo holds **no `subdomains.txt` at any programme root**: the path `fetch.yml` writes and counts
   returns 404 for `superdrug`, `gitlab` and `aiven`, and `endpoints.txt` is the same. That is the fetch link being red,
   not a quiet week. Every claim we make about "the estate" for Superdrug has rested on a hand-built grid in `SCOPE.md`.

2. **The JavaScript surface, without touching the target.** 76 bundles across 7 hosts, from archive history alone. That
   is the difference between "the app is a Next.js estate" as a sentence and a file of bundle URLs we can hash and diff
   tomorrow. The 3,662 URLs behind it are a sample of the archive, not the archive: the run was capped at 100 seconds.

3. **Scope drift, measured, not asserted.** The programme's 28 published in-scope rows do not match our `SCOPE.md` grid:

   - the programme lists `media.superdrug.com` and `ecom-data.superdrug.com`; our grid has neither;
   - our grid names `ccs.superdrug.com`, `marketplace.superdrug.com` and `dev-marketplace.superdrug.com`; the published
     rows do not;
   - the programme carries `*.superdrug.com` and `*.savers.co.uk`, and nine Savers assets in the same programme.

   This is a reason to re-read the live page, not a new scope. The wildcard is a decision for him: if `*.superdrug.com`
   is in scope, the fetch link's rule ("never probe a host that only a certificate mentioned") is more conservative than
   the programme requires. I did not relax it.

4. **A page diff that costs nothing when nothing changed.** The mirror answers `If-Modified-Since` with 304 and zero
   bytes, so watching it every few hours costs a header exchange.

5. **A duplicate check that can run before a report is written.** 13 findings, indexed, searchable in milliseconds. It
   also exposed the trap in section 8, which is worth more than the index.

6. **A hit rate that is allowed to say "not measured".** The first honest reading of our detection quality is "no rows",
   which is the truth, and the only starting point that can move.

---

## 5. Where this should run: hosted beats local for every scheduled line

This box is one machine that a session owns, and a session ends. GitHub Actions has a fresh Ubuntu runner, Go, Python and
`curl` already installed, 2,000 free minutes a month on a private repo, and a cron that survives everything except being
switched off. For every repeating job in this lane the hosted workflow wins; the local install exists to prototype and to
run an ad-hoc check while a session is live.

What a hosted runner does not have is our history. That is why every line writes into the repo: the repo is the only disk
that survives both kinds of restart, and a commit is both the state store and the alert.

Three limits to respect in the workflow:

- Cron is best-effort; a 04:10 job can land at 04:40. Nothing here may assume a run happened on the hour.
- A job's commits can race `fetch` and `harness`. `fetch.yml` already rebases with retries; any new job does the same
  rather than force-pushing.
- Scheduled workflows in a quiet repo are disabled after 60 days of no activity. This repo commits daily, so it is not a
  live risk, but a monitor that stops has to show as a red run, not as silence.

---

## 6. Cadence and budget: how to watch without being banned

`programmes/superdrug/POLICY.md` quotes two hard rules for automated tooling: the `User-Agent` must carry `intigriti`,
and the ceiling is 5 requests per second. Our budget is stricter, and it comes from `_shared/PACING.json`.

| What is watched | How often | Requests per run | Per day | The guard that keeps it polite |
| --- | --- | --- | --- | --- |
| Policy and scope pages (2-4 URLs per programme) | every 6 hours | 1 per URL, conditional | 8-16 | `If-Modified-Since`; a 304 costs nothing; stop at the first 403 and report it once |
| Programme scope mirror (`bounty-targets-data`) | once a day | 1 per file | 1-2 | One request covers every programme at once |
| Certificate transparency (crt.sh, certspotter) | once a day per root | 1 per root | 6 | Already in `zt_fetch.py`, with certspotter as fallback |
| Passive subdomain sources (subfinder) | once a day per root | third-party only | 6 | Never touches the target; a failing source is dropped, not retried in a loop |
| Archive history (gau, subjs) | once a day per root | third-party only | 6 | 100 seconds per root, so one root per run |
| Live probe (httpx) | weekly, scope-named hosts only | 1 per host | <= 25 | 1 request/second, `intigriti` in the UA, `Retry-After` honoured, stop on 429 |
| Crawl (katana) | on demand only | bounded depth | - | 2 requests/second, depth 1, never on a wildcard |

Three rules that matter more than the cadence:

1. **A 429 or a 403 is a stop, not a retry.** `www.superdrug.com` already answers 403 to a scripted GET. That host is
   watched through the mirror and the archives, not by knocking. A monitor that keeps knocking turns a block into a ban,
   and a ban into a lost programme.
2. **Jitter every schedule.** Fixed-minute polling from one IP is the pattern bot protection is built to catch.
3. **Never poll what a person already reads.** Polling is for the things nobody looks at until they change.

---

## 7. The rebuild: one script, top to bottom

Run on a fresh Ubuntu 22.04 (or any runner with `curl`, `unzip`, `tar`, `python3`, and Go only for `anew`). It checks
for each tool first and installs only what is missing, so on a box that `INSTALL-recon.md` already built it adds three
tools and changes nothing else. Checksums are the ones I installed from; a mismatch is a hard stop, because a changed
artifact at a pinned version is either a rebuild upstream or an attack.

```bash
#!/usr/bin/env bash
# Rebuild the monitoring lane. Reuse-first, pinned, checksum-verified, no sudo.
set -euo pipefail
PREFIX="${HOME}/.local/bin"; mkdir -p "$PREFIX"
# A non-interactive shell does not see ~/.local/bin or $HOME/recon/bin. Say it, do not assume it.
export PATH="$PREFIX:$HOME/recon/bin:$PATH"

have() { command -v "$1" >/dev/null 2>&1; }

fetch() { # url out sha256 - skips the download when the file is already there and matches
  local url="$1" out="$2" sha="$3"
  if [ -f "$out" ] && echo "$sha  $out" | sha256sum -c - >/dev/null 2>&1; then
    echo "have  $(basename "$out")"; return 0
  fi
  curl -fsSL --retry 3 --retry-delay 2 -o "$out" "$url"
  echo "$sha  $out" | sha256sum -c - || { echo "CHECKSUM MISMATCH: $out"; exit 1; }
  echo "got   $(basename "$out")"
}

T=/tmp/zt-monitor; mkdir -p "$T"

# --- the three tools this lane owns -----------------------------------------
# subjs: bundle URLs out of a URL history (MIT)
if have subjs; then echo "have  subjs"; else
  fetch https://github.com/lc/subjs/releases/download/v1.0.1/subjs_1.0.1_linux_amd64.tar.gz \
        "$T/subjs.tgz" c9ed2887f976be699638c2856866a111c23645dc056feb4f58b94cc5b338cc99
  rm -rf "$T/x-subjs"; mkdir -p "$T/x-subjs"
  tar xzf "$T/subjs.tgz" -C "$T/x-subjs"; install -m0755 "$T/x-subjs/subjs" "$PREFIX/subjs"
fi

# jd: structured JSON diff with array positions (MIT)
if have jd; then echo "have  jd"; else
  fetch https://github.com/josephburnett/jd/releases/download/v2.5.0/jd-amd64-linux \
        "$T/jd" 785dbbb8af613269539de952f7444f66f7cfbeb886c037495c4f0b2c3680db27
  install -m0755 "$T/jd" "$PREFIX/jd"
fi

# urlwatch: page watching with conditional GET and a real diff (BSD-3-Clause)
python3 -m pip install --user --quiet --disable-pip-version-check urlwatch==2.29

# --- what the other lanes own: verify, never reinstall ----------------------
for b in subfinder dnsx httpx katana gau anew duckdb sqlite-utils delta; do
  have "$b" && echo "have  $b" || echo "MISSING $b - rebuild it from _shared/INSTALL-recon.md or INSTALL-data.md"
done

# --- prove the rebuild, do not trust it ------------------------------------
set +e   # a version probe that exits non-zero is not a failed install; the checks above decide that
echo; echo "== every tool this lane needs =="
for b in urlwatch subjs jd subfinder dnsx httpx katana gau anew duckdb sqlite-utils; do
  command -v "$b" >/dev/null || { echo "MISSING: $b"; exit 1; }
done
echo "all present"

echo; echo "== versions =="
urlwatch --version; jd --version
echo "subjs 1.0.1 (the binary has no version flag)"
subfinder -version 2>&1 | grep -i 'current version'
dnsx      -version 2>&1 | grep -i 'current version'
httpx     -version 2>&1 | grep -i 'current version'
katana    -version 2>&1 | grep -i 'current version'
gau --version; duckdb --version; sqlite-utils --version
printf 'b\na\n' | anew /tmp/zt-monitor/anew-proof.txt >/dev/null && echo "anew ok"
```

Measured on this box: **3.2 seconds warm** (everything present, all eleven verified, exit 0), **5.3 seconds with the
two owned binaries absent** (both downloaded and checksum-verified, exit 0), and the first full build of the whole set
earlier in the session took **8.4 seconds**, which is the same download path. The nine tools this lane does not own are
verified and named, not installed: on a machine that `INSTALL-recon.md` and `INSTALL-data.md` never built, the script
prints `MISSING` for each one rather than quietly installing a second copy.

If a version moves, the sha256 moves with it in the same commit, so a bump is a reviewable diff rather than a silent
upgrade.

---

## 8. Measuring our own hit rate without lying about it

`_shared/MEASURE.md` owns the number that matters: CONVERTED, reports filed plus accepted. That number needs a person
outside the estate to move it, which is why it is trustworthy. What it cannot tell us is whether the watching is worth
its minutes. That needs a ledger, and the ledger needs three tables.

```sql
CREATE TABLE runs  (source TEXT, started_at TEXT, status TEXT, http_304 INT, http_429 INT, items_new INT);
CREATE TABLE items (id TEXT PRIMARY KEY, source TEXT, first_seen TEXT, kind TEXT,
                    triaged TEXT);            -- dup | dead | live | NULL = nobody has looked yet
CREATE TABLE filed (item_id TEXT, report TEXT, filed_at TEXT, accepted INT);  -- accepted NULL = no answer yet
```

Three rules, each one there because the obvious version of the number is a lie:

1. **An empty ledger prints `not measured`, never `0%`.** Proved: on a fresh ledger the query returns `not measured`.
   A zero reads as "the watching found nothing worth filing", which is a claim nobody has evidence for.
2. **A small denominator is not a percentage.** The same query with two triaged items and one filed prints `100.0%`,
   which is absurd and would end up quoted in a report. So the instrument refuses: `1/1 - too few to rate` until the
   denominator reaches 10. The count is shown, the rate is withheld.
3. **Untriaged is its own column.** `triaged IS NULL` are things we saw and did not judge. Hiding them inside a rate is
   how a monitor looks productive while nobody reads its output. Proved on the sample rows: 3 seen, 2 triaged, 1
   untriaged.

The reading worth keeping is not a percentage: it is two counts per source, **alerts raised** and **alerts that became a
filed report**, with the untriaged count beside them. A source whose alerts never become a filing after 30 days is a
source to switch off, and that decision is only visible if the untriaged count is printed.

**The duplicate index, and the trap in it.** Built with `sqlite-utils` over the 13 real finding documents, from the repo
root:

```bash
python3 - <<'PY'
import json, os, hashlib
rows = []
for p in sorted(os.listdir('programmes/superdrug/02-findings')):
    body = open(os.path.join('programmes/superdrug/02-findings', p), encoding='utf-8').read()
    rows.append({"file": p, "finding_id": p.split('-')[0], "programme": "superdrug",
                 "title": body.splitlines()[0].lstrip('# ').strip(), "body": body,
                 "sha256": hashlib.sha256(body.encode()).hexdigest()})
open('/tmp/findings.jsonl','w').write('\n'.join(json.dumps(r) for r in rows))
PY
sqlite-utils insert findings.db findings /tmp/findings.jsonl --nl --pk file
sqlite-utils enable-fts findings.db findings title body
```

`search findings "otp"` returns F6 and F11, which is right. But the same index searched for
`"loyalty phone number enumeration"` returns **nothing**, because FTS5 joins terms with AND and no single finding carries
all four words. A duplicate check built on that query clears a report that is a duplicate, silently, and it looks like a
pass. Use `OR` and rank with bm25:

```sql
SELECT f.finding_id, round(bm25(findings_fts), 3) AS score
FROM findings_fts JOIN findings f ON f.rowid = findings_fts.rowid
WHERE findings_fts MATCH 'loyalty OR enumeration OR phone'
ORDER BY score LIMIT 10;
```

That returns F11, F3, F10, F5 in rank order. **The index is a shortlist, not a verdict**: `zt_dupe.py` still decides,
and a shortlist that comes back empty because of query syntax is the one failure mode that looks exactly like success.

---

## 9. Dropped, one line each, in the shape `RESEARCH-SKILL.md` section 4 asks for

| What | Why | What settled it | What would reopen it |
| --- | --- | --- | --- |
| `changedetection.io` | a service, not a CLI: Docker or a long-running process, and with its browser it wants more RAM than the box has | read its install docs and its container requirements on 2026-12-06; urlwatch covers text and JSON pages at 1/50th of the footprint | a page that only exists after JavaScript, on a target where the policy page is the only source of scope truth |
| Playwright visual diffing | Chromium is ~300 MB and the estate already runs a browser harness elsewhere | the box's memory, measured at 1,993 MB, and the existing video harness | a programme whose scope or policy page is rendered client-side with no JSON behind it |
| `ssdeep` fuzzy hashing | needs `libfuzzy` and root; no sudo on the box | `sudo` is blocked by no-new-privileges, checked 2026-12-06 | a bundle set large enough that sha256 alone cannot tell "rebuilt" from "changed", with a root-capable runner to host it |
| `certstream` live CT firehose | a websocket client that must run forever, and it is a memory hog | the daily CT query already answers the same question with none of the uptime | a target where a new certificate is worth minutes, not a day |
| HackerOne structured scope (GraphQL) | Cloudflare blocks the query from a datacenter IP; `LANE-GAP-radar.md` records the same | a live attempt this session, same block | a runner with a residential egress, or an authenticated endpoint that stops blocking |
| `nuclei`, `tlsx`, `cdncheck` | real tools, wrong lane: recon owns them, and `nuclei`'s templates are 100 MB+ per update | `INSTALL-recon.md` already installs all three | nothing we can reach |

---

## 10. Still open, stated plainly

- **The mirror's lag is not measured.** Its pipeline commits every 3 to 4 hours, but the Intigriti file I read had not
  changed in 23 hours (last change 2026-12-05T01:35Z, read 2026-12-06T01:11Z). From one read I cannot tell whether that
  is no upstream change or lag. Measuring it needs the same asset read from two sources on the same day.
- **`www.superdrug.com` refuses scripted GETs** (403, Access Denied). Every monitor for that host goes through the
  archives and the mirror, or through the browser. A monitor that insists on the live page will look broken forever.
- **No asset list is committed yet.** The fetch link is red as of 2026-12-06 and `subdomains.txt` does not exist at the
  root of `superdrug`, `gitlab` or `aiven`. Until it is green, this lane's first output is evidence that the link is the
  gap, not a list.
- **The detection hit rate has no rows.** It reads `not measured` until a monitor alert becomes a filed report. That is
  the correct starting value and the reason this file cannot claim the watching pays for itself.
- **The `*.superdrug.com` wildcard is a decision, not a fact.** It appears in the programme's published rows. Whether the
  fetch link may probe hosts that only a certificate named is his call, and the current rule is the conservative one,
  which I did not change.
- **`_shared/MEMORY.md` and `_shared/LANE-BRIEF.md` do not exist** at those paths. The boot file `_shared/START-HERE.md`
  points at `programmes/<slug>/LANE-BRIEF.md` per programme, and `_shared/OWNER-HISTORY-REVIEW.md` carries what the brief
  called MEMORY.md. I read OWNER-RULES.md and START-HERE.md and RESEARCH-SKILL.md instead; the two missing paths are
  named here so the next lane does not spend ten minutes on a 404.

---

*Proved 2026-12-06 03:05-03:47 EET on the sandbox box, against `superdrug.com` (passive sources and scope-named hosts
only), `bugbounty.fyi`, `app.intigriti.com`, `example.com`, `ntfy.sh` and the repo's own finding documents. Nothing was
sent to a host outside a programme's scope, nothing was filed, nothing was probed at volume, and nothing was left
running.*
