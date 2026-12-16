# EVIDENCE.md - the header every lane evidence file opens with

Copy this block to the top of a new file under `programmes/<programme>/0*-evidence/`. The header is not decoration: the
register reads it, and a file without it is a lane working off the record.

```
map_row: <a SYSTEM-MAP.md id, e.g. G17 - or delete this line and keep the one below>
map_missing: <why no row covers this, when the map has none. Use one line, not a paragraph>
primitive: <a number from _knowledge/<stack>/PRIMITIVES.md or _knowledge/classes/PRIMITIVES.md>
date: <YYYY-MM-DD>
asset: <the host or path family measured>
class: <the class this belongs to, e.g. authz, business logic, transport>
lane: <the lane name in programmes/<programme>/LANES or lanes/>
owner: <the agent id that ran it>
```

**Exactly one of `map_row` or `map_missing`, and `primitive` always.** A file that names neither a row nor the absence of
one is refused by `scripts/zt_bind.py` for attempts and by the header check for evidence; a file that names a row which
does not exist in `SYSTEM-MAP.md` is refused as well. Naming a row and not the primitive is allowed only with a line
saying which one you used instead.

## What the body must carry, beyond the header

- **The status code beside every header row and every cache row.** A header read off a `404` is a fact about the 404
  handler, not about the host: on this estate the same host sends XFO, HSTS, CSP and XCTO on the JSON `200` and none of
  them on the 9-byte `404`. A row that does not name its status code will be corrected or thrown away.
- **The scope of every "no".** A sentence that says "no member response is publicly cacheable" is read as a statement about the
  estate. The count it was measured on lives in the table above it and does not travel with it: say what was looked at and how many -
  "no member response on these five endpoints" - or the next lane will close a chain on it.
- **An artifact path on every citation.** A result that reached you relayed, with no file to re-read, is marked `[relayed, no
  artifact]` in the row that cites it, and never given a date alone: a date is not something the next lane can open.
- **The transport**, named per section. `web_fetch`, page context in the browser, and the shell see different things, and
  a refusal on one is not a refusal on another.
- **The falsifier**, in one sentence: what result would make the whole file wrong.
- **The control**, for every positive. The production twin, the known-good path, the same request one minute earlier.

## Why this template exists

On 2026-12-07 a lane ran six hours with no map row and no primitive, because its own evidence file named a plan path that
does not exist (`04-subdomains-and-misconfiguration.md` for `04-subdomains-and-misconfig.md`) and nothing outside the plan
asked it for the binding. The rule was written; nothing echoed it and nothing checked it. This file is the echo, and
`scripts/evidence_header.py` is the check.
