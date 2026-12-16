# UA-ATTRIBUTION.md - which programmes state a user-agent rule, and did our traffic meet it

Written 2026-12-08 by the lifecycle lane at main's instruction (his message, 12:24:32). **Read-only: no target host was
touched for this file and no request was sent to any programme's asset.** Two Intigriti programme pages were fetched for
rule text; both returned their title only and no body, so nothing in this file rests on them.

The question it answers: if a browser page-context cannot carry a user-agent token, then every lane that worked from page
context with only the attribution header was working outside its programme's stated rule. Which programmes state such a
rule, what the exact words are, and what the traffic we recorded actually carried.

## 1. The structural fact this turns on

- **A page-context `fetch` cannot set `User-Agent`.** It is a forbidden header there. It can set `X-intigriti-Username`.
  `programmes/CAPABILITY-GAPS.md:62`: "an in-page `fetch` can set `X-Intigriti-Username` but `User-Agent` is a forbidden
  header there, so no UA token is possible".
- **A scripted client can.** The marker rides on the tool's own UA: `curl/8.5.0 intigriti`.
- **A browser context created with the programme's UA can, and the estate has already done it.** Superdrug row 35's
  20:36 re-run used a CDP client on the api origin with the UA token asserted and then **verified from the wire**
  (`Network.requestWillBeSentExtraInfo`): UA `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like
  Gecko) Chrome/131.0.0.0 Safari/537.36 intigriti-0xtefasoliman`, `x-intigriti-username: 0xtefasoliman` on every arm.
  That is a browser lane meeting the rule, with the evidence the rule needs. **This is the transport rule 1 points at.**
- **A browser session left at its default UA cannot.** That is the
  distinction the method file drew too broadly until this version (see §4). Measured 2026-12-08 12:22 on
  `app.theperfumeshop.com`, one request per arm, spaced, all with the attribution header: `curl/8.5.0 intigriti` -> `200`;
  `intigriti/1.0 (researcher 0xtefasoliman)` -> `403`; `Mozilla/5.0 ... Chrome/131 ... intigriti` -> `403`. The edge scores
  the client, not the marker. Citation: `_knowledge/METHOD.md` §"A refusal names its layer";
  `programmes/theperfumeshop/LIFECYCLE.md` row 3.

## 2. The table

One line per programme directory in `programmes/`. "UA rule in its own text" means a rule the programme's own files state,
not the platform's default. Where a programme states none, this line says so rather than assuming the Intigriti default.

