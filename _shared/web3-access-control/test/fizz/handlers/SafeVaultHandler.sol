// SPDX-License-Identifier: MIT
pragma solidity >=0.6.2 <0.9.0;

import "../Base.sol";
import {Properties} from "../Properties.sol";

/// @notice Handles the interaction with SafeVault (fixed reference variant).
///         All non-owner calls are expected to revert; a success is a breach.
abstract contract SafeVaultHandler is Properties {

    // ―――――――――――――――――――――――― Unclamped ―――――――――――――――――――――――――

    function safeMint(uint256 amt) public asActor {
        amt = clampBetween(amt, 0, 1_000 ether);

        try safeVault.mint(actor, amt) {
            // onlyOwner should have blocked this.
            ghosts.safeVaultBreach = true;
        } catch {}
    }

    function safeSetOwner(address newOwner) public asActor {
        newOwner = toActor(newOwner);

        try safeVault.setOwner(newOwner) {
            ghosts.safeVaultBreach = true;
        } catch {}
    }

    function safeInitialize() public asActor {
        try safeVault.initialize() {
            ghosts.safeVaultBreach = true;
        } catch {}
    }
}
