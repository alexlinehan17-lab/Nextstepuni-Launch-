"""Checks the picture cuts against the printed papers themselves, and every attached page against the paper store.

    python3 scripts/markbank/pictures/verify.py [--runtime authored.json] [--report out.json]

It answers, for the whole bank, the three things the wording check cannot see:
  does not load    a card attaches a file the paper store does not hold, or a page past the file's last page;
  wrong page       a card's attached page did not hold what it points at, so its cut stands on another page
                   (these are repaired by the cut; the count says how many there were);
  a neighbour      a cut that holds the opening line of a question or part that is not the card's own;
  a turn-over line a cut that draws "This question continues on the next page." (page furniture, never on a card);
  a lead-in        an unlabelled lead-in on the wrong card: left out of the part it opens, or drawn on the part
                   before it (question_blocks.lead_in_above).
It writes scripts/markbank/pictures/verify-receipt.json, which names the cut files it read (by hash) so
test/markBankPicturesOnCard.test.ts can tell a check that was run on these files from one that was not. Cuts that
are flagged, looked at and right are listed with why in verify-reviewed.json.

Needs the paper corpus (paper-trail-corpus/) and PyMuPDF, like build.py.
"""
import argparse, atexit, collections, hashlib, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
OUT = os.path.join(ROOT, 'components', 'MarkBank', 'cards', 'pictures')
IMAGE_FILE = re.compile(r'\.(?:png|jpe?g|webp|gif)$', re.I)
QUESTION_PAGE = re.compile(r'question page|\b(?:english|irish) question\b|original question', re.I)


# A line inside a drawing that is a marker and nothing else ("(a)", "3.", "1.  2.", "(60)") is a label on the drawing.
# One that carries words ("7. Map Skills", "(i) Define ability.") is a question's heading or a part's sentence that
# the drawing's frame happens to enclose, and is read like any other line.
MARKER_TOKEN = re.compile(r'\(?\b[A-Za-z0-9]{1,4}\b[).]+')
A_WORD = re.compile(r'[^\W\d_]{3,}')


def bare_label(said):
    return not A_WORD.search(MARKER_TOKEN.sub(' ', said))


# "B (30 marks)" printed on a line of its own opens another section of the paper. A card whose reference names its
# section ("Topic 3 A Q5") must not hold the heading of a different one.
SECTION_HEADING = re.compile(r'^\s*(?:(?:Section|Part)\s+)?([A-E])\s*\(\s*\d+\s*marks\s*\)\s*$', re.I)
OWN_SECTION = re.compile(r'\b([A-E])\s+Q\d')


def ranged(ref):
    """'(i)–(iii)' and '(a)-(c)' written out as every label between, so each part of a card that covers several is its own."""
    def spell(m):
        a, b = m.group(1), m.group(2)
        if a in ROMAN and b in ROMAN and ROMAN.index(a) < ROMAN.index(b):
            run = ROMAN[ROMAN.index(a):ROMAN.index(b) + 1]
        elif len(a) == 1 and len(b) == 1 and a < b:
            run = [chr(c) for c in range(ord(a), ord(b) + 1)]
        else:
            return m.group(0)
        return ', '.join('(%s)' % x for x in run)
    return re.sub(r'\(([a-z]{1,4})\)\s*[–—-]\s*\(([a-z]{1,4})\)', spell, ref)


ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']


def sources_of(card):
    return [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])


def is_scheme(source):
    from layout import is_scheme as scheme
    return scheme(source)


def want_paths(question_ref):
    """The parts the card's reference names, as label paths. 'Q5A(iii)' is part (iii) of part A of question 5."""
    import question_blocks as qb
    ref = (question_ref or '').replace('Deferred sitting', '')
    dotted = re.search(r'\bQ\.?\s?(\d{1,2})([A-E])((?:\((?:[a-z]{1,4})\))*)', ref)
    if dotted and not re.match(r'\)', ref[dotted.end(2):]):
        return [[dotted.group(1), dotted.group(2)] + re.findall(r'\(([a-z]{1,4})\)', dotted.group(3))]
    return qb.ref_paths(ranged(ref))


