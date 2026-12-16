# Spec-vs-behaviour sweep - 2026-12-06

**Verdict, before the table: no target in this estate showed a declared-and-unenforced operation.** Not Superdrug, not
Savers, not GitLab, not Aiven. The two live OCC brands declare a uniform OAuth2 requirement on all 413 operations and
serve only public content without a token; GitLab declares security once at the root; Aiven varies the declaration and
enforces it. Every 200 seen without a credential was either a documented-public operation or public catalogue content.
Nothing here is a finding and nothing here should be filed.

Cross-programme note. Method: `playbooks/spec-vs-behaviour.md`. Runner: task agent `spec-vs-behaviour sweep`
(`agent-01M947NTBQ1DT38T5YWPW6MB9J`). All requests GET, no token, no account, one per operation. Superdrug/Savers ran
from page context inside the cloud browser on the target's own origin with `credentials: "include"` and no
`Authorization` header; GitLab and Aiven ran from a shell (neither is edge-fronted for that egress).
Superdrug/Savers requests carried `User-Agent: ...intigriti...` and `X-intigriti-Username: 0xtefasoliman` at < 5 req/s.

## The table

| # | Target | Programme / scope | Spec | Declaration pattern | Behaviour | Row |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `api.superdrug.com` | Intigriti, Tier 1, scope read 2026-12-05 | **spec-found** - `GET /api/v2/api-docs`, 200, 1,186,212 B, OpenAPI 3.0.1, 351 paths / 413 operations | per-operation **uniform**: 413 own requirement, 0 empty, 0 absent; root `oauth2_client_credentials[extended]` + `oauth2_authorization_code[]` | control 401; 3 operations 200 anonymously, 2 of them public content, 1 empty | **not-enforced (public content), not a finding** |
| 2 | `api.savers.co.uk` | Intigriti, Tier 1, scope read 2026-12-05 | **spec-found** - 200, 1,186,212 B, byte-identical to Superdrug's | identical | identical to Superdrug | **not-enforced (public content), not a finding** |
| 3 | `www.superdrugmobile.com` | Intigriti, Tier 4, scope read 2026-12-05 | **no-spec** - 5 candidates, all 404 JSON | - | not measured for this method | **no-spec** |
| 4 | `gitlab.com` / GitLab API | HackerOne, scope read 2026-12-01 | **spec-found** - source repo `doc/api/openapi/openapi_v3.yaml`, 200, 5,565,507 B, OpenAPI 3.0.0, 1,448 paths / 1,973 operations | **root-only**: 0 own requirements, root `http` + `oauth2` + `apiKey` | control `GET /api/v4/user` 401; `GET /api/v4/projects?per_page=1` 200 public projects | **declared-public** (declaration non-discriminating) |
| 5 | `api.aiven.io` | Bugcrowd `aiven-mbb-og`, open; scope names `api.aiven.io` (READINESS.md, read 2026-12-06) | **spec-found** - `GET /doc/openapi.json`, 200, 2,189,334 B, OpenAPI 3.0.1, 367 paths / 521 operations | **per-operation, varied**: 494 own requirement, 0 empty, **27 with no `security` key**, no root block; schemes `tokenAuth`, `oauth2` | control 401; **12 declared GETs 401, 0 answered 200**; 5 no-security GETs 200 with public catalogue data | **enforced** (spec and behaviour agree) |
| 6 | `api.shopify.com` | HackerOne, scope read 2026-12-01 | **no-spec** - `/openapi.json` 404 HTML | - | not measured | **no-spec** |
| 7 | `public-api.wordpress.com` | HackerOne, scope read 2026-12-01 | **no-spec** - `/wpcom/v2/openapi.json` 404; docs pages only | - | not measured | **no-spec** |
| 8 | `make.com` | self-run, scope read 2026-12-01 | **not-checked** - `/en/api-documentation` 403 to this egress; `api.make.com` no answer | - | not measured | **not-checked** |
| 9 | `www.okx.com`, `open-api.capital.com`, `api.doctolib.fr` | recon-only, scope not read | **no-spec** - `/api/v5/openapi.json`, `/openapi.json`, `/openapi.json` all 404 | - | not tested (scope unread) | **no-spec** |
| 10 | `api.ably.io` | recon-only, scope not read | **not-checked** - no answer to this egress | - | not tested | **not-checked** |

