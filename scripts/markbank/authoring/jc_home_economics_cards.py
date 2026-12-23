#!/usr/bin/env python3
"""Junior Cycle Home Economics: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_home_economics_cards.py 2026 [--check]

The sitting file (jc-home-economics-sittings/<year>.json) says how each printed part
is carded: which parts share a card and why, which sources go with it, the
scheme's rows for it and where it is filed in the Topic Atlas. Nothing in it
is trusted: every line of a card's question is looked for in the paper's own
text, every row, option and note in the scheme's, and the marks must add up
per question to the scheme's totals and to the paper's printed total. A card
that fails any of these is refused and nothing is written.

Writes scripts/markbank/authored/jc-home-economics.json (the sitting's cards replaced),
the Topic Atlas filings for the cards the deck build kept, and the sitting's
entry in the Paper Trail topic tags. Run it again after build-deck.mjs so the
filings follow the built deck.

A part is named by its letter and numeral ("b-i"); a Section A question has
neither (""). A true-or-false table is checked against the ticks the scheme
prints (read off the scheme's page by position, never typed).
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitz  # noqa: E402
import jc_home_economics_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = P.SUBJECT
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-home-economics.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-home-economics.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-home-economics.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-home-economics/common.ts')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-home-economics.json')
SITTINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jc-home-economics-sittings')
PAGE_W, PAGE_H = 595.28, 841.89
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle Home Economics {year} Common Level paper — © State Examinations Commission.'
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
# The line of a card's question that asks (its concept is named from it, not from the scene-setting line before it).
ASKS = re.compile(r'(\([a-z]+\) )?(State|Describe|Discuss|Explain|Name|Outline|Suggest|Indicate|Design|Sketch|What|Using)\b')
# The scheme's marks column: a price at the end of a line (schemeText.mjs MARKS_COLUMN).
MARKS_COLUMN = re.compile(r'(?<=\S)[ \t]+\d{1,3}[ \t]*$', re.M)


def norm(text):
    """schemeText.mjs normalise(): the same characters survive on both sides."""
    text = text.replace('', '✓').lower()
    # The scheme prints a degree as a raised "0" ("30" + raised "0" + "C"), which its text reads as "300C".
    text = text.replace('°', '0')
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-home-economics-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[3:]])


def paper_forms(year):
    """The paper's text in reading order, twice: as printed, and without the
    right-hand answer column (an example's number sits between the two lines
    of its statement)."""
    lines = P.lines(year)
    full = ''.join(norm(t) for (_, _, _, _, t) in lines)
    left = ''.join(norm(t) for (_, x, _, _, t) in lines if x < 450)
    return [full, left]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    # 2024 prints a degree as a raised small "o" ("40" + raised "o" + "C"), which the md reads as "40oC" or "15 o C".
    md = re.sub(r'(\d) ?o ?C\b', r'\1°C', md)
    stripped = MARKS_COLUMN.sub('', md)
    no_lone = '\n'.join(l for l in stripped.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', l))
    return [norm(md), norm(stripped), norm(no_lone)]


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def slug(text, words=6):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were',
            'one', 'two', 'three', 'four', 'six', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'how', 'with',
            'according', 'source', 'give', 'name', 'explain', 'describe', 'use', 'following', 'its', 'his', 'her'}
    kept = [w for w in re.findall(r'[a-z0-9]+', text.lower().replace('’', '')) if w not in stop]
    return '-'.join(kept[:words])


def source_material(year, src):
    x0, y0, x1, y1 = src['box']
    region = {'p': src['p'], 'r': [round(x0 / PAGE_W, 3), round(y0 / PAGE_H, 3), round(x1 / PAGE_W, 3), round(y1 / PAGE_H, 3)]}
    out = {'kind': src['kind'], 'label': src['label'], 'title': src['title'], 'pages': [src['p']], 'regions': [region],
           'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src['kind']]}
    if src.get('inline'):
        # Drawn on the card under the question: a box or table the part's words send the student to as "reading"
        # ("the explanations given in the box below"), which the picture rules leave behind a button.
        out = {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}
    return out


def make_row(spec, ids):
    kind = spec['kind']
    base = slug(spec['verbatim'].split(SEP)[0], 4) or kind
    rid, n = base, 2
    while rid in ids:
        rid, n = f'{base}-{n}', n + 1
    ids.add(rid)
    row = {'id': rid, 'kind': kind, 'verbatim': spec['verbatim']}
    if kind == 'anyN':
        g = dict(spec['group'])
        steps = g.get('perOptionSteps')
        row['marks'] = sum(steps) if steps else g['claimMax'] * g['perOption']
        if spec.get('openList'):
            row['openList'] = True
        row['group'] = g
    else:
        row['marks'] = spec['marks']
    if spec.get('contextNote'):
        row['contextNote'] = '\n'.join(spec['contextNote'])
    # `steps`: the marks a point can earn where the scheme names exact values ("1963 1 mark" = 0, 1 or 3 a point).
    # A cap is not exact values: "award 2 marks max. per point" when the source is not used allows 0, 1, 2 or 3, so
    # such a row takes no `steps` (desk, 16 Dec 2026).
    steps = spec.get('steps')
    if spec.get('slide'):
        # One list of steps for every point, or one list a point where the scheme grades them apart
        # ("2 @ 3 marks graded (3:1:0), 1 @ 2 marks graded (2:1:0)": 2023 Q2 and Q7).
        if steps and isinstance(steps[0], list):
            assert len(steps) == len(spec['slide']), spec['verbatim']
            each = [list(s) for s in steps]
        else:
            each = [steps if steps else list(range(m + 1)) for m in spec['slide']]
        sums = {0}
        for marks in each:
            sums = {s + m for s in sums for m in marks}
        row['permittedMarks'] = sorted(sums)
        if len(spec['slide']) > 1:
            label = spec['partLabel']
            row['parts'] = [{'id': f'{label.lower()}-{i}', 'verbatim': f'{label} {i}', 'marks': m,
                             'permittedMarks': list(marks)} for i, (m, marks) in enumerate(zip(spec['slide'], each), start=1)]
    elif steps:
        row['permittedMarks'] = list(steps)
    if spec.get('route'):
        row['route'] = spec['route']
    if spec.get('alone'):
        row['alone'] = True
    return row


def part_key(lf):
    return '-'.join(x for x in (lf['label'], lf['roman']) if x)


def paren(p):
    """ "b-i" -> "(b)(i)", "" -> "" """
    return ''.join(f'({x})' for x in p.split('-') if x)


def card_id(year, q, parts):
    if not parts:
        return f'{SUBJECT}-{year}-cl-q{q}'
    if len(parts) > 1 and all('-' in p for p in parts) and len({p.split('-')[0] for p in parts}) == 1:
        # Numerals of one letter joined: q11-d-i-ii.
        return f'{SUBJECT}-{year}-cl-q{q}-{parts[0]}-' + '-'.join(p.split('-')[1] for p in parts[1:])
    return f'{SUBJECT}-{year}-cl-q{q}-' + '-'.join(parts)


def card_ref(year, q, parts):
    if not parts:
        return f'{year} CL Q{q}'
    if len(parts) == 1:
        return f'{year} CL Q{q}{paren(parts[0])}'
    last = parts[-1].split('-')[-1] if parts[-1].split('-')[0] == parts[0].split('-')[0] and '-' in parts[-1] else parts[-1]
    return f'{year} CL Q{q}{paren(parts[0])}–({last})'


def scheme_ticks(year, page):
    """The scheme's true-or-false table: each tick's line and the header (True or False) it stands under."""
    doc = fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf'))
    spans = [s for b in doc[page - 1].get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']]
    heads = {s['text'].strip(): (s['bbox'][0] + s['bbox'][2]) / 2 for s in spans if s['text'].strip() in ('True', 'False')}
    ticks = [((s['bbox'][0] + s['bbox'][2]) / 2, (s['bbox'][1] + s['bbox'][3]) / 2) for s in spans if '\uf0fc' in s['text']]
    rows = [(norm(s['text']), (s['bbox'][1] + s['bbox'][3]) / 2) for s in spans]
    return heads, ticks, rows


def build(year):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    leaves = P.summary(year)['leaves']
    leaf = {(int(lf['q']), part_key(lf)): lf for lf in leaves}
    pforms, sforms = paper_forms(year), scheme_forms(year)
    known = set(topics())
    cards, refusals, seen = [], [], []
    per_q = {}
    for spec in sit['cards']:
        q, parts = spec['q'], spec['parts']
        qs = sit['questions'][str(q)]
        cid, ref = card_id(year, q, parts), card_ref(year, q, parts)
        for p in parts or ['']:
            if (q, p) not in leaf:
                refusals.append(f'{cid}: Q{q}{paren(p)} is not a printed part')
            seen.append((q, p))
        if 'text' in spec:
            qtext = '\n'.join(spec['text'])
        elif len(parts) <= 1:
            qtext = leaf[(q, parts[0] if parts else '')]['text']
        else:
            qtext = '\n'.join(f'({p.split("-")[-1]}) ' + leaf[(q, p)]['text'] for p in parts)
        # A card's introduction is its question's, unless the card names its own: a sentence that points at a
        # source the card does not show is left out, and a part with its own introduction takes none.
        # A card's introduction: the shared lines the sitting file names (the family on every part of Q11).
        stem = sit['stems'][spec['stem']] if spec.get('stem') else []
        for line in qtext.split('\n') + stem:
            words = re.sub(r'^\([a-z]+\) ', '', line).split(SEP)[0]
            if not found(words, pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        ids, rows = set(), []
        for r in spec['rows']:
            row = make_row(r, ids)
            claims = [r['verbatim']] if r['kind'] != 'anyN' or not r['group']['options'] else list(r['group']['options'])
            if r['kind'] == 'anyN' and spec.get('ticks'):
                # A true-or-false table claimed as one set (2023 Q9: any two at 3, the third at 2, whichever it
                # is): each option is the scheme's statement, as the scheme words it ("helps us absorb" where the
                # paper prints "helps to absorb"), and its answer, checked below against the scheme's ticks.
                for option in r['group']['options']:
                    if not found(option.rsplit(SEP, 1)[0], sforms):
                        refusals.append(f'{cid}: not in the scheme: {option[:80]}')
                claims = []
            if SEP in r['verbatim'] and r['kind'] in ('point', 'criterion'):
                # A row named by the paper's own words (a nutrient, a dish, a statement): the name is the
                # paper's, the answer the scheme's (a true-or-false answer is checked below against the ticks).
                head, answer = r['verbatim'].rsplit(SEP, 1)
                claims = [answer] if r['kind'] == 'criterion' else []
                if not found(head, pforms):
                    refusals.append(f'{cid}: not in the paper: {head[:80]}')
            claims += r.get('contextNote', [])
            for c in claims:
                if not found(c, sforms):
                    refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            rows.append(row)
        given = [r['verbatim'].rsplit(SEP, 1) for r in spec['rows'] if r['kind'] == 'point' and SEP in r['verbatim']]
        given += [o.rsplit(SEP, 1) for r in spec['rows'] if r['kind'] == 'anyN' for o in r['group']['options'] if SEP in o]
        if given and spec.get('ticks'):
            heads, ticks, srows = scheme_ticks(year, spec['ticks'])
            for statement, answer in given:
                # The statement's longest opening (three words at least) that one scheme line carries: the
                # scheme may reword the paper's statement after it (2023 Q9: "helps us absorb" for "helps to absorb").
                words, ys = statement.split(), []
                for n in range(len(words), 2, -1):
                    key = norm(' '.join(words[:n]))
                    ys = [y for t, y in srows if key in t]
                    if len(ys) == 1:
                        break
                near = [x for x, y in ticks if ys and abs(y - ys[0]) <= 10]
                said = min(heads, key=lambda h: abs(heads[h] - near[0])) if len(ys) == 1 and len(near) == 1 else None
                if said != answer:
                    refusals.append(f'{cid}: scheme ticks {said} for "{statement[:50]}", card says {answer}')
            given = []
        given = [a for _, a in given]
        if given and not spec.get('matching'):
            refusals.append(f'{cid}: matching answers {given} have no scheme line to check them against')
        if spec.get('matching'):
            if all(g.isdigit() for g in given):
                printed = re.findall(r'(?<!\[)\b(\d+)\b(?!\])', spec['matching'])
            else:
                # Letters or words: the scheme's answers in the paper's printed order, parted by commas or
                # bullets, the given example in square brackets.
                printed = [t.strip() for t in re.split(r'[,•]', spec['matching']) if t.strip() and not t.strip().startswith('[')]
            if not found(spec['matching'], sforms) or [norm(t) for t in printed] != [norm(g) for g in given]:
                refusals.append(f'{cid}: answers {given} are not the scheme\'s {spec["matching"]}')
        total = sum(r['marks'] for r in rows if not r.get('alone') and (not r.get('route') or r.get('route') == 'a'))
        per_q[q] = per_q.get(q, 0) + total
        for t in [spec['topic']] + spec.get('also', []):
            if t not in known:
                refusals.append(f'{cid}: unknown topic {t}')
        first = parts[0] if parts else ''
        ask = leaf[(q, first)]['text'] if (q, first) in leaf else qtext
        card = {
            'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
            'topicId': spec['topic'], 'conceptId': f'{SUBJECT}-' + (spec.get('concept') or slug(re.sub(r'^\([a-z]+\) ', '', next((l for l in qtext.split('\n') if ASKS.match(l)), ask)))),
            'questionText': qtext,
        }
        if stem:
            card['stem'] = '\n'.join(stem)
        srcs = [source_material(year, qs['sources'][s]) for s in spec['sources']]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('also'):
            card['additionalTopicIds'] = spec['also']
        if spec.get('answerPicture'):
            # The scheme's answer is a drawing (2023 Q8: the words placed on the digestive system): its own
            # print, shown after the reveal (components/MarkBank/figures-jc-home-economics.json).
            card['figureKey'] = answer_key(year, q, parts)
        gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
        if len(parts) > 1:
            gates += ['wording-join', 'parts-joined']
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': '2026-12-16'}
        cards.append(card)
    missing = sorted(set(leaf) - set(seen))
    twice = sorted({k for k in seen if seen.count(k) > 1})
    if missing:
        refusals.append(f'printed parts with no card: {missing}')
    if twice:
        refusals.append(f'parts carded twice: {twice}')
    for q, qs in sit['questions'].items():
        if per_q.get(int(q)) != qs['schemeTotal']:
            refusals.append(f'Q{q}: cards total {per_q.get(int(q))}, scheme {qs["schemeTotal"]}')
    printed = P.cover_total(year)
    if sum(per_q.values()) != printed:
        refusals.append(f'cards total {sum(per_q.values())}, paper prints {printed}')
    return sit, cards, refusals


def update_tags(year, cards):
    tags = [t for t in json.load(open(TAGS)) if not (t['year'] == year and t['lang'] == 'ev')]
    entry = {'subjectId': SUBJECT, 'level': 'common', 'lang': 'ev', 'year': year,
             'fileid': f'{P.fileid(year)}.pdf', 'paperKey': 'single', 'q': []}
    for q in sorted({int(c['section'][1:]) for c in cards}):
        counts = {}
        for c in cards:
            if c['section'] == f'Q{q}':
                for t in [c['topicId']] + c.get('additionalTopicIds', []):
                    counts[t] = counts.get(t, 0) + (2 if t == c['topicId'] else 1) * c['totalMarks']
        ranked = sorted(counts, key=lambda t: (-counts[t], t))
        item = {'n': str(q), 'primary': ranked[0]}
        if len(ranked) > 1:
            item['secondary'] = ranked[1]
        entry['q'].append(item)
    tags.append(entry)
    tags.sort(key=lambda t: (t['year'], t['lang']))
    return tags


def update_filings(year, cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-home-economics outline (Junior Cycle Home Economics: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    # The headings are the curriculum's topics as they stand: when the topics change (the 41 learning outcomes
    # replaced the three strand placeholders on 16 Dec 2026), the filing's heading list follows them.
    for group in fil['groups']:
        group['topics'] = topics()
    # File exactly the cards the deck build kept: a card the build dropped is not an ask the Atlas can show.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[3]) != year}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']] + c.get('additionalTopicIds', []), 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def answer_key(year, q, parts):
    return f'{SUBJECT}-{year}-CL-scheme-q{q}' + (f'-{"-".join(parts)}' if parts else '')


def answer_pictures(year, sit):
    """Crop each answer picture from the scheme page and record it in the subject's figure manifest."""
    manifest = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    manifest = {k: v for k, v in manifest.items() if v.get('year') != year}
    with fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')) as doc:
        for spec in sit['cards']:
            pic = spec.get('answerPicture')
            if not pic:
                continue
            key = answer_key(year, spec['q'], spec['parts'])
            rel = f'exam-figures/{SUBJECT}/markbank/{key}.png'
            os.makedirs(os.path.join(ROOT, 'public', os.path.dirname(rel)), exist_ok=True)
            doc[pic['p'] - 1].get_pixmap(dpi=144, clip=fitz.Rect(*pic['box'])).save(os.path.join(ROOT, 'public', rel))
            md5 = hashlib.md5(open(os.path.join(ROOT, 'public', rel), 'rb').read()).hexdigest()
            manifest[key] = {'src': '/' + rel, 'md5': md5, 'alt': pic['alt'], 'solution': True, 'lettersVisible': [],
                             'labelMeanings': [], 'questionRef': card_ref(year, spec['q'], spec['parts']), 'year': year,
                             'level': 'common', 'schemePage': pic['p'],
                             'attribution': f'SEC Junior Cycle Home Economics {year} Common Level marking scheme — © State Examinations Commission'}
    return dict(sorted(manifest.items()))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    sit, cards, refusals = build(year)
    for r in refusals:
        print('REFUSED', r)
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks, {len(refusals)} refusals')
    if refusals or '--check' in sys.argv:
        sys.exit(1 if refusals else 0)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    deck = sorted([c for c in old if c['year'] != year] + cards, key=lambda c: (-c['year'], c['id']))
    filings, tags = update_filings(year, cards), update_tags(year, cards)
    writes = [(DECK, deck), (FILINGS, filings), (TAGS, tags)]
    if any(spec.get('answerPicture') for spec in sit['cards']) or os.path.exists(FIGURES):
        writes.append((FIGURES, answer_pictures(year, sit)))
    for path, obj in writes:
        with open(path, 'w') as f:
            f.write(dump(obj) if path != TAGS else dump(obj).rstrip('\n'))
    print('wrote', os.path.relpath(DECK, ROOT), os.path.relpath(FILINGS, ROOT), os.path.relpath(TAGS, ROOT))


if __name__ == '__main__':
    main()
