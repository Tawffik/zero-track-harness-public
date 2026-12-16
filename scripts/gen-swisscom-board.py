#!/usr/bin/env python3
"""gen-swisscom-board - the only writer of programmes/swisscom/BOARD.md.

The board is read by every lane on the plan and written by every lane that works a row. Two writers produced a file with
holes in it on 2026-12-10: a wholesale rewrite dropped AZ-07 and AZ-15, and the only reason anyone noticed is that one
lane missed its own two lines. A board with a hole looks complete, which is worse than a stale board - a stale one gets
corrected.

**Who runs it, and when.** `scripts/target-methodology.py --write` invokes this script at the end of every
regeneration of `programmes/swisscom/`, so the board is rebuilt from the matrix on every plan change and cannot be stale
relative to it. A lane that moves `board-state.json` on its own runs
`python3 scripts/gen-swisscom-board.py --repo . --write` by hand; `--check` refuses a board that does not match.
The reason this is recorded rather than assumed: until 2026-12-10 nothing invoked the generator and it emitted no
`<!-- generated -->` markers, so the check that guards the board could not pass on the generator's own output and
nobody noticed, because nothing ran it often enough to see.

So this generator is the only writer. It emits one line per row in `CLASS-MATRIX.md`, in the matrix's order, so a row
cannot go missing from the board while it exists in the matrix. A lane that edits BOARD.md by hand is refused by
`--check`: the file it would have to match is the one this script prints.

**The status column has one writer: the matrix.** Until 2026-12-10 17:00 this script merged a `state` string from
`board-state.json` over the matrix's own status, and the dedupe lane found six rows printed in a state their cell did not
say - `SW-M-AZ-01` reopened as `unverified` at 16:25 and still printed `closed-negative (GATE: passes)` on the board,
`SW-M-AZ-06` and `SW-M-CA-01` printed `blocked` and `closed-negative` against a cell reading `unmeasured`, and
`SW-M-BL-05`, `SW-M-BL-06` the same. Every one of those was a status written twice, and the board preferred the copy the
matrix had already corrected. So the state column is now the matrix cell's own status word, verbatim, and
`board-state.json` carries the lane's next action and at most a `note` that follows the word. A `state` left in
`board-state.json` is **refused** when it disagrees with the cell, rather than silently preferred: a silent preference is
how a row stays closed on the board and open in the matrix for a day.

    python3 scripts/gen-swisscom-board.py --repo . --write
    python3 scripts/gen-swisscom-board.py --repo . --check
    python3 scripts/gen-swisscom-board.py --prove
"""
import argparse
import json
import os
import re
import sys
import tempfile

SLUG = 'swisscom'

# The matrix's status vocabulary, in the order CLASS-MATRIX.md defines it. The board prints these words and no others:
# this list exists so `--prove` can assert the generator did not invent a word, not so the board can translate one.
STATUS_WORDS = ['unmeasured', 'unverified', 'negative', 'hit', 'unmeasurable-by-design', 'blocked', 'out-of-scope']


def read(repo, rel):
    p = os.path.join(repo, rel)
    if not os.path.exists(p):
        return None
    return open(p, encoding='utf-8').read()


def matrix_rows(text):
    rows, order = {}, []
    for line in text.splitlines():
        if not line.startswith('| SW-M-'):
            continue
        c = [x.strip() for x in line.split('|')]
        rid = c[1]
        rows[rid] = dict(cls=c[2], variant=c[3], lane=c[9], status=c[10].strip('`'), prereq=c[8])
        order.append(rid)
    return rows, order


