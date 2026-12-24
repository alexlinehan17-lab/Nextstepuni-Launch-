#!/usr/bin/env python3
"""Classical Studies marking schemes of the ten-topic paper, 2010 to 2020, read off the PDF.

    python3 scripts/markbank/authoring/clt_scheme.py 2016 hl            # every unit, in brief
    python3 scripts/markbank/authoring/clt_scheme.py 2013 ol --unit "Topic 8(i)" a

Why a second reader beside cl_scheme.py
---------------------------------------
cl_scheme.py reads the converted text (schemes/<year>-<level>.md) and closes an answer at the line that ends
"(35 marks)". That is the layout of 2015-2019 and of the live 2021 and 2022 cards, and nothing else: 2010-2012
print the marks at the HEAD of an answer ("(ii) (a) 35 marks. (12,12,11)"), 2013 and 2014 print a requirement at
the head and a bare "(15)" at the foot, 2020 closes with "(20)". The converted text cannot tell those apart from the
answer itself.

The page can. In every sitting from 2010 to 2020 the SEC sets what an answer is WORTH and what it must DO in bold
("A detailed description of the effects of the plague ... (12, 12, 11.) (35 marks)", "Two points (8+7)",
"50 marks. Impression.") and the answer itself in regular type, and leaves a wider gap between paragraphs than
between lines. So this reader takes, for each printed part:

  * `guide`: the bold lines, in printed order, each marked 'head' (before the answer) or 'tail' (after it);
  * `paragraphs`: the regular type, one entry per printed paragraph or bullet, word for word;
  * `marks` and `alloc`: the total and the split the guide prints, read and never inferred;
  * where every line sits on the page (for cutting a scheme region, and for looking).

Which line opens a part is settled against the PAPER's own addresses (cl_paper.ClPaper): a "(b)" opens a part only
where the paper prints a (b) under that roman and it is the next one due. That is what keeps "(a)" inside an
answer's own list from being read as a part, and it is why a scheme that answers a question the paper does not
subdivide ("(a) ... (b) ..." under a single 50-mark question) stays one unit, as the paper printed it.
"""
import argparse
import os
import re
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

SUBJECT = 'classical-studies'
ROMANS = ['i', 'ii', 'iii', 'iv', 'v']
LETTERS = 'abcdefgh'


def scheme_pdf(year, level, subject=SUBJECT):
    return os.path.join(ROOT, 'examiner-reports', subject, 'schemes', f'{year}-{level}.pdf')


TOPIC = re.compile(r'^\s*Topic\s*(\d{1,2})(?:\s*[.:]|\s+[A-Z]|\s*$)', re.I)
ROMAN_MARK = re.compile(r'^\s*\((i{1,3}|iv|v)\)\s*')
LETTER_MARK = re.compile(r'^\s*\(\s*([a-h])\s*\)\s*')
BULLET = re.compile(r'^\s*(?:[••‣●▪−–-]\s+|o\s{2,})')
# A printed mark standing alone at the right of an answer's last line: "(15)", "(25)".
BARE_MARK = re.compile(r'\s*\((\d{1,3})\)\s*$')


def _is_bold(span):
    return bool(span['flags'] & 16) or 'bold' in span['font'].lower()


def _clean(text):
    """The print's own characters: control codes out, the private-use bullet read as a bullet."""
    text = text.replace('', '•').replace('', '•').replace(' ', ' ')
    return ''.join(ch for ch in text if ord(ch) >= 32 and not 0xE000 <= ord(ch) <= 0xF8FF)


def _glue(spans):
    """Join the pieces of one printed line: a space only where the print leaves one."""
    out, last_x1 = '', None
    for text, _bold, x0, x1, _size in spans:
        if out and last_x1 is not None and x0 - last_x1 > 1.2 and not out.endswith(' ') and not text.startswith(' '):
            out += ' '
        out += text
        last_x1 = x1
    return re.sub(r'\s+', ' ', out).strip()


