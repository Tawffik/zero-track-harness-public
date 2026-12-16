# What the harness read out of the library

Written by `scripts/knowledge-serve.py`, the chain's reading link (`knowledge` in
`_shared/harness-links.json`). Every number below was read from this tree on the moment in
the next line, by the commands named beside it. Nothing here is typed by hand and nothing here
is a claim about a tree that was not read.

- read: 2026-12-10T12:39:42+02:00
- head: `e9e193c3486405f706b8f360be4d3cab4802d760`
- verdict: REFUSED - 6 attempt(s) cite a primitive that resolves to no row; the first is named below

## The tree, as the gates read it

| What | Count | Read by |
| --- | --- | --- |
| Rows on the axes | 246 | `scripts/knowledge-lint.py --gate` |
| Anchored fragments | 357 | the same |
| Anchors resolving verbatim | 309 | the same |
| Entry points a lane reads, each naming the index | 5 | `scripts/knowledge-wiring.py --gate` |
| Target pipelines naming a class file | 11 | the same |
| Class files in the index | 15 | the same |
| Wiring failures | 5 | the same |

## The return edge, run in this link

`scripts/knowledge-return.py` reads every `programmes/*/attempts/*.md`, resolves its
`primitive:` to the class row it came from, and writes the verdict into that row's
`Tested against` cell. This run: 126 attempt file(s), 10 landed, 48 already landed, 65 refused,
2 skipped (a map file is not an attempt), 1 counted debt.

Landed in this run:

- programmes/swisscom/sessions/2026-12-10-SW-M-AS-07.md -> _knowledge/classes/PRIMITIVES.md row `C7`
- programmes/swisscom/sessions/2026-12-10-SW-M-AZ-05.md -> _knowledge/classes/PRIMITIVES.md row `C8`
- programmes/swisscom/sessions/2026-12-10-SW-M-UD-02.md -> _knowledge/classes/PRIMITIVES.md row `C8`
- programmes/swisscom/sessions/2026-12-10-SW-M-UD-05.md -> _knowledge/classes/PRIMITIVES.md row `C8`
- programmes/swisscom/sessions/2026-12-10-h2-api-search-ch.md -> _knowledge/classes/PRIMITIVES.md row `C14`
- programmes/swisscom/sessions/2026-12-10-h2-auth-localsearch-ch.md -> _knowledge/classes/PRIMITIVES.md row `C14`
- programmes/swisscom/sessions/2026-12-10-h2-login-search-ch.md -> _knowledge/classes/PRIMITIVES.md row `C14`
- programmes/swisscom/sessions/2026-12-10-h2-placeproxy-localsearch-ch.md -> _knowledge/classes/PRIMITIVES.md row `C14`
- programmes/swisscom/sessions/2026-12-10-h2-www-local-ch.md -> _knowledge/classes/PRIMITIVES.md row `C14`
- programmes/swisscom/sessions/2026-12-10-h2-www-search-ch.md -> _knowledge/classes/PRIMITIVES.md row `C14`

Refused, and each one is debt this link does not clear:

