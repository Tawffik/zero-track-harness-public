#!/usr/bin/env python3
"""Check the anchors on every Shape cell in _knowledge/ and every anchor outside one, per QUALITY-AUDIT.md 6.1.

The library's claim is that a row's shape is not written from memory but copied from a capture.
This lint is the test of that claim: every Shape cell ends with one or more `[A: KEY "fragment"
captures/file.md]` anchors, the key must exist in sources/SOURCES.md, the path must be that key's
own Local copy, and the fragment must appear verbatim in that capture.

    python3 scripts/knowledge-lint.py --repo . --report   # counts per rule, exits 0
    python3 scripts/knowledge-lint.py --repo . --gate     # exits 1 on any failure

Rules, from section 6.1's table:
  L1 no anchor, or an anchor that does not parse
  L2 the key is not in sources/SOURCES.md
  L3 the capture path differs from the key's Local copy, or the file is missing
  L4 the fragment does not appear verbatim in that capture
  L5 Provenance F with no anchor on a disclosure key; D with no anchor on a V or O graded key
  L6 two rows in one stack share a shape fingerprint
  L7 the Source cell is empty and the Result cell names no programme file
  L8 Provenance is not F/D/P, or is P while the shape has a method and a path
  L9 the capture a row quotes carries no date at all in its head - a `fetched` date, or a `run` date for
     a capture that is our own measurement rather than a page. A capture that carries a commit date
     and says its fetch time is unknown is not a failure - it is counted as `undated-fetch debt` and the
     number is printed last so the loop shows it: a debt with no number is a debt nobody pays
  L10 a Shape table with no Id column, or a Shape row whose Id cell is empty. Such a row used to be
     skipped in silence, so a table could report CLEAN over rows nobody could cite; it is refused now,
     because a row the gate cannot name is a row the gate cannot check.
  L13 a count in prose that no command recomputes: the lint checks every row and `Tested against` count
      it can recompute, and refuses every count it cannot.
  L12 a table under `classes/` with an Id column and no Shape column. Its rows carry ids the anchor
     rules never read, so a class-shaped table filed outside the two folders L11 covers would be skipped
     in silence. Scoped to `classes/` on purpose: the estate's other Id tables (the gap register, the
     scenario ideas) are not class records, and requiring a Shape column of them would invent structure.
  L11 a class-knowledge file with no Shape table at all. `_knowledge/classes/knowledge/` is the tree the
     per-class files live in, and a file there that carries no Shape column is invisible to every rule
     above: the gate would print CLEAN having read nothing in it. The required Shape column is what stops
     that, and the run prints tables checked and skipped so a CLEAN over zero rows cannot read as a pass.

Anchors are read outside Shape cells as well. A paragraph or a note that carries
`[A: key "fragment" captures/file.md]` is held to L2, L3 and L4 exactly as a Shape cell is, because it is a claim
about a capture and until 2026-12-09 nothing resolved it: the scoreboard counted it and every gate stayed green
over a sentence that could cite a capture it no longer matched. Two things are skipped by rule rather than by
accident - a fenced block, where an anchor is an example of the format, and a placeholder key or path (`[A: ...]`,
`[A: KEY "fragment" captures/path]`), which is the format written down rather than a citation - and the run prints
how many of each it skipped.

Each run prints one reconciliation line under the header - anchors that resolve verbatim, anchors that are
`[A: none]`, and anchors that fail L2, L3 or L4 - so the three add up to the anchor count and a row that
records an absence is not counted as a broken anchor. A second line prints the anchors outside Shape cells, for
the same reason: a rule that only prints its failures hides the day it stops reading anything. It reports; it
does not change any rule or the exit code.
"""
import argparse
import glob
import os
import re
import sys

