"""Measure, card by card, whether each Leaving Cert Mathematics card carries the paper's own words (23 Dec 2026).

    python3 scripts/markbank/authoring/maths_wording_measure_20261223.py            # table by year, level, paper
    python3 scripts/markbank/authoring/maths_wording_measure_20261223.py --write    # and the per-card record
    python3 scripts/markbank/authoring/maths_wording_measure_20261223.py --show retold 2013 20   # examples

Alex, 23 December 2026: "We cannot write questions in our own words." This program reads the words a
student is served (the stem and the ask of every card in components/MarkBank/cards/maths/*.ts) and
compares them with the printed text of the card's own paper at the pages its question spans (every
page its parts cite, with the page before them, where the question's opening can sit), read twice: by the
position-and-font reader of lift_maths_stems_20261129.py and by the plain text layer.

Every sentence of the stem and of the ask is put in one of three classes:
  printed   its letters and digits, in order, are printed on those pages (spacing, punctuation and
            notation aside: squash() keeps a-z and 0-9 only);
  notation  not printed letter for letter, but its words (runs of two or more letters) are printed
            in that order, one after another: the difference is in the symbols, which the text layer
            of these papers often scrambles (a stacked fraction, a drawn root sign). The program
            cannot tell these from a retelling of the symbols alone;
  retold    its words are not printed in that order on those pages.
A card is "lifted" when every sentence is printed, "retold" when any sentence is retold or carries the
app's own sentence about "the original diagram / table / graph" (one with the word the pages do not print), "cannot tell" otherwise, and "no words"
when it has neither stem nor ask (it shows the printed question picture alone). A paper whose pages give
no text at all makes every card on them "cannot tell".
"""
import collections
import glob
import json
import os
import re
import sys

AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
sys.path.insert(0, AUTH)
import lift_maths_stems_20261129 as L  # noqa: E402
import mathtext  # noqa: E402

REVIEWS = os.path.join(ROOT, 'scripts/markbank/mathematics/reviews')
DECK = os.path.join(ROOT, 'components/MarkBank/cards/maths')
RECORD = os.path.join(AUTH, 'reviews', 'maths-wording-measure-20261223.json')

# The app's own sentence about the printed matter (#435, #445): "The original diagram shows ...", "Use the
# original obtuse triangle ABC shown on the paper." It is told from the paper's own "original" ("the
# original debt", "the original cone") by the paper: a sentence with the word that the pages do not print.
ORIGINAL = re.compile(r'(?i)\boriginal\b')


def deck_cards():
    """{id: {level, stem, ask}} as the app serves them."""
    out = {}
    for lv in ('foundation', 'ordinary', 'higher'):
        with open(os.path.join(DECK, lv + '.ts'), encoding='utf-8') as f:
            s = f.read()
        for m in re.finditer(r'\n    id: ("maths-[^"]+")(.*?)(?=\n    id: "maths-|\Z)', s, re.S):
            body = m.group(2)
            st = re.search(r'\n    stem: (".*?(?<!\\)"),\n', body)
            qt = re.search(r'\n    questionText: (".*?(?<!\\)"),\n', body)
            out[json.loads(m.group(1))] = dict(level=lv, stem=json.loads(st.group(1)) if st else None,
                                               ask=json.loads(qt.group(1)) if qt else None)
    return out


def qnum(cid):
    """The printed question a card belongs to: its id up to the question number."""
    return re.match(r'(maths-\d{4}-(?:hl|ol|fl)(?:-deferred)?(?:-p\d)?(?:-project)?-q\d+[ab]?)', cid).group(1)


def ledgers():
    out = {}
    for path in sorted(glob.glob(os.path.join(REVIEWS, '*.json'))):
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        name = os.path.basename(path).removesuffix('.json')
        span = collections.defaultdict(set)
        for c in d['cards']:
            span[qnum(c['id'])] |= set(c['sourcePages'])
        for c in d['cards']:
            out[c['id']] = dict(year=d['year'], level=d['level'], paperKey=name.split('-', 2)[2],
                                paper=d['paperFileid'].removesuffix('.pdf'), pages=c['sourcePages'],
                                question=sorted(span[qnum(c['id'])]),
                                printedParts=c.get('printedParts'), ledger=os.path.relpath(path, ROOT))
    return out


