# PoC results — latest full run

Date: 2026-11-20  
Runner: `./run_all_pocs.sh`  
Artifacts: `/tmp/bughunter-poc-results/`

| PoC | Result | Proof |
|---|---|---|
| Aiven OAuth code interception | **PASS** | `307` + attacker `redirect_uri` stored in signed session; token endpoint `400` |
| Superdrug Video GP exposure | **PASS** | `200` Axa/Superdrug tenants; live appointment summary |
| Aiven MCP → PostgreSQL RCE | **PASS** | `CopyStmt` accepted; `/tmp/pwned_by_copy` created by `COPY ... TO PROGRAM` |
| OKX Bitcoin BIP-322 Taproot | **PASS** | `CONFIRMED: attacker key verified for victim P2TR address` |
| SSV partial-removal vUnits | **PASS** | `4 passed`; phantom vUnits confirmed (Known Issue 6a/6e — do not submit) |

## Reproduce

```bash
./run_all_pocs.sh --light   # OAuth + Superdrug
./run_all_pocs.sh           # all five (Docker/Go/Forge/npm)
```

See `POC_RUNBOOK.md` for per-bug commands, pass criteria, and business impact.

## Status

- **Fully proven, victim-free:** Superdrug (Medium 5.3).
- **Fully proven SDK Critical:** OKX Bitcoin BIP-322 Taproot (9.1).
- **Confirmed primitives, one production hop missing:** Aiven OAuth (High 8.1) and Aiven MCP RCE (High/Critical conditional).
- **Known issue:** SSV (Immunefi 6a/6e).
