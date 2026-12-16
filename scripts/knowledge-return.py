#!/usr/bin/env python3
"""knowledge-return - the return edge: an attempt's verdict lands in the class row it came from.

Every other edge in this estate has a carrier. `scripts/zt_bind.py` binds an attempt to the map row
and the primitive it cites. `scripts/knowledge-result.py` writes a measurement into a primitive row
when a lane runs it by hand. Nothing reads the `primitive:` off an attempt and writes the outcome back
into the class row that primitive reaches, so `_knowledge/classes/knowledge/` reads as built and
unused: on 2026-12-08 every `Tested against` cell in it was blank.

What this does, for every `programmes/<slug>/attempts/*.md`:

  1. reads the header - `primitive:`, and `map_row:` or `map_missing:` - with the same parse
     `zt_bind.py` uses, so an attempt the binder accepts is an attempt this reads;
  2. resolves the primitive against the axis that owns its id:
       * a bare number is a row on the stack axis, in `_knowledge/<stack>/PRIMITIVES.md`, and the
         stack is the one `_knowledge/classes/knowledge/CROSSWALK.json` gives for that programme;
       * a `C<n>` id is a row on the class axis, in `_knowledge/classes/PRIMITIVES.md`;
       * a class-local id such as `IDOR-5` is a row in one of the class files under
         `_knowledge/classes/knowledge/`, found by the id it carries;
  3. resolves the class row:
       * a stack row reaches the class rows whose section 4 reach table names `<stack> <n>` in its
         `Rows on our stacks that reach it` cell. One primitive reaching two class rows is the data's
         many side, not this script's guess, and each row it reaches is written;
       * a `C<n>` id is itself a class row;
  4. takes the attempt's verdict - a `**Verdict.**` paragraph, a `verdict:` line, or a `## Result`
     section - and writes `<target>, <date>: <verdict> (<attempt file>)` into that class row's
     `Tested against` cell. A class file whose reach table has no such column gets one; the column is
     the cell this writes into and nothing else in the file moves.

What it refuses, and why a refusal is the point rather than noise:

  * no `primitive:`                       -> the attempt is bound to nothing and lands nowhere
  * a primitive that is not an id          -> `primitive: none - ...` is a sentence, not a row
  * a programme in no crosswalk entry      -> add the row to CROSSWALK.json; do not guess a stack
  * a stack row in none of the stacks      -> the number is from another axis, or misread
  * a stack row that no class row reaches  -> a finding: the class files are keyed by published
                                              technique, and this row has no reach entry. The fix is
                                              a reach row written by the lane that owns the class
                                              file - unless the row is named in the reach debt file
                                              (`_shared/KNOWLEDGE-REACH-DEBT.md`), which is a row whose
                                              own source carries no request to build a class file on.
                                              That row is counted debt, printed as DEBT with its id and
                                              reason on every run, not a refusal. The list is closed to
                                              new entries and its header count is checked against it
                                              file, not a row invented here
  * a class id that is not in the library   -> `C<n>` in the axis, or a class-local id in a class
                                              file: the class axis has no such row
  * no verdict and no result section       -> an attempt with no outcome cannot land one
  * a verdict containing a pipe            -> it would break the table
  * a malformed reach table                -> the script does not guess which cell is which column

An attempt can refuse for more than one reason, and every reason is printed: a missing verdict does
not hide a primitive that no class row reaches. A refusal keeps the file unchanged and the run exits
1. An attempt is never silently skipped - a skip is what this replaces.

Usage:
    python3 scripts/knowledge-return.py --repo .                  # report what would land
    python3 scripts/knowledge-return.py --repo . --write          # land it
    python3 scripts/knowledge-return.py --repo . --json           # the resolution, one object
    python3 scripts/knowledge-return.py selftest                  # the cases this file must get right
    python3 scripts/knowledge-return.py --repo . --write --prove  # cases, then the tree

Exit: 0 every attempt landed or was already landed / 1 anything refused / 2 the tree cannot be read.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile

CROSSWALK = "_knowledge/classes/knowledge/CROSSWALK.json"
CLASS_DIR = "_knowledge/classes/knowledge"
CLASS_AXIS = "_knowledge/classes/PRIMITIVES.md"
DEBT_MD = os.path.join("_shared", "KNOWLEDGE-REACH-DEBT.md")
COLUMN = "Tested against"
HEADER_KEY = re.compile(r"^([a-z_]+)\s*:\s*(.*)$")
NUM_ROW = re.compile(r"^\|\s*(\d+)\s*\|")
CID_ROW = re.compile(r"^\|\s*(C\d+)\s*\|")
CLASS_LOCAL_ID = re.compile(r"^[A-Z]+-\d+$")
VERDICT_MARK = re.compile(r"^\s*(?:\*\*)?(?:verdict|result)(?:\*\*)?\s*[:.]", re.I)
RESULT_HEADING = re.compile(r"^#{2,3}\s*(?:the\s+)?(?:verdict|result)\b", re.I)
HEADING = re.compile(r"^#{1,6}\s")
SEPARATOR = re.compile(r"^\|[\s:\-|]+\|$")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def cells_of(line):
    return line.split("|")[1:-1]


def rebuild(cells):
    return "|" + "|".join(cells) + "|"


def header_of(text):
    """The `key: value` block every attempt opens with, ended by the first blank line."""
    fields = {}
    for line in text.splitlines():
        if not line.strip():
            break
        m = HEADER_KEY.match(line.strip())
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields


def _clean(text):
    text = text.replace("**", "")
    text = re.sub(r"^\s*(?:verdict|result)\s*[:.]\s*", "", text, flags=re.I)
    text = " ".join(text.split())
    # the reach cell is a glance; the attempt file holds the full verdict and the control
    if len(text) > 260:
        # cut on a sentence: a cell that stops mid-clause reads as the lane's own prose, and an
        # ellipsis in front of a citation is invisible to anyone skimming the table. Only when the
        # first sentence alone overruns the limit does the cell fall back to a marked excerpt.
        cut = text[:260].rsplit(". ", 1)[0]
        text = (cut + ".") if cut else text[:260].rsplit(" ", 1)[0] + " …"
    return text


def verdict_of(text):
    """The attempt's outcome: a verdict marker, or a Result section. None when it records neither."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if VERDICT_MARK.match(line):
            out = [line]
            for nxt in lines[i + 1:]:
                if not nxt.strip():
                    break
                out.append(nxt)
            return _clean(" ".join(out))
    for i, line in enumerate(lines):
        if RESULT_HEADING.match(line):
            paras = _paragraphs(lines[i + 1:])
            if not paras:
                return None
            # the estate's attempts lead the conclusion with a bold sentence; take it when it is there
            bold = [p for p in paras if p.startswith("**")]
            return _clean(bold[0] if bold else paras[0])
    return None


