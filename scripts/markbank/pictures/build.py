"""Builds the picture cuts the app draws on each card: components/MarkBank/cards/pictures/<subject>.json.

    python3 scripts/markbank/pictures/build.py [--runtime authored.json] [--faults faults.json]
        [--subject geography ...] [--report out.json] [--jobs 3] [--dry]

For every card with an attached printed page it measures, on the SEC paper itself, the card's own question (cut at
that question's boundary) and writes the cut. Nothing is typed or drawn; card ids, wording and marks are not touched.
The output files are generated: change a cutter and run this again, never edit them by hand.

What goes ON the card (Alex, 4 December 2026: what a question needs in order to be answered is visible on the card):
  1. the card's words point at something printed (the wording check, pointsAt.mjs) and its question is found on the
     attached page: the cut;
  2. the card's words do not say so, but its question as printed does, often in the head it shares with other
     parts: either the printed words name a picture ("The chart below shows…") and the cut holds one, or the cut
     holds a drawn table or diagram with words or numbers the card does not carry. The cut goes on the card when
     it is not most of a page and the card shows no picture of its own already;
  3. the card's words point at something printed and its source already has regions of its own, or is one whole
     picture sheet: the source as it stands (an empty cut list);
  4. the card's words do not say so, but its source is the figures and tables its question works from, and its author
     cut it to the question's own regions (own_regions.py: an Accounting part (b) that asks for advice "using
     relevant ratios" from the accounts printed above it): those regions, as the author cut them, when the card shows
     no picture of its own already. Codex's review of 24 Accounting cards, 10 December 2026 (finding 3ac98797).
A question of words only keeps its button. A card the wording check flags that gets nothing here is listed in the
report under "left", with its reason; test/markBankPicturesOnCard.test.ts pins that list.

Needs the paper corpus (paper-trail-corpus/) and PyMuPDF. MARKBANK_PICTURES_EXTRA names a second corpus folder for
papers the local corpus lacks; MARKBANK_PICTURES_CACHE keeps the page readings between runs.
"""
import argparse, atexit, collections, json, multiprocessing, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
from blocks import holes_of
from own_regions import own_figure_cuts, typed_for_print
OUT = os.path.join(ROOT, 'components', 'MarkBank', 'cards', 'pictures')
NET_HEIGHT = 0.62          # rule 2 stops here: a taller cut is a page to read, and stays behind its button
SHEET_MODES = ('sheet', 'pictures of the sheet', 'named picture', 'pictures of the attached page')
PREVIEW_OVER = 1_500_000   # a picture sheet in a file larger than this is drawn on the card from a light preview picture
PREVIEW_WIDTH = 1300
# A sheet printed as a picture, not a PDF: Junior Cycle Geography's 2023 map (JC005CLP003EV.jpg, 9 MB, 6987 px). Its
# card cuts it to the map's own frame, which only a light picture can draw (the image itself is drawn whole), so for
# these subjects it is drawn from one like a PDF sheet. Every other subject's picture sheets are left as they are.
IMAGE_SHEET_SUBJECTS = ('jc-geography',)


def image_sheet(subject, path):
    return subject in IMAGE_SHEET_SUBJECTS and bool(path) and path.lower().endswith(('.jpg', '.jpeg', '.png')) and os.path.exists(path)
PREVIEWS = os.path.join(ROOT, 'public', 'exam-figures', 'markbank-sheets')
NET_NOVEL = 4              # rule 2 needs this many words or numbers in the figure that the card's own words lack
OWN_FIGURES = 'its own figures and tables, as its author cut them'      # rule 4


STATEMENT = re.compile(r'\((?:i{1,3}|iv|v|vi{1,3}|ix|x)\)\([a-h]\)')


def node(script, *args):
    subprocess.run(['node', os.path.join('scripts', 'markbank', 'pictures', script)] + list(args), cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)


def sources_of(card):
    return [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])


