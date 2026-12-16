# Undated fetch times - the worklist for the lifecycle lane

**Repo:** `Tawffik/bounty-targets`

Updated 2026-12-07 15:52 EET after commit 492b6466 put a date line on every capture.

Where this stands now:

- No capture in the tree is undated any more. 115 carry `committed <date> (fetch time not recorded; the date
  is the file's first commit)` and 35 carry `fetched <date> by <lane>`.

- What remains is 70 rows in 62 capture files whose capture states that its fetch time was never
  recorded. `knowledge-lint.py` counts them as `undated-fetch debt` and prints that number last, so the gate
  loop shows it every run: `undated-fetch debt: 70 rows in 62 captures`. The number has to reach zero, and the
  gate will not fail while the debt is only a commit date - a new row on a capture with no date line at all
  fails immediately (rule L9).

How a capture earns a fetch date, and the only two honest ways:

1. The lane's own record says when it read the page. Put that date in the first line in the shape the dated
   captures already use: `fetched YYYY-MM-DD by <lane>, public source, no request to a target host.`
2. Nothing recorded the read. Re-fetch the source, confirm the fragment the row quotes is still there, and
   date the re-fetch. Do not write today's date on a read nobody recorded: that is the invented provenance
   the check exists to catch, and it would read green.

## The captures, and the rows quoting them

