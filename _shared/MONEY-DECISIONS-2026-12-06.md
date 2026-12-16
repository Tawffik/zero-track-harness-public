# Four decisions that need money, 6 December 2026

Smallest first. Each one is a capability we cannot have for free, with the number, what it unlocks in money terms, and what stays shut if the answer is no. Nothing here has been bought or signed up for.

**Read this first.** None of these four is what makes money. Filing is, and it costs nothing. This list is what money buys in capability once the filing queue is moving. If only one thing happens today it should be the filing record, not a purchase.

---

## 1. Shodan Membership, $49 once

**The number:** $49 one-time, lifetime account, 100 query credits and 100 scan credits a month, all search filters except `vuln` and `tag` (account.shodan.io/billing, read 2026-12-06). The paid API tiers above it are $69, $359 and $1,099 a month and none of them is being proposed.

**Free half, already available and worth taking the same day:** Censys Free gives 100 credits a month and 5 free API actions a day (docs.censys.com, read 2026-12-06), and Shodan's InternetDB answers per-IP lookups at no cost.

**What it unlocks:** the host nobody watches. The origin behind a CDN, the forgotten staging box, the neighbour in the same ASN, the service that only a banner search finds. `_shared/CAPABILITIES.md` §5 calls the CDN-origin pivot the single most useful thing in the recon domain, and today we have certificate transparency and robots.txt only, with crt.sh failing on every root in the first scheduled run (`BUILD.md` §1).

**Money link:** W1 findings pay $200 to $2,000 typically and takeovers pay at the top of that (`METHOD-LAYER.md` §5). One takeover, or one live key found in an archived bundle, pays for the membership many times over, and it is the input to the only recon route that does not depend on a programme's own asset list.

**If no:** recon stays limited to what a certificate and a robots.txt say, and rule 0 is a slogan rather than a method.

---

## 2. A used Android phone, roughly $60 to $120 once

**The number:** the price of a used mid-range Android on the local market; I did not verify a listing, so treat it as a range and check it at purchase.

**What it unlocks:** mobile dynamic testing, which is currently impossible here. The box has no `/dev/kvm`, so no emulator; a phone is the only route to frida, pinning bypass, storage inspection and exported-component testing. Static analysis (MobSF, jadx, apktool) runs on the box and is being installed regardless; the phone is what makes it dynamic.

**Money link:** four programmes in scope ship mobile apps (TikTok, Temu, OPPO, Superdrug), Mattermost ships clients, and our own Android app is unpublished. Today that whole class is invisible to us. There is no honest per-finding figure for it, because we have never looked.

**If no:** the class stays closed, and the static half will keep producing "hardcoded key" noise that a triager can call intended behaviour.

---

## 3. A persistent box, $0 if Oracle's free tier works, about $5 a month if it does not

**The number:** Oracle Cloud Always Free gives 2 OCPU and 12 GB of ARM memory permanently, as 1,500 OCPU-hours and 9,000 GB-hours a month, plus two small AMD instances (docs.oracle.com, read 2026-12-06). It needs a card for verification and charges nothing inside the limits. The fallback is a 5-dollar-class droplet; DigitalOcean's price table did not render today, so that figure is unverified.

**What it unlocks:** the thing the audit found missing. Every agent works on a fresh box from a 5 December image, so a tool installed in one lane does not exist in the next, and a restart already destroyed the only creative video we had. A persistent box plus pinned installers in the repo means the recording stack, the wordlists, the Go binaries and the PHP lab are there once, not nine times a night.

**Money link:** it protects every setup hour that currently produces no finding, and it is the only way to run a sweep long enough to matter. It also holds the CVE refresh and the fetch, which today depend on a 20-minute GitHub Action.

**If no:** the lanes keep paying the same installation cost every session, and the record keeps lagging the machine.

---

## 4. A hosted Arabic voice, free tier first, about $5 to $22 a month after

**The number:** unverified. ElevenLabs has a free tier and paid tiers, but its pricing table would not render for me today, so the monthly figure has to be checked before he approves it.

**What it unlocks:** the book video each finding is supposed to carry (rule 17), and Zero Track Sec ep01, which is blocked on his review. Piper runs on the box and is free, but nobody has shown it can hold Egyptian Arabic to the standard rule 12 sets, and one wrong pronunciation kills the piece.

**Money link:** indirect. It does not find a bug. It is what makes a proof package a triager can watch without us, and what turns the portfolio from a claim into evidence, which is the route to work that is not a bounty.

**If no:** the four Superdrug drafts stay text-only, the channel stays unpublished, and the video harness keeps producing browser recordings rather than narrated proof.

---

## Judged and left off the list

- **Burp Suite Professional, $499 a year** (PortSwigger's buy page; a 2026-09-23 secondary source states the same figure). Now that the account is verified as Community only, this is a real gap, but not one worth money yet: mitmproxy plus the video harness already puts a proxy and a browser on screen, which is what rule 17 asks for. Revisit when a target's testing needs a scanner we do not have.
- **A second attack-surface subscription** (Censys Starter, SecurityTrails, FOFA, ZoomEye). One paid search plus the free tiers is enough until a target's scope makes a specific one necessary.
- **A GPU, or rented inference.** Dismissed on measurement in the audit; nothing in the current work needs it.
- **A Google Play developer account, $25 once.** It is a product decision about the furniture app, not a bounty capability.
- **An AWS account for CloudGoat.** Useful, and the spend is controllable with a budget alarm, but it should come after the free persistent box, not before it.