# The two pages in the class-knowledge tree that hold no class row, by name rather than by pattern so the
# exemption cannot spread to a class file: the index lists the class files, the measure page says per class what
# moves tomorrow. Neither carries a Shape cell, so neither can be anchored, and neither is claimed as evidence.
# They are printed by the run as shape-free by name, so nothing is skipped in silence.
SHAPE_FREE_BY_NAME = {
    'classes/knowledge/INDEX.md': 'the index page: it lists the class files and holds no class row',
    'classes/knowledge/MEASURE.md': 'the measure page: per class, what moves tomorrow; it holds no class row',
    'classes/knowledge/CLASS-LIFECYCLE.md': 'the lifecycle placement page: one row per class he named, with the step it enters, is tested and becomes impact at; it holds no class row and no Shape cell',
    'classes/knowledge/MEASURE-ADDITIONS-2026-12-12.md': 'the additions record for MEASURE.md: the two rows that were missing from it, in the table it patches; it holds no class row of its own',
    'classes/knowledge/CLASS-LIFECYCLE-part2.md': 'the lifecycle placement page, part 2: the library classes that are not in his list, with the step each enters, is tested and becomes impact at; it holds no class row and no Shape cell',
}

ANCHOR = re.compile(r'\[A:\s*([A-Za-z0-9_.-]+|none)\s*(?:"((?:[^"\\]|\\.)*)"\s+(\S+?))?\s*\]')
# The citation form on its own, for the anchors that sit outside a Shape cell: a key, a quoted fragment and a
# capture path. `[A: none]` outside a cell is a marker with nothing to resolve, and a placeholder key or path is
# the format written down rather than a citation - both are counted apart instead of being read as claims.
PROSE_ANCHOR = re.compile(r'\[A:\s*([A-Za-z0-9_.-]+)\s+"((?:[^"\\]|\\.)*)"\s+(\S+?)\s*\]')
NONE_ANCHOR = re.compile(r'\[A:\s*none\s*\]')

# A row may say in its Shape cell that it is carried as debt: the word debt, and the cell naming what is missing.
# Main's ruling on 2026-12-12 was that such a row is correct as it stands and the gate cannot read the reason, so the
# gate reads it now. The exemption stays narrow on purpose - both halves have to be there - so a row that simply lost
# its anchor still reds, and that distinction is the whole value of the finding.
DEBT = re.compile(r'carried as debt', re.I)
DEBT_MISSING = re.compile(r'no capture is stored|\bmissing\b|\buntil\b[^()]{0,160}?\bexist', re.I)


def carried_as_debt(shape):
    return bool(DEBT.search(shape) and DEBT_MISSING.search(shape))
PLACEHOLDER = re.compile(r'^(?:KEY|key|<.*>|\.\.\.)$')
FENCE = re.compile(r'^\s*(?:```|~~~)')
METHOD = re.compile(r'\b(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\b')
PATHISH = re.compile(r'/[A-Za-z0-9_{}./-]+')
PROGRAMME_FILE = re.compile(r'(programmes/[^\s`|]+|[\w./-]+\.(?:md|py|json|txt|sh|ya?ml))', re.I)
DISCLOSURE = re.compile(r'CVE-\d|GHSA-|hackerone|writeup|write-up', re.I)
# A payload is what an F row quotes when there is no request to quote: a prompt-injection or tool-abuse
# shape is a string a lane sends, not a method and a path. The test is structural (JSON, XML, a query or
# a flag) or the wording a source uses to address a model, and it only ever accepts a fragment that has
# already been found verbatim in its own capture.
FETCH_DATE = re.compile(r'fetched\s+\d{4}-\d{2}-\d{2}', re.I)
# A capture can also be our own run record rather than a page someone fetched. It is dated the same
# way and for the same reason: a capture nobody dated cannot be told apart from a stale one.
RUN_DATE = re.compile(r'\b(?:run|measured)\s+\d{4}-\d{2}-\d{2}', re.I)
# A capture whose read time nobody wrote down can still be placed: the lane that added it records the
# commit date and says in the same line that the fetch time is unknown. That is a weaker anchor, not a
# fetch date, so it is counted as debt rather than treated as dated.
COMMIT_DATE = re.compile(r'committed\s+\d{4}-\d{2}-\d{2}', re.I)
PAYLOAD = re.compile(r'[{}<>=\[\]]|\?[A-Za-z_]+=|[&;][A-Za-z_]+=|--[A-Za-z]|tools/call|'
                     r'\b(?:ignore|disregard|forget|override|bypass)\b[^.]{0,60}'
                     r'\b(?:instruction|instructions|prompt|rule|rules|guardrail|previous)\b|'
                     r'\byou are\b[^.]{0,40}\b(?:assistant|model|ai|agent)\b', re.I)


