# AGENT_INDEX

Open one path per target:

- `ably.com/CLEAN_RECON.txt`
- `aiven.io/CLEAN_RECON.txt`
- `cloudinary.com/CLEAN_RECON.txt`
- `doctolib.fr/CLEAN_RECON.txt`
- `superdrug.com/CLEAN_RECON.txt`
- `okx.com/CLEAN_RECON.txt`

## capital.com
- Entry: `capital.com/CLEAN_RECON.txt`
- Runs: success 42581474855; scope-fail 42463780337, 42462642267

## rowi.com
- Entry: `rowi.com/CLEAN_RECON.txt`
- Run: 42608239730 success
- Lead: garant.rowi.com/config.json (Keycloak + T-Bank OIDC + guarantees API)

## superdrug.com (Intigriti)
- Entry: `superdrug.com/CLEAN_RECON.txt`
- Best hunt plan: `superdrug.com/BEST_HUNT.md`
- Primary report: `superdrug.com/REPORT_VIDEOGP_MULTITENANT.md`
- Submission checklist: `superdrug.com/SUBMISSION_NOTES.md`

## ssv.network (Immunefi)
- Entry: `ssv.network/CLEAN_RECON.txt`
- Plan: `ssv.network/HUNT_PLAN.md`
- Hypotheses/status: `ssv.network/FINDINGS.md`
- Repo/deployment pin: `ssv.network/REPO_PIN.txt`
- Confirmed accounting PoC (KNOWN ISSUE 6a/6e — do not submit): `ssv.network/POC/`

## okx.com (OKG)
- Entry: `okx.com/CLEAN_RECON.txt`
- Finding 1: `okx.com/go-wallet-sdk_cardano_verify_message.txt` (Cardano VerifyMessage, Critical)
- Finding 2: `okx.com/go-wallet-sdk_ton_verify_sign_proof.md` (TON VerifySignProof, Critical; PoC reproduced)
- Plan: `okx.com/WEB3_HUNT_PLAN.md`
- Duplicate pivot: `okx.com/PIVOT_AFTER_DUPLICATE.md`
- Big-impact proof status: `okx.com/BIG_IMPACT_FINDINGS.md`
- TON submission-ready report: `okx.com/TON_SUBMISSION.md`
- Bitcoin BIP-322 address-binding bypass (P2PKH/P2WPKH): `okx.com/go-wallet-sdk_bitcoin_bip322_address_binding_bypass.md`
- H1-ready reports + runner: `okx.com/H1_REPORTS/README.md`

## aiven.io (Bugcrowd)
- Entry: `aiven.io/CLEAN_RECON.txt`
- Hunt plan: `aiven.io/WEB2_HUNT_PLAN.md`
- Primary report: `aiven.io/REPORT_OAUTH_ADMIN_CHAIN.md`
- Evidence: `aiven.io/FINDING2_ADMIN_OAUTH.txt`, `aiven.io/FINDING2_CHAIN_ESCALATION.txt`
- MCP lead: `aiven.io/FINDING_MCP_BLOCKLIST_BYPASS.txt`
- Historical CVE/pattern review: `aiven.io/HISTORICAL_BUGS_REVIEW.md`