def _paragraphs(lines):
    """Prose paragraphs of a section: tables, code blocks and captions that introduce a block dropped."""
    blocks, current, started = [], [], False
    for line in lines:
        if HEADING.match(line):
            break
        stripped = line.strip()
        if line.startswith("|"):
            if started:
                break
            continue
        if line.startswith("    ") or line.startswith("\t"):
            continue
        if not stripped:
            if current:
                blocks.append(" ".join(current))
                current, started = [], True
            continue
        current.append(stripped)
    if current:
        blocks.append(" ".join(current))
    return [b for b in blocks if not b.rstrip().endswith(":")]


def load_crosswalk(repo):
    path = os.path.join(repo, CROSSWALK)
    if not os.path.isfile(path):
        return None, f"no crosswalk at {CROSSWALK}"
    try:
        return json.loads(read(path)), None
    except ValueError as exc:
        return None, f"{CROSSWALK} is not JSON: {exc}"


def library_of(cw, stack):
    entry = (cw.get("stacks") or {}).get(stack) or {}
    return entry.get("library") or f"_knowledge/{stack}/PRIMITIVES.md"


def resolve_programme(cw, slug):
    """(stacks, target, why_not) for a programme slug.

    A programme entry wins. Otherwise the target whose `programmes` list names the slug. The stack
    list is the crosswalk's, and it is the many side wherever one target reads several stacks.
    """
    prog = (cw.get("programmes") or {}).get(slug)
    if prog is not None:
        return prog.get("stacks") or [], prog.get("target"), None
    for name, tgt in sorted((cw.get("targets") or {}).items()):
        if slug in (tgt.get("programmes") or []):
            return tgt.get("stacks") or [], name, tgt.get("why")
    return None, None, (f"programme `{slug}` is in no entry of {CROSSWALK}: add it to `programmes` "
                        f"or to a target's `programmes` list, and do not guess a stack")


def row_lines(path, pattern):
    out = {}
    if not os.path.isfile(path):
        return out
    for i, line in enumerate(read(path).split("\n")):
        m = pattern.match(line)
        if m:
            out[m.group(1)] = i
    return out


def reach_tables(lines):
    """Every markdown table whose header is a class file's section 4 reach table.

    Yields (header index, data row indices). The reach table is the one place a stack row and a class
    meet, so it is the only table this reads.
    """
    i = 0
    while i < len(lines) - 1:
        line = lines[i]
        if line.startswith("|") and SEPARATOR.match(lines[i + 1] or ""):
            cells = [c.strip() for c in cells_of(line)]
            if (len(cells) >= 2 and cells[0].lower().startswith("where")
                    and cells[1].lower().startswith("rows on our stacks")):
                j = i + 2
                rows = []
                while j < len(lines) and lines[j].startswith("|"):
                    rows.append(j)
                    j += 1
                yield i, rows
                i = j
                continue
        i += 1


def citations(cell, stacks):
    """{(stack, id)} named in a reach cell: `hybris-occ 29`, `hybris-occ 1, 35`, `1 to 5`, `6 and 7`."""
    if not stacks:
        return set()
    names = "|".join(re.escape(s) for s in sorted(stacks, key=len, reverse=True))
    pattern = re.compile(r"`?(%s)`?\s+(?:rows\s+)?(\d+(?:\s*(?:,|and|to|through|-)\s*\d+)*)" % names)
    out = set()
    for m in pattern.finditer(cell):
        stack, spec = m.group(1), m.group(2)
        for part in re.split(r"\s*(?:,|and)\s*", spec):
            part = part.strip()
            if not part:
                continue
            span = re.match(r"^(\d+)\s*(?:to|through|-)\s*(\d+)$", part)
            if span:
                low, high = int(span.group(1)), int(span.group(2))
                if low <= high and high - low <= 200:
                    out |= {(stack, str(n)) for n in range(low, high + 1)}
            elif part.isdigit():
                out.add((stack, part))
    return out


DEBT_ROW = re.compile(r"^\|\s*(KR-\d+)\s*\|\s*([a-z0-9._-]+)\s+(\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*"
                      r"\|\s*(.+?)\s*\|\s*$", re.M)
DEBT_COUNT = re.compile(r"^Open:\s*(\d+)\s+row\(s\)", re.M)
# The id a counted-debt row prints, read back out of its own reason so the summary line can name it.
DEBT_ID_IN_REASON = re.compile(r"counted debt (KR-\d+) since")


