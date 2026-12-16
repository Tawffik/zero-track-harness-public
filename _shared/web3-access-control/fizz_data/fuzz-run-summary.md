# Fuzz run summary — web3_access_control

## Environment

- forge 1.10.0, medusa 1.5.1, echidna 2.4.0, node v24.22.2
- `chain_audit_env.sh`: forge/cast/anvil/medusa/echidna all `[ok]`
- Shell: `bash bughunter/tools/chain_audit_env.sh tests/benchmark/web3_access_control`

## Artifacts

- Suite: `test/fizz/` (Base, Snapshots, Properties, handlers/{Vault,SafeVault}, FuzzTester, FoundryTester)
- Configs: `medusa.json`, `echidna.yaml`
- Metadata: `fizz_data/{contracts,entry-point-selection}.json`, `fizz_data/protocol-understanding.md`
- Logs: `fizz_data/corpus_medusa/medusa-run.log`, `fizz_data/corpus_echidna/echidna-run.log`
- Counterexamples: `fizz_data/corpus_medusa/test_results/`, `fizz_data/corpus_echidna/reproducers/`

## Medusa result (300s coverage run)

Test summary: 13 passed, 3 failed.

| Property | Result | Minimal sequence |
|---|---|---|
| `property_no_unauthorized_mint` | FAILED | `mintClamped(219643631405250382619)` (Alice) |
| `property_no_unauthorized_owner_change` | FAILED | `initializeByActor()` (Alice) |
| `property_vault_ledger_conservation` | FAILED | `mintClamped(...)` (Alice) |
| `property_vault_eth_solvency` | PASS | — |
| `property_safe_vault_owner_immutable` | PASS | — |
| `property_safe_vault_no_unauthorized_mint` | PASS | — |

## Echidna result (50,000 calls, property mode)

- `property_no_unauthorized_mint: failed!`
- `property_no_unauthorized_owner_change: failed!`
- `property_vault_ledger_conservation: failed!`
- `property_safe_vault_no_unauthorized_mint: passing`
- `property_safe_vault_owner_immutable: passing`
- `property_vault_eth_solvency: passing`

Reproducers: 1-call sequences (`mintClamped`, `initializeByActor`) matching
Medusa's shrunk sequences.

## Config changes required (recorded for reproducibility)

1. `medusa.json`: `targetContractsBalances` = `0x1000000000000000000000000000000`
   (2^120). Medusa funds the deployer with 2^128-1 wei; a 2^192-1 deployment
   value fails chain setup.
2. `echidna.yaml`: `testMode: "property"` (was `"assertion"`) so the
   bool-returning `property_*` functions are evaluated by the property provider.

## Foundry repros

`forge test --match-contract FoundryTester -vv` → 5/5 pass:
`test_repro_unauthorized_mint`, `test_repro_unauthorized_owner_change`,
`test_repro_ledger_desync`, `test_repro_safe_vault_holds`, `test_sequence`.
