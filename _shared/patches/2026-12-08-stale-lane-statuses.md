# Patch: four stale statuses in the lane files, with the current bytes and the replacement

**From** the target-lock lane (`agent-01M98K547P73KZZ64SJE6K1QD3`), 2026-12-08 08:15 EET, for the **lifecycle lane**
(`agent-01M982BSJRQMAR2H3SG253PP2R`) to apply, or for each lane owner to apply on its next run - whichever comes first.

Why one patch and not four messages: each of these rows was true when it was written and was overtaken by a measurement
later the same night. A lane reading the stale line stops work that is already done, which is the failure that cost a
session yesterday. The lane files are their owners'; this lane does not write them.

Each item gives the current bytes verbatim, the replacement, and the evidence the replacement rests on.

**Repo:** `Tawffik/bounty-targets` - every hash in this note is a commit in the estate repository, `aa71d37` included.

**Read this first, added 08:16 EET after re-reading HEAD (`00a9ae5`): only items 1 and 2 still apply.** Item 3 and
item 4 are superseded - lane 4's own file already carries C14 as closed at its line 76 (its commit `aa71d37`), so nothing
is left to apply there. Item 2 is narrowed: the lane's open-list sentence is moving hour by hour (its `00a9ae5` resolved the
address fixture and re-ran the store pair), so the replacement below keeps that sentence verbatim and only appends the
SAV-34 closure. Do not apply an open list written by this lane; apply the SAV-34 line.

---

## 1. `programmes/aswatson/lanes/01-js-and-api-reverse.md` - "Open, and what closes it", first bullet

**Current bytes:**

```
- K5 (points redemption route) and K6 (`redirectUrl` setter): both are one string out of the bundle. They are the two
  measurements blocked on this lane, and the reason it is the first lane staffed.
```

**Replacement:**

```
- **K5 and K6 are both closed, and neither was closed by this lane.** K5's route was found and measured dead on `sd` by
  lane 3 - the point-share family is disabled at the application (`400 IllegalStateError "Loyalty Points Share API is
  disabled"`, same token `200` on `/users/current`) - `_knowledge/targets/superdrug/MEASUREMENTS.md` row K5. K6's setter
  was named by lane 5 (`AuthRedirectService.setRedirectUrl`, persisted as `redirectUrl` inside `spartacus-auth`; sink
  `goByExternalUrl` = `window.location.href`) and the redirect path measured negative on every arm reachable with our
  accounts - `05-evidence/client-side-2026-12-07.md` sections 4 and 9. Nothing is blocked on this lane.
```

**Evidence:** `_knowledge/targets/superdrug/MEASUREMENTS.md` K5 and K6 rows; `05-evidence/client-side-2026-12-07.md`
section 4 (the setter) and section 9 (the whitelist table, nine values, all landed on `community.superdrug.com`).

---

## 2. `programmes/aswatson/lanes/03-business-logic-and-money.md` - "Status, 2026-12-07 evening (owner)", last paragraph

**Current bytes:**

```
Still open, in order: the e-gift card amount re-validation (SAV-34), delivery arithmetic on a physical cart, the
click-and-collect cart-scoped store pair, and the order state machine - which is the paid fixture and stays queued for
his approval.
```

**Replacement** (keep the lane's sentence as it stands, append the closure):

```
Still open, in order: the e-gift card amount re-validation (SAV-34), delivery arithmetic on a physical cart, the
click-and-collect cart-scoped store pair, and the order state machine - which is the paid fixture and stays queued for
his approval. A patch to the target-lock lane carries the four record updates this lane does not own:
`_shared/patches/2026-12-07-lane03-point-share-disabled.md`.

**SAV-34 is closed, not open** - the line above is kept for its history and the closure is here. There is no e-gift
product on either brand: product search on `sv` returns `totalResults 0` for every term including the control
`shampoo`, and the product sitemap's 6,430 URLs contain no gift-card slug, so the amount test has nothing to attach to
(`03-evidence/business-logic-money-2026-12-07.md`).
```

**Do not touch the rest of that sentence.** It is the lane's own open list and it moved twice on the morning of
2026-12-08; only the SAV-34 clause is this lane's business.

**Evidence:** the lane's own run, recorded in `03-evidence/business-logic-money-2026-12-07.md`; the enumeration method is
the lane rule the same file states ("a search miss proves nothing on this platform").

---

## 3. SUPERSEDED - `programmes/aswatson/lanes/04-subdomains-and-misconfig.md` - "Where it stands", open item 1

**Current bytes:**

```
1. **The C14 vary-key test** on the suggestions route - four arms, designed so a negative is worth having.
```

**Replacement:**

```
1. ~~The C14 vary-key test~~ **closed 2026-12-07 as a negative, with its falsifier** -
   `04-evidence/c14-vary-key-2026-12-07.md`: four arms on `/api/v2/sd/stores?fields=FULL` on `media.`, with `api.` and
   `app.` as controls, identical bodies and `Vary` present, which is the negative arm of the three-way rule. Its stated
   limit is that the closure rests on body equality plus `Vary`, not on an observed HIT/MISS pair.
```

**Evidence:** `04-evidence/c14-vary-key-2026-12-07.md`, run 2026-12-07 18:51 EET by the lane 4 owner, six GETs, no
credentials.

---

## 4. SUPERSEDED - `programmes/aswatson/lanes/04-subdomains-and-misconfig.md` - "What we test", cache bullet

**Current bytes:**

```
- **Cache behaviour.** Whether a cacheable response varies on something the cache does not key (SYSTEM-MAP C14).
```

**Replacement:**

```
- **Cache behaviour.** Whether a cacheable response varies on something the cache does not key (SYSTEM-MAP C14) -
  **tested 2026-12-07 and negative on `/stores`**, see `04-evidence/c14-vary-key-2026-12-07.md`. A second route is worth
  the same four arms only if a lane has a reason to think the cache keys differ there.
```

**Evidence:** the same file as item 3.

---

## Not in this patch, and why

- The K37 and K5 rows in `_knowledge/targets/superdrug/MEASUREMENTS.md` and in `programmes/aswatson/LANES.md` are this
  lane's files and were updated directly in the same push as this patch.
- Any row whose staleness is a judgement call rather than a measurement is left alone. Four measured ones is the point;
  a sweep of everything would replace one kind of drift with another.
