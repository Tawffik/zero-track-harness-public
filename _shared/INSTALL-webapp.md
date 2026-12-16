# INSTALL-webapp.md — web application & API testing lane

Built and proven 6 Dec 2026 on the standard box: Ubuntu 22.04, glibc 2.35, x86_64,
1 vCPU, 1.9 GB RAM, 497 GB disk, **no root** (sudo is blocked by no-new-privileges),
outbound internet works. Everything below installs as the `sandbox` user and survives
a restart of the box because it lives in `$HOME`; the rebuild script restores it from
scratch if the box image is ever reset.

## Where things live

| Path | What |
|---|---|
| `~/.local/bin` | every binary and wrapper; `export PATH="$HOME/.local/bin:$PATH"` is appended to `~/.bashrc` |
| `~/.local/share/uv/tools/*` | Python CLIs installed with `uv tool install` (mitmproxy, schemathesis, arjun, clairvoyance, mitmproxy2swagger) |
| `~/tools` | source checkouts, `venv` (one shared venv for repo-based Python tools), `jdk` (Temurin 17), `php` (static 8.5.8), `dotnet` (SDK 8), `ZAP_2.17.1`, `SecLists`, `PayloadsAllTheThings`, `restler-build` |
| `~/.gf` | gf pattern set |
| `~/nuclei-templates` | 14,633 templates |

Two naming notes: ProjectDiscovery `httpx` is installed as **`httpx-pd`** because
`/usr/local/bin/httpx` is the Python HTTP client's CLI. `ZAP` needs Java 17; the box
ships Java 11, so `~/tools/jdk` exists and ZAP must be started with
`JAVA_HOME=~/tools/jdk`.

## Rebuild — run top to bottom, no edits

