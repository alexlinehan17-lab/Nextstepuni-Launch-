#!/usr/bin/env python3
# Copyright 2026 Nextstepuni. Licensed under the Apache License, Version 2.0.
"""Lift the printed question into the Leaving Cert Maths cards whose stem still carries the app's
sentence about "the original" diagram or table (Maths wording, batch 1, 23 Dec 2026).

The rule, from 23 December 2026: we cannot write questions in our own words. A card whose question
is retold carries the printed words of the paper instead, lifted by program and never typed.

The measure (maths_wording_measure_20261223.py) found 143 cards whose stem tells the student about
"the original" diagram or table: 137 in the 2013 sittings and six later ones (2014 Foundation
Paper 2 (Project Maths edition) Q8A, 2025 Higher Paper 1 (deferred sitting) Q3(a), 2026 Ordinary
Paper 1 Q7(a)). This script gives each of them the stem lift_maths_stems_20261129.py (#445) gives
the 2010-2012 cards, by the same rule and with the same code: the question's printed opening; for
a part under a letter, the letter's printed lead-in up to its first ask; then the part's own printed
setup. A piece the card's own question text already carries is left out. Nothing is typed.

Two things are added to that lifter, both for papers it was never run on:
  - The 2013 Higher Paper 1 (Project Maths edition) text layer prints some letters twice at the same
    point ("tthe", "Question 99"). A character repeated at the same point is dropped.
  - A deferred sitting's paper is read from deferredexams/, and its cards' ids carry "-deferred".

A second, independent reading of every page these questions are printed on (made from the page
images before any lifted stem was printed) gives each card's stem a second time; every difference
is explained or the script stops. Readings: reviews/maths-wording-20261223-readings.json.

Usage, from the repository root:
  python3 scripts/markbank/authoring/lift_maths_wording_20261223.py           # print each lifted stem
  python3 scripts/markbank/authoring/lift_maths_wording_20261223.py --write   # change the cards
  python3 scripts/markbank/authoring/lift_maths_wording_20261223.py --check   # the cards carry the lift
"""
import ast
import collections
import glob
import json
import os
import re
import subprocess
import sys

import fitz

AUTH = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AUTH)
import lift_maths_stems_20261129 as L  # noqa: E402
import mathtext  # noqa: E402

ROOT = L.ROOT
RECORD = os.path.join(AUTH, 'reviews', 'maths-wording-20261223.json')
READINGS = os.path.join(AUTH, 'reviews', 'maths-wording-20261223-readings.json')
GENERATORS = os.path.join(AUTH, 'maths')
LEDGERS = sorted(glob.glob(os.path.join(L.REVIEWS, '2013-*.json'))) + [
    os.path.join(L.REVIEWS, n) for n in
    ('2014-foundation-p2-project.json', '2025-higher-p1-deferred.json', '2026-ordinary-p1.json')]
ORIGINAL = re.compile(r'(?i)\boriginal\b')
STAMP = '23 Dec 2026'

# --- What the November lifter is given here -------------------------------------------------------
_raw_chars, _open_paper = L.raw_chars, L.open_paper
DROPPED = collections.Counter()


def raw_chars(pg):
    """The lifter's characters, less a character printed a second time at the same point (within
    half a point: the copies sit up to 0.06 pt apart; a real double letter sits a letter's width on)."""
    out, kept = [], collections.defaultdict(list)
    for ch in _raw_chars(pg):
        if out and ch['c'] == out[-1]['c'] and ch['x1'] - ch['x0'] < 0.01:
            # Cambria Math prints a letter, then a copy of it with no width (2025 deferred paper)
            DROPPED[os.path.basename(pg.parent.name)] += 1
            continue
        near = kept[ch['c']]
        if any(abs(ch['ox'] - x) < 0.5 and abs(ch['oy'] - y) < 0.5 for x, y in near):
            DROPPED[os.path.basename(pg.parent.name)] += 1
            continue
        near.append((ch['ox'], ch['oy']))
        out.append(ch)
    return out


def open_paper(fileid, year):
    fid = fileid.removesuffix('.pdf')
    if fid.endswith('-deferred'):
        path = os.path.join(L.CORPUS, 'deferredexams', str(year), fid.removesuffix('-deferred') + '.pdf')
        return fitz.open(path), path
    return _open_paper(fileid, year)


