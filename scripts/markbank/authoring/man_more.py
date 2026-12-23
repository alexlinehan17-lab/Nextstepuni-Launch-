#!/usr/bin/env python3
"""Mandarin Chinese: every printed part the Reading pairing in man_all.py does
not card. Three kinds, and nothing here is typed from memory:

    python3 scripts/markbank/authoring/man_more.py --check          # every sitting's spec
    python3 scripts/markbank/authoring/man_more.py --check 2026 hl
    python3 scripts/markbank/authoring/man_more.py --draft 2026 hl  # a first spec, to review

**Section B, Writing.** Built by code from the two documents, no spec. A
Higher task (Questions 5 and 6, three options each) is a marking-grid card:
the task from the paper, the scheme's Communication and Language grid read
from its own ruled table, band by band. An Ordinary Question 6 question is the
same card on its 3 + 3 grid. Ordinary Question 5 (the missing character, from
a printed choice) is one card for each lettered set, a row for each sentence
with the scheme's printed character and its marks.

**The Listening Comprehension Test** and **the Reading parts the automatic
pairing could not make** come from a reviewed spec, one file a sitting in
`man_specs/`. A spec says which printed words are the question and which are
the scheme's answer; this module refuses it unless every one of those words is
found on the page it names, in the booklet for the question and in the scheme
for the answer, the true/false and tick answers agree with the scheme's own
ruled table read by column, and the marks add up to what the scheme prints
for the section. A spec can therefore point at the wrong printed words, and
the review reads for that; it cannot ship words the SEC did not print.
"""
import argparse
import collections
import json
import os
import re
import sys

import pymupdf

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
sys.path.insert(0, os.path.dirname(DIR))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(DIR)))

import man_text                                                  # noqa: E402
from man_paper import ManPaper, sittings, paper_path             # noqa: E402
from man_scheme import ManScheme, scheme_path                    # noqa: E402
from man_topics import concept_for, WRITTEN_PRODUCTION, SIMPLIFIED  # noqa: E402
from markbank_text import unligature                             # noqa: E402

SUBJECT = 'mandarin-chinese'
SPEC_DIR = os.path.join(DIR, 'man_specs')
TAGS = os.path.join(ROOT, 'scripts', 'paper-trail', 'topic-tags', 'tags', f'{SUBJECT}.json')
# Source evidence for held listening drafts, outside the app's live audio catalogue.
AUDIO = os.path.join(SPEC_DIR, 'audio.json')
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
LEVEL_TITLE = {'hl': 'Higher', 'ol': 'Ordinary'}
AURAL_TOPIC = 'mandarin-chinese-2-1'
UNPRINTED_ANSWER = 'The scheme prints no answer for this part.'
TICKS = '✓✔'
BOX = '□'


class SpecError(Exception):
    pass


def fold(text):
    """Printed words with the layout taken out: no spaces, ligatures restored,
    the tick glyph one character. Two strings that fold alike print alike."""
    text = unligature(str(text or ''))
    for t in TICKS:
        text = text.replace(t, '✓')
    return re.sub(r'\s+', '', text)


def card_id(year, level, key):
    section, q, letter, roman = key
    parts = ['man', str(year), level, str(section).lower()]
    if q is not None:
        parts.append(str(q))
    if letter:
        parts.append(letter)
    if roman:
        parts.append(roman)
    return '-'.join(parts)


def question_ref(year, level, key):
    section, q, letter, roman = key
    ref = f'{year} {level.upper()} Section {section}' + (f' Q{q}' if q is not None else '')
    if letter:
        ref += f'({letter})'
    if roman:
        ref += f'({roman})'
    return ref


class Docs:
    """One sitting's three documents, read a page at a time and kept."""

    def __init__(self, year, level):
        self.year, self.level = year, level
        self.paths = {'written': paper_path(year, level, '000', SUBJECT),
                      'aural': paper_path(year, level, 'A00', SUBJECT),
                      'scheme': scheme_path(year, level, SUBJECT)}
        self._text, self._tables, self._docs = {}, {}, {}

    def doc(self, which):
        if which not in self._docs:
            self._docs[which] = pymupdf.open(self.paths[which])
        return self._docs[which]

    def pages(self, which):
        return self.doc(which).page_count

    def text(self, which, page):
        """The page's printed words in printed order (man_text's rows, so the
        two pages with a broken font map are read repaired)."""
        if (which, page) not in self._text:
            component = {'written': '000', 'aural': 'A00'}.get(which)
            sitting = (self.year, self.level) if component else None
            rows = man_text.page_rows(self.doc(which)[page - 1], sitting, page,
                                      component or '000', printed_only=True,
                                      ignore_actualtext=which == 'scheme' and (self.year, self.level) == (2023, 'hl'))
            self._text[(which, page)] = ' '.join(
                g[2] for row in rows for g in row['groups'])
        return self._text[(which, page)]

    def folded(self, which, page):
        return fold(self.text(which, page))

    def tables(self, which, page):
        """The page's ruled tables, each a list of rows of cell text."""
        if (which, page) not in self._tables:
            out = []
            import pymupdf.table
            flags = pymupdf.table.FLAGS
            try:
                # This scheme's ActualText hides visible Chinese answers.
                if which == 'scheme' and (self.year, self.level) == (2023, 'hl'):
                    pymupdf.table.FLAGS |= pymupdf.TEXT_IGNORE_ACTUALTEXT
                for t in self.doc(which)[page - 1].find_tables(strategy='lines').tables:
                    out.append([[' '.join((c or '').split()) for c in row]
                                for row in t.extract()])
            finally:
                pymupdf.table.FLAGS = flags
            self._tables[(which, page)] = out
        return self._tables[(which, page)]

    def tick_tables(self, page):
        """The scheme page's ruled tables, read as tick tables. A table that
        breaks across a page prints its headings once: the part on the next
        page starts with a row that already carries a tick, so it is read
        under the headings of the table the page before ends with (2025
        Ordinary, scheme pages 8 and 9: "True | False" over row (a), then rows
        (b) and (c) alone on the next page). Only the first table of a page,
        and only when both parts have the same number of columns."""
        out = [list(t) for t in self.tables('scheme', page)]
        if out and out[0] and page > 1 and any(c and c[0] in TICKS for c in out[0][0]):
            before = self.tables('scheme', page - 1)
            if before and before[-1] and len(before[-1][0]) == len(out[0][0]):
                out[0] = [before[-1][0]] + out[0]
        return out

    def has(self, which, page, text):
        return bool(fold(text)) and fold(text) in self.folded(which, page)