```bash
set -e
BIN=$HOME/.local/bin; T=$HOME/tools; mkdir -p "$BIN" "$T" /tmp/dl
grep -q '.local/bin' $HOME/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> $HOME/.bashrc
export PATH="$BIN:$PATH"

# ---------- 1. Go/static binaries from GitHub releases (no compiler needed) ----------
gh() { # repo asset-pattern outname
  a=$(curl -fsSL "https://api.github.com/repos/$1/releases/latest" | jq -r --arg p "$2" '.assets[].name|select(test($p))' | head -1)
  u=$(curl -fsSL "https://api.github.com/repos/$1/releases/latest" | jq -r --arg a "$a" '.assets[]|select(.name==$a)|.browser_download_url')
  curl -fsSL "$u" -o "/tmp/dl/$a"
  case "$a" in *.zip) unzip -oq "/tmp/dl/$a" -d /tmp/x_$3;; *) mkdir -p /tmp/x_$3; tar xzf "/tmp/dl/$a" -C /tmp/x_$3;; esac
  f=$(find /tmp/x_$3 -type f -name "$3*" ! -name '*.txt' ! -name '*.md' | head -1); cp "$f" "$BIN/$3"; chmod +x "$BIN/$3"; }
gh ffuf/ffuf 'ffuf_.*linux_amd64\.tar\.gz' ffuf                                  # 2.3.0
gh epi052/feroxbuster 'x86_64-linux-feroxbuster\.tar\.gz' feroxbuster            # 2.14.0
gh projectdiscovery/nuclei 'nuclei_.*linux_amd64\.zip' nuclei                    # 3.11.1
gh projectdiscovery/httpx 'httpx_.*linux_amd64\.zip' httpx                       # 1.13.0
mv $BIN/httpx $BIN/httpx-pd                                                       # avoid clash with python httpx
gh projectdiscovery/interactsh 'interactsh-client_.*linux_amd64\.zip' interactsh-client  # 1.4.1
gh fullstorydev/grpcurl 'grpcurl_.*linux_x86_64\.tar\.gz' grpcurl                # 1.9.4
gh fullstorydev/grpcui 'grpcui_.*linux_x86_64\.tar\.gz' grpcui                    # 1.5.4
gh Orange-OpenSource/hurl 'x86_64-unknown-linux-gnu\.tar\.gz' hurl               # 8.1.0
gh Wilfred/difftastic 'difft-.*-x86_64-unknown-linux-gnu\.tar\.gz' difft         # 0.72.0
gh josephburnett/jd 'jd-amd64-linux$' jd                                          # 2.5.0
gh vi/websocat 'websocat\.x86_64-unknown-linux-musl$' websocat                   # 1.14.2
gh TheHackerDev/race-the-web 'lin64' race-the-web                                 # 2.0.1
gh Charlie-belmer/nosqli 'linux_x64' nosqli                                       # 0.5.4
gh hahwul/dalfox 'linux-x86_64\.tar\.gz' dalfox                                   # 3.3.0
gh frohoff/ysoserial 'ysoserial-all\.jar' ysoserial-all.jar                       # 0.0.6 (jar)
mkdir -p $T/ysoserial && mv $BIN/ysoserial-all.jar $T/ysoserial/

# ---------- 2. Go source builds (Go 1.26 is on the box) ----------
export GOPATH=$HOME/go GOBIN=$BIN
go install github.com/staaldraad/xxeserv@latest        # XXE out-of-band FTP/HTTP server
go install github.com/tomnomnom/gf@latest              # grep patterns over URL lists
git clone -q --depth 1 https://github.com/1ndianl33t/Gf-Patterns $HOME/.gf

# ---------- 2b. race primitive built here (both source files ship with this doc) ----------
mkdir -p $T/raceprim
cp raceattack.py race_server.go $T/raceprim/          # from the same delivery as this file
(cd $T/raceprim && go build -o race_server race_server.go)
printf '#!/bin/sh\nexec %s %s "$@"\n' "$T/venv/bin/python" "$T/raceprim/raceattack.py" > $BIN/raceattack
chmod +x $BIN/raceattack $T/raceprim/raceattack.py

# ---------- 3. Python CLIs via uv ----------
uv tool install mitmproxy            # 11.0.2
uv tool install schemathesis         # 4.30.1
uv tool install arjun                # 2.2.7
uv tool install clairvoyance         # 2.1.0
uv tool install mitmproxy2swagger    # 1.3.2

# ---------- 4. Source checkouts + one shared venv ----------
cd $T
git clone -q --depth 1 https://github.com/sqlmapproject/sqlmap.git
git clone -q --depth 1 https://github.com/ticarpi/jwt_tool.git
git clone -q --depth 1 https://github.com/vladko312/SSTImap.git
git clone -q --depth 1 https://github.com/defparam/smuggler.git
git clone -q --depth 1 https://github.com/BishopFox/h2csmuggler.git
git clone -q --depth 1 https://github.com/swisskyrepo/SSRFmap.git
git clone -q --depth 1 https://github.com/r0oth3x49/ghauri.git
git clone -q --depth 1 https://github.com/dolevf/graphql-cop.git
git clone -q --depth 1 https://github.com/dolevf/graphw00f.git
git clone -q --depth 1 https://github.com/ambionics/phpggc.git
git clone -q --depth 1 https://github.com/commixproject/commix.git
git clone -q --depth 1 https://github.com/danielmiessler/SecLists.git        # 2.5 GB
git clone -q --depth 1 https://github.com/swisskyrepo/PayloadsAllTheThings.git
python3 -m venv $T/venv
$T/venv/bin/pip -q install --upgrade pip pyjwt requests colorama termcolor pycryptodomex ratelimit cprint scapy h2 h2spacex
$T/venv/bin/pip -q install -r $T/SSTImap/requirements.txt -r $T/SSRFmap/requirements.txt -r $T/ghauri/requirements.txt
$T/venv/bin/pip -q install $T/ghauri
w() { printf '#!/bin/sh\nexec %s %s "$@"\n' "$T/venv/bin/python" "$1" > $BIN/$2; chmod +x $BIN/$2; }
w $T/jwt_tool/jwt_tool.py jwt_tool;      w $T/SSTImap/sstimap.py sstimap
w $T/SSRFmap/ssrfmap.py ssrfmap;         w $T/graphql-cop/graphql-cop.py graphql-cop
w $T/graphw00f/main.py graphw00f;        w $T/sqlmap/sqlmap.py sqlmap
w $T/smuggler/smuggler.py smuggler;      w $T/h2csmuggler/h2csmuggler.py h2csmuggler
w $T/commix/commix.py commix
printf '#!/bin/sh\nexec %s "$@"\n' "$T/venv/bin/ghauri" > $BIN/ghauri; chmod +x $BIN/ghauri

# ---------- 5. Java: Temurin 17 (for ZAP) + ZAP 2.17.1 ----------
curl -fsSL -o /tmp/dl/jdk17.tar.gz "https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse"
mkdir -p $T/jdk && tar xzf /tmp/dl/jdk17.tar.gz -C $T/jdk --strip-components=1
curl -fsSL -o /tmp/dl/zap.tgz https://github.com/zaproxy/zaproxy/releases/download/v2.17.1/ZAP_2.17.1_Linux.tar.gz
tar xzf /tmp/dl/zap.tgz -C $T
# run: JAVA_HOME=$T/jdk $T/ZAP_2.17.1/zap.sh -cmd -port 8095 -config proxy.port=8095 -quickurl URL -quickout out.xml

# ---------- 6. PHP 8.5 static (for phpggc) ----------
curl -fsSL -o /tmp/dl/php.tgz "https://dl.static-php.dev/static-php-cli/common/php-8.5.8-cli-linux-x86_64.tar.gz"
mkdir -p $T/php && tar xzf /tmp/dl/php.tgz -C $T/php
printf '#!/bin/sh\nexec %s %s "$@"\n' "$T/php/php" "$T/phpggc/phpggc" > $BIN/phpggc; chmod +x $BIN/phpggc

# ---------- 7. .NET 8 + RESTler (stateful API fuzzer) ----------
curl -fsSL -o /tmp/dl/dotnet-install.sh https://dot.net/v1/dotnet-install.sh
bash /tmp/dl/dotnet-install.sh --channel 8.0 --install-dir $T/dotnet --no-path
git clone -q --depth 1 https://github.com/microsoft/restler-fuzzer.git $T/restler-fuzzer
cd $T/restler-fuzzer && PATH=$T/dotnet:$PATH python3 build-restler.py --dest_dir $T/restler-build
# run: cd $T/restler-fuzzer && PATH=$T/dotnet:$PATH python3 restler-quick-start.py \
#        --restler_drop_dir $T/restler-build --api_spec_path SPEC.json --host HOST --port PORT --task fuzz-lean

# ---------- 8. Node: newman (Postman collection replay) ----------
npm config set prefix $HOME/.npm-global && npm install -g newman    # 6.2.3, binary at ~/.npm-global/bin/newman

# ---------- 9. nuclei templates ----------
nuclei -update-templates -silent                                     # 14,633 templates
```

