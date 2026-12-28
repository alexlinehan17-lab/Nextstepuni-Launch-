#!/usr/bin/env python3
"""The Technology marking scheme, read as priced blocks.

    python3 scripts/markbank/authoring/tech_scheme.py 2024 hl

Technology's scheme is the easy half of this subject, and it is why the
subject was chosen: it REPRINTS the question it is marking, prints the
accepted answer under it, and then prints the tariff on a line of its own.

    (i) Name the main electronic component used in a Darlington pair.
    Transistor.
    (ii) Outline how a Darlington pair works.
    A Darlington pair is a configuration of two bipolar transistors ...
    (6 marks, 2 + 4)

So a block is bounded by its own tariff, its parts are the roman markers
inside it, and the split names what each part is worth -- 2 for (i), 4 for
(ii). Nothing is inferred: a block whose split does not have one term per part
keeps its total and divides nothing, and a block with no printed tariff is not
a block at all.

The reprint also does the job align.py exists for. The scheme's own heading is
the question, in the question's words, so a scheme part can be paired with the
paper part it marks on wording rather than on the (question, letter, roman)
key that Law 4 refuses to trust. `cue_score` is that evidence, and
tech_all.py refuses a pairing that cannot show it.

Three tariff shapes are printed across the ten sittings, and all three are
read here:

    "(6 marks, 3 + 3)"   total, then the split          (Higher, every year)
    "(4+4 marks)"        the split alone; total is its sum   (Ordinary)
    "(6 marks)"          a total with no split          (one-part questions)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

import tech_crops as TC                                      # noqa: E402

ROMANS = ['i', 'ii', 'iii', 'iv', 'v']

# The three printed tariff shapes. Ordered longest-first: "(6 marks, 3 + 3)"
# also matches the total-only form, and reading it that way would throw the
# split away and leave a two-part block priced as one.
# "arks" as well as "marks": the SEC's own text layer drops the M of
# "(10 Marks, 4+6)" on page 17 of the 2023 Ordinary scheme, and demanding the
# spelling lost Option 5(c) -- a printed tariff, read as no tariff at all.
# "mharc" is the Irish word, printed once in an English scheme (2017 Higher
# Q2's "(3 + 3 mharc)"): the same tariff, and unread the block never closed.
_M = r'(?:m?arks?|mharc)'
# A fourth shape, once: 2026 Higher prices Option 3(a) as "10 marks, (4 + 6)",
# the total outside the bracket and the split inside it. Unread, the block
# never closed and 3(a)'s two parts were filed under 3(b).
TARIFF = re.compile(
    r'\(\s*(?P<total>\d{1,3})\s*' + _M + r'\s*[,;]?\s*(?P<split>\d{1,2}(?:\s*\+\s*\d{1,2})+)\s*\)'
    r'|(?<![\d(])(?P<total2>\d{1,3})\s*' + _M + r'\s*,\s*\(\s*(?P<split2>\d{1,2}(?:\s*\+\s*\d{1,2})+)\s*\)'
    r'|\(\s*(?P<splitonly>\d{1,2}(?:\s*\+\s*\d{1,2})+)\s*' + _M + r'\s*\)'
    # "(6 x 1 mark)" -- the 2021 Higher table question, six cells at one mark.
    r'|\(\s*(?P<each>\d{1,2})\s*[x\u00d7\u2715]\s*(?P<per>\d{1,2})\s*' + _M + r'\s*\)'
    r'|\(\s*(?P<only>\d{1,3})\s*' + _M + r'\s*\)'
    # "(8,6,4,2 Marks)": 2026 Ordinary prices its sketch by quality, the
    # best first. The part is worth the top mark; the steps are not a split.
    r'|\(\s*(?P<ladder>\d{1,2}(?:\s*,\s*\d{1,2}){2,})\s*' + _M + r'\s*\)', re.I)

# 2011 Higher prints each Section A question's split with no word "marks" --
# "(2 + 2 + 2)" on a line of its own, or closing the last answer ("CNC
# router/Laser cutter etc. (4+ 2)") -- under the rubric's "All questions
# carry 6 marks". Read only where TARIFF and BAND find nothing, and only on a
# line of its own or after prose, so a formula's bracket ("= (12 x 40) / (10 +
# 40 +10)", 2026 Higher) is never a price.
BARE_SPLIT = re.compile(
    r'(?:^|(?<=[A-Za-z.]\s))\(\s*(?P<bare>\d{1,2}(?:\s*\+\s*\d{1,2})+)\s*\)\s*$')

# The Ordinary papers price a pure sketch question by QUALITY, not by content:
# "(Very good sketch - 8 marks, good sketch - 6 marks, fair sketch - 4 marks)".
# It is a printed tariff and it bounds the block, so it is read -- but it names
# no answer, which is what decides whether the block can become a card.
BAND = re.compile(
    r'\(\s*(?:very good|good|fair)\s+(?:sketch|diagram|drawing)[^)]*?'
    r'(\d{1,2})\s*' + _M + r'[^)]*\)', re.I)

# A section total printed as a heading ("Section A - Core 72 marks") or an
# option's own price ("40 marks"). It is not a block's tariff, and reading it
# as one closed a block that had not started.
SECTION_TOTALS = {24, 40, 72, 200, 300, 130, 100}

SECTION_HEAD = re.compile(r'^Section\s+([ABC])\b')
# The paper code a booklet's cover prints top right: "2014. M104 BC".
COVER_CODE = re.compile(r'^\d{4}\.\s*M\d{3}\b')
# One letter's price in a Section B/C question's heading line: "(a) - 8 marks",
# "(c) OR (d) - 6 marks" (2010-2014, where no part prints its own tariff).
HEADER_PRICE = re.compile(r'\(([a-d])\)\s*(?:OR\s*\(([a-d])\)\s*)?[-\u2013]\s*(\d{1,2})\s*marks?\b', re.I)
OPTION_HEAD = re.compile(r'^Option\s+(\d)\b')
# "1." at Section A; "2(a)" and "2(a) (i)" in Sections B and C. The dot form
# is Section A's alone -- Section B never prints "2." -- so the two heads
# cannot be confused.
# A head may have its line to ITSELF -- 2025 Higher sets "5." alone and the
# question below it -- so the trailing text is optional. The forward-only
# guard at the call site is what keeps a numbered list inside an answer out.
A_HEAD = re.compile(r'^(\d{1,2})\.(?:\s+(?=\S)|\s*$)')
BC_HEAD = re.compile(r'^(\d{1,2})\s*\(\s*([a-d])\s*\)\s*')
ROMAN_HEAD = re.compile(r'^\(\s*(i{1,3}|iv|v)\s*\)\s*')
# The rubric above a section, in either of the two forms the schemes print.
# It is not a marking point and it does not belong to the question after it.
RUBRIC = re.compile(
    r'^\(?[a-z]?\)?\s*Answer\s+(?:any\s+)?\w+\s+'
    r'(?:of\s+the\s+\w+\s+)?questions?\b'
    r'|^All\s+questions?\b.*\bcarr(?:y|ies)\b'
    r'|^Each\s+question\b.*\bcarr(?:y|ies)\b'
    r'|^Write\s+your\s+answers?\b'
    r'|^Instructions:', re.I)

# Page furniture: the running footer, the section name repeated in the margin,
# the rubric line above each section, and the extractor's page markers.
PAGE_MARK = re.compile(r'^##\s*Page\s*(\d+)\s*$')
FURNITURE = re.compile(
    r'^##\s*Page\s*\d+\s*$'
    r'|^Leaving Certificate(?:\s+Examination)?[,\s]'
    r'|^Technology\s*[-–—]\s*(?:Higher|Ordinary)\s+Level'
    r'|^Section\s+[ABC](?:\s+\d+)?(?:\s+Marking\s+Scheme)?\s*$'
    r'|^Marking\s+Scheme\s*$'
    r'|^\d{1,3}\s*$'
    # The section's total on a line of its own -- "72 marks" under 2026
    # Higher's "Section A" -- which landed in Question 1 as a row.
    r'|^\d{1,3}\s*marks?\s*$'
    r'|^Answer\s+\d\(\w\)\s+(?:and|or)\s+\d\(\w\)\s*$'
    # A long question's own heading with its mark breakdown, "Question 3 -
    # Answer 3(a) and 3(b) (a) - 8 marks, (b) - 10 marks, (c) OR (d) - 6
    # marks": it falls inside the block the next tariff closes, and where that
    # block prints no romans (2019 Higher 3(a)) it shipped as a marking point.
    r'|^Question\s+\d\s*(?:[-\u2013]\s*Answer\b|\(a\)\s*[-\u2013]\s*\d)'
    # ...and an option's breakdown on a line of its own, "(a) - 10 marks,
    # (b) - 16 marks, (c) OR (d) - 14 marks" (2019 Higher Option 2).
    r'|^\(a\)\s*[-\u2013]\s*\d{1,2}\s*marks?\s*,'
    r'|^OR\s*$'
    # The page's running footer, "Page 2 of 9" (2018 Higher): set after a
    # block's tariff, it fell into the next block and shipped as 3(a)'s first
    # row. And Section A's own, "Section A - Page 2 of 7".
    r'|^(?:Section\s+[ABC]\s*[-\u2013]\s*)?Page\s+\d+\s+of\s+\d+(?:\s+Page\s+\d+\s+of\s+\d+)?\s*$', re.I)

# The examiner talking to the examiner rather than stating an answer, and the
# scheme's own lead-in to a list. Neither is a marking point.
NOT_A_POINT = re.compile(
    r'^(?:suggested solution|any valid alternative|note:|accept any|'
    r'or any other valid|any other valid|etc\.?)\s*[:.]?\s*$', re.I)


# schemeText.mjs's own two "carries no marking content" line tests.
MARKS_ONLY = re.compile(r'^\s*\d+\s*(\(\s*\d+\s*\))?\s*$')
LABEL_ONLY = re.compile(r'^\s*\(?\s*([ivx]{1,4}|[a-z]|\d{1,2})\s*\)\s*$', re.I)


def normalise(text):
    """Case, spacing and punctuation removed -- schemeText.mjs's own rule.

    Mirrored here so the authoring pass can ask the build's question before it
    writes a card: does this string appear in its own scheme? The build asks it
    afterwards and drops the card, which is too late to try something else.
    """
    return re.sub(r'[^a-z0-9]+', '', text.lower())


def _words(text):
    return {w for w in re.findall(r"[a-z']+", (text or '').lower()) if len(w) > 2}


def cue_score(cue, ask):
    """How much of the SCHEME's reprinted question the paper's ask contains.

    The scheme compresses -- "Draw flowchart." for "Draw a flowchart for the
    operating sequence of the deterrent" -- so the measure is one-sided: what
    share of the cue's content words the ask holds. A short cue proves little,
    which is why tech_all.py also requires the cue to carry words at all.
    """
    a, b = _words(cue), _words(ask)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a)


class Block:
    """One priced unit of the scheme: a question, or a lettered part of one."""

    def __init__(self, section, q, letter):
        self.section, self.q, self.letter = section, q, letter
        self.lines = []            # (roman or None, text)
        self.total = None
        self.terms = []
        self.notation = ''
        # Whether the scheme PRINTED this block's number, or the number was
        # filled in from the block's position in the run.
        self.numbered = True
        # The scheme pages this block's lines were printed on, so a
        # solution crop and a label zone (tech_crops.py) can be matched
        # to the block whose words they hold.
        self.pages = set()

    @property
    def key(self):
        return (self.section, self.q, self.letter)

    def romans(self):
        out = []
        for roman, _ in self.lines:
            if roman and roman not in out:
                out.append(roman)
        return out

    def part_lines(self, roman):
        return [t for r, t in self.lines if r == roman]

    def head_lines(self):
        """Lines printed before the first roman marker: the block's own cue."""
        return [t for r, t in self.lines if r is None]

    def marks_for(self, roman):
        """What the printed split says this part is worth, or None.

        Never a guess. The split is used only where it has exactly one term
        per part the block prints, which is what makes "2 + 4" mean "(i) is
        worth 2 and (ii) is worth 4" rather than an arrangement of six marks
        the scheme has not attributed.
        """
        romans = self.romans()
        if not romans or len(self.terms) != len(romans):
            return None
        return self.terms[romans.index(roman)]