# --------------------------------------------------------------- writing ---
def written_regions(D, question, letter, own_pages, include_heading=True):
    """The printed heading/instruction and this letter's own material only.

    Mandarin's letter labels stand at x=57; the nested romans stand farther
    right. The next letter, question or standalone OR closes this part.
    These measured boundaries are drawn and reviewed with each released batch.
    """
    from man_paper import FURNITURE
    if not hasattr(D, '_written_bound_rows'):
        rows = []
        for p in range(1, D.pages('written') + 1):
            for r in man_text.page_rows(D.doc('written')[p - 1], (D.year, D.level), p):
                text = ' '.join(g[2] for g in r['groups'])
                if not FURNITURE.match(text):
                    rows.append(dict(r, page=p, text=text))
        D._written_bound_rows = rows
        D._written_geometry = {}
    rows = D._written_bound_rows
    heads = [i for i, r in enumerate(rows) if re.match(rf'^Question {question}\b', r['text'])]
    if not heads:
        # 2024 Ordinary prints Section B's instructions without a Question 5 head.
        heads = [i for i, r in enumerate(rows) if question == 5 and r['text'].startswith('Section B')
                 and r['page'] > 2]
    if len(heads) != 1:
        raise SpecError(f'{D.year} {D.level}: cannot bound Question {question}: {heads}')
    start = heads[0]
    end = next((i for i in range(start + 1, len(rows))
                if re.match(r'^Question \d+\b', rows[i]['text']) or rows[i]['text'].startswith('Section B')), len(rows))
    marker_margin = 100 if (D.year, D.level, question) == (2022, 'ol', 6) else 72
    markers = []
    for i, r in enumerate(rows[start:end], start):
        marker = re.match(r'^\(([a-l])\)', r['text'])
        # A roman (i) inside part (f) is not the later letter (i).
        if (r['groups'][0][0] < marker_margin and marker
                and marker.group(1) == chr(ord('a') + len(markers))):
            markers.append((i, marker.group(1)))
    target = [i for i, label in markers if label == letter]
    if len(target) != 1:
        raise SpecError(f'{D.year} {D.level}: cannot bound Q{question}({letter}): {target}')
    a = target[0]
    # A paper can change its choice rule between letters: the 2022 Ordinary
    # Q5 makes (a)-(c) compulsory, then asks for either (d) OR (e). The next
    # group's instruction must not become the preceding part's source tail.
    group_heads = [i for i in range(start, end)
                   if re.match(r'^Answer (?:parts? \(|either part)', rows[i]['text'])
                   and not re.search(r'approximately|Chinese characters', rows[i]['text'])]
    b = next((i for i in range(a + 1, end)
              if any(i == j for j, _ in markers) or i in group_heads
              or rows[i]['text'] == 'OR'), end)
    heading = rows[start:min([markers[0][0], *group_heads])]
    active = [i for i in group_heads if i < a]
    if active:
        group_start = active[-1]
        group_end = next(i for i, _ in markers if i > group_start)
        heading = heading + rows[group_start:group_end]
    if not hasattr(D, '_written_headings'):
        D._written_headings = {}
    D._written_headings[(question, letter)] = heading
    regions = []
    parts = ([heading] if include_heading else [])
    parts.append([r for r in rows[a:b] if r['page'] in own_pages])
    for selected in parts:
        for p in sorted({r['page'] for r in selected}):
            part = [r for r in selected if r['page'] == p]
            page = D.doc('written')[p - 1]
            top = max(0, min(r['y'] for r in part) - 13)
            bottom = min(page.rect.height, max(r['y'] for r in part) + 13)
            # The final printed entry sits above its table's bottom rule.
            # Include the whole ruled table, not a crop through its last row.
            if p not in D._written_geometry:
                D._written_geometry[p] = ([t.bbox for t in page.find_tables(strategy='lines').tables],
                                         [d['rect'] for d in page.get_drawings()]
                                         + [pymupdf.Rect(im['bbox']) for im in page.get_image_info()])
            tables, boxes = D._written_geometry[p]
            for bounds in tables:
                if top <= bounds[1] <= bottom:
                    bottom = max(bottom, min(page.rect.height, bounds[3] + 4))
            limit = min([r['y'] - 13 for r in rows if r['page'] == p
                         and r['y'] > max(x['y'] for x in part)
                         and re.match(r'^\([a-l]\)|^Question \d+\b|^OR$', r['text'])]
                        or [page.rect.height - 35])
            # Character answer boxes and the map's outside frame are vector
            # drawings, not ruled tables. Preserve their complete outlines.
            for box in boxes:
                if top <= box.y0 <= bottom and box.y1 <= limit:
                    bottom = max(bottom, min(limit, box.y1 + 4))
            regions.append({'p': p, 'r': [round(50 / page.rect.width, 6),
                                         round(top / page.rect.height, 6),
                                         round((page.rect.width - 50) / page.rect.width, 6),
                                         round(bottom / page.rect.height, 6)]})
    return regions


def aural_regions(D, key):
    """The section's lead-in and this question's own printed material."""
    from man_paper import FURNITURE, LETTER, _frames
    if not hasattr(D, '_aural_rows'):
        rows = []
        for p in range(4, D.pages('aural') + 1):
            pdf_page = D.doc('aural')[p - 1]
            got = man_text.page_rows(pdf_page, (D.year, D.level), p, 'A00', printed_only=True)
            boxes = _frames(pdf_page, [(r['y'], ' '.join(g[2] for g in r['groups'])) for r in got])
            for r in got:
                text = ' '.join(g[2] for g in r['groups'])
                if not FURNITURE.match(text):
                    rows.append(dict(r, page=p, text=text,
                                     box=man_text.in_box(r['y'], boxes, r['groups'][0][0])))
        D._aural_rows = rows
        D._aural_table_bounds = {}
    rows = D._aural_rows
    sec, q, letter, _roman = key
    heads = [i for i, r in enumerate(rows) if re.match(rf'^Section {sec[1]}\b', r['text'])]
    if len(heads) != 1:
        raise SpecError(f'{D.year} {D.level}: cannot isolate listening Section {sec[1]}')
    start = heads[0]
    # All ten booklets print one section on each of pages4-9. A final
    # section ends with that page, before the copyright/back cover.
    end = next((i for i in range(start + 1, len(rows))
                if rows[i]['page'] > rows[start]['page']
                or re.match(r'^Section [A-F]\b', rows[i]['text'])), len(rows))
    numbered = [(i, int(m.group(1))) for i in range(start + 1, end)
                if rows[i]['groups'][0][0] < 72 and not rows[i]['box']
                and (m := re.match(r'^(\d+)\s*[.)]\s*', rows[i]['text']))]
    if q is None:
        selected = [rows[start:end]]
    else:
        hits = [i for i, n in numbered if n == q]
        if len(hits) != 1:
            raise SpecError(f'{D.year} {D.level}: cannot isolate {sec} Q{q}: {hits}')
        a = hits[0]
        b = next((i for i, _n in numbered if i > a), end)
        selected = [rows[start:numbered[0][0]]]
        if letter:
            letters = [(i, m.group(1)) for i in range(a, b)
                       if rows[i]['groups'][0][0] < 100 and not rows[i]['box']
                       and (m := LETTER.match(re.sub(r'^\d+\s*[.)]\s*', '', rows[i]['text']) if i == a else rows[i]['text']))]
            hits = [i for i, label in letters if label == letter]
            if len(hits) != 1:
                raise SpecError(f'{D.year} {D.level}: cannot isolate {sec} Q{q}({letter}): {hits}')
            selected.append(rows[a:letters[0][0]])
            a = hits[0]
            b = next((i for i, _label in letters if i > a), b)
        selected.append(rows[a:b])
    regions = []
    for selected_rows in selected:
        for p in sorted({r['page'] for r in selected_rows}):
            part = [r for r in selected_rows if r['page'] == p]
            page = D.doc('aural')[p - 1]
            top = max(0, min(r['y'] for r in part) - 13)
            bottom = min(page.rect.height, max(r['y'] for r in part) + 13)
            if p not in D._aural_table_bounds:
                D._aural_table_bounds[p] = [t.bbox for t in page.find_tables(strategy='lines').tables]
            left, right = 50, page.rect.width - 50
            for box in D._aural_table_bounds[p]:
                if top <= box[1] <= bottom:
                    bottom = max(bottom, min(page.rect.height, box[3] + 4))
                    left = min(left, max(0, box[0] - 4))
                    right = max(right, min(page.rect.width, box[2] + 4))
            regions.append({'p': p, 'r': [round(left / page.rect.width, 6), round(top / page.rect.height, 6),
                                         round(right / page.rect.width, 6), round(bottom / page.rect.height, 6)]})
    return regions


BAND = re.compile(r'^(\d+)\s*(?:to|[-\u2010-\u2015])?\s*(\d+)?\s*marks?\s+(.+)$')
ITEM = re.compile(r'(?:^|\s)(?:\d\.|•)\s+')