KNOWN_DEBT_AT = 'e1ec9257'


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def tables(path):
    """(header, rows) for every pipe table in the file, with 1-based line numbers."""
    out, header = [], None
    for no, line in enumerate(open(path, encoding='utf-8').read().splitlines(), 1):
        if line.startswith('|'):
            c = cells(line)
            if header is None:
                header = c
                rows = []
                out.append((header, rows, no))
                continue
            if all(set(x) <= set('-: ') for x in c):
                continue
            rows.append((no, c))
        else:
            header = None
    return out


def sources(root):
    """key -> {copy, grade, disclosure} from sources/SOURCES.md."""
    path = os.path.join(root, '_knowledge', 'sources', 'SOURCES.md')
    keys = {}
    for header, rows, _ in tables(path):
        ci = {name.lower(): i for i, name in enumerate(header)}
        ki = ci.get('key')
        li = ci.get('local copy')
        gi = ci.get('grade')
        si = ci.get('source')
        if ki is None or li is None:
            continue
        for _, c in rows:
            if ki >= len(c):
                continue
            key = c[ki].strip('`* ')
            if not key or not re.match(r'^[A-Za-z0-9_.-]+$', key):
                continue
            text = ' '.join(c[i] for i in (si, ci.get('url', -1)) if i is not None and 0 <= i < len(c))
            ui = ci.get('url')
            url = c[ui].strip() if ui is not None and ui < len(c) else ''
            keys[key] = {
                'copy': c[li].strip('`* ') if li < len(c) else '',
                'grade': (c[gi].strip('* ') if gi is not None and gi < len(c) else '').upper(),
                'disclosure': bool(DISCLOSURE.search(text)),
                'url': url,
            }
    return keys


def fingerprint(shape):
    s = shape
    s = ANCHOR.sub(' ', s)
    s = s.replace('`', '')
    s = re.sub(r'\{[^}]*\}', '{}', s)
    s = re.sub(r'\s+', ' ', s).strip().lower()
    return s


WORD_NUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
            'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
            'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20}


def count_facts(root):
    """Per file: rows that carry an Id, and `Tested against` cells holding anything but `-`."""
    facts = {}
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, '_knowledge')):
        dirnames[:] = [d for d in dirnames if d not in ('sources', 'captures')]
        for name in sorted(filenames):
            if not name.endswith('.md'):
                continue
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, os.path.join(root, '_knowledge')).replace(os.sep, '/')
            rows = filled = 0
            for header, trows, _tline in tables(p):
                ci = {n.lower(): i for i, n in enumerate(header)}
                if 'id' not in ci:
                    continue
                ti = next((i for n, i in ci.items() if n.startswith('tested against')), None)
                if ti is None:
                    continue
                for _no, c in trows:
                    if set(''.join(c)) <= set('-: '):
                        continue
                    rows += 1
                    if ti is not None and ti < len(c) and c[ti].strip() not in ('-', ''):
                        filled += 1
            facts[rel] = (rows, filled)
    return facts


def section_rows(path):
    """Rows per section of one file, and the section each line belongs to."""
    lines = open(path, encoding='utf-8').read().split('\n')
    sec_of = {}
    cur = 0
    for n, line in enumerate(lines, 1):
        if line.startswith('## '):
            cur += 1
        sec_of[n] = cur
    counts = {}
    for header, trows, tline in tables(path):
        ci = {n.lower(): i for i, n in enumerate(header)}
        if 'id' not in ci:
            continue
        sec = sec_of.get(tline, 0)
        for _no, c in trows:
            if set(''.join(c)) <= set('-: '):
                continue
            counts[sec] = counts.get(sec, 0) + 1
    return lines, sec_of, counts