def qkey(r):
    m = re.match(r'(maths-\d{4}-(?:hl|ol|fl)(?:-deferred)?-p\d(?:-project)?)-q(\d+[ab]?)', r['id'])
    return (m.group(1), m.group(2))


L.raw_chars, L.open_paper, L.qkey = raw_chars, open_paper, qkey
# Printed matter that is not running text: table headings find_tables does not see as a grid.
for _fid in ('LC003ALP200EV', 'LC003ALP230EV'):      # 2013 HL P2 Q7: the survey table's headings
    L.EXCLUDE[(_fid, 2013)] = [r'^Would fly again with$', r'^Spend on in-flight facilities$']
for _fid in ('LC003BLP200EV', 'LC003BLP230EV'):      # 2013 FL P2 Q9: the spending table's heading row
    L.EXCLUDE[(_fid, 2013)] = [r'^Monday Tuesday Wednesday Thursday Friday Saturday Sunday$']
# Cambria Math (2025 deferred paper) carries its letters as mathematical italics and its digits and
# points as themselves; the bank writes plain letters.
L.GLYPH['CambriaMath'] = {chr(c): mathtext._plain(chr(c)) for c in range(0x1D400, 0x1D800)
                          if len(mathtext._plain(chr(c))) == 1 and mathtext._plain(chr(c)).isascii()}
L.GLYPH['CambriaMath'].update({c: c for c in '0123456789.,'})


def load_cards():
    out = []
    for path in LEDGERS:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        for c in d['cards']:
            out.append(dict(id=c['id'], ledger=os.path.relpath(path, ROOT), year=d['year'], level=d['level'],
                            paper=d['paperFileid'], sourcePages=c['sourcePages'],
                            printedParts=c.get('printedParts'), stem=c.get('stem'), qt=c.get('questionText')))
    return out


PINNED, BEFORE = {}, {}
if os.path.exists(RECORD):
    with open(RECORD, encoding='utf-8') as _f:
        for _e in json.load(_f)['cards']:
            PINNED[_e['id']], BEFORE[_e['id']] = _e['stemAfter'], _e['stemBefore']

R = load_cards()
BY_ID = {r['id']: r for r in R}


def is_target(r):
    return bool(ORIGINAL.search(r['stem'] or '')) or r['id'] in PINNED


with open(os.path.join(ROOT, 'scripts/markbank/authored/maths.json'), encoding='utf-8') as _f:
    _PICTURED = {c['id'] for c in json.load(_f) if c.get('questionFigureKey')}
# A card with no picture of its printed question: its retold sentence is the only place the student
# sees the table or diagram, so the card keeps it until it has a picture (left for a later batch).
NO_PICTURE = [r for r in R if is_target(r) and r['id'] not in _PICTURED]
TARGETS = [r for r in R if is_target(r) and r['id'] in _PICTURED]
QUESTIONS = sorted({qkey(r) for r in TARGETS})

# A question the Project Maths edition prints word for word as the other edition does is read once;
# the script checks that the two papers' text for the question is the same before using the reading.
SAME_AS = {
    'maths-2013-hl-p1-project-q9': 'maths-2013-hl-p1-q6',
    'maths-2013-hl-p2-project-q6a': 'maths-2013-hl-p2-q6a',
    'maths-2013-hl-p2-project-q6b': 'maths-2013-hl-p2-q6b',
    'maths-2013-hl-p2-project-q7': 'maths-2013-hl-p2-q7',
    'maths-2013-hl-p2-project-q8': 'maths-2013-hl-p2-q8',
    'maths-2013-hl-p2-project-q9': 'maths-2013-hl-p2-q9',
    'maths-2013-fl-p1-project-q2': 'maths-2013-fl-p1-q2',
    'maths-2013-fl-p1-project-q3': 'maths-2013-fl-p1-q3',
    'maths-2013-fl-p1-project-q5': 'maths-2013-fl-p1-q5',
    'maths-2013-fl-p2-project-q5': 'maths-2013-fl-p2-q5',
    'maths-2013-fl-p2-project-q7': 'maths-2013-fl-p2-q7',
    'maths-2013-fl-p2-project-q8b': 'maths-2013-fl-p2-q8b',
    'maths-2013-fl-p2-project-q9': 'maths-2013-fl-p2-q9',
    'maths-2013-ol-p1-project-q1': 'maths-2013-ol-p1-q1',
    'maths-2013-ol-p2-project-q6b': 'maths-2013-ol-p2-q6b',
    'maths-2013-ol-p2-project-q7': 'maths-2013-ol-p2-q7',
    'maths-2013-ol-p2-project-q8': 'maths-2013-ol-p2-q8',
}