def _grid(D):
    """{criterion id: {label, bands[(label, marks, guidance)]}}, the note
    lines above it, and the pages it is printed on — the scheme's own ruled
    Writing grid, read cell by cell."""
    crit, order, pages, cur = {}, [], [], None
    start = None
    for page in range(1, D.pages('scheme') + 1):
        text = D.text('scheme', page)
        if start is None:
            if 'MARKING GRID' in text or 'Marking Grid' in text:
                start = page
            else:
                continue
        if page > start and re.search(r'LISTENING COMPREHENSION', text) \
                and not D.tables('scheme', page):
            break
        used = False
        for table in D.tables('scheme', page):
            flat = ' '.join(c for row in table for c in row)
            if 'level of achievement' not in flat:
                continue
            used = True
            for row in table:
                cells = [c for c in row if c]
                if not cells:
                    continue
                head = next((c for c in cells if re.match(r'^(Communication|Language)\b', c)), None)
                if head and not any('level of achievement' in c for c in cells):
                    cur = 'communication' if head.startswith('Communication') else 'language'
                    crit[cur] = {'label': head, 'bands': []}
                    order.append(cur)
                    continue
                band = next((c for c in cells if 'level of achievement' in c), None)
                if band is None or cur is None:
                    continue
                m = BAND.match(band)
                if not m:
                    raise SpecError(f'{D.year} {D.level}: a band cell this reader cannot read: "{band}"')
                lo = int(m.group(1))
                hi = int(m.group(2)) if m.group(2) else lo
                body = next(c for c in cells if c is not band)
                guidance = [g.strip() for g in ITEM.split(body) if g.strip()]
                crit[cur]['bands'].append((m.group(3).strip(), list(range(lo, hi + 1)), guidance))
        if used:
            pages.append(page)
        if start is not None and page > start and not used:
            break
    if order != ['communication', 'language']:
        raise SpecError(f'{D.year} {D.level}: the Writing grid was not read as Communication then Language: {order}')
    return crit, pages


def _criteria(D, crit, maxima):
    out = []
    for cid in ('communication', 'language'):
        top = maxima[cid]
        bands = crit[cid]['bands']
        marks = sorted(m for _l, ms, _g in bands for m in ms)
        if marks != list(range(top + 1)):
            raise SpecError(f'{D.year} {D.level}: the {cid} bands cover {marks}, not 0 to {top}')
        out.append({
            'id': cid, 'label': crit[cid]['label'], 'maxMarks': top,
            'permittedMarks': list(range(top + 1)), 'guidance': [],
            'bands': [{'label': label, 'marks': ms, 'guidance': guidance}
                      for label, ms, guidance in bands]})
    return out


def _writing_rules(D, pages):
    """The scheme's printed rules for the grid: the lines between the two
    printed maxima ("Language = 20 marks") and "MARKING GRID", as sentences."""
    text = ' '.join(D.text('scheme', p) for p in range(max(1, pages[0] - 1), pages[0] + 1))
    m = re.search(r'Language\s*=\s*\d+\s*marks(.*?)MARKING GRID', text, re.S)
    if not m:
        return []
    body = re.sub(r'\s+', ' ', m.group(1)).strip()
    return [s.strip() for s in re.split(r'(?<=[.])\s+(?=[A-Z])', body) if s.strip()]


def _maxima(D, pages, question):
    """Communication and Language maxima, as the scheme prints them."""
    text = ' '.join(D.text('scheme', p) for p in range(max(1, pages[0] - 1), pages[0] + 1))
    c = re.search(r'Communication\s*=\s*(\d+)\s*marks', text)
    lang = re.search(r'Language\s*=\s*(\d+)\s*marks', text)
    if not (c and lang):
        raise SpecError(f'{D.year} {D.level}: the scheme prints no "Communication = N marks" for Question {question}')
    return {'communication': int(c.group(1)), 'language': int(lang.group(1))}


def _question_head(D, page, q, first_text):
    """The line the paper prints under "Question N" before its first part:
    everything up to the "(a)" that labels that part (the line itself may
    say "(a) OR (b) OR (c)", so the LAST "(a)" before the part's own words)."""
    text = re.sub(r'\s+', ' ', D.text('written', page))
    i = text.find(f'Question {q}')
    probe = re.sub(r'\s+', ' ', first_text)[:12]
    j = text.find(probe, i)
    if i < 0 or j < 0:
        return ''
    head = text[i + len(f'Question {q}'):j]
    k = head.rfind('(a)')
    return (head[:k] if k >= 0 else head).strip()


def find_page(D, which, text, hint=None):
    """The page that prints these words: the reader's own page where it holds
    them, otherwise the one page of the booklet that does."""
    if hint and 1 <= hint <= D.pages(which) and D.has(which, hint, text):
        return hint
    hits = [p for p in range(1, D.pages(which) + 1) if D.has(which, p, text)]
    if len(hits) != 1:
        raise SpecError(f'{D.year} {D.level}: "{text}" is printed on {len(hits)} pages of the {which} booklet')
    return hits[0]


def _boxed(D, page, ask_text):
    """An Ordinary Question 5 sentence with the printed answer box shown where
    it stands (the text layer has no glyph for the box, only a gap)."""
    pg = D.doc('written')[page - 1]
    want = fold(ask_text)
    boxes = [r['rect'] for r in pg.get_drawings()
             if 14 < r['rect'].width < 60 and 14 < r['rect'].height < 60
             and abs(r['rect'].width - r['rect'].height) < 12]
    rows = man_text.page_rows(pg, (D.year, D.level), page, '000')
    for box in boxes:
        groups = sorted(g for row in rows if box.y0 - 2 <= row['y'] <= box.y1 + 2
                        for g in row['groups'])
        if groups and re.fullmatch(r'\((?:i{1,3}|iv|v)\)', groups[0][2]):
            groups = groups[1:]
        if fold(''.join(g[2] for g in groups)) != want:
            continue
        cx = (box.x0 + box.x1) / 2
        left = ''.join(g[2] for g in groups if (g[0] + g[1]) / 2 < cx)
        right = ''.join(g[2] for g in groups if (g[0] + g[1]) / 2 >= cx)
        return f'{left} {BOX} {right}'.strip()
    raise SpecError(f'{D.year} {D.level} page {page}: no printed box found on the line "{ask_text}"')


