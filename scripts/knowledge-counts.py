#!/usr/bin/env python3
"""The knowledge-counts claim: the lint reconciles, and the count it read is dated.

The old row grepped for a fixed string ("rows:197  anchors:234  resolving:185"), so it failed on arithmetic rather
than on substance the moment a class file landed, and the only fix available was to write in another number that would
go stale the same way. This checks the property instead of the number:

  1. `knowledge-lint.py --gate` exits 0 - no L1 to L12 failure;
  2. the run prints its reconciliation line, `anchors by kind: ...`, so the header's `resolving` cannot be read as a
     shortfall without the line that explains it;
  3. the line's own arithmetic holds: anchors that resolve verbatim plus anchors that are `[A: none]` equal the anchor
     count in the header, and no anchor fails L2, L3 or L4.

The count it read is printed on the one line this exits with, carrying the date of the read and the commit the tree is
at, so the record `claim_check.py record` appends to `_shared/CHECKS.jsonl` holds a dated count rather than the command
holding a number. A claim nobody has seen fail is not yet a claim: `scripts/zt_selftest.py` seeds an anchor whose
fragment is not in its capture as the case `claim-knowledge-counts`, runs this on the clean copy first, and asserts
the seeded copy exits 1 (2026-12-09).
"""
import argparse
import datetime as dt
import re
import subprocess
import sys
import os

HEADER = re.compile(r'rows:(\d+)\s+anchors:(\d+)\s+resolving:(\d+)')
KINDS = re.compile(r'anchors by kind:\s*(\d+)\s+resolve verbatim,\s*(\d+)\s+are \[A: none\]')
FAILS = re.compile(r'(\d+)\s+fail L2/L3/L4')


def head_sha(repo):
    try:
        out = subprocess.run(['git', '-C', repo, 'rev-parse', '--short', 'HEAD'],
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip() if out.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError):
        return ''


def main(argv):
    ap = argparse.ArgumentParser(prog='knowledge-counts')
    ap.add_argument('--repo', default='.')
    a = ap.parse_args(argv)

    lint = os.path.join(a.repo, 'scripts', 'knowledge-lint.py')
    run = subprocess.run([sys.executable, lint, '--repo', a.repo, '--gate'],
                         capture_output=True, text=True)
    out = run.stdout + run.stderr
    gate_ok = run.returncode == 0

    sha = head_sha(a.repo)
    where = 'read %s%s' % (dt.datetime.now(dt.timezone.utc).date().isoformat(), (' at ' + sha) if sha else '')

    h = HEADER.search(out)
    k = KINDS.search(out)
    f = FAILS.search(out)
    if not h or not k or not f:
        missing = 'the reconciliation line' if not k else 'the header'
        print('knowledge counts NOT reconciled, %s: %s is missing from the lint output, so the counts it prints '
              'cannot be read as a pass' % (where, missing))
        return 1

    rows, anchors, resolving = (int(x) for x in h.groups())
    verbatim, none = (int(x) for x in k.groups())
    fails = int(f.group(1))

    problems = []
    if verbatim + none != anchors:
        problems.append('%d resolve + %d [A: none] != %d anchors' % (verbatim, none, anchors))
    if resolving != verbatim:
        problems.append('header resolving:%d != %d resolve verbatim' % (resolving, verbatim))
    if fails:
        problems.append('%d anchor(s) fail L2/L3/L4' % fails)
    if not gate_ok:
        problems.append('the lint gate exited %d' % run.returncode)

    counts = ('rows:%d anchors:%d resolving:%d [A: none]:%d fail L2/L3/L4:%d'
              % (rows, anchors, resolving, none, fails))
    if problems:
        print('knowledge counts FAIL, %s: %s (%s)'
              % (where, '; '.join(problems), counts))
        return 1
    print('knowledge counts reconciled, %s: %s - %d + %d = %d, gate exits 0'
          % (where, counts, verbatim, none, anchors))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