class Line:
    """One printed line: its words, where it sits, and which of its words are bold."""
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'spans', 'size')

    def __init__(self, page, spans):
        self.page = page
        self.spans = spans                      # [(text, bold, x0, x1, size)]
        self.x0 = min(s[2] for s in spans if s[0].strip())
        self.x1 = max(s[3] for s in spans if s[0].strip())
        self.y0 = self.y1 = 0.0
        self.size = max(s[4] for s in spans)

    @property
    def text(self):
        return _glue(self.spans)

    @property
    def bold_chars(self):
        return sum(len(s[0].strip()) for s in self.spans if s[1])

    @property
    def chars(self):
        return sum(len(s[0].strip()) for s in self.spans)

    def runs(self):
        """[[bold, text]] left to right, neighbours of one weight joined."""
        spans = [list(s) for s in self.spans]
        for i in range(1, len(spans)):
            previous, current = spans[i - 1], spans[i]
            if (previous[0].endswith('(') and previous[1] != current[1]
                    and current[2] - previous[3] <= 1.2):
                # The opening parenthesis belongs to the text it introduces,
                # even when its glyph uses the preceding type weight.
                previous[0] = previous[0][:-1]
                current[0] = '(' + current[0]
            punctuation = re.match(r'^[.,;:)]+', current[0])
            if (punctuation and previous[0] and not previous[0].endswith(' ')
                    and current[2] - previous[3] <= 1.2):
                # A font change cannot insert a space before printed punctuation.
                # Keep actual printed spaces (e.g. "Philemon , Myself") intact.
                previous[0] += punctuation.group()
                current[0] = current[0][punctuation.end():]
        out = []
        for span in spans:
            if not span[0].strip():
                if out:
                    out[-1][1].append(span)
                continue
            if out and out[-1][0] == span[1]:
                out[-1][1].append(span)
            else:
                out.append([span[1], [span]])
        return [[bold, _glue(spans)] for bold, spans in out]


def _join(pieces):
    """Printed lines joined into running text. "three-" at a line's end and "headed" on the next are one word."""
    out = ''
    for p in pieces:
        if not p:
            continue
        if out and re.search(r'[A-Za-z][\u2010\u2011-]$', out) and re.match(r'[A-Za-z]', p):
            out += p
        else:
            out += (' ' if out else '') + p
    return re.sub(r'\s+', ' ', out).strip()


def page_lines(page, number, glyphs=None):
    """The printed lines of one page, top to bottom, the pieces of one line joined left to right."""
    raw = []
    for block in page.get_text('dict')['blocks']:
        for ln in block.get('lines', []):
            spans = [(_clean(''.join((glyphs or {}).get((s['font'], ch), ch) for ch in s['text'])),
                      _is_bold(s), s['bbox'][0], s['bbox'][2], s['size'], s['bbox'][1], s['bbox'][3])
                     for s in ln['spans']]
            spans = [s for s in spans if s[0]]
            if not any(s[0].strip() for s in spans):
                continue
            # A superscript ("7th") sits high and small: the line's own height is its largest type.
            big = max((s for s in spans if s[0].strip()), key=lambda s: s[4])
            raw.append(dict(y=(big[5] + big[6]) / 2, y0=big[5], y1=big[6], spans=[s[:5] for s in spans]))
    raw.sort(key=lambda r: (r['y'], r['spans'][0][2]))
    rows = []
    for r in raw:
        if rows and abs(r['y'] - rows[-1]['y']) <= 3.5:
            rows[-1]['spans'].extend(r['spans'])
            rows[-1]['y0'] = min(rows[-1]['y0'], r['y0'])
            rows[-1]['y1'] = max(rows[-1]['y1'], r['y1'])
        else:
            rows.append(dict(y=r['y'], y0=r['y0'], y1=r['y1'], spans=list(r['spans'])))
    out = []
    for r in rows:
        line = Line(number, sorted(r['spans'], key=lambda s: s[2]))
        line.y0, line.y1 = r['y0'], r['y1']
        out.append(line)
    return out