def writing_cards(P, D, year, level):
    """Every Section B part of the sitting, and the census keys each holds."""
    asks = [a for a in P.asks() if a.kind == 'writing']
    crit, grid_pages = _grid(D)
    rules = _writing_rules(D, grid_pages)
    cards, covered, page_of = [], set(), {}
    attribution = (f'SEC Mandarin Chinese {year} {LEVEL_TITLE[level]} Level examination paper — '
                   '© State Examinations Commission.')

    def own_source(card):
        source = card['sourceMaterial']
        regions = written_regions(D, int(card['questionRef'].split(' Q')[1].split('(')[0]),
                                  card['questionRef'].split('(')[1].split(')')[0], source['pages'])
        source['regions'] = regions
        source['pages'] = sorted({r['p'] for r in regions})
        if level == 'ol' and ' Q5(' in card['questionRef']:
            letter = card['questionRef'].split('(')[1].split(')')[0]
            heading = D._written_headings[(5, letter)]
            card['stem'] = ' '.join(r['text'] for r in heading
                                    if not re.match(r'^(?:Question 5\b|Section B\b)', r['text']))
        return card

    def rubric_card(ask, key, question, stem, maxima):
        total = maxima['communication'] + maxima['language']
        card = {
            'id': card_id(year, level, key), 'kind': 'rubric', 'subjectId': SUBJECT,
            'level': LEVEL_WORD[level], 'year': year, 'section': 'B',
            'topicId': WRITTEN_PRODUCTION, 'conceptId': concept_for(question, 'man-writing'),
            'questionRef': question_ref(year, level, key), 'questionText': question,
            'totalMarks': total,
            'rubric': {'system': 'french', 'taskRequirements': list(rules),
                       'criteria': _criteria(D, crit, maxima), 'markingGuideNote': '',
                       'practiceNotes': ['Write your answer in Mandarin Chinese, in simplified characters, then '
                                         'place it on the published grid: communication first, then language.']},
            'schemePages': list(grid_pages),
            'sourceMaterial': {'kind': 'source-text', 'label': 'Section B — Writing',
                               'title': f'Question {key[1]}({key[2]}) — answer in Mandarin Chinese',
                               'pages': [page_of[ask.key]], 'attribution': attribution,
                               'presentationNote': 'The task exactly as the examination printed it.'},
        }
        if stem:
            card['stem'] = stem
        return own_source(card)

    if level == 'hl':
        for ask in asks:
            maxima = _maxima(D, grid_pages, ask.q)
            page_of[ask.key] = find_page(D, 'written', ask.text, ask.page)
            first = min((a for a in asks if a.q == ask.q), key=lambda a: a.letter)
            page_of.setdefault(first.key, find_page(D, 'written', first.text, first.page))
            stem = _question_head(D, page_of[first.key], ask.q, first.text)
            cards.append(rubric_card(ask, ask.key, ask.text, stem, maxima))
            covered.add(ask.key)
        return cards, covered

    # Ordinary: Question 5 is the missing character, Question 6 the nine questions.
    q5 = [a for a in asks if a.q == 5]
    answers = _ol_q5_answers(D)
    by_letter = collections.defaultdict(list)
    for a in q5:
        by_letter[a.letter].append(a)
    for a in q5:
        page_of[a.key] = find_page(D, 'written', a.text, a.page)
    first_page = min(page_of[a.key] for a in q5)
    head = _question_head(D, first_page, 5, q5[0].stem or q5[0].text)
    for letter, items in sorted(by_letter.items()):
        rows, total, parts = [], 0, []
        for n, a in enumerate(items, 1):
            got = answers.get((letter, a.roman))
            if got is None:
                raise SpecError(f'{year} {level} Q5({letter})({a.roman}): the scheme prints no answer')
            sentence = _boxed(D, page_of[a.key], a.text)
            parts.append(f'({a.roman}) {sentence}')
            rows.append({'id': f'r-{n}', 'kind': 'point', 'verbatim': got[0], 'marks': got[1],
                         'contextNote': (f'For “({a.roman}) {sentence}”' + (f'. {SIMPLIFIED}' if n == 1 else ''))})
            total += got[1]
            covered.add(a.key)
        bank = items[0].stem
        key = ('B', 5, letter, None)
        question = f'{bank} ' + ' '.join(parts)
        cards.append(own_source({
            'id': card_id(year, level, key), 'subjectId': SUBJECT, 'level': LEVEL_WORD[level],
            'year': year, 'section': 'B', 'topicId': WRITTEN_PRODUCTION,
            'conceptId': concept_for(f'missing character {bank}', 'man-writing'),
            'questionRef': question_ref(year, level, key),
            'questionText': re.sub(r'\s+', ' ', question).strip(),
            'tariffModel': {'kind': 'fixed'}, 'totalMarks': total, 'rows': rows,
            'notes': (f'The scheme gives each missing character its own marks; the paper prints this part on page '
                      f'{page_of[items[0].key]} of the written booklet.'),
            'stem': head,
            'sourceMaterial': {'kind': 'source-text', 'label': 'Section B — Writing',
                               'title': f'Question 5({letter}) — the options and the sentences',
                               'pages': sorted({page_of[a.key] for a in items}), 'attribution': attribution,
                               'presentationNote': 'The question exactly as the examination printed it.'},
        }))
    q6 = [a for a in asks if a.q == 6]
    if q6:
        maxima = _maxima(D, grid_pages, 6)
        for ask in q6:
            page_of[ask.key] = find_page(D, 'written', ask.text, ask.page)
        stem = _question_head(D, min(page_of[a.key] for a in q6), 6, q6[0].text)
        for ask in q6:
            cards.append(rubric_card(ask, ask.key, ask.text, stem, maxima))
            covered.add(ask.key)
    return cards, covered


def _ol_q5_answers(D):
    """{(letter, roman): (character, marks)} from the scheme's Question 5."""
    out, letter, on = {}, None, False
    for page in range(1, D.pages('scheme') + 1):
        rows = man_text.page_rows(D.doc('scheme')[page - 1])
        for row in rows:
            line = ' '.join(g[2] for g in row['groups'])
            if re.match(r'^Questions? 5\b', line):
                on = True
                continue
            if on and re.match(r'^Question 6\b', line):
                return out
            if not on:
                continue
            m = re.match(r'^\(([a-h])\)\s*(.*)$', line)
            if m and not re.match(r'^\((?:i{1,3}|iv|v)\)', line):
                letter, line = m.group(1), m.group(2).strip()
            m = re.match(r'^\((i{1,3}|iv|v)\)\s*(\S+)\s*\(?(\d+)\s*marks?\)?', line)
            if m and letter:
                out[(letter, m.group(1))] = (m.group(2), int(m.group(3)))
    return out


# ----------------------------------------------------------------- specs ---
def load_spec(year, level):
    path = os.path.join(SPEC_DIR, f'{year}-{level}.json')
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def _recording(year):
    if not os.path.exists(AUDIO):
        return None
    with open(AUDIO, encoding='utf-8') as fh:
        for e in json.load(fh):
            if e['year'] == year:
                return e
    return None


def _question_topics():
    """{(year, level): {question number: heading}} from the Atlas wave file's
    English-version written papers: a Reading card is filed where its
    question is."""
    out = {}
    with open(TAGS, encoding='utf-8') as fh:
        for e in json.load(fh):
            if e.get('paperKey') != 'single' or e.get('lang') != 'ev':
                continue
            lvl = {'higher': 'hl', 'ordinary': 'ol'}[e['level']]
            out[(e['year'], lvl)] = {int(q['n']): q['primary'] for q in e['q'] if str(q['n']).isdigit()}
    return out


ROW_LABEL = re.compile(r'^\((?:[a-h]|i{1,3}|iv|v)\)\s*')


def _tick_column(D, page, statement):
    """(the heading of the column the scheme ticks on this printed row, the
    table's headings), read from the scheme's own ruled table; (None, None)
    where the page has no such row. A row is this statement's only when one
    of its cells IS the statement, its printed label apart."""
    want = fold(statement)
    for table in D.tick_tables(page):
        if not table:
            continue
        head = table[0]
        for row in table[1:]:
            if not any(c and want == fold(ROW_LABEL.sub('', c)) for c in row):
                continue
            hits = [i for i, c in enumerate(row) if c and c[0] in TICKS]
            if len(hits) == 1 and hits[0] < len(head) and head[hits[0]]:
                return head[hits[0]], [h for h in head if h]
    return None, None


def _grid_rows(D, page, spage, grid_head, which='written', scheme_head=None, no_head=False, given_aliases=None, reviewed_cells=None):
    """A fill-in table the paper prints part-filled and the scheme prints
    complete: (headings, the paper's rows, [(answer, marks, row label,
    heading)] for every box the paper leaves blank). Both tables are read
    from their own ruled cells and must agree on every cell the paper gives.
    The headings are the PAPER's. Where the scheme reprints the table under
    other headings (2024 Ordinary Q3(g): the paper's "Radical (in Chinese)"
    is the scheme's "Radical (Answer in Chinese)"), the spec names the
    scheme's heading too and the two tables must still have the same columns
    and the same given cells."""
    def pick(which, pg, head):
        hits = [t for t in D.tables(which, pg) if t and any(fold(head) == fold(c) for c in t[0])]
        if len(hits) != 1:
            raise SpecError(f'{len(hits)} tables headed "{head}" on {which} page {pg}')
        return hits[0]
    paper, scheme = pick(which, page, grid_head), pick('scheme', spage, scheme_head or grid_head)
    if no_head:
        # A telephone number is one row of boxes with no column headings.
        paper, scheme = [[''] * len(paper[0])] + paper, [[''] * len(scheme[0])] + scheme
    if scheme_head:
        if len(paper[0]) != len(scheme[0]):
            raise SpecError(f'the paper\'s table and the scheme\'s do not have the same columns ("{grid_head}")')
        scheme = [paper[0]] + scheme[1:]
    if len(scheme) < len(paper) and spage < D.pages('scheme'):
        # the scheme's table breaks across a page and prints its headings once: its later rows are the
        # first table of the next page (2025 Higher, Listening Section B Q1(b), scheme pages 8 and 9)
        after = D.tables('scheme', spage + 1)
        if after and after[0] and len(after[0][0]) == len(scheme[0]) \
                and [fold(c) for c in after[0][0]] != [fold(c) for c in scheme[0]]:
            scheme = scheme + after[0]
    if len(paper) != len(scheme) or [fold(c) for c in paper[0]] != [fold(c) for c in scheme[0]]:
        raise SpecError(f'the paper\'s table and the scheme\'s do not have the same rows and headings ("{grid_head}")')
    out = []
    for row_index, (prow, srow) in enumerate(zip(paper[1:], scheme[1:]), 1):
        given = [c for c in prow if c]
        if not given:
            raise SpecError(f'a table row the paper leaves wholly blank cannot be named: {srow}')
        for j, (pc, sc) in enumerate(zip(prow, srow)):
            if pc:
                # the scheme may reprint a given box with another capital ("Late/evening", "Late/Evening")
                aliases = given_aliases or {}
                equivalent = aliases.get(pc, pc)
                if fold(equivalent).casefold() != fold(sc).casefold():
                    raise SpecError(f'the scheme reprints "{pc}" as "{sc}"')
                continue
            # "土 (1 mark)"; the 2024 Higher scheme prints the mark bare: "家 1 mark", "黑 1mark"
            reviewed = next((c for c in reviewed_cells or [] if c['row'] == row_index and c['column'] == j + 1), None)
            if reviewed:
                # The 2022 Higher cell prints two alternative characters on
                # separate lines, each labelled 1 mark, in one answer box.
                if (not reviewed.get('answers') or any(fold(a) not in fold(sc) for a in reviewed['answers'])
                        or not re.search(rf'\b{reviewed["marks"]}\s*marks?\b', sc)):
                    raise SpecError(f'reviewed alternatives do not trace to the printed cell: {sc}')
                out.append((reviewed['answers'], reviewed['marks'], ' · '.join(given), paper[0][j]))
                continue
            m = re.match(r'^(.*?)\s*(?:\((\d+)\s*marks?\)|(\d+)\s*marks?)$', sc)
            if not m or not m.group(1).strip():
                raise SpecError(f'the scheme prints no marks in the box "{sc}"')
            out.append((m.group(1).strip(), int(m.group(2) or m.group(3)), ' · '.join(given), paper[0][j]))
    return paper[0], paper[1:], out


