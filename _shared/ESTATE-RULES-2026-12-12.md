# ESTATE RULES - two rules from Cloudinary recon that hold beyond the target

**What this is.** Two rules a lane should apply before it builds a control, both derived from measured behaviour on
Cloudinary today. They are written to sit in `_shared/` rather than in a programme folder, because neither is about
Cloudinary: one is about what a byte count proves, the other about what a status code proves.

---

## Rule 1 - A byte count is not a control on a delivery host until the request headers are pinned

**Measured, 2026-12-12, `res.cloudinary.com`:** one URL, `demo/image/upload/f_auto/sample.jpg`, three `Accept` headers,
same user agent:

| `Accept` | Bytes | Delivered format |
| --- | --- | --- |
| `image/avif,image/webp,image/*,*/*` | 38,161 | `image/avif` |
| `image/webp,*/*` | 46,116 | `image/webp` |
| `image/jpeg` | 87,162 | `image/jpeg` |

and every response carried `vary: Accept,User-Agent`.

**The rule.** On a host that negotiates content, the same URL is several objects. Before a lane uses "same size" or
"different size" as evidence, it must either hold `Accept` and `User-Agent` fixed and say so in the row, or state that it
did not. A size comparison across two clients - a `curl` and a browser, a script and a phone - proves nothing about the
resource; it proves the clients asked differently.

**How this was hit today.** The same shell measured 2,253 bytes under `curl` at 12:41 and 2,553 bytes in a browser at
12:49. Different host, different mechanism, same trap: the byte count moved because the client did, not because the
server did.

**What to use instead:** status codes, header presence or absence, body shape, and named error strings. All four survived
every read today; byte counts did not.

---

## Rule 2 - A status code means what that host's router says it means, and the three hosts differ

**Measured, 2026-12-12, three hosts:**

| Host | `404` means | `405` | Discriminator |
| --- | --- | --- | --- |
| `api.cloudinary.com` | the request did not resolve to a handler - **bad version, bad path or bad verb, all the same page** | never returned | none: the 404 page is identical for all three |
| `res.cloudinary.com` | missing asset (0 B octet-stream) **or** unknown cloud (563 B HTML) - two different 404s | never seen | body size and `x-cld-error` content |
| `api.aiven.io` | the route does not exist | returned, with `allow:` | **`x-response-time` present = application, absent = router** |

**The rule.** Read the status, then the headers, then the body - and never carry one host's grammar to another. On
Cloudinary's API a `404` is **not** evidence that a route is absent; on Aiven's API the same question is answered by
whether `x-response-time` is present, not by the status; on Cloudinary's delivery host a `404` has two meanings and the
body separates them.

**Why it matters:** a lane that reads a `404` as "not found" on `api.cloudinary.com` will conclude an endpoint is absent
when the verb was simply wrong. That is a false negative that costs a whole class, and it is invisible unless the host's
grammar is written down.

---

## Where these came from

`ROW-FORMAT-NEGOTIATION-2026-12-12.md` (rule 1) and `ROW-API-ROUTER-2026-12-12.md` + `ROW-I2-I3-2026-12-12.md` +
`TECH-MAP-2026-12-12.md` section 4b (rule 2), all in the Cloudinary recon set, all measured on listed hosts.

---

## Rule 3 - Re-run the control after the conclusion, not only before it

**Measured, 2026-12-12:** two rows were drawn from too few samples and both were wrong.

- **The edge split.** Four requests showed served assets from Cloudflare and refusals from Fastly, so I wrote "the
  outcome decides the edge". Thirteen requests later, `sample.jpg` - unchanged, untransformed - answered from Cloudflare
  at 08:57 and from `Cloudinary`/`cld-fastly` at 09:01. Both edges serve the host and which one answers moves.
- **The byte counts.** Two reads of the same shell gave 2,253 and 2,553 bytes; the cause was the client, not the server
  (rule 1). Then the unknown-cloud refusal measured 563 bytes at 08:57 and 555 bytes at 13:01 - same shape, eight bytes
  apart.

**The rule.** A control taken before a conclusion tests the observation. A control taken **after** the conclusion tests
the conclusion. The second is the one that catches generalisation, and it costs one request.

**What survives this test on Cloudinary's delivery host:** status codes, content types, `x-cld-error` content, and
whether an error echoes the caller's value. What does not: byte counts, and any single header value treated as a
property of the host rather than a sample of the moment.

**Practical form.** When a row's conclusion is "X always means Y", re-run the request that produced it once more after
writing the sentence, and put the repeat in the row. If the repeat disagrees, the row is wrong, not the repeat.
