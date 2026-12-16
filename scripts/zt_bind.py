#!/usr/bin/env python3
"""zt_bind - rule 61: an attempt names the map row it attacks and the primitive it uses.

An *attempt* is a markdown file at ``programmes/<slug>/attempts/<anything>.md`` whose first
lines are ``key: value`` pairs, ended by the first blank line::

    map_row: D10
    primitive: 7
    asset: api.example.com
    class: authorization

    What was tried, what came back.

``map_row`` names a row id in ``programmes/<slug>/SYSTEM-MAP.md`` (a letter family and a
number, such as ``I1``, ``D10``, ``E4``, ``G17``, ``X2``, ``C8``). ``primitive`` names the
number of a row in the repo-level library at ``_knowledge/<stack>/PRIMITIVES.md``, cited through the
programme's mapping in ``programmes/<slug>/KNOWLEDGE.md``. A primitive may also be cited by its
``C<n>`` id from ``_knowledge/classes/PRIMITIVES.md``: that table holds class rows the stack files
do not, and a shape they do not cover is exactly the one a new target tends to have.

A target can be new, and then there is no map row to cite: SYSTEM-MAP.md is written at a later
stage of METHOD than the attempt that first lands on the host. The legal form for that is
``map_missing: SYSTEM-MAP.md absent - <why>`` in the header **with** a ``primitive:``, and nothing
else changes: the primitive is the half of rule 61 that catches a mistake in the shape, the map row
is the half that catches an invented target, so the primitive is still required and the missing map
is recorded as debt in ``_shared/BINDING-LOG.md`` and in this tool's summary line, where a gate
counts it. The form is legitimate only while the folder has no map; once SYSTEM-MAP.md exists the
attempt cites a row like any other, and the debt count is expected to fall to zero rather than sit
there.

What it refuses, and why each refusal is a signal rather than noise:

  * neither line present                -> the attempt was not bound to anything
  * map_row names a row the map lacks    -> the map has a hole, or the lane misread it
  * primitive names a number the library or the programme's mapping lacks
  * only one of the two cited while both files exist here
  * ``map_missing:`` with no primitive           -> a new target bound to nothing
  * ``map_missing:`` where SYSTEM-MAP.md exists  -> the map is right there; cite the row
  * ``map_missing:`` and a ``map_row:`` together -> one or the other

A refusal does not fail the build. It is written to ``_shared/BINDING-LOG.md`` grouped by
reason and by the citation that could not be found, so three refusals naming the same missing
row read as one hole in the map instead of three lines nobody opens. Every refusal carries
the next action: the nearest existing rows to cite, or that the row needs adding and who adds
it (the lane that owns the map; main routes the file).

Usage:
    python3 scripts/zt_bind.py --repo . --write     # classify, refresh BINDING-LOG.md
    python3 scripts/zt_bind.py --repo . --strict    # exit 1 if anything was refused
    python3 scripts/zt_bind.py selftest             # the cases this file must get right
    python3 scripts/zt_bind.py --repo . --strict --prove  # what the gate runs: cases, then the tree
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys

MAP_ROW = re.compile(r"^\|\s*([A-Z]{1,2}\d+)\s*\|")
PRIM_ROW = re.compile(r"^\|\s*(\d+)\s*\|")
FAMILY = re.compile(r"^([A-Z]{1,2})(\d+)$")

FAMILY_MEANING = {
    "I": "identity inventory",
    "D": "identifier",
    "E": "token edge",
    "G": "trust gap",
    "X": "map row",
    "C": "ranked chain",
}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def map_rows(root, slug):
    """The row ids a programme's SYSTEM-MAP.md actually holds, or None if there is no file."""
    p = os.path.join(root, "programmes", slug, "SYSTEM-MAP.md")
    if not os.path.exists(p):
        return None
    return sorted({m.group(1) for m in (MAP_ROW.match(l) for l in read(p).splitlines()) if m})