def spec_cards(P, S, D, spec, year, level, listening=True):
    """The spec's cards, each checked against the two documents, the census
    keys they hold, and what is wrong (a list; empty means the spec stands)."""
    asks = {a.key: a for a in P.asks()}
    faults, cards, covered = [], [], set()
    recording = _recording(year)
    topics = _question_topics().get((year, level), {})
    section_sum = collections.Counter()
    rule = spec.get('listeningRule', '')
    instruction = spec.get('listeningInstruction', '')
    rule_pages = [p for p in range(1, D.pages('scheme') + 1) if rule and D.has('scheme', p, rule)] if listening else []
    if listening and rule and not rule_pages:
        raise SpecError(f'{year} {level}: the published response-language rule does not trace to the scheme')
    for e in spec.get('cards', []):
        key = tuple(e['key'])
        unit = e['unit']
        if unit == 'listening' and not listening:
            continue
        where = f'{year} {level} {key}'
        which = 'aural' if unit == 'listening' else 'written'
        covers = [tuple(k) for k in e.get('covers') or [e['key']]]
        bad = False

        def fault(msg):
            nonlocal bad
            bad = True
            faults.append(f'{where}: {msg}')

        for k in covers:
            a = asks.get(k)
            if a is None:
                fault(f'covers {k}, which the census does not print')
            elif a.kind != unit:
                fault(f'covers {k}, a {a.kind} part, from a {unit} card')
            elif k in covered:
                fault(f'{k} is held by two cards')
        page, spage = e.get('page'), e.get('schemePage')
        if not isinstance(page, int) or not 1 <= page <= D.pages(which):
            fault(f'page {page} is not a page of the booklet')
            continue
        if not isinstance(spage, int) or not 1 <= spage <= D.pages('scheme'):
            fault(f'schemePage {spage} is not a page of the scheme')
            continue
        on_paper = [e.get('question', '')] + list(e.get('choices') or []) \
            + [i['text'] for i in e.get('items') or []]
        if e.get('intro'):
            on_paper.append(e['intro'])
        if e.get('stem'):
            on_paper.append(e['stem'])
        # A statement that wraps over two lines of a table cell can have its row label read between the
        # lines ("... for her best friend’s (iii) birthday next year."): the page's own ruled cell holds it whole.
        cells = {fold(c) for t in D.tables(which, page) for row in t for c in row if c}
        for text in on_paper:
            if not D.has(which, page, text) and not (
                    page + 1 <= D.pages(which) and D.has(which, page + 1, text)) and not (
                    page > 1 and D.has(which, page - 1, text)) and fold(text) not in cells:
                fault(f'not printed on booklet page {page}: "{text}"')
        shape = e.get('shape')
        rows_in = e.get('rows') or []
        grid = None
        if shape == 'grid':
            try:
                grid = _grid_rows(D, page, spage, e.get('gridHead', ''), which, e.get('schemeGridHead'),
                                  e.get('gridNoHead', False), e.get('givenAliases'), e.get('gridCells'))
            except SpecError as err:
                fault(str(err))
                continue
            rows_in = [{**({'options': a, 'pick': 1, 'per': m} if isinstance(a, list) else {'answer': a}), 'marks': m,
                        'where': f'In the row where the paper prints “{given}”, the box under “{head}”'}
                       for a, m, given, head in grid[2]]
        # (a grid's answers were read from the scheme's own cells just above)
        scheme_side = [a for r in rows_in if shape not in ('verdicts', 'ticks', 'grid')
                       for a in (r.get('options') or [r['answer']])] \
            + [x for x in (e.get('directive'), e.get('note')) if x] \
            + [r['note'] for r in rows_in if r.get('note')]
        for text in scheme_side:
            if not D.has('scheme', spage, text) and not (
                    spage + 1 <= D.pages('scheme') and D.has('scheme', spage + 1, text)):
                fault(f'not printed on scheme page {spage}: "{text}"')
        for r in rows_in:
            for label in ([r['for']] if isinstance(r.get('for'), str) else r.get('for') or []):
                if not (D.has('scheme', spage, label) or D.has(which, page, label)):
                    fault(f'row label printed in neither document: "{label}"')
        if e.get('matchGrid'):
            tables = [t for t in D.tables('scheme', spage) if t and t[0] == ['Word', 'Letter']]
            expected = [[r['for'], f"{r['answer']} ({r['marks']} mark)"] for r in rows_in]
            if len(tables) != 1 or tables[0][1:] != expected:
                fault('matching awards do not match the published Word / Letter table')
        marks = e.get('marks')
        rows, total, tariff = [], 0, {'kind': 'fixed'}
        if shape in ('points', 'verdicts', 'ticks') and not all(isinstance(r.get('marks'), int) for r in rows_in):
            fault('every row needs its printed marks')
            continue
        if not isinstance(marks, int):
            fault('the part needs the marks the scheme prints for it')
            continue
        headings = None
        if shape in ('points', 'grid', 'mixed'):
            for n, r in enumerate(rows_in, 1):
                if r.get('options'):
                    pick, per = r.get('pick'), r.get('per')
                    if not (isinstance(pick, int) and isinstance(per, int) and len(r['options']) > pick >= 1):
                        fault('a mixed pick row needs its printed choice and per-answer tariff')
                        continue
                    rows.append({'id': f'r-{n}', 'kind': 'anyN', 'verbatim': 'The answers the scheme accepts',
                                 'marks': None, 'group': {'claimMax': pick, 'perOption': per, 'options': r['options']}})
                    total += pick * per
                else:
                    row = {'id': f'r-{n}', 'kind': 'point', 'verbatim': r['answer'], 'marks': r['marks']}
                    if r.get('permittedMarks'):
                        row.update(kind='criterion', permittedMarks=r['permittedMarks'])
                    rows.append(row)
                    total += r['marks']
        elif shape == 'pick':
            pick, per = e.get('pick'), e.get('per')
            if not (isinstance(pick, int) and isinstance(per, int) and len(rows_in) > pick >= 1):
                fault('a pick card needs pick, per, and more printed answers than it pays for')
                continue
            rows.append({'id': 'r-1', 'kind': 'anyN', 'verbatim': 'The answers the scheme accepts',
                         'marks': None, 'group': {'claimMax': pick, 'perOption': per,
                                                  'options': [r['answer'] for r in rows_in]}})
            total = pick * per
        elif shape in ('verdicts', 'ticks'):
            items = e.get('items') or []
            if len(items) != len(rows_in) or not items:
                fault('a tick card needs one row for each printed item')
                continue
            for n, (item, r) in enumerate(zip(items, rows_in), 1):
                scheme_text = item.get('schemeText', item['text'])
                seen, heads = _tick_column(D, spage, scheme_text)
                if seen is None and spage + 1 <= D.pages('scheme'):
                    seen, heads = _tick_column(D, spage + 1, scheme_text)
                headings = heads or headings
                if seen is None:
                    fault(f'no ticked row in the scheme\'s table for "{item["text"]}"')
                elif fold(seen) != fold(r['answer']):
                    fault(f'"{item["text"]}": the scheme ticks "{seen}", the spec says "{r["answer"]}"')
                rows.append({'id': f'r-{n}', 'kind': 'point', 'verbatim': r['answer'], 'marks': r['marks']})
                total += r['marks']
        elif shape == 'total':
            for n, r in enumerate(rows_in, 1):
                rows.append({'id': f'r-{n}', 'kind': 'point', 'verbatim': r['answer'], 'marks': None})
            total, tariff = marks, {'kind': 'questionTotal'}
        elif shape == 'unprinted':
            parts = e.get('unprintedParts') or []
            for part in parts:
                if part.get('for') and not D.has(which, page, part['for']):
                    fault(f'unprinted-answer label is not in the question: {part["for"]}')
            row = {'id': 'r-1', 'kind': 'criterion', 'verbatim': UNPRINTED_ANSWER,
                   'marks': marks, 'permittedMarks': [0, marks], 'unprinted': True}
            if parts:
                row['parts'] = [{'id': f'p-{n}', 'verbatim': part['for'], 'marks': part['marks'],
                                 'permittedMarks': [0, part['marks']]}
                                for n, part in enumerate(parts, 1)]
                totals = {0}
                for part in parts:
                    totals |= {v + part['marks'] for v in totals}
                row['permittedMarks'] = sorted(totals)
                total = sum(p['marks'] for p in parts)
            else:
                total = marks
            rows.append(row)
        else:
            fault(f'unknown shape "{shape}"')
            continue
        if not isinstance(marks, int) or total != marks:
            fault(f'the rows make {total}, the part prints {marks}')
        if bad:
            continue
        # the notes each row carries after the reveal
        items = e.get('items') or []
        for n, row in enumerate(rows):
            bits = []
            src = rows_in[n] if n < len(rows_in) and shape != 'pick' else {}
            if shape in ('verdicts', 'ticks'):
                bits.append(f'For “{items[n]["text"]}”')
            elif src.get('where'):
                bits.append(src['where'])
            elif src.get('for'):
                labels = [src['for']] if isinstance(src['for'], str) else src['for']
                bits.append('For ' + ' — '.join(f'“{x}”' for x in labels))
            if src.get('note'):
                bits.append(f'The scheme prints “{src["note"]}”')
            if n == 0:
                if e.get('sourceConflictNote'):
                    # Reviewed editorial explanation of a printed contradiction
                    # (CARD-STANDARD 10f), separate from verbatim scheme notes.
                    bits.append(e['sourceConflictNote'])
                else:
                    for printed in ((e.get('note'), e.get('directive')) if shape == 'unprinted'
                                    else (e.get('directive'), e.get('note'))):
                        if printed:
                            bits.append(f'The scheme prints “{printed}”')
                if unit == 'listening' and rule:
                    bits.append(f'The scheme states: “{rule}”')
                if e.get('answerIn') == 'chinese':
                    bits.append(SIMPLIFIED)
            if bits:
                # each bit a sentence; a quotation that ends in its own full stop takes no second one
                row['contextNote'] = ' '.join(
                    b if re.search(r'[.?!][”)]*$', b) else b + '.' for b in bits)
        question = e['question']
        if items:
            question += ' ' + ' '.join(f'{i.get("label", "")} {i["text"]}'.strip() for i in items)
        if headings and [fold(h) for h in headings] != ['True', 'False']:
            # a tick grid of categories: the printed column headings are the choices
            question += '\n' + ' | '.join(headings)
        if grid:
            question += ('' if e.get('gridNoHead') else '\n' + ' | '.join(h or '–' for h in grid[0])) + ''.join(
                '\n' + ' | '.join(c or BOX for c in row) for row in grid[1])
        q = key[1]
        card = {
            'id': card_id(year, level, key), 'subjectId': SUBJECT, 'level': LEVEL_WORD[level],
            'year': year, 'section': str(key[0]),
            'topicId': e.get('topicId') or (AURAL_TOPIC if unit == 'listening' else topics.get(q)),
            'conceptId': e.get('conceptId') or concept_for(' '.join([e['question']] + [i['text'] for i in items])),
            'questionRef': question_ref(year, level, key),
            'questionText': '\n'.join(re.sub(r'[ \t]+', ' ', ln).strip() for ln in question.split('\n')).strip(),
            'tariffModel': tariff, 'totalMarks': total, 'rows': rows,
        }
        if grid and len(rows) > 6:
            # Keep each printed table row together. Every blank has its own
            # published award; this groups those awards without splitting the
            # printed question or inventing a per-row mark.
            groups, offset = [], 0
            for prow in grid[1]:
                count = sum(not c for c in prow)
                if not count:
                    continue
                group_rows = rows[offset:offset + count]
                groups.append({'sourceCardId': f'{card["id"]}-table-row-{len(groups) + 1}',
                               'label': ' · '.join(c for c in prow if c),
                               'rowIds': [r['id'] for r in group_rows],
                               'marks': sum(r['marks'] if r['marks'] is not None else r['group']['claimMax'] * r['group']['perOption'] for r in group_rows)})
                offset += count
            assert offset == len(rows)
            card['taskGroups'] = groups
        if e.get('matchGrid'):
            card['taskGroups'] = [{'sourceCardId': f'{card["id"]}-word-{n}',
                                   'label': src['for'], 'rowIds': [row['id']], 'marks': row['marks']}
                                  for n, (row, src) in enumerate(zip(rows, rows_in), 1)]
        if e.get('choices'):
            card['questionChoices'] = list(e['choices'])
        if unit == 'listening':
            sec = key[0][1]
            section_sum[key[0]] += total
            if rule:
                card['answerLanguageRule'] = {'otherLanguageMultiplier': 0.5, 'sourceText': rule, 'schemePages': rule_pages}
            card['notes'] = (f'The scheme gives this listening question {total} {"mark" if total == 1 else "marks"} '
                             f'(scheme page {spage}); the listening booklet prints it on page {page}.')
            stem = ' '.join(x for x in (e.get('intro'), e.get('stem'), instruction) if x)
            if stem:
                card['stem'] = stem
            card['sourceMaterial'] = {
                'kind': 'source-text', 'label': 'LISTENING COMPREHENSION',
                'title': f'Section {sec}' + (f' — Question {q}' if q is not None else '') + (f'({key[2]})' if key[2] else ''),
                'pages': [page], 'sourceLabel': 'Aural Paper',
                'attribution': (f'SEC Mandarin Chinese {year} {LEVEL_TITLE[level]} Level Listening '
                                'Comprehension — © State Examinations Commission.'),
                'presentationNote': 'The question page of the listening booklet. Play the recording, then answer.'}
            regions = aural_regions(D, key)
            card['sourceMaterial'].update(regions=regions, pages=sorted({r['p'] for r in regions}))
            if shape in ('grid', 'ticks'):
                card['sourceMaterial'].update(kind='source-question', displayInline=True)
            if recording:
                card['audioMaterial'] = {**recording['source'], 'label': f'Section {sec} · listening'}
        else:
            if card['topicId'] is None:
                faults.append(f'{where}: Question {q} has no heading in the Atlas wave file')
                continue
            card['notes'] = (f'The scheme gives this part {total} {"mark" if total == 1 else "marks"} '
                             f'(scheme page {spage}); the paper prints it on page {page} of the written booklet.')
            if e.get('stem'):
                card['stem'] = e['stem']
            pages = P.passage_pages.get((key[0], q)) or [page]
            card['sourceMaterial'] = {
                'kind': 'source-text', 'label': f'Question {q}',
                'title': 'The material this question is about', 'pages': sorted(set(pages) | {page}),
                'attribution': (f'SEC Mandarin Chinese {year} {LEVEL_TITLE[level]} Level examination paper — '
                                '© State Examinations Commission.'),
                'presentationNote': 'Read the material exactly as the examination printed it, then answer.'}
            if key[2]:
                regions = written_regions(D, q, key[2], [page])
                if key[3] and shape not in ('grid', 'ticks'):
                    # The exact sub-question is printed as accessible card
                    # text. Its reader needs the common passage, not the other
                    # sub-questions belonging to this letter.
                    whole_part = written_regions(D, q, key[2], [page], include_heading=False)
                    regions = [r for r in regions if r not in whole_part]
                card['sourceMaterial']['regions'] = regions
                card['sourceMaterial']['pages'] = sorted({r['p'] for r in regions})
                if shape in ('grid', 'ticks'):
                    own = written_regions(D, q, key[2], [page], include_heading=False)
                    passage = {**card['sourceMaterial'],
                               'regions': [r for r in regions if r not in own]}
                    passage['pages'] = sorted({r['p'] for r in passage['regions']})
                    if key[3]:
                        # The existing reading cards keep their individual
                        # statement identities. Show that row, with the printed
                        # instruction and column headings, without its neighbours.
                        wanted = fold(items[0]['text']) if len(items) == 1 else None
                        pdf_page = D.doc('written')[page - 1]
                        hits = []
                        for table in pdf_page.find_tables(strategy='lines').tables:
                            for n, cells in enumerate(table.extract()):
                                if n and any(wanted == fold(ROW_LABEL.sub('', c or '')) for c in cells):
                                    hits.append((table, n))
                        if len(hits) != 1:
                            raise SpecError(f'{where}: cannot isolate the printed statement row')
                        table, n = hits[0]
                        bounds = [dict(own[0]), {'p': page, 'r': list(own[0]['r'])}]
                        bounds[0]['r'] = list(bounds[0]['r'])
                        bounds[0]['r'][3] = round(table.rows[0].bbox[3] / pdf_page.rect.height, 6)
                        bounds[1]['r'][1] = round(table.rows[n].bbox[1] / pdf_page.rect.height, 6)
                        bounds[1]['r'][3] = round(table.rows[n].bbox[3] / pdf_page.rect.height, 6)
                        own = bounds
                    card['sourceMaterial'] = {
                        **card['sourceMaterial'], 'kind': 'source-question',
                        'label': f'Question {q}({key[2]})', 'title': 'The printed question and table',
                        'pages': sorted({r['p'] for r in own}), 'regions': own, 'displayInline': True,
                        'presentationNote': 'The table exactly as the examination printed it.'}
                    if passage['pages']:
                        card['additionalSourceMaterials'] = [passage]
        if e.get('matchGrid'):
            card['sourceMaterial'].update(kind='source-question', displayInline=True)
        if unit == 'listening' and not listening:
            continue
        if unit == 'listening' and not recording:
            faults.append(f'{where}: no recording listed for {year} in man_specs/audio.json')
            continue
        cards.append(card)
        covered.update(covers)
    # the scheme's printed section totals close the listening test
    if listening and any(e['unit'] == 'listening' for e in spec.get('cards', [])):
        S.asks()
        for sec, want in sorted(S.unit_marks.items()):
            if sec.startswith('L') and section_sum.get(sec) != want:
                faults.append(f'{year} {level} Section {sec[1]}: the cards make {section_sum.get(sec, 0)}, '
                              f'the scheme prints {want}')
        missing = [a.key for a in P.asks() if a.kind == 'listening' and a.key not in covered]
        if missing:
            faults.append(f'{year} {level}: listening parts no card holds: {missing}')
    return cards, covered, faults


