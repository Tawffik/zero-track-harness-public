# PARKED (drafted but UNSENT per main 17:24 EET): gitlab-mcp modify-mode guard bypass via gitlab_api_request POST verbs

Status: do not submit. Ready to send in ~10 min if the user decides otherwise.

## Summary
GITLAB_PERMISSION_MODE=modify exists to disable "delete and teardown operations" (error text in tools/permission.ts). The registry classifies cancel_pipeline, cancel_pipeline_job, erase_pipeline_job, stop_environment as destructive teardown blocked in modify mode (tools/registry.ts, deleteTools, 40 entries). The same operations stay reachable through the raw-API tool gitlab_api_request, which rejects only the DELETE HTTP method (tools/gitlab-api-request.ts, assertGitLabApiRequestMethodAllowed) while GitLab exposes those operations as POST endpoints.

## Equivalent POST endpoints (verified against docs.gitlab.com 2026-12-03)
- POST /projects/:id/pipelines/:pipeline_id/cancel  == cancel_pipeline (deleteTools)
- POST /projects/:id/jobs/:job_id/cancel            == cancel_pipeline_job (deleteTools)
- POST /projects/:id/jobs/:job_id/erase             == erase_pipeline_job (deleteTools)
- POST /projects/:id/environments/:environment_id/stop == stop_environment (deleteTools)
- POST /projects/:id/environments/stop_stale (bonus)

## Evidence (file:line, repo @ 2026-12-03 HEAD)
- tools/gitlab-api-request.ts: assertGitLabApiRequestMethodAllowed — rejects DELETE only when permissionMode==="modify"; no path denylist in executeGitLabApiRequestAsync.
- tools/registry.ts:1994 MIXED_ACCESS_TOOLS keeps gitlab_api_request listed in modify; deleteTools set includes the four tools above.
- index.ts:10163-10168 execute_graphql contrast: modify mode blocks destructive mutations there via a full parser (graphqlQueryContainsDeleteOperation, utils/graphql-query.ts) — the GHSA-582m-wh92-4vhr fix (rated HIGH, 2026-11-12). The REST raw tool got no equivalent.
- The DELETE rejection proves the mode is intended to bind this tool; coverage is incomplete.

## Rebuttal risk (why parked)
- README.md:298: "modify (no delete or teardown tools; the opt-in gitlab_api_request still allows POST/PUT/PATCH)" — names the exact behavior.
- README.md:344: tool "bypasses project allowlists, tool-level restrictions ..., and individual tool safety checks. The full token permission scope is exposed."
- Toolset "api" is isDefault:false, explicitOnly:true (tools/registry.ts:2607); startup warning printed.
- Counter: neither disclaimer names GITLAB_PERMISSION_MODE or teardown operations; severity Low-Medium.

## Impact (honest)
Requires operator to enable BOTH modify mode AND the api toolset (two warnings). Caller needs a token with cancel/erase/stop rights. Guard-bypass, not privilege escalation beyond token scope. Realistic Low-Medium.

## Suggested fix (for the report if sent)
Reject POST/PUT/PATCH in gitlab_api_request when the path matches a known destructive endpoint class (cancel/erase/stop verbs), or document explicitly that enabling the api toolset voids GITLAB_PERMISSION_MODE teardown guarantees.