def source_key(card, source_index):
    """Two sources of one card may be different documents: a cut belongs to its document as well as its page."""
    s = sources_of(card)[source_index]
    return (card['year'], s.get('sourceYear'), s.get('sourceFileid') or card.get('paperFileid'), 'Deferred' in card.get('questionRef', ''))


def cut_card(card, fault):
    """[(source index, regions | [] | None, info)]: a cut, 'as it stands', or None with info['fail'].

    Never for a source that comes from the marking scheme: nothing of the scheme is drawn before the reveal.
    """
    import geography_blocks, question_blocks, sheets
    from choices import PAGE_CHOICES
    from layout import is_scheme
    made, done = [], set()
    # A cut read off the paper by hand (page-choices.json) is taken as written: the Geography reader does not stand in for it.
    if card['subjectId'] == 'geography' and not (PAGE_CHOICES.get(card['id']) or {}).get('regions'):
        for index, regions, info in geography_blocks.cuts_for_card(card, fault):
            regions, beside = question_blocks.side_figures(info['path'], regions, several=question_blocks.names_several(card))      # a photograph set beside the parts follows whole
            info = question_blocks.measure(card, regions, info)
            # One printed part that holds several one-line statements, each its own card ("Q4(i)(c)"): the Geography
            # reader stops at the part, so the card would show its neighbours' statements; the general cutter reaches
            # the statement.
            statement = STATEMENT.search(card.get('questionRef') or '')
            if (fault and not info['picture']) or statement:
                # The picture is printed after the last part, or the table two parts share: the general cutter's pull.
                other, other_info = question_blocks.cut_for(card, sources_of(card)[index], wants_picture=(fault or {}).get('kind') or 'picture')
                if other:
                    other_info = question_blocks.measure(card, other, other_info)
                    if other_info['picture'] and other_info['ask'] >= 0.6:
                        regions, info = other, other_info
            made.append((index, regions, info))
            done.add(index)
    for index, regions, info in question_blocks.cuts_for_card(card, fault):
        if index in done:
            continue
        if regions is None and fault:
            source, sheet = sources_of(card)[index], None
            if sheets.is_picture_document(source):
                # A map or an aerial photograph beside a question page that has a picture of its own is still
                # something the question sends the student to: it goes on the card too.
                sheet = sheets.sheet_for(card, source)
            elif index == 0 or not any(i.get('picture') for _, r, i in made if r):
                # No question printed on it that could be found: a page of pictures, or a page whose few pictures are the card's.
                sheet = sheets.sheet_for(card, source) or sheets.pictures_of_pages(card, source)
            if sheet:
                regions, info = sheet
        made.append((index, regions, info))
        done.add(index)
    if fault:
        for index, source in enumerate(sources_of(card)):               # an image file has no pages for the cutter to read
            if source and index not in done and not is_scheme(source) and not source.get('displayInline') and not source.get('regions') and not source.get('pages'):
                sheet = sheets.sheet_for(card, source)
                if sheet:
                    made.append((index, sheet[0], sheet[1]))
                    done.add(index)
    for index, source in enumerate(sources_of(card)):
        if source and index not in done and source.get('regions') and not source.get('displayInline') and not is_scheme(source):
            made.append((index, [], dict(mode='as it stands')))
    return sorted(made, key=lambda m: m[0])


