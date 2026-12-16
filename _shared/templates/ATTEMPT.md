# ATTEMPT.md - the header an attempt file opens with

Copy this block as the **first lines of the file**, with nothing above it and no blank line inside it.
`scripts/zt_bind.py` reads `key: value` lines from line 1 until the first blank line, so a `# Title`
followed by a blank line above the fields is read as **no receipt at all**: the file is refused as if it
cited nothing, whatever the fields below say. On 2026-12-10 that is exactly what happened to
`programmes/cloudinary/sessions/2026-12-10-ca1-cross-tenant-admin-api.md`, which sat refused at 16 refusals
in the tree until the title was moved below the header block.

```
map_row: <one bare id from programmes/<slug>/SYSTEM-MAP.md, e.g. S2>
primitive: <one id from _knowledge/<stack>/PRIMITIVES.md, e.g. C52>
date: <YYYY-MM-DD>, <HH:MM>-<HH:MM> <TZ>
lane: <the lane name>
target: <the programme, and the engagement it is bound to>
class: <the class this belongs to, e.g. AUTHZ-OBJECT>
owner: <the agent id that ran it>
```

**The date line carries the window, not only the day.** His rule is that a path is ground for twelve to twenty-four
hours rather than minutes (2026-12-07 02:55:54, again 2026-12-09 03:03:19 and 08:37:05), and a duration nobody wrote
down is not a duration that was long: `scripts/attempt-depth.py` refuses an attempt whose date line records no time
range, and an attempt with no window at all. Until 2026-12-10 this template asked only for a date, so every attempt
written before it is counted as backlog rather than refused - the rule starts with the day this line changed.

**Two field shapes, both legal, and one of them is for a target with no map yet.**

- `map_row:` and `primitive:` - the target has a `SYSTEM-MAP.md` and the attempt cites the row it attacks.
- `map_missing: SYSTEM-MAP.md absent - <one line saying why>` and `primitive:` - the target has no map.
  This is debt the gate counts, not a pass, and it cannot be used without a primitive.
- `primitive: none` with `primitive_reason: <why>` - no library row describes what the attempt did. Legal,
  and counted as debt.

**`map_row:` takes one bare id matching `^[A-Z]{1,2}\d+$`.** A parenthetical, a filename, a second id, or a
sentence after the id reads as a missing row. The prose that explains the binding belongs in the body, in a
sentence that opens with **The binding.**, not in the field.

**Write the clock from the artefact, not from memory.** The body carries the window the run occupied, taken
from the log's own timestamps, and the falsifier in one sentence. A header with no clock in the body cannot
be audited, and an auditor reads it as work that was not timed.

**Check it before you commit, on the file itself:**

```
python3 scripts/zt_bind.py --repo . | grep -E '<your file>|zt-bind/1'
```

The summary line reads `attempts <n>  bound <n>  refused <n>`. Your file is bound when it stops appearing in
the `REFUSED` lines; the count moving up by one is the proof, and "I changed the template" is not.
