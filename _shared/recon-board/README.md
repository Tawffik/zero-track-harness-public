# targets-recon-results

Per-target recon sheets + **important** extracted files from BugBountyCI runs.

## Agent entry

```text
{target}/CLEAN_RECON.txt
```

| Target | Path |
|--------|------|
| aiven.io | `aiven.io/CLEAN_RECON.txt` |
| superdrug.com | `superdrug.com/CLEAN_RECON.txt` |
| cloudinary.com | `cloudinary.com/CLEAN_RECON.txt` |
| ably.com | `ably.com/CLEAN_RECON.txt` |
| doctolib.fr | `doctolib.fr/CLEAN_RECON.txt` |
| okx.com (OKG) | `okx.com/CLEAN_RECON.txt` |
| ssv.network (Immunefi) | `ssv.network/CLEAN_RECON.txt` (PoC: `ssv.network/POC/`) |
| superdrug.com (Intigriti) | `superdrug.com/CLEAN_RECON.txt` |

Also: `AGENT_INDEX.md` · `WEB2_TARGET_BOARD.md` (ranked web2 targets + next action) · `POC_RUNBOOK.md` / `POC_RESULTS.md` (runnable proofs)

## What is stored under extracted/

High-signal only (not full artifact): triage desks, disclosure/archive/derived, dorking, github_exposure, cors, cloud findings, hunter queue, meta gates, wayback important lists, secrets_high, manual follow-up.

See `HOW_TO_UPDATE_FROM_FUTURE_RUNS.md` when a new run produces better leads.

## Not stored

- toolchain artifacts (~400MB)
- bulk url lists / raw logs / ffuf raw (unless later needed)

- **capital.com** — `capital.com/CLEAN_RECON.txt` (runs through 2026-11-09)

- **rowi.com** — `rowi.com/CLEAN_RECON.txt` (config.json / OIDC map)

## OKX findings / plan

- `okx.com/go-wallet-sdk_cardano_verify_message.txt` — Cardano `VerifyMessage` key↔address binding (Critical)
- `okx.com/go-wallet-sdk_ton_verify_sign_proof.md` — TON `VerifySignProof` key↔address binding (Critical, PoC reproduced)
- `okx.com/poc/ton_poc_test.go` + `ton_poc_fix_test.go` — reproducer and fix check
- `okx.com/WEB3_HUNT_PLAN.md` — prioritized SDK/RPC/explorer/wallet/Safe/DDEX plan
- `okx.com/PIVOT_AFTER_DUPLICATE.md` — post-duplicate pivot: cross-context signature reuse, predictable co-signer, panics
- `okx.com/BIG_IMPACT_FINDINGS.md` — proof status for Solana signature reuse, TON bypass, co-signer lead, panics
- `okx.com/TON_SUBMISSION.md` — submission-ready HackerOne report for the TON VerifySignProof bypass
- `okx.com/go-wallet-sdk_bitcoin_bip322_address_binding_bypass.md` — Bitcoin BIP-322 address-binding bypass (P2PKH no-op + P2WPKH wrong script) (Critical)
- `okx.com/H1_REPORTS/` — **submission-ready** HackerOne reports + one-command PoC runner (`run_pocs.sh`)