def preview(subject, card, source, path, page, dry):
    """[src, width, height] of the light picture of one sheet page, written under public/exam-figures/markbank-sheets."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    stem = os.path.splitext(os.path.basename(path))[0]
    year = str(source.get('sourceYear') or card['year']) + ('-deferred' if 'Deferred' in (card.get('questionRef') or '') else '')
    rel = '%s/%s-%s-p%d.webp' % (subject, year, stem, page)
    out = os.path.join(PREVIEWS, rel)
    if os.path.exists(out):
        with Image.open(out) as im:
            return ['/exam-figures/markbank-sheets/' + rel, im.width, im.height]
    if path.lower().endswith('.pdf'):
        import fitz
        doc = fitz.open(path)
        pg = doc[page - 1]
        scale = PREVIEW_WIDTH / pg.rect.width
        pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        doc.close()
    else:
        im = Image.open(path).convert('RGB')
        if im.width > PREVIEW_WIDTH:
            im = im.resize((PREVIEW_WIDTH, round(im.height * PREVIEW_WIDTH / im.width)), Image.LANCZOS)
    if not dry:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.save(out, 'WEBP', quality=60, method=6)
    return ['/exam-figures/markbank-sheets/' + rel, im.width, im.height]


def find_printed_question(card, fault):
    """For a card that attached nothing: its question in its own paper. (regions, info) or (None, reason).

    The page is found by the card's own words, the part by its reference, and the cut is kept only when it holds
    the figure the words point at: a card that says "sketch a diagram" has none to show.
    """
    import question_blocks
    from layout import corpus_path, page_count, page_layout
    from blocks import content_lines, recall
    if not card.get('paperFileid'):
        return None, 'the card names no paper'
    path = corpus_path(card['year'], card['paperFileid'], 'Deferred' in (card.get('questionRef') or ''), False)
    if not path or not os.path.exists(path) or not path.lower().endswith('.pdf'):
        return None, 'the paper is not in the corpus'
    from choices import PAGE_CHOICES
    choice = PAGE_CHOICES.get(card['id']) or {}
    if choice.get('regions'):                              # read off the paper by hand
        regions = [(r[0], list(r[1:])) for r in choice['regions']]
        info = question_blocks.measure(card, regions, dict(path=path, mode='printed question added: read off the paper', own=choice['why'][:60]))
        return regions, info
    scored = []
    for p in range(1, page_count(path) + 1):
        text = ' '.join(l['text'] for l in content_lines(page_layout(path, p)))
        score = recall(card.get('questionText') or '', text) + 0.5 * recall((card.get('stem') or '')[:400], text)
        scored.append((score, p))
    reason = 'its question was not found in the paper'
    for score, p in sorted(scored, reverse=True)[:3]:
        if score < 0.75:
            break
        regions, info = question_blocks.cut_for(card, dict(pages=[p]), wants_picture=fault.get('kind') or 'picture')
        if not regions:
            reason = 'its part was not found on the page that holds its words (%s)' % info
            continue
        info = question_blocks.measure(card, regions, info)
        if info['ask'] < 0.6:
            reason = 'its part was not found on the page that holds its words'
            continue
        if not info['picture']:
            reason = 'the printed question holds no picture or table'
            continue
        info['mode'] = 'printed question added: ' + info['mode']
        return regions, info
    return None, reason


# Words a card may retell that the printed page need not hold ("Read the infographic in the question paper").
RETELLING = frozenset("""paper papers question questions this that these those part parts printed print blank blanks task
    practice above below following shown shows show using write draw answer answers from with then your their there here
    page pages section read space provided boxes tick circle match statement statements columns rows list word words note
    only both each every which what when where give gives name state explain describe identify study look examine refer
    referring label labelled diagram figure image picture photo photograph graph chart extract text exam choice table
    box""".split())


def words_of(text):
    import unicodedata
    t = unicodedata.normalize('NFKC', text or '').lower().replace('\u2019', "'").replace('\u2018', "'")
    return {w for w in re.findall(r'[^\W_]+', t) if len(w) >= 4 and not w.isdigit()}   # an answer line's underscores are not part of a word


def printed_words(card, pieces, typed=('questionText', 'stem')):
    """The card's cut prints every word the card types (its lead-in and its question), bar retelling words: the
    printed extract then stands in place of the typed words (Alex, 4 December 2026: "just the pic is perfect").
    pieces: [(PDF path, [[page, x0, y0, x1, y1, holes?], ...])]. A word counts only when it is printed inside a cut,
    and not in one of its holes. typed: the card's fields whose words must be printed (own_regions.typed_for_print
    leaves out a stem that is only the card's title)."""
    if not pieces or card.get('audioMaterial') or card.get('questionChoices'):
        return False                                       # the typed words carry a recording's parts or the choices
    import fitz
    from blocks import in_cut
    got = set()
    for path, cuts in pieces:
        doc = fitz.open(path)
        for cut in cuts:
            pg = doc[cut[0] - 1]
            w, h = pg.rect.width, pg.rect.height
            for word in pg.get_text('words'):
                cx, cy = (word[0] + word[2]) / 2 / w, (word[1] + word[3]) / 2 / h
                if in_cut(cut[1:], cx, cy):
                    got |= words_of(word[4])
        doc.close()
    want = set().union(*(words_of(card.get(field)) for field in typed))
    missing = want - got - RETELLING
    if not (want & got) or not missing:
        return bool(want & got)
    # A hand-measured, complete question can also contain words inside a picture
    # or a broken PDF text layer. Accept only the exact difference checked against
    # this card's print. A different set of missing words keeps the typed question.
    from choices import PAGE_CHOICES
    choice = PAGE_CHOICES.get(card.get('id')) or {}
    return (len(pieces) == 1 and pieces[0][1] == choice.get('regions')
            and not choice.get('contextOnly') and sorted(missing) == choice.get('retellings'))