## The tools, what they change, and how each was proven

Proof target unless stated: a local stdlib Python app on `127.0.0.1:8000` with a SQLite
`/item?id=`, a Jinja2 `/search?q=`, a shell-backed `/ping?host=`, a URL-fetching `/fetch?url=`,
an XML parser that resolves external entities, and a JSON `/graphql`.

| Capability | Tool | Version | Proof |
|---|---|---|---|
| Intercept / replay / rewrite | mitmproxy (`mitmdump`, `mitmproxy`, `mitmweb`) | 11.0.2 | proxied two requests through `mitmdump -p 8085 -w flows.mitm`, re-read them with `mitmdump -nr` (GET + POST both captured) |
| Capture → OpenAPI spec | mitmproxy2swagger | 1.3.2 | converted that capture (`--set hardump=flows.har`) to an OpenAPI 3.0 doc listing `/api/v1/login` and `/api/v1/users` |
| Collection replay with assertions | newman (Postman) | 6.2.3 | `newman --version`; runs exported Postman collections headlessly |
| Scripted HTTP replay/assertions | hurl | 8.1.0 | `hurl --test` on a `.hurl` file asserting `jsonpath "$.users[0].name" == "alpha"`: 1/1 passed |
| Web fuzzing (paths, params, vhosts) | ffuf | 2.3.0 | `-w SecLists/common.txt` on `/FUZZ` returned 7 live paths (admin, fetch, item, new, old, robots.txt, search) |
| Recursive content discovery | feroxbuster | 2.14.0 | found `/admin`, `/search`, `/item`, `/fetch` recursively in one pass |
| Parameter discovery | arjun | 2.2.7 | extracted and confirmed the `id` parameter on `/item` |
| Broad template scanning | nuclei (+ templates) | 3.11.1 / 14,633 templates | `-t http/misconfiguration/` returned 10 findings on the lab (missing CSP, XFO, XCTO, HSTS, referrer-policy, permissions-policy, COOP/COEP/CORP) in 21 s |
| Full DAST (spider + passive, active via API) | OWASP ZAP | 2.17.1 | `zap.sh -cmd -quickurl … -quickout zap.xml` completed in 44 s, auto-sized `-Xmx498m`, wrote 12 alerts |
| SQL injection | sqlmap | 1.9.x (git 961f49d) | found `id` injectable: boolean-blind (`id=1 AND 5982=5982`) and UNION, in ~2 s |
| SQL injection (faster triage) | ghauri | 1.4.3 | flagged `id` as boolean-based blind injectable (then false-positive checks; sqlmap is the confirmer) |
| NoSQL injection | nosqli | 0.5.4 | ran error/GET/boolean/timing scans against a live endpoint to completion |
| SSTI | SSTImap | 1.4.0 | confirmed **Jinja2** injection on `q` and offered os-cmd/eval-cmd shells |
| XSS | dalfox | 3.3.0 | found reflected XSS on `q` with a working PoC payload `<svg onload=alert(1)>` |
| OS command injection | commix | 4.2.dev377 | confirmed results-based and boolean-blind command injection on `host` (POSIX shell) |
| SSRF exploitation | SSRFmap | git 290e07d | drove `file://` payloads through `/fetch?url=` and **exfiltrated local files** (`/proc/self/exe` written to loot) |
| Out-of-band detection (blind SSRF/XXE/RCE) | interactsh-client | 1.4.1 | registered `*.oast.online`, triggered it, and captured the DNS interaction in JSON |
| XXE out-of-band server | xxeserv | git 2a4f444 | served the payload; a PHP `DOMDocument` XXE (`LIBXML_NOENT|LIBXML_DTDLOAD`) hit the server and it logged the request |
| GraphQL fingerprinting | graphw00f | git 4901f82 | ran the full technology-detection matrix against a live `/graphql` |
| GraphQL schema recovery without introspection | clairvoyance | 2.1.0 | installed; **not usable as-is** — against a real graphql-js server with field suggestions on it dies at iteration 1 with `KeyError: 'Query'` (see gaps) |
| GraphQL audit checks | graphql-cop | git 2b7e086 | installed; crashes in `curlify()` on this build (see gaps) |
| gRPC | grpcurl / grpcui | 1.9.4 / 1.5.4 | against a local Python gRPC server with reflection: `list` returned `echo.Echo`, `describe` printed the rpc, `call` returned `{"text": "echo: hello"}` |
| HTTP request smuggling | smuggler | git 2be871e | ran the full TE.CL / CL.TE permutation matrix against a live server (all permutations checked, none vulnerable) |
| h2c smuggling | h2csmuggler | git 7ea573a | installed; CLI takes a positional URL (see gaps) |
| Race conditions (repeat + compare) | race-the-web | 2.0.1 | installed; takes a TOML config (`race-the-web config.toml`) |
| Race conditions (single-packet primitive) | **raceattack** (built here, see below) | 1.0 | beat a 100 µs check-then-act window 19.4/20 times vs 6.8/20 for a naive concurrent loop; see the race section |
| Single-packet library | h2spacex | 1.2.2 | installed into the shared venv (library; raceattack supersedes it for our use) |
| Java deserialization | ysoserial (all.jar) | 0.0.6 | `java -jar ysoserial-all.jar URLDNS http://example.com/` produced a serialized payload — **must use Java 11**, Java 17 fails |
| PHP deserialization | phpggc (+ static PHP 8.5.8) | git f8aebde | listed chains and generated `Laravel/RCE1 system id` payload |
| JWT attacks | jwt_tool | 2.3.0 | forged `alg:none` tokens in four case variants from an HS256 token; also decoded a live id_token and access_token out of the harness flow |
| OAuth2/OIDC testing (no Burp) | **oauth_lab + oauth_harness** (built here) | 1.0 | 4 checks: **0/4 vulnerable on the good IdP, 4/4 on the bad one**; flow captured through mitmproxy; see the OAuth section |
| Spec-driven API fuzzing | schemathesis | 4.30.1 | real Swagger 2.0 (httpbin, 73 ops): 48 GET ops tested, 1557 cases, **131 unique failures in 85 s** |
| Stateful API fuzzing | RESTler | 9.x (built) | compiled httpbin's spec; against a local API: compile+fuzz-lean in 4 s, 6/6 requests, 1 bug bucket (`InvalidValueChecker_500`) |
| WebSocket testing | websocat | 1.14.2 | installed; `-s` server/`ws://` client modes |
| Structural diff of two app versions | difftastic (`difft`) | 0.72.0 | diffed v1/v2 HTML: shows the changed heading and the new `/admin` link structurally |
| JSON/API response diff | jd | 2.5.0 | diffed two JSON responses: `["b",1] - 2 + 3` |
| URL/param pattern extraction | gf (+ Gf-Patterns) | git dcd4c36 | `gf redirect urls.txt` pulled the one URL carrying a `redirect=` parameter |
| Wordlists / payload corpora | SecLists, PayloadsAllTheThings | git HEAD, 2.5 GB / 22 MB | on disk; ffuf and dalfox runs above drew from them |