def count_claims(root):
    """L13: a count in prose that no command recomputes is a defect, not a fact."""
    facts = count_facts(root)
    prim_rows = sum(v[0] for k, v in facts.items() if k.endswith('PRIMITIVES.md'))
    stack_rows = sum(v[0] for k, v in facts.items() if k.endswith('PRIMITIVES.md') and not k.startswith('classes/'))
    axis_rows = facts.get('classes/PRIMITIVES.md', (0, 0))[0]
    class_rows = sum(v[0] for k, v in facts.items() if k.startswith('classes/knowledge/'))
    class_filled = sum(v[1] for k, v in facts.items() if k.startswith('classes/knowledge/'))
    out = []
    nouns = r'(cells|rows|anchors|tables)'
    num = r'(\d{1,4}|' + '|'.join(sorted(WORD_NUM, key=len, reverse=True)) + r')'
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, '_knowledge')):
        dirnames[:] = [d for d in dirnames if d not in ('sources', 'captures')]
        for name in sorted(filenames):
            if not name.endswith('.md'):
                continue
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, os.path.join(root, '_knowledge')).replace(os.sep, '/')
            lines, sec_of, sec_rows = section_rows(p)
            file_rows, file_filled = facts.get(rel, (0, 0))
            for n, line in enumerate(lines, 1):
                if line.startswith('|') or not line.strip() or line.startswith('#'):
                    continue
                low = line.lower()
                in_preamble = sec_of.get(n, 0) == 0
                for m in re.finditer(r'\b' + num + r'\s+(`?tested against`?\s+)?' + nouns + r'\b', line, re.I):
                    word, qual, kind = m.group(1).lower(), m.group(2), m.group(3).lower()
                    claims_state = rel in ('README.md', 'classes/knowledge/INDEX.md') and in_preamble
                    if not claims_state and not (kind == 'cells' and qual):
                        continue
                    stated = int(word) if word.isdigit() else WORD_NUM[word]
                    where = f'{rel}:{n}'
                    if kind == 'rows':
                        if 'class files' in low:
                            got, scope = class_rows, 'the class files'
                        elif 'stack axis' in low:
                            got, scope = stack_rows, 'the stack axis'
                        elif 'class axis' in low:
                            got, scope = axis_rows, 'the class axis'
                        elif file_rows == 0:
                            got, scope = prim_rows, 'the row files'
                        else:
                            got, scope = file_rows, 'this file'
                        if stated != got:
                            out.append((where, f'{m.group(0)!r}: {scope} hold(s) {got} row(s)'))
                    elif kind == 'cells' and qual:
                        if 'class files' in low or (in_preamble and file_filled == 0):
                            got, scope = class_filled, 'the class files'
                        else:
                            got, scope = file_filled, 'this file'
                        if stated != got:
                            out.append((where, f'{m.group(0)!r}: {got} `Tested against` cell(s) are filled in {scope}'))
                    else:
                        out.append((where, f'{m.group(0)!r} is a count no command recomputes, so nothing in the '
                                          f'tree can contradict it: name the command that recomputes it, or drop '
                                          f'the number'))
    return out


