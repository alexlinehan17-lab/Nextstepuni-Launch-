"""Page layout read from the SEC PDF itself: text lines, pictures and drawn graphics, each with its place on the page.

Used by the card-picture tools (scripts/markbank/pictures/) to find a question's own block on a printed page.
Nothing here types or redraws exam content: it only measures where the paper's own print sits.
"""
import os, re, functools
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
    return os.path.join(CORPUS, folder, str(year), name)


@functools.lru_cache(maxsize=24)
def open_doc(path):
    return fitz.open(path)


def _key(line, h):
    return (re.sub(r'\d+', '#', line['text'].strip().lower()), round(line['y0'] / h, 2))


@functools.lru_cache(maxsize=64)
def furniture(path):
    """Running headers and footers: the same words (numbers aside) at the same height on many pages."""
    doc = open_doc(path)
    n = len(doc)
    seen = {}
    for i in range(n):
        L = _page_layout(path, i + 1)
        for l in L['lines']:
            if l['y0'] > L['h'] * 0.9 or l['y1'] < L['h'] * 0.085:
                seen.setdefault(_key(l, L['h']), set()).add(i)
    need = max(3, int(n * 0.4))
    return frozenset(k for k, pages in seen.items() if len(pages) >= need)


def page_layout(path, pageno):
    """One-based page. dict(w, h, lines, images, drawings) in PDF points; each line says if it is a running header or footer."""
    L = _page_layout(path, pageno)
    f = furniture(path)
    for l in L['lines']:
        l['furniture'] = _key(l, L['h']) in f
    return L


@functools.lru_cache(maxsize=4096)
def _page_layout(path, pageno):
    doc = open_doc(path)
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
        if r is None:
            continue
        drawings.append((r.x0, r.y0, r.x1, r.y1))
    return dict(w=rect.width, h=rect.height, lines=merged, images=images, drawings=drawings, rotation=page.rotation)


if __name__ == '__main__':
    import sys
    path, pages = sys.argv[1], [int(p) for p in sys.argv[2:]]
    for p in pages:
        L = page_layout(path, p)
        print(f'--- page {p}  {L["w"]:.0f}x{L["h"]:.0f} rot{L["rotation"]}  images {len(L["images"])} drawings {len(L["drawings"])}')
        for l in L['lines']:
            print(f'  {l["x0"]:5.0f} {l["y0"]:5.0f} {l["x1"]:5.0f} {l["y1"]:5.0f} {"B" if l["bold"] else " "} {l["size"]:4.1f}  {l["text"][:100]}')
        for i in L['images']:
            print('  img', [round(v) for v in i])
