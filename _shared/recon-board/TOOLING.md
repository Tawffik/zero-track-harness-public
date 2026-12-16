# Web3 tooling available to recon agents

The toolkit lives at `Tawffik/Agentic-Bug-Hunter` (pushed 2026-11-20, commit
`8fb45ba`). This repo keeps per-target recon sheets and hunt evidence.

## New capabilities tied to the 2026-11-20 SSV work

| Capability | Command / path |
|---|---|
| Stateful fuzz suite (Echidna/Medusa/Foundry) | `/web3-fuzz <project>` · `skills/web3-fuzz/` |
| Payable-multicall / msg.value + L2 hazard scan | `python3 bughunter/tools/web3_evm_hazard_scan.py <project>` |
| DeFiHackLabs PoC search | `bash bughunter/tools/defi_hack_search.sh <term>` (set `DEFI_HACKLABS_DIR`) |
| Multichain toolchain detection | `bash bughunter/tools/chain_audit_env.sh <project>` |
| Pre-audit git risk | `python3 bughunter/tools/xray_git_security.py --repo <repo>` |
| Solodit precedent MCP | `claudit` + `SOLODIT_API_KEY` |
| Structured EVM MCP | `evm-agent-toolkit` (source build) |

Install: `./install_tools.sh --with-web3` from the toolkit repo.

## SSV result

- `ssv.network/FINDINGS.md` H1b: partial validator removal before migration
  inflates `operatorEthVUnits` / `daoTotalEthVUnits`; confirmed with a 4/4
  Foundry PoC.
- **Do not submit:** matches Immunefi Known Issues 6a/6e.
- PoC: `ssv.network/POC/`.