## The race primitive we built (replaces Turbo Intruder's core)

Turbo Intruder's single-packet attack was the one Burp-ecosystem capability with no free
headless equivalent, so it is implemented here: `~/tools/raceprim/raceattack.py`
(wrapper `raceattack`) plus `~/tools/raceprim/race_server.go`, a deliberately race-prone
test server. Both source files ship with this document; drop them in place and run
`cd ~/tools/raceprim && go build -o race_server race_server.go`.

Modes: `h2` (HTTP/2 single-packet: all HEADERS on one connection, every request body sent
minus its last byte, then every final byte released in one `sendall`), `lastbyte` (HTTP/1.1
last-byte sync across one socket per request), `naive` (N threads, the baseline).

Measured against the local server's check-then-act endpoint (balance checked, then a
configurable delay, then decremented), 20 requests per round, 20 rounds, 1 vCPU:

| Window | naive threads | HTTP/1.1 last-byte sync | HTTP/2 single-packet |
|---|---|---|---|
| 100 µs | 6.8 wins/round (max 12) | 8.1 (max 20) | **19.4 (18 of 20 rounds at 20/20)** |
| 500 µs | 10.3 (max 19) | 20.0 | 20.0 |

The primitive is 2.9x the naive loop at a 100 µs window and saturates the endpoint where
the naive loop never does. Last-byte sync only saturates once the window widens to 500 µs,
because separate sockets cannot be coalesced into one packet. On 1 vCPU the naive loop's
spread comes from thread scheduling, so on a slower target the gap widens further.

