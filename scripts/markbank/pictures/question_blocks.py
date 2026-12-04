"""Any subject: a card's own cut of its attached question page, found from the paper's own numbering.

SEC papers number a question "6." or "Question 6", its parts "(a)", "(b)" and their parts "(i)", "(ii)" (some papers
put the roman level straight under the number). A card's reference, "2015 HL Section B Q3(b)(iii)", is a path through
that numbering. On the attached pages the cutter follows the printed markers down the same path and returns

  * the shared head of every level above the card's own part (the lead-in, the table, the picture), and
  * the card's own part, up to the next marker at its own level or above,

never a sibling part and never the next question (CARD-STANDARD sections 5 and 11). It measures; it does not type or
draw. When a marker is missing or the cut does not hold the card's own words, it returns a reason and no cut.
"""
import functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import page_layout, corpus_path, page_count, IMAGE
from blocks import content_lines, ANSWER_LINE, band_region, pictures_in, text_in, recall, without_blank_grids, page_floor

ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii']
NUMBER = [re.compile(r'^(\d{1,2})\.(?=\s|$|\()'), re.compile(r'^Question\s+(\d{1,2})\b\.?', re.I), re.compile(r'^Q\.?\s?(\d{1,2})\b[.:]?')]
PAREN = re.compile(r'^\(([a-z]{1,4}|[A-H])\)')
REF = re.compile(r'\bQ\.?\s?(\d{1,2})((?:\s?\((?:[a-z]{1,4}|[A-H])\))*)(.*)$')
MORE = re.compile(r'^\s*(?:,|&|and|to|–|-|—)\s*((?:\((?:[a-z]{1,4}|[A-H])\))+)')
RULE_ONLY = re.compile(r'^[_.…\s]+$')


def kind_of(label, last_alpha=None):
    """'(i)' is roman unless the letters before it have reached (h); likewise (v) after (u) and (x) after (w)."""
    if label.isupper():
        return 'upper'
    if label in ('i', 'v', 'x') and last_alpha == chr(ord(label) - 1):
        return 'alpha'
    return 'roman' if label in ROMANS else ('alpha' if len(label) == 1 else None)


LABELS = r'(?:\((?:[a-z]{1,4}|[A-H])\)\s?)'
ONE = re.compile(r'\bQ\.?\s?(\d{1,2})\s?(' + LABELS + r'*)|(' + LABELS + r'+)')


def ref_paths(question_ref):
    """Every part a card's reference names, as paths through the paper's numbering.

    '… Q3(b)(iii)' -> [['3','b','iii']];  'Q1(b), (c)' -> [['1','b'], ['1','c']];
    'Q10(b)(i), Q10(b)(ii)' -> [['10','b','i'], ['10','b','ii']];  'Q8(a)(v), (b)' -> [['8','a','v'], ['8','b']].
    A bare '(c)' continues the path before it at the level of its own kind of label.
    """
    ref = question_ref.replace('Deferred sitting', '')
    start = REF.search(ref)
    if not start:
        return []
    paths = []
    for m in ONE.finditer(ref, start.start()):
        if m.group(1):
            paths.append([m.group(1)] + re.findall(r'\(([a-z]{1,4}|[A-H])\)', m.group(2) or ''))
        elif paths:
            labels_ = re.findall(r'\(([a-z]{1,4}|[A-H])\)', m.group(3))
            prev = paths[-1]
            kinds = [kind_of(x) for x in prev[1:]]
            first = kind_of(labels_[0])
            keep = 1 + (kinds.index(first) if first in kinds else len(kinds))
            paths.append(prev[:keep] + labels_)
    return paths


def ref_path(question_ref):
    """The first part named, and the last label of a run at the same level (kept for callers that want one path)."""
    paths = ref_paths(question_ref)
    if not paths:
        return None, None
    return paths[0], (paths[-1][-1] if len(paths) > 1 and len(paths[-1]) == len(paths[0]) else None)


def leading_markers(text):
    """The markers a line opens with: '3.  (a)  (i) State…' -> [('number','3'), ('paren','a'), ('paren','i')]."""
    out, rest = [], text.lstrip()
    for rx in NUMBER:
        m = rx.match(rest)
        if m:
            out.append(('number', m.group(1)))
            rest = rest[m.end():].lstrip()
            break
    while True:
        m = PAREN.match(rest)
        if not m:
            break
        out.append(('paren', m.group(1)))
        rest = rest[m.end():].lstrip()
    return out, rest


