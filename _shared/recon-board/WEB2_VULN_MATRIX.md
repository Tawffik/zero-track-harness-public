# Web2 vuln matrix — ATO / RCE / SQLi / SSTI / CMDi / LFI / RFI / traversal

Scope: Aiven (Bugcrowd `aiven-mbb-og`) and Cloudinary (`*.cloudinary.com`).
All tests were read-only or local; no customer data was accessed.

| Class | Target / entry | Test performed | Result | PoC / evidence |
|---|---|---|---|---|
| **ATO** | Aiven `regatta.aiven.io` + `admin-api.aiven.io:4343` | Public client secret + unvalidated `redirect_uri`; authorize 307; session payload decode | **Confirmed components** — code interception primitive; final Okta victim hop NOT EXECUTED | `aiven.io/REPORT_OAUTH_ADMIN_CHAIN.md`, `aiven.io/poc/oauth_chain_output.txt` |
| **RCE** | Aiven `mcp-aiven` `aiven_pg_write` | `COPY ... TO PROGRAM`, `CREATE/ALTER ROLE SUPERUSER` pass denylist; local Postgres execution | **RCE primitive confirmed**; production Aiven role NOT EXECUTED | `aiven.io/MCP_RCE_POC.md` |
| **SQLi** | Aiven `admin-api` `/v1/prod/static-ip/pool`, `api.aiven.io` login_options | `'`, `' OR '1'='1`, `;SELECT 1`, null byte | No differential/error/timing; uniform 404/405 | this file |
| **SSTI** | Aiven public SPA / API | No user-controlled template renderer on unauth surface; all dynamic pages are client-side | Not found | this file |
| **Command injection** | Aiven public web/API | No shell-backed public parameter found; MCP SQL is the only command path | Not found beyond MCP | `aiven.io/MCP_RCE_POC.md` |
| **LFI / RFI** | Cloudinary `l_fetch` transformation | `file:///etc/passwd`, `file:///etc/hostname`, `http://...` fetch | `file://` rejected (`public_id ... invalid`); external `http(s)` image fetch works (documented feature) | `WEB2_CLOUDINARY_SSRF.txt` |
| **Path traversal** | Aiven admin API query params; Cloudinary `l_fetch` | `../`, encoded variants, `file://` | No traversal; errors normalized; private IPs blocked | this file |
| **SSRF** | Cloudinary `l_fetch` | External image fetch (httpbin) → 200; loopback/metadata variants (`127.0.0.1`, `0177.0.0.1`, `0x7f000001`, `nip.io`, `localtest.me`, `[::1]`) | External fetch confirmed; **private/loopback/metadata blocked (403/Invalid URI)** | `WEB2_CLOUDINARY_SSRF.txt` |

## What is actually proven

1. **Aiven ATO chain (High):** the public OAuth client secret and the
   unvalidated `redirect_uri` are live; the admin API stores the attacker
   redirect in the signed session. The only missing hop is an Aiven employee
   completing Okta.
2. **Aiven MCP RCE primitive (High/Critical conditional):** the write guard
   accepts `COPY ... TO PROGRAM` and superuser role changes; a local
   PostgreSQL executes the command. Production impact requires a valid Aiven
   token and a role with `pg_execute_server_program`/`CREATEROLE`.
3. **No confirmed SQLi/SSTI/CMDi/LFI/RFI/traversal** on the tested unauth
   surfaces. Cloudinary blocks private-IP fetch; `file://` is rejected.

## Best next step

The unauth surface is exhausted for these classes. To move from primitive to
confirmed Critical, either:

- Aiven: obtain a test service/token (signup is Turnstile-gated) and test
  `avnadmin` privileges, or a staff test account for the OAuth victim hop.
- Cloudinary: create a free test cloud and test authenticated upload/transform
  APIs (SSRF/LFI/path traversal) with the account's own API key.

Do not submit the OAuth chain as Critical until the victim hop is executed.
Do not submit the MCP path as production RCE until the role check is confirmed.
