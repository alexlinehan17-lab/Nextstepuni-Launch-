"""Any subject: a card's own cut of its attached question page, found from the paper's own numbering.

SEC papers number a question "6." or "Question 6", its parts "(a)", "(b)" and their parts "(i)", "(ii)" (some papers
put the roman level straight under the number). A card's reference, "2015 HL Section B Q3(b)(iii)", is a path through
that numbering. On the attached pages the cutter follows the printed markers down the same path and returns

  * the shared head of every level above the card's own part (the lead-in, the table, the picture), and
  * the card's own part, up to the next marker at its own level or above,

never a sibling part and never the next question (CARD-STANDARD sections 5 and 11). It measures; it does not type or
draw. When a marker is missing or the cut does not hold the card's own words, it returns a reason and no cut.
"""
import collections, functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import page_layout, corpus_path, page_count, IMAGE, is_scheme
from choices import PAGE_CHOICES
from blocks import MARKS_TOTAL, content_lines, ANSWER_LINE, band_region, pictures_in, text_in, recall, without_blank_grids, page_floor, figures, figure_facts, blank_grids, writing_boxes

ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii']
NUMBER = [re.compile(r'^(\d{1,2})\.(?=\s|$|\()'), re.compile(r'^Question\s+(\d{1,2})\b\.?', re.I), re.compile(r'^Q\.?\s?(\d{1,2})\b[.:]?'),
          re.compile(r'^\((\d{1,2})\)'),         # "(1)": listening papers
          re.compile(r'^(\d{1,2})(?=\([a-z]\))')]   # "4(c)": the number set against its letter
PAREN = re.compile(r'^\(([a-z]{1,4}|[A-H])\)')
REF = re.compile(r'\bQ\.?\s?(\d{1,2})((?:\s?\((?:[a-z]{1,4}|[A-H])\))*)(.*)$')
MORE = re.compile(r'^\s*(?:,|&|and|to|–|-|—)\s*((?:\((?:[a-z]{1,4}|[A-H])\))+)')
SECTION_HEAD = re.compile(r'^(?:[A-E]\s*\(\d+\s*marks?\)|SECTION\s+[A-Z0-9]+\b|Section\s+[A-Z0-9]+\b(?!\s+of)|PART\s+(?:[A-Z]|ONE|TWO|THREE|\d)\b)')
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
    dotted = re.search(r'\bQ\.?\s?(\d{1,2})([A-E])\b(?!\))', ref)
    if dotted:
        return [[dotted.group(1), dotted.group(2)]]         # "Q5C": part C of question 5, printed "C."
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


def leading_markers(text, styles=None):
    """The markers a line opens with: '3.  (a)  (i) State…' -> [('number','3'), ('paren','a'), ('paren','i')]."""
    out, rest = [], text.lstrip()
    for i, rx in enumerate(NUMBER):
        if styles is not None and i not in styles:
            continue
        m = rx.match(rest)
        if m:
            out.append(('number', m.group(1), i))
            rest = rest[m.end():].lstrip()
            break
    while True:
        m = PAREN.match(rest)
        if not m:
            break
        out.append(('paren', m.group(1)))
        rest = rest[m.end():].lstrip()
    return out, rest


DOTTED_LETTER = re.compile(r'^([A-E])\.\s+(?=\S)')


@functools.lru_cache(maxsize=512)
def kind_depths(path):
    """How deep each kind of label usually sits in this paper: {'number': 0, 'alpha': 1, 'roman': 2}."""
    tally = collections.defaultdict(collections.Counter)
    for ev in events(path, list(range(1, page_count(path) + 1)), number_column(path), depths={}):
        if ev['stack'] and ev['stack'][0][0] == 'number':
            for depth, (kind, _) in enumerate(ev['stack']):
                tally[kind][depth] += 1
    return {kind: c.most_common(1)[0][0] for kind, c in tally.items() if sum(c.values()) >= 3}


