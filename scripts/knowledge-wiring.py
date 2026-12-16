#!/usr/bin/env python3
"""Refuse a knowledge tree that is not wired to the lanes that are supposed to read it.

knowledge-lint.py answers "is this row's evidence real". It cannot answer "would a lane ever find this row", and that is
the failure this estate keeps repeating: a pointer is added by one pass, dropped by the next, and nothing goes red.

Six assertions, all content-based. Nothing here can be satisfied by a comment, a stub or a number typed by hand:

  W1  every entry point a lane reads before work names classes/knowledge/INDEX.md, inside the section that lane reads
  W2  every _knowledge/targets/*/PIPELINE.md names, in its "next action" section, at least one existing class file
  W3  INDEX.md and the directory are a bijection: every class file is named, and nothing named is missing
  W4  every C id a class-knowledge file names is a row in classes/PRIMITIVES.md, or is declared with the word
      "requested" as a row that is asked for and not yet numbered
  W5  every count stated in _knowledge/README.md is a recount from the row cells
  W6  a name the tree refers to by bare basename is unique in the tree
  W7  a path a class file tells a lane to read exists: a `targets/<slug>/PIPELINE.md` that is named and is not there
  W8  a path a class file or a `C` row names as its evidence exists: a `programmes/<slug>/attempts/<file>.md` that is
      named and is not there

Usage:
    python3 scripts/knowledge-wiring.py --repo .            # report, exit 0
    python3 scripts/knowledge-wiring.py --repo . --gate     # exit 1 on any failure
    python3 scripts/knowledge-wiring.py --prove             # the gate's own refusal cases, in a temporary tree

HTML comments and fenced code blocks are stripped before any pointer is looked for, so a pointer in a comment or in an
example does not count. That is the whole point: the check has to fail for the same reason a lane would fail to find it.
"""
import argparse
import glob
import os
import re
import sys

# file, human name of the section, and how to find that section. 'whole' means the file's own read-order applies.
ENTRY_POINTS = [
    ('AGENTS.md', 'read-order list', 'whole'),
    ('_knowledge/METHOD.md', 'the S5 section', 'section:S5'),
    ('playbooks/recon.md', 'the opening block before the first heading', 'head'),
    ('_knowledge/CONTRACT.md', 'read-order list', 'whole'),
    ('_knowledge/LANES.md', 'the lane row', 'whole'),
]
POINTER = 'classes/knowledge/INDEX.md'
CLASS_DIR = os.path.join('_knowledge', 'classes', 'knowledge')
PRIMITIVES = os.path.join('_knowledge', 'classes', 'PRIMITIVES.md')
README = os.path.join('_knowledge', 'README.md')
SOURCES = os.path.join('_knowledge', 'sources', 'SOURCES.md')
STACK_GLOBS = ['_knowledge/*/PRIMITIVES.md', '_knowledge/clinical/*/PRIMITIVES.md']


def strip_noise(text):
    """Remove HTML comments and fenced code blocks: a pointer inside either is not a pointer."""
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'^```.*?^```', '', text, flags=re.S | re.M)
    return text


def section_span(text, spec):
    if spec == 'whole':
        return text
    if spec == 'head':
        m = re.search(r'^## ', text, flags=re.M)
        return text[:m.start()] if m else text
    if spec.startswith('section:'):
        name = spec.split(':', 1)[1]
        m = re.search(r'^#{2,3} .*' + re.escape(name) + r'.*$', text, flags=re.M)
        if not m:
            return ''
        nxt = re.search(r'^#{2,3} ', text[m.end():], flags=re.M)
        return text[m.end():m.end() + nxt.start()] if nxt else text[m.end():]
    return ''


def cells_of(line):
    return line.split('|')