def plan_steps(text):
    if '## 3. The ordered steps' not in text:
        return []
    sec = text[text.index('## 3. The ordered steps'):]
    nxt = re.search(r'^## 3b\.', sec, re.M)
    if nxt:
        sec = sec[:nxt.start()]
    out = []
    for b in re.split(r'\n(?=- \[[ x]\] \*\*Step )', sec)[1:]:
        m = re.match(r'- \[([ x])\] \*\*Step (\d+) - ([^*]+)', b)
        if not m:
            continue
        lane = re.search(r'`lane:`\s*([a-z0-9-]+)', b)
        r = re.search(r'`rows:`\s*([^|\n]+)', b)
        g = re.search(r'`gate:`\s*([^|\n]+)', b)
        out.append(dict(n=int(m.group(2)), title=m.group(3).strip().rstrip('.'),
                        lane=lane.group(1) if lane else '-',
                        rows=[x.strip() for x in r.group(1).split(',') if x.strip().startswith('SW-M-')] if r else [],
                        gate=g.group(1).strip() if g else ''))
    return out


WITHDRAWN = [
    ('SW-M-AZ-07', 'GraphQL alias batching. No GraphQL endpoint exists in any of the 341 application files, so there was '
                    'nothing to measure: the row was withdrawn on 2026-12-11 rather than left unmeasured, because an '
                    'unmeasured row for a route that does not exist reads as work still to do.'),
]


def cell(text, limit=None):
    """A note or an action is prose a lane wrote; a pipe in it would break the table it is printed in."""
    t = (text or '').replace('|', '/').replace('\n', ' ').strip()
    return t[:limit] if limit else t