BACK_TITLE = re.compile(r'^(?:Mathematics \(Project Maths\s*[–-]\s*Phase [23]\)|'
                        r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday) \d{1,2} June$|'
                        r'(?:Morning|Afternoon) \d)')


def question_text(k):
    """Every printed line of one question, squashed: what two editions must share to share a reading."""
    rs = [r for r in R if qkey(r) == k]
    fid, year = rs[0]['paper'].removesuffix('.pdf'), rs[0]['year']
    s = L.seg_for(fid, year)[k[1].upper()]
    lines = list(s['open']) + list(s['shared'])
    for v in s['letters'].values():
        lines += v
    for v in s['parts'].values():
        lines += v
    for v in s.get('lshared', {}).values():
        lines += v
    # the back page's lines (the edition's title, the day, the session) are not the question
    lines = [l for l in lines if not BACK_TITLE.match(l[3])]
    return L.squash(' '.join(l[3] for l in sorted(lines, key=lambda l: (l[0], l[1], l[2]))))


def readings():
    with open(READINGS, encoding='utf-8') as f:
        jobs = {j['job']: j for j in json.load(f)['jobs']}
    out = {}
    for k in QUESTIONS:
        name = f'{k[0]}-q{k[1]}'
        if name in jobs:
            out[k] = jobs[name]
            continue
        other = SAME_AS[name]
        ok = re.match(r'(.*)-q(\d+[ab]?)$', other).groups()
        assert question_text(k) == question_text(ok), (name, other)
        out[k] = jobs[other]
    return out


# The second reading writes a raised or lowered figure inline (z1, an2); the lift writes z₁, an².
FOLD = str.maketrans({**{v: k for k, v in L.SUB.items() if k not in '-−'}, **{v: k for k, v in L.SUP.items() if k and k not in '-−'}})


def verdict(r, lifted, job):
    """lift_maths_stems_20261129's comparison, with raised and lowered figures written inline on both sides."""
    job = dict(job, opening=job.get('opening', '').translate(FOLD),
               parts=[dict(x, text=x['text'].translate(FOLD)) for x in job['parts']])
    return L.reading_verdict(dict(r, qt=(r['qt'] or '').translate(FOLD)), lifted.translate(FOLD), job)


UNIT_GAP = 0.75   # points: "8 cm" is set 1.06 to 1.48 apart, a complex number "2i" at -0.3


def unit_spaces(r, text, reps):
    """A number set by the equation editor, then a unit in the text ("8 cm"), stands about a point
    apart with no space character between them; the lifter's space rule (0.15 of the type size)
    joins them. Measured on the card's own pages: a number then a letter on one baseline at least
    UNIT_GAP apart takes a space. Every such pair on the pages must agree, or the lift stops."""
    pairs = {m.group(0) for m in re.finditer(r'\d[A-Za-z]', text or '')}
    if not pairs:
        return text
    doc, _ = open_paper(r['paper'], r['year'])
    gaps = collections.defaultdict(set)
    for pn in r['sourcePages']:
        cs = [c for c in raw_chars(doc[pn - 1]) if c['c'].strip()]
        for a in cs:
            if not a['c'].isdigit():
                continue
            right = [c for c in cs if abs(c['oy'] - a['oy']) < 2.5 and c['x0'] > a['x0'] + 0.5]
            if right:
                b = min(right, key=lambda c: c['x0'])
                if a['c'] + b['c'] in pairs:
                    gaps[a['c'] + b['c']].add(b['x0'] - a['x1'] >= UNIT_GAP)
    for pair, wide in gaps.items():
        assert len(wide) == 1, (r['id'], pair, 'the pages set this pair both apart and together')
        if wide.pop():
            text = re.sub(pair[0] + '(?=' + pair[1] + ')', pair[0] + ' ', text)
            reps.add('space by position')
    return text


def _sentences(t):
    return [x for x in re.split(r'(?<=[.?!])\s+', t or '') if x]