def order_faults(D, spec, year, level):
    """A second look at the listening entries that the page check cannot
    take: an answer printed on the right page but written under the wrong
    question. The scheme prints its answers in the order of its questions, so
    walking the entries in order, each answer (each statement of a tick
    table) must be found in the scheme's text AFTER the one before it. A tick
    table's tick can fall in the middle of a wrapped statement, so ticks are
    taken out of both sides first."""
    listening = [e for e in spec.get('cards', []) if e.get('unit') == 'listening']
    pages = sorted({p for e in listening for p in (e.get('schemePage', 0), e.get('schemePage', 0) + 1)
                    if 1 <= p <= D.pages('scheme')})
    plain = lambda t: fold(t).replace('✓', '')
    text = ''.join(plain(D.text('scheme', p)) for p in pages)
    pos, out = 0, []
    for e in listening:
        if e.get('shape') in ('grid', 'unprinted'):
            continue
        wanted = [i.get('schemeText', i.get('text', '')) for i in e.get('items', [])] if e.get('shape') in ('ticks', 'verdicts') \
            else [r.get('answer', '') for r in e.get('rows', [])]
        for a in wanted:
            j = text.find(plain(a), pos) if plain(a) else -1
            if j < 0:
                out.append(f'{year} {level} {tuple(e["key"])}: "{a}" is not printed after the answer before it '
                           f'(is it under the right question?)')
            else:
                pos = j + 1
    return out


