"""Picture sheets: an attached source that is a whole page of pictures (an Art illustration sheet, an aerial
photograph, an Ordnance Survey map, a page of photographs), with no question printed on it to cut.

Such a source goes on the card as it stands. When the source names one picture on a shared page ("Photograph C"),
the cut is that picture alone with its caption, so the other questions' photographs do not come with it.
"""
import json, os, re

from layout import corpus_path, page_layout, page_count
from blocks import content_lines, figures, figure_facts, page_floor

from choices import PAGE_CHOICES

IMAGE_FILE = re.compile(r'\.(jpe?g|png)$', re.I)
NAMED = re.compile(r'\b(Photograph|Image|Picture|Figure|Illustration|Plate|Map|Diagram|Source|Document)\s+([A-Z]|\d{1,2})\b')


def source_file(card, source):
    fileid = source.get('sourceFileid') or card.get('paperFileid')
    if not fileid:
        return None
    scheme = source.get('documentKind') == 'scheme' or source.get('kind') == 'marking-scheme'
    return corpus_path(source.get('sourceYear') or card['year'], fileid, 'Deferred' in (card.get('questionRef') or ''), scheme)


TITLE_BLOCK = re.compile(r'leaving certificate|examinations?,? \d{4}|coimisi[úu]n|state examinations|scr[úu]duithe', re.I)
QUESTION_PAGE = re.compile(r'question page|\b(?:english|irish) question\b|original question', re.I)
LEGEND = re.compile(r'\blegend\b|\bkey to symbols\b|\beochair\b', re.I)


def pictures(layout):
    """The page's figures that are something to look at: not a framed paragraph, not the paper's title block.

    A text printed inside a frame (an English paper's TEXT 1) is one framed paragraph to the figure finder, with its
    photographs inside it: those are taken out one by one, each with the caption set against it.
    """
    out = []
    lines = content_lines(layout)
    for f, fact in zip(figures(layout), figure_facts(layout)):
        if TITLE_BLOCK.search(fact['words'][:200]) and not fact['prose']:
            continue
        if not fact['prose']:
            out.append(f)
            continue
        for b in layout['images']:
            if (b[2] - b[0]) * (b[3] - b[1]) < 0.008 * layout['w'] * layout['h'] or not (f[0] <= (b[0] + b[2]) / 2 <= f[2] and f[1] <= (b[1] + b[3]) / 2 <= f[3]):
                continue
            box = list(b[:4])
            for _ in range(3):                             # a chart is often a picture plus drawn strokes around it
                for d in layout['drawings']:
                    if (d[2] - d[0]) > 0.6 * layout['w'] or (d[3] - d[1]) > 0.6 * layout['h'] or (len(d) > 4 and d[4]):
                        continue
                    if d[0] <= box[2] + 6 and d[2] >= box[0] - 6 and d[1] <= box[3] + 6 and d[3] >= box[1] - 6:
                        box = [min(box[0], d[0]), min(box[1], d[1]), max(box[2], d[2]), max(box[3], d[3])]
            for l in lines:                                # a caption directly under or over the picture, no wider than it
                if len(l['text']) <= 90 and l['x0'] >= box[0] - 12 and l['x1'] <= box[2] + 12 and (0 <= l['y0'] - box[3] <= 16 or 0 <= box[1] - l['y1'] <= 16):
                    box = [min(box[0], l['x0']), min(box[1], l['y0']), max(box[2], l['x1']), max(box[3], l['y1'])]
            for _ in range(2):                             # a chart's labels, set as type around it
                for l in lines:
                    if len(l['text']) <= 28 and l['x1'] >= box[0] - 9 and l['x0'] <= box[2] + 9 and l['y1'] >= box[1] - 9 and l['y0'] <= box[3] + 9:
                        box = [min(box[0], l['x0']), min(box[1], l['y0']), max(box[2], l['x1']), max(box[3], l['y1'])]
            out.append(box)
    return out