def _words(t):
    return set(re.findall(r'[A-Za-z0-9|∠°]+', t.lower()))


def held_back(r, text, reps):
    """A stem sentence the card's question text already carries is left out of the stem: word for
    word, or retold so closely that the two would stand one after the other (at least six in ten of
    their words shared). The retold question text is a later batch's to lift; once it carries the
    printed words, the #445 rule leaves the same sentence out of the stem, so this is where the
    card ends. Returns (stem, the sentences held back)."""
    qt = ' '.join(r['qt'].split())
    keep, held = [], []
    for x in _sentences(text):
        w = _words(x)
        if ' '.join(x.split()) in qt or (len(w) >= 4 and any(
                len(w & _words(y)) / len(w | _words(y)) >= 0.6 for y in _sentences(qt))):
            held.append(x)
        else:
            keep.append(x)
    if held:
        reps.add('held back: the question text carries it')
    return (' '.join(keep) or None), held


def plan():
    out = {}
    for r in TARGETS:
        st, reps, glyph, pages = L.new_stem(r)
        reps = set(reps)
        st = unit_spaces(r, st, reps)
        lifted = st
        st, held = held_back(r, st, reps)
        out[r['id']] = {'old': BEFORE.get(r['id'], r['stem']), 'new': st or None, 'repairs': sorted(reps),
                        'glyph': glyph, 'pages': pages, 'heldBack': held,
                        'lifted': lifted}
    return out


def checks(P):
    """What the lift may never produce, card by card: {card: [problem, ...]}, and the second reading."""
    problems = collections.defaultdict(list)
    for cid, p in P.items():
        r = BY_ID[cid]
        hay = L.haystack(r['paper'].removesuffix('.pdf'), r['year'])
        new = p['new'] or ''
        if ORIGINAL.search(new) and 'original' not in hay:
            problems[cid].append('says "original"')
        if re.search(r'[\ue000-\uf8ff]', new):
            problems[cid].append('an unread private-use glyph')
        if any(x.startswith('UNRESOLVED') for x in p['repairs']):
            problems[cid].append('unresolved glyphs: ' + ', '.join(x for x in p['repairs'] if x.startswith('UNRESOLVED')))
        if re.search(r'Part \([a-z]+\) asks|Use the original|original diagram|original table', new):
            problems[cid].append('a retold pointer')
        for sentence in re.split(r'(?<=[.?:])\s+', new):
            if not L.printed(L.squash(sentence), hay):
                problems[cid].append('not printed: ' + sentence)
    jobs = readings()
    verdicts = {}
    for cid, p in P.items():
        v = verdict(BY_ID[cid], (p['lifted'] if p['heldBack'] else p['new']) or '', jobs[qkey(BY_ID[cid])])
        if v and p['heldBack']:
            # the reading is compared with the whole lift; the sentences held back stand in the
            # card's question text (see held_back)
            v = ('agrees on every printed word, counting the sentences held back because the question '
                 'text carries them; ' + v)
        verdicts[cid] = v
    for cid, v in verdicts.items():
        if v is None:
            problems[cid].append('the second reading differs')
    return verdicts, dict(problems)


# --- Writing ----------------------------------------------------------------------------------------
def generator_for(cid):
    """(generator path, suffix) for a card, or (None, None) for a sitting no generator writes."""
    for path in sorted(glob.glob(os.path.join(GENERATORS, 'review_20*.py'))):
        name = os.path.basename(path)[:-3]
        m = re.fullmatch(r'review_(\d{4})_(hl|ol|fl)_(p\d)(?:_(project|deferred))?', name)
        if not m:
            continue
        year, lv, key, ed = m.groups()
        prefix = f'maths-{year}-{lv}-' + (f'deferred-{key}' if ed == 'deferred' else key + (f'-{ed}' if ed else ''))
        if cid.startswith(prefix + '-q'):
            return path, cid[len(prefix) + 2:]
    return None, None


def stem_index(tree):
    """The stem's position among A()'s arguments: the generator's own A, or review_lib's."""
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == 'A':
            return [a.arg for a in node.args.args].index('stem')
    return 8


