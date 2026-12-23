#!/usr/bin/env python3
"""
Junior Cycle English: read a question paper into the asks it prints (the census).

    python3 scripts/markbank/authoring/jc_english_paper.py 2026 higher [--json]

The denominator is the paper. Every printed ask is a leaf:
  - a lettered part, (a) to (h), under a numbered question; or
  - the numbered question itself when it prints no lettered part (Higher 2026
    Q2, Q3, Q4 ...). Counting "(a)" labels alone misses these, which is why the
    census walks QUESTIONS first and letters second.
Unlettered bullets inside a question ("Give your film a name." / "Describe two
scenes ...") stay inside their leaf here; the card builder splits a leaf only
where the scheme gives separate marks to things answered separately
(CARD-STANDARD section 5), and it records that split against this census.

What the reader takes from the page (2022 onward layout; 2017-2019 print a
different header and must be checked before they are read with this):
  - "Question N" bold at the left margin with "(M marks)" on the same line;
  - the grey section banner "Section A  <title>  35 marks";
  - a part label "(a)" in bold at the left margin, its words indented after it;
  - tick-box options: a line with a drawn square to its right on the same line
    ("True"/"False" pairs print two squares on one line);
  - answer areas: drawn boxes, label strips and ruled lines. Text inside them
    ("Optional Rough Work", "Title of film:") is answer furniture, not the ask;
  - printed source material (review, extract, poem, poster, drama extract):
    everything between a section banner and the section's first question, and
    any text left above a question's header on a following page.

Wingdings: the paper prints its tick as Wingdings 0xFC ("putting a tick (✓)").
The text layer carries it as U+F0FC; it is read as U+2713, which is what the
rendered page shows. 2019's Ordinary scheme sets each tick with a Wingdings
space after it (U+F020), read as a space. Any OTHER Wingdings glyph stops the
reader, so a later paper cannot slip a symbol through unread.
"""
import json
import os
import re
import sys

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CORPUS = os.path.expanduser('~/Documents/Nextstepuni-Launch-/paper-trail-corpus')
LEVEL_CODE = {'higher': 'A', 'ordinary': 'G'}
LEVEL_TOKEN = {'higher': 'hl', 'ordinary': 'ol'}

WINGDINGS = {0xF0FC: '✓', 0xF020: ' ', 0x20: ' '}  # 2017 HL scheme sets the space after a tick as a plain U+0020

QUESTION = re.compile(r'^Question\s+(\d+)(?:\s+\((\d+)\s*[Mm]arks?\)|\s+(\d+)\s*[Mm]arks?)?$')  # 2025 HL Q5: "Question 5 (25 marks)" in one run; 2017 OL Q16 "Question 16 ... 10 marks"
MARKS = re.compile(r'^\((\d+)\s*[Mm]arks?\)$')  # 2025 HL Q8 prints "(15 Marks)"
BARE_MARKS = re.compile(r'^(\d+)\s*[Mm]arks?$')  # 2018 prints "15 marks" (HL Q4 "20 Marks") at the right of the header
RULED = re.compile(r'\s*_{3,}\s*')  # 2018 types its answer lines as underscores, under the ask and after "Title of novel:"
PART_MARKS = re.compile(r'\s*\((\d+)\)$')  # 2018 HL Q8 ends each part's ask with its marks: "... your chosen moments. (30)"
CIRCLE = re.compile(r'\bcircle the one\b', re.I)
CHOICE_PAIR = re.compile(r"([\w’']+) / ([\w’']+)")
EXAMPLE = 'The first example has been completed for you.'  # 2018 HL Q7: part (a) is answered on the paper
LABEL = re.compile(r'^\(([a-h])\)\s*(.*)$')
# 2017 HL Q5 "write the letter corresponding to the correct answer in the appropriate box", OL Q1 "Place the correct
# letter in the box provided.": each part prints its options lettered "A." to "D.", one box beside them for the letter
LETTER_BOX = re.compile(r'write the letter corresponding to the correct answer|Place the correct letter in the box')
LETTERED = re.compile(r'^[A-D]\.\s+\S')
# 2017 HL Q4 "Indicate whether the use of apostrophes in each of the following sentences is:" over its key, "Correct"
# beside a box holding a tick, "Or", "Incorrect" beside a box holding an x: the two words are each part's options
KEY_WORDS = ('Correct', 'Incorrect')
KEY_MARKS = ('\u2713', 'x', 'Or')
SECTION = re.compile(r'^Section\s+([A-H])\b\s*(.*?)\s*(\d+)\s*marks\s*$')
FURNITURE = re.compile(
    r'^(Junior Cycle Final Examination \d{4}(?: \d{1,2})?|English\s+[–‐-]\s+(Higher|Ordinary) [Ll]evel|\d{1,2}|'  # 2018: "English ‐ Higher Level" (U+2010)
    r'Additional [Ww]riting [Ss]pace\..*|Optional [Rr]ough [Ww]ork|Suggested time for Section [A-H]: \d+ minutes|'
    r'Answering space for this question continues on page \d+\.|Do not write on this page|'
    r'This question continues on the next page\.?|Answer space for part \([a-h]\)\.?|'  # 2023 HL Q5's box label; 2019 HL Q8 ends it "."
    r'\(Rough work and answer space for part \([a-h]\) start on page \d+\.\)|Answer part \([a-h]\))$'  # 2017 HL Q3
    r'|^\*\d{4}J\d{3}[AG]\d[A-Z]{2}\d*\*$')  # 2019 prints the booklet's barcode text at each page foot: "*2019J002G1EL2228*"