def reading_outside(layout, boxes):
    """How many letters the page prints outside its figures."""
    return sum(len(l['text']) for l in content_lines(layout)
               if not any(b[0] - 2 <= (l['x0'] + l['x1']) / 2 <= b[2] + 2 and b[1] - 2 <= (l['y0'] + l['y1']) / 2 <= b[3] + 2 for b in figures(layout)))


def picture_page(layout):
    """The page is there for its pictures: they take a real share of it and there is little to read beside them."""
    area = layout['w'] * layout['h']
    covered = sum((f[2] - f[0]) * (f[3] - f[1]) for f in pictures(layout))
    if covered >= 0.1 * area and reading_outside(layout, None) <= 450:
        return True
    words = sum(len(l['text']) for l in content_lines(layout))        # captions under each picture of a full sheet
    return (covered >= 0.3 * area and words <= 900) or (covered >= 0.55 * area and words <= 1800)


def picture_bands(layout, boxes, pad=5):
    """Regions holding the given figures, one per run of figures that sit side by side or one under another."""
    floor = page_floor(layout)
    bands = []
    for b in sorted(boxes, key=lambda b: b[1]):
        if bands and b[1] <= bands[-1][3] + 14:
            q = bands[-1]
            bands[-1] = [min(q[0], b[0]), q[1], max(q[2], b[2]), max(q[3], b[3])]
        else:
            bands.append(list(b))
    out = []
    for b in bands:
        x0, y0, x1, y1 = max(0, b[0] - pad), max(0, b[1] - pad), min(layout['w'], b[2] + pad), min(floor, b[3] + pad)
        for l in content_lines(layout):                    # never cut through a line of print: stop short of it
            if l['x1'] < x0 or l['x0'] > x1:
                continue
            if l['y0'] < y0 < l['y1'] and l['y1'] <= b[1] + 1:
                y0 = l['y1'] + 0.5
            if l['y0'] < y1 < l['y1'] and l['y0'] >= b[3] - 1:
                y1 = l['y0'] - 0.5
        out.append([round(x0 / layout['w'], 4), round(y0 / layout['h'], 4), round(x1 / layout['w'], 4), round(y1 / layout['h'], 4)])
    return out


def named_pictures(layout, names):
    """The figure each name captions: {name: [x0, y0, x1, y1] with its caption}."""
    out = {}
    figs = figures(layout)
    for l in content_lines(layout):
        m = NAMED.search(l['text'])
        if not m or len(l['text']) > 60:
            continue
        name = '%s %s' % (m.group(1), m.group(2))
        if name not in names or name in out:
            continue
        cx, cy = (l['x0'] + l['x1']) / 2, (l['y0'] + l['y1']) / 2
        best = None
        for f in figs:
            if (f[2] - f[0]) * (f[3] - f[1]) < 6000:
                continue
            dx = max(f[0] - cx, 0, cx - f[2])
            dy = max(f[1] - cy, 0, cy - f[3])
            d = dx + dy
            if d < 60 and (best is None or d < best[0]):
                best = (d, f)
        if best:
            f = best[1]
            out[name] = [min(f[0], l['x0']), min(f[1], l['y0']), max(f[2], l['x1']), max(f[3], l['y1'])]
    return out


def is_picture_document(source):
    """Filed by its author as something to look at (an OS map, an aerial photograph, an illustration sheet)."""
    words = '%s %s' % (source.get('label') or '', source.get('title') or '')
    return source.get('kind') == 'source-illustration' and bool(source.get('sourceFileid')) \
        and not QUESTION_PAGE.search(words) and not LEGEND.search(words)