def read_reach_debt(repo):
    """The named reach debt: stack rows no class file reaches, each with a date and a reason.

    Returns ({(stack, prim): {id, since, reason}}, problems). A row named here is counted debt rather than
    a refusal the run repeats, so the gap stays a number instead of going quiet. The list is closed to new
    entries and its header count is checked against the rows; a line whose stack row a class file reaches
    now is stale, because the count has to reach zero.
    """
    path = os.path.join(repo, DEBT_MD)
    if not os.path.isfile(path):
        return {}, []
    text = read(path)
    debt, problems, ids = {}, [], set()
    for m in DEBT_ROW.finditer(text):
        rid, stack, prim = m.group(1), m.group(2), int(m.group(3))
        since, reason = m.group(4), m.group(5)
        key = (stack, prim)
        if rid in ids:
            problems.append(f"{rid} is listed twice in {DEBT_MD}")
        if key in debt:
            problems.append(f"`{stack} {prim}` is listed twice in {DEBT_MD}")
        if len(reason) < 40:
            problems.append(f"{rid} carries {len(reason)} character(s) of reason; a row excused without a "
                            f"reason is the defect this file exists to name")
        ids.add(rid)
        debt[key] = {"id": rid, "since": since, "reason": reason}
        if find_class_rows(repo, stack, str(prim)):
            problems.append(f"{rid} (`{stack} {prim}`) is on the reach debt list and a class file reaches "
                            f"it now; delete the line, because the count has to reach zero")
    m = DEBT_COUNT.search(text)
    if not m:
        problems.append(f"{DEBT_MD} has no `Open: <n> row(s)` header line, so the count is one nothing "
                        f"can check")
    elif int(m.group(1)) != len(debt):
        problems.append(f"{DEBT_MD} says `Open: {m.group(1)} row(s)` and lists {len(debt)}; the header "
                        f"count is the point of the file")
    return debt, problems


def class_files(repo):
    cdir = os.path.join(repo, CLASS_DIR)
    if not os.path.isdir(cdir):
        return []
    return [os.path.join(cdir, n) for n in sorted(os.listdir(cdir))
            if n.endswith(".md") and n != "INDEX.md"]


def find_class_rows(repo, stack, prim):
    """Every class row whose reach table names <stack> <prim>, as {file, row}."""
    hits = []
    for path in class_files(repo):
        lines = read(path).split("\n")
        rel = os.path.relpath(path, repo)
        for _, row_idxs in reach_tables(lines):
            for idx in row_idxs:
                if (stack, prim) in citations(cells_of(lines[idx])[1], {stack}):
                    hits.append({"file": rel, "path": path, "row": cells_of(lines[idx])[0].strip()})
    return hits


def ensure_column(lines, header_i, row_idxs):
    """Add the `Tested against` column to a reach table, in the file's own spacing.

    Idempotent: a table that already ends with the column is left alone. A row whose cell count
    disagrees with the header is a malformed table, and a malformed table is refused, not padded.
    """
    header_cells = len(cells_of(lines[header_i]))
    for idx in [header_i + 1] + list(row_idxs):
        if len(cells_of(lines[idx])) != header_cells:
            raise ValueError(f"row {idx + 1} has {len(cells_of(lines[idx]))} cells against a "
                             f"{header_cells}-cell header")
    if cells_of(lines[header_i])[-1].strip() == COLUMN:
        return header_cells
    for idx, text in [(header_i, COLUMN), (header_i + 1, "---")] + [(r, "") for r in row_idxs]:
        cells = cells_of(lines[idx])
        cells.append(f" {text} " if text else " ")
        lines[idx] = rebuild(cells)
    return header_cells + 1


def set_last_cell(lines, idx, entry, attempt_name):
    cells = cells_of(lines[idx])
    current = cells[-1].strip()
    if current in ("-", "\u2014"):
        # a placeholder is not a previous measurement: joining to it wrote "-; target, date" into
        # the cell, and the leading dash reads as the lane's own text in the rendered table
        current = ""
    if attempt_name in current:
        return "already"
    cells[-1] = f" {current + '; ' if current else ''}{entry} "
    lines[idx] = rebuild(cells)
    return "landed"


def write_class_rows(repo, hits, target, date, text, attempt_name, write):
    """Write the verdict into every reach row in `hits`.

    Planned and validated first, written second: a malformed reach table in any file the attempt
    reaches refuses the whole attempt, so a broken table is never half-written around.
    """
    entry = f"{target}, {date}: {text} ({attempt_name})"
    by_file = {}
    for h in hits:
        by_file.setdefault(h["path"], []).append(h["row"])
    plans, broken = [], []
    for path, wanted in by_file.items():
        rel = os.path.relpath(path, repo)
        lines = read(path).split("\n")
        planned = []
        for header_i, row_idxs in reach_tables(lines):
            for idx in row_idxs:
                if cells_of(lines[idx])[0].strip() in wanted:
                    planned.append((header_i, row_idxs, idx))
        try:
            for header_i, row_idxs, _ in planned:
                ensure_column(lines, header_i, row_idxs)
        except ValueError as exc:
            broken.append({"file": rel, "row": None, "status": "refused",
                           "reason": f"{rel}: {exc}; the reach table is malformed and this script "
                                     f"does not guess which cell belongs to which column"})
            continue
        plans.append((path, rel, lines, planned))
    if broken:
        return broken
    outcomes = []
    for path, rel, lines, planned in plans:
        for header_i, row_idxs, idx in planned:
            status = set_last_cell(lines, idx, entry, attempt_name)
            outcomes.append({"file": rel, "row": cells_of(lines[idx])[0].strip(), "status": status})
        if write and planned:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines))
    return outcomes