# 2023 HL Q8: "Starting with Step 1 below" and its first answer box opens "Step 1: It was an ordinary day for Alex
# until…": the opening line the answer starts from. The empty "Step 2:" and "Step 3:" are box labels.
STEP_PROMPT = re.compile(r'^Step \d+: \S.*$')



def framed_slice(img, pg):
    """2017 HL Q2's poster is printed as ten stacked slices inside its own frame: a slice is the picture, not the
    background of an answer box, when the slices stacked with it fill that frame."""
    stack = fitz.Rect(img)
    grew = True
    while grew:
        grew = False
        for o in pg['images']:
            if abs(o.x0 - stack.x0) < 2 and abs(o.x1 - stack.x1) < 2 and (abs(o.y1 - stack.y0) < 2 or abs(o.y0 - stack.y1) < 2):
                stack, grew = stack | o, True
    if stack == fitz.Rect(img):
        return False
    # the frame holds the stacked picture and no printed words (a rough-work panel prints its label)
    return any((b + (-6, -6, 6, 6)).contains(stack) and stack.height > 0.9 * b.height
               and not any(b.contains(fitz.Rect(l.x0, l.y0, l.x1, l.y1)) for l in pg['lines'])
               for b in pg['boxes'])


def paper_path(year, level, kind='exampapers'):
    return os.path.join(CORPUS, kind, str(year), f'JC002{LEVEL_CODE[level]}LP000EV.pdf')


def fileid(year, level):
    return f'JC002{LEVEL_CODE[level]}LP000EV'


POINTER = re.compile(r'^Part \([a-h]\) of this question is on page \d+\.?$')
ANSWER_SPACE = re.compile(r'\s*Answering space for this question continues on page \d+\.')
CAPTION = re.compile(r'^(Poster|Image|Picture|Photograph|Photo|Cartoon)(?: [A-Z0-9](?: \1 [A-Z0-9])*|: [A-Z].*)$')  # 2024 OL Q5 "Poster: What to wear in Antarctica: Then and Now"


def clean(text):
    """Booklet furniture printed inside a question's own line is not the ask
    ("Answering space for this question continues on page 12." in 2026 OL Q5)."""
    # 2024 schemes set each bullet as the Symbol font's private-use glyph U+F0B7: read as "•"
    return re.sub(r'\s+', ' ', ANSWER_SPACE.sub('', text.replace('\uf0b7', '•'))).strip()


def span_text(span):
    out = []
    for ch in span['chars']:
        code = ord(ch['c'])
        if 'Wingdings' in span['font']:
            if code not in WINGDINGS:
                raise SystemExit(f'unread Wingdings glyph U+{code:04X} at {[round(v) for v in ch["bbox"]]}')
            out.append(WINGDINGS[code])
        else:
            out.append(ch['c'])
    return ''.join(out)


class Line:
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'text', 'bold', 'lead_bold', 'cols', 'ruled')

    def __init__(self, page, bbox, text, bold, lead_bold=None, cols=None, ruled=False):
        self.page = page
        self.ruled = ruled  # the line printed an answer line typed as underscores (2018), taken out of its text
        self.cols = cols  # the line's words with their extents, [(x0, x1, text)], when it has two or more
        self.x0, self.y0, self.x1, self.y1 = bbox
        self.text = text
        self.bold = bold
        # the first printed run is bold: a scheme prints "(b)" bold before a regular-weight quotation
        self.lead_bold = bold if lead_bold is None else lead_bold

    def __repr__(self):
        return f'<p{self.page} y{round(self.y0)} x{round(self.x0)} {self.text[:40]!r}>'


_RAW = {}