def count_provenance(path):
    counts = {'F': 0, 'D': 0, 'P': 0}
    rows = 0
    with open(path, encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            if not re.match(r'^\|\s*(C?\d+)\s*\|', line):
                continue
            c = cells_of(line)
            if len(c) < 9:
                continue
            rows += 1
            prov = c[6].strip().strip('`* ')
            if prov in counts:
                counts[prov] += 1
    return rows, counts


def prove():
    """The wiring gate's own refusal cases, in a temporary tree, before it judges this one.

    A gate whose green has never been seen to turn red is a green that means nothing, and this one has run on every
    push since 2026-12-09 without a single seeded case: nothing ever watched it refuse. Six checks over five cases,
    each breaking one pointer a lane depends on, and a control at each end, because a refusal that also fires on an
    intact tree proves nothing:

      1. the control: an intact seeded tree passes;
      2. an entry point that stops naming the index is refused (W1);
      3. an index that does not name a class file sitting on disk is refused (W3);
      4. a class file naming a `C` id that is not a row is refused (W4) - the failure that would otherwise pass
         silently, because a citation to a row nobody wrote looks exactly like a citation to one that exists;
      5. a target pipeline whose next-action section names no existing class file is refused (W2);
      6. a README count that disagrees with the cells is refused (W5);
      7. a class file naming a `targets/<slug>/PIPELINE.md` that is not in the tree is refused (W7);
  W9  the lookup a lane reads before choosing a class is the one this tree generates: `_knowledge/classes/LOOKUP.md`
      must equal what `scripts/knowledge-lookup.py` writes from the tree, because a copy that has drifted
      names a skill or a target that is no longer there and reads as current.
      8. a row whose `Tested against` cell names an attempt file that is not in the tree is refused (W8) - the two
         pointers a retired target or a renamed attempt leaves behind, both of which every gate read green over
         until 2026-12-09;
      9. the control again, after every case is reverted, so a case that quietly left the tree broken is caught.

    Temp copies only: a self-test that can leave the real tree wrong if it is killed halfway is the failure it
    exists to catch.
    """
    import subprocess
    import tempfile

    pointer = 'classes/knowledge/INDEX.md'
    primitives = ('| ID | Primitive | Class | Precondition it needs | Shape, where the source gives one '
                  '| Provenance | Source | Tested against | Result |\n'
                  '| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n'
                  '| C1 | A seeded row a lane can cite | idor | a route that takes an id | `GET /x/{id}` | F | S1 | | |\n')
    readme = ('# The library, as the counts read it\n\n'
              'The class axis counts class **F 1, D 0, P 0** over one row, and the stack axis counts '
              'stack **F 0, D 0, P 0** over none.\n\n'
              '| Provenance | Rows |\n| --- | --- |\n| **F** | 1 |\n| **D** | 0 |\n| **P** | 0 |\n\n'
              'The full library has 1 rows.\n')
    demo = ('# A seeded class\n\n| ID | Primitive | Shape |\n| --- | --- | --- |\n'
            '| C1 | a seeded row | `GET /x/{id}` |\n')
    pipeline = '# Demo\n\n### 4. The next action\n\nRead `classes/knowledge/DEMO.md` before the request.\n'
    seed = {
        'AGENTS.md': '# Agents\n\nRead `%s` before the first request.\n' % pointer,
        '_knowledge/METHOD.md': '# Method\n\n## S5 - the library\n\nRead `%s` before a shape is written.\n' % pointer,
        'playbooks/recon.md': 'Read `%s` before the first request.\n\n## After the sweep\n' % pointer,
        '_knowledge/CONTRACT.md': '# Contract\n\nEvery lane reads `%s`.\n' % pointer,
        '_knowledge/LANES.md': '# Lanes\n\n| lane | reads |\n| --- | --- |\n| recon | `%s` |\n' % pointer,
        '_knowledge/targets/demo/PIPELINE.md': pipeline,
        '_knowledge/classes/knowledge/INDEX.md': ('# The class files\n\n| File | Class |\n| --- | --- |\n'
                                                  '| [DEMO.md](DEMO.md) | a seeded class |\n'),
        '_knowledge/classes/knowledge/DEMO.md': demo,
        '_knowledge/classes/PRIMITIVES.md': primitives,
        '_knowledge/README.md': readme,
    }

    def write(root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)

    here = os.path.abspath(__file__)
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in seed.items():
            write(tmp, rel, text)

        def run():
            p = subprocess.run([sys.executable, here, '--repo', tmp, '--gate'],
                               capture_output=True, text=True)
            return p.returncode, (p.stdout or '') + (p.stderr or '')

        lookup_script = os.path.join(os.path.dirname(here), 'knowledge-lookup.py')

        def write_lookup():
            subprocess.run([sys.executable, lookup_script, '--repo', tmp, '--write'],
                           capture_output=True, text=True)

        write_lookup()

        rc, out = run()
        cases.append(('the control: an intact seeded tree passes', rc == 0, out))

        write(tmp, 'AGENTS.md', '# Agents\n\nRead the method before the first request.\n')
        rc, out = run()
        cases.append(('an entry point that stops naming the index is refused (W1)',
                      rc == 1 and 'does not name ' + pointer in out, out))
        write(tmp, 'AGENTS.md', seed['AGENTS.md'])

        write(tmp, '_knowledge/classes/knowledge/EXTRA.md',
              '# A class the index does not name\n\n| ID | Shape |\n| --- | --- |\n| IDOR-9 | `GET /y` |\n')
        rc, out = run()
        cases.append(('an index that does not name a class file on disk is refused (W3)',
                      rc == 1 and 'does not name EXTRA.md' in out, out))
        os.remove(os.path.join(tmp, '_knowledge', 'classes', 'knowledge', 'EXTRA.md'))

        write(tmp, '_knowledge/classes/knowledge/INDEX.md',
              seed['_knowledge/classes/knowledge/INDEX.md']
              + '\nA missing primitive row is recorded in `../PRIMITIVE-GAPS.md`.\n')
        rc, out = run()
        cases.append(('an index naming a hyphenated page by relative path is not refused (W3)',
                      rc == 0, out))
        write(tmp, '_knowledge/classes/knowledge/INDEX.md', seed['_knowledge/classes/knowledge/INDEX.md'])

        write(tmp, '_knowledge/classes/knowledge/DEMO.md',
              demo + '\nA second row would cite C99, and C99 is not a row.\n')
        rc, out = run()
        cases.append(('a class file naming a C id that is not a row is refused (W4)',
                      rc == 1 and 'names C99, which is not a row' in out, out))
        write(tmp, '_knowledge/classes/knowledge/DEMO.md', demo)

        write(tmp, '_knowledge/targets/demo/PIPELINE.md',
              '# Demo\n\n### 4. The next action\n\nRead `classes/knowledge/GONE.md` before the request.\n')
        rc, out = run()
        cases.append(('a pipeline whose next action names no existing class file is refused (W2)',
                      rc == 1 and 'section 4 names no class file that exists' in out, out))
        write(tmp, '_knowledge/targets/demo/PIPELINE.md', pipeline)

        write(tmp, '_knowledge/README.md', readme.replace('class **F 1, D 0, P 0**', 'class **F 2, D 0, P 0**'))
        rc, out = run()
        cases.append(('a README count that disagrees with the cells is refused (W5)',
                      rc == 1 and 'says class F/D/P' in out, out))
        write(tmp, '_knowledge/README.md', readme)

        write(tmp, '_knowledge/classes/knowledge/DEMO.md',
              demo + '\nThe next action lives in `_knowledge/targets/gone/PIPELINE.md`.\n')
        rc, out = run()
        cases.append(('a class file naming a pipeline that is not in the tree is refused (W7)',
                      rc == 1 and 'names _knowledge/targets/gone/PIPELINE.md' in out, out))
        write(tmp, '_knowledge/classes/knowledge/DEMO.md', demo)

        write(tmp, '_knowledge/classes/PRIMITIVES.md',
              primitives.replace('| F | S1 | | |',
                                 '| F | S1 | programmes/demo/attempts/2026-12-09-renamed.md, 2026-12-09 | |'))
        rc, out = run()
        cases.append(('a row whose evidence names an attempt that is not in the tree is refused (W8)',
                      rc == 1 and 'names programmes/demo/attempts/2026-12-09-renamed.md' in out, out))
        write(tmp, '_knowledge/classes/PRIMITIVES.md', primitives)

        # W6 - a hyphenated page ending in a watched name is a relative path, not a bare basename. Two MEASURE.md
        # files make a bare reference ambiguous, so the lookbehind is the only thing between a pass and a refusal.
        write(tmp, '_knowledge/MEASURE.md', '# A second page carrying a watched name\n')
        write(tmp, '_knowledge/classes/knowledge/MEASURE.md', '# The measure page\n')
        write(tmp, '_knowledge/METHOD.md',
              seed['_knowledge/METHOD.md'] + '\nA retired page lives at `../OLD-MEASURE.md`.\n')
        rc, out = run()
        cases.append(('a hyphenated page ending in a watched name is not read as a bare basename (W6)',
                      rc == 0, out))
        write(tmp, '_knowledge/METHOD.md', seed['_knowledge/METHOD.md'])
        os.remove(os.path.join(tmp, '_knowledge', 'MEASURE.md'))
        os.remove(os.path.join(tmp, '_knowledge', 'classes', 'knowledge', 'MEASURE.md'))

        write(tmp, '_knowledge/classes/LOOKUP.md',
              '# The lookup\n\n<!-- knowledge-lookup:begin - generated; do not edit -->\n'
              '| Class | Skill to read | Targets that have the surface | Attempts that tested it, and what they found |\n'
              '| --- | --- | --- | --- |\n'
              '| a class the tree no longer holds | gone.md | nowhere | nothing |\n'
              '<!-- knowledge-lookup:end -->\n')
        rc, out = run()
        cases.append(('a lookup that no longer matches the tree is refused (W9)', rc == 1 and 'W9' in out, out))

        os.remove(os.path.join(tmp, '_knowledge/classes', 'LOOKUP.md'))
        rc, out = run()
        cases.append(('a tree with no lookup is refused (W9)', rc == 1 and 'W9' in out, out))
        write_lookup()

        rc, out = run()
        cases.append(('the control again, after every case was reverted', rc == 0, out))

    bad = [name for name, ok, _out in cases if not ok]
    if bad:
        print('knowledge-wiring/1  FAIL  %d of %d check(s) did not hold: %s' % (len(bad), len(cases), '; '.join(bad)))
        for name, ok, out in cases:
            if not ok:
                print('    %s\n      %s' % (name, out.strip().replace('\n', '\n      ')))
        return 1
    print('knowledge-wiring/1  PROVEN  %d check(s) over %d seeded case(s) and two controls: an entry point with no '
          'index pointer, an index that drops a class file, a class file naming a C id that is not a row, a pipeline '
          'naming a class file that is not there, a README count the cells do not support, a class file naming a '
          'pipeline that is not in the tree, and a row whose evidence names an attempt that is not in the tree are '
          'each refused; a lookup that no longer matches the tree, and a tree with no lookup, are both refused; an '
          'index naming a hyphenated page by relative path, and a hyphenated page ending in a watched name, are both '
          'not refused; and the intact tree passes before and after' % (len(cases), len(cases) - 2))
    return 0


def lookup_block(root):
    """The block scripts/knowledge-lookup.py writes for <root>, or None when the generator is not beside the gate.

    Loaded from the gate's own directory, not from the tree: the gate checks the tree's data against the generator it
    ships, so a tree that has lost the script is still checked rather than silently skipped.
    """
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'knowledge-lookup.py')
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location('knowledge_lookup', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build(root)


def main():
    ap = argparse.ArgumentParser(prog='knowledge-wiring')
    ap.add_argument('--repo', default='.')
    ap.add_argument('--gate', action='store_true', help='exit 1 on any failure')
    ap.add_argument('--prove', action='store_true',
                    help="run this gate's own seeded refusal cases in a temporary tree and exit; nothing in this "
                         "tree is read or written")
    args = ap.parse_args()
    if args.prove:
        return prove()
    root = os.path.abspath(args.repo)
    fails = []

    # W1 - the entry points a lane reads before work.
    for rel, label, spec in ENTRY_POINTS:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            fails.append(('W1', rel, 'file is missing, so the pointer cannot be checked'))
            continue
        body = strip_noise(open(path, encoding='utf-8', errors='ignore').read())
        span = section_span(body, spec)
        if POINTER not in span:
            where = 'anywhere in the file' if spec == 'whole' else label
            fails.append(('W1', rel, f'does not name {POINTER} in {where}'))

    # W2 - each target pipeline cites a class file where a lane needs it.
    pipelines = sorted(glob.glob(os.path.join(root, '_knowledge', 'targets', '*', 'PIPELINE.md')))
    if not pipelines:
        fails.append(('W2', '_knowledge/targets', 'no PIPELINE.md found, so the target wiring cannot be checked'))
    for path in pipelines:
        rel = os.path.relpath(path, root)
        body = strip_noise(open(path, encoding='utf-8', errors='ignore').read())
        span = section_span(body, 'section:4')
        if not span:
            fails.append(('W2', rel, 'has no section 4, which is where a lane reads the next action'))
            continue
        cited = [m for m in re.findall(r'(?:[\w./-]*/)?classes/knowledge/([A-Za-z0-9-]+\.md)', span)]
        cited = [c for c in cited if os.path.isfile(os.path.join(root, CLASS_DIR, c))]
        if not cited:
            fails.append(('W2', rel, 'section 4 names no class file that exists'))

    tree_names = {}
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, '_knowledge')):
        dirnames[:] = [d for d in dirnames if d != '.git']
        for f in filenames:
            tree_names.setdefault(f, []).append(os.path.relpath(os.path.join(dirpath, f), root))

    # W3 - index and directory are a bijection.
    index_path = os.path.join(root, CLASS_DIR, 'INDEX.md')
    # INDEX.md is the page and MEASURE.md is the scoreboard: both live in this directory and neither is a class, so
    # neither is counted as one. Counting MEASURE.md made the gate print one more class file than the directory holds
    # (12 against 11 until 2026-12-09, 13 against 12 after the unauthenticated-reads file landed), and a number that
    # disagrees with `ls` reads as a defect in the tree rather than in the count.
    on_disk = sorted(f for f in os.listdir(os.path.join(root, CLASS_DIR))
                     if f.endswith('.md') and f not in ('INDEX.md', 'MEASURE.md'))
    if not os.path.isfile(index_path):
        fails.append(('W3', os.path.relpath(index_path, root), 'the index page is missing'))
        index_body = ''
    else:
        index_body = strip_noise(open(index_path, encoding='utf-8', errors='ignore').read())
    named = set(re.findall(r'(?<![/\w-])([A-Za-z0-9-]+\.md)', index_body))
    for f in on_disk:
        if f not in named:
            fails.append(('W3', 'classes/knowledge/INDEX.md', f'does not name {f}'))
    for f in sorted(named):
        if f in ('INDEX.md',) or os.path.isfile(os.path.join(root, CLASS_DIR, f)):
            continue
        # The index also points at pages outside its own directory, such as the targets' PIPELINE.md. Missing means
        # missing from the tree, not missing from this folder.
        if f not in tree_names:
            fails.append(('W3', 'classes/knowledge/INDEX.md', f'names {f}, which exists nowhere in the tree'))

    # W4 - every C id a class-knowledge file names is a row, or is declared as a request.
    rows = set()
    with open(os.path.join(root, PRIMITIVES), encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            m = re.match(r'^\|\s*(C\d+)\s*\|', line)
            if m:
                rows.add(m.group(1))
    declared_pending = []
    for f in on_disk:
        rel = os.path.join('classes/knowledge', f)
        with open(os.path.join(root, CLASS_DIR, f), encoding='utf-8', errors='ignore') as fh:
            for line in fh:
                for cid in set(re.findall(r'\bC\d{1,3}\b', line)):
                    if cid in rows:
                        continue
                    # A row that is asked for and not yet numbered is declared with the word "requested". This
                    # escape used to accept the phrase "not a row" too, and that is the defect the seeded case
                    # catches: a citation to a row nobody wrote reads exactly like a citation to a row that says
                    # it is not a row, so the loose phrase made the worst case the quietest one.
                    if re.search(r'\brequested\b', line, re.I):
                        declared_pending.append((rel, cid))
                        continue
                    fails.append(('W4', rel, f'names {cid}, which is not a row in PRIMITIVES.md'))

    # W5 - every count in README is a recount from the cells.
    if os.path.isfile(os.path.join(root, README)):
        readme = open(os.path.join(root, README), encoding='utf-8', errors='ignore').read()
        class_rows, class_counts = count_provenance(os.path.join(root, PRIMITIVES))
        stack_rows = 0
        stack_counts = {'F': 0, 'D': 0, 'P': 0}
        for pattern in STACK_GLOBS:
            for path in sorted(glob.glob(os.path.join(root, pattern))):
                if '/classes/' in path.replace(os.sep, '/'):
                    continue
                r, c = count_provenance(path)
                stack_rows += r
                for k in stack_counts:
                    stack_counts[k] += c[k]
        m = re.search(r'class\s*\*\*F\s*(\d+),\s*D\s*(\d+),\s*P\s*(\d+)\*\*', readme)
        if not m:
            fails.append(('W5', '_knowledge/README.md', 'no "class **F n, D n, P n**" sentence to recount'))
        elif tuple(int(x) for x in m.groups()) != (class_counts['F'], class_counts['D'], class_counts['P']):
            fails.append(('W5', '_knowledge/README.md',
                          f'says class F/D/P {m.groups()}; the cells say '
                          f'({class_counts["F"]}, {class_counts["D"]}, {class_counts["P"]})'))
        m = re.search(r'stack\s*\*\*F\s*(\d+),\s*D\s*(\d+),\s*P\s*(\d+)\*\*', readme)
        if not m:
            fails.append(('W5', '_knowledge/README.md', 'no "stack **F n, D n, P n**" sentence to recount'))
        elif tuple(int(x) for x in m.groups()) != (stack_counts['F'], stack_counts['D'], stack_counts['P']):
            fails.append(('W5', '_knowledge/README.md',
                          f'says stack F/D/P {m.groups()}; the cells say '
                          f'({stack_counts["F"]}, {stack_counts["D"]}, {stack_counts["P"]})'))
        m = re.search(r'has\s*(\d+)\s*rows', readme)
        if not m:
            fails.append(('W5', '_knowledge/README.md', 'no "has N rows" sentence to recount'))
        elif int(m.group(1)) != class_rows + stack_rows:
            fails.append(('W5', '_knowledge/README.md',
                          f'says {m.group(1)} rows; the cells say {class_rows + stack_rows}'))
        # The table above the "By axis" line states the whole library in three rows, one per provenance value.
        # On 2026-12-09 it was stale by two rows while the sentence under it was being recounted: the same
        # library written by hand in two places, drifting in the second. Both are recounted now.
        for value in ('F', 'D', 'P'):
            m = re.search(r'^\|\s*\*\*%s\*\*\s*\|\s*(\d+)\s*\|' % value, readme, re.M)
            if not m:
                fails.append(('W5', '_knowledge/README.md',
                              f'no "| **{value}** | n |" row to recount'))
                continue
            total = class_counts[value] + stack_counts[value]
            if int(m.group(1)) != total:
                fails.append(('W5', '_knowledge/README.md',
                              f'says {value} rows {m.group(1)}; the cells say {total} '
                              f'(class {class_counts[value]} + stack {stack_counts[value]})'))

    # W6 - a name referred to by bare basename must be unique in the tree.
    # Only names a lane is told to edit by name. PRIMITIVES.md is bare in eighteen places and always resolved by the
    # section it sits in, so flagging those would be noise, and noise is how a gate stops being read.
    NAME_WATCH = {'MEASURE.md', 'INDEX.md'}
    tracked = ['_knowledge/README.md', 'AGENTS.md', '_knowledge/METHOD.md', '_knowledge/CONTRACT.md',
               '_knowledge/LANES.md', 'ESTATE-REGISTER.md'] + [os.path.relpath(p, root) for p in pipelines]
    names = tree_names
    for rel in tracked:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        for line in open(path, encoding='utf-8', errors='ignore'):
            for name in re.findall(r'(?<![/\w-])([A-Za-z0-9_.-]+\.md)', line):
                if name in NAME_WATCH and len(names.get(name, [])) > 1:
                    fails.append(('W6', rel, f'names {name} bare, and {len(names[name])} files share that name'))

    # W7 - a path a class file tells a lane to read must exist. W2 checks the other direction, a pipeline naming a
    # class file; nothing checked a class file naming a pipeline, so a target that is retired or renamed leaves a
    # class file pointing at a PIPELINE.md that is not there and every gate stays green. Seeded 2026-12-09.
    PIPELINE_CITE = re.compile(r'((?:_knowledge/)?targets/[A-Za-z0-9._-]+/PIPELINE\.md)')
    # W8 - the same for the evidence a row or a class file claims. A `Tested against` cell that names an attempt file
    # which has been renamed reads afterwards as a measurement nobody can open, and nothing read those cells at all.
    ATTEMPT_CITE = re.compile(r'(programmes/[A-Za-z0-9._-]+/attempts/[A-Za-z0-9._-]+\.md)')
    evidence_files = [os.path.join(CLASS_DIR, f) for f in on_disk] + [PRIMITIVES]
    for rel in evidence_files:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        body = open(path, encoding='utf-8', errors='ignore').read()
        for cited in sorted(set(PIPELINE_CITE.findall(body))):
            want = cited if cited.startswith('_knowledge/') else os.path.join('_knowledge', cited)
            if not os.path.isfile(os.path.join(root, want)):
                fails.append(('W7', rel, f'names {cited}, which is not in the tree'))
        for cited in sorted(set(ATTEMPT_CITE.findall(body))):
            if not os.path.isfile(os.path.join(root, cited)):
                fails.append(('W8', rel, f'names {cited}, which is not in the tree'))

    # W9 - the lookup a lane reads under time pressure is generated from this tree. A copy that has drifted says a
    # skill, a target or an attempt that is no longer there, and a lane trusts it precisely because it looks current.
    lookup_rel = os.path.join('_knowledge', 'classes', 'LOOKUP.md')
    lookup_path = os.path.join(root, lookup_rel)
    if not os.path.isfile(lookup_path):
        fails.append(('W9', lookup_rel, 'is missing: the lookup a lane reads before choosing a class is not in the tree'))
    else:
        block = lookup_block(root)
        if block is None:
            fails.append(('W9', 'scripts/knowledge-lookup.py',
                          'is not beside this gate, so the lookup cannot be checked'))
        else:
            text = open(lookup_path, encoding='utf-8', errors='ignore').read()
            begin, end = '<!-- knowledge-lookup:begin', '<!-- knowledge-lookup:end -->'
            got = (text[text.index(begin):text.index(end) + len(end)].rstrip()
                   if begin in text and end in text and text.index(begin) < text.index(end) else None)
            if got != block.rstrip():
                fails.append(('W9', lookup_rel,
                              'is stale: `scripts/knowledge-lookup.py --write` regenerates it from this tree'))

    by_rule = {}
    for rule, rel, why in fails:
        by_rule.setdefault(rule, []).append((rel, why))
    print(f'knowledge-wiring/1  entry points:{len(ENTRY_POINTS)}  pipelines:{len(pipelines)}  '
          f'class files:{len(on_disk)}  failures:{len(fails)}')
    if declared_pending:
        print('declared-pending ids (a row that is asked for and not yet numbered), not failures: '
              + ', '.join(f'{r} {c}' for r, c in sorted(set(declared_pending))))
    for rule in sorted(by_rule):
        print(f'{rule}: {len(by_rule[rule])}')
        for rel, why in by_rule[rule]:
            print(f'    {rel}: {why}')
    if args.gate and fails:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