Usage: `raceattack --url https://host/redeem -n 20 --rounds 20 --mode h2 --reset-url http://host/reset`

## OAuth / OIDC without Burp

`~/tools/oauthlab/oauth_lab.py` is a local identity provider with two profiles, and
`~/tools/oauthlab/oauth_harness.py` is the checker. Both ship with this document.

```bash
python3 oauth_lab.py serve --profile good --port 9200 --client-port 9100 &
python3 oauth_lab.py serve --profile bad  --port 9201 --client-port 9101 &
python3 oauth_harness.py --idp http://127.0.0.1:9200 --client http://127.0.0.1:9100   # 0/4
python3 oauth_harness.py --idp http://127.0.0.1:9201 --client http://127.0.0.1:9101   # 4/4
```

The four checks, and what they proved on the deliberately broken IdP:

| Check | Bad IdP result |
|---|---|
| redirect_uri manipulation | path traversal (`/callback/../../evil`) and a client open redirect (`/callback?next=https://evil.example/pwn`) both received an authorization code |
| state | authorization accepted with no `state` at all |
| PKCE | `plain` challenge accepted, and a code issued with an S256 challenge was redeemed with no `code_verifier` |
| scope / audience | token endpoint minted `scope="read admin"`, `aud="api://admin"` for a client that asked for `read` |

Calibration is the point: against the strict profile the same harness returns 0/4, so it
distinguishes a broken IdP from a good one instead of flagging everything.