def open_paper(fileid, year):
    """The sitting's own paper: a "-deferred" file id is the deferred sitting's paper of that year."""
    if fileid.endswith('-deferred'):
        path = os.path.join(L.CORPUS, 'deferredexams', str(year), fileid.removesuffix('-deferred') + '.pdf')
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        return L.fitz.open(path)
    return L.open_paper(fileid, year)[0]


WORDS = re.compile(r'[a-z]{2,}')
_PAGES = {}


def page_text(fileid, year, pno):
    """(reader text, plain text, plain text with the maths font folded) of one printed page."""
    k = (fileid, year, pno)
    if k not in _PAGES:
        doc = open_paper(fileid, year)
        if not 1 <= pno <= len(doc):
            _PAGES[k] = ('', '', '')
        else:
            pg = doc[pno - 1]
            lines, _ = L.page_lines(pg)
            reader = ' '.join(l[3] for l in sorted(lines, key=lambda l: (l[0], l[1])))
            plain = ''.join(L.LIG.get(ch, ch) for ch in pg.get_text())
            _PAGES[k] = (reader, plain, mathtext.demangle(plain))
    return _PAGES[k]


def words(t):
    """The prose words of a text: runs of three or more letters, the maths font folded, a name set in
    capitals (EFGH, |OB|, VAT) left out. The newer papers' text layer gives a capital set in the maths
    font as the wrong letter ("EFGH" as "EEEE"), so names cannot be compared, and a run of two can be
    two variables ("ab")."""
    t = mathtext.demangle(t or '').replace('’', "'")
    return [w.lower() for w in re.findall(r'[A-Za-z]+', t) if len(w) >= 3 and not w.isupper()]


_HAY = {}


def hay(fileid, year, pages):
    """[(squashed, ' words ')] for each reading of the question's pages (every page its parts cite) and the
    page before them, where its opening can sit."""
    lo, hi = min(pages), max(pages)
    k = (fileid, year, lo, hi)
    if k not in _HAY:
        span = range(max(1, lo - 1), hi + 1)
        out = []
        for i in (0, 1, 2):
            txt = ' '.join(page_text(fileid, year, p)[i] for p in span)
            out.append((L.squash(txt), ' ' + ' '.join(words(txt)) + ' '))
        _HAY[k] = out
    return _HAY[k]


def sentences(t):
    return [s for s in re.split(r'(?<=[.?!;:])\s+|\n+', t or '') if s.strip()]


# The app's own pointer to another part ("Part (b)(i):", "Parts (a)(i) and (ii):"), set before the
# setup it carries from that part. The paper prints no such label.
LABEL = re.compile(r'^(?:Parts?|In parts?)\s*\([^)]*\)(?:\([^)]*\))*(?:\s*(?:and|to|,)\s*\([^)]*\)(?:\([^)]*\))*)*\s*:\s*')
POINTER = re.compile(r'^(?:Parts?|In parts?|From parts?)\s*\(')


def classify(text, hays):
    """[(sentence, class)] for one stem or ask: printed, words (its words printed in order, its symbols
    not read letter for letter), short (fewer than three words and not printed: cannot tell), retold."""
    out = []
    for s in sentences(text):
        sq = L.squash(s)
        if not sq:
            continue
        m = LABEL.match(s)
        if m:
            out.append((m.group(0).strip(), 'label'))
            s = s[m.end():]
            sq = L.squash(s)
            if not sq:
                continue
        ws = words(s)
        if any(sq in h for h, _ in hays):
            out.append((s, 'printed'))
        elif POINTER.match(s):
            out.append((s, 'retold'))
        elif len(ws) < 3:
            out.append((s, 'short'))
        elif any(' ' + ' '.join(ws) + ' ' in w for _, w in hays):
            out.append((s, 'words'))
        else:
            out.append((s, 'retold'))
    return out