- programmes/mattermost/sessions/2026-12-10-cache-directives-on-user-scoped-routes.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/perlego/sessions/2026-12-10-cache-class-perlego-not-run.md: `primitive: C10 (cache deception by the delimiter set a scanner does not enumerate), with C63 read and deliberately not used` is not a row id: cite the number of a stack row, a `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class-local id such as `IDOR-5` from a file under _knowledge/classes/knowledge
- programmes/perlego/sessions/2026-12-10-extract-and-entitlement.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/perlego/sessions/2026-12-10-extract-structure-and-the-reader-refusal.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/perlego/sessions/2026-12-10-family1-authorization.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/perlego/sessions/2026-12-10-family2-auth.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/perlego/sessions/2026-12-10-family4-logic.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/perlego/sessions/2026-12-10-family6-client.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/perlego/sessions/perlego-anon-read-attempt-2026-12-10.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/shopify/sessions/2026-12-10-cross-tenant-tenant-axis.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/shopify/sessions/2026-12-10-customer-boundary-and-id-shape.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/shopify/sessions/2026-12-10-preflight-and-shopifysvc-sweep.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/shopify/sessions/2026-12-10-record-reconciliation.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/shopify/sessions/2026-12-10-reviewcreate-unmeasured.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/shopify/sessions/2026-12-10-tenant-in-body-reads.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-09-8-race-the-anonymous-basket-quantity-cap.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-09-9-read-the-media-cache-evidence-twice.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-25-test-the-address-object-across-identities.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-26-the-address-book-lists-one-thing-and-serves-another.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-27-is-the-brand-boundary-an-audience-check-or-the-browsers-wall.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-28-where-does-the-wishlist-actually-live.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-29-the-wishlist-route-refuses-the-identity-it-just-served.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-30-the-wishlist-by-code-route-serves-a-private-list-to-a-non-owner.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-31-the-wishlist-cache-header-and-the-cache-hit-that-looked-like-an-idor.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-32-push-the-method-at-the-user-key-family.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-33-rank-the-object-keyed-routes-by-refusal-shape.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-34-the-consent-write-path-and-the-three-front-doors.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-35-the-prefixed-and-unprefixed-dispatch-shapes.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-36-separating-the-three-causes-of-the-address-book-asymmetry.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-37-the-clinic-front-route-map-and-the-data-plane-off-domain.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-38-the-maps-key-and-whether-its-restriction-is-a-boundary.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-39-the-google-keys-and-the-probe-that-does-not-discriminate.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-40-one-etag-for-every-document-on-the-clinic-front.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-49-separating-the-three-causes-of-the-address-book-asymmetry.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-44-object-level-nine-remaining.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-46-host-header-injection-the-reset-link-and-the-transport-that-cannot-carry-the-header.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/attempts/2026-12-10-47-the-cart-delivery-write-is-a-dto-echo-not-a-resolved-object.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/attempts/2026-12-10-48-the-wishlist-arm-third-principal-and-the-paired-cache-test.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-accept-header-and-238-walk.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/sessions/2026-12-10-authenticated-object-authz-matrix-users.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-egiftcards-unreachable-closeout.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/attempts/2026-12-10-f1-reverification-and-the-dead-unpark-condition.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/sessions/2026-12-10-link-and-header-flows.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-object-level-uid-arms-sd3-sd4.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-object-level-write-ghost-six.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/sessions/2026-12-10-object-level-write-ordering-probe.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-object-level-write-wellformed-pass.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-object-row-invalid-body-sweep.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/attempts/2026-12-10-reset-token-lifecycle.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-savers-app-build-identity.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/superdrug/sessions/2026-12-10-savers-edge-matrix-and-cache-per-door.md: `primitive: 13 (read sensitive data from OCC endpoints that need no authentication) - _knowledge/hybris-occ/PRIMITIVES.md row 13` is not a row id: cite the number of a stack row, a `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class-local id such as `IDOR-5` from a file under _knowledge/classes/knowledge; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/sessions/2026-12-10-savers-front-door-to-base-site-sd.md: `primitive: 13 (read sensitive data from OCC endpoints that need no authentication) - _knowledge/hybris-occ/PRIMITIVES.md row 13` is not a row id: cite the number of a stack row, a `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class-local id such as `IDOR-5` from a file under _knowledge/classes/knowledge; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/sessions/2026-12-10-savers-guest-cart-object-scope.md: `primitive: 13 (read sensitive data from OCC endpoints that need no authentication) - _knowledge/hybris-occ/PRIMITIVES.md row 13` is not a row id: cite the number of a stack row, a `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class-local id such as `IDOR-5` from a file under _knowledge/classes/knowledge; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/superdrug/sessions/2026-12-10-savers-required-parameter-retest.md: `primitive: 13 (read sensitive data from OCC endpoints that need no authentication) - _knowledge/hybris-occ/PRIMITIVES.md row 13` is not a row id: cite the number of a stack row, a `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class-local id such as `IDOR-5` from a file under _knowledge/classes/knowledge; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/swisscom/sessions/2026-12-10-az10-ownerid.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/swisscom/sessions/2026-12-10-bookingwidget-api.md: no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/swisscom/sessions/2026-12-10-cache-key-and-unkeyed-inputs-on-bluewin.md: `primitive: C63 (a header the cache does not key on is consumed by the origin), with C9 (the cache key itself is the injection point) and C10 (delimiter and path confusion) as the shapes the key tests below were built from` is not a row id: cite the number of a stack row, a `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class-local id such as `IDOR-5` from a file under _knowledge/classes/knowledge
- programmes/swisscom/sessions/2026-12-10-injection-family.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/swisscom/sessions/2026-12-10-input-rows.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/swisscom/sessions/2026-12-10-second-identity.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/swisscom/sessions/2026-12-10-sw-bl-02-booking-widget-api.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/swisscom/attempts/2026-12-10-sw-browsing-v2-148-path-walk.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row; no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land
- programmes/swisscom/sessions/2026-12-10-sw-xs-02-f-value-sink.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/swisscom/sessions/2026-12-10-sw-xs-07-hostname-branch.md: no `primitive:` in the header: the attempt is bound to nothing, so it reaches no class row
- programmes/swisscom/sessions/2026-12-10-swisscom-browsing-v2-bundle.md: no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line and no `## Result` section, so there is no outcome to land

