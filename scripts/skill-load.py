#!/usr/bin/env python3
"""skill-load - a skill that was on disk is not a skill that was read.

The class skills in `playbooks/` are only worth writing if a run shows it loaded one. This check reads the receipt a lane
writes in its attempt header - `skill: playbooks/<class>.md`, beside the `map_row:` and `primitive:` lines the evidence
header already requires - and answers two questions no other gate asks:

  * which skills has any attempt ever cited, and which have never been cited at all;
  * which attempts carry no receipt, so a library nobody opens is visible instead of assumed.

**A receipt must prove use, not a read.** From 2026-12-15 a technique receipt carries two more lines: the falsifier the
lane checked and the artefact the attempt produced, whose path must exist in this tree. A lane that names a skill and
nothing else has told the record that it read a file; a lane that names the observation that would have closed the move
and the file the attempt left behind has told the record what it did with it. Playbook receipts are exempt, because that
library belongs to another lane and this check is not the place to impose a rule on it.

**Two libraries, one receipt.** `playbooks/` holds the class skills and `_knowledge/skills/` holds the technique
skills, and a lane may cite either. A playbook receipt is `skill: playbooks/<class>.md`; a technique receipt is
`skill: _knowledge/skills/SK-nnn.md`. Both are counted, both are refused when the id does not exist, and the second
one is why this file changed on 2026-12-15: the technique library is wired into the lane brief, and a skill that is
loaded but never cited is a skill whose print nobody acted on. A receipt naming an id that is not in the registry is
refused with the ids that are, so a lane is sent to the registry rather than to its memory.

A lane that finds no class for its surface has a receipt too: `skill: none - <why no class covers this>`, with at
least a dozen characters of reason. A bare `skill: none` is refused, because "nothing fitted" with no reason is the
nearest-row failure wearing the honest form, and a receipt that names a real file the index does not list is refused
with the missing row named, so a lane is not sent to correct a citation that was right.

The rule starts on a date rather than at the beginning, because every attempt written before it would fail and a gate
that reds a tree for history is a gate a lane learns to ignore. Attempts before `--since` are counted as debt and printed;
attempts on or after it are refused.

The second question is the one a write-up cannot answer for itself: a timing a lane returns has to be a timing it
measured. An attempt citing a skill carries its clock readings - `window: start=<iso> end=<iso>`, `first: <iso>`, and
`false: <iso>..<iso>` or `false: 0` - and restates them as `timings: wall=<d> first=<d> false=<d>`. The check recomputes
all three from the readings and refuses the attempt when a restated duration disagrees with them, so a rounded figure or
an inherited number cannot pass as a measurement.

  python3 scripts/skill-load.py --repo .              # report: receipts per skill, and the debt
  python3 scripts/skill-load.py --repo . --check      # exit 1 on a post-rule attempt with no receipt, or a receipt naming
                                                      # a file that is not a skill in this tree, or timings that its own
                                                      # clock readings do not give
  python3 scripts/skill-load.py --prove               # the refusal cases, on a temporary tree

Exit: 0 every post-rule attempt carries a receipt, 1 one does not, 3 nothing to measure (no attempts, or no skills).
"""
from __future__ import annotations

import argparse
import datetime
import glob
import os
import re
import shutil
import sys
import tempfile