def measure():
    deck, led = deck_cards(), ledgers()
    rows = []
    for cid, c in deck.items():
        m = led[cid]
        rec = dict(id=cid, year=m['year'], level=m['level'], paper=m['paperKey'], fileid=m['paper'],
                   pages=m['pages'], stem=c['stem'], ask=c['ask'])
        if not (c['stem'] or c['ask']):
            rec['class'] = 'no words'
            rows.append(rec)
            continue
        hs = hay(m['paper'], m['year'], m['question'])
        if all(len(h) < 40 for h, _ in hs):
            rec['class'], rec['why'] = 'cannot tell', 'no text on the pages'
            rows.append(rec)
            continue
        got = {f: classify(c[f], hs) for f in ('stem', 'ask') if c[f]}
        rec['sentences'] = {f: [[s, k] for s, k in v] for f, v in got.items()}
        kinds = {k for v in got.values() for _, k in v}
        rec['original'] = any(ORIGINAL.search(s) and k in ('retold', 'short') for v in got.values() for s, k in v)
        rec['class'] = 'retold' if 'retold' in kinds else 'cannot tell' if 'short' in kinds else 'lifted'
        rec['exact'] = kinds <= {'printed', 'label'}
        rec['label'] = 'label' in kinds
        rec['retoldIn'] = sorted(f for f, v in got.items() if any(k == 'retold' for _, k in v))
        rows.append(rec)
    return rows


CLASSES = ('lifted', 'retold', 'cannot tell', 'no words')


def table(rows):
    by = collections.defaultdict(collections.Counter)
    for r in rows:
        by[(r['year'], r['level'], r['paper'])][r['class']] += 1
        if r.get('original'):
            by[(r['year'], r['level'], r['paper'])]['original'] += 1
        if r.get('label'):
            by[(r['year'], r['level'], r['paper'])]['label'] += 1
    lines = ['| Year | Level | Paper | Cards | Lifted | Retold | Cannot tell | No words | "Original" sentence | "Part (x):" label |',
             '|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
    tot = collections.Counter()
    for k in sorted(by):
        c = by[k]
        n = sum(c[x] for x in CLASSES)
        tot.update(c)
        tot['cards'] += n
        lines.append('| %s | %s | %s | %d | %d | %d | %d | %d | %d | %d |' % (k + (n,) + tuple(c[x] for x in CLASSES) + (c['original'], c['label'])))
    lines.append('| all | | | %d | %d | %d | %d | %d | %d | %d |' % ((tot['cards'],) + tuple(tot[x] for x in CLASSES) + (tot['original'], tot['label'])))
    return lines


def main():
    if '--show' in sys.argv and os.path.exists(RECORD):
        with open(RECORD, encoding='utf-8') as f:
            rows = json.load(f)['cards']
    else:
        rows = measure()
    if '--show' in sys.argv:
        i = sys.argv.index('--show')
        want, year, n = sys.argv[i + 1], sys.argv[i + 2], int(sys.argv[i + 3])
        pick = [r for r in rows if r['class'] == want and (year == 'all' or str(r['year']) == year)]
        import random
        random.Random(23).shuffle(pick)
        for r in pick[:n]:
            print('==', r['id'], r['pages'], r.get('why', ''))
            for f, v in r.get('sentences', {}).items():
                for s, k in v:
                    if k != 'printed':
                        print('   %-8s %-5s %s' % (k, f, s[:220]))
        return
    by_year = collections.defaultdict(collections.Counter)
    for r in rows:
        by_year[r['year']][r['class']] += 1
    for line in table(rows):
        print(line)
    if '--write' in sys.argv:
        with open(RECORD, 'w', encoding='utf-8') as f:
            json.dump({'date': '2026-12-23', 'script': os.path.relpath(__file__, ROOT),
                       'method': __doc__.split('\n\n', 2)[2].strip(),
                       'counts': {c: sum(1 for r in rows if r['class'] == c) for c in CLASSES},
                       'cards': rows}, f, ensure_ascii=False, indent=1)
            f.write('\n')


if __name__ == '__main__':
    main()