class TechScheme:
    def __init__(self, year, level):
        self.year = year
        self.level = {'higher': 'hl', 'ordinary': 'ol'}.get(level, level)
        self.path = os.path.join(
            ROOT, 'examiner-reports/technology/schemes',
            f'{year}-{self.level}.md')
        self.blocks = {}
        self._parse()
        with open(self.path, encoding='utf-8') as fh:
            raw = fh.read()
        # The scheme AS THE BUILD'S PROVENANCE GATE SEES IT: comparableScheme
        # drops the lines that carry no marking content -- a line that is
        # nothing but a number, and a line that is nothing but a part label --
        # before it searches. A claim quoted ACROSS one of those lines is not
        # in the scheme by the gate's reckoning, however plainly it is on the
        # page, so the same lines come out here.
        keep = [l for l in raw.split('\n')
                if not MARKS_ONLY.match(l) and not LABEL_ONLY.match(l)]
        self.normalised = normalise('\n'.join(keep))

    def _parse(self):
        with open(self.path, encoding='utf-8') as fh:
            raw = fh.read()
        # Source-only transcriptions of the worked diagrams are checked against
        # the scheme above. They are not another question after Section C.
        raw = raw.partition('<!-- markbank:worked-solutions -->')[0]
        # Section A first, named or not. Two sittings print no "Section A"
        # heading at all -- 2025 Higher opens straight into "Answer any twelve
        # questions" -- and requiring the heading lost all fifteen of that
        # paper's short questions, silently.
        section = 'A'
        # Everything before the first section heading, rubric or question head
        # is the cover, the note to teachers and the annotation table. None of
        # it is a marking point and the marks printed on it are not tariffs.
        started = False
        lines, roman = [], None
        head_q, head_letter = None, None
        last_q = 0
        order = []
        page = 0
        pages = set()
        # "All questions carry 8 marks": Section A's rubric, which prices a
        # short question whose own tariff never reached the text layer --
        # 2025 Ordinary Q4's "(8,6,4,2 Marks)" is drawn inside its sketch box.
        rubric_marks = None

        last_closed = []
        # tech_crops.PART_SPLITS: the printed part-price lines seen in the
        # open block, which bound nothing (the rubric closes the block).
        part_lines = []

        def close(total, terms, notation):
            """Emit the block the tariff just ended."""
            nonlocal lines, roman, head_q, head_letter, last_q, pages, part_lines
            spec = TC.PART_SPLITS.get((self.year, self.level, section, head_q))
            if spec and lines:
                # Every printed line named must have been read, and the split
                # they make must add up to the rubric's total, or nothing.
                if tuple(part_lines) != tuple(spec['lines']) or sum(spec['terms']) != total:
                    raise SystemExit(f'PART_SPLITS {self.year} {self.level} {section} {head_q}: '
                                     f'read {part_lines} for {total}')
                terms, notation = list(spec['terms']), ' '.join(spec['lines']) or notation
            part_lines = []
            if lines:
                q = head_q
                if q is None:
                    # A Section A head the extractor lost. Three sittings drop
                    # the "1." / "3." / "8." of a short question into a cell of
                    # their own that lands elsewhere on the page, so the block
                    # arrives with its answer and its tariff and no number.
                    # The block still exists -- the tariff bounds it -- and its
                    # number is the one next due. That is POSITIONAL, which
                    # Law 4 does not accept on its own, so tech_all.py will not
                    # card such a block unless the scheme's reprinted question
                    # matches the paper's ask for that number by wording.
                    q = last_q + 1 if section == 'A' else None
                if q is not None:
                    block = Block(section, q, head_letter)
                    block.lines = lines
                    block.total, block.terms = total, terms
                    block.notation = notation
                    block.numbered = head_q is not None
                    block.pages = set(pages)
                    if block.key not in self.blocks:
                        order.append(block.key)
                    self.blocks[block.key] = block
                    last_closed[:] = [block]
                    last_q = q
            lines, roman = [], None
            head_q, head_letter = None, None
            pages = set()

        # The 2010-2014 schemes print no tariff on a part: Section A is priced
        # by its rubric ("All questions carry 6 marks") and each Section B/C
        # question by the line under its heading, "(a) - 8 marks, (b) - 10
        # marks, (c) OR (d) - 6 marks". A block those print the total for is
        # closed by the next head, heading or option, at that total and with
        # no split -- never a guessed one.
        header_marks, header_note = {}, {}

        def close_by_header():
            if lines and head_q is not None and head_letter in header_marks:
                close(header_marks[head_letter], [], header_note[head_letter])

        def close_by_rubric():
            if section == 'A' and lines and head_q is not None and rubric_marks:
                close(rubric_marks, [], f'All questions carry {rubric_marks} marks')

        all_lines = list(_lines(raw))

        def head_again(at, number):
            """Whether a later Section A line opens with this question number."""
            for later in all_lines[at + 1:]:
                if SECTION_HEAD.match(later):
                    return False
                if re.match(rf'{number}\.\s+\S', later):
                    return True
            return False

        for idx, text in enumerate(all_lines):
            pm = PAGE_MARK.match(text)
            if pm:
                page = int(pm.group(1)) - 1
                continue
            # A drawing's lettering comes off the line HERE, before the heads
            # are read: the 2026 Ordinary flowchart stands in the left margin
            # of Option 1(b) and its boxes open every line of the answer --
            # "Start (i) Complete a flowchart...", "Wait 2 (ii) Name a
            # suitable motor..." -- so the roman heads were never seen and
            # three parts became one. tech_crops.LABEL_ZONES names the
            # drawing; the row it shares with the prose is cut by position.
            rects = TC.scheme_zones(self.year, self.level, page)
            # A solution crop can overlap the tariff printed beside it. The
            # 2026 Higher Q4(d) layout diagrams reach the same row as the
            # blue "(14 marks, 6 + 4 + 4)" line; stripping that row as image
            # lettering erased the block and left a real paper ask uncovered.
            # Tariffs are metadata, never diagram labels.
            if rects and not TARIFF.search(text) and not BAND.search(text) \
                    and text not in TC.MD_KEEP.get((self.year, self.level, page), ()):
                got = TC.strip_row_labels(text, TC.scheme_path(self.year, self.level),
                                          page, rects)
                if got is not None:
                    text = got
                    if not text:
                        continue
            # A drawing's lettering comes off the line HERE, before the heads
            # are read: the 2026 Ordinary flowchart stands in the left margin
            # of Option 1(b) and its boxes open every line of the answer --
            # "Start (i) Complete a flowchart...", "Wait 2 (ii) Name a
            # suitable motor..." -- so the roman heads were never seen and
            # three parts became one. tech_crops.LABEL_ZONES names the
            # drawing; the row it shares with the prose is cut by position.
            rects = TC.scheme_zones(self.year, self.level, page)
            if rects and not TARIFF.search(text) and not BAND.search(text) \
                    and text not in TC.MD_KEEP.get((self.year, self.level, page), ()):
                got = TC.strip_row_labels(text, TC.scheme_path(self.year, self.level),
                                          page, rects)
                if got is not None:
                    text = got
                    if not text:
                        continue
            # Page furniture, unless it is carrying a tariff: the 2021
            # Ordinary scheme sets Question 3(d)'s "(6 Marks, 4+2)" on the same
            # line as the running footer, and dropping the line whole dropped
            # the tariff with it -- one priced block lost, silently.
            prices = list(HEADER_PRICE.finditer(text))
            if len(prices) >= 2:
                close_by_header()
                header_marks, header_note = {}, {}
                for hp in prices:
                    for letter in (hp.group(1), hp.group(2)):
                        if letter:
                            header_marks[letter.lower()] = int(hp.group(3))
                            header_note[letter.lower()] = hp.group(0).strip()
                if BC_HEAD.match(text) and section in ('B', 'C'):
                    # "4(a) (a) - 10 marks, (b) - 20 marks, ..." (2019
                    # Ordinary): the heading's prices printed level with the
                    # first part's head. The head stays; the prices come off.
                    text = (text[:prices[0].start()] + ' ' + text[prices[-1].end():]).strip()
                elif not SECTION_HEAD.match(text):
                    continue
            if section == 'A' and (COVER_CODE.match(text) or text.strip() == 'Blank Page'):
                # The end of the Section A booklet: its blank back page, then
                # the next booklet's cover ("2014. M104 BC"). A rubric-priced
                # last question closes here, or the cover's lines run on into
                # it as answers (2014 Higher Q15).
                close_by_rubric()
                continue
            if FURNITURE.match(text):
                if not TARIFF.search(text) and not BAND.search(text):
                    continue
                text = FURNITURE.sub('', text, count=1).strip()
            sh = SECTION_HEAD.match(text)
            heading = bool(sh) or bool(RUBRIC.match(text))
            rm = re.search(r'carr(?:y|ies)\s+(\d{1,2})\s+marks', text, re.I) if heading else None
            if rm and section == 'A':
                rubric_marks = int(rm.group(1))
            if heading:
                # A heading or a rubric closes nothing and belongs to nothing.
                # Whatever has accumulated above it is the cover page or the
                # instructions page, not a question: 2021 read "Coimisiun na
                # Scruduithe Stait ... (72 marks)" as Section A Question 1,
                # which shifted every real head out of reach of the
                # forward-only guard and left all fifteen questions unnumbered
                # and off by one.
                close_by_rubric()
                close_by_header()
                lines, roman, head_q, head_letter = [], None, None, None
                started = True
            if sh and sh.group(1) > section and any(
                    k[0] == section for k in self.blocks):
                # A section moves forward, and only once the CURRENT one holds
                # a block. The instructions page lists every section with its
                # marks -- "Section B - Core (24 marks) / Section C - Options
                # (40 marks)" -- and following that listing walked the tracker
                # to C before the scheme had begun, filing all of Section B's
                # eight blocks under Section C. Three sittings, twenty-four
                # blocks, and the census would have called them all covered.
                section, last_q = sh.group(1), 0
            if heading:
                continue
            oh = OPTION_HEAD.match(text)
            if oh and section == 'C':
                close_by_header()
                lines, roman, head_q, head_letter = [], None, None, None
                last_q = int(oh.group(1)) - 1
                continue

            m = BC_HEAD.match(text) if section in ('B', 'C') else None
            if m:
                if (int(m.group(1)), m.group(2)) != (head_q, head_letter):
                    close_by_header()
                started = True
                head_q, head_letter = int(m.group(1)), m.group(2)
                roman = None
                text = text[m.end():]
                if not text.strip() and not lines:
                    # A part whose whole answer is a drawing: 2019 Higher
                    # Option 1(c) prints "1(c)", two pneumatic circuits and its
                    # tariff, and with no line of text the tariff closed
                    # nothing and the part was never priced.
                    lines.append((None, ''))
                    pages.add(page)
            elif section == 'A':
                m = A_HEAD.match(text)
                # Forward only, and only within reach. A short question's
                # ANSWER can be a numbered list -- 2025 Higher Q11 answers a
                # work breakdown structure as "1. Research and design 2. Select
                # materials" -- and reading those as heads re-opened Question 1
                # inside Question 11.
                # And never the number of the question already open: 2019
                # Ordinary Q2(i) answers "1. Lower ongoing energy costs." /
                # "2. Better for the environment", and that "2." re-opened
                # Question 2 and threw its (i) away.
                # Nor the next item of a numbered answer list the open
                # question has started: 2015 Ordinary Q1(i) answers "1. Long
                # Nose Pliers." / "2. Scissors/Knife, etc.", and that "2."
                # opened Question 2, so every later block took its
                # neighbour's number. A list item numbered one less, which was
                # itself no head, makes this line its successor.
                # ...but only where the number is printed again as a head
                # further on in the section: 2013 Ordinary Q2 ends its answer
                # "2. U.V resistant..." and the next line is Question 3's own
                # head "3. The use of nuclear-thermal rockets...", which is
                # never printed again.
                list_next = bool(m and lines and head_q is not None
                                 and int(m.group(1)) - 1 <= head_q
                                 and re.match(rf'{int(m.group(1)) - 1}\.\s', lines[-1][1] or '')
                                 and head_again(idx, int(m.group(1))))
                if m and not list_next and last_q < int(m.group(1)) <= last_q + 3 \
                        and (head_q is None or int(m.group(1)) > head_q):
                    if lines and head_q is not None and rubric_marks:
                        # The next head has arrived and this block was never
                        # priced: its tariff is the rubric's.
                        close(rubric_marks, [], f'All questions carry {rubric_marks} marks')
                    head_q, head_letter, roman = int(m.group(1)), None, None
                    text = text[m.end():]
                    started = True

            if not started:
                continue

            # The tariff printed in the MIDDLE of a numbered answer list: 2019
            # Ordinary Q3(ii) sets "1. Cross filing/draw filing", then
            # "(4+4 marks)", then "2. Polishing, etc.", and the second item
            # fell into Question 4. A line numbered one past the closed
            # block's last line, before anything new has opened, is its.
            nm = re.match(r'(\d)\.\s+\S', text)
            if nm and not lines and head_q is None and last_closed \
                    and last_closed[0].lines \
                    and re.match(rf'{int(nm.group(1)) - 1}\.\s', last_closed[0].lines[-1][1]):
                last_closed[0].lines.append((last_closed[0].lines[-1][0], text))
                continue
            # An answer the scheme prints BELOW the tariff it closes on:
            # 2017 Ordinary 3(d)(ii) ends "...for data storage. (10 Marks,
            # 6+4)" and its answer sits on the next line, above the page
            # footer, where it opened Option 4 and swallowed 4(a). Named
            # line by line in tech_crops.LATE_ANSWER_LINES, each read off
            # the page.
            if not lines and head_q is None and last_closed and last_closed[0].lines \
                    and text in TC.LATE_ANSWER_LINES.get((self.year, self.level), ()):
                prev_roman, prev = last_closed[0].lines[-1]
                if re.fullmatch(r'etc\.?', text) and prev.rstrip().endswith(','):
                    # A wrapped "etc." closing the list above the tariff, as
                    # the in-block rule below does (2010 Higher 2(c)(ii)).
                    last_closed[0].lines[-1] = (prev_roman, f'{prev.rstrip()} etc.')
                else:
                    last_closed[0].lines.append((prev_roman, text))
                continue
            if section == 'A' and text in TC.PART_SPLITS.get(
                    (self.year, self.level, section, head_q), {}).get('lines', ()):
                part_lines.append(text)
                continue

            rh = ROMAN_HEAD.match(text)
            while rh and ROMAN_HEAD.match(text[rh.end():]):
                # "2(d) (i) (ii)": the scheme answers both with drawings and
                # prints their heads side by side with nothing between. Each
                # opens an empty part, so the drawings can be bound to them.
                lines.append((rh.group(1), ''))
                pages.add(page)
                text = text[rh.end():]
                rh = ROMAN_HEAD.match(text)
            while rh and ROMAN_HEAD.match(text[rh.end():]):
                # "2(d) (i) (ii)": the scheme answers both with drawings and
                # prints their heads side by side with nothing between. Each
                # opens an empty part, so the drawings can be bound to them.
                lines.append((rh.group(1), ''))
                pages.add(page)
                text = text[rh.end():]
                rh = ROMAN_HEAD.match(text)
            if rh:
                seen = [r for r, _t in lines if r]
                roman = rh.group(1)
                if seen and roman == seen[-1] and roman in ROMANS \
                        and ROMANS.index(roman) + 1 < len(ROMANS) \
                        and ROMANS[ROMANS.index(roman) + 1] not in seen:
                    # Printed twice in a row: 2025 Ordinary 5(b) heads both
                    # its second and third answers "(ii)". The second is the
                    # part due next, which the paper prints as (iii).
                    roman = ROMANS[ROMANS.index(roman) + 1]
                text = text[rh.end():]
                if not text.strip() and roman not in [r for r, _t in lines]:
                    # A roman whose whole answer is a drawing can stand alone
                    # on its line: 2019 Higher's "2(b) (i)" heads a sketch the
                    # solution crop holds, and with no line under it the part
                    # vanished and (ii) and (iii) were carded as one.
                    lines.append((roman, ''))
                    pages.add(page)

            # The tariff may end a line of prose ("...over budget, etc.
            # (4+4 marks)") as often as it has a line to itself.
            hit = TARIFF.search(text)
            band = None if hit else BAND.search(text)
            bare = None if (hit or band) else BARE_SPLIT.search(text)
            if hit or band or bare:
                m = hit or band or bare
                if bare:
                    terms = [int(x) for x in re.findall(r'\d+', bare.group('bare'))]
                    total = sum(terms)
                else:
                    total, terms = (_tariff(hit) if hit
                                    else (int(band.group(1)), []))
                tail = (text[:m.start()] + ' ' + text[m.end():]).strip()
                if not lines and not tail and total in SECTION_TOTALS and not terms:
                    continue            # a section or option heading's price
                if tail:
                    lines.append((roman, tail))
                    pages.add(page)
                close(total, terms, m.group(0))
                continue

            if text and not NOT_A_POINT.match(text):
                lines.append((roman, text))
                pages.add(page)
            elif text and re.match(r'etc\.?\s*$', text, re.I) and lines \
                    and lines[-1][1].rstrip().endswith(','):
                # A wrapped "etc." on a line of its own closes the open list
                # above it (2026 Higher Q1: "...unused land around airport,"
                # / "etc."); dropped, the list reads as closed.
                lines[-1] = (lines[-1][0], f'{lines[-1][1].rstrip()} etc.')
        close_by_rubric()
        close_by_header()
        self.order = order

    def priced(self):
        """Every block the scheme actually prices, in printed order."""
        return [self.blocks[k] for k in self.order if self.blocks[k].total]


