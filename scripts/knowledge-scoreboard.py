#!/usr/bin/env python3
"""Print every figure the MEASURE.md scoreboard states, from the tree it is run on.

    python3 scripts/knowledge-scoreboard.py --repo .

Per class file, in the scoreboard's column order:

  citations       the distinct citations in the file's `Tested against` cells, in either table: one per
                  `(YYYY-MM-DD-*.md)` attempt capture, and one per `<programme> [host], YYYY-MM-DD` citation in a
                  cell that holds no capture. A citation's identity is the label and the date as written, so two
                  hosts of one programme on one day are two citations, and the same label written twice is one.
  days            the distinct (programme, date) pairs those citations name: the runs behind them. One run cited
                  by three rows counts three citations and one day, which is why the page states both.
  section-1       filled cells in the section-1 table (header starts with `ID`), over that table's row count.
  reach-table     filled cells in any other table with a `Tested against` column, over that table's row count.
  anchors         the `[A: ...]` anchors in the file.

Then the totals the scoreboard's total line states, and the class-axis count the scoreboard says it does not row. A cell
counts as filled when it is not blank and not `-`. Nothing here reads anything but the tree.
"""
import argparse
from datetime import date
import os
import re
import sys

FILE_REF = re.compile(r'\((\d{4}-\d{2}-\d{2}-[A-Za-z0-9_.-]+\.md)\)')
# One citation in a cell that holds no capture: the label is everything before the first comma and a date, so
# `ovhcloud api.ovh.com, 2026-12-09` is a label and not a programme followed by a host.
RUN = re.compile(r'^\s*(.*?),\s*(\d{4}-\d{2}-\d{2})\b')
ANCHOR = re.compile(r'\[A: ')

# The scoreboard is a measurement a person runs, so nothing made it happen: on 2026-12-09 it held 22
# citations across 5 of 11 classes and no gate or workflow reached it, counted as this file counted before it
# separated a citation from the run behind it, which is why the number on the page is not 22 today. A number
# nobody is obliged to
# produce is a number that goes stale in place, so `--check` refuses a scoreboard that is absent, that
# carries no date, that is older than this bar, or that states a count the cells no longer support.
# Seven days is a decision, not a measurement: the scoreboard reads attempt files the lanes write, and a
# week is the shortest window in which a lane's work is expected to show up in one. It lives here so it is
# one place and not a memory.
MEASURE_BAR_DAYS = 7
SCOREBOARD_HEADING = re.compile(r'^##\s+The scoreboard,\s+(\d{4}-\d{2}-\d{2})\s*$', re.M)
SCOREBOARD_ROW = re.compile(r'^\|\s*[^|]+\|\s*`([A-Za-z0-9_./-]+\.md)`\s*\|\s*(\d+)')
# The class axis is rowed beside the class files since 2026-12-09. It was stated in a sentence
# instead - "six more are cited on the class axis in PRIMITIVES.md, which this table does not row" -
# and a count in a sentence is a number no check can hold: the total read 22, which was the class
# files, while the library held 28. The key is path-qualified because a bare `PRIMITIVES.md` is the
# name of eleven stack files and one class file.
AXIS_KEY = 'classes/PRIMITIVES.md'
# The axis row states both numbers, and this reads the second one back so a page cannot keep a day count the cells
# no longer support. The phrase is optional: a tree whose row predates it is not a disagreement, it is a row that
# has not been regenerated yet, and the generator is what puts the phrase there.
AXIS_DAYS = re.compile(r'over\s+(\d+)\s+distinct\s+programme-days?')
# The total line is the one number in this file that a person adds up by hand, and on 2026-12-10 it said 32
# measurements, 9 of 56 section-1 cells and 79 anchors while the cells held 33, 10 and 105 - with `--check` green,
# because the check compared the per-file rows and never the total. A total nobody checks is the number a reader
# quotes. So it is read back here against the same recount that prints the rows above it.
TOTAL_LINE = re.compile(r'\*\*Total:\s*(\d+)\s+measurements?,\s*(\d+)\s+of\s*(\d+)\s+section-1 cells? and\s*'
                        r'(\d+)\s+of\s*(\d+)\s+reach-table cells? filled, and\s*(\d+)\s+anchors?\s+across\s+the\s+'
                        r'(\w+)\s+files?\.\*\*')
NUMBER_WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine',
                10: 'ten', 11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen', 15: 'fifteen',
                16: 'sixteen', 17: 'seventeen', 18: 'eighteen', 19: 'nineteen', 20: 'twenty'}


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def tables(path):
    out, header, rows = [], None, []
    for no, line in enumerate(open(path, encoding='utf-8').read().splitlines(), 1):
        if line.startswith('|'):
            c = cells(line)
            if header is None:
                header, rows = c, []
                out.append((no, c, rows))
                continue
            if all(set(x) <= set('-: ') for x in c):
                continue
            rows.append((no, c))
        else:
            header, rows = None, []
    return out