def events(path, pages, number_x=None, dotted_letters=False, depths=None):
    """Every marker line on the attached pages, top to bottom, with the numbering path it opens.

    The path is a stack: a number clears it; a bracketed label already in the stack's kinds closes back to that level,
    a new kind opens one level down. `number_x` (the column the paper hangs its question numbers in) keeps a numbered
    list inside a question ("1. Wheat  2. Barley") from reading as a new question.

    A page that opens inside a question shows "(iii) …" before "(c) …": read on its own, (c) would open under (iii)
    and part (iii)'s cut would carry part (c). There the paper's usual order (kind_depths) says (c) is the higher one.
    """
    if depths is None:
        depths = kind_depths(path)
    out, stack, last_alpha = [], [], None
    columns = dict(number_x) if number_x else {}
    styles = set(columns) or None
    for order, p in enumerate(pages):
        L = page_layout(path, p)
        tables = [f for f, fact in zip(figures(L), figure_facts(L)) if fact['boxy'] and not fact['image'] and not fact['prose']
                  and fact['pieces'] >= 6 and (f[2] - f[0]) * (f[3] - f[1]) < 0.45 * L['w'] * L['h']]
        page_lines = content_lines(L)
        for l in sorted(page_lines, key=lambda l: (l['y0'], l['x0'])):
            text = l['text']
            if ANSWER_LINE.match(text) and ('__' in text or '..' in text or '…' in text):
                continue
            marks, rest = leading_markers(text, styles)
            if not marks and dotted_letters and l['bold'] and DOTTED_LETTER.match(text.strip()):
                # "A.  Irish Seafood Exports": the lettered parts of a Geography Part Two question
                marks, rest = [('paren', text.strip()[0])], text.strip()[2:]
            if not marks:
                continue
            if re.match(r'^Q\.?\s?\d', text.strip()) and any(t[0] <= (l['x0'] + l['x1']) / 2 <= t[2] and t[1] <= (l['y0'] + l['y1']) / 2 <= t[3] for t in tables):
                continue                                   # "Q.5(i)" heading a table's column is not a new part
            if RULE_ONLY.match(rest) and rest.strip():
                continue                                   # "(i) ______": a slot to write in, not a part
            parens = [m[1] for m in marks if m[0] == 'paren']
            if len(parens) > 1 and len(set(parens)) == 1:
                continue                                   # "(m)  (m)": a table's units, not a part
            if not re.search(r'[A-Za-zÀ-ÿ]{2}', rest):
                # A label standing alone on its line is a part only where it could be the next one: "(m)" under a
                # table's heading is a unit, "(c)" after "(b)" is a part whose words start on the next line.
                lone = [m[1] for m in marks if m[0] == 'paren' and len(m[1]) == 1 and m[1].islower() and m[1] not in ROMANS]
                if any(not (label <= 'e' or (last_alpha and 0 < ord(label) - ord(last_alpha) <= 3)) for label in lone):
                    continue
            opened = []
            for mark in marks:
                kind, label = mark[0], mark[1]
                if kind == 'number':
                    if columns and abs(l['x0'] - columns[mark[2]]) > 24:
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
                elif stack and stack[0][0] != 'number' and k in depths:
                    stack = [s for s in stack if depths.get(s[0], 0) < depths[k]]
                stack = stack + [(k, label)]
                if k == 'alpha':
                    last_alpha = label
                opened.append(len(stack))
            if opened:
                # A part's label is sometimes set as its own line, a point or two lower than the words it labels
                # ("(i)" beside "Find the value of x°"): the part starts at the top of the whole row, or the band
                # above it would end through the top of those words.
                row = [m['y0'] for m in page_lines if m['x0'] >= l['x0'] and min(m['y1'], l['y1']) - max(m['y0'], l['y0']) > 0.5 * (l['y1'] - l['y0'])]
                top = max(l['y0'] - 5, min(row + [l['y0']]))
                out.append(dict(order=order, page=p, y0=top, y1=l['y1'], x0=l['x0'], stack=list(stack), opened=opened, text=text))
    return out


@functools.lru_cache(maxsize=512)
def number_column(path):
    """How this paper numbers its questions and where: (pattern index or None, the column the numbers hang in).

    A paper that heads its questions "Question 4" is read by that heading alone, so a numbered list inside a
    question ("1. Wheat  2. Barley") is never taken for a new question.
    """
    xs = {0: [], 1: [], 2: [], 3: [], 4: []}
    for p in range(1, page_count(path) + 1):
        L = page_layout(path, p)
        for l in content_lines(L):
            if not l['bold']:
                continue
            for i, rx in enumerate(NUMBER):
                if rx.match(l['text'].lstrip()):
                    xs[i].append(round(l['x0']))
                    break
    columns = {}
    for style, values in xs.items():
        if len(values) >= 3:
            columns[style] = max(set(values), key=lambda x: sum(1 for v in values if abs(v - x) <= 7))
    # "Question 4" headings with "1." "2." set further in: those are lists inside a question, not questions.
    if 1 in columns and 0 in columns and columns[0] > columns[1] + 10:
        del columns[0]
    return tuple(sorted(columns.items()))


def labels(stack):
    return [s[1] for s in stack]


def path_matches(stack, want):
    """The printed path equals the card's; a page that opens mid-question has no number on it, so that may be absent."""
    have = labels(stack)
    if have == want:
        return True
    # "(iii) … (iv) …" at the top of a page whose "13." and "(d)" were printed on the page before.
    return bool(stack) and stack[0][0] != 'number' and len(have) < len(want) and have == want[-len(have):]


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
    """Words, a picture or a real drawing in the band: a band left holding only the rim of a box, or only a marks
    total ("75 marks", blocks.MARKS_TOTAL), is dropped."""
    if any(l['y0'] >= y0 - 2 and l['y1'] <= y1 + 2 and not RULE_ONLY.match(l['text']) and not MARKS_TOTAL.match(' '.join(l['text'].split()))
           for l in content_lines(L)):
        return True
    if any(b[3] > y0 + 2 and b[1] < y1 - 2 for b in L['images']):
        return True
    return any(b[1] >= y0 - 2 and b[3] <= y1 + 2 and (b[2] - b[0]) > 20 and (b[3] - b[1]) > 20 and not (len(b) > 4 and b[4]) for b in L['drawings'])


def line_between(path, page, y0, y1):
    """A line of print sits in the gap between two bands (page fractions): a one-line part that belongs to neither.

    "(a) You are required to calculate:  (i) The figure for purchases  (ii) The percentage mark-up": the card for
    (ii) takes the (a) line and its own; joined across the small gap, the two bands carried (i) with them.
    """
    L = page_layout(path, page)
    a, b = y0 * L['h'], y1 * L['h']
    return any(a - 1 <= (l['y0'] + l['y1']) / 2 <= b + 1 and l['text'].strip() for l in content_lines(L))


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
        if merged and merged[-1][0] == p and r[1] - merged[-1][1][3] < 0.012 and not line_between(path, p, merged[-1][1][3], r[1]):
            q = merged[-1][1]
            merged[-1] = (p, [min(q[0], r[0]), q[1], max(q[2], r[2]), max(q[3], r[3])])
        else:
            merged.append((p, r))
    return merged