def sheet_for(card, source):
    """(regions, info) for a picture sheet: [] draws the source as it stands. None when it is not a sheet."""
    pages = source.get('pages') or []
    path = source_file(card, source)
    if not path or not os.path.exists(path):
        return None
    if LEGEND.search('%s %s' % (source.get('label') or '', source.get('title') or '')):
        return None                                        # a map's key is looked up, not looked at: it keeps its button
    if IMAGE_FILE.search(path):
        return [], dict(mode='sheet', file_path=path, sheet=os.path.basename(path), bytes=os.path.getsize(path))
    if not pages or len(pages) > 3 or max(pages) > page_count(path):
        return None
    layouts = [page_layout(path, p) for p in pages]
    # Filed by its author as a picture document (an illustration sheet, an aerial photograph, Paper X): it is one
    # whatever the page's proportions. Anything else has to look like a page of pictures.
    document = source.get('kind') == 'source-illustration' and bool(source.get('sourceFileid')) \
        and not QUESTION_PAGE.search('%s %s' % (source.get('label') or '', source.get('title') or ''))
    if not document and not all(picture_page(L) for L in layouts):
        return None
    info = dict(mode='sheet', path=path, sheet=os.path.basename(path), bytes=os.path.getsize(path), height=float(len(pages)))
    names = ['%s %s' % (m.group(1), m.group(2)) for m in NAMED.finditer(source.get('label') or '')]
    if names and len(pages) == 1:
        L = layouts[0]
        found = named_pictures(L, set(names))
        on_page = {'%s %s' % (m.group(1), m.group(2)) for l in content_lines(L) for m in NAMED.finditer(l['text'])}
        if all(n in found for n in names) and len(on_page) > len(names):
            regions = []
            for n in names:
                b = found[n]
                regions.append((pages[0], [round(max(0, b[0] - 5) / L['w'], 4), round(max(0, b[1] - 5) / L['h'], 4),
                                           round(min(L['w'], b[2] + 5) / L['w'], 4), round(min(page_floor(L), b[3] + 5) / L['h'], 4)]))
            info.update(mode='named picture', height=round(sum(r[3] - r[1] for _, r in regions), 3), picture=True)
            return regions, info
    # Pictures that take under half of their page are cut to themselves: the paper's title block and the white of
    # the page do not come with them.
    regions = []
    for p, L in zip(pages, layouts):
        boxes = pictures(L)
        titled = any(TITLE_BLOCK.search(l['text']) for l in content_lines(L) if l['y0'] < L['h'] * 0.3)
        if not boxes or sum((f[2] - f[0]) * (f[3] - f[1]) for f in boxes) >= 0.5 * L['w'] * L['h'] or (document and not titled):
            return [], info
        regions += [(p, r) for r in picture_bands(L, boxes)]
    info.update(mode='pictures of the sheet', height=round(sum(r[3] - r[1] for _, r in regions), 3), picture=True)
    return regions, info


def pictures_of_pages(card, source, most=4):
    """For a card whose words point at a picture and whose question could not be found on its attached pages:
    the pictures those pages hold, each cut to itself, when there are few enough to be the card's own.
    (regions, info) or None."""
    pages = source.get('pages') or []
    path = source_file(card, source)
    if not path or not os.path.exists(path) or IMAGE_FILE.search(path) or not pages or len(pages) > 4 or max(pages) > page_count(path):
        return None
    if LEGEND.search('%s %s' % (source.get('label') or '', source.get('title') or '')):
        return None
    chosen = PAGE_CHOICES.get(card['id'])
    if chosen:
        pages = [p for p in pages if p in chosen['pages']]
    regions, count = [], 0
    for p in pages:
        L = page_layout(path, p)
        boxes = [f for f in pictures(L) if (f[2] - f[0]) * (f[3] - f[1]) >= 0.008 * L['w'] * L['h']]
        bands = picture_bands(L, boxes)
        count += len(bands)
        regions += [(p, r) for r in bands]
    if not regions or count > most:
        return None
    return regions, dict(mode='pictures of the attached page', path=path, picture=True, height=round(sum(r[3] - r[1] for _, r in regions), 3))