def build(repo):
    mat = read(repo, 'programmes/%s/CLASS-MATRIX.md' % SLUG)
    plan = read(repo, 'programmes/%s/PLAN.md' % SLUG)
    state = json.loads(read(repo, 'programmes/%s/board-state.json' % SLUG) or '{}')
    if mat is None:
        return None, 'no CLASS-MATRIX.md under programmes/%s/' % SLUG
    rows, order = matrix_rows(mat)
    steps = plan_steps(plan or '')
    step_of = {}
    for s in steps:
        for rid in s['rows']:
            step_of.setdefault(rid, s)
    counts = {}
    for v in rows.values():
        counts[v['status']] = counts.get(v['status'], 0) + 1

    # The matrix is the only writer of a row's status. A `state` in board-state.json that disagrees is refused, not
    # preferred: two writers for one fact is what put six rows on the board in a state their cell did not say.
    for rid in order:
        o = state.get(rid) or {}
        given = (o.get('state') or '').split(' (')[0].split(' - ')[0].strip()
        if not given:
            continue
        cell_word = rows[rid]['status'].split(' - ')[0].strip()
        if given != cell_word:
            return None, (
                'programmes/%s/board-state.json gives %s the state %r, and programmes/%s/CLASS-MATRIX.md says %r for that '
                'row. The matrix is the only writer of a row\'s status: correct the cell if the measurement moved it, or '
                'drop the `state` and put the nuance in `note`, which the board prints after the matrix\'s own word. The '
                'board does not prefer one of the two, because that is how a row stays closed on the board and open in '
                'the matrix for a day.' % (SLUG, rid, o['state'], SLUG, rows[rid]['status']))

    def state_of(rid):
        o = state.get(rid) or {}
        st = rows[rid]['status']
        note = cell(o.get('note')).lstrip('-').strip()
        if note:
            st = '%s - %s' % (st, note)
        lane = o.get('lane') or rows[rid]['lane']
        nxt = cell(o.get('next'))
        if not nxt:
            if st.split(' - ')[0] in ('negative', 'out-of-scope'):
                nxt = 'nothing - closed, do not re-run'
            elif st.split(' - ')[0] in ('blocked', 'unmeasurable-by-design'):
                nxt = 'blocked - ' + (cell(rows[rid]['prereq'], 90) or 'see the matrix')
            else:
                s = step_of.get(rid)
                nxt = ('run: ' + cell(s['title'], 90)) if s else 'no plan step names this row'
        return st, nxt, lane

    out = []
    out.append('# The Swisscom board')
    out.append('')
    out.append('**Generated file. Do not edit it by hand.** `scripts/gen-swisscom-board.py` is its only writer and')
    out.append('`--check` refuses a board that does not match what the generator prints. A lane records its next action in')
    out.append('`programmes/%s/board-state.json`, keyed by row id.' % SLUG)
    out.append('A hand-edited board lost four rows on 2026-12-10 and a board with a hole looks complete.')
    out.append('')
    out.append('**The state column is the matrix\'s, verbatim.** It is read off `CLASS-MATRIX.md` and nothing else writes')
    out.append('it; `board-state.json` can add a note after the word but cannot set the word. On 2026-12-10 six rows were')
    out.append('printed here in a state their own cell did not say, because a `state` in `board-state.json` was merged over')
    out.append('the matrix and the board preferred the stale copy. The generator now refuses that disagreement instead of')
    out.append('resolving it.')
    out.append('')
    out.append('**The rule that closes this class of failure: a `--check` failure on a generated file is never')
    out.append('resolved by editing the file.** Either the generator is wrong and is fixed, or the file carries')
    out.append('something the generator does not emit and that block is deleted deliberately, in a commit that')
    out.append('says so. Three times on 2026-12-10 a generated file and its generator were out of step, and every')
    out.append('time the shape was the same: a lane read the file, the file was not what produces it, and')
    out.append('nothing refused until something regenerated.')
    out.append('')
    out.append('**This is the live layer.** `_shared/DOC-AUTHORITY.md` is the static layer: authority files, superseded')
    out.append('versions and the branch each lives on, corrected only by evidence. This file is allowed to be wrong and to')
    out.append('be corrected by the lane that owns the line.')
    out.append('')
    out.append('**How a lane writes to this repo.** The vault entry `GitHub token Tawffik - all repos` is readable as a')
    out.append('sandbox file (`tools vault write-file`), and git over https authenticates with it; the repo config carries a')
    out.append('credential helper that reads that path, so the token is in no file anyone wrote. The clone is partial: a')
    out.append('rebase that fails on a missing credential leaves the worktree missing tracked files while HEAD still holds')
    out.append('them, and `git restore --source=HEAD --worktree --staged .` recovers it. `/downloads/nightly.bundle` is a')
    out.append('snapshot with one ref and no `main` - a copy of the bus, not the bus.')
    out.append('')
    out.append('**Two rules, both his, read before a lane touches a row:**')
    out.append('')
    out.append('1. **A row is done at evidenced impact, or closed negative with its control.** Never at measurement. A step')
    out.append('   that produced a `GATE:` verdict produced a verdict, not a finding.')
    out.append('2. **A lane takes a row at its recorded stage rather than restarting it.** Read the state here and start where')
    out.append('   the last lane stopped.')
    out.append('')
    out.append('**The states are the matrix\'s seven words**, defined once in `programmes/%s/CLASS-MATRIX.md` under "How to' % SLUG)
    out.append('read a row": %s. A row line cites the attempt file it rests on; a line without a citation is a lane\'s' %
               ', '.join('`%s`' % s for s in STATUS_WORDS))
    out.append('word, not a state.')
    out.append('')
    out.append('<!-- generated from programmes/%s/CLASS-MATRIX.md and programmes/%s/board-state.json by scripts/gen-swisscom-board.py - do not edit this block by hand; run the generator -->' % (SLUG, SLUG))
    out.append('')
    out.append('| what | count |')
    out.append('| --- | --- |')
    out.append('| matrix rows | %d |' % len(rows))
    out.append('| steps in `PLAN.md` | %d |' % len(steps))
    out.append('| steps whose row carries a passing `GATE:` line | %d |' % sum(1 for s in steps if s['gate'].startswith('passes')))
    out.append('| steps that name no matrix row | %d |' % sum(1 for s in steps if not s['rows']))
    for k in sorted(counts):
        out.append('| rows `%s` | %d |' % (k, counts[k]))
    out.append('')
    unm = [r for r in order if rows[r]['status'].split(' - ')[0] in ('unmeasured', 'unverified')]
    out.append('**The open arms, read off the matrix.** The rows whose own status is `unmeasured` or `unverified` are the ones')
    out.append('that can run without a verdict first: %s.' % ', '.join('`%s`' % r for r in unm))
    # The rows in `unverified` are derived here, not typed: this paragraph used to carry a hand-written sentence about
    # SW-M-AZ-01 being reopened at 16:25, and by 18:15 that row was legitimately closed, so the generator was telling
    # the next reader that the correct state was the defect. A generator that carries a claim about one row's state
    # goes stale the next time the row moves; the state column carries it instead.
    unv = [r for r in order if rows[r]['status'].split(' - ')[0] == 'unverified']
    tail = (' - the rows in that state today are %s' % ', '.join('`%s`' % r for r in unv)) if unv else ' - none today'
    out.append('`unverified` counts here because a row whose verdict was reopened has no verdict either' + tail + '. A list')
    out.append('of open arms that disagrees with this table is stale - the four-id list in circulation on 2026-12-10 named')
    out.append('four rows that each read `negative`.')
    out.append('')
    nonrun = [r for r in order if rows[r]['status'].split(' - ')[0] in
              ('out-of-scope', 'unmeasurable-by-design', 'blocked')]
    out.append('**The %d rows that cannot run**, with the reason the matrix gives, so the board is never asked "what about' % len(nonrun))
    out.append('the others". `out-of-scope` and `unmeasurable-by-design` cannot run at all; `blocked` cannot run tonight,')
    out.append('because a named prerequisite is behind a wall:')
    out.append('')
    out.append('| row | lane | state | prerequisite the matrix gives |')
    out.append('| --- | --- | --- | --- |')
    for r in nonrun:
        out.append('| `%s` | %s | %s | %s |' % (r, rows[r]['lane'], rows[r]['status'], cell(rows[r]['prereq'], 120)))
    out.append('')
    out.append('## Rows')
    out.append('')
    out.append('One line per matrix row: row id, lane, state, one next action.')
    out.append('')
    out.append('| row | lane | state | gate | next action |')
    out.append('| --- | --- | --- | --- | --- |')
    for r in order:
        st, nxt, lane = state_of(r)
        s = step_of.get(r)
        gate = 'GATE: passes' if (s and s['gate'].startswith('passes')) else ('no GATE line' if s else 'no plan step')
        out.append('| `%s` | %s | %s | %s | %s |' % (r, lane, st, gate, nxt))
    out.append('')
    out.append('**Withdrawn rows, and why.** A row whose subject does not exist is withdrawn rather than left unmeasured: an')
    out.append('unmeasured row for a route that does not exist reads as work still to do.')
    out.append('')
    out.append('| withdrawn row | reason |')
    out.append('| --- | --- |')
    for wr, why in WITHDRAWN:
        out.append('| `%s` | %s |' % (wr, why))
    extra = state.get('_non_row_lines') or []
    if extra:
        out.append('')
        out.append('## Lines that are not matrix rows')
        out.append('')
        out.append('A lane can hold a state the matrix has no row for: a row that should exist, or a row whose recorded')
        out.append('reason is wrong. These are here because they are decisions the next lane needs.')
        out.append('')
        out.append('| what | lane | state | next action |')
        out.append('| --- | --- | --- | --- |')
        for e in extra:
            out.append('| %s | %s | %s | %s |' % (e.get('what', ''), e.get('lane', ''), e.get('state', ''), e.get('next', '')))
    out.append('')
    out.append('<!-- /generated -->')
    return '\n'.join(out), None