| Programme | Platform as recorded | UA rule in its own text | Exact text and citation | Traffic recorded, and did it meet the text |
| --- | --- | --- | --- | --- |
| `superdrug` | Intigriti | **YES** | `00-brief/PROGRAMME.md:68` "User agent \| must contain `intigriti` (`*intigriti*`)"; `:70` "Request header \| `X-intigriti-Username: {Username}`"; `:72` "Our handle is `0xtefasoliman`. Every request from every lane carries the `intigriti` token in its User-Agent and this header". Restated `README.md:428` and `playbooks/spec-vs-behaviour.md:26-28` ("Those headers belong on every request, including the ones that will 401") | **MET on the scripted lanes, NOT MET on the browser lanes.** Scripted: `03-evidence/videogp-api-anonymous-surface.md:23`, `videogp-healthcare-matrix.md:5`, `finding-01/verification-2026-12-05.md:9` all carry `User-Agent: Mozilla/5.0 (compatible; intigriti-research-0xtefasoliman)`. Browser, page context: `05-lanes/xss-sinkmap-2026-12-07.md:150` records "header-only on the fetches and unattributed on the navigations, with no UA token anywhere"; `03-evidence/videogp-api-anonymous-surface.md:10` records that the required UA "cannot be set from a browser". Browser, CDP: **MET** - row 35's 20:36 re-run carries the marker on the wire with the header, verified per arm (see §1) |
| `theperfumeshop` | Intigriti (AS Watson) | **NO FILE, RULE ON THE PAGE** | No `00-brief`, no `SCOPE*.md`; the programme's own tree carries no rule text. Page read 2026-12-08 12:22, `https://app.intigriti.com/programs/aswatson/theperfumeshop/detail`: "Rules of engagement - @intigriti.me Required - User agent - *intigriti* - Automated tooling - max. 5 requests/sec - Request header - X-intigriti-Username: {Username}" | **NOT MET for rows 1-8 as worked, MET for the one scripted arm.** Rows were measured from browser page context on `https://app.theperfumeshop.com/` with `X-intigriti-Username` and the default browser UA. 2026-12-08 12:22: `curl/8.5.0 intigriti` -> 200, 101,396 B (met); browser arm 101,378 B (not met) |
| `marionnaud` | Intigriti (AS Watson) | **NO RULE TEXT HELD** | No `00-brief`, no `SCOPE*.md`. The programme page resolves (`https://app.intigriti.com/programs/aswatson/marionnaud/detail`, fetched 2026-12-08 12:27, title "Marionnaud - Bug Bounty Program - Intigriti") but renders client-side and returned no body, so no rule text was captured | **NOT MET if the family rule applies.** Its rows were worked from browser page context. Whether the AS Watson `*intigriti*` rule binds this programme is **not recorded in the estate** - the exclusion list is byte-identical across the three brands, which is suggestive and is not a rule text |
| `iciparisxl` | Intigriti (AS Watson) | **NO RULE TEXT HELD** | As above; page `https://app.intigriti.com/programs/aswatson/iciparisxl/detail` fetched 2026-12-08 12:27, title "ICI PARIS XL - Bug Bounty Program - Intigriti", no body returned | **NOT MET if the family rule applies**, same as Marionnaud |
| `aswatson` (umbrella evidence root) | Intigriti | **YES, inside its own evidence files** | `04-evidence/preprod-exposure-2026-12-07.md:49` quotes the rule: "`User agent: *intigriti*` token for automated tooling and a ceiling of 5 requests/second" | **NOT MET, and the lane recorded it itself.** `03-evidence/business-logic-money-2026-12-07.md:469-470`: "The policy records a required user-agent token for automated tooling. Every request in this file went out with the cloud browser's own Chrome user-agent, i.e. **without** any such token. That is recorded"; `04-evidence/preprod-exposure-2026-12-07.md:52` same; `04-evidence/04-evidence-subdomains-misconfig-2026-12-07.md:14` "GETs from the datacenter shell (curl, browser user-agent, no cookies, no credentials)" |
| `doctolib` | YesWeHack | **YES** | `READINESS.md:30` "Tooling: add `BugBounty/42 (YWH)` to the user agent. Max 10 requests per second. They block that agent if traffic hurts service." | **NOT RECORDED.** `READINESS.md` is preparation; no traffic against a doctolib host is recorded in the files read |
| `capital` | Intigriti | NO | `READINESS.md:17` "Intigriti account and an `@intigriti.me` address. Automated tooling max 10 requests per second." A rate, no user-agent text | Not recorded |
| `okx` | HackerOne | NO | `READINESS.md:24` "Use your HackerOne email address only. No web scanners that create heavy traffic. 5 requests per second at most. No DoS, social engineering, spam." | Not recorded |
| `cloudinary` | Bugcrowd | NO | `scope.md:45` "## Rules of engagement" names an `@bugcrowdninja` address and the submission's required contents; no user-agent text | Not recorded |
| `vinted` | Bugcrowd | NO | No user-agent rule in its files; the only "User-Agent" occurrences are `robots.txt` snippets and one census CSV | `notes/2026-12-06-new-asset-recon.md:9` "Client: `curl` from a Linux host, Chrome 131 user agent" - a browser string on a scripted client, with no rule to meet |
| `hookdeck` | not recorded in its files | NO | No user-agent or attribution text anywhere under `programmes/hookdeck/` | Shell `curl`, two files; no UA or header recorded. If its platform requires a token, nothing in the estate says so |
| `ably` | HackerOne | NO | No user-agent rule; the hits are `robots.txt` snippets in recon triage | Not recorded |
| `aiven` | Bugcrowd | NO | No user-agent rule; one recon note expects "user-agent" in an OOB callback log | Not recorded |
| `ankr` | not recorded | NO | No user-agent rule | Not recorded |
| `automattic` | HackerOne | NO | No user-agent rule | Not recorded |
| `bitwarden` | not recorded | NO | No user-agent rule | Not recorded |
| `gitlab` | HackerOne | NO | No user-agent rule | Not recorded |
| `google-vrp` | HackerOne | NO | No user-agent rule | Not recorded |
| `intigriti` | Intigriti | NO | No programme tree, no brief | Not recorded |
| `litellm` | HackerOne | NO | No user-agent rule | Not recorded |
| `make-com` | not recorded | NO | No user-agent rule | Not recorded |
| `mattermost` | Bugcrowd | NO | No user-agent rule | Not recorded |
| `mcp` | not recorded | NO | No brief held | Not recorded |
| `mcp-use` | not recorded | NO | No user-agent rule; static and local-lab only, "no hosted service was touched" (`STATE.md:23`) | None, by design |
| `rowi` | not recorded | NO | No user-agent rule; the hits are `robots.txt` snippets | Not recorded |
| `shopify` | HackerOne | NO | No user-agent rule | Not recorded |
| `ssv` | not recorded | NO | No user-agent rule | Not recorded |
| `temu` | HackerOne | NO | No user-agent rule | Not recorded |
| `tiktok` | HackerOne | NO | No user-agent rule | Not recorded |
| `vercel` | HackerOne | NO | No user-agent rule | Not recorded |
| `volkis` | Bugcrowd | NO | No user-agent rule | Not recorded |
| `wordpress-plugins` | not recorded | NO | No user-agent rule; the hits are plugin names in a census CSV | Not recorded |

