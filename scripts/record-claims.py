#!/usr/bin/env python3
"""record-claims - a record that makes a claim about another file, checked against that file.

Why this exists: on 2026-12-11 four records in this tree said something the tree no longer did. `HIS-WORDS-OPEN.md`
called three gates suspended that had been restored five minutes after it was written; the pointer page to
`HIS-WORDS-3D.md` carried a four-day-old count with no route to the moving half; the day's decisions file sent a
reader to `/downloads/`, a directory that exists in one lane's sandbox and nowhere a later reader can open. None of
them was a lie when it was written and every one of them was false by the time it was read, which is the failure mode
a dated record has and a checked record does not.

What it does: four claims, each one a record read against the file it names. No claim is checked against a copy of
itself, and nothing here is a restatement of a count that another file owns.

Usage, from the repository root:
    python3 scripts/record-claims.py --repo .
    python3 scripts/record-claims.py --repo . --only suspension
    python3 scripts/record-claims.py --repo . --only counts,plan-targets

Exit code is 1 when any claim disagrees with the file it names and 0 when all of them hold, so it can be run before a
push. It is a command and not a gate row: nothing in `scripts/gate-loop.py` calls it yet, and this line is the whole
of the caveat.
"""
import argparse
import os
import re
import sys

SUSPEND_FILE = os.path.join('_shared', 'GATE-SUSPENDED.txt')
OPEN_FILE = os.path.join('_shared', 'HIS-WORDS-OPEN.md')
POINTER_FILE = os.path.join('_shared', 'HIS-WORDS-3D.md')
PLAN_FILE = os.path.join('_shared', 'PLAN.md')
DAILY_DIR = os.path.join('_shared', 'DAILY')

GATE_NAME = re.compile(r'^[a-z][a-z0-9-]+$')
ROW_CELL = re.compile(r'^[\d,\s]+$')
COUNT_WORD = {'one': 1, 'two': 2, 'three': 3}


def read(path):
    with open(path, encoding='utf-8') as fh:
        return fh.read()


def suspended_gates(repo):
    """The gates a push is actually blocked by: bare names in the suspension list, comments ignored."""
    names = set()
    for line in read(os.path.join(repo, SUSPEND_FILE)).splitlines():
        line = line.strip()
        if line and not line.startswith('#') and GATE_NAME.match(line):
            names.add(line)
    return names


def claim_suspension(repo):
    """A line that says a gate is suspended must name a gate the suspension file names, or say it was restored.

    The suspension file is the authority on what blocks a push. A record that says a gate blocks nothing is read by
    the next lane instead of the suspension file, so it is checked against it rather than trusted.
    """
    gates = suspended_gates(repo)
    bad = []
    for number, line in enumerate(read(os.path.join(repo, OPEN_FILE)).splitlines(), 1):
        if 'suspended from the push path' not in line:
            continue
        if 'restored' in line.lower():
            continue
        # The gate a row is about is the first `scripts/<name>.py` in it; any bare gate name after the phrase is
        # named by the sentence that carries the claim. Everything else on the line is prose about something else.
        named = set()
        subject = re.search(r'`scripts/([a-z][a-z0-9-]+)\.py`', line)
        if subject:
            named.add(subject.group(1))
        tail = line[line.index('suspended from the push path'):]
        named.update(t for t in re.findall(r'`([^`]+)`', tail) if GATE_NAME.match(t))
        for name in sorted(named):
            if name not in gates:
                bad.append('%s:%d says `%s` is suspended from the push path; %s does not name it'
                           % (OPEN_FILE, number, name, SUSPEND_FILE))
    return bad


def rows_under(text, prefix):
    """Row ids in the first column of the table under the heading that starts with `prefix`."""
    ids, inside = set(), False
    for line in text.splitlines():
        if line.startswith('### ') or line.startswith('## '):
            inside = line.strip().startswith(prefix)
            continue
        if not inside or not line.startswith('|'):
            continue
        cell = line.split('|')[1].strip()
        if ROW_CELL.match(cell):
            ids.update(part.strip() for part in cell.split(',') if part.strip())
    return ids