Counted debt, from `_shared/KNOWLEDGE-REACH-DEBT.md` - stack rows no class file reaches,
named with their reason instead of refused on every run. The list is closed to new entries and
its header count is checked against it, so this number can only fall:

- programmes/superdrug/sessions/2026-12-08-unmeasured-list-g5-g28-g24.md: counted debt KR-01 since 2026-12-09: the row is "leak PII into logs and referrers through request URLs". Its own Shape cell quotes the public source and then says "No request": the record gives the class and no request shape, so a class file built on it would carry a falsifier with nothing behind it. Recorded as counted debt rather than dressed up as a reach entry. **Owner:** the class-knowledge lane, which owns `_knowledge/classes/knowledge/` and is the lane that would write the class file. **Closes when:** a lane measures `hybris-occ 14` on a live target, or a capture prints the request the row's source does not. The sibling row `hybris-occ 13` (sensitive data on endpoints that need no authentication) is deliberately not on this list: it gets a class file for unauthenticated reach, which the class-file owner is writing

## Use: is the library serving the hunt

Two counts, never one, because the layers refuse differently.

| Layer | Read against the library | Files | Why the difference |
| --- | --- | --- | --- |
| Attempts | 75 cite a row | 126 | `scripts/zt_bind.py` refuses an attempt with no primitive and no map row, so this layer cites; the two `map-*.md` files are maps and count in the denominator only |
| Findings and reports | 139 read: 52 cite a row, 87 record that no row applies | 139 | `scripts/finding-cite.py --strict` refuses a file with neither; 0 are still exempt and unread, and the exemption is a path in `scripts/finding_cite_allow.txt`, not a check |

**Use: 139 of 139 finding and report files have been read against the library - 52 name a row and 87 record that no row applies - and 0 are exempt and unread. Attempts: 75 of 126 cite a row.** The wiring moves the attempt side by running the
return edge, which is what this link does. The finding and report side moves only by reading: a
row named, or a no-row line that names the gap. That is new work and not a re-count.

## What this does not say

- It does not say the rows are right. `knowledge-lint` says an anchor resolves; whether the claim
  above the anchor holds is a reading task (`_knowledge/AUDIT/MEASUREMENT-2026-12-09-knowledge-base.md`,
  section 7, names what was not read).
- It does not say a lane read a class file. The tree records no reads; the closest evidence is an
  attempt or a finding that cites the row.
- It does not measure the mirror. `scripts/knowledge-sync-check.py` is the gate that does, and it
  says NOT MEASURED when there is no checkout to compare against.