def clear_turn_over(path, regions):
    """A cut the rules made that still holds a line printed for the candidate to turn over ("This question continues on
    the next page."): a cut run to the foot of a page by a frame drawn round it. The cut ends above the line when
    nothing is printed under it in the cut (a frame's sides may run on); otherwise the line is left blank."""
    from layout import page_layout
    from blocks import CONTINUES, content_lines, figures
    out = []
    for p, r in regions:
        L = page_layout(path, p)
        w, h = L['w'], L['h']
        r = list(r)
        for l in L['lines']:
            cx, cy = (l['x0'] + l['x1']) / 2 / w, (l['y0'] + l['y1']) / 2 / h
            if not (CONTINUES.match(' '.join(l['text'].split())) and r[0] <= cx <= r[2] and r[1] <= cy <= r[3]):
                continue
            inside = lambda b: b[0] >= r[0] * w - 2 and b[2] <= r[2] * w + 2 and b[1] > l['y1'] - 1 and b[3] <= r[3] * h + 2
            under = [m for m in content_lines(L) if inside((m['x0'], m['y0'], m['x1'], m['y1']))] + \
                    [b for b in list(L['images']) + list(figures(L)) if inside(b)]
            if not under:
                r[3] = min(r[3], round((l['y0'] - 2) / h, 4))
            else:
                hole = [round(max(r[0], (l['x0'] - 2) / w), 4), round(max(r[1], (l['y0'] - 1.5) / h), 4),
                        round(min(r[2], (l['x1'] + 2) / w), 4), round(min(r[3], (l['y1'] + 1.5) / h), 4)]
                r = r[:4] + [holes_of(r) + [hole]]
        out.append((p, r))
    return out


def drop_marks_strips(path, regions):
    """A piece of a cut the rules made that holds nothing but a marks total ("[10 marks]") and no picture: left out.
    Each cutter cuts such a strip when the total stands apart under the last part (Alex, 7 December 2026: "yes to
    removing the thin 75 marks")."""
    from layout import page_layout
    from blocks import MARKS_TOTAL, print_in_piece
    kept = []
    for p, r in regions:
        lines, pictured = print_in_piece(page_layout(path, p), r)
        if lines and all(MARKS_TOTAL.match(t) for t in lines) and not pictured:
            continue
        kept.append((p, r))
    return kept or regions


def area(r):
    return max(0, r[2] - r[0]) * max(0, r[3] - r[1])


def inside(r, s):
    """Most of piece r (four fifths) lies within piece s."""
    ix = max(0, min(r[2], s[2]) - max(r[0], s[0]))
    iy = max(0, min(r[3], s[3]) - max(r[1], s[1]))
    return area(r) > 0 and ix * iy >= 0.8 * area(r)