SKILL_DIR = 'playbooks'
# The technique library, added 2026-12-15. Kept as a second root rather than a second script: a receipt is a receipt,
# and two checkers would disagree about the same attempt line the day one of them was edited.
KNOWLEDGE_DIR = '_knowledge/skills'
KNOWLEDGE_PREFIX = KNOWLEDGE_DIR + '/'
# The day the technique receipts started having to prove use. Attempts before it are counted as debt for
# this rule only, for the same reason the receipt rule has a start date: a gate that reds a tree for history
# is a gate a lane learns to ignore, and no attempt written before the rule could have met it.
PROOF_SINCE = "2026-12-15"
PROOF_MIN = 12
NOT_SKILLS = {'INDEX.md', 'PLAYBOOKS.md'}
ATTEMPT_GLOBS = ('programmes/*/attempts/*.md',)
RECEIPT = re.compile(r'^\s*skill:\s*(\S+)\s*$', re.M)
DECLARED = re.compile(r'^\s*skill:\s*[*_`]*\s*(none|withheld)\b[\s*.:`-]*(.*)$', re.M)
NONE_REASON_MIN = 12
TABLE_LINK = re.compile(r'^\|\s*\d+\s*\|\s*\[([\w.-]+\.md)\]\(\1\)', re.M)
DATE = re.compile(r'(\d{4}-\d{2}-\d{2})')
DEFAULT_SINCE = '2026-12-11'
WINDOW = re.compile(r'^\s*window:\s*start=(\S+)\s+end=(\S+)\s*$', re.M)
FIRST = re.compile(r'^\s*first:\s*(\S+)\s*$', re.M)
FALSE = re.compile(r'^\s*false:\s*(\S+)\s*$', re.M)
TIMINGS = re.compile(r'^\s*timings:\s*wall=(\S+)\s+first=(\S+)\s+false=(\S+)\s*$', re.M)
FALSIFIER = re.compile(r'^\s*falsifier:\s*(.+)$', re.M)
ARTEFACT = re.compile(r'^\s*artefact:\s*(\S+)\s*$', re.M)
ISO = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})?$')
DUR = re.compile(r'^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$')


def skills(repo):
    """Every skill a receipt may cite, as the exact string a receipt carries.

    Two roots, one list. `playbooks/` is the class library and its receipts are `playbooks/<class>.md`; its members are
    the ones the index's numbered table lists, so the table is the registry there. `_knowledge/skills/` is the technique
    library and its receipts are `_knowledge/skills/SK-nnn.md`; its members are the files named by an id, which is the
    same rule `scripts/skill_loader.py` loads by, so the two cannot disagree about what exists.

    A document the index mentions in prose - the case ledger, a record - is not a skill and does not count as one, which
    matters because the number this prints is the number a report quotes.
    """
    base = os.path.join(repo, SKILL_DIR)
    names = []
    if os.path.isdir(base):
        index = os.path.join(base, 'INDEX.md')
        if os.path.isfile(index):
            with open(index, encoding='utf-8', errors='ignore') as fh:
                listed = set(TABLE_LINK.findall(fh.read()))
            names = sorted(f for f in listed if os.path.isfile(os.path.join(base, f)))
        else:
            names = sorted(f for f in os.listdir(base)
                           if f.endswith('.md') and f not in NOT_SKILLS)
    out = [SKILL_DIR + '/' + n for n in names]
    out.extend(knowledge_skills(repo))
    return out


def knowledge_skills(repo):
    """The technique skills, in receipt form: `_knowledge/skills/SK-nnn.md`.

    The file name is the type here, exactly as the loader has it: a file called `SK-001.md` is a skill, and README,
    HARVEST and INDEX are documents beside them that no receipt may cite.
    """
    base = os.path.join(repo, KNOWLEDGE_DIR)
    if not os.path.isdir(base):
        return []
    return sorted(KNOWLEDGE_PREFIX + f for f in os.listdir(base)
                  if re.match(r'^SK-\d{3}\.md$', f) and os.path.isfile(os.path.join(base, f)))


def index_listed(repo):
    """Every skill name the index's numbered table lists, whether or not the file is in the tree.

    Kept apart from `skills()` so a refusal can say which of the two is missing: the row or the file. A lane told
    "names no skill in this tree" when its citation was right and the row was absent goes and edits the citation.
    """
    index = os.path.join(repo, SKILL_DIR, 'INDEX.md')
    if not os.path.isfile(index):
        return set()
    with open(index, encoding='utf-8', errors='ignore') as fh:
        return set(TABLE_LINK.findall(fh.read()))


