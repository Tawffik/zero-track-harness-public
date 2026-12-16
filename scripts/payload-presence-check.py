#!/usr/bin/env python3
"""Check that the payload a Shape cell states actually appears in a capture the row cites.

Why this exists: knowledge-lint.py checks that the fragments a row chose are verbatim (L4) and that an F row's
anchors carry a method with a path or a recognised payload (L5). Neither can see a row that states a payload in
prose and anchors on some other sentence of the same capture. C35 in PRIMITIVES.md did exactly that: the cell
stated a JSON body that appears nowhere in its source, and the real shape was a header value. A lane that trusts
such a cell sends the wrong request, gets nothing, and closes the class as a false negative.

What it does: for every row, take each backticked token in the Shape cell that looks like a request or a payload,
and check whether it appears in any capture the row's Source cell cites. Tokens that differ from the capture only
by spacing, by a quoted value, or by a number are classified and reported as normalisations rather than absences,
so the output is short enough to read.

Usage, from the repository root:
    python3 scripts/payload-presence-check.py
    python3 scripts/payload-presence-check.py --primitives _knowledge/classes/PRIMITIVES.md
    python3 scripts/payload-presence-check.py --stacks '_knowledge/classes/1*/PRIMITIVES.md'

Exit code is 1 when any row states a payload absent from every capture it cites, and 0 when none does. It was 0
either way until 2026-12-10: a check that prints ABSENT and returns success is a producer, not a gate, and the estate
keeps counting such an instrument as coverage. `--allow-absent` is the audit mode for a lane that wants to read the
report without refusing: it returns 0 and still prints every finding. The normalisation classes above are still the
ones the report's false positives came from, so a finding is worth reading before it is treated as a defect; it is no
longer worth ignoring because the exit code said so.
"""
import argparse
import glob
import os
import re
import sys

SOURCE_ROW = re.compile(r'^\|\s*([SX]\d+)\s*\|.*?\|\s*`?([a-z0-9][a-z0-9./-]*\.md)`?\s*\|\s*$')
# A token is a stand-in, not a payload, when it carries a placeholder the row cannot quote verbatim.
PLACEHOLDER = re.compile(r'(victim|attacker|target|redacted|hash|OperationName|store|canary|example\.com'
                         r'|<[^>]*>|\{[A-Za-z_][A-Za-z_0-9 .\'<>-]*\})', re.I)
METHOD_START = re.compile(r'^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b')
# A candidate is a request line or a body, not a backticked fragment of prose. Without this the report is mostly
# sentence pieces, and a reader stops at the first one.
LOOKS_LIKE_PAYLOAD = re.compile(r'[{}<>=\[\]%;:"\']')


KEY_CELL = re.compile(r'^\|\s*([SX]\d+)\s*\|')


def capture_index(captures):
    """Every capture on disk, by the key its filename starts with: `x34-negative-tokens.md` is X34.

    The SOURCES.md row is the authority on which capture a key owns, but not every row states it in the shape
    SOURCE_ROW wants: a row whose last cell is a description rather than a backticked filename resolved to nothing, so
    X88, X89, S102 and S103 were reported as "no capture on disk" while their captures sat in the directory. A key
    whose row names no file is resolved from the filenames instead, and only then.
    """
    idx = {}
    if not (captures and os.path.isdir(captures)):
        return idx
    for name in sorted(os.listdir(captures)):
        if not name.endswith('.md'):
            continue
        idx.setdefault(name.split('-')[0].lower(), []).append(name)
    return idx


def read_sources(path, captures=None):
    keys = {}
    idx = capture_index(captures)
    ambiguous = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.rstrip('\n')
            m = SOURCE_ROW.match(line)
            if m:
                keys[m.group(1)] = os.path.basename(m.group(2))
                continue
            m = KEY_CELL.match(line)
            if not m:
                continue
            key = m.group(1)
            if key in keys:
                continue
            hits = idx.get(key.lower(), [])
            if len(hits) == 1:
                keys[key] = hits[0]
            elif len(hits) > 1:
                keys[key] = hits[0]
                ambiguous.append((key, hits))
            elif hits:
                keys[key] = hits[0]
                ambiguous.append((key, hits))
    read_sources.ambiguous = ambiguous
    return keys


def row_shape_and_sources(line):
    cells = line.split('|')
    if len(cells) < 9:
        return None
    return cells[5], cells[7]


REQUEST_LINE = re.compile(r'^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+(\S+)$')


def request_line_state(token, text):
    """Three states for a request line, because a capture prints the method and the URL on separate lines.

    'literal' when 'METHOD /path' occurs as one string; 'split' when the method occurs before the path in the same
    capture even across a line break; 'absent' when the path is nowhere in the capture after the method. Only 'absent'
    is a finding: the first two both mean the source prints the request, and calling the second one absent is what makes
    a reader stop trusting the report.
    """
    m = REQUEST_LINE.match(token)
    if not m:
        return None
    method, path = m.group(1), m.group(2)
    if token in text:
        return 'literal'
    for candidate in (path, path.lstrip('/')):
        for hit in re.finditer(r'\b' + method + r'\b', text):
            if text.find(candidate, hit.end()) != -1:
                return 'split'
    # A fourth state, because a hand check of the first version's output found it and folding it into 'absent' is
    # what produced most of that version's false positives: the path is printed and the method is not.
    for candidate in (path, path.lstrip('/')):
        if candidate in text:
            return 'path-only'
    return 'absent'