# ----------------------------------------------------------------- draft ---
def _tick_row(D, statement):
    """(scheme page, ticked heading, marks, the printed row label) for a row of
    one of the scheme's ruled tick tables, or None."""
    want = fold(statement)
    if not want:
        return None
    for page in range(1, D.pages('scheme') + 1):
        for table in D.tick_tables(page):
            if not table:
                continue
            head = table[0]
            for row in table[1:]:
                if not any(want == fold(re.sub(r'^\((?:[a-h]|i{1,3}|iv|v)\)\s*', '', c)) for c in row if c):
                    continue
                hits = [i for i, c in enumerate(row) if c and c[0] in TICKS]
                if len(hits) != 1 or hits[0] >= len(head) or not head[hits[0]]:
                    continue
                m = re.search(r'(\d+)\s*marks?', row[hits[0]])
                return page, head[hits[0]], int(m.group(1)) if m else None
    return None


def _choices(D, page, question):
    """The options the booklet prints under a tick-box question, in order."""
    lines = [' '.join(x.split()) for x in D.doc('aural')[page - 1].get_text().split('\n')]
    lines = [unligature(x) for x in lines if x.strip()]
    want = fold(question)
    for i, line in enumerate(lines):
        mine = fold(re.sub(r'^(?:\d\.\s*)?(?:\([a-h]\)\s*)?', '', line))
        if not mine or not (mine == want or (len(mine) >= 12 and want.endswith(mine) and i
                                             and want.startswith(fold(re.sub(
                                                 r'^(?:\d\.\s*)?(?:\([a-h]\)\s*)?', '', lines[i - 1]))[:12]))):
            continue
        out = []
        for nxt in lines[i + 1:]:
            if re.match(r'^(\(?[a-h]\)|\d\.|Section\b|Leaving\b|True\b|Indicate\b|Answer\b|\d+$)', nxt):
                break
            out.append(nxt)
        return out if 2 <= len(out) <= 6 else []
    return []


