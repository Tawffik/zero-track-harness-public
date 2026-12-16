#!/usr/bin/env python3
"""Count the objective blocks in the class files and how many of them have never been run.

Why this exists: the four-fields work added a block per entry to two class files, each block carrying
OBJECTIVE / TEST / INPUT / SIGNAL / CONFIRMED BY / LINK / SOURCE. "11 of 17 blocks never run" was quoted
from those cells by hand. A hand count of a number the owner repeats is a claim, so this counts the cells
themselves and prints the arithmetic.

What it reads: a block opens on a line whose first token is a bold entry id (`**BL-1** - ...`), and every
`- CONFIRMED BY:` line before the next block belongs to it. Three states, because a block that carries no
CONFIRMED BY line at all is a defect in the block rather than a block that has not been run:

  - none:      the value is `none` (the block is sourced and unrun, which is allowed)
  - confirmed: the value names a run, a programme, or a measurement
  - missing:   the block has no CONFIRMED BY line

Usage, from the repository root:
    python3 scripts/confirmed-by-check.py
    python3 scripts/confirmed-by-check.py --repo . --json

Exit code: 0 when blocks were parsed and counted, 2 when none were (nothing measured).
"""
import argparse
import glob
import json
import os
import re
import sys

BLOCK_OPEN = re.compile(r'^\*\*([A-Z][A-Z-]*-\d+)\*\*')
CONFIRMED = re.compile(r'^- CONFIRMED BY:\s*(.*)$')
SKIP_FILES = {'INDEX.md', 'MEASURE.md'}


def count_file(path):
    blocks = []
    current = None
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            m = BLOCK_OPEN.match(line)
            if m:
                current = {'id': m.group(1), 'confirmed_by': None}
                blocks.append(current)
                continue
            if current is None:
                continue
            c = CONFIRMED.match(line.rstrip('\n'))
            if c:
                current['confirmed_by'] = c.group(1).strip()
    for b in blocks:
        v = b['confirmed_by']
        if v is None:
            b['state'] = 'missing'
        elif v.lower().startswith('none'):
            b['state'] = 'none'
        elif v == '':
            b['state'] = 'missing'
        else:
            b['state'] = 'confirmed'
    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.repo, '_knowledge/classes/knowledge/*.md')))
    per_class = []
    for path in files:
        name = os.path.basename(path)[:-3]
        if name in SKIP_FILES:
            continue
        blocks = count_file(path)
        if not blocks:
            continue
        per_class.append(dict(cls=name, blocks=blocks,
                              none=[b['id'] for b in blocks if b['state'] == 'none'],
                              confirmed=[b['id'] for b in blocks if b['state'] == 'confirmed'],
                              missing=[b['id'] for b in blocks if b['state'] == 'missing']))

    total = sum(len(c['blocks']) for c in per_class)
    if total == 0:
        print('confirmed-by-check: no objective blocks parsed - nothing measured')
        return 2

    none = sum(len(c['none']) for c in per_class)
    conf = sum(len(c['confirmed']) for c in per_class)
    miss = sum(len(c['missing']) for c in per_class)
    print('confirmed-by-check/1  blocks %d  none %d  confirmed %d  missing the cell %d'
          % (total, none, conf, miss))
    print('%-18s %7s %6s %10s %8s' % ('class', 'blocks', 'none', 'confirmed', 'missing'))
    for c in per_class:
        print('%-18s %7d %6d %10d %8d' % (c['cls'], len(c['blocks']), len(c['none']),
                                          len(c['confirmed']), len(c['missing'])))
    print()
    print('blocks never run (CONFIRMED BY: none): %d of %d' % (none, total))
    for c in per_class:
        if c['none']:
            print('  %-14s %s' % (c['cls'], ', '.join(c['none'])))
    if miss:
        print('blocks with no CONFIRMED BY cell at all: %d - %s'
              % (miss, ', '.join('%s %s' % (c['cls'], i) for c in per_class for i in c['missing'])))
    if args.json:
        print()
        print(json.dumps(dict(blocks=total, none=none, confirmed=conf, missing=miss,
                              per_class=per_class), indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