YOUR_ANSWER = re.compile(r'\b(?:explain|justify|give (?:a )?reasons? for)\s+your\s+(?:answer|choice)\b', re.I)   # an ask ("Show your work on the diagram." may close a lead-in)
LEAD_IN_KEEP = 0.8         # share of a lead-in's words the card types for the card to keep it (one printed before an earlier part)
LEAD_IN_NEAR = 24          # points: the widest gap between a lead-in (or the figure under it) and the label it opens
LEAD_IN_LEADING = 6        # points: lines further apart than this are two paragraphs


def lead_in_above(path, pages, ev, k):
    """An unlabelled lead-in printed directly above the label ev[k] opens: (order, y0, y1, text), or None.

    "Another student carried out this experiment but she measured …" printed between part (v) and part (vi): it has
    no label of its own, so read by the labels alone it is the tail of part (v), and part (vi), which it introduces,
    loses it (2021 Physics; 2026 Applied Maths; Economics, Maths). It is a lead-in when it is one paragraph that
      * ends at most LEAD_IN_NEAR points above the label, or above a figure that ends that near the label (the
        paragraph introduces the figure: "The relationship … is shown in the graph below." over the graph);
      * starts at or left of the label's own column (a part's own words, wrapped, are set further in);
      * stands apart from what is above it: the top of the page, a space to write in, a figure, or a gap wider than
        the paragraph's own leading. A paragraph that runs straight up into a labelled line is that part's words.
    """
    if not ev[k]['stack'] or 1 in ev[k]['opened']:
        return None                                        # a question's own number: what is above it is the question before
    p, top = ev[k]['page'], ev[k]['y0']
    L = page_layout(path, p)
    # The label's own line ("top" is the top of its row, set a few points higher): a line printed just above it,
    # inside those few points ("Answer (b) or (c)"), is above the label too.
    at = min([l['y0'] for l in L['lines'] if abs(l['y1'] - ev[k]['y1']) < 1 and abs(l['x0'] - ev[k]['x0']) < 2] or [top])
    marked = [e for e in ev if e['page'] == p]
    is_marker = lambda l: any(min(l['y1'], e['y1']) - max(l['y0'], e['y0']) > 0.3 * (l['y1'] - l['y0']) and l['x0'] >= e['x0'] - 3 for e in marked)
    space = list(blank_grids(L)) + [g for g in writing_boxes(L) if g[3] - g[1] >= 24]
    figs = [f for f in figures(L) if not (f[1] <= top <= f[3]) and f[2] - f[0] < 0.9 * L['w']]
    # Something to look at: a photograph, or a drawing or table with labels of its own. A box to write in that holds a
    # word or two ("Explanation:") is the end of the part before, never what a lead-in introduces.
    shown = [f for f, fact in zip(figures(L), figure_facts(L))
             if fact['image'] or not fact['boxy'] or len(re.findall(r'[A-Za-zÀ-ÿ]{2,}|\d+', fact['words'])) >= 6]
    rows = []                                              # lines grouped into rows: [y0, y1, x0, text]
    for l in sorted(content_lines(L), key=lambda l: (l['y0'], l['x0'])):
        if l['y1'] > at + 2 or RULE_ONLY.match(l['text']) or not l['text'].strip():
            continue
        cx, cy = (l['x0'] + l['x1']) / 2, (l['y0'] + l['y1']) / 2
        if not is_marker(l) and any(f[0] - 2 <= cx <= f[2] + 2 and f[1] - 2 <= cy <= f[3] + 2 for f in figs + space):
            continue                                       # a label inside a figure, a word in a box to write in
        if rows and min(l['y1'], rows[-1][1]) - max(l['y0'], rows[-1][0]) > 0.3 * (l['y1'] - l['y0']):
            r = rows[-1]
            rows[-1] = [min(r[0], l['y0']), max(r[1], l['y1']), min(r[2], l['x0']), r[3] + ' ' + l['text'], r[4] or is_marker(l)]
        else:
            rows.append([l['y0'], l['y1'], l['x0'], l['text'], is_marker(l)])
    if not rows:
        return None
    # A formula set on a line of its own, further in ("d(x) = 2 × 0·2ˣ"), has more air round it than the lines of
    # the paragraph it belongs to.
    display = lambda r: r[2] >= ev[k]['x0'] + 40 and len(r[3].strip()) <= 60

    def figure_over(y):
        """(figure, words printed beside it) for the figure that ends just above y, or None."""
        near = [f for f in figs if f[3] <= y + 3 and y - f[3] <= LEAD_IN_NEAR]
        if not near:
            return None
        f = max(near, key=lambda f: f[3])
        if f not in shown or any(r[0] >= f[3] - 2 and r[1] <= y + 2 for r in rows):
            return None                                    # a box to write in, or a line printed between it and y
        return f, any(r[1] > f[1] + 2 and r[0] < f[3] - 2 for r in rows)

    def paragraph_over(y):
        """(top, text) of the paragraph that ends just above y, if it is a lead-in's: up line by line while the lines
        are set as one paragraph, to a wider gap (a space to write in or a figure leaves one, as rows inside them
        are not counted) or the top of the page."""
        above = [r for r in rows if r[1] <= y + 2]
        if not above or y - above[-1][1] > LEAD_IN_NEAR:
            return None
        para = [above[-1]]
        for r in reversed(above[:-1]):
            if para[0][0] - r[1] > (2.3 * LEAD_IN_LEADING if display(r) or display(para[0]) else LEAD_IN_LEADING):
                break
            para.insert(0, r)
        text = ' '.join(r[3] for r in para)
        if any(x[4] for x in para):
            return None                                    # it runs up into a labelled line: that part's own words
        if para[0][2] > ev[k]['x0'] + 6:
            return None                                    # set in from the label: a part's own words, wrapped
        if len({w for w in re.findall(r'[A-Za-zÀ-ÿ]{3,}', text)}) < 4:
            return None                                    # "(25)", "Adapted from rte.ie": not a lead-in on its own
        if text.rstrip().endswith('?') or YOUR_ANSWER.search(text):
            return None                                    # "What does A.I. stand for?", "… and explain your answer.": an ask
        return para[0][0], text

    under = figure_over(at)                                # the figure the paragraph introduces, if the label sits under one
    if under and under[1]:
        # A paragraph printed beside a figure that ends right over the label ("The circuit diagram shows …" beside
        # the circuit): the paragraph and the figure. A labelled part set beside its picture runs up into its label
        # and is refused there.
        f = under[0]
        found = paragraph_over(at)
        if not found:
            return None
        y0, text = found
        if f[1] < y0 and not any(f[1] - 2 <= r[0] < y0 - 1 for r in rows):
            y0 = f[1]                                      # the figure starts higher than the words beside it
    else:
        found = paragraph_over(under[0][1] if under else at)
        if not found:
            return None
        y0, text = found
    # "The details of a customer's Job No. 482 are as follows: [table] You are required to calculate:": a lead-in
    # printed as two paragraphs round a table is one lead-in.
    while True:
        f = figure_over(y0)
        more = paragraph_over(f[0][1]) if f and not f[1] else None
        if not more:
            break
        y0, text = more[0], more[1] + ' ' + text
    if any(e is not ev[k] and y0 - 2 < e['y0'] < top - 2 for e in marked):
        return None                                        # a lead-in never holds a labelled line (one a figure's frame ran over)
    return ev[k]['order'], y0 - 1, top - 1, text