def why_not_a_skill(repo, name):
    """Why this receipt names nothing loadable, in the words of whichever library it was aimed at.

    The two refusals are different sentences on purpose. A playbook receipt that names a real file the index does not
    list is told to add the row; a technique receipt that names an id nobody holds is told which ids exist, because the
    id space is short enough to print and a lane that invented SK-099 needs the list rather than a principle.
    """
    if name.startswith(KNOWLEDGE_PREFIX):
        sid = name[len(KNOWLEDGE_PREFIX):]
        known = [os.path.basename(p)[:-3] for p in knowledge_skills(repo)]
        if not known:
            return 'no %s in this tree, so no technique receipt can be honoured' % KNOWLEDGE_DIR
        if sid.endswith('.md') and os.path.isfile(os.path.join(repo, KNOWLEDGE_DIR, sid)):
            return ('the registry has no row for %s, so no lane can find it - regenerate it, the receipt names a real '
                    'skill' % sid)
        return ('no skill file at %s - %s holds %d ids: %s%s. A receipt for an id that is not one of them is a move '
                'that does not exist' % (name, KNOWLEDGE_DIR, len(known), ', '.join(known[:6]),
                                         ' ...' if len(known) > 6 else ''))
    if not name.startswith(SKILL_DIR + '/'):
        return ('the receipt is neither `%s/<class>.md` nor `%sSK-nnn.md`' % (SKILL_DIR, KNOWLEDGE_PREFIX))
    target = name[len(SKILL_DIR) + 1:]
    if target in index_listed(repo):
        return 'the index lists %s but the file is not in this tree' % target
    if os.path.isfile(os.path.join(repo, SKILL_DIR, target)):
        return ('the index has no row for %s, so no lane can find it - add the row, the receipt names a real skill'
                % target)
    return 'names no skill in this tree'


def attempts(repo):
    out = []
    for pattern in ATTEMPT_GLOBS:
        out.extend(glob.glob(os.path.join(repo, pattern)))
    return sorted(out)


def receipt(path):
    with open(path, encoding='utf-8', errors='ignore') as fh:
        m = RECEIPT.search(fh.read())
    return m.group(1) if m else None


def receipt_declared(path):
    """The two receipts that name no file: `skill: none` and `skill: withheld`, each with its reason.

    The keyword is matched through markdown emphasis and a trailing full stop, because the one real `withheld` receipt in
    the tree is written `skill: **withheld.** \`_shared/LANE-BRIEF.md\` rule 13 requires ...` and a gate that only accepts
    the tidy form refuses the lane that read the brief.

    `withheld` is the form rule 13 of the lane brief tells a lane to write when its scope forbids opening `playbooks/`,
    and until 2026-12-10 this check refused it as a path that was not under `playbooks/` - the gate contradicting the
    brief, which would have refused a lane that did exactly what it was told the moment the check became blocking.
    """
    with open(path, encoding='utf-8', errors='ignore') as fh:
        m = DECLARED.search(fh.read())
    return (m.group(1).lower(), m.group(2).strip()) if m else None


def date_of(path):
    m = DATE.search(os.path.basename(path))
    return m.group(1) if m else None


def stamp(text):
    """An ISO timestamp with an offset; a bare timestamp is read as UTC rather than refused."""
    m = ISO.match(text.strip())
    if not m:
        return None
    y, mo, d, h, mi, sec, tz = m.groups()
    offset = 0
    if tz and tz != 'Z':
        body = tz[1:].replace(':', '')
        offset = (1 if tz[0] == '+' else -1) * (int(body[:2]) * 60 + int(body[2:]))
    return datetime.datetime(int(y), int(mo), int(d), int(h), int(mi), int(sec),
                             tzinfo=datetime.timezone(datetime.timedelta(minutes=offset)))


def duration(text):
    """`6m32s`, `90s`, `1h02m03s` or `0` as seconds, or None when it does not parse."""
    t = text.strip()
    if t in ('0', '0s'):
        return 0
    m = DUR.match(t)
    if not m or not any(m.groups()):
        return None
    h, mi, sec = (int(g) if g else 0 for g in m.groups())
    return h * 3600 + mi * 60 + sec


def human(seconds):
    h, rem = divmod(int(seconds), 3600)
    mi, sec = divmod(rem, 60)
    return ('%dh%02dm%02ds' % (h, mi, sec)) if h else ('%dm%02ds' % (mi, sec) if mi else '%ds' % sec)