def rewrite_generator(path, items):
    """Give each listed card's A() call its lifted stem as a literal. A stem variable no card uses
    any more is removed. Returns the new source and the names removed."""
    with open(path, encoding='utf-8') as f:
        src = f.read()
    tree = ast.parse(src)
    at = stem_index(tree)
    calls = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('A', 'C')
                and node.args and isinstance(node.args[0], ast.Constant)):
            assert node.args[0].value not in calls, (path, node.args[0].value)
            calls[node.args[0].value] = node
    # A card made in a loop over routes, A('9-b-row-' + n, ...): one call gives every route its stem.
    looped = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('A', 'C')
                and node.args and isinstance(node.args[0], ast.BinOp) and isinstance(node.args[0].op, ast.Add)
                and isinstance(node.args[0].left, ast.Constant) and isinstance(node.args[0].right, ast.Name)):
            looped.setdefault(node.args[0].left.value, []).append(node)
    spans = []
    routes = {}   # a looped call: {route: new stem}
    for suffix, old, new in items:
        if suffix in calls:
            node = calls[suffix]
        else:
            hit = [n for k, ns in looped.items() if suffix.startswith(k) for n in ns]
            assert len(hit) == 1, (path, suffix, len(hit))
            node = hit[0]
            routes.setdefault(id(node), (node, {}))[1][suffix[len(node.args[0].left.value):]] = new
        kw = [k for k in node.keywords if k.arg == 'stem']
        expr = kw[0].value if kw else node.args[at]
        # the expression must evaluate to the card's current stem
        env = {}
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                try:
                    env[stmt.targets[0].id] = eval(compile(ast.Expression(stmt.value), path, 'eval'), {}, dict(env))
                except Exception:
                    pass
        assert eval(compile(ast.Expression(expr), path, 'eval'), {}, env) == old, (path, suffix)
        if suffix in calls:
            spans.append((expr.lineno, expr.col_offset, expr.end_lineno, expr.end_col_offset, repr(new)))
    # each route the plan lists takes its own stem; a route it does not list keeps the old expression
    for node, by_route in routes.values():
        kw = [k for k in node.keywords if k.arg == 'stem']
        expr = kw[0].value if kw else node.args[at]
        text = '{%s}.get(%s, %s)' % (', '.join('%r: %r' % kv for kv in sorted(by_route.items())),
                                     node.args[0].right.id, ast.get_source_segment(src, expr))
        spans.append((expr.lineno, expr.col_offset, expr.end_lineno, expr.end_col_offset, text))
    lines = src.encode('utf-8').split(b'\n')
    for l0, c0, l1, c1, text in sorted(spans, reverse=True):
        head, tail = lines[l0 - 1][:c0], lines[l1 - 1][c1:]
        lines[l0 - 1:l1] = [head + text.encode('utf-8') + tail]
    out = b'\n'.join(lines).decode('utf-8')
    tree = ast.parse(out)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    removed, drop = [], []
    for stmt in tree.body:
        if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name)
                and stmt.targets[0].id not in used and isinstance(stmt.value, (ast.Constant, ast.BinOp))
                and stmt.targets[0].id.islower()):
            removed.append(stmt.targets[0].id)
            drop.append((stmt.lineno, stmt.end_lineno))
    if drop:
        lines = out.split('\n')
        for l0, l1 in sorted(drop, reverse=True):
            del lines[l0 - 1:l1]
        out = '\n'.join(lines)
        ast.parse(out)
    return out, removed


def run_generator(path):
    env = dict(os.environ, MATHS_REVIEW_UPDATE='1')
    run = subprocess.run([sys.executable, path], cwd=ROOT, env=env, capture_output=True, text=True)
    assert run.returncode == 0, (path, run.stdout[-1500:], run.stderr[-1500:])