## 3. The exposure, stated plainly

**Two programmes in the estate state a user-agent rule, and the estate has traffic recorded against both of them that
did not meet it.**

1. **Superdrug.** Its own brief requires the token on every request "including the ones that will 401". Its scripted
   harness meets that. Its browser lanes do not and cannot, and its own evidence files say so in three places. This is
   the programme whose rule is most explicit and it is the one where the gap is recorded most often.
2. **The three AS Watson brands.** The Perfume Shop's rows were all worked from page context under the default browser
   UA; the umbrella evidence root records the same for the Superdrug-side work. Marionnaud and ICI PARIS XL have the same
   traffic shape and no captured rule text, so their line is unresolved rather than clean.
3. **Doctolib states a different rule** - `BugBounty/42 (YWH)` in the UA - and no traffic is recorded against it, so
   nothing there is non-compliant yet. Any lane that goes there from a browser would be, by the same mechanism.

So main's premise holds: the exposure is estate-wide and it is not a Perfume Shop problem. It is also not uniform. On
Superdrug it is a rule the estate wrote down and then broke in browser lanes. On the three sibling brands it is a rule the
estate never wrote down at all, and only the Perfume Shop's page text is held verbatim.

**What is established, and it narrows the exposure.** A browser lane *can* meet a UA rule, and one already has: row 35's
CDP arms record the UA on the wire with the marker in it. So this is not "no browser work can comply". What is not
recorded is which context UA the *page-context* lanes were created with, and the three files that do say say the token
was absent. "Page context" in an evidence file therefore means **not recorded as compliant**, not proven default UA.

**The corrected headline.** The estate has a compliant browser transport and has used it once, on Superdrug's api host,
for one row. Every other browser lane in the AS Watson work predates it or did not use it. The gap is a practice that
was not carried across lanes, not a capability the estate lacks - which makes rule 1 executable today, and makes the
remedy a transport, not a decision.

## 4. Correction carried into the method file

`_knowledge/METHOD.md` v1.8 said "A browser session carries its own UA and cannot meet that rule at all". That is too
broad: a page-context `fetch` cannot set `User-Agent`, but a browser context created with the programme's UA can. v1.9
replaces the sentence and records this file as its evidence. Nothing else in v1.8 changes.

## 5. The two standing rules, effective 2026-12-08 12:33

Main's ruling (his message, 12:33:35), now in `_knowledge/METHOD.md` v1.10:

1. Where a programme states a user-agent rule, every browser context we create carries that UA in the programme's own
   wording. No more page-context work against a UA rule. Where the surface genuinely cannot set it, the row says "not
   recorded as compliant" and nothing stronger.
2. A programme that states a rule and has no traffic yet has it written where the first lane will read it. Doctolib:
   `READINESS.md` §3 and `STATE.md` §4 now carry `BugBounty/42 (YWH)` and the context requirement, and its compiled
   `LANE-BRIEF.md` carries the same line under "Rules the previous lane set".

Nothing in this file is retrofitted: the historical rows stand as recorded. The estate-wide question goes to the owner
through main, not from this lane.
