"""Find a question's own block on a printed page: from its own marker to the next question's marker.

A block is a vertical band of one page (SEC papers set questions one under another), cut to the printed ink inside
it. The finder never guesses: when its marker is missing, or the band fails a check, it returns a reason instead.
"""
import re
from layout import page_layout

FOOTER = re.compile(r'^(?:page\s+\d+\s+of\s+\d+|\d{1,2}|leathanach\s+\d+.*|\[?turn over\]?|over\s*→?|p\.?t\.?o\.?|blank page|leathanach bán)$', re.I)
# "This question continues on the next page.": printed under the last part on a page, wherever that part ends. It
# tells the candidate to turn over; on a card it is a stray line (found on 65 cuts, 5 December 2026, most of them a
# strip holding nothing else).
CONTINUES = re.compile(r'^\(?(?:this\s+question|question\s+\d{1,2}|the\s+question)\s+(?:is\s+)?continue[sd]?\s+'
                       r'(?:on\s+(?:the\s+)?(?:next|following)\s+page|overleaf)\.?\)?$', re.I)


# "75 marks", "(16 marks)", "[8m]": a question's or part's marks total. On a card it is print only beside the words
# it totals: a strip holding nothing else adds nothing (17 Economics cards ended with one until 7 December 2026;
# Alex: "yes to removing the thin 75 marks").
MARKS_TOTAL = re.compile(r'^(?:\(?\d{1,3}\s*marks?\)?|\[\d{1,3}\s*(?:m|marks?)\])\.?$', re.I)   # "138 m" is a length, not marks


def print_in_piece(layout, r):
    """(lines of print whose centre the piece draws, whether it holds a picture or a real drawing). r as holes_of."""
    w, h = layout['w'], layout['h']
    x0, y0, x1, y1 = r[0] * w, r[1] * h, r[2] * w, r[3] * h
    lines = [' '.join(l['text'].split()) for l in layout['lines']
             if l['text'].strip() and in_cut(r, (l['x0'] + l['x1']) / 2 / w, (l['y0'] + l['y1']) / 2 / h)]
    drawn = any(b[2] > x0 and b[0] < x1 and b[3] > y0 and b[1] < y1 for b in layout['images']) or any(
        b[1] >= y0 - 2 and b[3] <= y1 + 2 and b[0] >= x0 - 2 and b[2] <= x1 + 2 and (b[2] - b[0]) > 20 and (b[3] - b[1]) > 20
        and not (len(b) > 4 and b[4]) for b in layout['drawings'])
    return lines, drawn


def is_footer(line, layout):
    if line.get('furniture'):
        return True
    text = ' '.join(line['text'].split())
    if CONTINUES.match(text):
        return True
    return bool(FOOTER.match(text) and (line['y0'] > layout['h'] * 0.9 or line['y1'] < layout['h'] * 0.06))


def holes_of(r):
    """The parts of a cut left blank, as page fractions [x0, y0, x1, y1]: print inside the cut's box that belongs to
    another part ("3?", the end of part (a)'s line, printed under a diagram's Price label). r is [x0, y0, x1, y1] or
    [x0, y0, x1, y1, holes]. A cut read off the paper by hand may have holes, and the build leaves a turn-over line
    blank where it cannot end the cut above it (build.clear_turn_over)."""
    return r[4] if len(r) > 4 else []


def in_cut(r, fx, fy):
    """A point (page fractions) is drawn on the card by the cut r: inside its box and in none of its holes."""
    return r[0] <= fx <= r[2] and r[1] <= fy <= r[3] and not any(h[0] <= fx <= h[2] and h[1] <= fy <= h[3] for h in holes_of(r))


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


def page_floor(layout):
    """Where the page's foot begins: the top of its running footer (words, page number, barcode), else the page end."""
    if 'floor' in layout:
        return layout['floor']
    h = layout['h']
    tops = [l['y0'] for l in layout['lines'] if l['y0'] > h * 0.88 and is_footer(l, layout)]
    floor = min(tops) if tops else h
    # a barcode or a rule set beside the footer belongs to it
    for b in layout['images']:
        if b[1] > h * 0.88 and (b[3] - b[1]) < 40 and tops:
            floor = min(floor, b[1])
    layout['floor'] = floor
    return floor


def ink_in_band(layout, y0, y1, min_drawing=6):
    """Bounding box of everything printed inside the band (text, pictures, drawn graphics), or None."""
    y1 = min(y1, page_floor(layout) - 1)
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


