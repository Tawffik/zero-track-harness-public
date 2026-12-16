// SPDX-License-Identifier: MIT
pragma solidity >=0.6.2 <0.9.0;

import "../Base.sol";
import {Properties} from "../Properties.sol";

/// @notice Handles the interaction with Vault (vulnerable baseline)
abstract contract VaultHandler is Properties {

    // ――――――――――――――――――――――――― Clamped ――――――――――――――――――――――――――

    /// @notice Non-owner mint attempt. On Vault this always succeeds.
    function mintClamped(uint256 amt) public asActor {
        amt = clampBetween(amt, 0, 1_000 ether);

        address ownerBefore = vault.owner();
        vault.mint(actor, amt);

        if (ownerBefore != actor) {
            // Access-control invariant broken: balance created by a non-owner.
            ghosts.unauthorizedMint = true;
        } else {
            ghosts.ledger[actor] += amt;
        }
    }

    /// @notice Non-owner setOwner attempt. On Vault this always succeeds.
    function setOwnerClamped(address newOwner) public asActor {
        newOwner = toActor(newOwner);

        address ownerBefore = vault.owner();
        snapshotBefore();
        vault.setOwner(newOwner);
        snapshotAfter();

        if (ownerBefore != actor && vault.owner() != ownerBefore) {
            // Ownership changed without the owner's authorization.
            ghosts.unauthorizedOwnerChange = true;
        }
    }

    /// @notice Re-initialization attempt by a non-owner.
    function initializeByActor() public asActor {
        address ownerBefore = vault.owner();
        vault.initialize();

        if (ownerBefore != actor && vault.owner() != ownerBefore) {
            ghosts.unauthorizedOwnerChange = true;
        }
    }

    /// @notice Deposit from the harness contract itself (has native balance).
    function depositClamped(uint256 amt) public {
        amt = clampBetween(amt, 0, 100 ether);

        vault.deposit{value: amt}();
        ghosts.ledger[address(this)] += amt;
        ghosts.depositedTotal += amt;
    }

    // ―――――――――――――――――――――――― Unclamped ―――――――――――――――――――――――――
}