def exact_row(cid):
    """The row pattern for one id, so a class-local id reads the row it names and no neighbour."""
    return re.compile(r"^\|\s*(" + re.escape(cid) + r")\s*\|")


def class_file_holding(repo, cid):
    """(the class file carrying `cid`, error). `C<n>` rows live in the axis; a class-local id such
    as `IDOR-5` lives in one of the class files, and the id alone must find exactly one."""
    if cid in row_lines(os.path.join(repo, CLASS_AXIS), CID_ROW):
        return CLASS_AXIS, None
    holders = []
    d = os.path.join(repo, CLASS_DIR)
    if os.path.isdir(d):
        for name in sorted(os.listdir(d)):
            if not name.endswith(".md"):
                continue
            rel = f"{CLASS_DIR}/{name}"
            if cid in row_lines(os.path.join(repo, rel), exact_row(cid)):
                holders.append(rel)
    if len(holders) == 1:
        return holders[0], None
    if len(holders) > 1:
        return None, (f"`{cid}` is a row in more than one class file ({', '.join(holders)}); the id "
                      f"alone cannot say which row was meant")
    return None, None


def write_class_axis(repo, axis_file, target, date, text, attempt_name, cid, write, replace):
    path = os.path.join(repo, axis_file)
    idx = row_lines(path, exact_row(cid)).get(cid)
    if idx is None:
        return [{"file": axis_file, "row": cid, "status": "refused",
                 "reason": f"no row {cid} in {axis_file}"}]
    lines = read(path).split("\n")
    cells = cells_of(lines[idx])
    if len(cells) < 9:
        return [{"file": axis_file, "row": cid, "status": "refused",
                 "reason": f"row {cid} does not have the id, primitive, class, precondition, shape, "
                           f"provenance, source, tested-against, result shape"}]
    # the last two cells are `Tested against` and `Result`; cells_of drops the outer pipes
    tested, result = cells[-2].strip(), cells[-1].strip()
    if attempt_name in result:
        return [{"file": axis_file, "row": cid, "status": "already"}]
    entry = f"{text} ({attempt_name})"
    if replace or tested in ("", "-"):
        cells[-2] = f" {target}, {date} "
        cells[-1] = f" {entry} "
    else:
        cells[-2] = f" {tested}; {target}, {date} "
        # two measurements in one cell are two sentences: the middot join read as one authored line
        cells[-1] = f" {result}{' ' if result.endswith(('.', '!', '?')) else '. '}{entry} "
    lines[idx] = rebuild(cells)
    if write:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
    return [{"file": axis_file, "row": cid, "status": "landed"}]


def resolve(repo, cw, slug, name, text, write, replace, debt=None):
    """(status, reasons, outcomes, detail) for one attempt. Every reason is collected, not just the first."""
    fields = header_of(text)
    prim = (fields.get("primitive") or "").strip()
    date = (fields.get("date") or "").strip()
    if not date:
        m = re.match(r"^(\d{4}-\d{2}-\d{2})", name)
        date = m.group(1) if m else dt.date.today().isoformat()
    date = date.split(",")[0].strip()
    detail = {"slug": slug, "primitive": prim, "axis": None, "stack": None, "target": None,
              "date": date, "verdict": None}

    reasons = []
    if not prim:
        reasons.append("no `primitive:` in the header: the attempt is bound to nothing, so it "
                       "reaches no class row")
    elif not (prim.isdigit() or re.match(r"^C\d+$", prim) or CLASS_LOCAL_ID.match(prim)):
        reasons.append(f"`primitive: {prim}` is not a row id: cite the number of a stack row, a "
                       f"`C<n>` id from {CLASS_AXIS}, or a class-local id such as `IDOR-5` from a "
                       f"file under {CLASS_DIR}")

    verdict = verdict_of(text)
    detail["verdict"] = verdict
    if verdict is None:
        reasons.append("no verdict in the attempt: no `**Verdict.**` paragraph, no `verdict:` line "
                       "and no `## Result` section, so there is no outcome to land")
    elif "|" in verdict:
        reasons.append("the verdict contains a pipe, which breaks the table; rewrite it with a "
                       "comma or the word 'or'")

    stacks, target_dir, why = resolve_programme(cw, slug)
    detail["target"] = target_dir or slug
    hits, cid, axis_file = [], None, CLASS_AXIS
    if prim.isdigit():
        detail["axis"] = "stack"
        if stacks is None:
            reasons.append(why)
        elif not stacks:
            reasons.append(f"the crosswalk records no stack for `{target_dir or slug}`"
                           + (f": {why}" if why else ""))
        else:
            holders = [s for s in stacks
                       if prim in row_lines(os.path.join(repo, library_of(cw, s)), NUM_ROW)]
            if not holders:
                reasons.append(f"primitive {prim} is in none of {', '.join(stacks)}; the number is "
                               f"from another axis or misread")
            elif len(holders) > 1:
                reasons.append(f"primitive {prim} is in more than one of this programme's stacks "
                               f"({', '.join(holders)}); the crosswalk cannot say which row was meant")
            else:
                detail["stack"] = holders[0]
                hits = find_class_rows(repo, holders[0], prim)
                if not hits:
                    entry = (debt or {}).get((holders[0], int(prim)))
                    if entry:
                        detail["debt"] = entry
                    else:
                        reasons.append(f"no class row reaches `{holders[0]} {prim}`: no section 4 reach "
                                       f"table in {CLASS_DIR} names it. A finding: the class files are "
                                       f"keyed by published technique, and this stack row has no reach "
                                       f"entry. The fix is a reach row written by the lane that owns the "
                                       f"class file, not a row invented here")
    elif re.match(r"^C\d+$", prim) or CLASS_LOCAL_ID.match(prim):
        detail["axis"] = "class"
        cid = prim
        holder, holder_err = class_file_holding(repo, prim)
        if holder is None:
            reasons.append(holder_err or f"`{prim}` is not a row in {CLASS_AXIS} or in any class "
                                         f"file under {CLASS_DIR}: the class axis has no such "
                                         f"technique")
            cid = None
        else:
            axis_file = holder

    if reasons:
        return "refused", reasons, [], detail

    if detail.get("debt"):
        e = detail["debt"]
        return "debt", [f"counted debt {e['id']} since {e['since']}: {e['reason']}"], [], detail

    if cid:
        outcomes = write_class_axis(repo, axis_file, detail["target"], date, verdict, name, cid,
                                    write, replace)
    else:
        outcomes = write_class_rows(repo, hits, detail["target"], date, verdict, name, write)
    refused = [o for o in outcomes if o["status"] == "refused"]
    if refused:
        return "refused", [o["reason"] for o in refused], outcomes, detail
    status = "already" if all(o["status"] == "already" for o in outcomes) else "landed"
    return status, [], outcomes, detail