def events(path, pages, number_x=None):
    """Every marker line on the attached pages, top to bottom, with the numbering path it opens.

    The path is a stack: a number clears it; a bracketed label already in the stack's kinds closes back to that level,
    a new kind opens one level down. `number_x` (the column the paper hangs its question numbers in) keeps a numbered
    list inside a question ("1. Wheat  2. Barley") from reading as a new question.
    """
    out, stack, last_alpha = [], [], None
    for order, p in enumerate(pages):
        L = page_layout(path, p)
        for l in sorted(content_lines(L), key=lambda l: (l['y0'], l['x0'])):
            text = l['text']
            if ANSWER_LINE.match(text) and ('__' in text or '..' in text or '…' in text):
                continue
            marks, rest = leading_markers(text)
            if not marks:
                continue
            if RULE_ONLY.match(rest) and rest.strip():
                continue                                   # "(i) ______": a slot to write in, not a part
            if marks[-1][0] == 'paren' and not re.search(r'[A-Za-zÀ-ÿ]{2}', rest) and not l['bold']:
                continue                                   # "(m)  (m)": a table's units, not a part
            if any(k == 'paren' and len(label) == 1 and label.lower() > 'j' and label not in ('v', 'x') for k, label in marks):
                continue
            opened = []
            for kind, label in marks:
                if kind == 'number':
                    if number_x is not None and abs(l['x0'] - number_x) > 24:
                        break
                    stack, last_alpha = [('number', label)], None
                    opened.append(len(stack))
                    continue
                k = kind_of(label, last_alpha)
                if not k:
                    break
                kinds = [s[0] for s in stack]
                if k in kinds:
                    stack = stack[:kinds.index(k)]
                stack = stack + [(k, label)]
                if k == 'alpha':
                    last_alpha = label
                opened.append(len(stack))
            if opened:
                out.append(dict(order=order, page=p, y0=l['y0'], y1=l['y1'], x0=l['x0'], stack=list(stack), opened=opened, text=text))
    return out


@functools.lru_cache(maxsize=512)
def number_column(path):
    """Where this paper hangs its question numbers (the commonest x of a bold line that opens with one)."""
    xs = []
    for p in range(1, page_count(path) + 1):
        L = page_layout(path, p)
        for l in content_lines(L):
            marks, _ = leading_markers(l['text'])
            if marks and marks[0][0] == 'number' and l['bold']:
                xs.append(round(l['x0']))
    if len(xs) < 3:
        return None
    best = max(set(xs), key=lambda x: sum(1 for v in xs if abs(v - x) <= 7))
    return best


def labels(stack):
    return [s[1] for s in stack]


def path_matches(stack, want):
    """The printed path equals the card's; a page that opens mid-question has no number on it, so that may be absent."""
    have = labels(stack)
    if have == want:
        return True
    return bool(stack) and stack[0][0] != 'number' and have == want[1:]


def trim_answer_space(L, y0, y1):
    """The band's bottom, pulled up past trailing lines to write on (rows of underscores, plain ruled lines)."""
    last = y0
    for l in content_lines(L):
        if l['y0'] >= y0 - 2 and l['y1'] <= y1 + 2 and not RULE_ONLY.match(l['text']):
            last = max(last, l['y1'])
    for b in L['images']:
        if b[3] > y0 + 2 and b[1] < y1 - 2:
            last = max(last, min(b[3], y1))
    for b in L['drawings']:
        w, h = b[2] - b[0], b[3] - b[1]
        if w >= L['w'] * 0.97 and h >= L['h'] * 0.97:
            continue
        # Ruled lines and the edges of a box to write in are thin either way; a drawing is not.
        if b[3] > y0 + 2 and b[1] < y1 - 2 and b[1] >= y0 - 2 and not (h < 2.5 or w < 2.5):
            last = max(last, min(b[3], y1))
    return min(y1, last + 4) if last > y0 + 2 else y1


def band_has_print(L, y0, y1):
    """Words, a picture or a real drawing in the band: a band left holding only the rim of a box is dropped."""
    if any(l['y0'] >= y0 - 2 and l['y1'] <= y1 + 2 and not RULE_ONLY.match(l['text']) for l in content_lines(L)):
        return True
    if any(b[3] > y0 + 2 and b[1] < y1 - 2 for b in L['images']):
        return True
    return any(b[1] >= y0 - 2 and b[3] <= y1 + 2 and (b[2] - b[0]) > 20 and (b[3] - b[1]) > 20 and not (len(b) > 4 and b[4]) for b in L['drawings'])


def spans_to_regions(path, pages, spans, trim=True):
    """[(order, y0, order, y1)] -> [(page, region)], split at page ends, empty bands dropped."""
    out = []
    for o0, y0, o1, y1 in spans:
        for order in range(o0, o1 + 1):
            L = page_layout(path, pages[order])
            a = y0 if order == o0 else 0
            b = min(y1 if order == o1 else L['h'], page_floor(L) - 1)
            if b - a < 3:
                continue
            for a2, b2 in (without_blank_grids(L, a, b) if trim else [(a, b)]):
                if trim:
                    b2 = trim_answer_space(L, a2, b2)
                r = band_region(L, a2, b2)
                if r and r[3] - r[1] > 0.004 and band_has_print(L, a2, b2):
                    out.append((pages[order], r))
    merged = []
    for p, r in out:
        if merged and merged[-1][0] == p and r[1] - merged[-1][1][3] < 0.012:
            q = merged[-1][1]
            merged[-1] = (p, [min(q[0], r[0]), q[1], max(q[2], r[2]), max(q[3], r[3])])
        else:
            merged.append((p, r))
    return merged