def library_primitives(root):
    """Every primitive number the repo-level library holds, across all stacks."""
    lib = os.path.join(root, "_knowledge")
    nums = set()
    if not os.path.isdir(lib):
        return nums
    for stack in sorted(os.listdir(lib)):
        p = os.path.join(lib, stack, "PRIMITIVES.md")
        if os.path.isfile(p):
            nums |= {int(m.group(1)) for m in (PRIM_ROW.match(l) for l in read(p).splitlines()) if m}
    return nums


def primitives(root, slug):
    """The primitive numbers available here, or None if no table exists anywhere.

    The library lives at the repo root, ``_knowledge/<stack>/PRIMITIVES.md``, one file per
    stack and class, and a programme's own ``KNOWLEDGE.md`` is a mapping of which of those
    rows apply to that target and what has been measured on it. Both are read, because the
    mapping is allowed to carry a target-specific row the library does not have.
    """
    nums = set()
    found = False
    kdir = os.path.join(root, "_knowledge")
    if os.path.isdir(kdir):
        for stack in sorted(os.listdir(kdir)):
            p = os.path.join(kdir, stack, "PRIMITIVES.md")
            if os.path.isfile(p):
                found = True
                nums |= {int(m.group(1)) for m in (PRIM_ROW.match(l) for l in read(p).splitlines()) if m}
    p = os.path.join(root, "programmes", slug, "KNOWLEDGE.md")
    if os.path.isfile(p):
        found = True
        nums |= {int(m.group(1)) for m in (PRIM_ROW.match(l) for l in read(p).splitlines()) if m}
    return sorted(nums) if found else None


ID_ROW = re.compile(r"^\|\s*(C\d+)\s*\|")

CLASS_ROW = re.compile(r"^\|\s*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+)\s*\|")
CLASS_ID = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+$")


def class_row_ids(root):
    """The row ids the class files hold: `_knowledge/classes/**/*.md`, id in the first cell.

    A class row is citable the same way a `C<n>` row is, because it is the row the attempt
    actually used. `IDOR-5` is a row in `_knowledge/classes/knowledge/IDOR-ADMIN.md`; before this
    namespace existed the binder refused it, and one attempt replaced the correct row with `C52`
    to get past the binder. A correct citation refused is worse than a wrong one accepted.
    """
    base = os.path.join(root, "_knowledge", "classes")
    ids = set()
    if not os.path.isdir(base):
        return ids
    for dirpath, _dirs, files in os.walk(base):
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            for line in read(os.path.join(dirpath, name)).splitlines():
                m = CLASS_ROW.match(line)
                if m:
                    ids.add(m.group(1))
    return ids


def library_ids(root):
    """The C-row ids the library holds, which are citable the same way a number is."""
    lib = os.path.join(root, "_knowledge")
    ids = set()
    if not os.path.isdir(lib):
        return ids
    for stack in sorted(os.listdir(lib)):
        p = os.path.join(lib, stack, "PRIMITIVES.md")
        if os.path.isfile(p):
            ids |= {m.group(1) for m in (ID_ROW.match(l) for l in read(p).splitlines()) if m}
    return ids


def stacks(root):
    """The stacks the library holds, for the next-action text."""
    kdir = os.path.join(root, "_knowledge")
    if not os.path.isdir(kdir):
        return []
    return sorted(d for d in os.listdir(kdir)
                  if os.path.isfile(os.path.join(kdir, d, "PRIMITIVES.md")))


def stack_rows(root):
    """Row numbers per stack library: `_knowledge/<stack>/PRIMITIVES.md`, first cell an integer.

    A stack row is citable by name - `mattermost row 85`, `mattermost-85`, `row 86 of the
    mattermost library`, or the file path with `row 85` beside it - because a row that is the
    right row and cannot be named is the format failing, not the author. Added 2026-12-09: the
    measurement found 0 of 130 finding and report files citing a row, and one of them had a row
    that described it exactly (mattermost 85) and no way to name it.
    """
    out = {}
    kdir = os.path.join(root, "_knowledge")
    if not os.path.isdir(kdir):
        return out
    for stack in sorted(os.listdir(kdir)):
        p = os.path.join(kdir, stack, "PRIMITIVES.md")
        if os.path.isfile(p):
            nums = {int(m.group(1)) for m in (PRIM_ROW.match(l) for l in read(p).splitlines()) if m}
            if nums:
                out[stack] = nums
    return out


