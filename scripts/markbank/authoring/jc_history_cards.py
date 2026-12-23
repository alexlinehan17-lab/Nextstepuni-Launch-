#!/usr/bin/env python3
"""Junior Cycle History: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_history_cards.py 2026 [--check]

The sitting file (jc-history-sittings/<year>.json) says how each printed part
is carded: which parts share a card and why, which sources go with it, the
scheme's rows for it and where it is filed in the Topic Atlas. Nothing in it
is trusted: every line of a card's question is looked for in the paper's own
text, every row, option and note in the scheme's, and the marks must add up
per question to the scheme's totals and to the paper's printed total. A card
that fails any of these is refused and nothing is written.

Writes scripts/markbank/authored/jc-history.json (the sitting's cards replaced),
the Topic Atlas filings for the cards the deck build kept, and the sitting's
entry in the Paper Trail topic tags. Run it again after build-deck.mjs so the
filings follow the built deck.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jc_history_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = P.SUBJECT
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-history.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-history.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-history.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-history/common.ts')
SITTINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jc-history-sittings')
PAGE_W, PAGE_H = 595.22, 842.0
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle History {year} Common Level paper — © State Examinations Commission.'
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
# The scheme's marks column: a price at the end of a line (schemeText.mjs MARKS_COLUMN).
MARKS_COLUMN = re.compile(r'(?<=\S)[ \t]+\d{1,3}[ \t]*$', re.M)


def norm(text):
    """schemeText.mjs normalise(): the same characters survive on both sides."""
    text = text.replace('', '✓').lower()
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-history-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[2:]])


def paper_forms(year):
    """The paper's text in reading order, three times: as printed, without the
    right-hand answer column (an example's number sits between the two lines
    of its statement), and with lines that share a baseline to within 3pt read
    as one row, left to right (2022 page 15: the printed "6." sits 2pt below
    the "Destination" set beside it)."""
    lines = P.lines(year)
    full = ''.join(norm(t) for (_, _, _, _, t) in lines)
    left = ''.join(norm(t) for (_, x, _, _, t) in lines if x < 450)
    rows = []
    for line in lines:
        if rows and rows[-1][0][0] == line[0] and line[2] - rows[-1][0][2] <= 3:
            rows[-1].append(line)
        else:
            rows.append([line])
    rowed = ''.join(norm(t) for row in rows for (_, _, _, _, t) in sorted(row, key=lambda t: t[1]))
    return [full, left, rowed]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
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


def build(year):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    leaves = P.summary(year)['leaves']
    leaf = {(int(lf['q']), lf['label']): lf for lf in leaves}
    pforms, sforms = paper_forms(year), scheme_forms(year)
    known = set(topics())
    cards, refusals, seen = [], [], []
    per_q = {}
    for spec in sit['cards']:
        q, parts = spec['q'], spec['parts']
        qs = sit['questions'][str(q)]
        cid = f'{SUBJECT}-{year}-cl-q{q}-' + '-'.join(parts)
        ref = f'{year} CL Q{q}(' + parts[0] + (')' if len(parts) == 1 else f')–({parts[-1]})')
        for p in parts:
            if (q, p) not in leaf:
                refusals.append(f'{cid}: Q{q}({p}) is not a printed part')
            seen.append((q, p))
        if 'text' in spec:
            qtext = '\n'.join(spec['text'])
        elif len(parts) == 1:
            qtext = leaf[(q, parts[0])]['text']
        else:
            qtext = '\n'.join(f'({p}) ' + leaf[(q, p)]['text'] for p in parts)
        # A card's introduction is its question's, unless the card names its own: a sentence that points at a
        # source the card does not show is left out, and a part with its own introduction takes none.
        stem = spec['stem'] if 'stem' in spec else qs['stem']
        for line in qtext.split('\n') + stem:
            words = re.sub(r'^\([a-z]\) ', '', line).split(SEP)[0]
            if not found(words, pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        ids, rows = set(), []
        for r in spec['rows']:
            row = make_row(r, ids)
            claims = [r['verbatim']] if r['kind'] != 'anyN' or not r['group']['options'] else list(r['group']['options'])
            if r['kind'] == 'point' and SEP in r['verbatim']:
                # A matching row: the statement is the paper's, its number the scheme's (checked below
                # against the scheme's one line of numbers, in the paper's printed order).
                statement, answer = r['verbatim'].rsplit(SEP, 1)
                claims = []
                if not found(statement, pforms):
                    refusals.append(f'{cid}: statement not in the paper: {statement[:80]}')
            claims += r.get('contextNote', [])
            for c in claims:
                if not found(c, sforms):
                    refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            rows.append(row)
        given = [r['verbatim'].rsplit(SEP, 1)[1] for r in spec['rows'] if r['kind'] == 'point' and SEP in r['verbatim']]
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
        ask = leaf[(q, parts[0])]['text'] if (q, parts[0]) in leaf else qtext
        card = {
            'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
            'topicId': spec['topic'], 'conceptId': spec.get('concept') or f'{SUBJECT}-' + slug(ask),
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
        gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
        if len(parts) > 1:
            gates += ['wording-join', 'parts-joined']
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': '2026-12-15'}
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
    tags.sort(key=lambda t: (t['lang'], -t['year']))
    return tags


def update_filings(year, cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-history outline (Junior Cycle History: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    # File exactly the cards the deck build kept: a card the build dropped is not an ask the Atlas can show.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) != year}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']] + c.get('additionalTopicIds', []), 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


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
    for path, obj in ((DECK, deck), (FILINGS, filings), (TAGS, tags)):
        with open(path, 'w') as f:
            f.write(dump(obj))
    print('wrote', os.path.relpath(DECK, ROOT), os.path.relpath(FILINGS, ROOT), os.path.relpath(TAGS, ROOT))


if __name__ == '__main__':
    main()
