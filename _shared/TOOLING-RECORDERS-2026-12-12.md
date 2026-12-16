# The recorders and the browser, measured

Measured 2026-12-12 00:08-00:13 EET on the room host. Every number below came from a run,
not from a README.

## 1. The two recorders: sectool for API evidence, capture.py for screenshots

Both tools recorded the same two requests, on their own port, against the estate's own
service: `GET /healthz` (200, 2 bytes) and `POST /login` (303), then `GET /login`
(200, 2,795 bytes) for the body-size test.

| | sectool (go-appsec/toolbox) | capture.py (Tawffik/hunter-runner) |
|---|---|---|
| flows recorded on the first run | 2 of 2, correct statuses | 2 of 2, correct statuses |
| body kept | **all of it** - the list shows `SIZE 2795` for a 2,795-byte response | **400 characters**, 14% of the same response |
| query | `proxy summary` grouped by host/path/method/status; `proxy list` with flow ids and `--since`; regex over headers and body | none; grep the JSONL |
| replay | yes - `replay send --flow 4AjMhr` re-issued in 256 ms, logged as its own flow with `source=replay` | none |
| also | diff, js (API surface from a flow), jwt, reflected, crawl, hash/encode/decode, **oast** | full-page screenshot, one JSONL flow per request, request+response headers |

The number that decided it: **2,795 bytes recorded against 400** on the same response.
capture.py stays because it is the only one of the two that returns a rendered screenshot.

**Wired:** `bash scripts/record-api-evidence.sh <url> [METHOD] [body]` starts the MCP server on a
free port, sends the request through the proxy, prints the flow list and the summary.

**The port:** `sectool mcp` defaults its proxy to **8080, already held on the room host** by
`agent-exec-server`. The first run died with `bind: address already in use`; it starts only
with `--proxy-port 18080`. Every install on that host must set the port; the script always does.

## 2. Out-of-band testing: sectool has it, so interactsh is not needed

Tested end to end, not assumed:

- `oast create --label jt3` returned session `70ce`, domain `dce7b1jkkjioldjs70ce.tango.oastsrv.net`.
- One DNS lookup and one HTTP request to `probe.<domain>` produced **5 events within seconds**:
  4 DNS (including the `probe.` prefix) and 1 HTTP, each with event id, timestamp, source IP, subdomain.
- `oast poll <domain> --wait 60s` lists them, `oast get <event_id>` shows one, `--since <event_id>` polls forward.

`projectdiscovery/interactsh` stays unadopted, not removed: one session and five events is one
test, and a second target is the check before anyone calls it settled.

## 3. The browser: camofox gets through where plain Chrome is blocked

Same URL, same box, same minute, 60-second budget each:

| engine | https://www.coinbase.com/ | time | page title |
|---|---|---|---|
| camofox (Camoufox Firefox) | **200** | 1,853 ms | "Coinbase \| The trusted financial account for you and your ag..." |
| playwright + google-chrome | **403** | 205 ms | "Just a moment..." (Cloudflare challenge) |

The fingerprint difference, read from the page in both runs:

| | camofox | plain Chrome |
|---|---|---|
| `navigator.webdriver` | **false** | true |
| `hardwareConcurrency` | 8 | 1 |
| user agent | Windows 10 / Mac OS X Firefox 159 (spoofed per run) | `X11; Linux x86_64` Chrome |
| WebGL renderer | n/a (no GPU here) | `ANGLE ... SwiftShader` - the datacenter tell |

**Two caveats, both real.** The target is coinbase.com, not Superdrug: Superdrug is outside the
approved scope (the authoritative file's 11 programmes do not include it; it appears only inside
`bbci-measurement`, whose evidence field says `legacy_label_copied_unverified`). So this proves
the mechanism on an approved site, not on the site that returned the Akamai 403. And the wall
here is Cloudflare, not Akamai. Same class, not the same wall.

**What it costs to install.** camofox does not install cleanly: `npm install` dies because the
dev dependency `openclaw` demands Node >= 24.16 (box runs 22.23.5); the package's `fetch`
downloads a **1.31 GB** engine and then leaves `properties.json` missing (launch fails with
`UnknownProperty: addons`), the shared libraries unextracted (`XPCOMGlueLoad error: libnspr4.so`),
and the launcher without its exec bit (`EACCES`). The repair is **33 files** from the release zip
plus `chmod +x` on two binaries, and a `version.json` derived from `application.ini` because the
zip does not carry one.

**Wired:** `bash scripts/install-camofox.sh [smoke-url]` does all of it - the npm flags, the fetch, the
zip extraction, the chmod, the version.json - and then proves itself by printing the status code,
the page title, `navigator.webdriver` and the user agent of a real page. Tested from an empty
directory and an empty cache: 59 seconds, `status 200`, `webdriver false`.

## 4. Where the four comparisons stand

| category | winner | the number | loser |
|---|---|---|---|
| scope | the estate's `authoritative_scope.yaml` | 55 patterns to 0 | bbscope, which refuses to run without HackerOne and Intigriti tokens |
| proxy | sectool | 2,795 bytes recorded to 400 | capture.py (kept for screenshots) |
| browser | camofox | 200 to 403 on the same URL | plain playwright + Chrome |
| harness | **none** | - | ARTEX and pentagi need Docker (absent), ABH's provider is unset, and pointing any of them at a live asset needs the owner's go |

## 5. What would change these verdicts

- sectool truncating a body. None seen: 2,795 bytes recorded in full.
- `oast` failing on a second target.
- camofox failing on the site that actually matters, once Superdrug has an approved entry.
- A harness that runs without Docker and produces something a lane can use.