def blank_grids(layout):
    """Boxes of light-grey ruling with nothing printed in them: the space a candidate writes in.

    Maths booklets print one under every part, often taller than the question. A grid that carries a diagram, axis
    numbers or any words is the figure itself and is never returned.
    """
    if 'blank_grids' in layout:
        return layout['blank_grids']
    grey = [b for b in layout['drawings'] if len(b) > 4 and b[4]]
    groups = []
    for b in sorted(grey, key=lambda b: (b[1], b[0])):
        for g in groups:
            if b[0] <= g[2] + 3 and b[2] >= g[0] - 3 and b[1] <= g[3] + 3 and b[3] >= g[1] - 3:
                g[0], g[1], g[2], g[3], g[4] = min(g[0], b[0]), min(g[1], b[1]), max(g[2], b[2]), max(g[3], b[3]), g[4] + 1
                break
        else:
            groups.append([b[0], b[1], b[2], b[3], 1])
    # groups that touch after growing
    merged = True
    while merged:
        merged = False
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                a, b = groups[i], groups[j]
                if b[0] <= a[2] + 3 and b[2] >= a[0] - 3 and b[1] <= a[3] + 3 and b[3] >= a[1] - 3:
                    groups[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), a[4] + b[4]]
                    del groups[j]
                    merged = True
                    break
            if merged:
                break
    out = []
    for x0, y0, x1, y1, n in groups:
        if x1 - x0 < 150 or y1 - y0 < 36 or n < 4:
            continue
        inside = lambda bx0, by0, bx1, by1: bx0 > x0 + 2 and bx1 < x1 - 2 and by0 > y0 + 2 and by1 < y1 - 2
        if any(len(l['text'].strip()) > 1 and x0 - 2 < (l['x0'] + l['x1']) / 2 < x1 + 2 and y0 - 2 < (l['y0'] + l['y1']) / 2 < y1 + 2 for l in layout['lines']):
            continue
        if any(b[2] > x0 and b[0] < x1 and b[3] > y0 and b[1] < y1 for b in layout['images']):
            continue
        if any(not (len(b) > 4 and b[4]) and inside(b[0], b[1], b[2], b[3]) and (b[2] - b[0] > 6 or b[3] - b[1] > 6) for b in layout['drawings']):
            continue
        out.append((x0, y0, x1, y1))
    layout['blank_grids'] = out
    return out


def without_blank_grids(layout, y0, y1):
    """The band [y0, y1] as the sub-bands left once the wide blank grids and boxes to write in are taken out."""
    ink = ink_in_band(layout, 0, layout['h'])
    width = (ink[2] - ink[0]) if ink else layout['w']
    space = list(blank_grids(layout)) + [g for g in writing_boxes(layout) if g[3] - g[1] >= 24]
    cuts = sorted((g[1], g[3]) for g in space if g[1] >= y0 - 2 and g[3] <= y1 + 2 and (g[2] - g[0]) >= width * 0.55)
    bands, at = [], y0
    for a, b in cuts:
        if a - 2 > at + 3:
            bands.append((at, a - 2))
        at = max(at, b + 2)
    if y1 > at + 3:
        bands.append((at, y1))
    return bands


RETURN_NOTE = re.compile(r'\bremember to return\b|\breturn this (?:question|examination|exam) paper\b|^\s*blank page\b|\bleathanach b[áa]n\b', re.I)


# "1.  What event is depicted?", "Question 9  (45 marks)": a line that opens a question, or opens a part and goes on to
# say something, is print. It is never a figure's label, however short it is and however close it stands: taken as
# one, the figure's box grew over it and every card that shows the figure showed that part with it.
OPENS_QUESTION = re.compile(r'^\s*Q(?:uestion)?\.?\s*\d{1,2}\b', re.I)
OPENS_PART = re.compile(r'^\s*(?:\((?:[a-z]|[ivx]{1,5}|\d{1,2})\)|\d{1,2}\.)\s+(.*)$', re.I)


def opens_a_part(text):
    if OPENS_QUESTION.match(text):
        return True
    m = OPENS_PART.match(text)
    return bool(m) and len(re.findall(r'[^\W\d_]{2,}', m.group(1))) >= 3