FURNITURE = re.compile(r'^(?:\d{1,3}|Page \d+ of \d+|Leaving Certificate.*Marking Scheme.*|Marking Scheme)$', re.I)
BLANK_PAGE = re.compile(r'^(?:Blank Page|BLANK PAGE|There is no examination material on this page\.?)$')
# 2014 Ordinary, physical page 23: the displayed "Blank Page" has this broken
# text layer. It is furniture, never an extension of the last answer.
ENCODED_BLANK_PAGE = '%ODQN3DJH'


MARKER = re.compile(r'^\s*\(\s*(?:i{1,3}|iv|v|[a-h])\s*\)\s*')
# Bold words that state what an answer must do or what it is worth, where bold shares a line with the answer.
GUIDE_CUE = re.compile(r'\d|\b(?:points?|reasons?|account|impression|marks?|developed|coherent|description|explanation'
                       r'|engagement|examples?|arguments?|discussion|evaluation|treatment|comparison|outline|features?'
                       r'|characteristics?|qualities|events?|ways?|answers?|valid)\b', re.I)


def strip_markers(runs, n):
    """Take the part's own printed marker(s) off the head of a line: "(i)", "(a)"."""
    runs = [list(r) for r in runs]
    while n and runs:
        m = MARKER.match(runs[0][1])
        if not m:
            break
        runs[0][1] = runs[0][1][m.end():]
        n -= 1
        if not runs[0][1].strip():
            runs.pop(0)
    return [r for r in runs if r[1].strip()]


class Unit:
    """What the scheme prints for one printed part, in printed order.

    `blocks` is [(kind, text)]: 'guide' for a bold line (what the answer is worth, what it must do, or a bold
    sub-heading inside the answer) and 'para' for a paragraph or bullet of regular type.
    """

    def __init__(self, key):
        self.key = key
        self.lines = []            # [(Line, how many markers open the line)]
        self.blocks = []           # [(kind, text)]
        self.block_lines = []      # for each block, its Lines
        self.block_texts = []      # for each block, the text of each of its printed lines
        self.foot_marks = []       # a mark printed at the foot of a paragraph: "(15)", "(10 marks)"
        self.foot_lines = []       # a closing total printed on a line of its own in the answer's type
        self.marks = None
        self.alloc = None
        self.impression = False

    @property
    def guide(self):
        """[(where, text)]: 'head' before the answer, 'tail' after it, 'mid' inside it."""
        paras = [i for i, (k, _) in enumerate(self.blocks) if k == 'para']
        out = []
        for i, (k, t) in enumerate(self.blocks):
            if k != 'guide':
                continue
            where = 'head' if not paras or i < paras[0] else 'tail' if i > paras[-1] else 'mid'
            out.append((where, t))
        return out

    @property
    def paragraphs(self):
        return [t for k, t in self.blocks if k == 'para']

    @property
    def guide_text(self):
        return ' '.join(t for k, t in self.blocks if k == 'guide')

    @property
    def body_text(self):
        return ' '.join(self.paragraphs)

    @property
    def pages(self):
        return sorted({l.page for l, _ in self.lines})

    def region(self, page):
        """[x0, y0, x1, y1] of this unit's lines on one page, in points."""
        ls = [l for l, _ in self.lines if l.page == page]
        return [min(l.x0 for l in ls), min(l.y0 for l in ls), max(l.x1 for l in ls), max(l.y1 for l in ls)]


def paper_structure(year, level, subject=SUBJECT):
    """{topic number: [(roman, [letters or None])]} in the paper's own order."""
    from cl_paper import ClPaper
    P = ClPaper(year, level, subject)
    out = {}
    for ask in P.asks():
        m = re.match(r'Topic (\d{1,2})\((i{1,3}|iv|v)\)', str(ask.key[0]))
        topic, roman = int(m.group(1)), m.group(2)
        romans = out.setdefault(topic, [])
        if not romans or romans[-1][0] != roman:
            romans.append((roman, []))
        romans[-1][1].append(ask.key[2])
    return out