def _lines(raw):
    """The scheme's lines, with a parenthesis that wraps put back together.

    The quality band is the only thing in these schemes that runs across a
    line break inside its own brackets -- "(Very good sketch - 8 marks," on
    one line and "fair sketch - 4 marks)" on the next -- and neither half is a
    tariff on its own. Five Ordinary sketch questions were invisible because
    of it, and worse, each one's answer then ran on into the block below it.
    """
    out = []
    pending = None
    for line in raw.split('\n'):
        text = ' '.join(line.split())
        if not text:
            continue
        if pending is not None:
            text = f'{pending} {text}'
            pending = None
        # An unclosed bracket that mentions marks, and nothing else: a tariff
        # cannot span more than the line after its own.
        if text.count('(') > text.count(')') and (
                re.search(r'\bm?arks?\b', text, re.I)
                # ...or a band that breaks before its first mark, "(Very good
                # sketch -" / "8 marks" / "Fair sketch - 4 marks)" (2018
                # Ordinary Q7), whose "8 marks" alone reads as a section total.
                or re.match(r'\(\s*(?:very good|good|fair)\s+(?:sketch|diagram|drawing)\b[^)]*$',
                            text, re.I)):
            pending = text
            continue
        out.append(text)
    if pending is not None:
        out.append(pending)
    return out