def claim_counts(repo):
    """The closed count the pointer page states must equal the row numbers its own closed tables carry.

    A count typed beside a table is a second copy of the table, and the two drift. The table is the authority.
    """
    open_text = read(os.path.join(repo, OPEN_FILE))
    closed = rows_under(open_text, '### Closed, and the file')
    mechanism = rows_under(open_text, '## Mechanism landed')
    still_open = rows_under(open_text, '### Open,')
    parked = rows_under(open_text, '### Parked,')
    pointer = read(os.path.join(repo, POINTER_FILE))
    bad = []
    total = len(closed | mechanism | still_open | parked)
    if total != 22:
        bad.append('%s: the four tables carry %d of the 22 rows (%d closed, %d as a landed mechanism, %d open, '
                   '%d parked)' % (OPEN_FILE, total, len(closed), len(mechanism), len(still_open), len(parked)))
    twice = (closed & still_open) | (mechanism & still_open) | (closed & parked) | (still_open & parked) | (mechanism & parked)
    if twice:
        bad.append('%s: rows %s are listed in two tables at once' % (OPEN_FILE, ', '.join(sorted(twice))))
    stated = re.search(r'(\d+)\s+of the 22 closed', pointer)
    if not stated:
        bad.append('%s: states no closed count, so a reader carries the verdicts of 2026-12-09 out of the page'
                   % POINTER_FILE)
    elif int(stated.group(1)) != len(closed):
        bad.append('%s: says %s of the 22 closed; the closed tables in %s carry %d'
                   % (POINTER_FILE, stated.group(1), OPEN_FILE, len(closed)))
    if os.path.basename(OPEN_FILE) not in pointer:
        bad.append('%s: names no route to %s, the file that carries the current state' % (POINTER_FILE, OPEN_FILE))
    return bad


def plan_targets(repo):
    """The target headings under Part two of the plan, which is the file that answers which target is worked."""
    text = read(os.path.join(repo, PLAN_FILE))
    start = text.find('## Part two')
    if start < 0:
        return []
    part = text[start:]
    end = part.find('\n## ', 4)
    if end > 0:
        part = part[:end]
    return [m.group(1).strip() for m in re.finditer(r'^### \d+\.\s+(.+)$', part, re.M)]


def newest_daily(repo):
    directory = os.path.join(repo, DAILY_DIR)
    if not os.path.isdir(directory):
        return None, None
    names = sorted(n for n in os.listdir(directory) if re.match(r'^\d{4}-\d{2}-\d{2}\.md$', n))
    if not names:
        return None, None
    return names[-1], os.path.join(directory, names[-1])


def claim_plan_targets(repo):
    """A section dated today that cites the plan must name today's targets and state today's count.

    This is the claim rows 42, 47, 68, 73 and 74 turn on: a section that reads as current and names a target the plan
    does not is how a day runs outside its set.
    """
    targets = plan_targets(repo)
    if not targets:
        return ['%s: Part two names no target heading' % PLAN_FILE]
    # The newest section is the one a reader takes as current: the file is written newest first.
    bad, section, inside, seen = [], None, False, False
    for number, line in enumerate(read(os.path.join(repo, OPEN_FILE)).splitlines(), 1):
        if line.startswith('## '):
            if seen:
                inside = False
            else:
                section = line[3:].strip()
                seen = inside = bool(re.match(r'^\d{4}-\d{2}-\d{2}', section))
            continue
        if not inside or PLAN_FILE.replace(os.sep, '/') not in line:
            continue
        for target in targets:
            if target not in line:
                bad.append('%s:%d is in the newest section (%s) and does not name %s, a target %s names today'
                           % (OPEN_FILE, number, section.split(',')[0], target, PLAN_FILE))
        for word, value in COUNT_WORD.items():
            if re.search(r'\b%s\s+targets?\b' % word, line) and value != len(targets):
                bad.append('%s:%d states %s target(s); %s names %d'
                           % (OPEN_FILE, number, word, PLAN_FILE, len(targets)))
    return bad


def claim_scratch_path(repo):
    """The day's decisions file may not send a reader to a lane's scratch directory.

    `/downloads/` is one sandbox's working directory. A record whose only copy is named by that path is lost at the
    next reset, which is the thing the daily layer exists to prevent.
    """
    name, path = newest_daily(repo)
    if not path:
        return ['%s: no day file to read' % DAILY_DIR]
    bad = []
    for number, line in enumerate(read(path).splitlines(), 1):
        if '/downloads/' in line:
            bad.append('%s:%d names a /downloads/ path, which exists in one lane and not in the tree'
                       % (os.path.join(DAILY_DIR, name), number))
    return bad


CLAIMS = [
    ('suspension', claim_suspension),
    ('counts', claim_counts),
    ('plan-targets', claim_plan_targets),
    ('scratch-path', claim_scratch_path),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--repo', default='.', help='repository root')
    parser.add_argument('--only', default='', help='comma-separated claim names to run')
    args = parser.parse_args(argv)
    wanted = [n.strip() for n in args.only.split(',') if n.strip()] or [n for n, _ in CLAIMS]
    unknown = [n for n in wanted if n not in dict(CLAIMS)]
    if unknown:
        parser.error('unknown claim(s): %s' % ', '.join(unknown))
    failures = 0
    for name, check in CLAIMS:
        if name not in wanted:
            continue
        bad = check(args.repo)
        if bad:
            failures += len(bad)
            print('REFUSED %s' % name)
            for line in bad:
                print('  %s' % line)
        else:
            print('PASS    %s' % name)
    print('record-claims: %d claim(s) checked, %d refusal(s)' % (len(wanted), failures))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