def filled(cell):
    return (cell or '').strip() not in ('', '-', '\u2014')


def programme(label):
    """The programme a citation names: the first word of its label.

    The estate writes a citation as `programme host, YYYY-MM-DD` (`ovhcloud api.ovh.com`), so the first word is
    the programme. Reading the last word before the comma instead - which this did until 2026-12-09 - reads the
    host's suffix, so `ovhcloud api.ovh.com` and `ovhcloud *.soyoustart.com` on one day both became `com` and
    collapsed into a single measurement. A label that begins with a host carries no programme, so it keeps the
    host's own first label rather than borrowing a suffix that belongs to every programme.
    """
    words = label.split()
    return words[0].split('.')[0] if words else ''


def citations(cell):
    """The distinct citations in a `Tested against` cell, as (identity, programme, date) triples.

    Identity is the label and the date as written, not the programme, so two hosts of one programme on one day
    stay two citations. The same label written twice in one cell is one citation: that is a duplication in the
    cell, not a second run, and counting it would make the page a function of how many times a generator
    appended to the same row. A capture filename is its own identity, and its programme is the filename with the
    date and the extension taken off.
    """
    out = set()
    refs = FILE_REF.findall(cell)
    if refs:
        for name in refs:
            out.add((name, name[11:-3], name[:10]))
        return out
    for seg in cell.split(';'):
        m = RUN.match(seg)
        if m:
            label, day = m.group(1).strip(), m.group(2)
            out.add(((label, day), programme(label), day))
    return out


def measurements(cell):
    return len(citations(cell))


def programme_days(cell):
    return len({(p, d) for (_identity, p, d) in citations(cell)})


def one_file(path):
    s1f = s1t = rf = rt = 0
    has_reach = False
    m = 0
    days = set()
    for (no, h, rows) in tables(path):
        if 'Tested against' not in h:
            continue
        idx = h.index('Tested against')
        fl = sum(1 for _, c in rows if idx < len(c) and filled(c[idx]))
        for _, c in rows:
            if idx < len(c):
                cites = citations(c[idx])
                m += len(cites)
                days.update((p, d) for (_identity, p, d) in cites)
        if h[0].strip().upper() == 'ID':
            s1f += fl
            s1t += len(rows)
        else:
            has_reach = True
            rf += fl
            rt += len(rows)
    text = open(path, encoding='utf-8').read()
    return m, len(days), s1f, s1t, rf, rt, has_reach, len(ANCHOR.findall(text))


def live_counts(repo):
    """The per-file recount `main` prints, as a dict, for `--check` to hold the scoreboard against.

    The same files `main` rows: a file with no section-1 table and no reach table is not rowed by the
    scoreboard, so it is not compared either - a row the scoreboard never claimed is not a disagreement.
    """
    base = os.path.join(repo, '_knowledge', 'classes', 'knowledge')
    out = {}
    for f in sorted(os.listdir(base)):
        if not f.endswith('.md') or f == 'MEASURE.md':
            continue
        m, d, s1f, s1t, rf, rt, has_reach, anch = one_file(os.path.join(base, f))
        if s1t == 0 and not has_reach:
            continue
        out[f] = (m, d)
    axis = os.path.join(repo, '_knowledge', 'classes', 'PRIMITIVES.md')
    if os.path.isfile(axis):
        m, d = one_file(axis)[0:2]
        out[AXIS_KEY] = (m, d)
    return out


def live_full(repo):
    """Every number a row states, per file, from the same recount `main` prints.

    `live_counts` carries the measurements and the days because those are the two the check held for a year. A row
    states four more numbers beside them, and until 2026-12-15 none of the four was compared with anything: nine rows
    had drifted - four section-1 fractions, three anchor counts, two rows carrying no anchors cell at all and one class
    file with no row - and the check read green over every one of them. A column nobody checks is a column that drifts,
    so the check reads all six now.
    """
    base = os.path.join(repo, '_knowledge', 'classes', 'knowledge')
    out = {}
    for f in sorted(os.listdir(base)):
        if not f.endswith('.md') or f == 'MEASURE.md':
            continue
        r = one_file(os.path.join(base, f))
        if r[3] == 0 and not r[6]:
            continue
        out[f] = r
    axis = os.path.join(repo, '_knowledge', 'classes', 'PRIMITIVES.md')
    if os.path.isfile(axis):
        out[AXIS_KEY] = one_file(axis)
    return out