End-to-end flow, captured and decoded: the authorize request and the token request were
driven through `mitmdump -w oauth.mitm` (both flows in the file, `/authorize` 302 and
`/token` 200), then `jwt_tool` on the issued tokens printed `alg=HS256, sub=alice,
aud=api://admin, scope="read admin"` for the access token and `aud=client-app` for the
id_token. That is the whole Burp-free path: mitmproxy captures the exchange, jwt_tool
reads the tokens, the harness runs the checks.

## What could not be installed, and why

* **Burp Suite (Community or Pro) and its ecosystem** — Turbo Intruder, HTTP Request Smuggler 3.0,
  oauth-scan, InQL, SAML Raider, Backslash. All are Burp extensions; Burp is a GUI app needing a
  display and ~1–2 GB, and Community has no scanner. This is the single biggest capability gap:
  Burp's manual interception + Turbo Intruder's single-packet race engine have no free headless
  equivalent here. mitmproxy + hurl + smuggler + race-the-web cover part of it.
* **Caido** — free tier still needs an account and is GUI-only.
* **smugglex 0.4.0** (modern desync scanner, Go) — the published Linux binary needs glibc 2.38;
  this box is 2.35. Its source is Rust and no Rust toolchain is installed. Would need
  `rustup` (~500 MB) plus a build. `smuggler` and `h2csmuggler` cover the same ground today.
* **Gopherus** (gopher payloads for SSRF→Redis/MySQL/FastCGI) — Python 2 only; the `lib2to3`
  conversion leaves broken indentation in `scripts/`. Gopher payloads remain available from
  PayloadsAllTheThings and SSRFmap.
* **kiterunner (kr) 1.0.2** — binary installs, but it needs `.kite` wordlists that are not in
  the release; without them it cannot run. arjun + ffuf cover parameter and route discovery.
* **RESTler against a remote host** — works, but `fuzz-lean` did not finish in 110 s against
  httpbin over the internet (per-request latency, not CPU). It finished in 4 s against a local
  target. Budget minutes, not seconds, for remote targets.
* **ysoserial on Java 17** — every payload fails with reflection errors; use the system Java 11.
* **graphql-cop (git build)** — crashes with `AttributeError: 'dict' object has no attribute 'request'`
  inside its own `curlify()` when a response is not a `requests.Response`. Tool bug, not a target problem.
* **h2csmuggler** — takes the URL positionally (`h2csmuggler http://host/`); `-u` is rejected.
* **clairvoyance 2.1.0** — settled as not usable here, not left as "unproven". Test fixture: a real
  graphql-js server (node, schema `User`/`Query`, introspection blocked, suggestions on) which returns
  `Cannot query field "versin" on type "Query". Did you mean "version"?`. clairvoyance logs `Iteration 1`
  and then crashes in its own oracle: `KeyError: 'Query'` at `oracle.py:631`, because it appends discovered
  fields to `schema.types[typename]` for a root type name it never registered. That is a tool bug against
  graphql-js-style errors, not a target problem. Options for a future run: try it against a Hasura or
  Apollo server (the shapes its docs cover), or patch the oracle. graphw00f and graphql-cop cover
  fingerprinting and audit checks in the meantime.
* **grpcb.in:9000** — the public gRPC test service was unreachable from this box; gRPC is proven against a
  local Python gRPC server with reflection instead (grpcio + grpcio-tools + grpcio-reflection in the shared venv).

## Capacity findings on 1 vCPU / 1.9 GB

* Spec-driven fuzzing is cheap: schemathesis exercised 48 operations with 1,557 generated cases
  in 85 s at 2 workers, peak RSS well inside 1 GB. RESTler adds sequence/state awareness but pays
  for it in wall time, and needs .NET 8 (~200 MB).
* ZAP runs headless at `-Xmx498m` and finishes a quick scan of a small app in 44 s. An active scan
  is heavier; keep it to one target at a time.
* Everything else here is single-shot CLI work: sqlmap ~2 s, nuclei 21 s for a template class,
  ffuf/feroxbuster seconds, dalfox seconds. Nothing in this lane needs a worker cluster.
* Concurrency is the limit, not the tools: one vCPU means one heavy scanner at a time. Run ZAP,
  sqlmap and schemathesis sequentially, not together.
