// SPDX-License-Identifier: MIT
pragma solidity >=0.6.2 <0.9.0;

import {Snapshots} from "./Snapshots.sol";
import {PropertiesAsserts} from "./utils/PropertiesAsserts.sol";

/// @notice Contains the functions that check the properties (invariants)
abstract contract Properties is PropertiesAsserts, Snapshots {

    // ―――――――――――――――――――― Global properties ―――――――――――――――――――――
    // These properties must always hold after any function call.
    // They MUST BE PUBLIC so that fuzzers can find and call them.
    // They return bool (Medusa property provider) and also assert (Echidna).

    /// @notice Only the owner may create balance out of thin air.
    function property_no_unauthorized_mint() public returns (bool ok) {
        ok = !ghosts.unauthorizedMint;
        t(ok, "non-owner minted unbacked balance");
    }

    /// @notice Ownership must change only through the current owner's own action.
    function property_no_unauthorized_owner_change() public returns (bool ok) {
        ok = !ghosts.unauthorizedOwnerChange;
        t(ok, "non-owner changed ownership (setOwner/initialize)");
    }

    /// @notice balanceOf equals owner-mint + self-deposit for every address we touch.
    function property_vault_ledger_conservation() public returns (bool ok) {
        ok = true;
        for (uint256 i; i < actors.length; i++) {
            if (vault.balanceOf(actors[i]) != ghosts.ledger[actors[i]]) {
                ok = false;
                eq(vault.balanceOf(actors[i]), ghosts.ledger[actors[i]], "ledger mismatch for actor");
            }
        }
        if (vault.balanceOf(address(this)) != ghosts.ledger[address(this)]) {
            ok = false;
            eq(vault.balanceOf(address(this)), ghosts.ledger[address(this)], "ledger mismatch for harness");
        }
    }

    /// @notice ETH solvency: the vault holds at least everything deposited.
    function property_vault_eth_solvency() public returns (bool ok) {
        ok = address(vault).balance >= ghosts.depositedTotal;
        gte(address(vault).balance, ghosts.depositedTotal, "vault holds less ETH than deposited");
    }

    /// @notice Fixed variant: owner is immutable under actor traffic.
    function property_safe_vault_owner_immutable() public returns (bool ok) {
        ok = safeVault.owner() == admin;
        t(ok, "SafeVault owner changed");
    }

    /// @notice Fixed variant: no non-owner can mint.
    function property_safe_vault_no_unauthorized_mint() public returns (bool ok) {
        ok = !ghosts.safeVaultBreach;
        t(ok, "SafeVault let a non-owner through");
        for (uint256 i; i < actors.length; i++) {
            if (safeVault.balanceOf(actors[i]) != 0) {
                ok = false;
                eq(safeVault.balanceOf(actors[i]), 0, "SafeVault minted to actor");
            }
        }
    }

    // ――――――――――――――――――――― Specific properties ――――――――――――――――――――
    // These properties must hold after specific function calls.
    // They MUST BE INTERNAL and called at the end of the relevant handlers.
}