def source_path(card, source):
    fileid = source.get('sourceFileid') or card.get('paperFileid') or ''
    if not fileid or IMAGE.search(fileid):
        return None
    deferred = 'Deferred' in card.get('questionRef', '') or 'deferred' in fileid
    return corpus_path(source.get('sourceYear') or card['year'], fileid, deferred=deferred)


def cut_for(card, source, want=None, last=None, wants_picture=False, look_back=True):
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
    ev = events(path, pages, number_column(path), dotted_letters=bool(re.search(r'\bQ\.?\s?\d{1,2}[A-E]\b(?!\))', card['questionRef'])))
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
    # "B (30 marks)", "SECTION 3": a heading the numbering does not show ends the part as well.
    for order in range(own_span[0], own_span[2] + 1):
        Lp = page_layout(path, pages[order])
        for l in content_lines(Lp):
            if not ((l['bold'] and len(l['text']) <= 70 and SECTION_HEAD.match(l['text'].strip())) or l['text'].strip() in ('OR', 'NÓ', 'NÓ / OR', 'NÓ/OR', 'OU', 'ODER', 'OPPURE')):
                continue
            if (order, l['y0']) > (ev[final]['order'], ev[final]['y0'] + 6) and (order, l['y0']) < (own_span[2], own_span[3]):
                own_span = (own_span[0], own_span[1], order, l['y0'] - 1)
                break
        else:
            continue
        break
    typed = ' '.join(str(card.get(k) or '') for k in ('stem', 'questionText'))
    # A lead-in printed after this part, for the part that follows ("Another student carried out this experiment…"
    # over (vi)), is that part's: this one ends above it, unless the card's own words carry it.
    ceilings = {}
    if stop is not None:
        nxt = lead_in_above(path, pages, ev, stop)
        if nxt and (nxt[0], nxt[1]) > (ev[final]['order'], ev[final]['y1']) and (nxt[0], nxt[1]) < (own_span[2], own_span[3]) \
                and recall(nxt[3], typed) < LEAD_IN_KEEP:
            own_span = (own_span[0], own_span[1], nxt[0], nxt[1])
            ceilings[pages[nxt[0]]] = nxt[1] + 1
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
    # A lead-in above this part's label, or above a label it sits under ((c) over (c)(ii)), is this card's; one above
    # an earlier part at the same level ((vi), for (vii)) is this card's too when the card's own words carry it.
    leads, mine = [], labels(ev[own]['stack'])
    for i in range(own, -1, -1):
        if ev[i]['stack'][0] != ev[own]['stack'][0]:
            break                                          # another question
        lab = labels(ev[i]['stack'])
        line = lab == mine[:len(lab)]
        if not line and not (len(lab) <= len(mine) and lab[:-1] == mine[:len(lab) - 1]):
            continue
        lead = lead_in_above(path, pages, ev, i)
        if lead and (line or recall(lead[3], typed) >= LEAD_IN_KEEP):
            leads.append((lead[0], lead[1], lead[0], lead[2]))
        if 1 in ev[i]['opened']:
            break                                          # the question's own number
    heads, spans = bool(spans), spans + leads
    # What stands above the first marker on the first page belongs to the question only if it holds the card's stem
    # (a question that began on the page before); otherwise it is the tail of somebody else's part.
    info = dict(path=path, mode=('head+own' if heads else 'own') + ('+lead-in' if leads else ''), own=ev[own]['text'][:60])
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
    regions, beside = side_figures(path, regions, several=names_several(card), ceilings=ceilings)
    if beside:
        info['mode'] += '+beside'
    if wants_picture and not holds_picture(path, regions):
        # The picture a card points at is sometimes printed after the last part ("Study the chart below" … (i) (ii)
        # (iii) … chart). It is the question's, so every part's card needs it: take the nearest figure inside the
        # same numbered question, never one from another question.
        if ev[own]['stack'][0][0] == 'number':
            top = next((i for i in range(own, -1, -1) if 1 in ev[i]['opened']), None)
            number = ev[own]['stack'][0][1]
            # the next question's number is a higher one: "1." under a photograph after question 5 is a caption
            nxt = next((i for i in range(own + 1, len(ev)) if 1 in ev[i]['opened']
                        and not (number.isdigit() and ev[i]['stack'][0][1].isdigit() and int(ev[i]['stack'][0][1]) <= int(number))), None)
            block = ((ev[top]['order'], ev[top]['y0']) if top is not None else (0, 0),
                     (ev[nxt]['order'], ev[nxt]['y0'] - 1) if nxt is not None else (len(pages) - 1, L_last['h']))
        else:
            # No question number on the attached pages: they were attached for this one question, all of them.
            block = ((0, 0), (len(pages) - 1, L_last['h']))
        found = nearest_figure(path, pages, block, regions, (ev[own]['order'], ev[own]['y0']), wants_picture)
        if found:
            regions = sorted(regions + [found], key=lambda pr: (pages.index(pr[0]), pr[1][1], pr[1][0]))
            info['mode'] += '+picture'
        else:
            # "The picture marked Y on page 15": an attached page with no question on it, only pictures.
            import sheets
            marked = {e['order'] for e in ev}
            extra = []
            for order, p in enumerate(pages):
                Lp = page_layout(path, p)
                if order not in marked and sheets.picture_page(Lp):
                    extra += [(p, r) for r in sheets.picture_bands(Lp, sheets.pictures(Lp))]
            if extra:
                regions = sorted(regions + extra, key=lambda pr: (pages.index(pr[0]), pr[1][1], pr[1][0]))
                info['mode'] += '+picture page'
    info['numbered'] = ev[own]['stack'][0][0] == 'number'
    if wants_picture and look_back and not holds_picture(path, regions):
        # The attached page holds the card's part, but the picture it points at is printed with the question's
        # opening on an earlier page that was not attached. Read back, at most three pages, to the question's number.
        for back in (1, 2, 3):
            if pages[0] - back < 1:
                break
            earlier = cut_for(card, dict(source, pages=list(range(pages[0] - back, pages[0])) + pages), wants_picture=wants_picture, look_back=False)
            if earlier[0] and earlier[1].get('numbered') and holds_picture(path, earlier[0]):
                earlier[1]['mode'] += ' (from %d page%s before)' % (back, '' if back == 1 else 's')
                return earlier
    return regions, info