def classify(token, text):
    """None when the token is present, else how it differs from the capture."""
    if token in text:
        return None
    if REQUEST_LINE.match(token):
        state = request_line_state(token, text)
        return None if state in ('literal', 'split') else 'ABSENT'
    if re.sub(r'\s+', ' ', token) in re.sub(r'\s+', ' ', text):
        return 'spacing'
    if re.search(re.sub(r'"[^"]{0,40}"', '"[^"]{0,80}"', re.escape(token)), text):
        return 'quoted-value'
    if re.search(re.sub(r'\d+', r'\\d+', re.escape(token)), text):
        return 'numeric'
    return 'ABSENT'


def check(paths, id_pattern, captures_dir, keys, out, split_out, tally):
    tested = 0
    untestable = []
    for path in paths:
        with open(path, encoding='utf-8') as fh:
            for line in fh:
                m = re.match(id_pattern, line)
                if not m:
                    continue
                parts = row_shape_and_sources(line)
                if not parts:
                    continue
                shape, source_cell = parts
                cited = re.findall(r'\b([SX]\d+)\b', source_cell)
                caps = [os.path.join(captures_dir, keys[k]) for k in cited
                        if k in keys and os.path.exists(os.path.join(captures_dir, keys[k]))]
                if not caps:
                    untestable.append((os.path.relpath(path), m.group(1), cited))
                    continue
                tested += 1
                text = ''
                for cap in caps:
                    with open(cap, encoding='utf-8', errors='ignore') as fh:
                        text += fh.read()
                findings = []
                for token in (t.strip() for t in re.findall(r'`([^`]{8,140})`', shape)):
                    if PLACEHOLDER.search(token) or token.startswith('[A: '):
                        continue
                    if REQUEST_LINE.match(token):
                        state = request_line_state(token, text)
                        tally[state] = tally.get(state, 0) + 1
                        if state == 'absent':
                            findings.append(('ABSENT', token))
                        elif state in ('split', 'path-only'):
                            findings.append((state, token))
                        continue
                    if not LOOKS_LIKE_PAYLOAD.search(token):
                        continue
                    if not (token.startswith(('{', '[')) or ('=' in token and ' ' not in token)):
                        continue
                    verdict = classify(token, text)
                    if verdict:
                        tally[verdict] = tally.get(verdict, 0) + 1
                        findings.append((verdict, token))
                if any(v == 'ABSENT' for v, _ in findings):
                    out.append((os.path.relpath(path), m.group(1), cited, findings))
                elif findings:
                    split_out.append((os.path.relpath(path), m.group(1), cited, findings))
    return tested, untestable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--primitives', default='_knowledge/classes/PRIMITIVES.md')
    ap.add_argument('--stacks', action='append', default=None,
                    help='glob for a stack PRIMITIVES file; repeatable. Defaults to the two globs below, so a '
                         'plain run covers both axes; without that default a plain run silently reports zero stack '
                         'rows and a reader concludes the stack axis was checked when it was not.')
    ap.add_argument('--sources', default='_knowledge/sources/SOURCES.md')
    ap.add_argument('--captures', default='_knowledge/sources/captures')
    ap.add_argument('--allow-absent', action='store_true',
                    help='audit mode: exit 0 even when a row states a payload absent from every capture it cites')
    args = ap.parse_args()

    if not args.stacks:
        args.stacks = ['_knowledge/*/PRIMITIVES.md', '_knowledge/clinical/*/PRIMITIVES.md']
    keys = read_sources(args.sources, args.captures)
    out = []
    split_out = []
    tally = {}
    class_paths = [args.primitives] if os.path.exists(args.primitives) else []
    stack_paths = []
    for pattern in args.stacks:
        for hit in sorted(glob.glob(pattern)):
            # _knowledge/classes/PRIMITIVES.md is the class axis and is already read above.
            if '/classes/' in hit:
                continue
            stack_paths.append(hit)
    tested_c, un_c = check(class_paths, r'^\|\s*(C\d+)\s*\|', args.captures, keys, out, split_out, tally)
    tested_s, un_s = check(stack_paths, r'^\|\s*(\d+)\s*\|', args.captures, keys, out, split_out, tally)

    print(f'class rows checked {tested_c}, stack rows checked {tested_s}')
    amb = getattr(read_sources, 'ambiguous', [])
    if amb:
        print(f'keys resolved from filenames where the row named no file: {len(amb)}, '
              f'of which {sum(1 for k, h in amb if len(h) > 1)} had more than one candidate')
        for k, h in amb:
            if len(h) > 1:
                print(f'  {k}: {", ".join(h)} (took the first)')
    if un_c or un_s:
        print('rows with no capture on disk for any cited key:')
        for f, rid, cited in un_c + un_s:
            print(f'  {f} {rid} cites {cited or "no key"}')
    print('request lines: {l} matched as one literal, {s} matched as method-then-path, {p} have the path but no method '
          'in the capture, {a} absent (the only finding)'.format(
              l=tally.get('literal', 0), s=tally.get('split', 0), p=tally.get('path-only', 0), a=tally.get('absent', 0)))
    other = ', '.join(f'{k} {v}' for k, v in sorted(tally.items())
                      if k not in ('literal', 'split', 'path-only', 'absent'))
    if other:
        print(f'other tokens classified as normalisations: {other}')
    if split_out:
        print('')
        print('not findings, but the row states more than the source prints:')
        for f, rid, cited, findings in split_out:
            print(f'  {f} {rid} cites {cited}: ' + '; '.join(t for v, t in findings))
    print('')
    print(f'rows stating a payload absent from every capture they cite: {len(out)}')
    for f, rid, cited, findings in out:
        print(f'\n  {f} {rid} cites {cited}')
        for verdict, token in findings:
            print(f'    {verdict}: {token}')
    if out and not args.allow_absent:
        print('')
        print(f'REFUSED: {len(out)} row(s) state a payload absent from every capture they cite')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