def parse_attempt(path):
    """The header block of an attempt: key: value lines up to the first blank line."""
    fields, body = {}, []
    for i, line in enumerate(read(path).splitlines()):
        if not line.strip():
            body = read(path).splitlines()[i + 1:]
            break
        m = re.match(r"^([a-z_]+)\s*:\s*(.*)$", line.strip())
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields, "\n".join(body).strip()


def nearest(cited, rows):
    """The rows a lane should cite instead: same family first, nearest number, at most three."""
    m = FAMILY.match(cited)
    if not m:
        return rows[:3]
    fam = m.group(1)
    same = sorted((r for r in rows if r.startswith(fam) and FAMILY.match(r)),
                  key=lambda r: abs(int(FAMILY.match(r).group(2)) - int(m.group(2))))
    others = [r for r in rows if r not in same]
    return (same + others)[:3]


def classify(fields, rows, prims, ids=None):
    """(bound, reason, next_action, map_debt) for one attempt.

    Two legal forms, and one of them is for a target that is new:

      * ``map_row:`` and ``primitive:`` - the target has a SYSTEM-MAP.md and the attempt cites the
        row it attacks and the library row it comes from. This is the original form.
      * ``map_missing: SYSTEM-MAP.md absent - <why>`` and ``primitive:`` - the target has no map yet,
        because the map is written at a later stage of METHOD than the attempt. The primitive is what
        keeps this bound to the library; the missing map is recorded as debt a gate can count, so it
        cannot quietly become the permanent state. Without the primitive this form is not available:
        the map row catches an invented target, and the primitive catches a mistake in the shape, so an
        attempt that cites neither is still refused.
      * ``primitive: none`` with ``primitive_reason: <why>`` - no row in the library describes what
        the attempt actually did. This is legal and it is debt, counted in this tool's summary the
        way the map debt is. It exists because the form above forces a lane with a genuinely new
        shape to cite the nearest row, and a nearest row reads afterwards as a class we have
        measured: perlego's HTML sitemap measurement was bound to C37, a certificate row, and the
        attempt's own note had to say "the nearest row" to stop the citation lying. A stated gap is
        cheaper than a false citation (ruling by main, 2026-12-09).
    """
    cited_row = fields.get("map_row", "").strip()
    cited_prim = fields.get("primitive", "").strip()
    missing = (fields.get("map_missing", "").strip() or fields.get("missing", "").strip())
    new_target = bool(missing) and "system-map" in missing.lower()
    ids = ids or set()

    no_row = cited_prim.lower() in ("none", "no-row", "no_row")
    if no_row:
        if cited_row:
            return (False, "declares that no row applies and also cites a map row",
                    "keep the row if the map names the thing, or drop `map_row:` and say why no row "
                    "in _knowledge/classes/PRIMITIVES.md describes it", False)
        why = fields.get("primitive_reason", "").strip()
        if len(why.split()) < 4:
            return (False, "declares that no library row applies and gives no reason",
                    "add `primitive_reason: <why no row describes this>`; a no-row binding is counted "
                    "as debt, so it needs a reason a reader can weigh", False)
        return (True, None, None, True)

    if not fields:
        # Added 2026-12-10, from an attempt that cited both keys correctly and was refused anyway: the header
        # block ends at the first blank line, so a markdown title on line one, or a blank line before the keys,
        # hides the whole block and this tool then reports a missing citation that is present. A refusal that
        # misnames its own cause sends the lane to look for something that is not missing.
        return (False, "the header block ended before any key was read",
                "put the `key: value` lines at the very top of the file, with no markdown heading above them and one "
                "blank line after the block: a `#` title on the first line, or a blank line before the keys, ends the "
                "block before anything is read. Values are bare - `map_row: E14` - with any explanation in the prose "
                "below the blank line", False)

    if not cited_row and not cited_prim and not new_target:
        fams = sorted({FAMILY.match(r).group(1) for r in (rows or []) if FAMILY.match(r)})
        where = ("the map's families here are " + ", ".join(fams)) if fams else "this folder has no map yet"
        return (False, "no map row and no primitive cited",
                f"add `map_row:` (one of: {', '.join((rows or [])[:3])}) and `primitive:`; {where}", False)

    if new_target:
        if rows is not None:
            return (False, "declares the map missing, and this folder has a SYSTEM-MAP.md",
                    "cite `map_row:` from it: the map exists here, so the new-target form does not apply", False)
        if cited_row:
            return (False, "cites a map row and declares the map missing",
                    "keep one: `map_row:` when the row exists, `map_missing:` when the map does not", False)
        if not cited_prim:
            near = ", ".join(str(x) for x in (prims or [])[:3]) or "none"
            return (False, "new target, no map, and no primitive: bound to nothing",
                    f"add `primitive:` (library numbers {near}; a `C<n>` row from "
                    "_knowledge/classes/PRIMITIVES.md also counts, and a shape the stack files do not cover "
                    "lives there). The missing map is the debt; the primitive is the citation", False)
    elif cited_row and rows is None:
        return (False, "cites a map row but this folder has no SYSTEM-MAP.md",
                "say `map_missing: SYSTEM-MAP.md absent - <why>` in the header instead of a row id, and cite "
                "the primitive", False)
    elif cited_row and cited_row not in rows:
        return (False, f"map row not in the map: {cited_row}",
                "cite " + ", ".join(nearest(cited_row, rows)) + ", or the row needs adding to "
                "SYSTEM-MAP.md and the lane that owns the map adds it (main routes the file). "
                "`map_row:` takes one bare id (`^[A-Z]{1,2}\\d+$`): a parenthetical, a filename or a second id in "
                "that field reads as a missing row, and a bare id means `programmes/<slug>/SYSTEM-MAP.md` and "
                "nothing else, because map ids are file-local (`_knowledge/CONTRACT.md` section 8)", False)

    if cited_prim:
        if cited_prim.isdigit():
            if prims is None:
                return (False, "cites a primitive but this folder has no KNOWLEDGE.md",
                        "say `missing: KNOWLEDGE.md` in the header instead of a number, and cite the row", False)
            n = int(cited_prim)
            if n not in prims:
                near = ", ".join(str(x) for x in sorted(prims, key=lambda x: abs(x - n))[:3])
                return (False, f"primitive not in the library: {n}",
                        f"cite {near}, or the primitive needs adding to _knowledge/<stack>/PRIMITIVES.md by the "
                        f"lane that owns that stack, and main routes the file", False)
        elif re.match(r"^C\d+$", cited_prim) or CLASS_ID.match(cited_prim):
            if not ids:
                # Found 2026-12-09 by deleting the class tree: the guard below was `if ids and ...`, so an absent
                # library made every C-id bind and the gate went quiet instead of red. A citation nothing can resolve
                # is the refusal, and the reason says which file is missing rather than which row.
                return (False, "the class library is absent: no row id under _knowledge/classes/ resolves, so this "
                               "citation cannot be checked",
                        "restore _knowledge/classes/PRIMITIVES.md (and the class files beside it) - a citation no "
                        "table can resolve is not a binding, and an absent library is not a clean tree", False)
            if cited_prim not in ids:
                near = ", ".join(sorted(ids)[:3])
                return (False, f"primitive row not in the library: {cited_prim}",
                        f"cite one of {near}, or the row needs adding to _knowledge/<stack>/PRIMITIVES.md "
                        f"or to the class file that owns it under _knowledge/classes/knowledge/", False)
        else:
            return (False, f"primitive is not a row: {cited_prim}",
                    "cite the row's number, its `C<n>` id from _knowledge/classes/PRIMITIVES.md, or a class "
                    "row id such as `IDOR-5` from _knowledge/classes/knowledge/<CLASS>.md", False)

    if new_target:
        return (True, None, None, True)
    if cited_row and not cited_prim and prims is not None:
        return (False, "cites only one of the two, and both files exist here",
                "add `primitive:` from the mapping table in KNOWLEDGE.md", False)
    if cited_prim and not cited_row and rows is not None:
        return (False, "cites only one of the two, and both files exist here",
                "add `map_row:` from SYSTEM-MAP.md", False)
    return (True, None, None, False)