def share_inside(fig, L, r):
    """How much of a figure's box lies inside a region (0 to 1)."""
    x0, y0, x1, y1 = r[0] * L['w'], r[1] * L['h'], r[2] * L['w'], r[3] * L['h']
    w = max(0, min(fig[2], x1) - max(fig[0], x0))
    h = max(0, min(fig[3], y1) - max(fig[1], y0))
    area = max(1, (fig[2] - fig[0]) * (fig[3] - fig[1]))
    return w * h / area


def holds_picture(path, regions, prose=True):
    """A figure (photograph, chart, diagram, printed table) sits, nearly whole, inside the cut.

    prose=False leaves out a framed paragraph: reading, not something to look at.
    """
    for p, r in regions:
        L = page_layout(path, p)
        if any(share_inside(f, L, r) >= 0.7 and (prose or not fact['prose']) for f, fact in zip(figures(L), figure_facts(L))):
            return True
    return False


NAMES_A_PICTURE = re.compile(r'\b(?:photographs?|photos?|pictures?|images?|maps?|graphs?|charts?|diagrams?|illustrations?|cartoons?|drawings?|'
                             r'infographics?|posters?|fig(?:ure|\.)\s*\d+|table (?:below|above|shows?|gives?|contains?)|(?:following|this) table)\b', re.I)


def new_to_the_card(card, path, regions):
    """How many words and numbers inside the cut's figures the card's own words do not carry.

    A table the card already retells, or a framed paragraph it quotes in full, adds nothing on the card; a chart's
    labels and a table's figures that the card never mentions are what the student cannot see without it.
    """
    mine = ' '.join([str(card.get(k) or '') for k in ('stem', 'questionText')] + [str(x) for x in (card.get('questionChoices') or [])])
    have = set(re.findall(r'[0-9A-Za-zÀ-ÿ]+', mine.lower()))
    exact = set(re.findall(r'[0-9A-Za-zÀ-ÿ]+', mine))
    novel = total = 0
    for p, r in regions:
        L = page_layout(path, p)
        for f, fact in zip(figures(L), figure_facts(L)):
            if fact['prose'] or share_inside(f, L, r) < 0.7:
                continue
            if fact['image'] and len(re.findall(r'[0-9A-Za-zÀ-ÿ]+', fact['words'])) < 2:
                continue                                   # a photograph with no labels of its own
            for token in re.findall(r'[0-9A-Za-zÀ-ÿ]+', fact['words']):
                total += 1
                if (token not in exact) if len(token) == 1 else (token.lower() not in have):
                    novel += 1
    return novel, total


def figure_region(L, f, pad=3):
    """The figure's box as page fractions, with a little air, kept clear of the print set beside it.

    A picture's own box often runs wider than what it shows, so the end of a line set beside it falls inside: the
    edge then stops short of that line ("s to / on the" beside a photograph was the tail of a neighbouring part).
    """
    x0, y0, x1, y1 = f[:4]
    left = right = pad
    width = x1 - x0
    for l in content_lines(L):
        if min(l['y1'], y1) - max(l['y0'], y0) < 0.5 * (l['y1'] - l['y0']):
            continue
        middle = (l['x0'] + l['x1']) / 2
        if x0 <= middle <= x1:
            continue                                       # the figure's own label
        if middle < x0:
            if l['x1'] > x0 + 1 and l['x1'] - x0 < 0.25 * width:
                x0, left = l['x1'] + 2, 0
            elif l['x1'] <= x0 + 1:
                left = min(left, max(0, x0 - l['x1'] - 1))
        else:
            if l['x0'] < x1 - 1 and x1 - l['x0'] < 0.25 * width:
                x1, right = l['x0'] - 2, 0
            elif l['x0'] >= x1 - 1:
                right = min(right, max(0, l['x0'] - x1 - 1))
    return [round(max(0, x0 - left) / L['w'], 4), round(max(0, y0 - pad) / L['h'], 4),
            round(min(L['w'], x1 + right) / L['w'], 4), round(min(L['h'], y1 + pad) / L['h'], 4)]


