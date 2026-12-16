# ZT-CDP-WIRE-NOTES - what the instrument can put on the wire, and what the estate refuses

Durable facts about `scripts/zt_cdp.py` on this box, measured by the transport lane on 2026-12-10. This file is the
instrument's own record: a lane that reads it before spending a lease does not rediscover a wall that is a property of
the tool or of the box rather than of the target.

## Two layers, and the record says which one carried the header

A header the browser will not send can be put on a request at two layers. They are not the same evidence, so the run
records the layer:

| layer | flag | what it does | what it costs |
| --- | --- | --- | --- |
| CDP | `--assert-header 'Name: value'` | adds the header with `Fetch.continueRequest`; `--strip-origin` drops the Origin the page would have sent | nothing: Chrome keeps its own TLS stack, so the edge sees this browser's request |
| proxy | `--proxy-server URL --proxy-log PATH` | a local proxy rewrites the header block | the TLS fingerprint: the edge sees the proxy's TLS stack carrying a browser's User-Agent |

The two are refused together, because a record that does not say which layer rewrote the request cannot be read by
anyone who was not in the run. Whichever layer carried it, the run fails rather than records unless the header is seen
in the wire view afterwards: `Network.requestWillBeSentExtraInfo` at the CDP layer, the proxy's own log at the proxy
layer. Every HAR entry that carried an asserted header, and `log._assertion`, record the layer, the headers and the
count.

`Host` at the CDP layer is refused at startup rather than at the wire: Chrome answers `-32602 "Unsafe header: Host"`,
which is a protocol error with a name. The proxy layer is the only route to `Host`, and it is the one that loses the
fingerprint.

## The wall on this estate is CORS, and the origin is the thing it refuses

The API's CORS allow-list names `www.superdrug.com` as the admitted origin and nothing else. Proven two ways from the
same tab on `onlinepharmacy.superdrug.com`, which does serve a real page here:

- a `POST` to `api.superdrug.com/api/v2/sd/forgottenpasswordtokens` with `Origin` intact returned **"Failed to fetch"**,
  the preflight refusing rather than a status;
- a plain cross-origin `GET` to the same API with no custom headers also returned **"Failed to fetch"**, and a `GET`
  needs no preflight, so that is the response carrying no `Access-Control-Allow-Origin` for that origin.

So the reset POST is reachable only from an origin the API names and the storefront is the one it names. Arm B's
preflight finding is the same wall from the other side: on this estate the preflight fails on the origin before it ever
argues about a header.

**Corrected 2026-12-10 03:20 EET, and the correction is the useful half.** This section first said the storefront was
"the one host this box is refused on", and that is not true of every lease: `www.superdrug.com` loaded for config-c from
this box at 03:14 and stayed up for the whole pass. So the storefront refusal is real and **lease-specific**, not
box-wide, and "a protected POST from a browser sits at 403" is a property of the lease rather than of the address. A
lease that lands on a refused storefront cannot carry a protected POST from that origin - acquire again rather than
write the route off. The original sentence is kept here because the fact that a lease can land on a refused storefront
is exactly what the next lane needs to know before it reads a 403 as the target's answer.

**Supersedes the earlier reading, kept with its date.** The first account of this, given on 2026-12-10, said the missing
piece was a warm session: `onlinepharmacy.superdrug.com` serves a real 319 KB page, `app` and `api` serve documents and
set validated `_abck` cookies, `www.superdrug.com` refuses every load, and with a real estate page loaded and the sensor
cookies in hand the reset POST was still 403 in 421 bytes. Those measurements stand and they are why the session was
ruled out. What they do not say is that the header work was the answer: the warm was never the missing piece, the origin
was. The narrower claim is the one the evidence supports.

## What a lane takes from this

A lane that wants a protected POST from a browser on this estate needs an origin the API's allow-list names, and no
amount of header work substitutes for it. Header assertion answers a different question - a header the browser forbids,
on a request the origin already permits.

The short form, for a lane in a hurry: the preflight fails on the origin before it ever argues about a header, so the
origin is the thing to fix and the header is not.
