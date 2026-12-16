#!/usr/bin/env python3
"""Count the entries whose Shape cell carries a request a lane could send.

Why this exists: on 2026-12-10 this lane quoted "20 of 56 entries have no printed request" to the
owner, and the number had no script behind it. A number with no script is a claim, not a measurement:
it cannot be re-run, so nobody can tell the day it stops being true. This is that measurement, with the
test written down where it can be argued with.

The test is positive, not a token count. An entry counts only if its Shape cell carries a literal a lane
could send:

  - a request line: a method followed by a path or a URL
  - a GraphQL query or mutation
  - a URL with a query string
  - a name=value parameter
  - a header block or a single named header
  - a body: a JSON object, a -d payload, a form body
  - a curl command
  - a percent-encoded value
  - a tool call with its argument
  - a template payload such as {{7*7}}

What does not count: a bare method with no path, a response line, prose that describes a sequence, and
a capture that only reports a status. Those are the four ways a token test over-counts.

Two entries are read by hand and reported beside the number rather than folded into it, because the
owner has ruled on them and a ruling should stay visible:

  - MA-2 anchors a route in code, app.patch('/api/v1/user/profile', ...). The owner ruled on
    2026-12-10 that a named route with a method is enough for a lane to construct a call, so it counts.
    It is reported as a named-route-in-code exception so the literal count stays literal.
  - SSRF-4's Shape carries a name=value string that is the run's status line, not a request. The
    literal test counts it through the name=value rule; the owner's eye does not. The row was
    re-anchored on 2026-12-10 to carry the call as well, and it is named here so the difference is not
    lost inside a total.

Usage, from the repository root:
    python3 scripts/printed-request-check.py
    python3 scripts/printed-request-check.py --repo . --json

Exit code: 0 when rows were parsed and counted, 2 when none were (nothing measured).
"""
import argparse
import glob
import json
import os
import re
import sys

SENDABLE = [
    ('request line', re.compile(r'\b(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+(/[^\s,;)]*|https?://\S+)')),
    ('graphql', re.compile(r'\b(query|mutation)\s+[\w$]*\s*(\(|\{)')),
    ('url with query', re.compile(r'https?://\S+\?\S+=|/[A-Za-z0-9_./-]+\?[A-Za-z_][\w\[\]]*=')),
    ('name=value', re.compile(r'[A-Za-z_][\w\[\]]*\s*=\s*[^\s=|,;)]')),
    ('header', re.compile(r'Headers?:|X-[A-Za-z-]+:|Metadata-Flavor|Content-Type:|Host:')),
    ('body', re.compile(r'\{[^{}\n]{2,}\}|-d\s|form body|JSON body')),
    ('curl', re.compile(r'\bcurl\b')),
    ('percent-encoded value', re.compile(r'(?:%[0-9a-fA-F]{2}){2,}')),
    ('tool call', re.compile(r"fetch\(['\"]|AsyncClient\.|tool call", re.I)),
    ('template payload', re.compile(r'\{\{.*?\}\}')),
]

# A route named in source code rather than in a request: app.patch('/api/v1/user/profile', ...)
CODE_ROUTE = re.compile(r"\b(?:app|router|server|route)\.(get|post|put|patch|delete)\(\s*['\"](/[^'\"]*)['\"]", re.I)

# Entries the owner has ruled on, by id, with the reason the count differs from the literal test.
OWNER_RULINGS = {
    'MA-2': 'named route in code, counted by the owner ruling of 2026-12-10',
}

# Entries the literal test counts and the owner\'s eye does not. Named, never silently dropped.
LITERAL_ONLY = {
    # 'SSRF-4' retired 2026-12-10: 86bab019 put the create call into that row's Shape, so the first
    # name=value the rule matches is now migration.host=169.254.169.254:80 - a real request parameter.
    # The entry named the run's status line, which the patch moved behind the call. An exception list
    # that outlives its reason is how a check starts lying, so the entry is retired rather than reworded.
}

SKIP_FILES = {'INDEX.md', 'MEASURE.md'}
ROW_ID = re.compile(r'^(?:[A-Z]{2,6}|[A-Z]{2,6}-[A-Z])-\d{1,3}$')


def read_rows(path):
    rows = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            if not line.startswith('|'):
                continue
            cells = [c.strip() for c in line.rstrip('\n').strip('|').split('|')]
            if len(cells) < 9 or not ROW_ID.match(cells[0]):
                continue
            rows.append((cells[0], cells[4]))
    return rows


def classify(shape):
    hits = [name for name, pat in SENDABLE if pat.search(shape)]
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.repo, '_knowledge/classes/knowledge/*.md')))
    per_class = []
    total_rows = 0
    for path in files:
        name = os.path.basename(path)[:-3]
        if name in SKIP_FILES:
            continue
        rows = read_rows(path)
        if not rows:
            continue
        with_request, without, code_route = [], [], []
        for rid, shape in rows:
            hits = classify(shape)
            if hits:
                with_request.append((rid, hits))
            elif CODE_ROUTE.search(shape):
                code_route.append(rid)
            else:
                without.append(rid)
        total_rows += len(rows)
        per_class.append(dict(cls=name, entries=len(rows), with_request=len(with_request),
                              code_route=code_route, without=without,
                              reasons={rid: hits for rid, hits in with_request}))

    if total_rows == 0:
        print('printed-request-check: no class rows parsed - nothing measured')
        return 2

    lit = sum(c['with_request'] for c in per_class)
    ruled = sum(len(c['code_route']) for c in per_class)
    print('printed-request-check/1  entries %d  with a printed request %d  named route in code %d  '
          'no request %d' % (total_rows, lit, ruled, total_rows - lit - ruled))
    print('%-18s %7s %8s %9s %6s' % ('class', 'entries', 'request', 'code-route', 'none'))
    for c in per_class:
        print('%-18s %7d %8d %9d %6d' % (c['cls'], c['entries'], c['with_request'],
                                         len(c['code_route']), len(c['without'])))
    print()
    print('counted with a printed request: %d of %d' % (lit, total_rows))
    if ruled:
        print('counted on the owner ruling (named route in code): %d of %d -> %d of %d'
              % (ruled, total_rows, lit + ruled, total_rows))
        for c in per_class:
            for rid in c['code_route']:
                print('  %-8s %-14s %s' % (rid, c['cls'], OWNER_RULINGS.get(rid, 'named route in code')))
    print('entries with no printed request: %d of %d' % (total_rows - lit - ruled, total_rows))
    for c in per_class:
        if c['without']:
            print('  %-14s %s' % (c['cls'], ', '.join(c['without'])))
    named = [(rid, why) for rid, why in LITERAL_ONLY.items()
             if any(rid in c['reasons'] for c in per_class)]
    if named:
        print()
        print('counted by the literal test but named, because the owner\'s eye does not count them:')
        for rid, why in named:
            print('  %-8s %s' % (rid, why))

    if args.json:
        print()
        print(json.dumps(dict(entries=total_rows, with_request=lit, code_route=ruled,
                              no_request=total_rows - lit - ruled, per_class=per_class), indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