PART_START = re.compile(r'^\s*(?:\(?(?:[a-z]|[ivx]{1,5}|\d{1,2})\)|\d{1,2}\.\s|Q(?:uestion)?\.?\s*\d)', re.I)


SEVERAL_PICTURES = re.compile(r'\b(?:images|photographs|photos|pictures|diagrams|graphs|charts|maps|illustrations|drawings|sketches|cartoons)\b', re.I)


def names_several(card):
    """The card's words name pictures in the plural ("the following images"): a set, printed together."""
    return bool(SEVERAL_PICTURES.search(' '.join(filter(None, [card.get('stem'), card.get('questionText')]))))


def side_figures(path, regions, several=False, ceilings=None):
    """Figures set BESIDE the text that run on past the cut: the text keeps its own column, the figure follows whole.

    A paper often sets a diagram to the right of parts (i), (ii) and (iii). A band cut at part (i)'s end would slice
    the diagram, and a band stretched to the diagram's foot would bring parts (ii) and (iii) with it.
    `several`: the card names pictures in the plural, so pictures stacked with the one beside the cut come too.
    `ceilings`: {page: y in points} the cut never grows past: the top of the next part's lead-in (lead_in_above).
    """
    out, any_beside = [], False
    for p, r in regions:
        L = page_layout(path, p)
        w, h = L['w'], L['h']
        x0, y0, x1, y1 = r[0] * w, r[1] * h, r[2] * w, r[3] * h
        pieces, extra = [[x0, y0, x1, y1]], []
        drawn = [g for g, fact in zip(figures(L), figure_facts(L)) if not fact['prose']]
        within = lambda l, g: g[0] - 2 <= (l['x0'] + l['x1']) / 2 <= g[2] + 2 and g[1] - 2 <= (l['y0'] + l['y1']) / 2 <= g[3] + 2
        # The words printed on a picture are part of it (the numbers on a spinner): only print outside every
        # picture can stand "beside" one.
        prints = [l for l in content_lines(L) if not any(within(l, g) for g in drawn)]
        for f in figures(L):
            over_band = min(f[3], y1) - max(f[1], y0)
            if over_band < 1.5 or (f[1] >= y0 - 4 and f[3] <= y1 + 4):
                continue                                   # not in this band, or whole inside it
            nick = over_band < 6                           # it only brushes the band: keep clear of it, do not fetch it
            beside = [l for l in prints if l['y1'] > max(f[1], y0) and l['y0'] < min(f[3], y1) and not within(l, f)]
            if nick and not beside:
                continue
            if not beside:
                # The band's edge only nicks the figure (the rim of the next part's frame, the foot of the picture
                # above): move the edge off it. A ruled table that starts in the band and runs past its foot is the
                # question's own, cut short by a row that reads like a marker: take it to its end.
                piece = max(pieces, key=lambda q: min(f[3], q[3]) - max(f[1], q[1]))
                over = min(f[3], piece[3]) - max(f[1], piece[1])
                if over <= 0:
                    continue
                if over < 0.3 * (f[3] - f[1]):
                    if f[1] > piece[1] + 6 and f[3] > piece[3]:
                        edge = f[1] - 2
                        through = [l['y1'] for l in prints if l['y0'] < edge < l['y1'] and not within(l, f)]
                        piece[3] = max([edge] + [y + 1.5 for y in through])    # never through a line of print
                    elif f[3] < piece[3] - 6 and f[1] < piece[1]:
                        edge = f[3] + 2
                        through = [l['y0'] for l in prints if l['y0'] < edge < l['y1'] and not within(l, f)]
                        piece[1] = min([edge] + [y - 1.5 for y in through])
                elif f[1] >= piece[1] - 2 and f[3] > piece[3] and f[3] - piece[3] < 0.25 * h:
                    piece[3] = min(f[3] + 3, page_floor(L) - 1, (ceilings or {}).get(p, h))
                continue
            if f[0] >= max(l['x1'] for l in beside) - 4:
                cut = ('right', f[0] - 5)
            elif f[2] <= min(l['x0'] for l in beside) + 4:
                cut = ('left', f[2] + 5)
            else:
                continue                                   # the text runs across the figure's columns: leave the band be
            last = pieces[-1]
            if not nick and last[3] < f[3] - 2:
                # The figure runs on below the band and so does the print beside it: the last items of a list whose
                # band ended at a part printed inside the figure's frame. Lines that follow on without a gap and do
                # not open a part belong to the band.
                edge = last[3]
                for l in sorted(prints, key=lambda l: l['y0']):
                    if within(l, f) or l['y1'] <= edge - 1 or l['y0'] >= f[3] or l['x0'] < last[0] - 2 or l['x1'] > last[2] + 2:
                        continue
                    if not (l['x1'] <= f[0] + 2 if cut[0] == 'right' else l['x0'] >= f[2] - 2):
                        continue
                    row = [m for m in prints if min(m['y1'], l['y1']) - max(m['y0'], l['y0']) > 0.5 * (l['y1'] - l['y0']) and m['x0'] <= l['x0']]
                    if l['y0'] - edge > 5 or ANSWER_LINE.match(l['text']) or any(PART_START.match(m['text']) for m in row):
                        break                              # a gap, a line to write on, or the next part (its label may be set apart)
                    if l['y0'] >= (ceilings or {}).get(p, h) - 1:
                        break                              # the next part's lead-in
                    edge = max(edge, l['y1'] + 1.5)
                last[3] = edge
                beside = [l for l in prints if l['y1'] > max(f[1], y0) and l['y0'] < min(f[3], max(y1, edge)) and not within(l, f)]
            top = min(f[1] - 2, min(l['y0'] for l in beside) - 1.5)
            foot = f[3] + 2
            straddled = [l['y1'] for l in beside if l['y0'] < foot < l['y1']]
            if straddled:
                foot = max(straddled) + 1.5                # never end the narrow piece through a line of print
            made = []
            for q in pieces:                               # every piece level with the figure keeps to its own column
                t, b = max(q[1], top), min(q[3], foot)
                if b - t <= 1:
                    made.append(q)
                    continue
                if q[3] - b <= 6:
                    b = q[3]
                if t - q[1] > 6:
                    made.append([q[0], q[1], q[2], t])
                else:
                    t = q[1]
                mid = [q[0], t, q[2], b]
                if cut[0] == 'right':
                    mid[2] = min(mid[2], cut[1])
                else:
                    mid[0] = max(mid[0], cut[1])
                if mid[2] - mid[0] >= 20:
                    made.append(mid)
                if q[3] - b > 6:
                    made.append([q[0], b, q[2], q[3]])     # full width again under the figure
            pieces = made
            if not nick:
                extra.append(f)
                any_beside = True
        if several and extra:
            # Pictures stacked in one column are one set ("the following images": A above B): where one stands
            # beside the cut, the others standing directly over or under it come too.
            facts = dict(zip(map(tuple, figures(L)), figure_facts(L)))
            grew = True
            while grew:
                grew = False
                for g in figures(L):
                    if any(tuple(g) == tuple(e) for e in extra) or facts[tuple(g)]['prose']:
                        continue
                    if any(pp == p and share_inside(g, L, rr) >= 0.7 for pp, rr in regions):
                        continue                           # already whole inside another piece of this cut
                    if any(min(g[2], e[2]) - max(g[0], e[0]) >= 0.6 * min(g[2] - g[0], e[2] - e[0])
                           and (-14 <= g[1] - e[3] <= 24 or -14 <= e[1] - g[3] <= 24) for e in extra):
                        extra.append(g)
                        grew = True
        merged = True
        while merged:                                      # two figures whose boxes run into each other are drawn as one
            merged = False
            for i in range(len(extra)):
                for j in range(i + 1, len(extra)):
                    a, b = extra[i], extra[j]
                    ix, iy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
                    if ix > 0 and iy > 0 and ix * iy > 0.2 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])):
                        extra[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                        del extra[j]
                        merged = True
                        break
                if merged:
                    break
        # A piece left with nothing printed in it (the band beside a figure, after the figure moved out) is dropped.
        holds = lambda q: any(q[0] - 2 <= (l['x0'] + l['x1']) / 2 <= q[2] + 2 and q[1] - 1 <= (l['y0'] + l['y1']) / 2 <= q[3] + 1 for l in content_lines(L)) \
            or any(min(g[2], q[2]) - max(g[0], q[0]) > 4 and min(g[3], q[3]) - max(g[1], q[1]) > 4 for g in figures(L))
        if len(pieces) > 1 or extra:
            pieces = [q for q in pieces if holds(q)] or pieces[:1]
        extra = [figure_region(L, e) for e in sorted(extra, key=lambda e: e[1])]
        for upper, lower in zip(extra, extra[1:]):         # one under the other: the second starts where the first ends
            if lower[1] < upper[3] < lower[3] and min(upper[2], lower[2]) - max(upper[0], lower[0]) > 0.5 * min(upper[2] - upper[0], lower[2] - lower[0]):
                lower[1] = upper[3]
        for q in pieces:
            out.append((p, [round(q[0] / w, 4), round(q[1] / h, 4), round(q[2] / w, 4), round(q[3] / h, 4)]))
        for e in extra:
            if not any(pp == p and abs(e[1] - rr[1]) < 0.002 and abs(e[0] - rr[0]) < 0.002 for pp, rr in out):
                out.append((p, e))
    return out, any_beside


def nearest_figure(path, pages, block, regions, own_at, kind='picture'):
    """The figure inside the question's block, not yet in the cut, nearest the card's own part: (page, region).

    Figures that sit side by side are one (two rectangles of a scale drawing, a graph and its key). A card whose
    words name a table is given a ruled table before a drawing, and the other way round.
    """
    best = None
    for order in range(block[0][0], block[1][0] + 1):
        L = page_layout(path, pages[order])
        lo = block[0][1] if order == block[0][0] else 0
        hi = block[1][1] if order == block[1][0] else L['h']
        bands = []
        for f, fact in sorted(zip(figures(L), figure_facts(L)), key=lambda ff: ff[0][1]):
            if not (lo <= (f[1] + f[3]) / 2 <= hi) or fact['prose']:
                continue                                   # a figure belongs to the block its middle is in
            if any(p == pages[order] and share_inside(f, L, r) >= 0.7 for p, r in regions):
                continue
            table = fact['boxy'] and not fact['image']
            if bands and f[1] <= bands[-1][0][3] - 4 and bands[-1][1] == table:
                q = bands[-1][0]
                bands[-1][0] = [min(q[0], f[0]), q[1], max(q[2], f[2]), max(q[3], f[3])]
            else:
                bands.append([list(f), table])
        for f, table in bands:
            if (f[2] - f[0]) * (f[3] - f[1]) < 2500:
                continue
            # distance in reading order, with a page turn counted as a page
            distance = abs((order - own_at[0]) * L['h'] + (f[1] - own_at[1]))
            wrong_kind = 1 if (kind == 'table') != table else 0
            if best is None or (wrong_kind, distance) < best[0]:
                best = ((wrong_kind, distance), (pages[order], figure_region(L, f)))
    return best[1] if best else None


NAMED_FIGURE = re.compile(r'\b(Figure|Fig\.|Photograph|Photo|Image|Picture|Diagram|Table|Map|Graph|Chart|Illustration)s?\s+([A-Z]|\d{1,2})\b')


def figure_name(kind, label):
    kind = kind.lower().rstrip('.')
    return ('figure' if kind == 'fig' else 'photograph' if kind == 'photo' else kind, label)


def named_figures(card, path, pages, regions, reach=10):
    """Figures the card names ("Figure 5", "Table 2") that the cut does not hold, found by their printed caption
    elsewhere in the same paper: a case study's figures are printed pages before the questions on them.
    [(page, region)], the figure with its caption."""
    words = ' '.join(str(card.get(k) or '') for k in ('stem', 'questionText'))
    names = {figure_name(m.group(1), m.group(2)) for m in NAMED_FIGURE.finditer(words) if m.group(0)[0].isupper()}
    if not names:
        return []
    found = {}
    total = page_count(path)
    for p in range(max(1, min(pages) - reach), min(total, max(pages) + 2) + 1):
        L = page_layout(path, p)
        figs = [f for f, fact in zip(figures(L), figure_facts(L)) if not fact['prose'] and (f[2] - f[0]) * (f[3] - f[1]) >= 5000]
        for l in content_lines(L):
            m = NAMED_FIGURE.match(l['text'].strip())
            if not m:
                continue
            name = figure_name(m.group(1), m.group(2))
            if name not in names:
                continue
            cx = (l['x0'] + l['x1']) / 2
            near = None
            for f in figs:
                dy = max(f[1] - l['y1'], l['y0'] - f[3], 0)
                dx = max(f[0] - cx, cx - f[2], 0)
                if dy <= 40 and dx <= 30 and (near is None or dy + dx < near[0]):
                    near = (dy + dx, f)
            if not near:
                continue
            f = near[1]
            box = [min(f[0], l['x0']), min(f[1], l['y0']), max(f[2], l['x1']), max(f[3], l['y1'])]
            inside = any(q == p and r[1] * L['h'] <= (l['y0'] + l['y1']) / 2 <= r[3] * L['h'] for q, r in regions)
            gap = abs(p - min(pages))
            if name not in found or (inside, gap) < found[name][0]:
                found[name] = ((inside, gap), None if inside else (p, figure_region(L, box, pad=4)))
    return [hit for _, hit in found.values() if hit]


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
                mine=round(precision(card, body), 2), picture=holds_picture(info['path'], regions))
    info['novel'], info['figure_words'] = new_to_the_card(card, info['path'], regions)
    # The printed question's own words name a picture and the cut holds one: the second way a card is found.
    info['names_picture'] = bool(NAMES_A_PICTURE.search(body)) and holds_picture(info['path'], regions, prose=False)
    return info