class CltScheme:
    def __init__(self, year, level, subject=SUBJECT, structure=None, relabel=None, opens=None):
        self.year, self.level, self.subject = year, level, subject
        # Two ledger decisions the walk needs (clt_ledger/<year>-<level>.json), each made by reading the page:
        #   relabel {"Topic 8(iv)": {"c": "b"}}: the scheme letters a part differently from the paper;
        #   opens   {"Topic 3(iii) (b)": "Friend: Catullus"}: the scheme prints a part with no letter, and the part
        #           starts at the line that begins with these words.
        self.relabel = relabel or {}
        self.opens = opens or {}
        self.path = scheme_pdf(year, level, subject)
        self.structure = structure if structure is not None else paper_structure(year, level, subject)
        self.problems = []
        self.nb = None             # the scheme's own general note printed over Topic 1, if it prints one
        self.units = {}
        self._read()

    # ------------------------------------------------------------------ reading
    def _read(self):
        doc = pymupdf.open(self.path)
        self.page_size = {i + 1: (p.rect.width, p.rect.height) for i, p in enumerate(doc)}
        lines = []
        # Source/font-specific repair, checked against the rendered 2015 Higher
        # scheme: this font maps the printed right apostrophe to U+201F.
        glyphs = {('Times#20New#20Roman', '‟'): '’'} if (self.year, self.level) == (2015, 'hl') else {}
        for i, page in enumerate(doc):
            h = page.rect.height
            for line in page_lines(page, i + 1, glyphs):
                text = line.text
                if FURNITURE.match(text) and (line.y0 > 0.86 * h or line.y1 < 0.09 * h):
                    continue
                if (re.fullmatch(r'\d{1,3}', text) or BLANK_PAGE.match(text)
                        or ((self.year, self.level) == (2014, 'ol') and text == ENCODED_BLANK_PAGE)):
                    continue
                lines.append(line)
        start = next((i for i, l in enumerate(lines) if TOPIC.match(l.text) and int(TOPIC.match(l.text).group(1)) == 1
                      and l.bold_chars), None)
        if start is None:
            start = next((i for i, l in enumerate(lines)
                          if TOPIC.match(l.text) and int(TOPIC.match(l.text).group(1)) == 1), None)
        if start is None:
            raise AssertionError(f'{self.path}: no "Topic 1" head')
        for l in lines[max(0, start - 6):start]:
            if re.match(r'^N\.?\s?B\.?\b', l.text) and l.bold_chars:
                self.nb = l.text
        # A two-line N.B. ("... other than those listed in these / notes").
        if self.nb:
            i = next(i for i, l in enumerate(lines) if l.text == self.nb)
            if i + 1 < start and lines[i + 1].bold_chars == lines[i + 1].chars and not TOPIC.match(lines[i + 1].text):
                self.nb = _join([self.nb, lines[i + 1].text])
        topic = roman = letter = None
        unit = None
        romans_due, letters_due = [], []
        for line in lines[start:]:
            text = line.text
            if re.match(r'^Appendix\s+\d+\b', text, re.I):
                break
            m = TOPIC.match(text)
            if m and line.bold_chars and int(m.group(1)) == (topic or 0) + 1 and int(m.group(1)) in self.structure:
                topic = int(m.group(1))
                romans_due = list(self.structure[topic])
                roman = letter = unit = None
                letters_due = []
                continue
            if topic is None:
                continue
            rest = text
            opened = False
            markers = 0
            m = ROMAN_MARK.match(rest)
            if m and romans_due and m.group(1) != romans_due[0][0] \
                    and self.relabel.get(f'Topic {topic}', {}).get(m.group(1)) == romans_due[0][0]:
                # Ledger: the scheme prints this question's number wrongly ("(iii)" a second time where (iv) is due).
                roman_printed = romans_due[0][0]
            else:
                roman_printed = m.group(1) if m else None
            if m and romans_due and roman_printed == romans_due[0][0]:
                roman, letters = romans_due.pop(0)
                letters_due = [x for x in letters if x is not None]
                letter = None
                rest = rest[m.end():]
                markers += 1
                unit = self._open(topic, roman, None)
                opened = True
            m = LETTER_MARK.match(rest)
            here = f'Topic {topic}({roman})' if roman is not None else None
            printed = self.relabel.get(here, {}).get(m.group(1), m.group(1)) if m and here else None
            opened_by_words = None
            if here and letters_due and not m:
                for L in letters_due:
                    start = self.opens.get(f'{here} ({L})')
                    if start and text.startswith(start):
                        opened_by_words = L
            # A closing line that carries a stray letter ("(b) Engagement, 14; ... (35 marks)" under part (a)):
            # the line closes the part above it, it does not open the next.
            closing = bool(m and self.year >= 2015 and line.bold_chars == line.chars and unit is not None
                           and re.search(r'\(\s*\d{1,3}\s*marks?\s*\)\s*\.?\s*$', text)
                           and any(l.bold_chars < l.chars for l, _ in unit.lines)
                           and not any(l.bold_chars == l.chars and re.search(r'\(\s*\d{1,3}\s*marks?\s*\)\s*\.?\s*$', l.text)
                                       for l, _ in unit.lines))
            if closing:
                rest = rest[m.end():]
                markers += 1
            elif (m and roman is not None and printed in letters_due) or opened_by_words:
                letter = opened_by_words or printed
                skipped = letters_due[:letters_due.index(letter)]
                del letters_due[:letters_due.index(letter) + 1]
                if m:
                    rest = rest[m.end():]
                    markers += 1
                whole = self.units.get(self._key(topic, roman, None))
                if whole is not None and not whole.lines:
                    del self.units[self._key(topic, roman, None)]
                    whole = None
                prev = unit
                if whole is not None and whole.lines:
                    # Words under the roman before any letter: part (a) printed without its "(a)", or a lead-in
                    # the scheme printed over the parts. Either way they belong to the first part.
                    first = skipped[0] if skipped else letter
                    whole.key = self._key(topic, roman, first)
                    self.units.pop(self._key(topic, roman, None), None)
                    self.units[whole.key] = whole
                unit = self._open(topic, roman, letter)
                opened = True
            elif m and printed is not None and printed == letter and unit is not None and not unit.lines:
                # The part's letter printed a second time before any of its words (an empty "(b)", then "(c)" which
                # the ledger reads as the paper's (b)): still the part's own marker.
                rest = rest[m.end():]
                markers += 1
            if unit is None:
                continue
            if not rest.strip():
                continue
            unit.lines.append((line, markers))
        # A lettered question whose first answer has no "(a)" printed: the words under the roman are part (a).
        for topic, romans in self.structure.items():
            for roman, letters in romans:
                whole = self.units.get(self._key(topic, roman, None))
                if letters and letters[0] is not None:
                    if whole is not None and whole.lines and self._key(topic, roman, 'a') not in self.units:
                        whole.key = self._key(topic, roman, 'a')
                        self.units[whole.key] = whole
                        del self.units[self._key(topic, roman, None)]
                    elif whole is not None and not whole.lines:
                        del self.units[self._key(topic, roman, None)]
        if romans_due and topic == max(self.structure):
            self.problems.append(f'Topic {topic}: the scheme never opens ({romans_due[0][0]})')
        for unit in self.units.values():
            self._settle(unit)

    @staticmethod
    def _key(topic, roman, letter):
        return (f'Topic {topic}({roman})', None, letter, None)

    def _open(self, topic, roman, letter):
        key = self._key(topic, roman, letter)
        unit = self.units.get(key)
        if unit is None:
            unit = self.units[key] = Unit(key)
        return unit

    # ----------------------------------------------------------------- settling
    def _settle(self, unit):
        """Bold lines are the guide, regular type the answer; paragraphs follow the page's own gaps."""
        entries = []            # (kind, text, Line)
        for line, n in unit.lines:
            runs = strip_markers(line.runs(), n)
            if not runs:
                continue
            for i in range(1, len(runs) - 1):
                if (not runs[i][0] and runs[i - 1][0] and runs[i + 1][0]
                        and re.fullmatch(r'[\d\s.,()+]{1,4}', runs[i][1]) and runs[i][1].strip()):
                    runs[i] = (True, runs[i][1])
            if all(bold for bold, _ in runs):
                text = ''
                for _, t in runs:
                    # "(3" then "5" then "marks)": a number cut between two type weights is one number
                    tight = bool(re.search(r'\(\d{1,2}$', text.rstrip()) and re.match(r'\s*\d', t))
                    text = (text.rstrip() + t.strip()) if tight else _join([text, t])
                entries.append(('guide', text, line))
                continue
            if len(runs) == 1 and re.fullmatch(r'\(\s*\d{1,3}\s*(?:marks?)?\s*\)\s*\.?', runs[0][1].strip(), re.I):
                # A closing total on a line of its own in the answer's type ("(40)"): the part's total, not answer.
                unit.foot_lines.append(int(re.search(r'\d+', runs[0][1]).group(0)))
                continue
            if not any(bold for bold, _ in runs):
                entries.append(('body', _join(t for _, t in runs), line))
                continue
            segs = []
            for i, (bold, text) in enumerate(runs):
                edge = i == 0 or i == len(runs) - 1
                kind = 'guide' if bold and edge and len(text.strip()) >= 3 and GUIDE_CUE.search(text) else 'body'
                if (i == len(runs) - 1 and re.fullmatch(r'\(\d{1,3}\)\.?', text)
                        and any(re.fullmatch(r'\(\d{1,3}\)', t) for _, t in runs[:i])):
                    # The last mark in an inline answer key stays with that answer,
                    # even when its full stop changes type weight.
                    kind = 'body'
                if segs and segs[-1][0] == kind:
                    segs[-1][1] = _join([segs[-1][1], text])
                else:
                    segs.append([kind, text])
            for kind, text in segs:
                entries.append((kind, _join([text]), line))
        pitch = self._pitch([l for k, _, l in entries if k == 'body'])
        para, para_lines, last = [], [], None

        def close():
            if para:
                unit.blocks.append(('para', _join(para)))
                unit.block_lines.append(list(para_lines))
                unit.block_texts.append(list(para))
            para.clear()
            para_lines.clear()

        prev_kind = None
        for kind, text, line in entries:
            if kind == 'guide':
                close()
                if prev_kind == 'guide':
                    unit.blocks[-1] = ('guide', _join([unit.blocks[-1][1], text]))
                    unit.block_lines[-1].append(line)
                    unit.block_texts[-1].append(text)
                else:
                    unit.blocks.append(('guide', text))
                    unit.block_lines.append([line])
                    unit.block_texts.append([text])
                prev_kind, last = 'guide', None
                continue
            new_para = False
            if last is not None and line is not last:
                if line.page != last.page:
                    # Over a page break a paragraph runs on unless the last line stopped short on a full stop.
                    width = self.page_size[last.page][0]
                    new_para = last.x1 < 0.62 * width and bool(re.search(r'[.!?:”"’\')]\s*$', last.text))
                else:
                    new_para = (line.y0 - last.y0) > 1.45 * pitch
            if BULLET.match(text):
                new_para = True
            if new_para:
                close()
            para.append(text)
            para_lines.append(line)
            prev_kind, last = 'body', line
        close()
        g = unit.guide_text
        unit.impression = bool(re.search(r'\bImpression\b', g, re.I))
        unit.marks = self._marks(unit)
        unit.alloc = _alloc(g, unit.marks)

    @staticmethod
    def _marks(unit):
        """The total the scheme prints for the part: read off its own line, never added up from anything else."""
        g = unit.guide_text
        m = re.search(r'(\d{1,3})\s*marks?\s*[xX×]\s*(\d)\b', g)
        if m:
            return int(m.group(1)) * int(m.group(2))
        # The closing total stands last on the guide's line: "(5 x 3 marks) (15)", "(12, 12, 11.) (35 marks)".
        m = re.search(r'\(\s*(\d{1,3})\s*(?:marks?)?\s*\)\s*\.?\s*$', g, re.I)
        if m:
            return int(m.group(1))
        # A complete product-only guide, e.g. 2011 Higher theatre terms:
        # "(4 x 5 marks)" is twenty, not the last five in the expression.
        product = re.fullmatch(r'\(?\s*(\d{1,2})\s*[xX×]\s*(\d{1,2})\s*marks?\s*\)?\.?', g, re.I)
        if product:
            return int(product.group(1)) * int(product.group(2))
        m = re.search(r'\(\s*(\d{1,3})\s*marks?\s*\)', g, re.I) or re.search(r'\b(\d{1,3})\s*marks?\b', g, re.I)
        if m:
            return int(m.group(1))
        paras = unit.paragraphs
        unit.foot_marks = [int(mm.group(1)) for t in paras
                           for mm in [re.search(r'\(\s*(\d{1,3})\s*(?:marks?)?\s*\)\s*\.?\s*$', t, re.I)] if mm]
        unit.foot_marks += unit.foot_lines
        if paras:
            mm = re.search(r'\(\s*(\d{1,3})\s*marks?\s*\)\s*\.?\s*$', paras[-1], re.I)
            if mm:
                return int(mm.group(1))
        m = re.search(r'\((\d{1,3})\)\s*\.?\s*$', g)
        if m:
            return int(m.group(1))
        if unit.foot_marks and len(set(unit.foot_marks)) == 1:
            return unit.foot_marks[0]
        return None

    @staticmethod
    def _pitch(lines):
        gaps = sorted(b.y0 - a.y0 for a, b in zip(lines, lines[1:]) if a.page == b.page and 4 < b.y0 - a.y0 < 40)
        return gaps[len(gaps) // 3] if gaps else 14.0


def _alloc(guide, marks):
    """The split the guide prints: "(12, 12, 11.)", "(8+7)", "12, 12, 11.", "(5 x 2 marks.)" -> [2,2,2,2,2]."""
    m = re.search(r'\(?\b(\d{1,2})\s*[x×X]\s*(\d{1,2})\b', guide)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if marks and a * b == marks:
            # "5 x 2 marks" is five answers at two marks; "25 marks X 2" is two answers at twenty-five.
            n, each = (b, a) if re.search(r'marks?\s*[x×X]\s*\d', guide, re.I) else (a, b)
            return [each] * n
    best = None
    for m in re.finditer(r'\(\s*(\d{1,2}(?:\s*[,+;]\s*\d{1,2})+)\s*[.,]?\s*\)', guide):
        nums = [int(x) for x in re.findall(r'\d{1,2}', m.group(1))]
        if marks is None or sum(nums) == marks:
            return nums
        best = best or nums
    m = re.search(r'(?<![\d(])(\d{1,2}(?:\s*,\s*\d{1,2})+)\s*\.?', guide)
    if m:
        nums = [int(x) for x in re.findall(r'\d{1,2}', m.group(1))]
        if marks is None or sum(nums) == marks:
            return nums
    m = re.search(r'\(\s*(\d{1,2})\s*\.?\s*\)', guide)
    if m and marks and int(m.group(1)) == marks:
        return [marks]
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    ap.add_argument('--unit', nargs='+')
    args = ap.parse_args()
    S = CltScheme(args.year, args.level)
    for p in S.problems:
        print('PROBLEM', p)
    print('N.B.:', S.nb)
    for key, unit in S.units.items():
        if args.unit and not (key[0] == args.unit[0] and (len(args.unit) < 2 or key[2] == args.unit[1])):
            continue
        label = key[0] + (f' ({key[2]})' if key[2] else '')
        print(f'{label:18} marks={unit.marks} alloc={unit.alloc} imp={unit.impression} foot={unit.foot_marks} '
              f'pages={unit.pages} blocks={len(unit.blocks)}')
        for kind, text in unit.blocks:
            if args.unit:
                print(f'   {kind.upper():5} {text}')
            elif kind == 'guide':
                print(f'      guide: {text[:110]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