Not reached in this pass, no row: `litellm` (VDP form, no live target), `wordpress-plugins` (plugin census, no single
API), `mcp-use` and `apify-mcp-server` (GHSA intake, no live target), `mattermost` (closed; own instance, no spec),
`cloudinary`, `temu`, `tiktok`, `ssv`, `rowi`, `volkis`, `ankr` (recon-only, scope unread).

## What the Superdrug rows actually measured

Spec: `GET https://api.superdrug.com/api/v2/api-docs` from the page context of `https://www.superdrug.com/`, 200,
1,186,212 bytes, `application/json`. Security schemes:
`oauth2_client_credentials` (clientCredentials, scope `extended`, tokenUrl `/authorizationserver/oauth/token`) and
`oauth2_authorization_code` (authorizationCode, PKCE optional). Root `security` names both. **Every one of the 413
operations carries its own `security` array** - there is no operation with `security: []` and none with the key
missing.

Behaviour, one request each, from the same anonymous tab, `credentials: "include"`, no `Authorization` header:

| Operation | Declared | Status | Payload |
| --- | --- | --- | --- |
| `GET /users/current` (control) | oauth2 | **401** | `InsufficientAuthenticationError` - proves the session was anonymous |
| `GET /cache-versions/active` | oauth2 | **200** | `{"version":"v_default"}` (23 B) |
| `GET /popup-triggers` | oauth2 | **200** | `[]` (2 B) - empty, not a hit |
| `GET /verbolia/navigation` | oauth2 | **200** | 2,910 B navigation menu - public content |
| `GET /basesites` | oauth2 | **404** | `UnknownResourceError` - spec path not mounted at `/api/v2/sd/` |
| `GET /customergroups/{groupId}/members` | oauth2 | **405** | `HttpRequestMethodNotSupportedError` - method drift |

Savers, same session shape, base site `sv`: `GET /users/current` 401; `/cache-versions/active` 200 `v_default`;
`/popup-triggers` 200 `[]`; `/verbolia/navigation` 200, 520 B menu.

**Verdict: no finding on either brand from this pass.** The operations that answer anonymously carry public content or
nothing. The declaration is real but it is a generator default repeated 413 times, so it does not single any endpoint
out; and the anonymously served payloads are the ones the storefront shows every visitor. Written up this way on
purpose: a report built on `/verbolia/navigation` would be closed, and it would cost the credibility of the next one.

## What the GitLab row actually measured

Spec: `https://gitlab.com/gitlab-org/gitlab/-/raw/master/doc/api/openapi/openapi_v3.yaml`, 200, 5,565,507 bytes,
OpenAPI 3.0.0, 1,448 paths, 1,973 operations, **zero** operations with their own `security`, root
`[{http:[]},{oauth2:[]},{apiKey:[]}]`. This is a source-repo spec, not a served one: it states intent, not deployment.

Behaviour from a shell (gitlab.com is not edge-fronted for this egress): `GET /api/v4/user` 401;
`GET /api/v4/projects?per_page=1` 200 with public project data. Both are the documented behaviour. The declaration is
root-only, so a 200 on any operation here proves publicness, not a missing check. **The method has no teeth on GitLab.**

## Aiven, measured 2026-12-06

Scope: the Bugcrowd programme `aiven-mbb-og` is open and names `api.aiven.io`; `programmes/aiven/READINESS.md` carries it,
so the asset is authorized and the test ran. Not touched: Valkey and the console/account work (another lane), and no
account, token or service was used.

Spec: `https://api.aiven.io/doc/openapi.json`, 200, 2,189,334 B, OpenAPI 3.0.1, `servers: https://api.aiven.io/v1`,
367 paths, 521 operations, 494 with their own `security` (`tokenAuth` and/or `oauth2` scopes), **27 with no `security`
key at all**, no root block.

Requests: anonymous GETs from a shell, `Accept: application/json`, no token, no cookie, one per operation, 0.5-0.6 s
apart.

