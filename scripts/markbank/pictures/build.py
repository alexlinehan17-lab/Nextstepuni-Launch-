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
     picture sheet: the source as it stands (an empty cut list).
A question of words only keeps its button. A card the wording check flags that gets nothing here is listed in the
report under "left", with its reason; test/markBankPicturesOnCard.test.ts pins that list.

Needs the paper corpus (paper-trail-corpus/) and PyMuPDF. MARKBANK_PICTURES_EXTRA names a second corpus folder for
papers the local corpus lacks; MARKBANK_PICTURES_CACHE keeps the page readings between runs.
"""
import argparse, collections, json, multiprocessing, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
OUT = os.path.join(ROOT, 'components', 'MarkBank', 'cards', 'pictures')
NET_HEIGHT = 0.62          # rule 2 stops here: a taller cut is a page to read, and stays behind its button
SHEET_MODES = ('sheet', 'pictures of the sheet', 'named picture', 'pictures of the attached page')
PREVIEW_OVER = 1_500_000   # a picture sheet in a file larger than this is drawn on the card from a light preview picture
PREVIEW_WIDTH = 1300
PREVIEWS = os.path.join(ROOT, 'public', 'exam-figures', 'markbank-sheets')
NET_NOVEL = 4              # rule 2 needs this many words or numbers in the figure that the card's own words lack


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
    """[(source index, regions | [] | None, info)]: a cut, 'as it stands', or None with info['fail']."""
    import geography_blocks, question_blocks, sheets
    made, done = [], set()
    if card['subjectId'] == 'geography':
        for index, regions, info in geography_blocks.cuts_for_card(card, fault):
            regions, beside = question_blocks.side_figures(info['path'], regions)      # a photograph set beside the parts follows whole
            info = question_blocks.measure(card, regions, info)
            if fault and not info['picture']:
                # The picture is printed after the last part, or the table two parts share: the general cutter's pull.
                other, other_info = question_blocks.cut_for(card, sources_of(card)[index], wants_picture=fault.get('kind') or 'picture')
                if other:
                    other_info = question_blocks.measure(card, other, other_info)
                    if other_info['picture'] and other_info['ask'] >= 0.6:
                        regions, info = other, other_info
            made.append((index, regions, info))
            done.add(index)
    for index, regions, info in question_blocks.cuts_for_card(card, fault):
        if index in done:
            continue
        if regions is None and fault and (index == 0 or not any(i.get('picture') for _, r, i in made if r)):
            # No question printed on it that could be found: a page of pictures, or a page whose few pictures are the card's.
            sheet = sheets.sheet_for(card, sources_of(card)[index]) or sheets.pictures_of_pages(card, sources_of(card)[index])
            if sheet:
                regions, info = sheet
        made.append((index, regions, info))
        done.add(index)
    if fault:
        for index, source in enumerate(sources_of(card)):               # an image file has no pages for the cutter to read
            if source and index not in done and not source.get('displayInline') and not source.get('regions') and not source.get('pages'):
                sheet = sheets.sheet_for(card, source)
                if sheet:
                    made.append((index, sheet[0], sheet[1]))
                    done.add(index)
    for index, source in enumerate(sources_of(card)):
        if source and index not in done and source.get('regions') and not source.get('displayInline') and source.get('kind') != 'marking-scheme':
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


def build_subject(job):
    subject, cards, faults, shown, dry = job
    cuts, index, out, modes, detail = [], {}, {}, collections.Counter(), {}
    previews, preview_index = [], {}
    left, unknown, doubt = {}, 0, {}
    for c in cards:
        c['subjectId'] = subject
        fault = faults.get(c['id'])
        flagged = bool(fault and fault['fault'] == 'button')
        try:
            made = cut_card(c, fault if flagged else None)
        except Exception as e:                              # one unreadable paper must not lose the subject
            made = [(0, None, dict(fail='cutter error: %s' % (str(e)[:80] or type(e).__name__)))]
        entry, reasons, rows = [], [], []
        for source_index, regions, info in made:
            row = dict(source=source_index, **{k: v for k, v in info.items() if k != 'path'})
            if info.get('path'):
                row['file'] = os.path.relpath(info['path'], ROOT)
            if regions is None:
                reasons.append(str(info.get('fail')))
                rows.append(row)
                continue
            light = {}
            source = sources_of(c)[source_index]
            sheet_file = info.get('path') or info.get('file_path')
            if flagged and info.get('mode') in SHEET_MODES and sheet_file and (
                    not sheet_file.lower().endswith('.pdf') or os.path.getsize(sheet_file) > PREVIEW_OVER):
                for page in (sorted({p for p, _ in regions}) if regions else (source.get('pages') or [1])):
                    key = (sheet_file, page)
                    if key not in preview_index:
                        preview_index[key] = len(previews)
                        previews.append(preview(subject, c, source, sheet_file, page, dry))
                    light[str(page)] = preview_index[key]
                row['preview'] = True
            if regions == []:
                if not flagged:
                    continue
                entry.append([source_index, []] + ([light] if light else []))
                modes[info['mode']] += 1
                rows.append(row)
                continue
            if not flagged and not (c['id'] not in shown and info.get('height', 0) <= NET_HEIGHT and (
                    info.get('names_picture') or (info.get('novel', 0) >= NET_NOVEL and info['novel'] >= 0.4 * info.get('figure_words', 0)))):
                continue
            ids = []
            for page, r in regions:
                key = (page, source_key(c, source_index)) + tuple(round(v, 4) for v in r)
                if key not in index:
                    index[key] = len(cuts)
                    cuts.append([page] + [round(v, 4) for v in r])
                ids.append(index[key])
            entry.append([source_index, ids] + ([light] if light else []))
            modes[('' if flagged else 'net: ') + info.get('mode', '?')] += 1
            row['regions'] = [[p] + list(r) for p, r in regions]
            row['net'] = not flagged
            rows.append(row)
        if entry:
            out[c['id']] = entry
            if flagged and fault.get('kind') in ('picture', 'table') and not any(
                    r.get('picture') or r.get('mode') in SHEET_MODES or r.get('mode') in ('as it stands', 'read off the paper') for r in rows if 'fail' not in r):
                doubt[c['id']] = fault.get('match') or ''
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
            'cuts': 'each is [PDF page, x0, y0, x1, y1] as fractions of the page from its top-left corner',
            'cards': 'card id -> [[source index (0 = sourceMaterial, 1.. = additionalSourceMaterials), [cut indexes], {PDF page: preview index}?]]; an empty list of cut indexes draws that source on the card as it stands',
            'previews': 'each is [path, width, height]: a light picture of one page of a heavy picture sheet, drawn on the card in place of the file itself',
            'cardCount': len(out), 'cutCount': len(cuts), 'previewCount': len(previews),
        },
        'cuts': cuts,
        'previews': previews,
        'cards': dict(sorted(out.items())),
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
    return subject, dict(cards=len(out), cuts=len(cuts), previews=[p[0] for p in previews], flagged=flagged_total, left=left, doubt=doubt, net_unknown=unknown,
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
    print('TOTAL on the card %d | flagged %d | left %d' % (sum(r['cards'] for r in report.values()),
          sum(r['flagged'] for r in report.values()), sum(len(r['left']) for r in report.values())))
    if a.report:
        json.dump(report, open(a.report, 'w'))


if __name__ == '__main__':
    main()