def run(repo, write=False, replace=False):
    """Every attempt in the tree, resolved. Returns (rows, crosswalk_error).

    A problem in the reach debt file is a row of its own, status `debt-bad`: a count that disagrees with the
    list, a duplicate, a line whose row a class file reaches now. It fails the run like a refusal, because a
    debt file nobody checks is how a gap goes quiet.
    """
    cw, err = load_crosswalk(repo)
    if err:
        return [], err
    debt, debt_problems = read_reach_debt(repo)
    progs = os.path.join(repo, "programmes")
    if not os.path.isdir(progs):
        return [], f"no programmes/ under {repo}"
    rows = []
    for slug in sorted(os.listdir(progs)):
        adir = os.path.join(progs, slug, "attempts")
        if not os.path.isdir(adir):
            continue
        for name in sorted(os.listdir(adir)):
            if not name.endswith(".md"):
                continue
            rel = f"programmes/{slug}/attempts/{name}"
            # A map is not an attempt. `map-*.md` under attempts/ carries map rows and no verdict, so
            # reading it as an attempt reports a missing verdict on a file that never had one. The
            # estate puts them there because that is where the gates that read map rows look.
            if name.startswith("map-"):
                rows.append({"attempt": rel, "status": "skipped",
                             "reasons": ["a map file is not an attempt: it carries map rows and no "
                                         "verdict to land"],
                             "wrote": [], "slug": slug, "primitive": "", "axis": None,
                             "stack": None, "target": None, "date": "", "verdict": None})
                continue
            text = read(os.path.join(adir, name))
            status, reasons, outcomes, detail = resolve(repo, cw, slug, name, text, write, replace, debt)
            rows.append({"attempt": rel, "status": status, "reasons": reasons,
                         "wrote": outcomes, **detail})
    if debt_problems:
        rows.append({"attempt": DEBT_MD, "status": "debt-bad", "reasons": debt_problems, "wrote": [],
                     "slug": "", "primitive": "", "axis": None, "stack": None, "target": None,
                     "date": "", "verdict": None})
    return rows, None


def report(rows):
    landed = [r for r in rows if r["status"] == "landed"]
    already = [r for r in rows if r["status"] == "already"]
    refused = [r for r in rows if r["status"] == "refused"]
    skipped = [r for r in rows if r["status"] == "skipped"]
    debt = [r for r in rows if r["status"] == "debt"]
    bad = [r for r in rows if r["status"] == "debt-bad"]
    for r in landed + already:
        for o in r["wrote"]:
            where = f"{o['file']} row `{o['row']}`" if o["row"] else o["file"]
            print(f"{r['status'].upper():8} {r['attempt']} -> {where}")
    for r in refused:
        print(f"REFUSED  {r['attempt']}: " + "; ".join(r["reasons"]))
    for r in skipped:
        print(f"SKIPPED  {r['attempt']}: " + "; ".join(r["reasons"]))
    for r in debt:
        print(f"DEBT     {r['attempt']}: " + "; ".join(r["reasons"]))
    for r in bad:
        print(f"DEBT-BAD {r['attempt']}: " + "; ".join(r["reasons"]))
    attempts = len([r for r in rows if r["status"] != "debt-bad"])
    # The count prints the ids beside it. A bare "1" is a number nobody can act on, and the row it stands for is
    # named here so a reader of the line does not have to open the debt file to find out what is being counted.
    debt_ids = ", ".join(sorted({m.group(1) for r in debt for m in [DEBT_ID_IN_REASON.search("; ".join(r["reasons"]))] if m}))
    print(f"knowledge-return/1  attempts {attempts}  landed {len(landed)}  already {len(already)}"
          f"  refused {len(refused)}  skipped {len(skipped)}  debt {len(debt)}"
          + (f" ({debt_ids})" if debt_ids else ""))
    return 1 if (refused or bad) else 0


