# Coverage targets — web3_access_control

Campaign: Medusa 1.5.1 (300s, 10 workers, coverage-enabled) + Echidna 2.4.0
(50,000 calls, property mode).

## src/ coverage (Medusa, line coverage)

| File | Coverage | Target | Status |
|---|---|---|---|
| `Vault.sol` | 85% (6/7) | 80% | MET |
| `SafeVault.sol` | 42% (3/7) | 60% (access-control) | MISS — explained |

### SafeVault.sol miss — skip reason (not a gap in the vulnerable target)

`SafeVault` is the fixed reference variant. Its privileged bodies
(`mint`, `setOwner`) are guarded by `onlyOwner`; every handler call is made by
a non-owner actor, so the `require(msg.sender == owner)` branch reverts and the
guarded body lines are unreachable **by design**. The 3/7 covered lines are the
function entries plus the `onlyOwner` check itself. Raising coverage would
require adding owner-only handler calls, which adds no signal: the invariant
"non-owner traffic cannot mutate SafeVault" is exactly what passed.

Echidna corroborates the reachable surface: 5,584 unique instructions,
4 contracts, corpus seeds `depositClamped`, `mintClamped`, `safeSetOwner`,
`setCurrentActor`.

## Reachability of violations

| Violation | Seen by Medusa | Seen by Echidna | Corpus proof |
|---|---|---|---|
| `property_no_unauthorized_mint` | yes (1 call) | yes (1 call, amt=0) | reproducers/2065…, 7362… |
| `property_no_unauthorized_owner_change` | yes (1 call) | yes (1 call) | reproducers/3345… |
| `property_vault_ledger_conservation` | yes (1 call) | yes | medusa test_results |

Zero-violation properties (both fuzzers): `property_safe_vault_no_unauthorized_mint`,
`property_safe_vault_owner_immutable`, `property_vault_eth_solvency`.