def false_ranges(text, start, end):
    """The false-path time as the sum of the ranges the lane wrote, and the reason when one does not hold."""
    t = text.strip()
    if t in ('0', '0s', 'none'):
        return 0, None
    total = 0
    for part in t.split(','):
        part = part.strip()
        if '..' not in part:
            return None, 'false: %r is neither a range nor 0' % part
        a, b = part.split('..', 1)
        sa, sb = stamp(a), stamp(b)
        if sa is None or sb is None:
            return None, 'false: a range does not parse as two ISO timestamps'
        if sa < start or sb > end:
            return None, 'false: a range falls outside the window'
        if sb <= sa:
            return None, 'false: a range ends before it starts'
        total += int(sb.timestamp() - sa.timestamp())
    return total, None


def timings_gap(path):
    """Why an attempt's timings do not follow from its own clock readings, or None when they do."""
    with open(path, encoding='utf-8', errors='ignore') as fh:
        text = fh.read()
    w, f, fl, t = WINDOW.search(text), FIRST.search(text), FALSE.search(text), TIMINGS.search(text)
    if not (w and f and fl):
        return 'no clock readings (window:, first:, false:) beside the receipt'
    start, end = stamp(w.group(1)), stamp(w.group(2))
    if start is None or end is None:
        return 'window: does not parse as two ISO timestamps'
    if end <= start:
        return 'window: ends before it starts'
    wall = int(end.timestamp() - start.timestamp())
    first_at = stamp(f.group(1))
    if first_at is None:
        return 'first: does not parse as an ISO timestamp'
    first = int(first_at.timestamp() - start.timestamp())
    if not 0 <= first <= wall:
        return 'first: falls outside the window'
    spent, err = false_ranges(fl.group(1), start, end)
    if err:
        return err
    if spent > wall:
        return 'false: %s of false paths is longer than the %s window' % (human(spent), human(wall))
    if not t:
        return 'no timings line'
    said = [duration(g) for g in t.groups()]
    if any(v is None for v in said):
        return 'timings: does not parse as wall=<d> first=<d> false=<d>'
    for label, said_v, real in (('wall', said[0], wall), ('first', said[1], first), ('false', said[2], spent)):
        if said_v != real:
            return 'timings: %s=%s but the clock readings give %s' % (label, t.group(('wall', 'first', 'false').index(label) + 1), human(real))
    return None


def proof_gap(repo, path):
    """Why a technique receipt does not prove use, or None when it does.

    Two fields and one filesystem check, because the failure this closes is the one the estate keeps paying for: a
    receipt that names a skill says a file was read. The falsifier is the observation that would have closed the move,
    and the artefact is the file the attempt left behind - a path that must exist, so a lane cannot write the name of
    the file it meant to produce.
    """
    with open(path, encoding='utf-8', errors='ignore') as fh:
        text = fh.read()
    f, a = FALSIFIER.search(text), ARTEFACT.search(text)
    if not f or len(f.group(1).strip()) < PROOF_MIN:
        return ('no falsifier: the receipt names a skill and not the observation that would have closed it - a skill '
                'that was read and a skill that was used read the same without one')
    if not a:
        return ('no artefact: the receipt names a skill and not the file the attempt produced, so nothing downstream '
                'can open what it claims to have done')
    if not os.path.exists(os.path.join(repo, a.group(1))):
        return 'artefact does not exist: %s is not in this tree' % a.group(1)
    return None