def second_copies(root):
    """Files outside the library that restate numbered primitive rows.

    The knowledge table is the harness's own reference: the gate, the generator and the
    loop-back all read `_knowledge/<stack>/PRIMITIVES.md`. A programme's `KNOWLEDGE.md` is a
    mapping onto that table, so numbered primitive rows in one are a second copy, which is a
    defect: two copies drift and then two gates disagree.
    """
    out = []
    kdir = os.path.join(root, "_knowledge")
    if not os.path.isdir(kdir):
        return out
    progs = os.path.join(root, "programmes")
    if not os.path.isdir(progs):
        return out
    for slug in sorted(os.listdir(progs)):
        for name in ("KNOWLEDGE.md", "PRIMITIVES.md"):
            p = os.path.join(progs, slug, name)
            if not os.path.isfile(p):
                continue
            text = read(p)
            rows = len([l for l in text.splitlines() if PRIM_ROW.match(l)])
            if rows >= 5 and "_knowledge/" not in text:
                out.append({"file": f"programmes/{slug}/{name}", "rows": rows})
    return out


def collect(root):
    """Every attempt in the estate, classified."""
    out = []
    progs = os.path.join(root, "programmes")
    if not os.path.isdir(progs):
        return out
    ids = library_ids(root) | class_row_ids(root)
    for slug in sorted(os.listdir(progs)):
        d = os.path.join(progs, slug, "attempts")
        if not os.path.isdir(d):
            continue
        rows, prims = map_rows(root, slug), primitives(root, slug)
        for name in sorted(os.listdir(d)):
            if not name.endswith(".md"):
                continue
            fields, _ = parse_attempt(os.path.join(d, name))
            bound, reason, action, map_debt = classify(fields, rows, prims, ids)
            out.append({"slug": slug, "file": f"programmes/{slug}/attempts/{name}",
                        "bound": bound, "reason": reason, "action": action, "map_debt": map_debt,
                        "no_row": fields.get("primitive", "").strip().lower() in ("none", "no-row", "no_row"),
                        "kind": reason.split(":")[0] if reason else None,
                        "lane": fields.get("lane") or slug,
                        "cited": fields.get("map_row") or (("primitive " + fields["primitive"])
                                                           if fields.get("primitive") else "-"),
                        "date": fields.get("date") or ""})
    return out