def within(short, long):
    """Every label of `short` appears in `long`, in order."""
    it = iter(long)
    return all(any(x == y for y in it) for x in short)


def related(ev, want):
    """The printed line opens the card's own part, a head it sits under, or a part inside its own."""
    import question_blocks as qb
    have = qb.labels(ev['stack'])
    on_line = have[len(have) - len(ev['opened']):] if ev.get('opened') else have
    if within(on_line, want):
        return True                                        # its own marker, or one of the heads above it
    numbered = bool(ev['stack']) and ev['stack'][0][0] == 'number'
    if len(want) == 1 and not numbered:
        return True                                        # a whole-question card: a part with no number over it is its own
    return within(want if numbered else want[1:], have) and len(have) > len(on_line) - 1 and on_line != have[:1]


def neighbours_in(card, path, cuts):
    """The first line inside the cut that opens a question or part which is not the card's own, or None."""
    import question_blocks as qb
    from layout import page_layout
    from blocks import figures, figure_facts, content_lines, holes_of
    paths = want_paths(card.get('questionRef') or '')
    if not paths:
        return 'unread'
    own_section = OWN_SECTION.search(card.get('questionRef') or '')
    dotted = bool(re.search(r'\bQ\.?\s?\d{1,2}[A-E]\b(?!\))', card.get('questionRef') or ''))
    for page in sorted({c[0] for c in cuts}):
        L = page_layout(path, page)
        w, h = L['w'], L['h']
        # A page-sized cut is read too: on a question page it shows every question printed there.
        boxes = [(c[1] * w, c[2] * h, c[3] * w, c[4] * h) for c in cuts if c[0] == page]
        if not boxes:
            continue
        # A hole (a part of the box left blank, read off the paper by hand) is not drawn: what is printed there is not on the card.
        holes = [(hx0 * w, hy0 * h, hx1 * w, hy1 * h) for c in cuts if c[0] == page for hx0, hy0, hx1, hy1 in holes_of(c[1:])]
        shown = lambda x, y: not any(g[0] <= x <= g[2] and g[1] <= y <= g[3] for g in holes)
        if own_section:
            for line in content_lines(L):
                heading = SECTION_HEADING.match(line['text'].replace('\xa0', ' '))
                x, y = (line['x0'] + line['x1']) / 2, (line['y0'] + line['y1']) / 2
                if heading and heading.group(1).upper() != own_section.group(1) and shown(x, y) and any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes):
                    return 'page %d holds the heading "%s"' % (page, line['text'].replace('\xa0', ' ').strip()[:40])
        drawn = [f for f, fact in zip(figures(L), figure_facts(L)) if not fact['prose']]
        for ev in qb.events(path, [page], qb.number_column(path), dotted_letters=dotted):
            x, y = ev['x0'] + 2, (ev['y0'] + ev['y1']) / 2
            if not shown(x, y) or not any(b[0] - 2 <= x <= b[2] and b[1] <= y <= b[3] for b in boxes):
                continue
            said = re.sub(r'\s+', ' ', ev['text']).strip()
            if bare_label(said) and any(f[0] - 2 <= x <= f[2] + 2 and f[1] - 2 <= y <= f[3] + 2 for f in drawn):
                continue                                   # a bare label printed on a figure ("(a)"), not a part's sentence
            if not any(related(ev, want) for want in paths):
                return 'page %d holds "%s"' % (page, re.sub(r'\s+', ' ', ev['text']).strip()[:70])
    return None


def stray_furniture(path, cuts):
    """A line the paper prints for the candidate to turn over ("This question continues on the next page.") drawn
    on the card by the cut, or a piece of the cut that holds nothing but a marks total ("75 marks"), or None. The
    cutter reads the first as page furniture (blocks.is_footer) and drops the second (band_has_print)."""
    from layout import page_layout
    from blocks import CONTINUES, MARKS_TOTAL, print_in_piece
    for c in cuts:
        L = page_layout(path, c[0])
        drawn, pictured = print_in_piece(L, c[1:])
        for text in drawn:
            if CONTINUES.match(text):
                return 'page %d: "%s"' % (c[0], text[:60])
        if drawn and all(MARKS_TOTAL.match(text) for text in drawn) and not pictured:
            return 'page %d: a piece holding only "%s"' % (c[0], drawn[0][:30])
    return None