def _tariff(hit):
    if hit.group('each'):
        n, per = int(hit.group('each')), int(hit.group('per'))
        return n * per, [per] * n
    if hit.group('total'):
        terms = [int(x) for x in re.findall(r'\d+', hit.group('split'))]
        return int(hit.group('total')), terms
    if hit.group('total2'):
        terms = [int(x) for x in re.findall(r'\d+', hit.group('split2'))]
        return int(hit.group('total2')), terms
    if hit.group('ladder'):
        return max(int(x) for x in re.findall(r'\d+', hit.group('ladder'))), []
    if hit.group('ladder'):
        return max(int(x) for x in re.findall(r'\d+', hit.group('ladder'))), []
    if hit.group('ladder'):
        return max(int(x) for x in re.findall(r'\d+', hit.group('ladder'))), []
    if hit.group('splitonly'):
        terms = [int(x) for x in re.findall(r'\d+', hit.group('splitonly'))]
        return sum(terms), terms
    return int(hit.group('only')), []


def main():
    year, level = int(sys.argv[1]), sys.argv[2]
    S = TechScheme(year, level)
    print(f'{year} {level.upper()}: {len(S.priced())} priced block(s)')
    for b in S.priced():
        ref = f'Section {b.section} Q{b.q}' + (f'({b.letter})' if b.letter else '')
        romans = b.romans()
        split = '+'.join(str(t) for t in b.terms) or '-'
        print(f'  {ref:<24} {b.total:>3} [{split:<10}] romans={romans}')
        for r in romans or [None]:
            head = ' | '.join(b.part_lines(r))[:110]
            print(f'        ({r or "-"}) {head}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