def source_path(card, source):
    fileid = source.get('sourceFileid') or card.get('paperFileid') or ''
    if not fileid or IMAGE.search(fileid):
        return None
    deferred = 'Deferred' in card.get('questionRef', '') or 'deferred' in fileid
    return corpus_path(source.get('sourceYear') or card['year'], fileid, deferred=deferred)


def cut_for(card, source, want=None, last=None, wants_picture=False):
    """Returns (regions, info) or (None, reason). regions: [(page, [x0, y0, x1, y1])]."""
    path = source_path(card, source)
    if not path or not os.path.exists(path):
        return None, 'no file'
    pages = list(source['pages'])
    if not pages or max(pages) > page_count(path):
        return None, 'page out of range'
    paths = [want] if want else ref_paths(card['questionRef'])
    if not paths:
        return None, 'reference not read: ' + card['questionRef'][:40]
    want = paths[0]
    ev = events(path, pages, number_column(path))
    own = next((i for i, e in enumerate(ev) if path_matches(e['stack'], want)), None)
    if own is None:
        # A whole-question card whose pages open mid-question, or a part the paper does not letter: say so.
        return None, 'own marker not found (%s)' % '/'.join(want)
    depth = len(ev[own]['stack'])
    # A card for a run of parts ("Q10(b)(i), Q10(b)(ii)") runs from the first part named to the end of the last.
    final, final_depth = own, depth
    if len(paths) > 1:
        found = next((i for i in range(own, len(ev)) if path_matches(ev[i]['stack'], paths[-1])), None)
        if found is not None:
            final, final_depth = found, len(ev[found]['stack'])
    # The own part ends at the next marker that opens its own level or one above (a sibling, or the next question).
    stop = next((j for j in range(final + 1, len(ev)) if min(ev[j]['opened']) <= min(depth, final_depth)), None)
    L_last = page_layout(path, pages[-1])
    own_span = (ev[own]['order'], ev[own]['y0'], ev[stop]['order'] if stop is not None else len(pages) - 1,
                (ev[stop]['y0'] - 1) if stop is not None else L_last['h'])
    # Heads: for each level above, from that level's marker to its first deeper marker.
    spans = []
    for d in range(1, depth):
        top = next((i for i in range(own, -1, -1) if d in ev[i]['opened'] and labels(ev[i]['stack'][:d]) == labels(ev[own]['stack'][:d])), None)
        if top is None:
            continue
        child = next((i for i in range(top, len(ev)) if max(ev[i]['opened']) > d and (i > top or True) and labels(ev[i]['stack'][:d]) == labels(ev[own]['stack'][:d]) and len(ev[i]['stack']) > d), None)
        if child is None or child == top:
            continue                                       # "3. (a) …": the number has no words of its own
        spans.append((ev[top]['order'], ev[top]['y0'], ev[child]['order'], ev[child]['y0'] - 1))
    # What stands above the first marker on the first page belongs to the question only if it holds the card's stem
    # (a question that began on the page before); otherwise it is the tail of somebody else's part.
    info = dict(path=path, mode='head+own' if spans else 'own', own=ev[own]['text'][:60])
    first = ev[0]
    if (first['order'], first['y0']) <= (ev[own]['order'], ev[own]['y0']):
        L0 = page_layout(path, pages[0])
        tops = [l['y0'] for l in content_lines(L0)] + [b[1] for b in L0['images']]
        top_y = min(tops, default=None)
        if first['order'] == 0 and top_y is not None and first['y0'] - top_y > 12:
            r = band_region(L0, top_y - 1, first['y0'] - 1)
            if r and card.get('stem') and recall(card['stem'], text_in(L0, r)) >= 0.5:
                spans.insert(0, (0, top_y - 1, 0, first['y0'] - 1))
                info['mode'] = 'run-on head+own'
    spans.append(own_span)
    spans.sort()
    # Heads that touch or overlap the own span collapse into it.
    joined = []
    for s in spans:
        if joined and (s[0], s[1]) <= (joined[-1][2], joined[-1][3] + 2):
            if (s[2], s[3]) > (joined[-1][2], joined[-1][3]):
                joined[-1] = (joined[-1][0], joined[-1][1], s[2], s[3])
        else:
            joined.append(s)
    regions = spans_to_regions(path, pages, joined)
    if not regions:
        return None, 'empty band'
    if wants_picture and not holds_picture(path, regions):
        # The picture a card points at is sometimes printed after the last part ("Study the chart below" … (i) (ii)
        # (iii) … chart). It is the question's, so every part's card needs it: take the nearest picture inside the
        # same numbered question, never one from another question.
        top = next((i for i in range(own, -1, -1) if 1 in ev[i]['opened']), None)
        nxt = next((i for i in range(own + 1, len(ev)) if 1 in ev[i]['opened']), None)
        block = ((ev[top]['order'], ev[top]['y0']) if top is not None else (0, 0),
                 (ev[nxt]['order'], ev[nxt]['y0'] - 1) if nxt is not None else (len(pages) - 1, L_last['h']))
        band = nearest_picture_band(path, pages, block, joined, (ev[own]['order'], ev[own]['y0']))
        if band:
            joined = sorted(joined + [band])
            merged = []
            for sp in joined:
                if merged and (sp[0], sp[1]) <= (merged[-1][2], merged[-1][3] + 2):
                    if (sp[2], sp[3]) > (merged[-1][2], merged[-1][3]):
                        merged[-1] = (merged[-1][0], merged[-1][1], sp[2], sp[3])
                else:
                    merged.append(sp)
            regions = spans_to_regions(path, pages, merged)
            info['mode'] += '+picture'
    return regions, info