def rawdict(page):
    """One extraction per page per run: repeated rawdict extraction of the same
    document crashed PyMuPDF (segmentation fault) on 15 Dec 2026."""
    key = (page.parent.name, page.number)
    if key not in _RAW:
        _RAW[key] = page.get_text('rawdict')
    return _RAW[key]


def painted_over(page):
    """Text a later white fill covers: in the text layer, not on the page. 2018 OL Q13 left an earlier "(c) Describe
    what happens ..." under its answer box; its scheme left a "(d) What answer do you ..." under Table 6."""
    whites = [(d['seqno'], d['rect']) for d in page.get_drawings()
              if d.get('fill') == (1.0, 1.0, 1.0) and d['rect'].width > 20 and d['rect'].height > 10]
    if not whites:
        return []
    out = set()
    for span in page.get_texttrace():
        later = [w for seq, w in whites if seq > span['seqno']]
        if not later:
            continue
        for ch in span['chars']:  # glyph by glyph: one trace span can run down a whole page
            b = ch[3]
            mid = fitz.Point((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            if any(w.contains(mid) for w in later):
                out.add((round(mid.x), round(mid.y)))
    return out


def page_lines(page, pno):
    """Text lines of one page, top to bottom. A visual line split into two
    blocks (label "(a)" and its words) stays as two Lines: the label test needs it."""
    out = []
    hidden = painted_over(page)
    for block in rawdict(page)['blocks']:
        if block['type'] != 0:
            continue
        for line in block['lines']:
            text = ''.join(span_text(s) for s in line['spans'])
            # 2018 types its answer lines as underscores, under an ask and after "Title of novel:", in paper and scheme
            ruled = bool(RULED.search(text))
            text = clean(RULED.sub(' ', text))
            if not text or re.fullmatch(r'[:;.,]', text):
                continue
            runs = [s for s in line['spans'] if span_text(s).strip()]
            if hidden and all(any((round((c['bbox'][0] + c['bbox'][2]) / 2) + dx, round((c['bbox'][1] + c['bbox'][3]) / 2) + dy)
                                  in hidden for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                              for s in runs for c in s['chars'] if c['c'].strip()):
                continue
            bold = all('Bold' in s['font'] for s in runs)
            # The line starts where its first printed character does: 2025 OL Q2 sets each option after a run of
            # blank characters from the margin ("                     Maybe" begins at x 57, prints at x 113).
            first = next(ch for s in runs for ch in s['chars'] if ch['c'].strip())
            bbox = (max(line['bbox'][0], first['bbox'][0]),) + tuple(line['bbox'][1:])
            # 2018 HL Q2 sets its three options on one line, a run of blanks between them, each over its box
            cols, prev = [], None
            for s in runs:
                for ch in s['chars']:
                    if not ch['c'].strip() or ch['c'] == '\xa0':
                        continue
                    if prev is None or ch['bbox'][0] - prev > 1.2:
                        cols.append([ch['bbox'][0], ch['bbox'][2], ch['c']])
                    else:
                        cols[-1][1] = ch['bbox'][2]
                        cols[-1][2] += ch['c']
                    prev = ch['bbox'][2]
            out.append(Line(pno, bbox, text, bold, 'Bold' in runs[0]['font'], cols if len(cols) > 1 else None, ruled))
    out.sort(key=lambda l: (round(l.y0), l.x0))
    # 2025 HL Q9 prints a bullet "•" as its own run, its words 28 pt to the right on the same line.
    merged = []
    for l in out:
        prev = merged[-1] if merged else None
        # 2024 schemes print the bullet 3 pt above its words' line top (Q2's grid: y 552 against 555).
        if prev is not None and prev.text == '•' and abs(prev.y0 - l.y0) < 4 and 0 < l.x0 - prev.x1 < 40:
            merged[-1] = Line(pno, (prev.x0, min(prev.y0, l.y0), l.x1, max(prev.y1, l.y1)), '• ' + l.text, l.bold, prev.lead_bold)
            continue
        merged.append(l)
    return merged


def page_shapes(page):
    """Squares (tick boxes), answer boxes, ruled answer lines, label strips, the banner, and pictures."""
    squares, boxes, rules, banners = [], [], [], []
    for d in page.get_drawings():
        r = d['rect']
        if 6 < r.width < 20 and 6 < r.height < 20:
            squares.append(r)
        elif r.width > 400 and 15 < r.height < 40 and d.get('fill') and d['fill'] != (1.0, 1.0, 1.0):
            banners.append(r)
        elif r.width > 200 and r.height >= 30:
            # An answer area. A printed table's rows (the 2026 Ordinary drama
            # extract is set as a table, one speech per row) are under 30 high
            # and hold the source's words, so they are never answer areas.
            boxes.append(r)
        elif r.width > 200 and r.height < 2.5:
            rules.append(r)
    images, strips = [], []
    for info in page.get_image_info():
        r = fitz.Rect(info['bbox'])
        if r.width > 400 and r.height < 25 or r.width > 100 and r.height < 20:
            strips.append(r)   # a printed answer-label field ("Name of film:"; 2024 OL Q6 "Chosen picture:" is 132 wide)
        elif r.width > 20 and r.height > 20:
            images.append(r)
    return {'squares': squares, 'boxes': boxes, 'rules': rules, 'banners': banners, 'images': images, 'strips': strips}


def is_label(line):
    """A part label "(a)": bold at the left (its words may follow in regular weight in the same run, 2025 OL
    Q1(b)); 2025 OL Q2 indents its labels to x 85-88, its options start at x 113."""
    return bool(LABEL.match(line.text)) and line.lead_bold and line.x0 < 95


def inside(line, rects, pad=1.5):
    for r in rects:
        if line.x0 >= r.x0 - pad and line.x1 <= r.x1 + pad and line.y0 >= r.y0 - pad and line.y1 <= r.y1 + pad:
            return True
    return False


def squares_under(line, squares):
    """2018 HL Q2: options set side by side on one line, each with its box just below it. One box per option."""
    if not line.cols:
        return None
    under = []
    for s in squares:  # 2018 draws each box twice, a pixel apart
        if -3 <= s.y0 - line.y1 < 10 and not any(abs(s.x0 - u.x0) < 3 and abs(s.y0 - u.y0) < 3 for u in under):
            under.append(s)
    if len(under) < 2:
        return None
    under.sort(key=lambda s: s.x0)
    # the options are the runs of words set apart by a wide blank (2018 HL Q2(d): 14 pt, a word space is 3),
    # one run over each box; a sentence over True/False boxes (2026 OL Q10) has no wide blank and is no option
    groups = [[line.cols[0]]]
    for w in line.cols[1:]:
        if w[0] - groups[-1][-1][1] >= 10:
            groups.append([])
        groups[-1].append(w)
    if len(groups) != len(under) or any(not (g[0][0] - 30 <= (b.x0 + b.x1) / 2 <= g[-1][1] + 30)
                                        for g, b in zip(groups, under)):
        return None
    return [(b, ' '.join(w[2] for w in g)) for b, g in zip(under, groups)]


def has_square_right(line, squares):
    cy = (line.y0 + line.y1) / 2
    return [s for s in squares if s.x0 > line.x0 and abs((s.y0 + s.y1) / 2 - cy) < 7]


_OPEN = {}  # documents stay open for the run: PyMuPDF crashes when one is collected while its pages are still in use


def open_pdf(path):
    if path not in _OPEN:
        _OPEN[path] = fitz.open(path)
    return _OPEN[path]


def read(year, level):
    doc = open_pdf(paper_path(year, level))
    pages = []
    for pno in range(1, doc.page_count + 1):
        page = doc[pno - 1]
        shapes = page_shapes(page)
        lines = []
        plines = page_lines(page, pno)
        for li, line in enumerate(plines):
            # 2017 OL Q11 prints "Headline:" over two drawn answer lines (2018 typed them as underscores)
            drawn = len(line.text.split()) <= 3 and any(r.width > 400 and 0 < r.y0 - line.y1 < 30 for r in shapes['rules'])
            if (line.ruled or drawn) and line.text.endswith(':') and not any(
                    LABEL.fullmatch(k.text) and is_label(k) and abs(k.y0 - line.y0) < 3 for k in lines[-1:]):
                after = plines[li + 1] if li + 1 < len(plines) else None
                if not (after and not after.ruled and after.text.endswith('?') and after.y0 - line.y1 < 30):
                    continue  # "Title of novel: ____", "Conversation for picture: ___": the answer's own label (2018)
                # 2018 OL Q8(c) asks its second question under "Name of character: ____": that label is part of the ask
            if FURNITURE.match(line.text) and (line.y0 > 740 or line.text.startswith(('Additional', 'Optional', 'Suggested', 'Answering', 'Do not', 'This question', 'Answer space',
                                                                                    '(Rough work', 'Answer part'))):
                continue
            if inside(line, shapes['boxes']) or inside(line, shapes['strips']):
                if STEP_PROMPT.match(line.text):
                    lines.append(line)
                elif is_label(line) or any(is_label(k) and abs(k.y0 - line.y0) < 3 for k in lines[-1:]):
                    # 2025 OL Q12(c) prints "(c)   Book Review" at the top of its own answer box; 2022 HL Q3 prints
                    # each sentence to be corrected beside its letter there ("(a)   I cannot except that ...").
                    lines.append(line)
                continue
            # (2019 HL Q7 centres "Citation for the award‐winning novel" over (a)'s answer box: a centred heading of
            # any length just above a box is the box's label)
            if ((len(line.text.split()) <= 4 or line.x0 > 150) and not line.text.endswith(('.', '?', '!'))
                    and not line.text.startswith('•')
                    and any(0 <= b.y0 - line.y1 < 16 and b.x0 - 5 <= line.x0 <= b.x1 for b in shapes['boxes'])
                    and not LABEL.match(line.text) and not QUESTION.match(line.text) and not MARKS.match(line.text)
                    and not any(LABEL.fullmatch(k.text) and is_label(k) and abs(k.y0 - line.y0) < 3 for k in lines[-1:])):
                # (2023 OL Q13 prints "(a)   Headline for report" over its box: beside a part's letter, the words are
                # the part's ask)
                continue  # an answer area's printed label just above it ("Scene 1", "Title of film:")
            lines.append(line)
        pages.append({'no': pno, 'w': page.rect.width, 'h': page.rect.height, 'lines': lines, **shapes})
    return doc, pages


def census(year, level):
    """The printed asks of one paper, with everything a card needs to lift."""
    doc, pages = read(year, level)
    sections, questions, events = [], [], []
    section = None
    for pg in pages:
        for line in pg['lines']:
            if inside(line, pg['banners']):
                # The banner prints "Section A", its title and its marks as separate text runs.
                row = ' '.join(l.text for l in pg['lines'] if inside(l, pg['banners']) and abs(l.y0 - line.y0) < 6)
                m = SECTION.match(row)
                if m and (not sections or sections[-1]['id'] != m.group(1)):
                    section = {'id': m.group(1), 'title': m.group(2).strip(), 'marks': int(m.group(3)), 'page': pg['no'], 'y': line.y0}
                    sections.append(section)
                    events.append(('section', pg, line, section))
                continue
            if line.text == 'Acknowledgements':
                events.append(('end', pg, line, None))
                section = None
                continue
            q = QUESTION.match(line.text)
            if q and line.bold and line.x0 < 75:
                marks = int(q.group(2) or q.group(3)) if (q.group(2) or q.group(3)) else next((int(MARKS.match(l.text).group(1)) for l in pg['lines']
                                                             if MARKS.match(l.text) and abs(l.y0 - line.y0) < 6), None)
                if marks is None:
                    marks = next((int(BARE_MARKS.match(l.text).group(1)) for l in pg['lines']
                                  if BARE_MARKS.match(l.text) and abs(l.y0 - line.y0) < 6 and l.x0 > 300), None)
                if marks is None:
                    # "(20 marks)" may sit on the next line when the header wraps (2026 OL Q7 scheme).
                    nxt = [l for l in pg['lines'] if l.y0 > line.y0 and MARKS.match(l.text)]
                    marks = int(MARKS.match(nxt[0].text).group(1)) if nxt and nxt[0].y0 - line.y0 < 30 else None
                questions.append({'n': int(q.group(1)), 'marks': marks, 'section': section['id'] if section else None,
                                  'page': pg['no'], 'y': line.y0, 'stem': [], 'parts': [], 'bullets': []})
                events.append(('question', pg, line, questions[-1]))
                continue
            if MARKS.match(line.text):
                continue
            if (BARE_MARKS.match(line.text) and line.x0 > 300 and questions and questions[-1]['page'] == pg['no']
                    and abs(questions[-1]['y'] - line.y0) < 6):
                continue  # the header's own marks (2018)
            lab = LABEL.match(line.text)
            if lab and is_label(line) and questions and POINTER.match(lab.group(2) or next(
                    (l.text for l in pg['lines'] if l is not line and abs(l.y0 - line.y0) < 6 and l.x0 > line.x0), '')):
                continue  # 2017 OL Q16 "(c) Part (c) of this question is on page 26.": the part is printed there
            if lab and is_label(line) and questions:
                part = {'label': lab.group(1), 'page': pg['no'], 'y0': line.y0, 'y1': line.y1, 'text': [], 'options': [],
                        'figures': []}
                if lab.group(2):
                    part['text'].append(lab.group(2))
                questions[-1]['parts'].append(part)
                prev = events[-1] if events and events[-1][0] == 'line' else None
                if (not lab.group(2) and prev is not None and prev[1] is pg and abs(prev[2].y0 - line.y0) < 4
                        and prev[2].x0 > line.x1):
                    # 2017 HL Q4(a) sets its sentence 2 pt above its bare label "(a)", so it sorts first: it is the
                    # part's own words, after the label
                    events.pop()
                    events.append(('part', pg, line, part))
                    events.append(prev)
                    continue
                events.append(('part', pg, line, part))
                continue
            if POINTER.match(line.text):
                continue
            events.append(('line', pg, line, None))

    # Second pass: give each line to its owner. Lines after a section banner and
    # before the section's first question are source material; lines above a
    # question's header on a page that question starts are too.
    owner = None
    sources = []
    current_source = None
    pending = []  # lines printed under a part's answer area: the lead-in of the part after it

    def flush():
        # no part followed: the lines were the part's own after all
        if pending and owner is not None and 'label' in owner:
            owner['text'].extend(l.text for l in pending)
            owner['y1'] = max(owner['y1'], *[l.y1 for l in pending])
        pending.clear()

    for kind, pg, line, obj in events:
        if kind in ('section', 'end', 'question'):
            flush()
        if kind == 'section':
            owner = None
            current_source = {'section': obj['id'], 'pages': {}, 'lines': []}
            sources.append(current_source)
            continue
        if kind == 'end':
            owner, current_source = None, None
            continue
        if kind == 'question':
            owner = obj
            current_source = None
            continue
        if kind == 'part':
            if pending:
                # 2025 OL Q12: "You have been asked to write a book review ..." under (a)'s name box, above "(b) Heading"
                obj['text'][:0] = [l.text for l in pending]
                obj['y0'] = min(obj['y0'], pending[0].y0)
                obj['lead'] = len(pending)
                pending.clear()
            owner = obj
            continue
        # A plain line.
        if CAPTION.match(line.text):
            continue  # a picture's printed label; the crop carries it
        if re.fullmatch(r'[A-E]', line.text) and any(
                r.y0 - 4 <= line.y0 <= r.y1 and r.x0 - 12 <= line.x1 and line.x0 <= r.x1 + 12 for r in pg['images']):
            continue  # 2023 OL Q8 letters its three pictures "A", "B", "C" beside each one: the crop carries them
        if owner is None:
            if current_source is None:
                continue  # cover page, instructions page
            current_source['lines'].append(line)
            continue
        if 'n' in owner:
            # Stem of the question (lines before its first letter), or the
            # whole ask when it has no letters. Its words are on its header's
            # page; a line on a later page before the next header is not it.
            if pg['no'] != owner['page'] and not STEP_PROMPT.match(line.text) and not (
                    pg['no'] == owner['page'] + 1 and 'true or false' in ' '.join(l.text for l in owner['stem'])):
                # (2017 OL Q10 prints its second statement, "Report B is from a broadsheet newspaper.", and its
                # "Explain your choice." over the page: the ask's own lines)
                owner.setdefault('overflow', []).append(line)
                continue  # (2023 HL Q8's "Step 1: ..." opens its answer box on the next page: the ask's own line)
            if line.text.startswith('•'):
                owner['bullets'].append(line.text)
            squares = has_square_right(line, pg['squares'])
            if squares and owner['stem']:
                # 2019 OL Q6 is a tick-box question with no lettered parts: "Which one of the following statements
                # is false?" over three statements, each with its box to the right
                owner.setdefault('options', []).append({'text': line.text, 'page': pg['no'], 'y0': line.y0, 'y1': line.y1,
                                                        'boxes': [[round(b.x0, 1), round(b.y0, 1), round(b.x1, 1), round(b.y1, 1)]
                                                                  for b in squares]})
                continue
            owner['stem'].append(line)
            continue
        part = owner
        below = squares_under(line, pg['squares'])
        if below and part.get('label'):
            for b, text in below:
                part['options'].append({'text': clean(text), 'page': pg['no'], 'y0': line.y0, 'y1': line.y1,
                                        'boxes': [[round(b.x0, 1), round(b.y0, 1), round(b.x1, 1), round(b.y1, 1)]]})
            part['y1'] = max(part['y1'], *[b.y1 for b, _ in below])
            continue
        squares = has_square_right(line, pg['squares'])
        if squares and line.x0 > 95:
            first = part.get('_plain')
            if (first is not None and first.page == pg['no'] and abs(first.x0 - line.x0) < 2
                    and 0 <= line.y0 - first.y1 < 6 and part['text'] and part['text'][-1] == first.text):
                # 2024 HL Q1(c)-(e) print an option over two lines with its box beside the second ("The Old
                # Athenian asks Timon to lend him some money to pay / for his daughter's wedding."): the plain
                # line at the option's indent just above is its first line.
                part['text'].pop()
                line = Line(first.page, (first.x0, first.y0, max(first.x1, line.x1), line.y1), first.text + ' ' + line.text, line.bold)
            part['options'].append({'text': line.text, 'page': pg['no'], 'y0': line.y0, 'y1': line.y1,
                                    'boxes': [[round(s.x0, 1), round(s.y0, 1), round(s.x1, 1), round(s.y1, 1)] for s in squares]})
            part['y1'] = max(part['y1'], line.y1, *[s.y1 for s in squares])
        elif part['page'] == pg['no'] and part['text'] and (pending or any(
                b.y0 >= part['y1'] - 1 and b.y1 <= line.y0 + 1 and b.height > 15 and b.width > 200 for b in pg['boxes'])):
            pending.append(line)
        elif part['page'] == pg['no'] or not part['text']:
            part['text'].append(line.text)
            part['y1'] = max(part['y1'], line.y1)
            part['_plain'] = line
        else:
            # A line on a later page than its part: source text the next
            # question reads (a poem printed above Question 7).
            part.setdefault('overflow', []).append(line)

    # Question pages and stems: a stem line on a later page than the header
    # belongs to material printed before a following question (rare); keep
    # only the header page and the pages directly continuing it.
    for q in questions:
        q['stemLines'] = [l for l in q['stem']]
        q['stem'] = [l.text for l in q['stem']]
        if EXAMPLE in ' '.join(q['stem']) and q['parts']:
            q['example'] = q['parts'].pop(0)  # 2018 HL Q7(a): answered on the paper, shown with the ask, not an ask
        for part in q['parts']:
            m = PART_MARKS.search(part['text'][-1]) if part['text'] else None
            if m:
                part['text'][-1] = part['text'][-1][:m.start()]
                part['marks'] = int(m.group(1))
        if LETTER_BOX.search(' '.join(q['stem'])):
            for part in q['parts']:
                opts = [t for t in part['text'] if LETTERED.match(t)]
                if len(opts) >= 3:
                    part['options'] = [{'text': t, 'page': part['page'], 'y0': part['y0'], 'y1': part['y1'], 'boxes': []}
                                       for t in opts]
                    part['text'] = [t for t in part['text'] if not LETTERED.match(t)]
                    part['lettered'] = True
                if part['text'] and part['text'][0].endswith('explanation of the lines,'):
                    part['verse'] = True  # HL Q5(c), (d) quote the play's lines as printed, one to a line
        if all(w in q['stem'] for w in KEY_WORDS) and q['parts']:
            key = [t for t in q['stem'] if t in KEY_WORDS + KEY_MARKS]
            q['stemLines'] = [l for l in q['stemLines'] if l.text not in KEY_WORDS + KEY_MARKS]
            q['stem'] = [t for t in q['stem'] if t not in KEY_WORDS + KEY_MARKS]
            q['key'] = key
            for part in q['parts']:
                part['options'] = [{'text': w, 'page': part['page'], 'y0': part['y0'], 'y1': part['y1'], 'boxes': []}
                                   for w in KEY_WORDS]
                part['keyed'] = True
        if CIRCLE.search(' '.join(q['stem'])):
            # 2018 HL Q7: "circle the one homophone that is correct": each sentence prints its two words as
            # "there / their", with no box; the two words are the part's options
            for part in q['parts']:
                pair = CHOICE_PAIR.findall(' '.join(part['text']))
                if len(pair) == 1:
                    part['options'] = [{'text': w, 'page': part['page'], 'y0': part['y0'], 'y1': part['y1'], 'boxes': []}
                                       for w in pair[0]]
                    part['circled'] = True
        q['y1'] = max([l.y1 for l in q['stemLines']] + [o['y1'] for o in q.get('options', [])] or [q['y']])  # 2019 OL Q6's three statements

    # Pictures printed inside an ask: Higher 2026 Q9's two posters, the
    # production stills under each Q5 quotation. A picture inside an answer
    # area is that area's background (the rough-work panel), unless the area is
    # only the picture's own frame. Stacked slices of one picture are joined.
    asks = []
    for q in questions:
        asks.append((q['page'], q['y'], q))
        for part in q['parts']:
            asks.append((part['page'], part['y0'], part))
    for pg in pages:
        pics = []
        for img in pg['images']:
            framed = [b for b in pg['boxes'] if (b + (-2, -2, 2, 2)).contains(img) and not (abs(b.x0 - img.x0) < 4 and abs(b.y0 - img.y0) < 4
                                                                         and abs(b.x1 - img.x1) < 4 and abs(b.y1 - img.y1) < 4)]
            if framed and not framed_slice(img, pg):
                continue
            if pics and abs(pics[-1].x0 - img.x0) < 2 and abs(pics[-1].x1 - img.x1) < 2 and abs(pics[-1].y1 - img.y0) < 2:
                pics[-1] = pics[-1] | img
            else:
                pics.append(fitz.Rect(img))
        for pic in pics:
            above = [a for a in asks if a[0] == pg['no'] and a[1] < pic.y0]
            if not above:
                continue
            owner_ask = max(above, key=lambda a: a[1])[2]
            if 'n' in owner_ask and owner_ask['parts']:
                continue  # between a header and its first letter: not this census's to place
            owner_ask.setdefault('figures', []).append([round(pic.x0, 1), round(pic.y0, 1), round(pic.x1, 1), round(pic.y1, 1)])
    # Words printed inside a question's own picture are the picture's (2025 HL Q10's speech bubbles and captions):
    # the crop carries them, the question's words stop at its edge.
    for q in questions:
        figs = [fitz.Rect(f) for f in q.get('figures', [])]
        if figs:
            keep = [l for l in q['stemLines'] if not any((f + (-2, -2, 2, 2)).contains(fitz.Rect(l.x0, l.y0, l.x1, l.y1)) for f in figs)]
            if len(keep) != len(q['stemLines']):
                q['stemLines'] = keep
                q['stem'] = [l.text for l in keep]
    return doc, pages, sections, questions, sources


def source_regions(doc, pages, sources, questions):
    """Each section's printed source: pages and a region per page cut at the
    first question's header, so no question text rides along."""
    out = []
    for src in sources:
        if not src['lines']:
            continue
        by_page = {}
        for l in src['lines']:
            by_page.setdefault(l.page, []).append(l)
        regions = []
        for pno, ls in sorted(by_page.items()):
            pg = pages[pno - 1]
            y0 = min(l.y0 for l in ls)
            y1 = max(l.y1 for l in ls)
            # pictures that belong to the source on this page
            for img in pg['images']:
                qs_here = [q['y'] for q in questions if q['page'] == pno]
                limit = min(qs_here) if qs_here else 760
                if img.y1 <= limit + 1:
                    y0, y1 = min(y0, img.y0), max(y1, img.y1)
            regions.append({'p': pno, 'y0': round(y0, 1), 'y1': round(y1, 1), 'w': pg['w'], 'h': pg['h']})
        first = [l.text for l in src['lines'][:6]]
        out.append({'section': src['section'], 'pages': [r['p'] for r in regions], 'regions': regions, 'opening': first})
    return out


def summary(year, level):
    doc, pages, sections, questions, sources = census(year, level)
    leaves = []
    for q in questions:
        if q['parts']:
            for p in q['parts']:
                leaves.append({'q': q['n'], 'label': p['label'], 'section': q['section'], 'page': p['page'],
                               'text': ' '.join(p['text']), 'options': [o['text'] for o in p['options']],
                               **({'circled': True} if p.get('circled') else {}),
                               **{k: True for k in ('lettered', 'keyed', 'verse') if p.get(k)},
                               'figures': p.get('figures', [])})
        else:
            leaves.append({'q': q['n'], 'label': None, 'section': q['section'], 'page': q['page'],
                           'text': ' '.join(q['stem']), 'options': [o['text'] for o in q.get('options', [])],
                           'bullets': q['bullets'],
                           'figures': q.get('figures', [])})
    return {
        'year': year, 'level': level, 'fileid': fileid(year, level), 'pages': doc.page_count,
        'sections': sections,
        'questions': [{'n': q['n'], 'marks': q['marks'], 'section': q['section'], 'page': q['page'],
                       'parts': [p['label'] for p in q['parts']], 'stem': ' '.join(q['stem']) if q['parts'] else None}
                      for q in questions],
        'leaves': leaves,
        'sources': source_regions(doc, pages, sources, questions),
    }


def main():
    year, level = int(sys.argv[1]), sys.argv[2]
    s = summary(year, level)
    if '--json' in sys.argv:
        print(json.dumps(s, ensure_ascii=False, indent=1))
        return
    marks = sum(q['marks'] or 0 for q in s['questions'])
    print(f"{year} {level} {s['fileid']}: {len(s['questions'])} questions, {len(s['leaves'])} printed asks, "
          f"{marks} marks; sections " + ', '.join(f"{x['id']} {x['marks']}" for x in s['sections']))
    for q in s['questions']:
        print(f"  Q{q['n']} ({q['marks']}) sec {q['section']} p{q['page']} parts {''.join(q['parts']) or '-'}")
    for src in s['sources']:
        print(f"  source {src['section']} pages {src['pages']}: {src['opening'][0][:60]!r}")


if __name__ == '__main__':
    main()
