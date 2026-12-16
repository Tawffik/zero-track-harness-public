# Passive GitHub exposure runs (October 2026)

Output of passive GitHub credential-exposure reviews. **Metadata only**: repository, path and the indicator that made a
file worth a look. No secret values are stored here.

## The source's own rules, carried over

- Never commit raw credentials, tokens or working links to someone else's file.
- The report names third-party repositories. Do not redistribute it and do not use it to reach anyone's systems. Any
  verification stays inside an authorized scope: the owner's own assets, or a programme's published rules.
- Keep it private.

## Contents

| File | What it is |
| --- | --- |
| `README-source.md` | the archive's own README, as written |
| `GitHub_Credential_Exposure_Full_Report.md` | the report: method notes and 188 high-priority results |
| `P1_High_Priority_Findings.csv` | the same 188 rows ranked, with heuristic score and triage reasons |
| `passive_github_exposure_v5_any_target.txt`, `passive_github_exposure_v5_capital_com.txt` | the query scripts used |

## Binaries kept in the source repo

The three run archives are 10 MB of zip and hold the same metadata in machine form. They stay in
`Tawffik/dorking-results-`; recorded here by hash so a copy can be verified if one is ever needed.

| Archive | SHA-256 |
| --- | --- |
| `github_exposure_review_20261018_000439.zip` | `0117e0be84070842882eda8c98f6a9f968a0d38af060f09d2fdc218b2be12445` |
| `run_20261017T213653Z.zip` | `4f163dd0574fd1654c9026527550f53631290a7e8d5b2e931325493b5242ea75` |
| `shopify_passive_exposure_v7_2.zip` | `de12469250ccc7a9aa2360963d892dcf07b4d0dc8ccc264232bd230ef06f9c4a` |