| Capture | Rows |
| --- | --- |
| `captures/leoelsolh-beanshell.md` | 3 - hybris-platform/PRIMITIVES.md:29 row 11, hybris-platform/PRIMITIVES.md:33 row 38, hybris-platform/PRIMITIVES.md:33 row 38 |
| `captures/cve-2023-37486-devto.md` | 2 - hybris-occ/PRIMITIVES.md:19 row 3, hybris-occ/PRIMITIVES.md:49 row 39 |
| `captures/h1-3966705-essity.md` | 2 - hybris-platform/PRIMITIVES.md:16 row 8, hybris-platform/PRIMITIVES.md:19 row 22 |
| `captures/intigriti-1026-coupon.md` | 2 - classes/PRIMITIVES.md:100 row C24, hybris-occ/PRIMITIVES.md:41 row 33 |
| `captures/mattermost-incoming-webhooks.md` | 2 - mattermost/PRIMITIVES.md:37 row 78, mattermost/PRIMITIVES.md:38 row 79 |
| `captures/mobify-usersapi.md` | 2 - hybris-occ/PRIMITIVES.md:17 row 1, hybris-occ/PRIMITIVES.md:37 row 29 |
| `captures/sap-asm-webservices-2205.md` | 2 - asm/PRIMITIVES.md:11 row 6, asm/PRIMITIVES.md:12 row 7 |
| `captures/sap-cartscontroller-2205.md` | 2 - hybris-occ/PRIMITIVES.md:17 row 1, hybris-occ/PRIMITIVES.md:21 row 5 |
| `captures/sap-commerce-webservices-2102.md` | 2 - hybris-platform/PRIMITIVES.md:18 row 21, hybris-platform/PRIMITIVES.md:19 row 22 |
| `captures/sap-community-anon-cart.md` | 2 - hybris-occ/PRIMITIVES.md:20 row 4, hybris-platform/PRIMITIVES.md:21 row 24 |
| `captures/spartacus-syncedauthstate.md` | 2 - spartacus/PRIMITIVES.md:8 row 26, spartacus/PRIMITIVES.md:9 row 27 |
| `captures/x20-cspt-prototype-2fa.md` | 2 - classes/PRIMITIVES.md:87 row C19, classes/PRIMITIVES.md:123 row C35 |
| `captures/x33-million-idor.md` | 2 - classes/PRIMITIVES.md:109 row C33, classes/PRIMITIVES.md:110 row C34 |
| `captures/cve-2023-39439.md` | 1 - hybris-platform/PRIMITIVES.md:17 row 20 |
| `captures/cve-2026-23684.md` | 1 - hybris-occ/PRIMITIVES.md:38 row 30 |
| `captures/cve-2026-89113.md` | 1 - hybris-occ/PRIMITIVES.md:28 row 36 |
| `captures/h1-1050753-azbuka.md` | 1 - hybris-occ/PRIMITIVES.md:43 row 35 |
| `captures/intigriti-price-manip.md` | 1 - hybris-occ/PRIMITIVES.md:42 row 34 |
| `captures/mattermost-create-user-access-token.md` | 1 - mattermost/PRIMITIVES.md:30 row 71 |
| `captures/mattermost-get-file.md` | 1 - mattermost/PRIMITIVES.md:55 row 86 |
| `captures/mattermost-personal-access-tokens.md` | 1 - mattermost/PRIMITIVES.md:39 row 80 |
| `captures/mattermost-plugin-best-practices.md` | 1 - mattermost/PRIMITIVES.md:35 row 76 |
| `captures/mattermost-search-posts.md` | 1 - mattermost/PRIMITIVES.md:31 row 72 |
| `captures/redrays-3800517.md` | 1 - hybris-occ/PRIMITIVES.md:27 row 10 |
| `captures/sap-community-order-data.md` | 1 - hybris-occ/PRIMITIVES.md:18 row 2 |
| `captures/sapwtf-3800517.md` | 1 - hybris-occ/PRIMITIVES.md:27 row 10 |
| `captures/wp-ajax.md` | 1 - wordpress/PRIMITIVES.md:30 row 43 |
| `captures/wp-check-filetype-and-ext.md` | 1 - wordpress/PRIMITIVES.md:45 row 52 |
| `captures/wp-is-admin.md` | 1 - wordpress/PRIMITIVES.md:34 row 47 |
| `captures/wp-nonces.md` | 1 - wordpress/PRIMITIVES.md:31 row 44 |
| `captures/wp-rest-custom-endpoints.md` | 1 - wordpress/PRIMITIVES.md:32 row 45 |
| `captures/wp-validating-data.md` | 1 - wordpress/PRIMITIVES.md:43 row 50 |
| `captures/x1-ghsa-mcp-atlassian.md` | 1 - classes/PRIMITIVES.md:69 row C1 |
| `captures/x11-saml-relaystate.md` | 1 - classes/PRIMITIVES.md:75 row C7 |
| `captures/x12-cleo-saml-rce.md` | 1 - classes/PRIMITIVES.md:76 row C8 |
| `captures/x13-yeswehack-cache-key.md` | 1 - classes/PRIMITIVES.md:77 row C9 |
| `captures/x14-cache-deception-path-confusion.md` | 1 - classes/PRIMITIVES.md:78 row C10 |
| `captures/x15-recache-nextjs.md` | 1 - classes/PRIMITIVES.md:79 row C11 |
| `captures/x16-tanstack-prt-cache.md` | 1 - classes/PRIMITIVES.md:80 row C12 |
| `captures/x17-ghostaction.md` | 1 - classes/PRIMITIVES.md:81 row C13 |
| `captures/x18-ps-crlf-desync.md` | 1 - classes/PRIMITIVES.md:82 row C14 |
| `captures/x2-ghsa-toolhive-sse.md` | 1 - classes/PRIMITIVES.md:70 row C2 |
| `captures/x22-aws-coupon-reuse.md` | 1 - classes/PRIMITIVES.md:99 row C23 |
| `captures/x23-cafe-club-loyalty.md` | 1 - classes/PRIMITIVES.md:97 row C21 |
| `captures/x24-cheesy-refund.md` | 1 - classes/PRIMITIVES.md:102 row C26 |
| `captures/x25-refund-chatbot.md` | 1 - classes/PRIMITIVES.md:101 row C25 |
| `captures/x26-offer-token-mismatch.md` | 1 - classes/PRIMITIVES.md:103 row C27 |
| `captures/x27-payment-method-bypass.md` | 1 - classes/PRIMITIVES.md:104 row C28 |
| `captures/x28-subscription-bypass.md` | 1 - classes/PRIMITIVES.md:105 row C29 |
| `captures/x29-one-email-many-accounts.md` | 1 - classes/PRIMITIVES.md:106 row C30 |
| `captures/x3-ghsa-mcp-memory.md` | 1 - classes/PRIMITIVES.md:71 row C3 |
| `captures/x30-referral-dot.md` | 1 - classes/PRIMITIVES.md:107 row C31 |
| `captures/x32-giftcard-research.md` | 1 - classes/PRIMITIVES.md:109 row C33 |
| `captures/x34-negative-tokens.md` | 1 - classes/PRIMITIVES.md:98 row C22 |
| `captures/x35-immich-oauth-state.md` | 1 - classes/PRIMITIVES.md:124 row C36 |
| `captures/x36-grafana-507.md` | 1 - classes/PRIMITIVES.md:126 row C38 |
| `captures/x37-litellm-chains.md` | 1 - classes/PRIMITIVES.md:127 row C39 |
| `captures/x4-mcp-hidden-not-denied.md` | 1 - classes/PRIMITIVES.md:69 row C1 |
| `captures/x5-mcp-sdk-oauth-ato.md` | 1 - classes/PRIMITIVES.md:72 row C4 |
| `captures/x6-mcp-tool-poisoning-truffle.md` | 1 - classes/PRIMITIVES.md:85 row C17 |
| `captures/x7-sentry-tool-calling.md` | 1 - classes/PRIMITIVES.md:86 row C18 |
| `captures/x9-google-device-code.md` | 1 - classes/PRIMITIVES.md:73 row C5 |
