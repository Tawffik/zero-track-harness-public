# December plan: publicly credited advisory ID (CVE/GHSA) for Tawfik
Goal: one publicly credited security advisory ID from a recognised coordinator before end of December 2026, as a job-offer asset.
Constraints (his words via main): no signing into someone else's account; interest = visibility/exposure mistakes, not deep exploitation; nothing spent/registered/submitted without his approval.

## Ranked routes (by December-credit plausibility)

### Route 1 - Young WP plugin vuln -> Wordfence submission -> CVE + public advisory (PRIMARY)
- Category: WordPress plugins; entry unauthenticated or Subscriber-from-default-registration; vuln class must reach a paying/creditable class (unauth SQLi, RCE, arbitrary file upload, stored XSS, auth bypass / privesc).
- Where published: Wordfence Threat Intelligence vulnerability database (wordfence.com/threat-intel), CVE assigned by Wordfence (they are a CNA), mirrored to NVD. Googleable by name.
- Credit issuer: Wordfence CNA. Confirmed on live program page 2026-12-03: "Receive a CVE ID for each vulnerability you report."
- Time report->credit: in-scope reports triaged by dashboard priority, criticals fastest; historical pattern is days to ~2 weeks from valid submission to public advisory. Plausible if a valid report lands by ~Dec 10-15. NOT a guaranteed SLA.
- Documentation: registered researcher account (his own: "Wordfence Researcher (nx01_Eg)" in vault - fits the no-one-else's-account constraint), affected version(s), vuln class, working PoC, reproduction steps. First valid report with working PoC wins duplicates.
- Blockers: needs a REAL valid vuln (the actual hard part); excluded classes (IDOR / missing authorization / CSRF / SSRF / reflected XSS / basic info disclosure / post-access) earn no bounty and are credit-weak; new-researcher cap 15 pending reports (10 in-scope) until 10 validated; sub-payout-threshold vulns should still get CVE per program wording but this exact edge is UNVERIFIED.
- Targeting engine: the young-plugin monitor spec (plugins crossing install thresholds with zero CVE history = least-audited surface). This is my thesis, endorsed by main 07:29 as best idea of the day; radar lane is building the monitor.

### Route 2 - OSS AI tooling (litellm / MCP ecosystem) -> GitHub private vulnerability report -> GHSA + CVE (PARALLEL BACKGROUND)
- Category: Python/TS AI-infrastructure packages. His exposure interest fits: unauth admin surfaces, debug endpoints, default creds, missing auth on proxy routes, insecure defaults.
- Where published: GitHub Security Advisory on the repo + github.com/advisories; CVE issued by GitHub (CNA) at publish; mirrored to NVD.
- Credit issuer: maintainer drafts advisory; GitHub CNA assigns CVE; reporter credited publicly.
- Time: maintainer-dependent; litellm ships daily and is security-active; realistic 1-3 weeks if valid. December plausible if reported by mid-month.
- Documentation: GHSA private report - summary, affected versions, severity, repro steps, PoC. Recognition only, no bounty.
- Blockers: repos are heavily watched (radar shows daily churn = many eyes); vuln-vs-intended-behavior disputes (3 R1 flags last week resolved false-positive/intentional); bugs here are logic/authz depth, beyond pure exposure scanning.
- RESOLVED 2026-12-03 (browser check, signed-in github.com): litellm GHSA reporting is CLOSED ("do not submit vulnerabilities as draft GHSAs... new GHSA submissions will be closed" as of 2026-11-11; HackerOne VDP form instead - no GHSA credit). modelcontextprotocol/servers private reporting is OPEN (/security/advisories/new live); scope = 7 reference servers under src/ (everything, fetch, filesystem, git, memory, sequentialthinking, time); vuln = boundary bypass (allowed dirs, Roots, robots.txt). TS/Python SDK advisory intake also open. RETARGET Route 2 to mcp-server-fetch / filesystem / git.

### Route 3 - Patchstack CNA (BACKUP, opens Dec 9 17:22 EET)
- Same WP hunt, alternate CNA. Ban lifts Dec 9; mVDP is mostly recognition, but recognition IS the goal here, so a valid mVDP submission after Dec 9 with CVE assignment is a genuine fallback if Wordfence stalls.
- Blockers: 9 days lost before submission is even possible; mVDP turnaround unverified; must not dual-submit same finding to Wordfence (exclusivity rule - Wordfence must be the only org a given vuln is submitted to).

### Route 4 - MITRE / CERT direct for CNA-less OSS (LAST RESORT)
- For software with no CNA coverage and an unresponsive maintainer. Weeks-to-months turnaround; NOT December-safe. Only if Routes 1-3 all stall.

### Non-route (ranked out): hosted-service exposure reports (Capital.com class)
- A live vendor misconfiguration almost never gets a CVE - CVEs are for products, not one company's server state. Typical outcome: Hall of Fame mention or nothing. Does not meet the goal. See critique of 2026-12-03 09:54.

### Verified dead: huntr
- Huntr pivoted June 2026 (post-Palo Alto acquisition) to a challenge-competition platform; no longer an OSS vuln-credit route. Source: https://blog.huntr.com/huntr-2-0-faq

## Position
Put the month behind Route 1 with the young-plugin monitor as targeting. Route 2 runs free in the background (radar already watches those repos).
Why Route 1: it is the only route where every link is verified - CNA confirmed in writing ("CVE ID for each vulnerability you report"), buyer confirmed, eligibility filter known (unauth or Subscriber-from-default-registration), method and verification pipeline proven (everest-forms + loginpress verdicts same-day, work-log@a791691), gates all green (public data + local labs, zero money, zero third-party testing), and the account used is his own.
Time math: 28 days left; valid submission needed by ~Dec 10-15; monitor produces candidates; verification is the bottleneck and it is already fast.

## Where the radar lane's thesis is wrong (evidence, not opinion)
1. "Mid-tier form/quiz/rating plugins are fertile": both assigned verifications in exactly that class came back DISCARD with file:line proof (work-log@a791691). everest-forms: six independent checks, no unauth arbitrary write. loginpress: no nopriv handler ever fires. Dense CVE history (QSM, YOP Poll, kk Star Ratings) means farmed ground - every scanner and researcher has mined them.
2. "CWE-434 upload is the top band": contradicted by the only deep read. The mature upload path (everest-forms upload abstract) is defended five separate ways: extension blacklist (class-evf-form-fields-upload.php:24), wp_check_filetype_and_ext (:450), randomised filename (:567), htaccess-protected tmp dir (:578), nonce consumption (class-evf-form-task.php:171). Upload paths in mature plugins are the MOST defended code they ship.
3. The young-plugin signal inverts the thesis: the discriminator is not category but AGE - recent install-threshold crossing + zero CVE history = least-audited. What radar got right: unauthenticated entry as the eligibility filter (matches buyer scope).

## Could not verify
- Whether private vulnerability reporting is enabled on BerriAI/litellm and modelcontextprotocol/servers (Security tab needs a browser check, 1 minute).
- Wordfence exact triage-to-publication times for December (historical pattern; no SLA).
- Whether valid but below-payout-threshold WP reports still receive a CVE (program page implies yes; "out-of-scope rejected" vs "below threshold" distinction unverified).
- Turnaround on Patchstack mVDP after the Dec 9 ban lift.

## Gate fit
Nothing here requires signing into anyone else's account (Wordfence researcher and GitHub accounts are his own). No money, no registration beyond existing accounts, no third-party live testing in the hunt phase (public data + local labs only). Every route stops at USER_GO_REQUIRED before any submission, per the state machine.
