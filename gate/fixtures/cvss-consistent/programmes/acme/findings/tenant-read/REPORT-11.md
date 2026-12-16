# [HIGH] Cross-tenant read of tenant settings

## Overview
An authenticated tenant administrator can read another tenant's settings by supplying a foreign `tenant_id` to `GET /api/v1/settings`, which the handler never binds to the caller's tenant.

## Impact
High. Vector CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N (7.5). Any tenant administrator can read another organisation's settings, including integration endpoints and secret names, which is the first hop of a cross-tenant data breach.

## Measured impact
3 of 20 payload variants returned another tenant's settings (15%), executed live against the staging tenant pair on 2026-12-14; the defence that blocked the other 17 was the `X-Tenant` header check, which covers the mutating routes only.

## Affected scope
`GET /api/v1/settings` on acme-cloud v2.4.1, parameter `tenant_id`; every tenant with more than one organisation.

## Reproduction steps
1. Authenticate as a tenant administrator of tenant A and keep the session cookie.
2. Request `GET /api/v1/settings?tenant_id=B` with that cookie.
3. Read the response body: tenant B's settings, including `smtp_host`.

## Evidence
The response for tenant B, verbatim:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"tenant_id":"B","smtp_host":"smtp.b.example"}
```

## PoC
```bash
curl -s -b "session=$A" "https://cloud.example/api/v1/settings?tenant_id=B" | jq .smtp_host
```

## Root cause analysis
`settingsHandler` reads `tenant_id` from the query string and passes it to the store without comparing it to the tenant on the session.

## Remediation
- Bind the tenant from the session, never from the query string: `tenant := session.TenantID`.
- Add a regression test that requests tenant B's settings with tenant A's session and expects 404.