def apply(P, verdicts):
    authored_rel = 'scripts/markbank/authored/maths.json'
    authored, _ = L._load(authored_rel)
    before_auth = {c['id']: c for c in authored}
    for cid, p in P.items():
        assert before_auth[cid].get('stem') == p['old'], cid
    ledgers_before = {rel: L._load(rel)[0] for rel in sorted({BY_ID[c]['ledger'] for c in P})}

    corrections, raw_c = L._load('scripts/markbank/card-corrections.json')
    for cid in P:
        assert cid not in corrections['maths'], cid

    # 1. The generators: each card's stem, then a run that rewrites its ledger and the authored deck.
    by_gen, no_gen = collections.defaultdict(list), []
    for cid, p in P.items():
        path, suffix = generator_for(cid)
        if path:
            by_gen[path].append((suffix, p['old'], p['new']))
        else:
            no_gen.append(cid)
    removed = {}
    for path, items in sorted(by_gen.items()):
        out, gone = rewrite_generator(path, items)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        removed[os.path.relpath(path, ROOT)] = gone
        run_generator(path)
    # 2. A sitting no generator writes: its ledger and the authored deck, as #445 did.
    if no_gen:
        authored, raw_a = L._load(authored_rel)
        auth = {c['id']: c for c in authored}
        for cid in no_gen:
            L._set_stem(auth[cid], P[cid]['new'])
        L._save(authored_rel, authored, 1, raw_a)
        for rel in sorted({BY_ID[c]['ledger'] for c in no_gen}):
            data, raw = L._load(rel)
            for c in data['cards']:
                if c['id'] in no_gen:
                    assert c.get('stem') == P[c['id']]['old'], c['id']
                    L._set_stem(c, P[c['id']]['new'])
            L._save(rel, data, 2, raw)
    # Nothing but the listed stems may have moved in the ledgers or the authored deck.
    authored, _ = L._load(authored_rel)
    after_auth = {c['id']: c for c in authored}
    assert set(after_auth) == set(before_auth)
    for cid, c in after_auth.items():
        want = dict(before_auth[cid])
        if cid in P:
            L._set_stem(want, P[cid]['new'])
        assert c == want, cid
    for rel, data in ledgers_before.items():
        now = L._load(rel)[0]
        for c in data['cards']:
            if c['id'] in P:
                L._set_stem(c, P[c['id']]['new'])
        assert now == data, rel

    # 3. The corrections file records each change.
    for cid, p in P.items():
        r = BY_ID[cid]
        pages = ', '.join(str(n) for n in p['pages']) or ', '.join(str(n) for n in r['sourcePages'])
        corrections['maths'][cid] = {
            'reason': (f'{STAMP}: the stem was the app\'s retelling of the question with its sentence about '
                       '"the original" diagram or table, not the paper\'s words. Restored word for word from the '
                       f'paper ({r["paper"]}, page {pages}): the question\'s opening and this part\'s printed setup, '
                       'lifted from the text layer by lift_maths_wording_20261223.py'
                       + (' with glyphs repaired by font and position' if p['glyph'] else '')
                       + ' and checked against a second reading of the rendered page. Rule of 23 Dec 2026: no '
                       'question in our own words. Ids, marks and rows unchanged.'),
            'set': {'stem': p['new']}}
    L._save('scripts/markbank/card-corrections.json', corrections, 1, raw_c)

    # 4. The question picture's alt text and descriptions quote the stem first.
    figures, raw_f = L._load('components/MarkBank/figures.json')
    overrides, raw_o = L._load('scripts/markbank/authoring/maths_qfig_overrides.json')
    catalogue_rel = 'scripts/markbank/authored/maths-question-figures-catalogue.json'
    with open(os.path.join(ROOT, catalogue_rel), encoding='utf-8') as f:
        catalogue = f.read()
    done = {}
    for cid, p in P.items():
        key = before_auth[cid].get('questionFigureKey')
        if cid in overrides:
            overrides[cid]['description'] = L._swap_lead(overrides[cid]['description'], p['old'], p['new'])
        if not key:
            continue
        if key in done:
            assert done[key] == (p['old'], p['new']), (key, cid)
            continue
        done[key] = (p['old'], p['new'])
        figures[key]['alt'] = L._swap_lead(figures[key]['alt'], p['old'], p['new'], L.PREFIX)
        if catalogue.count(f'"file": "{key}.png"') == 0:
            continue
        assert catalogue.count(f'"file": "{key}.png"') == 1, key
        at = catalogue.index(f'"file": "{key}.png"')
        start = catalogue.index('"description": ', at)
        end = catalogue.index('\n', start)
        value = catalogue[start + len('"description": '):end]
        trail = ',' if value.endswith(',') else ''
        new_desc = L._swap_lead(json.loads(value.rstrip(',')), p['old'], p['new'], L.PREFIX)
        catalogue = (catalogue[:start] + '"description": ' + json.dumps(new_desc, ensure_ascii='\\u' not in value)
                     + trail + catalogue[end:])
    json.loads(catalogue)
    L._save('components/MarkBank/figures.json', figures, 1, raw_f)
    L._save('scripts/markbank/authoring/maths_qfig_overrides.json', overrides, 2, raw_o)
    with open(os.path.join(ROOT, catalogue_rel), 'w', encoding='utf-8') as f:
        f.write(catalogue)
    write_record(P, verdicts, removed)