def build_subject(job):
    import sheets, verify
    from choices import PAGE_CHOICES
    from layout import is_scheme
    subject, cards, faults, shown, dry = job
    cuts, index, out, modes, detail = [], {}, {}, collections.Counter(), {}
    previews, preview_index = [], {}
    left, unknown, doubt, nothing_left = {}, 0, {}, {}
    words_on_print = []
    for c in cards:
        c['subjectId'] = subject
        fault = faults.get(c['id'])
        flagged = bool(fault and fault['fault'] == 'button')
        # A reviewed cut can name a figure that the wording detector missed.
        # With no question source to attach it to, use the card's own paper.
        choice = PAGE_CHOICES.get(c['id']) or {}
        hand = choice.get('regions')
        nothing = bool(fault and fault['fault'] == 'nothing') or (
            bool(hand) and not any(s and not is_scheme(s) for s in sources_of(c)))
        try:
            if nothing:
                regions, info = find_printed_question(c, fault)
                made = [(-1, regions, info if regions else dict(fail=info))]
                flagged = bool(fault)
            else:
                made = cut_card(c, fault if flagged else None)
        except Exception as e:                              # one unreadable paper must not lose the subject
            made = [(0, None, dict(fail='cutter error: %s' % (str(e)[:80] or type(e).__name__)))]
        entry, reasons, rows, pieces = [], [], [], []
        own_figures = False
        for source_index, regions, info in made:
            row = dict(source=source_index, **{k: v for k, v in info.items() if k != 'path'})
            if info.get('path'):
                row['file'] = os.path.relpath(info['path'], ROOT)
            if regions is None:
                reasons.append(str(info.get('fail')))
                rows.append(row)
                continue
            light = {}
            source = sources_of(c)[source_index] if source_index >= 0 else {}
            sheet_file = info.get('path') or info.get('file_path')
            if regions == [] and not sheet_file and source:
                sheet_file = sheets.source_file(c, source)        # as it stands: the author's own regions on the attached pages
            pdf = bool(sheet_file) and sheet_file.lower().endswith('.pdf') and os.path.exists(sheet_file)

            def make_light():
                for page in (sorted({p for p, _ in regions}) if regions else (source.get('pages') or [1])):
                    key = (sheet_file, page)
                    if key not in preview_index:
                        preview_index[key] = len(previews)
                        previews.append(preview(subject, c, source, sheet_file, page, dry))
                    light[str(page)] = preview_index[key]
                row['preview'] = True
            if flagged and info.get('mode') in SHEET_MODES and sheet_file and (not pdf or os.path.getsize(sheet_file) > PREVIEW_OVER):
                make_light()
            own = None
            if regions == [] and not flagged and source_index >= 0 and pdf:
                # Rule 4: the figures and tables the question works from, cut by its author to the question's own
                # regions. They are written out as cuts so that they are drawn from light pictures like every other
                # cut, and so that the printed-word check reads them.
                own = own_figure_cuts(c, source, shown)
                if own:
                    regions, info = own, dict(info, mode=OWN_FIGURES)
                    row['mode'] = OWN_FIGURES
                    own_figures = True
            if regions == []:
                if not flagged:
                    continue
                if (pdf or image_sheet(subject, sheet_file)) and not light:
                    make_light()
                entry.append([source_index, []] + ([light] if light else []))
                modes[info['mode']] += 1
                rows.append(row)
                continue
            # Read off the paper by hand, or cut by the source's author: always made, as written.
            chosen = bool((PAGE_CHOICES.get(c['id']) or {}).get('regions')) or bool(own)
            if pdf and not chosen:
                regions = drop_marks_strips(sheet_file, clear_turn_over(sheet_file, regions))
            if not flagged and not chosen and not (c['id'] not in shown and info.get('height', 0) <= NET_HEIGHT and (
                    info.get('names_picture') or (info.get('novel', 0) >= NET_NOVEL and info['novel'] >= 0.4 * info.get('figure_words', 0)))):
                continue
            if not flagged and not own and info.get('path') and c['id'] not in PAGE_CHOICES and verify.neighbours_in(c, info['path'], [[p] + list(r) for p, r in regions]):
                # The card's words do not point at a picture, so this cut is an extra. It is made only when it is
                # clean: one that would show a neighbouring part (a row of a table of statements, a part printed
                # inside the frame of the picture above it) is left out, and the card stays as it was.
                modes['net left out: holds a neighbouring part'] += 1
                continue
            # A piece that lies inside another piece of the same cut would be drawn twice: it is left out.
            regions = [(p, r) for i, (p, r) in enumerate(regions) if not any(
                j != i and q == p and inside(r, s) and (area(s) > area(r) or (area(s) == area(r) and j < i)) for j, (q, s) in enumerate(regions))]
            if pdf and not light:
                # Every printed page drawn on a card is drawn from a light picture of that page, so a card never waits
                # for the whole paper (median 2 MB, up to 15 MB): on a slow connection the starting card's picture took
                # 18 s from the paper and well under a second from its light picture. The paper itself still opens
                # from Enlarge printed pages (Alex, 4 December 2026: "All pages").
                make_light()
            ids = []
            for page, r in regions:
                box = [round(v, 4) for v in r[:4]]
                holes = [[round(v, 4) for v in h] for h in holes_of(r)]     # a cut read off the paper by hand may leave parts blank
                key = (page, source_key(c, source_index) if source_index >= 0 else (c['year'], c.get('paperFileid'), 'Deferred' in c.get('questionRef', ''))) + tuple(box) + (json.dumps(holes),)
                if key not in index:
                    index[key] = len(cuts)
                    cuts.append([page] + box + ([holes] if holes else []))
                ids.append(index[key])
            entry.append([source_index, ids] + ([light] if light else []))
            modes[('' if flagged else 'net: ') + info.get('mode', '?')] += 1
            row['regions'] = [[p] + list(r) for p, r in regions]
            row['net'] = not flagged
            if pdf:
                pieces.append((sheet_file, row['regions']))
            rows.append(row)
        if entry:
            out[c['id']] = entry
            # A passage can share all the words of a short question without printing the question.
            if not choice.get('contextOnly') and printed_words(c, pieces, typed_for_print(c) if own_figures else ('questionText', 'stem')):
                words_on_print.append(c['id'])
            if flagged and fault.get('kind') in ('picture', 'table') and not any(
                    r.get('picture') or r.get('mode') in SHEET_MODES or r.get('mode') in ('as it stands', 'read off the paper', 'printed question added: read off the paper') for r in rows if 'fail' not in r):
                doubt[c['id']] = fault.get('match') or ''
        elif nothing:
            nothing_left[c['id']] = '; '.join(sorted(set(reasons)))
        elif flagged:
            left[c['id']] = '; '.join(sorted(set(reasons))) or 'no printed page is attached that could be cut'
        elif reasons:
            unknown += 1
        if rows and (entry or flagged):
            detail[c['id']] = dict(ref=c.get('questionRef'), text=(c.get('questionText') or '')[:240], points=(fault or {}).get('match'),
                                   kind=(fault or {}).get('kind'), flagged=flagged, entries=rows)
    body = {
        'meta': {
            'what': 'Picture cuts: the part of each card\'s attached printed page that is drawn on the card. Generated; do not edit.',
            'generatedBy': 'scripts/markbank/pictures/build.py',
            'cuts': 'each is [PDF page, x0, y0, x1, y1] as fractions of the page from its top-left corner, and for a few cuts read off the paper by hand a sixth item, [[x0, y0, x1, y1], ...]: parts of the box left blank because the print there belongs to another part',
            'cards': 'card id -> [[source index (0 = sourceMaterial, 1.. = additionalSourceMaterials, -1 = the printed question added to a card that attached nothing), [cut indexes], {PDF page: preview index}?]]; an empty list of cut indexes draws that source on the card as it stands',
            'previews': 'each is [path, width, height]: a light picture of one page, drawn on the card in place of the paper itself',
            'printedWords': 'cards whose cut prints every word the card types: the printed extract stands in place of the typed words',
            'cardCount': len(out), 'cutCount': len(cuts), 'previewCount': len(previews),
        },
        'cuts': cuts,
        'previews': previews,
        'cards': dict(sorted(out.items())),
        'printedWords': sorted(words_on_print),
    }
    path = os.path.join(OUT, subject + '.json')
    if not dry:
        # a light picture no card points at any more is removed with the cut that used it
        folder, kept = os.path.join(PREVIEWS, subject), {os.path.basename(p[0]) for p in previews}
        for name in (os.listdir(folder) if os.path.isdir(folder) else []):
            if name not in kept:
                os.remove(os.path.join(folder, name))
        if out:
            os.makedirs(OUT, exist_ok=True)
            with open(path, 'w') as f:
                json.dump(body, f, separators=(',', ':'), ensure_ascii=False)
                f.write('\n')
        elif os.path.exists(path):
            os.remove(path)
    flagged_total = sum(1 for c in cards if (faults.get(c['id']) or {}).get('fault') == 'button')
    return subject, dict(cards=len(out), cuts=len(cuts), previews=[p[0] for p in previews], flagged=flagged_total, left=left, doubt=doubt, nothing_left=nothing_left, net_unknown=unknown,
                         modes=dict(modes), detail=detail)