def figures(layout):
    """Every figure on the page as a box [x0, y0, x1, y1]: a photograph, a chart, a diagram, a printed table.

    Drawn strokes that touch are one figure, together with the short labels set on or beside them. Space to write
    in is not a figure (writing_boxes), nor is the ruling of a blank grid or anything in the page's foot.
    """
    if 'figures' in layout:
        return layout['figures']
    w, h = layout['w'], layout['h']
    floor = page_floor(layout)
    blanks = blank_grids(layout)
    items = []                                             # [x0, y0, x1, y1, is image, is boxy]
    for b in layout['images']:
        if (b[2] - b[0]) * (b[3] - b[1]) > 1500 and b[1] < floor:
            items.append([b[0], b[1], b[2], b[3], 1, 0])
    for b in layout['drawings']:
        bw, bh = b[2] - b[0], b[3] - b[1]
        if (bw >= w * 0.97 and bh >= h * 0.97) or b[1] >= floor or (bw < 1 and bh < 1):
            continue
        if len(b) > 4 and b[4]:
            continue                                       # light-grey ruling: graph paper under a figure, or a blank grid
        if any(g[0] - 3 <= b[0] and b[2] <= g[2] + 3 and g[1] - 3 <= b[1] and b[3] <= g[3] + 3 for g in blanks):
            continue
        items.append([b[0], b[1], b[2], b[3], 0, 1 if (len(b) > 5 and b[5]) else 0])
    # single-linkage clustering on boxes that touch (within 6 points); merge until stable
    groups = [dict(box=i[:4], image=i[4], boxy=i[5], n=1, pieces=[i[:4]]) for i in items[:2500]]
    changed = True
    while changed:
        changed = False
        groups.sort(key=lambda g: g['box'][1])
        out = []
        for g in groups:
            hit = None
            for o in reversed(out):
                a, b = o['box'], g['box']
                if b[0] <= a[2] + 6 and b[2] >= a[0] - 6 and b[1] <= a[3] + 6 and b[3] >= a[1] - 6:
                    hit = o
                    break
            if hit:
                a, b = hit['box'], g['box']
                hit['box'] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                hit['image'] = hit['image'] or g['image']
                hit['boxy'] = hit['boxy'] and g['boxy']
                hit['n'] += g['n']
                hit['pieces'] += g['pieces']
                changed = True
            else:
                out.append(g)
        groups = out
    lines = [l for l in content_lines(layout) if not re.match(r'^[_.…\s]+$', l['text'])]
    result, facts, writing = [], [], []
    for g in groups:
        x0, y0, x1, y1 = g['box']
        if not g['image'] and (x1 - x0 < 24 or y1 - y0 < 24):
            continue
        inside = [l for l in lines if x0 - 2 <= (l['x0'] + l['x1']) / 2 <= x1 + 2 and y0 - 2 <= (l['y0'] + l['y1']) / 2 <= y1 + 2]
        if not g['image'] and g['boxy']:
            if not inside or any(RETURN_NOTE.search(l['text']) for l in inside):
                writing.append([x0, y0, x1, y1])           # an empty box, a run of ruled lines, a note to the candidate
                continue
            if len(inside) < 2 and (x1 - x0 < 60 or y1 - y0 < 40):
                continue                                   # "r = [    ]": a slot
            # A box with a word or two at its top ("Reason:", "1.") and the rest left empty, in one column, is a
            # box to write in. A table has columns, or words in most of its rows.
            covered, at = 0, y0
            for l in sorted(inside, key=lambda l: l['y0']):
                covered += max(0, l['y1'] - max(at, l['y0']))
                at = max(at, l['y1'])
            # columns show as an upright rule inside the box, or as cells narrower than it
            one_column = not any((q[3] - q[1]) > 12 and (q[2] - q[0]) < (x1 - x0) * 0.9 and not (q[2] - q[0] < 2.5 and (q[0] <= x0 + 4 or q[2] >= x1 - 4))
                                 for q in g['pieces'])
            tokens = sum(len(re.findall(r'\w+', l['text'])) for l in inside)
            if one_column and x1 - x0 >= 150 and y1 - y0 >= 30 and covered < 0.35 * (y1 - y0) and tokens <= 14:
                writing.append([x0, y0, x1, y1])
                continue
        # short labels on or beside the figure belong to it
        for _ in range(2):
            for l in lines:
                if len(l['text']) <= 28 and l['x1'] >= x0 - 10 and l['x0'] <= x1 + 10 and l['y1'] >= y0 - 10 and l['y0'] <= y1 + 10 and not opens_a_part(l['text']):
                    x0, y0, x1, y1 = min(x0, l['x0']), min(y0, l['y0']), max(x1, l['x1']), max(y1, l['y1'])
        words = [l['text'] for l in lines if x0 - 2 <= (l['x0'] + l['x1']) / 2 <= x1 + 2 and y0 - 2 <= (l['y0'] + l['y1']) / 2 <= y1 + 2]
        chars = sum(len(t) for t in words)
        # Sentences in a frame are reading, not a figure to look at: "Read the information supplied…" in its box.
        prose = chars >= 150 and chars / max(1, len(words)) >= 45
        result.append(([x0, y0, x1, y1], dict(image=bool(g['image']), boxy=bool(g['boxy']), pieces=g['n'], prose=prose, words=' '.join(words))))
    result.sort(key=lambda b: (b[0][1], b[0][0]))
    layout['figures'] = [b for b, _ in result]
    layout['figure_facts'] = [f for _, f in result]
    layout['writing_boxes'] = writing
    return layout['figures']


def writing_boxes(layout):
    """Boxes to write in: empty, or ruled lines, or one column with a word or two at its top and the rest empty."""
    figures(layout)
    return layout['writing_boxes']


def figure_facts(layout):
    """What each of figures(layout) is, in the same order: image, boxy, pieces, prose, and the words set inside it."""
    figures(layout)
    return layout['figure_facts']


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
    # Lines set with no space between them: three points of air over the band would show the feet of the letters in
    # the line above (the tail of the "p" in part 1 over part 2). The band then starts where that line ends.
    above = [l['y1'] for l in content_lines(layout) if (l['y0'] + l['y1']) / 2 < y0 and l['y1'] > top and l['text'].strip()]
    if above:
        top = min(max(top, max(above) - 0.5), max(top, y0))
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