def report(repo, since):
    known = skills(repo)
    files = attempts(repo)
    cited = {s: 0 for s in known}
    rows = []
    no_class = []
    for path in files:
        name = receipt(path)
        if name is not None and name.lower() in ('none', 'withheld'):
            # A bare `skill: none` or `skill: withheld` matches the path form because it is one token. Each is a
            # declared receipt with no reason, and it has to be refused as that rather than as a path outside
            # playbooks/.
            name = None
        rel = os.path.relpath(path, repo)
        day = date_of(path)
        post = day is not None and day >= since
        if name:
            if name in cited:
                cited[name] += 1
                gap = timings_gap(path) if post else None
                # The proof rule, for the technique library only, from its own date. A playbook receipt keeps the old
                # rule: that library is another lane's and this check does not impose a new obligation on it.
                if gap is None and name.startswith(KNOWLEDGE_PREFIX) and day and day >= PROOF_SINCE:
                    gap = proof_gap(repo, path)
                rows.append((rel, day, name, 'ok' if gap is None else 'REFUSED: ' + gap))
            else:
                rows.append((rel, day, name, 'REFUSED: ' + why_not_a_skill(repo, name)))
        elif receipt_declared(path) is not None:
            kind, reason = receipt_declared(path)
            if len(reason) >= NONE_REASON_MIN:
                # A declared receipt is a receipt on either side of the rule date: the date decides what is refused,
                # not what is counted, and a path receipt before the rule is already counted this way.
                rows.append((rel, day, kind, 'ok'))
                no_class.append((rel, kind, reason))
            elif kind == 'withheld':
                rows.append((rel, day, kind,
                             'REFUSED: skill: withheld with no scope line - cite the rule that forbade the read'))
            else:
                rows.append((rel, day, kind,
                             'REFUSED: skill: none with no reason - name what the library does not cover'))
        else:
            rows.append((rel, day, None, 'REFUSED: no receipt' if post else 'debt: written before the rule'))
    return known, cited, rows, since, no_class


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--since', default=DEFAULT_SINCE)
    ap.add_argument('--prove', action='store_true')
    args = ap.parse_args()

    if args.prove:
        return prove()

    known, cited, rows, since, no_class = report(args.repo, args.since)
    if not known or not rows:
        print('skill-load: nothing to measure - skills %d, attempts %d' % (len(known), len(rows)))
        return 3

    refused = [r for r in rows if r[3].startswith('REFUSED')]
    debt = [r for r in rows if r[3].startswith('debt')]
    never = sorted(s for s in known if cited[s] == 0)

    print('skill-load: %d skills, %d attempts, %d receipts, %d refused, %d debt (rule from %s)'
          % (len(known), len(rows), len(rows) - len(refused) - len(debt), len(refused), len(debt), since))
    for skill in known:
        print('  %-32s %d attempt(s)' % (skill, cited[skill]))
    if never:
        print('never cited (%d): %s' % (len(never), ', '.join(never)))
    if no_class:
        print('declared, not cited (%d):' % len(no_class))
        for rel, kind, reason in no_class:
            print('  %s  %s: %s' % (rel, kind, reason))
    for rel, day, name, verdict in rows:
        if verdict.startswith('REFUSED'):
            print('  %s  %s  %s' % (verdict, rel, name or ''))
    for rel, day, name, verdict in debt:
        print('  debt  %s  (before %s)' % (rel, since))

    if args.check and refused:
        # Main ruled on 2026-12-16: a rule cannot be applied to records made before it existed, and the debt that is
        # already there is named and bounded rather than paid off by hand. `_shared/SKILL-RECEIPT-DEBT.md` carries the
        # rule's start date, the count of attempts it found without a receipt on the day it was written, and the date
        # the bound runs out. Under the bound the check prints the debt and exits 0; over it, or past the date, it
        # refuses, because a bound that cannot expire is an exemption wearing a number.
        bound_path = os.path.join(args.repo, '_shared', 'SKILL-RECEIPT-DEBT.md')
        bound, expires = None, None
        if os.path.isfile(bound_path):
            for line in open(bound_path, encoding='utf-8'):
                m = re.match(r'^-\s*count:\s*(\d+)', line.strip())
                if m:
                    bound = int(m.group(1))
                m = re.match(r'^-\s*bound-until:\s*(\d{4}-\d{2}-\d{2})', line.strip())
                if m:
                    expires = m.group(1)
        today = datetime.date.today().isoformat()
        if bound is not None and expires and len(refused) <= bound and today <= expires:
            print('skill-load: DEBT %d of a bound %d, refused attempts the rule found when it landed; bound until %s. '
                  'Not a pass: nothing was measured clean, and the number may not grow.' % (len(refused), bound, expires))
            return 0
        print('skill-load: the debt is over its bound (%d refused against %s, bound until %s), so this is a refusal'
              % (len(refused), bound, expires))
        return 1
    return 0


