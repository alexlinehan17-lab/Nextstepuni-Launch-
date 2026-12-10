"""Page layout read from the SEC PDF itself: text lines, pictures and drawn graphics, each with its place on the page.

Used by the card-picture tools (scripts/markbank/pictures/) to find a question's own block on a printed page.
Nothing here types or redraws exam content: it only measures where the paper's own print sits.
"""
import functools, gzip, hashlib, json, os, re, subprocess, sys, tempfile
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CORPUS = os.path.join(ROOT, 'paper-trail-corpus')
IMAGE = re.compile(r'\.(?:jpe?g|png)$', re.I)


def corpus_path(year, fileid, deferred=False, scheme=False):
    """The harvested copy of the document the app serves for (year, fileid)."""
    name = fileid if (fileid.lower().endswith('.pdf') or IMAGE.search(fileid)) else fileid + '.pdf'
    deferred = deferred or name.replace('.pdf', '').endswith('-deferred')
    name = name.replace('-deferred', '')
    folder = ('deferredmarkingschemes' if scheme else 'deferredexams') if deferred else ('markingschemes' if scheme else 'exampapers')
    path = os.path.join(CORPUS, folder, str(year), name)
    # A few sheets the app serves are not in the harvested corpus (Art 2015-2017 illustration sheets, the 2024 and
    # 2025 Geography map PDFs): MARKBANK_PICTURES_EXTRA names a second folder, laid out the same way, to look in.
    extra = os.environ.get('MARKBANK_PICTURES_EXTRA')
    if extra and not os.path.exists(path) and os.path.exists(os.path.join(extra, folder, str(year), name)):
        return os.path.join(extra, folder, str(year), name)
    return path


def is_scheme(source):
    """A source that comes from the marking scheme. It is the answer: no cut of it is ever made for the card's face."""
    return bool(source) and (source.get('documentKind') == 'scheme' or source.get('kind') in ('marking-scheme', 'source-scheme'))


def open_doc(path):
    """The PDF itself, for drawing a cut (render.py). Measuring goes through page_layout, which never opens it here."""
    return fitz.open(path)


CACHE = os.environ.get('MARKBANK_PICTURES_CACHE') or os.path.join(tempfile.gettempdir(), 'markbank-pictures-layout')


def _cache_file(path):
    st = os.stat(path)
    key = hashlib.sha1(('%s|%d|%d|v6' % (os.path.realpath(path), st.st_size, int(st.st_mtime))).encode()).hexdigest()
    return os.path.join(CACHE, key + '.json.gz')


@functools.lru_cache(maxsize=160)
def _doc_layouts(path):
    """Every page of one document, read once in a process of its own and kept on disk.

    MuPDF 1.26 now and then corrupts its heap while reading text from these papers and takes the whole process down
    (a trap inside fz_show_glyph_aux, seen 4 December 2026). Reading one document per short-lived process and
    trying again when it dies keeps one bad read from killing a run over thousands of cards.
    """
    out = _cache_file(path)
    if not os.path.exists(out):
        os.makedirs(CACHE, exist_ok=True)
        for attempt in range(6):
            done = subprocess.run([sys.executable, os.path.abspath(__file__), '--extract', path, out + '.part'], capture_output=True)
            if done.returncode == 0 and os.path.exists(out + '.part'):
                os.replace(out + '.part', out)
                break
        else:
            raise RuntimeError('could not read %s after 6 tries: %s' % (path, done.stderr.decode()[-300:]))
    with gzip.open(out, 'rt') as f:
        return json.load(f)


def page_count(path):
    return len(_doc_layouts(path))


def _key(line, h):
    return (re.sub(r'\s+', ' ', re.sub(r'\d+', '#', line['text'].strip().lower())), round(line['y0'] / h, 2))


@functools.lru_cache(maxsize=160)
def furniture(path):
    """Running headers and footers: the same words (numbers aside) at the same height on many pages."""
    pages = _doc_layouts(path)
    n = len(pages)
    seen = {}
    for i, L in enumerate(pages):
        for l in L['lines']:
            if l['y0'] > L['h'] * 0.9 or l['y1'] < L['h'] * 0.085:
                seen.setdefault(_key(l, L['h']), set()).add(i)
    need = max(3, int(n * 0.4))
    return frozenset(k for k, where in seen.items() if len(where) >= need)


# Some papers' fonts hand back one odd letter for a joined pair: "QuesƟon 6(a)" hid a question's heading from the
# reader, so the cut for Question 5 ran on into Question 6.
LIGATURES = {'Ɵ': 'ti', 'Ʃ': 'tt', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}


def page_layout(path, pageno):
    """One-based page. dict(w, h, lines, images, drawings) in PDF points; each line says if it is a running header or footer."""
    L = _doc_layouts(path)[pageno - 1]
    if 'marked' not in L:
        f = furniture(path)
        for l in L['lines']:
            l['furniture'] = _key(l, L['h']) in f
            if any(ch in l['text'] for ch in LIGATURES):
                l['text'] = ''.join(LIGATURES.get(ch, ch) for ch in l['text'])
        L['marked'] = True
    return L


