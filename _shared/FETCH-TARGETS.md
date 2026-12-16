# FETCH-TARGETS - the roots the fetch link pulls from

This list is what decision **D-10** (`Tawffik/project-brain`, `decisions.md` line 19) produces: no repeated automatic fetching of an outside source without his approval and a check of its terms, so a source is here only once it was approved and read.

Row type: programme | root domain | why this root

One row per registrable domain. The fetch link queries certificate transparency for the root and keeps
only names under it, then probes robots.txt and sitemap.xml of hosts the programme's own scope file
names. It never probes a host that only a certificate mentioned, because a certificate can name an
asset the programme excludes.

Every row here comes from that programme's scope file, read in the estate. A root with no scope read
does not belong here yet: a fetcher pointed at the wrong root produces confident noise.

aiven | aiven.io | SCOPE.md: website console Tier 1 covers console.aiven.io, aiven.io, help.aiven.io; API Tier 1 covers api.aiven.io; Regatta covers regatta.aiven.io
gitlab | gitlab.com | scope.md: GitLab.com pays the most and is the first-listed asset
superdrug | superdrug.com | SCOPE.md: api, app, www, marketplace, dev-marketplace, ccs, campaign and innovation hosts all named as assets
mattermost | mattermost.com | scope.md: cloud instances and customers.mattermost.com
shopify | shopify.com | scope.md: shopify.com and supplier-portal.shopifycloud.com
vercel | vercel.com | SCOPE.md: vercel.com and *.vercel.com are the Platform class
cloudinary | cloudinary.com | scope.md, read 2026-12-07 from https://bugcrowd.com/engagements/cloudinary: Tier I is cloudinary.com/console, api.cloudinary.com and res.cloudinary.com, Tier II is mediaflows and dimensions. The brief forbids every subdomain it does not list, so CT names under this root are surface and the join keeps five hosts
vinted | vinted.com | scope.md, read 2026-12-06 from the Bugcrowd brief JSON: www.vinted.com, careers, company, news, badger.it, ems.it, aim-marketplace. An explicit asset list, not a wildcard
vinted | vintedgo.com | scope.md, same read: www, sandbox, test-escalations, qnrs, gemstash-integrations and *.integrations.vintedgo.com, the one wildcard in the estate
