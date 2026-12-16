# dorking-results-

Output of a passive GitHub credential-exposure review run in October 2026. It is **metadata only**:
repository, path and the indicator that made a file worth a look. No secret values are stored here.

## Status

Archive, last updated 2026-10-18. Not maintained; kept because the runs are expensive to repeat.

## Contents

- `GitHub_Credential_Exposure_Full_Report.md` - Arabic report: summary, method notes, 188 high-priority results.
- `P1_High_Priority_Findings.csv` - the same 188 rows ranked, with the heuristic score and triage reasons.
- `github_exposure_review_20261018_000439.zip` - the full run: findings.json, findings.csv, report.md, query coverage.
- `run_20261017T213653Z.zip` - an earlier combined run with its review queue and query logs.
- `shopify_passive_exposure_v7_2.zip` - Shopify-specific candidate run (candidates, third-party leads).
- `passive_github_exposure_v5_*.txt` - the query scripts used for the runs.

## Rules for this repo

- Metadata only. Never commit raw credentials, tokens or working links to someone else's file.
- The report names third-party repositories and suggests some may leak credentials. Do not redistribute
  it, and do not use it to reach anyone's systems. Any verification stays inside an authorized scope:
  the owner's own assets, or a program's published rules.
- Keep the repo private.

## Next steps

- If a run is repeated, add a new dated folder rather than editing the old one.
- Fold anything actually confirmed into the proper findings track; this repo stays a raw archive.