def _light_grey(drawing):
    for key in ('fill', 'color'):
        c = drawing.get(key)
        if c and len(c) == 3 and min(c) >= 0.55 and max(c) - min(c) < 0.05 and min(c) < 0.999:
            return True
    return False


def _white(colour):
    return colour is not None and len(colour) > 0 and min(colour) >= 0.995


def _invisible(drawing):
    """Nothing of it prints: a white fill with no stroke (the background of a table's row), or no paint at all.

    Papers made in a word processor lay such rectangles under every row of a two-column list. Counted as drawings
    they turned a column of plain words into a "figure", which then carried the next question's first line.
    """
    kind = drawing.get('type') or ''
    fill, stroke = drawing.get('fill'), drawing.get('color')
    fills = 'f' in kind and fill is not None and (drawing.get('fill_opacity') is None or drawing['fill_opacity'] > 0.02)
    strokes = 's' in kind and stroke is not None and (drawing.get('stroke_opacity') is None or drawing['stroke_opacity'] > 0.02)
    return not ((fills and not _white(fill)) or (strokes and not _white(stroke)))


def _boxy(drawing):
    for item in drawing.get('items', []):
        if item[0] == 're':
            continue
        if item[0] == 'l' and (abs(item[1].x - item[2].x) < 0.6 or abs(item[1].y - item[2].y) < 0.6):
            continue
        return False
    return True


def _read_page(doc, pageno):
    page = doc[pageno - 1]
    rect = page.rect
    lines = []
    data = page.get_text('dict')
    for block in data.get('blocks', []):
        if block.get('type') != 0:
            continue
        for line in block.get('lines', []):
            spans = [s for s in line.get('spans', []) if s.get('text', '').strip()]
            if not spans:
                continue
            text = ''.join(s['text'] for s in line['spans']).strip()
            x0 = min(s['bbox'][0] for s in spans); y0 = min(s['bbox'][1] for s in spans)
            x1 = max(s['bbox'][2] for s in spans); y1 = max(s['bbox'][3] for s in spans)
            size = max(s['size'] for s in spans)
            bold = any('Bold' in s.get('font', '') or (s.get('flags', 0) & 16) for s in spans)
            lines.append(dict(x0=x0, y0=y0, x1=x1, y1=y1, text=text, size=size, bold=bold))
    # Merge fragments that share a baseline into one visual line (the PDF often splits "1." from its title).
    lines.sort(key=lambda l: (round(l['y0'] / 3), l['x0']))
    merged = []
    for l in lines:
        m = merged[-1] if merged else None
        if m and abs(m['y0'] - l['y0']) < 3.5 and abs(m['y1'] - l['y1']) < 4.5 and l['x0'] >= m['x0']:
            m['text'] += ('  ' if l['x0'] - m['x1'] > 6 else ' ') + l['text']
            m['x1'] = max(m['x1'], l['x1']); m['y1'] = max(m['y1'], l['y1']); m['bold'] = m['bold'] or l['bold']
            m['size'] = max(m['size'], l['size'])
        else:
            merged.append(dict(l))
    merged.sort(key=lambda l: (l['y0'], l['x0']))
    images = [tuple(i['bbox']) for i in page.get_image_info() if (i['bbox'][2] - i['bbox'][0]) > 12 and (i['bbox'][3] - i['bbox'][1]) > 12]
    drawings = []
    for d in page.get_drawings():
        r = d.get('rect')
        if r is None or _invisible(d):
            continue
        # The fifth value says the stroke is light grey: the ruling of a box to write in (blocks.blank_grids).
        # The sixth says the path is only straight lines along the page's axes (a rule, a box, a table's grid):
        # with nothing printed inside, such a box is space to write in, not a figure (blocks.figures).
        drawings.append((r.x0, r.y0, r.x1, r.y1, 1 if _light_grey(d) else 0, 1 if _boxy(d) else 0))
    return dict(w=rect.width, h=rect.height, lines=merged, images=images, drawings=drawings, rotation=page.rotation)




def _extract(path, out):
    doc = fitz.open(path)
    pages = [_read_page(doc, i + 1) for i in range(len(doc))]
    with gzip.open(out, 'wt') as f:
        json.dump(pages, f, separators=(',', ':'))


if __name__ == '__main__':
    if sys.argv[1] == '--extract':
        _extract(sys.argv[2], sys.argv[3])
        sys.exit(0)
    path, pages = sys.argv[1], [int(p) for p in sys.argv[2:]]
    for p in pages:
        L = page_layout(path, p)
        print(f'--- page {p}  {L["w"]:.0f}x{L["h"]:.0f} rot{L["rotation"]}  images {len(L["images"])} drawings {len(L["drawings"])}')
        for l in L['lines']:
            print(f'  {l["x0"]:5.0f} {l["y0"]:5.0f} {l["x1"]:5.0f} {l["y1"]:5.0f} {"B" if l["bold"] else " "} {l["size"]:4.1f}  {l["text"][:100]}')
        for i in L['images']:
            print('  img', [round(v) for v in i])