def write_record(P, verdicts, removed):
    cards = []
    for cid in sorted(P, key=lambda c: (BY_ID[c]['year'], c)):
        r, p = BY_ID[cid], P[cid]
        cards.append({'id': cid, 'year': r['year'], 'level': r['level'], 'questionRef': ', '.join(r['printedParts']),
                      'paperFile': r['paper'], 'paperPages': p['pages'] or r['sourcePages'],
                      'stemBefore': p['old'], 'stemAfter': p['new'], 'glyphRepaired': p['glyph'],
                      'repairs': [x for x in p['repairs'] if x != 'order'], 'secondReading': verdicts[cid],
                      **({'heldBack': p['heldBack']} if p['heldBack'] else {})})
    record = {
        'date': '2026-12-23',
        'rule': 'No question in our own words (23 Dec 2026): a retold question carries the printed words of the '
                'paper, lifted by program, never typed.',
        'script': 'scripts/markbank/authoring/lift_maths_wording_20261223.py',
        'readings': 'scripts/markbank/authoring/reviews/maths-wording-20261223-readings.json',
        'counts': {'changed': len(cards), 'noStemAfter': sum(1 for e in cards if not e['stemAfter']),
                   'glyphRepaired': sum(e['glyphRepaired'] for e in cards),
                   'secondReadingAgrees': sum(e['secondReading'] == 'agrees' for e in cards),
                   'sentencesHeldBack': sum(len(e.get('heldBack', [])) for e in cards)},
        'generatorVariablesRemoved': {k: v for k, v in removed.items() if v},
        'leftUntilPictured': [{'id': r['id'], 'stem': r['stem'],
                               'why': 'no picture of the printed question; the retold sentence is the only place '
                                      'the card shows the paper\'s table or diagram'} for r in NO_PICTURE],
        'cards': cards}
    with open(RECORD, 'w', encoding='utf-8') as f:
        f.write(json.dumps(record, indent=1, ensure_ascii=False) + '\n')


def later_records():
    """Cards a later Maths wording record lifted again, by record: the tests layer the records by date in the same way."""
    later = {}
    for f in sorted(glob.glob(os.path.join(os.path.dirname(RECORD), 'maths-wording-*.json'))):
        name = os.path.basename(f)
        if re.fullmatch(r'maths-wording-(\d{4}-|pictured-)?\d{8}\.json', name) and name[-13:] > os.path.basename(RECORD)[-13:]:
            for e in json.load(open(f, encoding='utf-8'))['cards']:
                later[e['id']] = name
    return later


def main():
    P = plan()
    verdicts, problems = checks(P)
    for cid, why in problems.items():
        print('PROBLEM', cid, '|', ' | '.join(why))
    tally = collections.Counter('agrees' if v == 'agrees' else ('explained' if v else 'UNEXPLAINED')
                                for v in verdicts.values())
    print('left until pictured:', [r['id'] for r in NO_PICTURE])
    print(len(P), 'cards;', 'second reading:', dict(tally), '; letters printed twice dropped:', dict(DROPPED))
    if '--check' in sys.argv:
        assert PINNED, 'no record to check against'
        later = later_records()
        for cid, p in P.items():
            if cid in later:  # a later record lifted this card again; that record's check holds the card's words now
                continue
            assert (BY_ID[cid]['stem'] or None) == p['new'] == PINNED[cid], (cid, BY_ID[cid]['stem'], p['new'])
        print('every listed card carries what its paper prints;',
              sum(c in later for c in P), 'carry a later record\'s words:', dict(collections.Counter(later[c] for c in P if c in later)))
        return
    if '--show' in sys.argv:
        for cid, p in P.items():
            print(f'{cid}: {verdicts[cid] if verdicts[cid] != "agrees" else "agrees"}\n   {p["new"]!r}')
        return
    assert not problems, sorted(problems)
    if '--write' in sys.argv:
        assert not PINNED, 'already written; use --check'
        apply(P, verdicts)
        print('written')


if __name__ == '__main__':
    main()