def lead_in_wrong(card, path, pages, cuts):
    """An unlabelled lead-in (question_blocks.lead_in_above) on the wrong card, or None: one printed directly above
    the card's own label that its cut leaves out, or one printed above the label that ends the card's part (the next
    part's) that its cut draws though the card's words do not carry it."""
    import question_blocks as qb
    from layout import page_layout
    from blocks import in_cut, recall
    paths = qb.ref_paths(card.get('questionRef') or '')
    if not paths or not pages:
        return None
    ev = qb.events(path, pages, qb.number_column(path), dotted_letters=bool(re.search(r'\bQ\.?\s?\d{1,2}[A-E]\b(?!\))', card.get('questionRef') or '')))
    own = next((i for i, e in enumerate(ev) if qb.path_matches(e['stack'], paths[0])), None)
    if own is None or len(ev[own]['stack']) < 2:
        return None
    final = own
    if len(paths) > 1:
        final = next((i for i in range(own, len(ev)) if qb.path_matches(ev[i]['stack'], paths[-1])), own)
    depth = min(len(ev[own]['stack']), len(ev[final]['stack']))
    stop = next((j for j in range(final + 1, len(ev)) if min(ev[j]['opened']) <= depth), None)
    typed = ' '.join(str(card.get(k) or '') for k in ('stem', 'questionText'))

    def drawn(k, lead):
        L = page_layout(path, ev[k]['page'])
        x, y = (ev[k]['x0'] + 12) / L['w'], (lead[1] + 8) / L['h']
        return any(c[0] == ev[k]['page'] and in_cut(c[1:], x, y) for c in cuts)
    lead = qb.lead_in_above(path, pages, ev, own)
    if lead and not drawn(own, lead):
        return 'leaves out its lead-in "%s"' % lead[3][:60]
    if stop is not None:
        lead = qb.lead_in_above(path, pages, ev, stop)
        if lead and (lead[0], lead[1]) > (ev[final]['order'], ev[final]['y1']) and drawn(stop, lead) and recall(lead[3], typed) < qb.LEAD_IN_KEEP:
            return 'draws the next part\'s lead-in "%s"' % lead[3][:60]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runtime'); ap.add_argument('--report')
    a = ap.parse_args()
    runtime = a.runtime
    if not runtime:
        tmp = tempfile.mkdtemp(prefix='markbank-pictures-')
        atexit.register(shutil.rmtree, tmp, ignore_errors=True)  # about 71 MB, read only by this run
        runtime = os.path.join(tmp, 'authored.json')
        subprocess.run(['node', os.path.join('scripts', 'markbank', 'pictures', 'dump-runtime.mjs'), runtime, 'authored'], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    import sheets
    from layout import corpus_path, page_count
    from choices import PAGE_CHOICES
    from own_regions import own_figure_cuts, same_cuts
    cards = {}
    for deck in json.load(open(runtime)):
        for c in deck['cards']:
            cards[c['id']] = dict(c, subjectId=deck['subjectId'])
    pages_of = {}

    def count(path):
        if path not in pages_of:
            pages_of[path] = page_count(path)
        return pages_of[path]

    # 1. Every attached page in the bank: is the file in the paper store, is the page in it?
    missing, attached = {}, 0
    for cid, card in cards.items():
        for source in sources_of(card):
            if not source or is_scheme(source) or not (source.get('sourceFileid') or card.get('paperFileid')):
                continue
            if source.get('kind') in ('supplementary-text', 'linked-reading'):
                continue                                   # typed-out readings, not a file
            attached += 1
            path = sheets.source_file(card, source)
            if not path or not os.path.exists(path):
                missing[cid] = 'the file %s (%s) is not in the paper store copy' % (source.get('sourceFileid') or card.get('paperFileid'), source.get('sourceYear') or card['year'])
            elif not IMAGE_FILE.search(path):
                n = count(path)
                bad = [p for p in source.get('pages') or [] if p < 1 or p > n]
                if bad:
                    missing[cid] = 'page %s of a file with %d pages' % (bad[0], n)

    # 2. Every cut: a page that exists, the card's own question and no other.
    files, neighbours, unreadable, unread = {}, {}, {}, 0
    furniture, lead_ins = {}, {}
    moved = collections.Counter()
    checked = author_cut = 0
    for name in sorted(f for f in os.listdir(OUT) if f.endswith('.json')):
        subject = name[:-5]
        raw = open(os.path.join(OUT, name), 'rb').read()
        files[subject] = hashlib.sha256(raw).hexdigest()[:16]
        data = json.loads(raw)
        for cid, entries in data['cards'].items():
            card = cards.get(cid)
            if not card:
                unreadable[cid] = 'no such card'
                continue
            for entry in entries:
                index, cut_indexes = entry[0], entry[1]
                source = sources_of(card)[index] if index >= 0 else dict(kind='source-question')
                path = sheets.source_file(card, source) if source else None
                if not path or not os.path.exists(path):
                    unreadable[cid] = 'its file is not in the paper store copy'
                    continue
                cuts = [data['cuts'][i] for i in cut_indexes]
                if IMAGE_FILE.search(path):
                    continue
                n = count(path)
                bad = [c[0] for c in cuts if c[0] < 1 or c[0] > n]
                if bad:
                    unreadable[cid] = 'page %s of a file with %d pages' % (bad[0], n)
                    continue
                if not cuts:
                    continue                               # the source as its author cut it, or one whole picture sheet
                if index >= 0 and not set(c[0] for c in cuts) <= set(source.get('pages') or []):
                    moved[subject] += 1
                if source.get('kind') == 'source-illustration' and not QUESTION_PAGE.search('%s %s' % (source.get('label'), source.get('title'))):
                    continue                               # a picture sheet: no question is printed on it
                checked += 1
                stray = stray_furniture(path, cuts)
                if stray:
                    furniture[cid] = stray
                if index >= 0 and same_cuts(cuts, own_figure_cuts(card, source)):
                    # The figures and tables its author cut to the question's own regions (build.py rule 4): its
                    # boundary is the author's, taken as written like a source the author cut and the build left as
                    # it stands. A numbered note in the figures ("(i) Stock on 31/12/2013 is €90,000.") is not a part.
                    author_cut += 1
                    continue
                if cid not in PAGE_CHOICES:                # a cut read off the paper by hand is taken as written
                    wrong = lead_in_wrong(card, path, sorted(set(source.get('pages') or []) | {c[0] for c in cuts}), cuts)
                    if wrong:
                        lead_ins[cid] = wrong
                found = neighbours_in(card, path, cuts)
                if found == 'unread':
                    unread += 1
                elif found:
                    neighbours[cid] = found
    receipt = dict(files=files, attached=dict(sources=attached, missing=missing), cuts=dict(checked=checked, reference_not_read=unread),
                   wrong_page_repaired=dict(sorted(moved.items())), neighbours=neighbours, unreadable=unreadable,
                   furniture=furniture, lead_ins=lead_ins)
    with open(os.path.join(HERE, 'verify-receipt.json'), 'w') as f:
        json.dump(receipt, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print('attached sources %d, not loadable %d | cuts checked %d (reference not read %d; as their author cut them %d) | wrong page repaired %d'
          ' | neighbour %d | unreadable %d | turn-over line %d | lead-in on the wrong card %d'
          % (attached, len(missing), checked, unread, author_cut, sum(moved.values()), len(neighbours), len(unreadable), len(furniture), len(lead_ins)))
    if a.report:
        json.dump(receipt, open(a.report, 'w'))


if __name__ == '__main__':
    main()
