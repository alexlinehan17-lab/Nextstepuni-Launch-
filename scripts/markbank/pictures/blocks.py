"""Find a question's own block on a printed page: from its own marker to the next question's marker.

A block is a vertical band of one page (SEC papers set questions one under another), cut to the printed ink inside
it. The finder never guesses: when its marker is missing, or the band fails a check, it returns a reason instead.
"""
import re
from layout import page_layout

FOOTER = re.compile(r'^(?:page\s+\d+\s+of\s+\d+|\d{1,2}|leathanach\s+\d+.*|\[?turn over\]?|over\s*→?|p\.?t\.?o\.?|blank page|leathanach bán)$', re.I)


def is_footer(line, layout):
    if line.get('furniture'):
        return True
    return bool(FOOTER.match(line['text'].strip()) and (line['y0'] > layout['h'] * 0.9 or line['y1'] < layout['h'] * 0.06))


def content_lines(layout):
    return [l for l in layout['lines'] if not is_footer(l, layout)]


ANSWER_LINE = re.compile(r'^\S+\s*[_.…\s]*$')


def matches(layout, patterns, bold=False):
    """Every line that starts like a marker, wherever it sits. An answer line ("1. ______") never counts."""
    out = []
    for l in content_lines(layout):
        if ANSWER_LINE.match(l['text']) and ('__' in l['text'] or '..' in l['text'] or '…' in l['text']):
            continue
        if bold and not l['bold']:
            continue
        for kind, rx in patterns:
            m = rx.match(l['text'])
            if m:
                out.append(dict(kind=kind, label=m.group(1), y0=l['y0'], y1=l['y1'], x0=l['x0'], text=l['text']))
                break
    return out


def dominant_column(xs, tolerance=7):
    """The x where most of these lines start (question numbers hang in one column down a paper)."""
    best, best_n = None, 0
    for x in sorted(set(round(v) for v in xs)):
        n = sum(1 for v in xs if abs(v - x) <= tolerance)
        if n > best_n:
            best, best_n = x, n
    return best


def markers(layout, patterns, column=None, tolerance=9, between=None, bold=False):
    """Marker lines on this page: at `column` (within tolerance) or with x0 inside `between` = (lo, hi)."""
    out = []
    for k in matches(layout, patterns, bold=bold):
        if column is not None and abs(k['x0'] - column) > tolerance:
            continue
        if between is not None and not (between[0] <= k['x0'] <= between[1]):
            continue
        out.append(k)
    return out


def ink_in_band(layout, y0, y1, min_drawing=6):
    """Bounding box of everything printed inside the band (text, pictures, drawn graphics), or None."""
    boxes = []
    for l in content_lines(layout):
        if l['y1'] > y0 + 1 and l['y0'] < y1 - 1 and l['y0'] >= y0 - 2:
            boxes.append((l['x0'], l['y0'], l['x1'], l['y1']))
    for b in layout['images']:
        if b[3] > y0 + 2 and b[1] < y1 - 2:
            boxes.append((b[0], max(b[1], y0), b[2], min(b[3], y1)))
    for b in layout['drawings']:
        w, h = b[2] - b[0], b[3] - b[1]
        if w >= layout['w'] * 0.97 and h >= layout['h'] * 0.97:
            continue                                   # a page-sized background or border
        if b[3] > y0 + 2 and b[1] < y1 - 2 and b[1] >= y0 - 2 and (w > min_drawing or h > min_drawing):
            boxes.append((b[0], b[1], b[2], min(b[3], y1)))
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def band_region(layout, y0, y1, pad=7, full_width=True):
    """The band cut to its ink, as page fractions [x0, y0, x1, y1] (top-left origin), or None if empty."""
    ink = ink_in_band(layout, y0, y1)
    if not ink:
        return None
    w, h = layout['w'], layout['h']
    all_ink = ink_in_band(layout, 0, h) or ink
    x0 = (all_ink[0] if full_width else ink[0]) - pad
    x1 = (all_ink[2] if full_width else ink[2]) + pad
    # The breathing space round the ink never reaches into the neighbour: where lines are set tight, the band's own
    # limits win over the padding.
    top = max(0, ink[1] - pad, y0 - 3)
    bottom = min(h, ink[3] + pad, y1 + 1.5)
    r = [max(0, x0) / w, top / h, min(w, x1) / w, bottom / h]
    return [round(v, 4) for v in r]


def pictures_in(layout, r):
    """How many pictures or drawn graphics of real size sit inside the region."""
    w, h = layout['w'], layout['h']
    x0, y0, x1, y1 = r[0] * w, r[1] * h, r[2] * w, r[3] * h
    n = 0
    for b in layout['images']:
        if b[1] >= y0 - 3 and b[3] <= y1 + 3 and (b[2] - b[0]) * (b[3] - b[1]) > 1500:
            n += 1
    big = [b for b in layout['drawings'] if b[1] >= y0 - 3 and b[3] <= y1 + 3 and b[0] >= x0 - 3 and b[2] <= x1 + 3
           and not ((b[2] - b[0]) >= w * 0.97 and (b[3] - b[1]) >= h * 0.97)]
    area = sum((b[2] - b[0]) * (b[3] - b[1]) for b in big if (b[2] - b[0]) > 20 and (b[3] - b[1]) > 20)
    return n, len(big), area


def text_in(layout, r):
    w, h = layout['w'], layout['h']
    y0, y1 = r[1] * h, r[3] * h
    return ' '.join(l['text'] for l in content_lines(layout) if l['y0'] >= y0 - 2 and l['y1'] <= y1 + 2)


def norm(t):
    t = t.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.findall(r"[a-z0-9áéíóúàèìòùäöüßçñâêîôûëï']+", t)


def recall(needle, haystack):
    """Share of the needle's words (4+ letters, distinct) that the haystack holds."""
    a = {w for w in norm(needle) if len(w) >= 4}
    if not a:
        return 1.0
    b = set(norm(haystack))
    return len(a & b) / len(a)