def write_fixture(root):
    """A small tree with the shape this reads, and the defects the selftest seeds."""
    def put(rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    put(CROSSWALK, json.dumps({
        "version": 1,
        "stacks": {
            "acme": {"library": "_knowledge/acme/PRIMITIVES.md",
                     "targets": ["acme-store"], "programmes": ["acme-store"]},
            "acme-cdn": {"library": "_knowledge/acme-cdn/PRIMITIVES.md",
                         "targets": ["acme-store"], "programmes": ["acme-store"]},
            "other": {"library": "_knowledge/other/PRIMITIVES.md",
                      "targets": ["other-store"], "programmes": ["other-store"]},
        },
        "targets": {
            "acme-store": {"stacks": ["acme", "acme-cdn"], "programmes": ["acme-store"],
                           "one_to_one": False},
            "other-store": {"stacks": ["other"], "programmes": ["other-store"], "one_to_one": True},
        },
    }, indent=2) + "\n")

    rows = ("| ID | Primitive | Class | Precondition it needs | Shape | Provenance | Source | "
            "Tested against | Result |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
    put("_knowledge/acme/PRIMITIVES.md", "# acme\n\n" + rows +
        "| 1 | read another user's object | authz | a second id | `GET /o/1` | D | S1 V | - | - |\n"
        "| 2 | bind the whole body | business logic | a body route | `POST /p` | D | S2 V | - | - |\n"
        "| 12 | a row no class file reaches | authz | none | - | P | S3 V | - | - |\n"
        "| 13 | a row whose own source carries no request | authz | none | - | P | S3 V | - | - |\n")
    put("_knowledge/acme-cdn/PRIMITIVES.md", "# acme-cdn\n\n" + rows +
        "| 3 | cache a per-user body | cache | a public header | - | D | S4 V | - | - |\n")
    put("_knowledge/other/PRIMITIVES.md", "# other\n\n" + rows +
        "| 1 | read another user's object | authz | a second id | `GET /o/1` | D | S1 V | - | - |\n")
    put(CLASS_AXIS, "# classes\n\n" + rows +
        "| C7 | a technique no target has taken | authz / object | an id | - | F | X1 O | - | - |\n"
        "| C9 | a technique a target already took | authz / role | a role | - | F | X2 O | "
        "someone, 2026-12-01 | it held (old.md) |\n")

    put(f"{CLASS_DIR}/IDOR-ADMIN.md",
        "# idor admin\n\n"
        "| ID | Shape | Class | Precondition it needs | The measurement | Provenance | Source | "
        "Tested against | Result |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| IDOR-9 | another account's user object read by its id | authz / object | two accounts | "
        "a foreign read against the owner's own call | F | X3 O | - | - |\n")

    put(f"{CLASS_DIR}/OBJECTS.md",
        "# objects\n\n## 4. Reach on a stack we have already mapped (rule 71)\n\n"
        "| Where the object is reached | Rows on our stacks that reach it | The first request on a "
        "mapped target | What the answer tells you |\n| --- | --- | --- | --- |\n"
        "| Another user's object by id in the path | acme 1 (read another user's object), "
        "acme-cdn 3 (cache a per-user body) | the path with a second id | 403 is the guard |\n"
        "| A body bound whole | acme 2 (bind the whole body) | the body with one extra field | "
        "a re-read is the measurement |\n")
    put(f"{CLASS_DIR}/BODIES.md",
        "# bodies\n\n## 4. Reach on a stack we have already mapped (rule 71)\n\n"
        "| Where the body is bound | Rows on our stacks that reach it | The first request on a mapped "
        "target | What the answer tells you |\n| --- | --- | --- | --- |\n"
        "| A cart entry | acme 2 (bind the whole body) | the cart add with a price field | the total "
        "rebuilds or it does not |\n")
    put(f"{CLASS_DIR}/INDEX.md", "# index\n\n| Class | File |\n| --- | --- |\n"
                                  "| objects | [OBJECTS.md](OBJECTS.md) |\n")

    put(DEBT_MD, "# reach debt\n\nOpen: 1 row(s), as of 2026-12-08.\n\n"
        "| id | stack row | since | why no class file reaches it |\n| --- | --- | --- | --- |\n"
        "| KR-01 | acme 13 | 2026-12-08 | the row's own source gives the class and no request, so a "
        "class file built on it would carry a falsifier with nothing behind it |\n")

    def attempt(slug, name, head, body_text):
        put(f"programmes/{slug}/attempts/{name}", head + "\n" + body_text)

    attempt("acme-store", "map-2026-12-08.md",
            "primitive: 1\ndate: 2026-12-08\n",
            "# the map\n\nMap rows for this stack. No verdict, because a map is not an attempt.\n")
    attempt("acme-store", "2026-12-08-object-read.md",
            "map_row: D5\nprimitive: 1\ndate: 2026-12-08\nasset: api.acme.test\n",
            "# object read\n\nWhat was tried.\n\n**Verdict.** Holds. The foreign read answered 403 "
            "against a 200 control.\n")
    attempt("acme-store", "2026-12-08-body-bind.md",
            "map_row: D6\nprimitive: 2\ndate: 2026-12-08\n",
            "# body bind\n\nverdict: holds - the extra field was dropped and the re-read showed the "
            "old value\n")
    attempt("acme-store", "2026-12-08-result-section.md",
            "map_row: D12\nprimitive: 3\ndate: 2026-12-08\n",
            "# result section\n\n## Result, 2026-12-08T10:00Z\n\nThe cached body came back to a second "
            "client inside the freshness window, against a 401 control.\n")
    attempt("acme-store", "2026-12-08-unknown-primitive.md",
            "map_row: D7\nprimitive: 99\ndate: 2026-12-08\n",
            "# unknown\n\n**Verdict.** Nothing moved.\n")
    attempt("acme-store", "2026-12-08-unreached-row.md",
            "map_row: D8\nprimitive: 12\ndate: 2026-12-08\n",
            "# unreached\n\n**Verdict.** The tenant route answered 200 with 698 entries.\n")
    attempt("acme-store", "2026-12-08-debt-row.md",
            "map_row: D14\nprimitive: 13\ndate: 2026-12-08\n",
            "# debt row\n\n**Verdict.** The route answered 200 with the caller's own record.\n")
    attempt("acme-store", "2026-12-08-no-verdict.md",
            "map_row: D9\nprimitive: 1\ndate: 2026-12-08\n",
            "# no verdict\n\nWhat was tried, and nothing was concluded.\n")
    attempt("acme-store", "2026-12-08-two-reasons.md",
            "map_row: D13\nprimitive: 12\ndate: 2026-12-08\n",
            "# two reasons\n\nWhat was tried, and nothing was concluded.\n")
    attempt("acme-store", "2026-12-08-pipe-in-verdict.md",
            "map_row: D10\nprimitive: 1\ndate: 2026-12-08\n",
            "# pipe\n\n**Verdict.** 403 | 200 in the same session.\n")
    attempt("acme-store", "2026-12-08-sentence-primitive.md",
            "map_row: none - there is no map\nprimitive: none - there is no KNOWLEDGE.md\n",
            "# sentence\n\n**Verdict.** Nothing was cited.\n")
    attempt("unmapped-programme", "2026-12-08-no-crosswalk.md",
            "map_row: D1\nprimitive: 1\ndate: 2026-12-08\n",
            "# no crosswalk\n\n**Verdict.** The read answered 403.\n")
    attempt("acme-store", "2026-12-08-class-axis.md",
            "map_row: D11\nprimitive: C7\ndate: 2026-12-08\n",
            "# class axis\n\n**Verdict.** The managed service dialled the host and the control "
            "refused loopback.\n")
    attempt("acme-store", "2026-12-08-class-local.md",
            "map_row: D11\nprimitive: IDOR-9\ndate: 2026-12-08\n",
            "# class local\n\n**Verdict.** The second account read the first account's sessions.\n")
    attempt("acme-store", "2026-12-08-unknown-class-local.md",
            "map_row: D11\nprimitive: IDOR-77\ndate: 2026-12-08\n",
            "# unknown class local\n\n**Verdict.** Nothing moved.\n")


def selftest():
    root = tempfile.mkdtemp(prefix="knowledge-return-selftest-")
    cases, ok = [], 0
    try:
        write_fixture(root)
        before = read(os.path.join(root, f"{CLASS_DIR}/OBJECTS.md"))
        rows, err = run(root, write=False)
        by_name = {os.path.basename(r["attempt"]): r for r in rows}

        def check(label, want, got):
            nonlocal ok
            good = want == got
            ok += good
            cases.append(label)
            print(f"{'PASS' if good else 'FAIL'}  {label}: wanted {want!r}, got {got!r}")

        check("no crosswalk error", None, err)
        check("a stack row lands in the class row that reaches it", "landed",
              by_name["2026-12-08-object-read.md"]["status"])
        check("a map file under attempts/ is skipped, not refused", "skipped",
              by_name["map-2026-12-08.md"]["status"])
        check("the skipped map wrote nothing", [], by_name["map-2026-12-08.md"]["wrote"])
        check("the dry run writes nothing", before,
              read(os.path.join(root, f"{CLASS_DIR}/OBJECTS.md")))

        rows, _ = run(root, write=True)
        by_name = {os.path.basename(r["attempt"]): r for r in rows}
        objects = read(os.path.join(root, f"{CLASS_DIR}/OBJECTS.md"))
        check("the cell carries the target, the date, the verdict and the attempt", True,
              "acme-store, 2026-12-08: Holds. The foreign read answered 403 against a 200 control. "
              "(2026-12-08-object-read.md)" in objects)
        check("the column was added to the reach table", True,
              "| What the answer tells you | Tested against |" in objects)
        check("every row of the reach table kept its cell count", True,
              all(len(cells_of(l)) == 5 for l in objects.split("\n") if l.startswith("|")))
        check("a primitive reached by two class files lands in both", True,
              "acme-store, 2026-12-08: holds - the extra field was dropped" in
              read(os.path.join(root, f"{CLASS_DIR}/BODIES.md")))
        check("a `## Result` section counts as the verdict", "landed",
              by_name["2026-12-08-result-section.md"]["status"])
        check("the Result section's text is what landed", True,
              "The cached body came back to a second client inside the freshness window" in
              read(os.path.join(root, f"{CLASS_DIR}/OBJECTS.md")))

        # the seeded defects: each one refuses, names why, and leaves the file alone
        check("an unknown primitive refuses", "refused",
              by_name["2026-12-08-unknown-primitive.md"]["status"])
        check("the unknown-primitive refusal names the number", True,
              "primitive 99 is in none of" in by_name["2026-12-08-unknown-primitive.md"]["reasons"][0])
        check("a stack row no class row reaches refuses", "refused",
              by_name["2026-12-08-unreached-row.md"]["status"])
        check("that refusal is a finding, not a skip", True,
              "no class row reaches `acme 12`" in by_name["2026-12-08-unreached-row.md"]["reasons"][0])
        check("a row named in the reach debt file is counted debt, not a refusal", "debt",
              by_name["2026-12-08-debt-row.md"]["status"])
        check("the debt line carries its id and its reason", True,
              "counted debt KR-01 since 2026-12-08" in by_name["2026-12-08-debt-row.md"]["reasons"][0])
        check("the debt row wrote nothing into a class file", [],
              by_name["2026-12-08-debt-row.md"]["wrote"])
        check("an attempt with no verdict refuses", "refused",
              by_name["2026-12-08-no-verdict.md"]["status"])
        check("two defects report two reasons", 2,
              len(by_name["2026-12-08-two-reasons.md"]["reasons"]))
        check("a verdict with a pipe refuses", "refused",
              by_name["2026-12-08-pipe-in-verdict.md"]["status"])
        check("a primitive that is a sentence refuses", "refused",
              by_name["2026-12-08-sentence-primitive.md"]["status"])
        check("a programme in no crosswalk entry refuses", "refused",
              by_name["2026-12-08-no-crosswalk.md"]["status"])
        check("a class-axis id lands in the class axis", "landed",
              by_name["2026-12-08-class-axis.md"]["status"])
        axis = read(os.path.join(root, CLASS_AXIS))
        check("the class-axis row took the target and the date", True,
              "| acme-store, 2026-12-08 |" in axis)
        check("the class-axis row kept its source cell", True, "| X1 O |" in axis)
        check("a class-local id lands in the class file that carries it", "landed",
              by_name["2026-12-08-class-local.md"]["status"])
        idor = read(os.path.join(root, f"{CLASS_DIR}/IDOR-ADMIN.md"))
        check("the class-local row took the target and the date", True,
              "| acme-store, 2026-12-08 |" in idor)
        check("the class-local row kept its source cell", True, "| X3 O |" in idor)
        check("the class-local row kept the axis row alone", True, "| X1 O |" not in idor)
        check("the class-local landing names the class file it wrote", True,
              by_name["2026-12-08-class-local.md"]["wrote"][0]["file"].endswith("IDOR-ADMIN.md"))
        check("an unknown class-local id still refuses", "refused",
              by_name["2026-12-08-unknown-class-local.md"]["status"])
        check("that refusal names the id", True,
              "`IDOR-77` is not a row in" in by_name["2026-12-08-unknown-class-local.md"]["reasons"][0])

        # a second run changes nothing: the attempt's own filename is the idempotence key
        again, _ = run(root, write=True)
        by_name = {os.path.basename(r["attempt"]): r for r in again}
        check("a second run reports the landed cells as already landed", "already",
              by_name["2026-12-08-object-read.md"]["status"])
        check("a second run does not duplicate the cell", 1,
              read(os.path.join(root, f"{CLASS_DIR}/OBJECTS.md")).count("2026-12-08-object-read.md"))
        check("a second run does not add a second column", 1,
              read(os.path.join(root, f"{CLASS_DIR}/OBJECTS.md")).count("| Tested against |"))

        # a malformed reach table is refused rather than padded
        with open(os.path.join(root, f"{CLASS_DIR}/BROKEN.md"), "w", encoding="utf-8") as fh:
            fh.write("# broken\n\n## 4. Reach\n\n| Where it is | Rows on our stacks that reach it | "
                     "The first request | What the answer tells you |\n| --- | --- | --- | --- |\n"
                     "| A row with five cells | acme 1 | x | y | z |\n")
        rows, _ = run(root, write=False)
        by_name = {os.path.basename(r["attempt"]): r for r in rows}
        check("a malformed reach table refuses", "refused",
              by_name["2026-12-08-object-read.md"]["status"])
        check("the malformed-table refusal names the table", True,
              "malformed" in by_name["2026-12-08-object-read.md"]["reasons"][0])

        # the debt file's own rules, on a fresh tree so nothing earlier in this test can move it: a header
        # count that disagrees with the list is a problem, and a line whose row a class file reaches is stale
        root2 = tempfile.mkdtemp(prefix="knowledge-return-debt-")
        try:
            write_fixture(root2)
            dp = os.path.join(root2, DEBT_MD)
            clean = read(dp)
            with open(dp, "w", encoding="utf-8") as fh:
                fh.write(clean.replace("Open: 1 row(s)", "Open: 0 row(s)"))
            rows2, _ = run(root2, write=False)
            bad2 = [r for r in rows2 if r["status"] == "debt-bad"]
            check("a header count that disagrees with the list is a problem", True, bool(bad2))
            check("that problem names the count and the list", True,
                  bool(bad2) and "says `Open: 0 row(s)` and lists 1" in bad2[0]["reasons"][0])
            with open(dp, "w", encoding="utf-8") as fh:
                fh.write(clean)
            with open(os.path.join(root2, f"{CLASS_DIR}/OBJECTS.md"), "a", encoding="utf-8") as fh:
                fh.write("| A row that reaches the debt row | acme 13 (a row whose own source carries no "
                         "request) | the route | 200 is the read |\n")
            rows3, _ = run(root2, write=False)
            bad3 = [r for r in rows3 if r["status"] == "debt-bad"]
            check("a debt line whose row a class file reaches now is stale", True,
                  bool(bad3) and "has to reach zero" in bad3[0]["reasons"][0])
        finally:
            shutil.rmtree(root2, ignore_errors=True)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print(f"selftest: {ok}/{len(cases)} cases hold")
    return 0 if ok == len(cases) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", nargs="?", default="run", choices=["run", "selftest"])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true", help="land the verdicts; default is a dry run")
    ap.add_argument("--replace", action="store_true",
                    help="overwrite a class-axis result instead of appending this measurement to it")
    ap.add_argument("--json", action="store_true", help="print the resolution as one object")
    ap.add_argument("--prove", action="store_true",
                    help="run the selftest first and exit 1 if any case stops holding")
    a = ap.parse_args(argv)

    if a.command == "selftest":
        return selftest()
    if a.prove and selftest() != 0:
        return 1

    rows, err = run(a.repo, write=a.write, replace=a.replace)
    if err:
        print(f"REFUSED: {err}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"repo": a.repo, "write": a.write, "attempts": rows}, indent=2))
        return 1 if any(r["status"] in ("refused", "debt-bad") for r in rows) else 0
    return report(rows)


if __name__ == "__main__":
    sys.exit(main())