def copies_section(root):
    copies = second_copies(root)
    out = ["", "## Second copies of the primitive table", "",
           "The table lives in `_knowledge/<stack>/PRIMITIVES.md` and everything reads it there.", ""]
    if copies:
        out += ["| File | Numbered rows | Why it is a defect |", "| --- | --- | --- |"]
        for c in copies:
            out.append(f"| `{c['file']}` | {c['rows']} | a second copy of the table; it should map onto "
                       f"`_knowledge/` instead |")
    else:
        out.append("None: no programme file restates numbered primitive rows.")
    return out


def render(attempts, today, root):
    refused = [a for a in attempts if not a["bound"]]
    bound = [a for a in attempts if a["bound"]]
    todays = [a for a in refused if a["date"] == today]
    lines = [
        "# BINDING-LOG",
        "",
        "Attempts refused before they were spent, grouped so a pattern is visible in a minute.",
        "Written by `scripts/zt_bind.py --write` on every harness run. Not a queue, and not a claim.",
        "A refusal here is a red build: `scripts/gate-loop.py` runs this gate with `--strict`, so an",
        "attempt refused in this file stops the push. That is deliberate - an attempt bound to nothing",
        "is a record the estate cannot carry - and the fix is the map row or the primitive, never this file.",
        "",
        f"**{today}: {len(todays)} refused, {len(bound)} bound.**",
        "",
    ]
    debt = [a for a in bound if a.get("map_debt")]
    if debt:
        lines += ["## Map debt", "",
                  "Bound on a primitive with no `SYSTEM-MAP.md`, which is the legal form for a target that is new.",
                  "The count has to fall: either the lane writes the map, and the attempt becomes an ordinary one,",
                  "or the target stops being worked. This section is the count a gate reads.", "",
                  "| Attempt | Programme | Header date |", "| --- | --- | --- |"]
        for a in debt:
            lines.append(f"| `{a['file']}` | {a['slug']} | {a['date'] or 'undated'} |")
        lines += ["", f"**map debt: {len(debt)} attempt(s) standing on a map that does not exist.**", ""]
    if todays:
        counts = {}
        for a in todays:
            counts[a["kind"]] = counts.get(a["kind"], 0) + 1
        top = max(counts.items(), key=lambda kv: kv[1])
        lines += [f"Most frequent reason today: `{top[0]}` ({top[1]}).", ""]
        repeats = {}
        for a in todays:
            repeats[(a["lane"], a["kind"])] = repeats.get((a["lane"], a["kind"]), 0) + 1
        bad = [(k, v) for k, v in repeats.items() if v > 1]
        for (lane, kind), n in sorted(bad, key=lambda kv: -kv[1]):
            lines += [f"**Repeat refusal, and this is a lane problem not a map one:** `{lane}` refused "
                      f"{n} times today for `{kind}`.", ""]
    if not attempts:
        lines += ["No attempt has been written yet. The record format is in every lane brief: a header of "
                  "`map_row:` and `primitive:` lines, then what was tried.", ""]
        lines += copies_section(root)
        return "\n".join(lines)

    lines += ["## By reason", "", "| Reason | Count | Attempts |", "| --- | --- | --- |"]
    by_reason = {}
    for a in refused:
        by_reason.setdefault(a["kind"], []).append(a["file"])
    for reason, files in sorted(by_reason.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        lines.append(f"| {reason} | {len(files)} | {', '.join(files[:3])}"
                     + (f" +{len(files) - 3}" if len(files) > 3 else "") + " |")

    lines += ["", "## The citation that could not be found", "",
              "| Cited | Count | Attempts |", "| --- | --- | --- |"]
    by_cited = {}
    for a in refused:
        if a["cited"] != "-":
            by_cited.setdefault(a["cited"], []).append(a["file"])
    if by_cited:
        for cited, files in sorted(by_cited.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            lines.append(f"| `{cited}` | {len(files)} | {', '.join(files[:3])}"
                         + (f" +{len(files) - 3}" if len(files) > 3 else "") + " |")
    else:
        lines.append("| - | 0 | every refusal today was for citing nothing at all |")

    lines += copies_section(root)
    lines += ["", "## By lane", "", "| Lane | Refused | Reasons |", "| --- | --- | --- |"]
    by_lane = {}
    for a in refused:
        by_lane.setdefault(a["lane"], []).append(a["kind"])
    for lane, kinds in sorted(by_lane.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        counts = {}
        for k in kinds:
            counts[k] = counts.get(k, 0) + 1
        detail = ", ".join(f"{k} x{n}" for k, n in sorted(counts.items(), key=lambda kv: -kv[1]))
        flag = " **(repeat - lane problem)**" if max(counts.values()) > 1 else ""
        lines.append(f"| `{lane}` | {len(kinds)} | {detail}{flag} |")

    lines += ["", "## What to do next", ""]
    seen = set()
    for a in refused:
        if a["kind"] in seen:
            continue
        seen.add(a["kind"])
        detail = f" (last: {a['reason']})" if a["reason"] != a["kind"] else ""
        lines.append(f"- **{a['kind']}**{detail} - {a['action']}")
    lines.append("")
    return "\n".join(lines)


def selftest():
    rows = ["D1", "D2", "D10", "I1", "E1"]
    prims = [1, 2, 3]
    ids = {"C46", "IDOR-5"}
    new = {"map_missing": "SYSTEM-MAP.md absent - the target is new, the map is written after the attempt"}
    cases = [
        # (fields, rows, prims, want_bound, want_reason, want_debt)
        ({}, rows, prims, False, "the header block ended before any key was read", False),
        # a header that carries keys but neither of the two that bind: the old message, still correct here
        ({"asset": "api.example.com", "class": "transport"}, rows, prims, False,
         "no map row and no primitive cited", False),
        ({"map_row": "D99", "primitive": "1"}, rows, prims, False, "map row not in the map: D99", False),
        ({"map_row": "D10", "primitive": "1"}, rows, prims, True, None, False),
        ({"map_row": "D10"}, rows, prims, False,
         "cites only one of the two, and both files exist here", False),
        # the new-target form: a primitive and a declared missing map is legal, and is debt
        (dict(new, primitive="1"), None, prims, True, None, True),
        (dict(new, primitive="C46"), None, prims, True, None, True),
        # ... and it is not a way around the primitive
        (dict(new), None, prims, False, "new target, no map, and no primitive: bound to nothing", False),
        (dict(new, primitive="9"), None, prims, False, "primitive not in the library: 9", False),
        (dict(new, primitive="C99"), None, prims, False, "primitive row not in the library: C99", False),
        # the class-file namespace: the row an attempt actually used, cited by its own id
        ({"map_row": "D10", "primitive": "IDOR-5"}, rows, prims, True, None, False),
        ({"map_row": "D10", "primitive": "IDOR-9"}, rows, prims, False,
         "primitive row not in the library: IDOR-9", False),
        # the form is for a missing map only
        (dict(new, primitive="1"), rows, prims, False,
         "declares the map missing, and this folder has a SYSTEM-MAP.md", False),
        (dict(new, map_row="D10", primitive="1"), None, prims, False,
         "cites a map row and declares the map missing", False),
        # the no-row-applies state: legal with a stated reason, debt either way, and never a silent
        # mapping to the nearest row
        (dict(new, primitive="none",
              primitive_reason="no row in the library describes enumerating a site's HTML sitemap pages"),
         None, prims, True, None, True),
        (dict(new, primitive="none"), None, prims, False,
         "declares that no library row applies and gives no reason", False),
        (dict(new, map_row="D10", primitive="none",
              primitive_reason="no row describes enumerating a site's HTML sitemap pages"),
         None, prims, False, "declares that no row applies and also cites a map row", False),
    ]
    ok = 0
    for fields, r, pr, want_bound, want_reason, want_debt in cases:
        bound, reason, _, debt = classify(fields, r, pr, ids)
        if bound == want_bound and reason == want_reason and debt == want_debt:
            ok += 1
            print(f"PASS  {fields or '{}'} -> bound={bound} debt={debt} reason={reason}")
        else:
            print(f"FAIL  {fields} -> bound={bound} debt={debt} reason={reason}, "
                  f"wanted {want_bound}/{want_debt}/{want_reason}")
    print(f"selftest: {ok}/{len(cases)} cases hold")
    return 0 if ok == len(cases) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", nargs="?", default="run", choices=["run", "selftest"])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true", help="refresh _shared/BINDING-LOG.md")
    ap.add_argument("--strict", action="store_true", help="exit 1 if anything was refused")
    ap.add_argument("--prove", action="store_true",
                    help="run the refusal cases first and exit 1 if any of them stops holding")
    a = ap.parse_args(argv)
    if a.command == "selftest":
        return selftest()
    if a.prove and selftest() != 0:
        return 1

    attempts = collect(a.repo)
    today = dt.date.today().isoformat()
    refused = [x for x in attempts if not x["bound"]]
    for x in refused:
        print(f"REFUSED {x['file']}: {x['reason']} -> {x['action']}")
    debt = [x for x in attempts if x.get("map_debt")]
    for x in debt:
        print(f"MAP-DEBT {x['file']}: bound on {x['cited']} with no SYSTEM-MAP.md, header date "
              f"{x['date'] or 'undated'}")
    oldest = min((x["date"] for x in debt if x["date"]), default="")
    no_row = [x for x in attempts if x.get("no_row")]
    print(f"zt-bind/1  attempts {len(attempts)}  bound {len(attempts) - len(refused)}  refused {len(refused)}"
          f"  map debt {len(debt)}" + (f" (oldest {oldest})" if oldest else "")
          + f"  no-row debt {len(no_row)}" + (": " + ", ".join(sorted(x["file"] for x in no_row)) if no_row else ""))
    if a.write:
        p = os.path.join(a.repo, "_shared", "BINDING-LOG.md")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(render(attempts, today, a.repo))
        print(f"wrote {p}")
    if a.strict and refused:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
