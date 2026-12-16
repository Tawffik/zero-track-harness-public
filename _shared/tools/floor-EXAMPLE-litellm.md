# Duplicate floor - `litellm`

**Coordinate:** litellm (PyPI)  
**Read:** 2026-12-12 from `POST https://api.osv.dev/v1/query` - probed PyPI 85  
**Focus:** the boundary this lane means to work - auth, credential, key, ssrf, upstream, config, bypass, traversal

## The number

| measure | value |
| --- | --- |
| advisories (distinct) | **45** |
| OSV rows behind them | 85 (one advisory is often indexed as PYSEC + GHSA + CVE) |
| earliest / latest published | 2026-03-24 / 2026-10-27 |
| published in the last twelve months | **45** |

## Density by class

| class | advisories |
| --- | --- |
| authentication / authorization bypass | 11 |
| other / unclassified | 8 |
| credential or key exposure | 8 |
| RCE / eval / template injection | 6 |
| SSRF / request forgery | 4 |
| file read / write / traversal | 3 |
| SQL injection | 2 |
| denial of service | 2 |
| XSS | 1 |

## The closest published advisory, quoted

- **`GHSA-3cv6-jpf6-8222`** - 2026-10-01 - *LiteLLM: Authenticated SSRF and provider-credential exfiltration via unvalidated request-body routing parameters*
- also published as: PYSEC-2026-4066
- its own words: ### Impact  Any authenticated LiteLLM proxy user could redirect an outbound provider call to a destination they control and cause the proxy to send its own configured provider credentials to that destination. The proxy's request-body validation was a denylist that did not cover every sensitive parameter and did not inspect parameters nested inside other request fields, so a caller could supply a r...

### The next four, because a candidate has to be distinct from these too

| advisory | published | summary |
| --- | --- | --- |
| `GHSA-7488-6r32-c95q` | 2026-07-23 | LiteLLM: MCP Authentication Bypass via OAuth2 Passthrough Fallback |
| `GHSA-g5ff-637f-6q2m` | 2026-10-27 | LiteLLM: internal_user_viewer arbitrary local file read via `vertex_ai_credentials` |
| `GHSA-7hp6-4w63-5g45` | 2026-10-27 | LiteLLM: Privilege Escalation to Proxy Admin via Cross-Domain Reuse of the Salt Key |
| `GHSA-hx8v-g79f-8w5f` | 2026-10-01 | LiteLLM Proxy has server-side request forgery via the `user_config` request parameter |

## The programme page

**https://security.litellm.ai/** - 200 text/html; charset=utf-8, 456 bytes, but only 106 characters of readable text after scripts are stripped - almost certainly client-side rendered. NOT READ.

> The page was NOT read. Anything the band, the scope or the rules would tell you is missing from this report, and a floor that assumes a band nobody read is the failure this tool exists to prevent. Read it in a browser before quoting a figure.

## Verdict

**MINED.** 45 advisories, 45 in the last twelve months, with 11 in 'authentication / authorization bypass' alone. A candidate here has to be distinct from the reports above, not from an idea - and that is the most expensive way to earn a small band.

## What this does not tell you

- **What the code does.** A floor is prior art, not a code review: the tree at HEAD may carry the fix even when a published release does not.
- **What the programme pays.** Unless the page was read above, the band is unverified.
- **That the list is complete.** OSV mirrors the advisory databases; a repository's own security tab, an unpublished fix, or a report closed as informational is not in it.

