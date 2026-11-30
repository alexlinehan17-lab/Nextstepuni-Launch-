#!/usr/bin/env python3
"""Where the attached page should open for each Mark Bank card: components/MarkBank/openAt/<subject>.json.

A card that attaches whole printed pages (no box cut to its question) used to open its reader at the top of the
first attached page. This script works out, from the paper itself, the page and the height on that page where the
card's own question begins, so the reader can open there. It writes one small file per subject (and index.ts,
which names them), read when a deck loads (components/MarkBank/openAt.ts); no card file is touched.

  python3 scripts/markbank/attach_open_at.py --measure [--subjects a,b]     counts only, nothing written
  python3 scripts/markbank/attach_open_at.py --write   [--subjects a,b]     write the sidecar files
  python3 scripts/markbank/attach_open_at.py --check                        the files on disk equal a fresh run
  options: --corpus <paper-trail-corpus>  --cards <export.json>  --dump <file.json> (every card's evidence)

How a position is found (evidence, never a guess):
  words    the first words of the card's question (or of its stem) are found in the PDF text of an attached page
  anchor   Paper Trail's anchor for the card's question number is on an attached page (public/paper-anchors)
  cover    the first attached page is page 1 of the card's own paper and other pages follow: open on the next
A card with none of these keeps today's behaviour (the top of its first attached page) and gets no entry.

The rule for the height, so a landing is never worse than the top of the page:
  the reader lands just above the first line of the card's own numbered question on the opening page (its printed
  "Question N" heading where the paper prints one, else the first line any card of that question was lifted from),
  and only when the paper prints another question's words above that line. A line counts only where it is found
  once on the page (a phrase a later question quotes from a passage is found twice and is not used). If words that
  no card accounts for sit between the two questions and no heading says where the card's question begins, the
  card is held back: it opens at the top as before. If nothing of another question is found above, the page opens
  at its top as before.

Which subjects: those whose attached pages are question pages (QUESTION_PAGES below). Language papers attach a
passage or a listening sheet and open at its top as before; their turn is step 2, when boxes are cut per subject.
The cover rule applies to every subject.
"""
import collections, glob, json, os, re, subprocess as sp, sys, unicodedata

import fitz  # PyMuPDF

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'components', 'MarkBank', 'openAt')
WHOLE = {'source-question', 'exam-material', 'source-data', 'source-text', 'source-table', 'source-illustration', 'source-paper'}
LEAD = 0.04       # how far above the first own line the reader lands (a line or two of lead-in)
# Subjects whose attached pages are the question's own pages, each numbered question standing on its own.
QUESTION_PAGES = {'economics', 'business', 'agricultural-science', 'construction-studies', 'home-economics', 'maths',
                  'physical-education', 'politics-and-society', 'lcvp', 'geography', 'art', 'accounting', 'physics',
                  'classical-studies'}
MIN_Y = 0.10      # a landing nearer the top than this is the top


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def norm_tokens(text):
    text = unicodedata.normalize('NFKC', text or '').lower()
    return [t for t in re.split(r'[^\w]+', text, flags=re.UNICODE) if t]


def export_cards(path):
    """Every card as served: bundle the deck modules named in deck.ts's DECKS table and run them."""
    deck = open(os.path.join(ROOT, 'components', 'MarkBank', 'deck.ts')).read()
    block = deck[deck.index('const DECKS'):]
    block = block[:block.index('\n};') + 3]
    mods, subj = [], None
    for line in block.splitlines():
        m = re.match(r"\s{2}'?([\w-]+)'?:\s*\{", line)
        if m:
            subj = m.group(1)
        m = re.search(r"(\w+):\s*\(\)\s*=>\s*import\('\./(cards/[^']+)'\)", line)
        if m and subj:
            mods.append((subj, m.group(1), m.group(2)))
    scratch = os.path.join(ROOT, 'node_modules', '.cache', 'open-at')
    os.makedirs(scratch, exist_ok=True)
    entry = os.path.join(scratch, 'entry.ts')
    with open(entry, 'w') as f:
        for i, (_, _, p) in enumerate(mods):
            f.write(f"import {{ CARDS as c{i} }} from '{ROOT}/components/MarkBank/{p}';\n")
        f.write("import { writeFileSync } from 'fs';\nconst all: any[] = [];\n")
        for i, (s, lv, _) in enumerate(mods):
            f.write(f"for (const c of c{i} as any[]) all.push({{ ...c, _subject: '{s}', _level: '{lv}' }});\n")
        f.write("writeFileSync(process.argv[2], JSON.stringify(all));\n")
    bundle = os.path.join(scratch, 'bundle.cjs')
    r = sp.run([os.path.join(ROOT, 'node_modules', '.bin', 'esbuild'), entry, '--bundle', '--platform=node', '--format=cjs', '--log-level=error',
                '--loader:.png=empty', '--loader:.svg=empty', '--loader:.css=empty', '--loader:.webp=empty', f'--outfile={bundle}'], capture_output=True, text=True)
    if r.returncode:
        sys.exit('could not bundle the decks:\n' + r.stderr[:2000])
    r = sp.run(['node', bundle, path], capture_output=True, text=True)
    if r.returncode:
        sys.exit('could not run the deck bundle:\n' + r.stderr[:2000])


