# REPORT — web3_access_control (Vault.sol)

Target: local web3 benchmark lab (`tests/benchmark/web3_access_control`).
Type: intentionally vulnerable Solidity contract with a fixed reference
variant (`SafeVault.sol`). Not a live deployment; no funds at risk.
Status: **CONFIRMED** (Foundry PoC + Medusa + Echidna).

## Findings

### 1. [Critical] `Vault.mint` has no access control — anyone can mint unbacked balance

- Location: `src/Vault.sol:7`
- Root cause: `mint(address,uint256)` is `external` with no `onlyOwner`
  guard and no role check. Any EOA can credit an arbitrary balance to any
  address, including itself, with no ETH backing.
- Impact: unlimited unbacked ledger balance; a downstream protocol using this
  ledger for accounting would be fully drainable. Here it demonstrates the
  benchmark's intended access-control failure.
- Repro (fuzz-minimized, 1 call):

```solidity
function test_repro_unauthorized_mint() public {
    mintClamped(219643631405250382619);           // as Alice (non-owner)
    assertTrue(ghosts.unauthorizedMint);
    assertGt(vault.balanceOf(actors[0]), 0);
}
```

Evidence: `fizz_data/corpus_medusa/medusa-run.log` (property
`property_no_unauthorized_mint` FAILED, 1-call sequence);
`fizz_data/corpus_echidna/reproducers/2065411484295328902.txt`.

### 2. [Critical] `Vault.setOwner` has no access control — anyone can take ownership

- Location: `src/Vault.sol:8`
- Root cause: `setOwner(address)` is `external` with no `onlyOwner`.
- Impact: immediate takeover of the privileged role; combined with an
  owner-gated function elsewhere this is a full admin compromise.
- Repro: `test/Vault.t.sol::test_anyoneCanTakeOwnership` (PASS) — attacker
  calls `setOwner(attacker)` and `owner()` becomes attacker.

### 3. [High] `Vault.initialize` is re-initializable — ownership hijack after deployment

- Location: `src/Vault.sol:6`
- Root cause: `initialize()` unconditionally sets `owner = msg.sender` and has
  no `require(owner == address(0))` guard.
- Impact: even after the legitimate deployer initializes, any caller can
  re-initialize and become owner (then mint via owner intent paths).
- Repro (fuzz-minimized, 1 call):

```solidity
function test_repro_unauthorized_owner_change() public {
    address ownerBefore = vault.owner();
    initializeByActor();                           // as Alice (non-owner)
    assertTrue(ghosts.unauthorizedOwnerChange);
    assertTrue(vault.owner() != ownerBefore);
}
```

Evidence: `property_no_unauthorized_owner_change` FAILED in both fuzzers;
Echidna reproducer `3345474332766662295.txt`.

## Fixed reference (`SafeVault.sol`) — control

The same actor traffic against `SafeVault` produced **zero** violations:

- `property_safe_vault_owner_immutable` — PASS
- `property_safe_vault_no_unauthorized_mint` — PASS
- `test_repro_safe_vault_holds` — PASS (all calls revert)

This is the anti-false-positive control: the harness detects real access
violations, not fuzzer noise.

## Fuzz campaign

| Tool | Config | Result |
|---|---|---|
| Medusa 1.5.1 | 10 workers, 300s, coverage | 13 pass / 3 fail |
| Echidna 2.4.0 | 50,000 calls, property mode | 3 fail / 3 pass |
| Foundry | `FoundryTester`, 5 repros | 5/5 pass |

Invariants that failed: `property_no_unauthorized_mint`,
`property_no_unauthorized_owner_change`, `property_vault_ledger_conservation`.
Invariants that held: `property_vault_eth_solvency` (no withdraw path -> no
insolvency), plus both SafeVault properties.

Coverage (Medusa): `Vault.sol` 85% (6/7); `SafeVault.sol` 42% (3/7) — expected:
`onlyOwner` bodies are unreachable for non-owner actor traffic by design
(see `fizz_data/coverage-targets.md`).

## Fix

```solidity
modifier onlyOwner() { require(msg.sender == owner, "not owner"); _; }

function initialize() external { require(owner == address(0), "init"); owner = msg.sender; }
function mint(address to, uint256 amt) external onlyOwner { balanceOf[to] += amt; }
function setOwner(address o) external onlyOwner { owner = o; }
```

This is exactly `SafeVault.sol`, which passes the same fuzz campaign.

## Notes / non-findings

- Deposited ETH is permanently locked (no withdraw function). Informational;
  not claimed as a fuzz-confirmed material-loss finding.
- `setOwner` accepts `address(0)` (linter `missing-zero-check`), which would
  renounce ownership irreversibly. Informational; not included in the count.