def cuts_for_card(card, fault=None, min_ask=0.6):
    """For build.py: [(source index, [(page, r)], info)] for each attached PDF page-set of this card with no cut yet."""
    out = []
    sources = [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])
    choice = PAGE_CHOICES.get(card['id'])
    for index, source in enumerate(sources):
        if not source or source.get('displayInline') or not source.get('pages'):
            continue
        # The author's own regions stand, unless the cut itself was read off the paper by hand.
        if source.get('regions') and not (choice and choice.get('regions') and choice.get('source', 0) == index):
            continue
        if is_scheme(source):
            continue                                       # the marking scheme is the answer, never the card's face
        if choice and choice.get('source', 0) == index:
            path = source_path(card, source)
            if choice.get('regions') or choice.get('whole'):
                if choice.get('regions'):
                    regions = [(r[0], list(r[1:])) for r in choice['regions']]
                else:
                    pages = choice['pages']
                    regions = spans_to_regions(path, pages, [(0, 0, len(pages) - 1, page_layout(path, pages[-1])['h'])])
                out.append((index, regions, measure(card, regions, dict(path=path, mode='read off the paper', own=choice['why'][:60]))))
                continue
            source = dict(source, pages=choice['pages'])
        kind = (fault or {}).get('kind') if (fault or {}).get('kind') in ('picture', 'table') else False
        # A card that names its figure ("Figure 5") is given that figure, found by its caption, before any nearby one.
        names = bool(fault) and any(m.group(0)[0].isupper() for m in NAMED_FIGURE.finditer(' '.join(str(card.get(k) or '') for k in ('stem', 'questionText'))))
        regions, info = cut_for(card, source, wants_picture=False if names else kind)
        if not regions:
            out.append((index, None, dict(fail=info)))
            continue
        if names:
            named = named_figures(card, info['path'], sorted({p for p, _ in regions}), regions)
            if named:
                regions = sorted(named, key=lambda pr: (pr[0], pr[1][1])) + regions
                info['mode'] += '+named figure'
            elif kind and not holds_picture(info['path'], regions):
                regions, info = cut_for(card, source, wants_picture=kind)
        if choice and choice.get('source', 0) == index and choice.get('add'):
            regions = sorted([(r[0], list(r[1:])) for r in choice['add']] + regions, key=lambda pr: (pr[0], pr[1][1]))
            info['mode'] += '+read off the paper'
        info = measure(card, regions, info)
        if info['ask'] < min_ask:
            out.append((index, None, dict(fail='own words not in the cut (%.2f)' % info['ask'], own=info['own'])))
            continue
        out.append((index, regions, info))
    return out