def live_totals(repo):
    """The figures the total line states, recounted from the cells it is a total of.

    The class axis is not in it: the file rows it separately, and a total that silently folded it in would read
    as a bigger library than the one the class files hold.
    """
    base = os.path.join(repo, '_knowledge', 'classes', 'knowledge')
    m = s1f = s1t = rf = rt = anch = files = 0
    for f in sorted(os.listdir(base)):
        if not f.endswith('.md') or f == 'MEASURE.md':
            continue
        fm, _d, f1f, f1t, frf, frt, has_reach, fa = one_file(os.path.join(base, f))
        if f1t == 0 and not has_reach:
            continue
        files += 1
        m += fm
        s1f += f1f
        s1t += f1t
        rf += frf
        rt += frt
        anch += fa
    return m, s1f, s1t, rf, rt, anch, files


def check(repo):
    """Refuse a scoreboard that is absent, undated, past its bar, or that disagrees with the cells."""
    base = os.path.join(repo, '_knowledge', 'classes', 'knowledge')
    if not os.path.isdir(base):
        print('knowledge-measure/1  NOT MEASURABLE  not a tree with _knowledge/classes/knowledge: %s' % repo)
        return 2
    state = os.path.join(base, 'MEASURE.md')
    if not os.path.isfile(state):
        print('knowledge-measure/1  RED  no MEASURE.md, so the measurement is absent rather than zero')
        return 1
    text = open(state, encoding='utf-8').read()
    heading = SCOREBOARD_HEADING.search(text)
    if not heading:
        print('knowledge-measure/1  RED  MEASURE.md carries no "## The scoreboard, YYYY-MM-DD" section, so '
              'nothing dates the measurement and nothing says when it was last read')
        return 1
    try:
        read_on = date.fromisoformat(heading.group(1))
    except ValueError:
        print('knowledge-measure/1  RED  the scoreboard is dated %r, which is not a date' % heading.group(1))
        return 1
    age = (date.today() - read_on).days
    if age > MEASURE_BAR_DAYS:
        print('knowledge-measure/1  RED  the scoreboard was read on %s, %d day(s) ago, over its own %d-day '
              'bar: the number is in the tree and nobody was obliged to refresh it'
              % (read_on.isoformat(), age, MEASURE_BAR_DAYS))
        return 1
    live = live_counts(repo)
    stated, bad, axis_line = {}, [], ''
    for line in text.splitlines():
        row = SCOREBOARD_ROW.match(line)
        if row:
            stated[row.group(1)] = int(row.group(2))
            if row.group(1) == AXIS_KEY:
                axis_line = line
    if not stated:
        print('knowledge-measure/1  RED  the scoreboard rows no class file, so no stated count can be checked')
        return 1
    for name in sorted(live):
        count = live[name][0]
        if name not in stated:
            bad.append('%s: %d citation(s) in the cells, no row in the scoreboard' % (name, count))
        elif stated[name] != count:
            bad.append('%s: the scoreboard says %d, the cells say %d' % (name, stated[name], count))
    for name in sorted(set(stated) - set(live)):
        bad.append('%s: rowed in the scoreboard and not a class file the scoreboard counts' % name)
    # The four columns beside the measurements, read by the table's own header so a table that carries no
    # `Unmeasured` column - the shape the gate's own seeded stage writes - is compared on the same terms as this one.
    full = live_full(repo)
    for (_no, head, rows) in tables(state):
        if 'Measurements' not in [h.strip() for h in head]:
            continue

        def col(label):
            for k, h in enumerate(head):
                if h.strip().lower().startswith(label):
                    return k
            return None

        i_file, i_s1, i_reach, i_anch = col('file'), col('section-1'), col('reach'), col('anchor')
        if None in (i_file, i_s1, i_reach, i_anch):
            bad.append('the scoreboard table does not carry the four columns this check reads '
                       '(file, section-1, reach-table, anchors), so three of them are stated and unchecked')
            continue
        for (_rno, c) in rows:
            if max(i_file, i_s1, i_reach, i_anch) >= len(c):
                bad.append('a scoreboard row carries %d cell(s) and the table has %d columns, so it is short'
                           % (len(c), len(head)))
                continue
            name = c[i_file].strip().strip('`')
            got = full.get(name)
            if got is None:
                continue
            _m, _d, s1f, s1t, rf, rt, has_reach, anchors = got
            if name != AXIS_KEY:
                if c[i_s1] != '%d of %d' % (s1f, s1t):
                    bad.append('%s: the row says section-1 %s, the cells hold %d of %d'
                               % (name, c[i_s1], s1f, s1t))
                want_reach = ('%d of %d' % (rf, rt)) if has_reach else 'none'
                if c[i_reach] != want_reach:
                    bad.append('%s: the row says reach-table %s, the cells hold %s' % (name, c[i_reach], want_reach))
            if c[i_anch] != str(anchors):
                bad.append('%s: the row says %s anchor(s), the file holds %d' % (name, c[i_anch], anchors))
    total = TOTAL_LINE.search(text)
    total_bad = False
    if not total:
        bad.append('the total line is absent or no longer in the shape this check reads, so the one number a reader '
                   'quotes is unchecked')
        total_bad = True
    else:
        stated_total = tuple(int(g) for g in total.groups()[:6])
        live_total = live_totals(repo)
        for label, said, held in zip(('measurements', 'section-1 cells filled', 'section-1 cells',
                                      'reach-table cells filled', 'reach-table cells', 'anchors'),
                                     stated_total, live_total[:6]):
            if said != held:
                bad.append('the total line says %d %s, the cells hold %d' % (said, label, held))
                total_bad = True
        if NUMBER_WORDS.get(live_total[6], str(live_total[6])) != total.group(7):
            bad.append('the total line says the figures are across %s files, and %d class file(s) carry cells'
                       % (total.group(7), live_total[6]))
            total_bad = True
    if bad:
        print('knowledge-measure/1  RED  %d disagreement(s) between the scoreboard and the cells:' % len(bad))
        for b in bad:
            print('    ' + b)
        # The axis row is generated and the class-file rows are stated by the lane that changed the cells. Naming
        # the two repairs here is the difference between a lane running the generator and a lane editing a number
        # until this gate goes quiet, which is the one thing a measurement must never be made to do.
        if any(b.startswith(AXIS_KEY + ':') for b in bad):
            print('    the class-axis row is generated from the cells: run `python3 scripts/knowledge-measure-gen.py '
                  '--repo . --write`, which recomputes it, and this check then judges the result independently')
        if any(b.split(':')[0].endswith('.md') for b in bad):
            print('    a class file row is stated, not generated: the lane that changed that file\'s cells edits its row '
                  'in MEASURE.md, and does not hand-edit the axis row to agree with it')
        if any(b.split(':')[0].endswith('.md') and ('section-1' in b or 'reach-table' in b or 'anchor' in b)
               for b in bad):
            print('    the columns beside the measurements are recounts too: a lane that fills a cell, or adds a row, '
                  'updates its own row here in the same edit; the row is stated and not generated')
        if total_bad:
            print('    the total line is the sum of the rows above it, recounted by this check: the lane that changed a '
                  'cell updates the total in the same edit')
        return 1
    axis = live.pop(AXIS_KEY, None)
    print('knowledge-measure/1  CLEAN  %d class file(s), %d citation(s)%s, read %s (%d day(s) old, bar %d)'
          % (len(live), sum(count for count, _days in live.values()),
             '' if axis is None else ' plus %d citations on the class axis over %d distinct programme-day(s)'
             % (axis[0], axis[1]),
             read_on.isoformat(), age, MEASURE_BAR_DAYS))
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--check', action='store_true',
                    help='recount the cells and refuse a scoreboard that is absent, undated, past its bar, or '
                         'that states a count the cells no longer support')
    a = ap.parse_args(argv)
    if a.check:
        return check(a.repo)
    base = os.path.join(a.repo, '_knowledge', 'classes', 'knowledge')
    if not os.path.isdir(base):
        print('not a tree with _knowledge/classes/knowledge: %s' % a.repo, file=sys.stderr)
        return 2
    names = sorted(f for f in os.listdir(base) if f.endswith('.md') and f != 'MEASURE.md')
    print('knowledge-scoreboard/1  repo: %s' % os.path.abspath(a.repo))
    print('%-34s %10s %7s  %14s  %14s  %7s'
          % ('file', 'citations', 'days', 'section-1', 'reach-table', 'anchors'))
    tm = ts1f = ts1t = trf = trt = ta = 0
    for f in names:
        m, d, s1f, s1t, rf, rt, has, anch = one_file(os.path.join(base, f))
        if s1t == 0 and not has:
            continue
        tm += m
        ts1f += s1f
        ts1t += s1t
        trf += rf
        trt += rt
        ta += anch
        print('%-34s %10d %7d  %14s  %14s  %7d' % (
            f, m, d, '%d of %d' % (s1f, s1t), ('%d of %d' % (rf, rt)) if has else 'none', anch))
    print('%-34s %10d %7s  %14s  %14s  %7d' % (
        'TOTAL', tm, '-', '%d of %d' % (ts1f, ts1t), '%d of %d' % (trf, trt), ta))
    axis = os.path.join(a.repo, '_knowledge', 'classes', 'PRIMITIVES.md')
    am = ad = 0
    if os.path.isfile(axis):
        am, ad = one_file(axis)[0:2]
        print('%-34s %10d %7d  %14s  %14s  %7d' % (
            AXIS_KEY, am, ad, 'not rowed', 'not rowed', one_file(axis)[7]))
    print('library total: %d citations - %d on the class files rowed above, %d on the class axis, which stand on '
          '%d distinct programme-days on the axis' % (tm + am, tm, am, ad))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