def load_cards():
    path = arg('--cards')
    if not path:
        path = os.path.join(ROOT, 'node_modules', '.cache', 'open-at', 'cards.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        export_cards(path)
    return json.load(open(path))


# ── the papers ───────────────────────────────────────────────────────────────

class Corpus:
    def __init__(self, root):
        self.root = root.rstrip('/') + '/'
        self.docs = {}
        self.pages = {}

    def path(self, year, fid, deferred):
        fid = fid[:-4] if fid.lower().endswith('.pdf') else fid
        if fid.endswith('-deferred'):
            fid, deferred = fid[:-9], True
        for base in (['deferredexams'] if deferred else []) + ['exampapers', 'deferredexams', 'samplepapers']:
            p = f'{self.root}{base}/{year}/{fid}.pdf'
            if os.path.exists(p):
                return p
        return None

    def page(self, path, number):
        """Tokens of one page with their top and bottom as fractions of the page height."""
        key = (path, number)
        if key not in self.pages:
            if path not in self.docs:
                try:
                    self.docs[path] = fitz.open(path)
                except Exception:
                    self.docs[path] = None
            doc = self.docs[path]
            toks = []
            if doc is not None and 1 <= number <= doc.page_count:
                pg = doc[number - 1]
                h = pg.rect.height or 1
                for x0, y0, x1, y1, word, *_ in pg.get_text('words', sort=True):
                    for t in norm_tokens(word):
                        toks.append((t, max(0.0, y0 / h), min(1.0, y1 / h)))
            self.pages[key] = toks
        return self.pages[key]


def find(tokens, needle):
    """Every place the needle (a list of tokens) starts in the page's tokens."""
    if not needle:
        return []
    first, n, out = needle[0], len(needle), []
    words = [t[0] for t in tokens]
    for i in range(len(words) - n + 1):
        if words[i] == first and words[i:i + n] == needle:
            out.append(i)
    return out


def needles(text, size=7):
    """Windows of the text's first words to look for, most telling first."""
    toks = norm_tokens(text)
    out = []
    for start in (0, 4, 10):
        w = toks[start:start + size]
        if len(w) >= 4 and sum(len(t) for t in w) >= 14:
            out.append(w)
    return out


def group_of(card):
    """The numbered question a card belongs to: its citation without the year, the level and the part."""
    ref = card.get('questionRef') or ''
    ref = ref.split(' — ')[0]
    m = re.search(r'^(.*?\bQ(?:uestion)?\.?\s*\d+)', ref)
    if m:
        return m.group(1)
    return re.sub(r'(\([^)]*\))+\s*$', '', ref).strip()


def attachment(card):
    """The card's own attachment, when it is whole printed pages (the reader the question row opens)."""
    m = card.get('sourceMaterial')
    if isinstance(m, dict) and m.get('kind') in WHOLE and m.get('pages'):
        return m
    return None


def anchors():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'public', 'paper-anchors', '*', '*.json')):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        year = os.path.basename(os.path.dirname(f))
        out[(year, (d.get('paperFileid') or '').replace('.pdf', ''))] = {str(q.get('n')): q for q in d.get('q', [])}
    return out


