#!/usr/bin/env python3
"""Refuse an evidence file whose header names neither a map row nor a primitive.

Rule 61 binds an attempt to the row it attacks and the primitive it uses, and `scripts/zt_bind.py` enforces it for
`attempts/`. Evidence files were never checked, so a lane could run a whole night with no row and no primitive and
nothing failed: on 2026-12-07 lane 4 did exactly that, because its own file named a plan path that does not exist and
nothing outside the plan asked for the binding.

The header is the first twenty lines. One of `map_row:` or `map_missing:` is required, and `primitive:` is always
required. A file added before the rule (2026-12-08) is grandfathered in `scripts/evidence_header_allow.txt`, one path
per line with the reason, the same shape as `scripts/secret_scan_allow.txt`. A grandfathered file is not a pass: it is
recorded debt, and the count is printed on every run so it cannot be forgotten.

Exit 1 if any file outside the allowlist has no header.
"""

import argparse
import fnmatch
import os
import sys

HEADER_LINES = 20
ALLOW = 'scripts/evidence_header_allow.txt'


def evidence_files(repo):
    out = []
    base = os.path.join(repo, 'programmes')
    if not os.path.isdir(base):
        return out
    for programme in sorted(os.listdir(base)):
        pdir = os.path.join(base, programme)
        if not os.path.isdir(pdir):
            continue
        for entry in sorted(os.listdir(pdir)):
            if not fnmatch.fnmatch(entry, '0*-evidence'):
                continue
            edir = os.path.join(pdir, entry)
            for root, _dirs, files in os.walk(edir):
                for name in sorted(files):
                    if not name.endswith('.md'):
                        continue
                    # An index or a readme describes a folder; it measures nothing, so it carries no header.
                    if name in ('README.md', 'INDEX.md'):
                        continue
                    out.append(os.path.relpath(os.path.join(root, name), repo))
    return out


def load_allow(repo):
    allow = {}
    path = os.path.join(repo, ALLOW)
    if not os.path.isfile(path):
        return allow
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split(None, 1)
            allow[parts[0]] = parts[1] if len(parts) > 1 else ''
    return allow


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    args = ap.parse_args()

    allow = load_allow(args.repo)
    checked = grandfathered = 0
    refused, missing_row, missing_prim = [], [], []

    for rel in evidence_files(args.repo):
        checked += 1
        if rel in allow:
            grandfathered += 1
            continue
        with open(os.path.join(args.repo, rel), encoding='utf-8', errors='replace') as fh:
            head = [next(fh, '') for _ in range(HEADER_LINES)]
        text = ''.join(head)
        has_row = any(l.startswith('map_row:') or l.startswith('map_missing:') for l in head)
        has_prim = any(l.startswith('primitive:') for l in head)
        if not has_row:
            missing_row.append(rel)
        if not has_prim:
            missing_prim.append(rel)
        if not has_row or not has_prim:
            refused.append(rel)

    if refused:
        print('evidence-header/1  FAIL  %d file(s) checked, %d grandfathered, %d refused'
              % (checked, grandfathered, len(refused)))
        for rel in refused:
            why = []
            if rel in missing_row:
                why.append('no map_row/map_missing')
            if rel in missing_prim:
                why.append('no primitive')
            print('  refused  %s  (%s)' % (rel, ', '.join(why)))
        print('  the header template is _shared/templates/EVIDENCE.md; the rule is Rule 61')
        return 1

    print('evidence-header/1  CLEAN  %d file(s) checked, %d grandfathered in %s, 0 refused'
          % (checked, grandfathered, ALLOW))
    return 0


if __name__ == '__main__':
    sys.exit(main())
