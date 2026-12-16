# Protocol Understanding — web3_access_control

## Scope

| Contract | Role | Deployment |
|---|---|---|
| `src/Vault.sol` | Vulnerable baseline vault | Deployed fresh in each test |
| `src/SafeVault.sol` | Fixed reference variant (`onlyOwner` + init guard) | Comparison only |

## Deployment / init flow

1. `new Vault()` — no constructor args, no constructor writes.
2. `initialize()` is **callable by anyone, any number of times**, and unconditionally sets `owner = msg.sender`.
3. `SafeVault.initialize()` guards with `require(owner == address(0))`.

## Actors / roles

| Actor | Capabilities (Vault) |
|---|---|
| Any EOA | `initialize()`, `mint(to, amt)`, `setOwner(o)`, `deposit()` |
| `owner` (nominal) | Intended privileged actor for `mint`/`setOwner`, but no code enforces it |

## Entry points

- `initialize()` — external, one-time bootstrap *by intent*, unguarded in `Vault`.
- `mint(address,uint256)` — external, privileged by intent, unguarded in `Vault`.
- `setOwner(address)` — external, privileged by intent, unguarded in `Vault`.
- `deposit()` — payable, credits `balanceOf[msg.sender] += msg.value`.

## Value flow / accounting

- `balanceOf[to]` is an unbacked ledger: `mint` writes it without ETH backing; `deposit` writes it with ETH.
- No `totalSupply`, no withdraw path, no share math.
- ETH can accumulate via `deposit()` with **no way to withdraw** (funds stuck).

## Candidate invariants

1. **Access conservation** — after any sequence of non-owner calls, `owner` is unchanged and `balanceOf` of non-owner accounts is not minted.
2. **Ownership permanence** — once initialized, `owner` changes only via `owner`'s own action.
3. **ETH solvency** — `address(this).balance >= sum(deposited ETH)` (vacuously true; no withdraw).
4. **Ledger integrity** — `balanceOf[a]` only increases by `a`-initiated `deposit` or owner `mint`.

## Expected findings

- ACCESS-CONTROL-01/02 (already CONFIRMED by `test/Vault.t.sol`).
- INV-OWNER: fuzzer should find a permissionless `setOwner` sequence trivially.
- ETH lock: deposits are unrecoverable (informational).