def write_registry():
    """cards/pictures/index.ts: one loader per subject file, so a subject's cuts load with its deck and no other."""
    subjects = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json'))
    lines = ['// Generated by scripts/markbank/pictures/build.py with the files it lists. Do not edit.',
             'export const PICTURE_CUT_FILES: Record<string, () => Promise<{ default: unknown }>> = {']
    lines += ["  '%s': () => import('./%s.json')," % (s, s) for s in subjects]
    lines += ['};', '']
    with open(os.path.join(OUT, 'index.ts'), 'w') as f:
        f.write('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runtime'); ap.add_argument('--faults'); ap.add_argument('--report')
    ap.add_argument('--subject', nargs='*'); ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix='markbank-pictures-')
    # The dump is about 71 MB and nothing reads it after this run: 107 left behind filled 7 GB (23 Dec 2026).
    atexit.register(shutil.rmtree, tmp, ignore_errors=True)
    runtime = a.runtime or os.path.join(tmp, 'authored.json')
    if not a.runtime:
        node('dump-runtime.mjs', runtime, 'authored')
    faults_path = a.faults or os.path.join(tmp, 'faults.json')
    if not a.faults:
        node('measure.mjs', runtime, '--out', faults_path)
    measured = json.load(open(faults_path))
    faults = {r['id']: r for r in measured['rows']}
    shown_all = set(measured['shown'])
    by_subject = collections.defaultdict(list)
    for d in json.load(open(runtime)):
        by_subject[d['subjectId']].extend(d['cards'])
    jobs = [(s, cards, {c['id']: faults[c['id']] for c in cards if c['id'] in faults}, {c['id'] for c in cards if c['id'] in shown_all}, a.dry)
            for s, cards in sorted(by_subject.items(), key=lambda kv: -len(kv[1])) if not a.subject or s in a.subject]
    report = {}
    with multiprocessing.Pool(max(1, a.jobs), maxtasksperchild=1) as pool:
        for subject, r in pool.imap_unordered(build_subject, jobs):
            report[subject] = r
            if r['cards'] or r['left']:
                print('%-26s on the card %5d (flagged %5d, left %4d; not flagged, question not found %5d)  %s'
                      % (subject, r['cards'], r['flagged'], len(r['left']), r['net_unknown'], r['modes']), flush=True)
    if not a.dry:
        write_registry()
        # The receipt: what each file's cuts were measured from (receipt.mjs; the automatic check reads it).
        node('receipt.mjs', '--stamp', runtime, *sorted(report))
    print('TOTAL on the card %d | flagged %d | left %d' % (sum(r['cards'] for r in report.values()),
          sum(r['flagged'] for r in report.values()), sum(len(r['left']) for r in report.values())))
    if a.report:
        json.dump(report, open(a.report, 'w'))


if __name__ == '__main__':
    main()