def prove():
    """Seed the two shapes this generator now refuses and the one it must still accept."""
    ok = True
    tmp = tempfile.mkdtemp(prefix='gen-swisscom-board-prove-')
    d = os.path.join(tmp, 'programmes', SLUG)
    os.makedirs(d)
    with open(os.path.join(d, 'CLASS-MATRIX.md'), 'w', encoding='utf-8') as fh:
        fh.write('| row | class | variant | from | request | answer | expected | prerequisite | lane | status | cites |\n')
        fh.write('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n')
        fh.write('| SW-M-AZ-01 | c | v | m | r | a | e | none | object-access | unverified | x |\n')
        fh.write('| SW-M-AZ-06 | c | v | m | r | a | e | two tenants | object-access | unmeasured | x |\n')
    state = os.path.join(d, 'board-state.json')

    # 1. a state that disagrees with the cell is refused, and the refusal names the row and both files
    with open(state, 'w', encoding='utf-8') as fh:
        json.dump({'SW-M-AZ-01': {'lane': 'object-access', 'state': 'closed-negative (GATE: passes)',
                                  'next': 'nothing'}}, fh)
    doc, err = build(tmp)
    if doc is not None or not err or 'SW-M-AZ-01' not in err or 'unverified' not in err:
        ok = False
        print('PROVE FAILED: a state that disagrees with the matrix cell was not refused (err=%r)' % (err,))
    else:
        print('prove board (disagreeing state): refused -', err.split('.')[0])

    # 2. the same row with the nuance in `note` builds, and the state column carries the matrix's word
    with open(state, 'w', encoding='utf-8') as fh:
        json.dump({'SW-M-AZ-01': {'lane': 'object-access', 'note': 'reopened 16:25, 404 was a route miss',
                                  'next': 're-read with a live id and an invented-path control'}}, fh)
    doc, err = build(tmp)
    line = [l for l in (doc or '').splitlines() if l.startswith('| `SW-M-AZ-01`')]
    if err or not line or not line[0].startswith('| `SW-M-AZ-01` | object-access | unverified - reopened 16:25'):
        ok = False
        print('PROVE FAILED: a note did not follow the matrix word (line=%r err=%r)' % (line, err))
    else:
        print('prove board (note): the state column is the matrix word, then the note')

    # 3. a state that agrees with the cell is not a second writer: it is accepted, and it still prints the cell's word
    with open(state, 'w', encoding='utf-8') as fh:
        json.dump({'SW-M-AZ-06': {'lane': 'object-access', 'state': 'unmeasured', 'next': 'nothing tonight'}}, fh)
    doc, err = build(tmp)
    if err or '| `SW-M-AZ-06` | object-access | unmeasured |' not in (doc or ''):
        ok = False
        print('PROVE FAILED: an agreeing state was refused, or the board did not print the cell word (err=%r)' % (err,))
    else:
        print('prove board (agreeing state): accepted, and the board still prints the cell\'s word')

    # 4. every status word the board prints is a word the matrix defines
    bad = sorted({w for w in re.findall(r'\| `SW-M-[A-Z]+-\d+` \| [a-z-]+ \| ([a-z-]+)', doc or '') if w not in STATUS_WORDS})
    if bad:
        ok = False
        print('PROVE FAILED: the board printed a status word the matrix does not define: %s' % ', '.join(bad))
    else:
        print('prove board (vocabulary): every status word printed is one of the matrix\'s seven')
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--prove', action='store_true')
    a = ap.parse_args()
    if a.prove:
        return 0 if prove() else 1
    doc, err = build(a.repo)
    if err:
        print('gen-swisscom-board: %s' % err)
        return 1
    path = os.path.join(a.repo, 'programmes/%s/BOARD.md' % SLUG)
    if a.write:
        open(path, 'w', encoding='utf-8').write(doc)
        n = doc.count('\n| `SW-M-')
        print('gen-swisscom-board: wrote %s, %d row line(s)' % (path, n))
        return 0
    cur = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    if cur != doc:
        import difflib
        diff = list(difflib.unified_diff(cur.splitlines(), doc.splitlines(), 'BOARD.md', 'generated', lineterm='', n=0))
        print('gen-swisscom-board: BOARD.md does not match the generator - it was edited by hand, and a hand edit is how')
        print('four rows went missing on 2026-12-10. Put the state in board-state.json and run --write.')
        for d in diff[:12]:
            print('  %s' % d)
        return 1
    print('gen-swisscom-board: BOARD.md matches the generator')
    return 0


if __name__ == '__main__':
    sys.exit(main())