def extent(tokens, start, text_tokens):
    """Follow the card's words down the page from where they start; return the index of the last one found.
    A few stray tokens on either side (a mark printed in the margin, a line number) are stepped over."""
    i, k, last, n = start, 0, start, len(tokens)
    while i < n and k < len(text_tokens):
        if tokens[i][0] == text_tokens[k]:
            last = i; i += 1; k += 1
            continue
        step = next((d for d in range(1, 5) if i + d < n and tokens[i + d][0] == text_tokens[k]), None)
        if step:
            i += step
            continue
        step = next((d for d in range(1, 5) if k + d < len(text_tokens) and tokens[i][0] == text_tokens[k + d]), None)
        if step:
            k += step
            continue
        break
    return last


FILLER = re.compile(r'^(\d+|marks?|page|of|leathanach|lch|p|pp|[a-z])$')


def main():
    corpus = Corpus(arg('--corpus', os.path.expanduser('~/Documents/Nextstepuni-Launch-/paper-trail-corpus')))
    only = set((arg('--subjects') or '').split(',')) - {''}
    cards = [c for c in load_cards() if not only or c['_subject'] in only]
    A = anchors()
    # 1. where every card's own words (its stem, then its question) sit on each attached page
    rec = {}
    spans = collections.defaultdict(list)   # (pdf, page) -> [(group, card id, first token, last token)]
    stats = collections.Counter()
    for c in cards:
        m = attachment(c)
        if not m:
            continue
        stats['cards with whole pages'] += 1
        if m.get('regions'):
            stats['boxed already'] += 1
            continue
        deferred = 'deferred' in c['id'] or 'eferred' in (c.get('questionRef') or '')
        own_paper = not m.get('sourceFileid') or m['sourceFileid'].replace('.pdf', '') == (c.get('paperFileid') or '').replace('.pdf', '')
        pdf = corpus.path(m.get('sourceYear') or c.get('year'), m.get('sourceFileid') or c.get('paperFileid') or '', deferred)
        r = {'card': c, 'm': m, 'pdf': pdf, 'own_paper': own_paper, 'group': group_of(c), 'own': {}}
        rec[c['id']] = r
        if not pdf:
            stats['paper not in the corpus'] += 1
            continue
        for text in (c.get('stem'), c.get('questionText')):
            all_toks = norm_tokens(text)
            for nd in needles(text):
                hit = False
                for p in m['pages']:
                    toks = corpus.page(pdf, p)
                    at = find(toks, nd)
                    if len(at) == 1:          # found once: a line found twice on a page says nothing about where
                        offset = next(i for i in range(len(all_toks)) if all_toks[i:i + len(nd)] == nd)
                        end = extent(toks, at[0], all_toks[offset:])
                        # A window further into the text was the one found (the opening words are symbols or a
                        # formula): step back the same number of words so the landing is the text's first line.
                        begin = max(0, at[0] - offset)
                        spans[(pdf, p)].append((r['group'], c['id'], begin, end))
                        r['own'][p] = min(r['own'].get(p, begin), begin)
                        hit = True
                    elif at:
                        stats['(a line found more than once on a page, not used)'] += 1
                if hit:
                    break
    # 2. the landing
    out = collections.defaultdict(dict)
    dump = []
    for cid, r in rec.items():
        c, m = r['card'], r['m']
        pages = m['pages']
        how, page, y, note = None, None, None, ''
        cover = pages[0] == 1 and r['own_paper'] and len(pages) > 1 and 1 not in r['own']
        first = pages[1] if cover else pages[0]
        if cover:
            how, page = 'cover', first
        # The opening page stays the first attached page (after a cover): earlier pages were attached on purpose.
        here = spans.get((r['pdf'], first), [])
        mine = [s for s in here if s[0] == r['group']]
        if mine and c['_subject'] in QUESTION_PAGES:
            toks = corpus.page(r['pdf'], first)
            start = min(s[2] for s in mine)                  # the first line of the card's own numbered question
            others = [s for s in here if s[0] != r['group'] and s[2] < start]
            stats['own question found on the opening page'] += 1
            if others:
                stats['  ... with another question printed above it'] += 1
                last_other = max(min(s[3], start - 1) for s in others)
                between = [i for i in range(last_other + 1, start) if not FILLER.match(toks[i][0])]
                qn = re.search(r'Q(?:uestion)?\.?\s*(\d+)', c.get('questionRef') or '')
                head = None
                if qn:   # the printed heading of the card's question, between the two
                    head = next((i for i in range(last_other + 1, start - 1)
                                 if toks[i][0] in ('question', 'ceist') and toks[i + 1][0] == qn.group(1)), None)
                land = head if head is not None else start
                if head is None and len(between) > 12:
                    stats['  ... held back: words no card accounts for sit above, and no heading'] += 1
                else:
                    top = toks[land][1] - LEAD
                    if top > MIN_Y:
                        how, page, y = 'words', first, round(top, 3)
                        note = 'heading' if head is not None else ''
                    else:
                        stats['  ... the question starts at the top of the page anyway'] += 1
        elif mine:
            stats['own question found, language or other passage subject (left as it is)'] += 1
        elif r['own']:
            stats['own words only on a later attached page'] += 1
        elif r['pdf']:
            stats['own words not found'] += 1
            qn = re.search(r'Q(?:uestion)?\.?\s*(\d+)', c.get('questionRef') or '')
            fid = (c.get('paperFileid') or '').replace('.pdf', '').replace('-deferred', '')
            paper = A.get((str(c.get('year')), fid), {}) if qn and r['own_paper'] else {}
            anc = paper.get(qn.group(1)) if qn else None
            if c['_subject'] in QUESTION_PAGES and anc and anc.get('pP') == first and anc.get('pY') and anc['pY'][0] > MIN_Y + LEAD:
                # the same test as for words: only when another question is printed above it on that page
                above = [q for n, q in paper.items() if n != qn.group(1) and q.get('pP') == first and q.get('pY') and q['pY'][0] < anc['pY'][0] - 0.02]
                if above:
                    how, page, y = 'anchor', first, round(anc['pY'][0] - 0.01, 3)
        if how:
            stats['entries: ' + how] += 1
            out[c['_subject']][cid] = [page] if y is None else [page, y]
        dump.append({'id': cid, 'subject': c['_subject'], 'kind': m.get('kind'), 'pages': pages, 'how': how, 'page': page, 'y': y, 'note': note,
                     'pdf': (r['pdf'] or '').replace(corpus.root, '')})
    for k in sorted(stats):
        print(f'{stats[k]:7}  {k}')
    by_sub = collections.Counter({s: len(d) for s, d in out.items()})
    print('entries by subject:', ', '.join(f'{s} {n}' for s, n in by_sub.most_common()))
    if arg('--dump'):
        json.dump(dump, open(arg('--dump'), 'w'), ensure_ascii=False)
    if '--write' in sys.argv or '--check' in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        files = {s + '.json': json.dumps(dict(sorted(out[s].items())), separators=(',', ':')) + '\n' for s in sorted(out)}
        # Cards whose first attached page is page 1 of their own paper and that still open there: page 1 holds
        # their own words (a paper with no cover), or it is the only page attached. Listed so the automatic check
        # can tell them from a card that would open on a cover.
        kept = sorted(cid for cid, r in rec.items() if r['m']['pages'][0] == 1 and r['own_paper'] and len(r['m']['pages']) > 1
                      and cid not in out.get(r['card']['_subject'], {}))
        files['_page-one-kept.json'] = json.dumps(kept, separators=(',', ':')) + '\n'
        lines = ['/**', ' * @license', ' * SPDX-License-Identifier: Apache-2.0', ' *',
                 ' * GENERATED by scripts/markbank/attach_open_at.py. Do not edit by hand.',
                 ' * One file per subject: card id to [PDF page] or [PDF page, height on the page (0 top, 1 foot)].',
                 ' */', '', 'export type OpenAtTable = Record<string, number[]>;', '',
                 'export const OPEN_AT_FILES: Record<string, () => Promise<{ default: OpenAtTable }>> = {']
        for s in sorted(out):
            lines.append(f"  '{s}': () => import('./{s}.json'),")
        lines += ['};', '']
        files['index.ts'] = '\n'.join(lines)
        bad = 0
        for name, text in files.items():
            path = os.path.join(OUT, name)
            if '--check' in sys.argv:
                if not os.path.exists(path) or open(path).read() != text:
                    print('DIFFERS:', path); bad += 1
            else:
                open(path, 'w').write(text)
        stale = [f for f in os.listdir(OUT) if f not in files]
        for f in stale:
            print('STALE (no longer produced):', os.path.join(OUT, f)); bad += 1
        if '--check' in sys.argv:
            sys.exit(1 if bad else 0)
        print('written:', len(files), 'files in', os.path.relpath(OUT, ROOT), '| entries', sum(len(d) for d in out.values()), '| page-one kept', len(kept))


if __name__ == '__main__':
    main()
