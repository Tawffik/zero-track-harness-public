# floor.py - the duplicate floor, one command per target

Run it before any code read, on every target a lane is about to choose.

    python3 floor.py <target>                      # probes PyPI, npm, Go, crates.io, ...
    python3 floor.py pghoard --repo aiven/pghoard  # + the repo's own advisories, which OSV omits
    python3 floor.py litellm --page https://security.litellm.ai/
    python3 floor.py klaw --repo aiven/klaw --focus "auth,bypass,tenant"

Stdlib only. No install, no token, no state. Markdown to stdout, so a lane can drop it
straight into `programmes/<target>/DUPLICATE-FLOOR-<date>.md`.

## What it does

1. OSV, every ecosystem until one answers, following `next_page_token` so a floor is never half-read.
1b. With `--repo`, the repository's own advisories at `GET /repos/{owner}/{repo}/security-advisories`.
   **This is not optional for a GitHub project.** Repository-level advisories are not mirrored into
   OSV or into the global `/advisories/{id}` endpoint, so OSV alone reports a clean floor that omits
   them. On 2026-12-12 that made six real Aiven IDs read as invented: all six 404 on OSV and on the
   global endpoint, and all six resolve on the scoped one. The tool marks each one
   "repository-level, not in OSV".
2. Dedupes by shared id/alias: OSV indexes one advisory as PYSEC + GHSA + CVE, and a raw row count
   overstates the floor by roughly 2x. litellm is 85 rows, 45 distinct advisories.
3. Ranks classes by density.
4. Picks the advisory closest to the `--focus` boundary and **quotes** it: id, date, summary, and its
   own impact paragraph. A count is not a floor; a lane needs the sentence a candidate must differ from.
5. Tries to read the programme page and says which of three states it got: `read` (with the byte and
   character count), `empty` (200 but client-side rendered, therefore NOT READ), `unreachable`.
   A floor computed from a page nobody read is the failure this exists to prevent.
6. Verdict: `clean` / `thin` / `worked` / `mined`, and what a candidate would have to distinguish itself from.
7. When OSV has nothing, it checks the registries before calling it clean: a typo and a clean project
   look identical in OSV, and the tool says which one it is looking at.

## Exit codes

| 0 | report produced |
| 2 | OSV never answered - no floor is reported, because a source that did not answer is not a measurement |
| 3 | no advisories (report still produced, with the registry check) |

## What it does not do

- It does not read code. A floor is prior art: HEAD may carry the fix a release does not.
- It does not verify the band unless the page was actually read.
- It does not see unpublished fixes, reports closed as informational, or a repo's private security tab.

## Calibration, from the four floors read by hand today

| target | rows | distinct | verdict | matches the hand read |
| --- | --- | --- | --- | --- |
| litellm | 85 | 45 | mined | yes |
| pghoard (with `--repo`) | 4 + 3 repo | 3 | worked | yes - the high one is the incomplete-fix follow-up |
| klaw (with `--repo`) | 0 + 3 repo | 3 | thin | yes - one high, three total |
| pghoard | 4 | 2 | thin | yes (traversal + debug-log password) |
| karapace | 0 | 0 | clean | yes |
| rohmu | 0 | 0 | clean | yes |
