# PoC runbook — one command per confirmed bug, expected output, business impact

Run everything from the repository root. Results are written to
`/tmp/bughunter-poc-results/` and printed as **PASS / FAIL / SKIP**.

## Fast run (OAuth + Superdrug, ~10s)

```bash
./run_all_pocs.sh --light
```

## Full run (adds MCP RCE, Bitcoin, SSV; needs Docker/Go/Forge)

```bash
./run_all_pocs.sh
```

---

## 1. Aiven OAuth code interception — High 8.1

```bash
bash aiven.io/poc/oauth_chain_poc.sh --token-check
```

**PASS if output contains:** `CONFIRMED: attacker redirect_uri was accepted`
and `HTTP/2 307`.

**What it proves:** the public client secret and arbitrary `redirect_uri`
accepted/stored in the signed session; the token endpoint rejects a fake code.

**Business impact:** an attacker can intercept an Aiven employee’s admin-api
authorization code and obtain a backoffice session for credits, invoices,
customer suspension, and NetSuite/Salesforce exports. Final Okta victim hop is
not executed.

## 2. Superdrug Video GP exposure — Medium 5.3

```bash
bash superdrug.com/poc/videogp_poc.sh
```

**PASS if output contains:** `CONFIRMED: unauthenticated tenant + live schedule access`
and `summary rows: > 0`.

**What it proves:** no-auth access to the multi-tenant registry (Axa,
Superdrug) and the live appointment schedule.

**Business impact:** competitor/insider can enumerate partner relationships and
monitor real GP booking activity; no patient PII observed.

## 3. Aiven MCP → PostgreSQL RCE primitive — High/Critical conditional

```bash
bash aiven.io/poc/mcp_rce_poc.sh
```

**PASS if output contains:** `CONFIRMED: COPY ... TO PROGRAM executed` and
`/tmp/pwned_by_copy`.

**What it proves:** the write guard accepts `CopyStmt` and superuser role
changes; a local PostgreSQL executes a shell command.

**Business impact:** if the Aiven PG Editor role has
`pg_execute_server_program`/superuser or `CREATEROLE`, an attacker controlling
the agent can run commands on the database host, exfiltrate customer data, or
escalate to superuser. Production role not executed.

## 4. OKX Bitcoin BIP-322 Taproot — Critical 9.1

```bash
./run_all_pocs.sh --only bitcoin
```

**PASS if output contains:** `CONFIRMED: attacker key verified for victim P2TR address`
and `verify err: <nil>`.

**Business impact:** any dApp/backend using `VerifySimpleForBip0322` for
Taproot ownership can be impersonated: sign-in, session/token issuance,
withdrawal authorization.

## 5. SSV partial-removal vUnits — Critical accounting, **known issue**

```bash
./run_all_pocs.sh --only ssv
```

**PASS if output contains:** `4 passed` and the phantom vUnits line.

**Business impact:** operator/DAO vUnits inflated after partial removal +
migration; phantom operator earnings/insolvency. **Immunefi Known Issues
6a/6e — do not submit.**

---

## Notes

- The runner skips a PoC with a clear reason if `curl`, `python3`, `go`,
  `forge`, `docker`, or `npm` is missing.
- No production Aiven admin API call, employee login, customer data, or
  credential use is performed.
- The OAuth and MCP results are primitives; their final victim/role hop is
  explicitly **NOT EXECUTED**. Do not upgrade them to Critical without that hop.