def holds_picture(path, regions):
    for p, r in regions:
        n, _, area = pictures_in(page_layout(path, p), r)
        if n or area >= 3000:
            return True
    return False


def picture_bands(L):
    """Vertical extents of the pictures and drawn graphics on a page (a chart, a table, a photograph), top to bottom."""
    boxes = [b for b in L['images'] if (b[2] - b[0]) * (b[3] - b[1]) > 1500]
    for b in L['drawings']:
        w, h = b[2] - b[0], b[3] - b[1]
        if w >= L['w'] * 0.97 and h >= L['h'] * 0.97:
            continue
        if w > 20 and h > 20:
            boxes.append(b)
    bands = []
    for b in sorted(boxes, key=lambda b: b[1]):
        if bands and b[1] <= bands[-1][1] + 14:
            bands[-1][1] = max(bands[-1][1], b[3])
        else:
            bands.append([b[1], b[3]])
    return bands


def nearest_picture_band(path, pages, block, spans, own_at):
    """The picture band inside the question's block, outside the cut so far, nearest the card's own part."""
    best = None
    for order in range(block[0][0], block[1][0] + 1):
        L = page_layout(path, pages[order])
        lo = block[0][1] if order == block[0][0] else 0
        hi = block[1][1] if order == block[1][0] else L['h']
        for y0, y1 in picture_bands(L):
            if y0 < lo - 2 or y1 > hi + 2:
                continue
            if any((s[0], s[1]) <= (order, y0 + 2) and (order, y1 - 2) <= (s[2], s[3]) for s in spans):
                continue
            distance = abs(order - own_at[0]) * 2000 + abs(y0 - own_at[1])
            if best is None or distance < best[0]:
                best = (distance, (order, y0 - 3, order, y1 + 3))
    return best[1] if best else None


def precision(card, body):
    """Share of the cut's own words that the card also has: low when a cut carries somebody else's part."""
    mine = ' '.join(str(card.get(k) or '') for k in ('questionText', 'stem', 'context', 'sharedStem', 'instruction'))
    return recall(body, mine)


def measure(card, regions, info):
    body, imgs, area = '', 0, 0
    for p, r in regions:
        Lp = page_layout(info['path'], p)
        body += ' ' + text_in(Lp, r)
        i, _, a = pictures_in(Lp, r)
        imgs += i
        area += a
    info.update(ask=round(recall(card['questionText'], body), 2), stem=round(recall(card.get('stem') or '', body), 2),
                images=imgs, drawn_area=round(area), height=round(sum(r[3] - r[1] for _, r in regions), 3),
                mine=round(precision(card, body), 2))
    return info


def cuts_for_card(card, fault=None, min_ask=0.6):
    """For build.py: [(source index, [(page, r)], info)] for each attached PDF page-set of this card with no cut yet."""
    out = []
    sources = [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])
    for index, source in enumerate(sources):
        if not source or source.get('displayInline') or source.get('regions') or not source.get('pages'):
            continue
        regions, info = cut_for(card, source, wants_picture=bool(fault and fault.get('kind') in ('picture', 'table')))
        if not regions:
            out.append((index, None, dict(fail=info)))
            continue
        info = measure(card, regions, info)
        if info['ask'] < min_ask:
            out.append((index, None, dict(fail='own words not in the cut (%.2f)' % info['ask'], own=info['own'])))
            continue
        out.append((index, regions, info))
    return out