def prove():
    """Refusal cases on a temporary tree, then the control again, so a green has been seen to turn red."""
    seed = {
        'playbooks/INDEX.md': ('# index\n\n| # | Skill |\n| --- | --- |\n| 1 | [demo-skill.md](demo-skill.md) |\n\n'
                               'the ledger lives in [notes.md](notes.md).\n'),
        'playbooks/notes.md': '# a record, not a skill\n',
        'playbooks/unlisted.md': '---\nname: unlisted\n---\n\n# not in the index\n',
        'playbooks/PLAYBOOKS.md': '# field playbooks\n',
        'playbooks/demo-skill.md': '---\nname: demo-skill\n---\n\n# demo\n',
        'programmes/x/attempts/2026-12-12-with-receipt.md':
            'map_row: D5\nprimitive: 29\nskill: playbooks/demo-skill.md\n'
            'window: start=2026-12-12T00:00:00Z end=2026-12-12T00:06:32Z\n'
            'first: 2026-12-12T00:02:31Z\n'
            'false: 2026-12-12T00:00:00Z..2026-12-12T00:04:30Z\n'
            'timings: wall=6m32s first=2m31s false=4m30s\n\n# a\n',
        'programmes/x/attempts/2026-12-12-no-clocks.md':
            'map_row: D5\nprimitive: 29\nskill: playbooks/demo-skill.md\n'
            'timings: wall=6m32s first=2m31s false=4m30s\n\n# no readings\n',
        'programmes/x/attempts/2026-12-12-rounded.md':
            'map_row: D5\nprimitive: 29\nskill: playbooks/demo-skill.md\n'
            'window: start=2026-12-12T00:00:00Z end=2026-12-12T00:06:32Z\n'
            'first: 2026-12-12T00:02:31Z\n'
            'false: 2026-12-12T00:00:00Z..2026-12-12T00:04:30Z\n'
            'timings: wall=7m0s first=2m31s false=4m30s\n\n# rounded up in prose\n',
        'programmes/x/attempts/2026-12-12-overcounted.md':
            'map_row: D5\nprimitive: 29\nskill: playbooks/demo-skill.md\n'
            'window: start=2026-12-12T00:00:00Z end=2026-12-12T00:06:32Z\n'
            'first: 2026-12-12T00:02:31Z\n'
            'false: 2026-12-12T00:00:00Z..2026-12-12T00:04:30Z,2026-12-12T00:01:00Z..2026-12-12T00:04:00Z\n'
            'timings: wall=6m32s first=2m31s false=7m30s\n\n# overlapping ranges\n',
        'programmes/x/attempts/2026-12-12-inherited.md':
            'map_row: D5\nprimitive: 29\nskill: playbooks/demo-skill.md\n'
            'window: start=2026-12-12T00:00:00Z end=2026-12-12T00:06:32Z\n'
            'first: 2026-12-12T00:02:31Z\n'
            'false: 2026-12-11T23:00:00Z..2026-12-11T23:04:30Z\n'
            'timings: wall=6m32s first=2m31s false=4m30s\n\n# a false path outside the run\n',
        '_knowledge/skills/SK-001.md':
            '---\nid: SK-001\nname: demo-technique\nprimitive: "Request `/x`."\nclass: disclosure\n'
            'stages: [S3]\nsignal: "a host answers"\nfalse_positive: "a 404"\nsource: "demo"\n'
            'source_url: "https://example.test/x"\nread_on: 2026-12-15\ngrade: CLAIMED\nowner: demo\n---\n\n# SK-001\n',
        'programmes/x/attempts/2026-12-15-knowledge-receipt.md':
            'map_row: D5\nprimitive: 29\nskill: _knowledge/skills/SK-001.md\n'
            'falsifier: the registry still listed the endpoint after it was deleted\n'
            'artefact: programmes/x/attempts/2026-12-15-knowledge-receipt.md\n'
            'window: start=2026-12-15T00:00:00Z end=2026-12-15T00:06:32Z\n'
            'first: 2026-12-15T00:02:31Z\n'
            'false: 2026-12-15T00:00:00Z..2026-12-15T00:04:30Z\n'
            'timings: wall=6m32s first=2m31s false=4m30s\n\n# k\n',
        # The two seeded refusals the proof rule exists for: a receipt that names a skill and nothing else, and one that
        # names an artefact file nobody wrote. Both are otherwise compliant, so the refusal is the proof rule's.
        'programmes/x/attempts/2026-12-15-knowledge-skillonly.md':
            'map_row: D5\nprimitive: 29\nskill: _knowledge/skills/SK-001.md\n'
            'window: start=2026-12-15T00:00:00Z end=2026-12-15T00:06:32Z\n'
            'first: 2026-12-15T00:02:31Z\n'
            'false: 0\n'
            'timings: wall=6m32s first=2m31s false=0s\n\n# s\n',
        'programmes/x/attempts/2026-12-15-knowledge-ghost.md':
            'map_row: D5\nprimitive: 29\nskill: _knowledge/skills/SK-001.md\n'
            'falsifier: the registry still listed the endpoint after it was deleted\n'
            'artefact: programmes/x/evidence/does-not-exist.txt\n'
            'window: start=2026-12-15T00:00:00Z end=2026-12-15T00:06:32Z\n'
            'first: 2026-12-15T00:02:31Z\n'
            'false: 0\n'
            'timings: wall=6m32s first=2m31s false=0s\n\n# g\n',
        'programmes/x/attempts/2026-12-15-knowledge-missing.md':
            'map_row: D5\nprimitive: 29\nskill: _knowledge/skills/SK-099.md\n'
            'window: start=2026-12-15T00:00:00Z end=2026-12-15T00:06:32Z\n'
            'first: 2026-12-15T00:02:31Z\n'
            'false: 0\n'
            'timings: wall=6m32s first=2m31s false=0s\n\n# m\n',
        'programmes/x/attempts/2026-12-12-no-receipt.md': 'map_row: D5\nprimitive: 29\n\n# b\n',
        'programmes/x/attempts/2026-12-12-bad-skill.md': 'map_row: D5\nprimitive: 29\nskill: playbooks/not-a-skill.md\n\n# c\n',
        'programmes/x/attempts/2026-12-12-no-class.md':
            'map_row: D5\nprimitive: 29\nskill: none - no class here covers a signup that accepts any subdomain of an '
            'allowlisted domain\n\n# e\n',
        'programmes/x/attempts/2026-12-12-no-class-bare.md': 'map_row: D5\nprimitive: 29\nskill: none\n\n# f\n',
        'programmes/x/attempts/2026-12-12-withheld.md':
            'map_row: D5\nprimitive: 29\nskill: withheld - the scope forbids opening playbooks/, OUT-OF-SCOPE.md r4\n\n# h\n',
        'programmes/x/attempts/2026-12-12-withheld-bare.md': 'map_row: D5\nprimitive: 29\nskill: withheld\n\n# i\n',
        'programmes/x/attempts/2026-12-12-withheld-bold.md':
            'map_row: D5\nprimitive: 29\nskill: **withheld.** `_shared/LANE-BRIEF.md` rule 13 requires a receipt; '
            'playbooks/ was out of scope for this run\n\n# j\n',
        'programmes/x/attempts/2026-12-12-unlisted-receipt.md':
            'map_row: D5\nprimitive: 29\nskill: playbooks/unlisted.md\n\n# g\n',
        'programmes/x/attempts/2026-12-09-old.md': 'map_row: D5\nprimitive: 29\n\n# d\n',
    }
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in seed.items():
            path = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(text)

        def run():
            import subprocess
            here = os.path.abspath(__file__)
            p = subprocess.run([sys.executable, here, '--repo', tmp, '--check'],
                               capture_output=True, text=True)
            return p.returncode, p.stdout + p.stderr

        rc, out = run()
        cases.append(('a post-rule attempt with no receipt is refused', rc == 1 and 'no receipt' in out, out))
        cases.append(('a receipt naming a file that is not a skill is refused',
                      'names no skill in this tree' in out, out))
        cases.append(('an attempt before the rule is debt, not a refusal', 'debt' in out, out))
        # Two skills now: the one class file the index lists, and the one technique file in the second library. A file
        # the index only mentions in prose is in neither count.
        cases.append(('a file the index does not list is not a skill',
                      out.splitlines()[0].startswith('skill-load: 2 skills'), out))
        cases.append(('a receipt naming a real file the index does not list names the missing row',
                      'the index has no row for unlisted.md' in out, out))
        cases.append(('a bare skill: none is refused', 'skill: none with no reason' in out, out))
        cases.append(('a receipt that names no class, with a reason, is accepted',
                      'none: no class here covers a signup that accepts any subdomain' in out, out))
        cases.append(('skill: withheld with a scope line is accepted, because rule 13 tells a lane to write it',
                      'withheld: the scope forbids' in out, out))
        cases.append(('a bare skill: withheld is refused for the missing scope line',
                      'skill: withheld with no scope line' in out, out))
        cases.append(('the bold form the one real withheld receipt uses is accepted',
                      'withheld: _shared/LANE-BRIEF.md` rule 13 requires a receipt' in out, out))
        cases.append(('a document the index only mentions in prose is not a skill', 'notes.md' not in out, out))
        cases.append(('a technique receipt naming an id in the registry is counted, not refused',
                      'knowledge-receipt.md' not in out and 'skill-load: 2 skills' in out, out))
        cases.append(('a technique receipt with no falsifier and no artefact is refused, in those words',
                      'no falsifier' in out and 'knowledge-skillonly.md' in out, out))
        cases.append(('a technique receipt whose artefact path does not exist is refused, naming the path',
                      'artefact does not exist: programmes/x/evidence/does-not-exist.txt' in out, out))
        cases.append(('a technique receipt naming an id nobody holds is refused, with the ids that do exist',
                      'no skill file at _knowledge/skills/SK-099.md' in out and 'holds 1 ids: SK-001' in out, out))
        cases.append(('a receipt with no clock readings is refused',
                      'no clock readings' in out, out))
        cases.append(('a wall clock rounded up in prose is refused against the window',
                      'timings: wall=7m0s but the clock readings give 6m32s' in out, out))
        cases.append(('a false-path range outside the run is refused',
                      'falls outside the window' in out, out))
        cases.append(('a false-path time longer than the run is refused',
                      'is longer than the' in out, out))

        for gone in ('no-receipt', 'bad-skill', 'no-clocks', 'rounded', 'overcounted', 'inherited',
                     'no-class-bare', 'unlisted-receipt', 'withheld-bare'):
            os.remove(os.path.join(tmp, 'programmes/x/attempts/2026-12-12-%s.md' % gone))
        # The technique-receipt refusal is dated 2026-12-15, the day the second library was wired in, so it comes off by
        # its own name rather than through the 2026-12-12 template.
        os.remove(os.path.join(tmp, 'programmes/x/attempts/2026-12-15-knowledge-missing.md'))
        os.remove(os.path.join(tmp, 'programmes/x/attempts/2026-12-15-knowledge-skillonly.md'))
        os.remove(os.path.join(tmp, 'programmes/x/attempts/2026-12-15-knowledge-ghost.md'))
        rc, out = run()
        cases.append(('the control: a compliant attempt, one technique receipt, one no-class receipt and one debt remain',
                      rc == 0 and '_knowledge/skills/SK-001.md' in out, out))

        # Both roots come off, because "nothing to measure" has to mean both libraries: a check that still finds one
        # skill would report a pass on a tree whose class library is gone.
        shutil.rmtree(os.path.join(tmp, 'playbooks'))
        shutil.rmtree(os.path.join(tmp, '_knowledge', 'skills'))
        rc, out = run()
        cases.append(('no skills at all is "nothing to measure", not a pass', rc == 3, out))

    bad = [c for c in cases if not c[1]]
    for name, ok, out in cases:
        print('%s  %s' % ('pass' if ok else 'FAIL', name))
    if bad:
        print('\n%s' % bad[0][2])
        return 1
    print('\nskill-load --prove: %d/%d' % (len(cases) - len(bad), len(cases)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