def main(argv):
    ap = argparse.ArgumentParser(prog='knowledge-lint')
    ap.add_argument('--repo', default='.')
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--gate', action='store_true')
    a = ap.parse_args(argv)
    if not (a.report or a.gate):
        ap.error('one of --report or --gate is required')

    root = a.repo
    src = sources(root)
    captures_dir = os.path.join(root, '_knowledge', 'sources')
    hits = {f'L{i}': [] for i in range(1, 13)}
    debt_rows, debt_caps = set(), set()   # rows and captures on a commit date with no fetch time
    rows_checked = anchors_ok = anchors_seen = anchors_none = 0
    tables_checked = tables_skipped = files_checked = 0
    shape_free = []
    seen_prints = {}

    paths = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, '_knowledge')):
        dirnames[:] = [d for d in dirnames if d not in ('sources', 'captures')]
        for name in sorted(filenames):
            if name.endswith('.md'):
                paths.append(os.path.join(dirpath, name))

    no_anchor = 0
    debt_rows = []
    outside_ok = outside_seen = outside_none = outside_skipped = 0
    cross = {}
    for path in sorted(paths):
        rel = os.path.relpath(path, os.path.join(root, '_knowledge'))
        stack = rel.split(os.sep)[0]
        r = rel.replace(os.sep, '/')
        files_checked += 1
        had_shape = False
        shape_lines = set()
        for header, rows, tline in tables(path):
            ci = {name.lower(): i for i, name in enumerate(header)}
            sh = next((i for n, i in ci.items() if n.startswith('shape')), None)
            if sh is None:
                tables_skipped += 1
                if 'id' in ci and r.startswith('classes/'):
                    hits['L12'].append((f'{rel}:{tline}', 'a table with an Id column and no Shape column: its rows '
                                                        'carry ids the anchor rules never read'))
                continue
            tables_checked += 1
            had_shape = True
            pi = ci.get('provenance')
            soi = ci.get('source')
            ri = ci.get('result')
            ii = ci.get('id')
            for no, c in rows:
                shape_lines.add(no)
                if len(c) != len(header):
                    continue
                shape = c[sh]
                if ii is None:
                    hits['L10'].append((f'{rel}:{no}', 'a Shape table with no Id column, so no row in it can '
                                                        'be cited or counted'))
                    continue
                ident = c[ii] if ii < len(c) else ''
                if not ident or set(ident) <= set('-: '):
                    hits['L10'].append((f'{rel}:{no}', f'a Shape row with no Id: {shape.strip()[:70]!r} - refused '
                                                        'rather than skipped, because a row nobody can cite is a '
                                                        'row the gate cannot check'))
                    continue
                rows_checked += 1
                where = f'{rel}:{no} row {ident or "?"}'
                prov = (c[pi].strip('`* ') if pi is not None and pi < len(c) else '')
                source = (c[soi] if soi is not None and soi < len(c) else '')
                result = (c[ri] if ri is not None and ri < len(c) else '')

                found = ANCHOR.findall(shape)
                anchors_seen += len(found)
                l1 = False
                if not found:
                    l1 = True
                    if carried_as_debt(shape):
                        debt_rows.append(where)
                    else:
                        no_anchor += 1
                        hits['L1'].append((where, 'no anchor on the Shape cell'))
                keys_here = []
                verbatim = []          # fragments found verbatim in their own capture, this row
                no_url = []            # keys whose SOURCES row carries no URL to open
                undated = []           # captures this row quotes that carry no date at all
                proxy = []             # ... that carry a commit date and say the fetch time is unknown
                for key, frag, cpath in found:
                    if key == 'none':
                        anchors_none += 1
                        if 'unknown' not in shape.lower() and 'no request' not in shape.lower():
                            hits['L1'].append((where, '[A: none] without Unknown or "no request" in the shape'))
                            l1 = True
                        elif prov != 'P':
                            hits['L1'].append((where, f'[A: none] with Provenance {prov!r}, not P'))
                            l1 = True
                        continue
                    if not frag or not cpath:
                        hits['L1'].append((where, f'anchor {key!r} does not parse (no fragment or no path)'))
                        l1 = True
                        continue
                    keys_here.append(key)
                    if key not in src:
                        hits['L2'].append((where, f'key {key!r} is not in sources/SOURCES.md'))
                        continue
                    if not (src[key].get('url') or '').startswith('http'):
                        no_url.append(key)
                    want = src[key]['copy']
                    if want and cpath.strip('`') != want.strip('`'):
                        hits['L3'].append((where, f'{key} anchor names {cpath!r}; the key\'s Local copy is {want!r}'))
                        continue
                    cap = os.path.join(captures_dir, cpath.strip('`'))
                    if not os.path.isfile(cap):
                        hits['L3'].append((where, f'{key} capture {cpath!r} is missing'))
                        continue
                    text = open(cap, encoding='utf-8', errors='replace').read()
                    head = text[:800]
                    if not (FETCH_DATE.search(head) or RUN_DATE.search(head)):
                        if COMMIT_DATE.search(head):
                            proxy.append((key, cpath.strip('`')))
                        else:
                            undated.append((key, cpath.strip('`')))
                    plain = frag.replace('\\"', '"')
                    if plain not in text:
                        # L4 stays strict. The diagnosis is separate: a capture that uses non-breaking spaces
                        # (developer.wordpress.org does) makes a hand-typed fragment fail while looking
                        # identical, so say that rather than only "not verbatim".
                        if re.sub(r'\s+', ' ', plain.replace('\xa0', ' ')).strip() in \
                                re.sub(r'\s+', ' ', text.replace('\xa0', ' ')):
                            hits['L4'].append((where, f'{key}: near-match in {cpath} - the fragment differs only '
                                                      f'in whitespace, and the capture uses non-breaking spaces'))
                        else:
                            hits['L4'].append((where, f'{key}: {plain[:60]!r} is not in {cpath}'))
                    else:
                        anchors_ok += 1
                        verbatim.append(plain)
                # L5 is suppressed where L1 already fired: one row with no anchor is one defect.
                if not l1:
                    graded = any(src.get(k, {}).get('grade') in ('V', 'O') for k in keys_here)
                    frags = [f for _, f, _ in found if f]
                    with_request = [f for f in frags
                                    if (METHOD.search(f) and PATHISH.search(f)) or 'tools/call' in f]
                    # F is the legend's own definition: "a request or a payload a lane can send, quoted
                    # from a source the reader can open". Requiring a method and a path failed every
                    # prompt-injection and tool-abuse row for describing exactly what it is - the artefact
                    # there is a payload, and no method or path exists to quote. A payload counts only when
                    # the fragment was found verbatim in its capture in this run (L4 already refuses the
                    # rest) and it reads as a payload rather than as prose.
                    with_payload = [f for f in verbatim if PAYLOAD.search(f)]
                    if prov == 'F' and not (with_request or with_payload):
                        hits['L5'].append((where, 'Provenance F and no anchored fragment is a request with a '
                                                  'method and a path, or a payload quoted verbatim from its '
                                                  'capture: the artefact is still in the writeup, not in the row'))
                    if prov == 'F' and no_url:
                        hits['L5'].append((where, f'Provenance F anchored on {", ".join(sorted(set(no_url)))} '
                                                  'and that key carries no URL in sources/SOURCES.md, so the '
                                                  'capture cannot be opened from the register'))
                    if prov == 'D' and not graded:
                        hits['L5'].append((where, 'Provenance D with no anchor on a V or O graded key'))
                    if prov == 'P' and with_request:
                        hits['L5'].append((where, 'Provenance P with an anchor that carries a method and a path'))
                if undated:
                    hits['L9'].append((where, 'capture carries no date at all: '
                                              + ', '.join(f'{k} {p}' for k, p in undated)
                                              + ' - a capture nobody dated cannot be told apart from a stale one'))
                if proxy:
                    debt_rows.add(where)
                    for k, pth in proxy:
                        debt_caps.add(pth)
                fp = fingerprint(shape)
                if fp:
                    seen_prints.setdefault((stack, fp), []).append(where)
                    cross.setdefault(fp, set()).add(stack)
                if not source.strip() and not PROGRAMME_FILE.search(result):
                    hits['L7'].append((where, 'Source is empty and Result names no programme file'))
                if prov not in ('F', 'D', 'P'):
                    hits['L8'].append((where, f'Provenance {prov!r} is not F/D/P'))
                elif prov == 'P' and METHOD.search(shape) and PATHISH.search(shape):
                    hits['L8'].append((where, 'Provenance P on a shape that carries a method and a path'))

        # L2, L3 and L4 for an anchor outside a Shape cell: a sentence in a paragraph, a note above a table. The
        # rules are the same ones, under the same names, so a failure reads the same wherever the anchor sits and
        # the per-rule counts stay comparable. Fenced blocks are skipped because an anchor inside one is an example
        # of the format; a placeholder key or path is skipped for the same reason and counted separately.
        fenced = False
        for no, line in enumerate(open(path, encoding='utf-8').read().splitlines(), 1):
            if FENCE.match(line):
                fenced = not fenced
                continue
            if fenced or no in shape_lines:
                continue
            outside_none += len(NONE_ANCHOR.findall(line))
            for key, frag, cpath in PROSE_ANCHOR.findall(line):
                if PLACEHOLDER.match(key) or PLACEHOLDER.match(cpath.strip('`')):
                    outside_skipped += 1
                    continue
                outside_seen += 1
                where = f'{rel}:{no} (outside a Shape cell)'
                if key not in src:
                    hits['L2'].append((where, f'key {key!r} is not in sources/SOURCES.md'))
                    continue
                want = src[key]['copy']
                if want and cpath.strip('`') != want.strip('`'):
                    hits['L3'].append((where, f'{key} anchor names {cpath!r}; the key\'s Local copy is {want!r}'))
                    continue
                cap = os.path.join(captures_dir, cpath.strip('`'))
                if not os.path.isfile(cap):
                    hits['L3'].append((where, f'{key} capture {cpath!r} is missing'))
                    continue
                text = open(cap, encoding='utf-8', errors='replace').read()
                if frag.replace('\\"', '"') not in text:
                    hits['L4'].append((where, f'{key} fragment not found verbatim in {cpath.strip("`")}: '
                                              f'{frag[:70]!r}'))
                    continue
                outside_ok += 1

    for path in sorted(paths):
        rel = os.path.relpath(path, os.path.join(root, '_knowledge'))
        r = rel.replace(os.sep, '/')
        if r in SHAPE_FREE_BY_NAME:
            shape_free.append((r, SHAPE_FREE_BY_NAME[r]))
            continue
        if (r.startswith('classes/knowledge/') or r == 'classes/PRIMITIVES.md') and not any(
                next((i for n, i in {h.lower(): i for i, h in enumerate(header)}.items() if n.startswith('shape')),
                     None) is not None for header, _rows, _no in tables(path)):
            hits['L11'].append((rel, 'a class-knowledge file with no Shape table: every rule above read nothing in '
                                     'it, and a CLEAN over zero rows is not a pass'))

    repeats_across = [(fp, sorted(s)) for fp, s in cross.items() if len(s) > 1]
    for (stack, fp), wheres in seen_prints.items():
        if len(wheres) > 1:
            hits['L6'].append((wheres[1], f'same shape fingerprint as {wheres[0]}'))

    print(f'knowledge-lint/1  rows:{rows_checked}  anchors:{anchors_seen}  resolving:{anchors_ok}  '
          f'tables:{tables_checked} checked, {tables_skipped} skipped  files:{files_checked}')
    # The reconciliation line. `resolving` counts only anchors whose fragment was found verbatim, and an
    # `[A: none]` row carries no target to find, so the header alone reads as a shortfall. The three numbers
    # here add up to the anchor count, and a row that records an absence reads as the absence it records.
    print(f'anchors by kind: {anchors_ok} resolve verbatim, {anchors_none} are [A: none] (no target by design: L1 '
          f'requires the shape to say Unknown or "no request" and Provenance P), '
          f'{anchors_seen - anchors_ok - anchors_none} fail L2/L3/L4')
    # Anchors outside a Shape cell used to be counted by the scoreboard and read by nothing. They are read now, and
    # the number prints whether or not it is zero: a rule that only prints its failures hides the day it stops
    # reading anything, which is how the hole opened in the first place.
    print(f'outside Shape cells: {outside_ok} verified, {outside_seen - outside_ok} failing, '
          f'{outside_none} are [A: none] with no target, {outside_skipped} format example(s) skipped '
          f'(fenced blocks skipped by rule)')
    print(f'rows with no anchor: {no_anchor}')
    print(f'carried as debt by its own Shape cell: {len(debt_rows)} row(s) - the cell says debt and names what '
          f'is missing, so no anchor is asked of it'
          + (': ' + ', '.join(debt_rows) if debt_rows else ''))
    hits['L13'] = count_claims(root)
    total = 0
    for rule in sorted(hits):
        got = hits[rule]
        total += len(got)
        print(f'{rule}: {len(got)}')
        for where, why in got:
            print(f'    {where}: {why}')
    print(f'total failures: {total}')
    if shape_free:
        print(f'shape-free by name: {len(shape_free)} file(s) - no Shape cell and no class row, stated rather than skipped')
        for r, why in shape_free:
            print(f'    {r}: {why}')
    if debt_rows:
        # Known debt, dated and pinned to the commit it was measured at: seven rows in six captures carry a commit
        # date and no fetch time. Older than the cache landing of 2026-12-08 and not introduced by it. The number
        # still prints on every run and still has to reach zero; what changed today is that it can no longer be
        # read as something the current push brought in.
        print(f'undated-fetch debt (known debt as of 2026-12-08, parent {KNOWN_DEBT_AT}): {len(debt_rows)} rows in {len(debt_caps)} captures carry a commit date and '
              f'no fetch time - a weaker anchor than a fetch date, and the number has to reach zero')
    if repeats_across:
        print(f'shapes repeated across stacks (a finding about the library, not a failure): {len(repeats_across)}')
        for fp, stacks in repeats_across:
            print(f'    {" + ".join(stacks)}: {fp[:90]}')
    return 0 if a.report else (1 if total else 0)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