| Operation | Declared | Status | Payload |
| --- | --- | --- | --- |
| `UserInfo` `GET /me` (control) | `tokenAuth` + `oauth2 user:read` | **401** | `No valid client certificate presented` |
| `AccountList` `GET /account` | `accounts:read` | 401 | same |
| `ProjectList` `GET /project` | `projects:read` | 401 | same |
| `BillingGroupList` `GET /billing-group` | `billing:read` | 401 | same |
| `UserOrganizationsList` `GET /organizations` | `accounts:read` | 401 | same |
| `UserInfoGet` `GET /userinfo` | `accounts:read` | 401 | same |
| `AccessTokenList` `GET /access_token` | `user:read` | 401 | same |
| `UserAccountInvitesList` `GET /me/account/invites` | `user:read` | 401 | same |
| `UserAuthenticationMethodsList` `GET /me/authentication_methods` | `user:read` | 401 | same |
| `UserCreditCardsList` `GET /card` | `payments:read` | 401 | same |
| `ProjectServiceTypesList` `GET /project/{project}/service-types` | `projects:read` | 401 | same (dummy project name) |
| `ProjectServicePlanList` `GET /project/{project}/service-types/{service_type}/plans` | `projects:read` | 401 | same (dummy project name) |
| `ListClouds` `GET /clouds` | **none** | 200 | 35,227 B cloud catalogue |
| `ListPublicServiceTypes` `GET /service_types` | **none** | 200 | 6,457,866 B catalogue |
| `ListServiceVersions` `GET /service_versions` | **none** | 200 | 11,989 B version list |
| `PgAvailableExtensions` `GET /tenants/{tenant}/pg-available-extensions` | **none** | 200 | 43,735 B extension list |
| `PGServiceDatabaseMetadataQuery` `GET /pg/database-metadata-query` | **none** | 200 | 8,325 B SQL template |

**Result: no hit. 12 of 12 declared operations answered 401 and 5 of 5 undeclared operations answered 200.** The
varied declaration the method needs exists here, and the service honours it. The 401 body is
`No valid client certificate presented` on every declared operation, including the ones with no certificate in play,
which reads as a generic gate rather than per-route logic; worth one line in any report, not a finding.

What this does not establish: the 494 declared operations were not all called (12 were), so this is a sample of the
cheap, parameterless ones plus two with a dummy project name. A declared operation that is not reached by this sample
could still answer 200. The next pass should walk the declared GETs that take an identifier, with a real account's own
ids only, and stop at the first 200.

## Where the method does have teeth: Aiven

`api.aiven.io/doc/openapi.json` is the only spec in this repo's estate where the declaration varies per operation: 494
operations declare `tokenAuth`/`oauth2`, and 27 carry no `security` key at all (invoice CSV downloads, invite
acceptance, `GET /clouds`, privatelink/static-ip availability). A declared operation that answers 200 anonymously there
is a specific contradiction, not a default.

**Tested 2026-12-06** once `programmes/aiven/READINESS.md` confirmed the Bugcrowd programme is open and names
`api.aiven.io`. Twelve declared operations answered 401, five undeclared ones answered 200 with public catalogue data,
control first. No hit; see the section above for the rows and for what the sample does not cover.

## The correction to the premise this sweep started from

The brief said Superdrug "declares, per endpoint, an explicit OAuth2 security requirement". Literally true - each
operation has its own array - but the array is identical on all 413 and comes from the SAP OCC generator. The same is
true of the "it removes the working-as-designed defence" claim: it does not, because the vendor can say the spec's
security block is a document-wide default and the endpoints that answer anonymously are public by design. That defence
only falls when the declaration **varies** and the operation that answers anonymously is one the spec singles out - the
Aiven shape - or when the anonymous payload is non-public data. Neither is true on Superdrug tonight.

## Method file

`playbooks/spec-vs-behaviour.md`

## Closing verdict per target

| Target | Did a declared operation answer 200 without a credential? | Verdict |
| --- | --- | --- |
| `api.superdrug.com` | Yes, three, but all public content or empty; the declaration is uniform on 413 operations | **no finding** |
| `api.savers.co.uk` | Same, byte-identical contract | **no finding** |
| `gitlab.com` | No; the declaration is root-only, so a 200 would not have meant anything anyway | **no finding** |
| `api.aiven.io` | No; 12 declared operations 401, 5 undeclared 200 with public catalogues | **no finding** |
| `www.superdrugmobile.com`, `api.shopify.com`, `public-api.wordpress.com`, okx, capital, doctolib | No spec to test against | **no finding, no spec** |

The method produced four target verdicts, two of them arguments killed before anyone wrote them, and one negative that
saves an Aiven token and an hour. That is the whole return from this sweep, and it is a screen's return, not a hunt's.