def draft(year, level):
    """A first spec for the listening test from the two documents, to REVIEW
    against the rendered pages: what the readers paired cleanly is filled in,
    the rest is left with shape "TODO" for the review to complete."""
    P, S, D = ManPaper(year, level, SUBJECT), ManScheme(year, level, SUBJECT), Docs(year, level)
    asks = [a for a in P.asks() if a.kind == 'listening']
    texts = {a.key: a.full_text for a in P.asks()}
    S.split_against(texts.get)
    scheme = collections.defaultdict(list)
    for a in S.asks():
        if a.unit == 'listening':
            scheme[a.key].append(a)
    pages, intros = {}, {}
    for page in range(1, D.pages('aural') + 1):
        text = D.text('aural', page)
        m = re.search(r'Section ([A-F])\b', text)
        if m and 'You will hear' in text:
            pages['L' + m.group(1)] = page
            hear = re.search(r'(You will hear.*?\.)(?=\s|$)', text)
            intros['L' + m.group(1)] = hear.group(1) if hear else ''
    rule, instruction = 'TODO', 'TODO'
    for page in range(1, D.pages('scheme') + 1):
        text = D.text('scheme', page)
        m = re.search(r'LISTENING COMPREHENSION\s*[-:‐–]\s*\d+\s*MARKS\s*(.*?)\s*Section A', text, re.S)
        if m:
            rule = re.sub(r'\s+', ' ', m.group(1)).strip()
    for page in range(1, D.pages('aural') + 1):
        m = re.search(r'(Questions to be answered in [^.]*\.)', D.text('aural', page))
        if m:
            instruction = m.group(1)
            break
    out, ticked = [], collections.OrderedDict()
    for a in asks:
        got = scheme.get(a.key) or []
        g = got[0] if len(got) == 1 else None
        page = pages.get(a.section)
        statement = a.text.split(' copyright owner')[0].strip()
        row = _tick_row(D, statement)
        if row:
            parent = (a.section, a.q, a.letter if a.roman else None, None)
            ticked.setdefault(parent, {'unit': 'listening', 'key': list(parent), 'covers': [], 'page': page,
                                       'schemePage': row[0], 'intro': intros.get(a.section, ''),
                                       'question': re.sub(r'\s*True\s+False\s*$', '', a.stem or '') or 'TODO',
                                       'shape': 'ticks', 'items': [], 'rows': [],
                                       'marks': 0})
            e = ticked[parent]
            if e not in out:
                out.append(e)
            e['covers'].append(list(a.key))
            e['items'].append({'label': f'({a.roman or a.letter})', 'text': statement})
            e['rows'].append({'answer': row[1], 'marks': row[2]})
            e['marks'] += row[2] or 0
            continue
        q = a.text.split('?')[0] + '?' if '?' in a.text else a.text
        e = {'unit': 'listening', 'key': list(a.key), 'page': page, 'schemePage': g.page if g else None,
             'intro': intros.get(a.section, ''), 'question': q.strip()}
        choices = _choices(D, page, q.strip()) if page else []
        if choices:
            e['choices'] = choices
        if g and g.marks and g.answers and not g.table and g.answers[0] not in ('True', 'False'):
            answers = [re.sub(f'[{TICKS}]', '', x).strip() for x in g.answers if x.strip()]
            directive = ' '.join(g.directives)
            m = re.search(r'any (one|two|three) of', directive, re.I)
            want = None
            if g.notation:
                n = re.fullmatch(r'(\d+) × (\d+)', g.notation)
                want = (int(n.group(1)), int(n.group(2))) if n else None
            parts = [x.strip() for x in ' '.join(answers).split(';') if x.strip()]
            if m:
                pick = {'one': 1, 'two': 2, 'three': 3}[m.group(1).lower()]
                e.update(shape='pick', pick=pick, per=g.marks // pick, marks=g.marks, directive=directive,
                         rows=[{'answer': x} for x in parts])
            elif want and want[0] > 1 and len(parts) == want[0]:
                e.update(shape='points', marks=g.marks, rows=[{'answer': x, 'marks': want[1]} for x in parts])
            else:
                e.update(shape='points', marks=g.marks, rows=[{'answer': ' '.join(answers), 'marks': g.marks}])
        else:
            e.update(shape='TODO', marks=g.marks if g else None,
                     rows=[{'answer': x} for x in (g.answers if g else [])])
        out.append(e)
    return {'year': year, 'level': level, 'listeningRule': rule, 'listeningInstruction': instruction,
            'cards': out}


HOSTED = os.path.join(ROOT, 'components', 'MarkBank', 'hostedAudio.json')


def listening_ready(year):
    """A year's listening cards join the deck only once its recording can be
    played from Storage: a student never gets a Mandarin listening card that
    cannot play (coordinator, 14 December 2026: the SEC archive is not
    blocked, so the recordings are fetched and hosted, never pinned as
    waiting). Read from the shipped list of hosted recordings, so the deck
    and the hosted-audio test cannot disagree. MAN_LISTENING=1 builds the
    listening cards regardless: for the listening branch only, which merges
    after the hosting change is on main."""
    rec = _recording(year)
    if not rec:
        return False
    if os.environ.get('MAN_LISTENING') == '1':
        return True
    path = f'audio/{year}/{rec["source"]["secFileid"]}'
    with open(HOSTED, encoding='utf-8') as fh:
        return path in fh.read()


# The sittings whose new cards have been reviewed and released, newest first
# (lane rule: a small batch of sittings to a pull request).
RELEASED = {(2025, 'hl'), (2026, 'hl'), (2022, 'hl'), (2025, 'ol'), (2023, 'hl'), (2026, 'ol'), (2024, 'hl'), (2022, 'ol'), (2023, 'ol'), (2024, 'ol')}


def sitting_cards(P, S, year, level):
    """(cards, the census keys they hold, {key: (reason, evidence)} for parts
    whose card is written and waits). A spec with a fault stops the build: a
    card is never dropped quietly."""
    if (year, level) not in RELEASED:
        return [], set(), {}
    D = Docs(year, level)
    cards, held = writing_cards(P, D, year, level)
    waiting = {}
    spec = load_spec(year, level)
    ready = listening_ready(year)
    if spec:
        # a year whose recording is not yet playable keeps its listening
        # cards out of the deck, and their review out of this build's way
        more, cov, faults = spec_cards(P, S, D, spec, year, level, listening=ready)
        if ready:
            faults = faults + order_faults(D, spec, year, level)
        if faults:
            raise SystemExit('man_more: ' + '; '.join(faults[:6]))
        cards.extend(more)
        held |= cov
    if not ready:
        rec = _recording(year)
        for a in P.asks():
            if a.kind == 'listening':
                waiting[a.key] = (
                    'the listening card waits for the hosted copy of the SEC recording',
                    f'{year} {level.upper()} Listening Comprehension Test: the SEC archive lists the recording '
                    f'as exampapers/{year}/{rec["source"]["secFileid"]}. The card is made from the sitting\'s '
                    f'reviewed spec (man_specs/) and joins the deck once the copy is in Storage '
                    f'(audio/{year}/{rec["source"]["secFileid"]}).')
    return cards, held, waiting


def check(year, level, listening=True, quiet=False):
    spec = load_spec(year, level)
    P, D = ManPaper(year, level, SUBJECT), Docs(year, level)
    S = ManScheme(year, level, SUBJECT)
    faults = []
    try:
        w, wcov = writing_cards(P, D, year, level)
    except SpecError as err:
        w, wcov = [], set()
        faults.append(str(err))
    cards, cov, f2 = spec_cards(P, S, D, spec, year, level, listening) if spec else ([], set(), [])
    faults += f2
    if not quiet:
        kinds = collections.Counter(a.kind for a in P.asks())
        print(f'{year} {level}: writing {len(w)} card(s) holding {len(wcov)} of {kinds["writing"]} parts; '
              f'spec {len(cards)} card(s) holding {len(cov)} parts; {len(faults)} fault(s)')
        for f in faults:
            print('   FAULT', f)
    return w + cards, wcov | cov, faults


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', nargs='?', type=int)
    ap.add_argument('level', nargs='?')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--dump', action='store_true')
    ap.add_argument('--order', action='store_true',
                    help='also check that the listening answers follow the scheme\'s printed order')
    args = ap.parse_args()
    which = [(args.year, args.level)] if args.year else sittings(SUBJECT)
    if args.draft:
        json.dump(draft(args.year, args.level), sys.stdout, ensure_ascii=False, indent=1)
        return 0
    bad = 0
    for year, level in which:
        cards, _cov, faults = check(year, level)
        bad += len(faults)
        if args.order:
            late = order_faults(Docs(year, level), load_spec(year, level) or {}, year, level)
            bad += len(late)
            print(f'{year} {level}: {len(late)} answer(s) out of the scheme\'s order')
            for f in late:
                print('   ORDER', f)
        if args.dump:
            json.dump(cards, sys.stdout, ensure_ascii=False, indent=1)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
