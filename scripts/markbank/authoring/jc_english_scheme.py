#!/usr/bin/env python3
"""
Junior Cycle English: read a marking scheme into what it prints for each ask.

    python3 scripts/markbank/authoring/jc_english_scheme.py 2026 higher [--json]

The scheme reprints each question in bold, then marks it one of four ways, all
read from the page, none inferred:
  1. tick-box answers: the correct option carries a Wingdings tick (U+F0FC).
     The tick is matched to the option printed on ITS line (same baseline, the
     nearest option text to its left), never by text order: the flat text layer
     puts every tick at the end of the page's run.
     "Award 2 marks for each correct answer." / "Each correct answer marks x 2"
     prices each tick.
  2. named items: "Name of novel or short story x 1 mark" - a criterion the
     student claims, with the scheme's own words and marks.
  3. a small table under "Mark Ex 5 marks in line with the table below.":
     a row of band names over a row of marks (Ordinary 2026: 5, 3, 2, 0 -
     the table prints no 4 and no 1, and the card offers exactly those).
  4. "Mark by impression Ex N marks." over a Quality of Response grid: a band
     name (High / Medium or Middle / Low), its printed range, and its bullets.
Around them: the expectation paragraphs ("Expect candidates to ..."), the
scheme's own answer where it prints one ("According to the poster, a red fox
eats ..."), and indicative material ("Indicative material:" bullets to "Etc.").

The join to the paper is on question number and letter, and it is then CHECKED
on wording: the scheme's bold reprint of the ask must read as the paper's ask.
A difference is reported, never repaired: the card keeps the paper's words.

Stops at "The Assessment Task" (2019: the written task of the Classroom-Based Assessment, marked after the
paper's last question) and at "Appendix" (the modified scheme for candidates with a spelling and
written punctuation waiver, Higher pages 22 to 29), which is reported, not read.
"""
import json
import os
import re
import sys

import fitz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jc_english_paper as P  # noqa: E402

QHEAD = re.compile(r'^Question\s+(\d+)(?:\s+\(A & B\))?(?:\s+\((\d+)\s*[Mm]arks?\))?$')  # 2025 HL Q8: "(15 Marks)"; 2017 OL "Question 10 (A & B)"
AWARD_EACH = re.compile(r'(?:Award (\d+) marks? for each correct answer|Each correct answer marks? x (\d+))')
# "Name of film x 2 marks"; 2025 OL also prices "Name a play you have studied x 1 mark", "Title of novel x 1 mark",
# "Author x 1 mark" and "Heading x 2 marks".
# 2024 OL Q7(a) "Title of novel: Award 1 mark", Q11(a) "Title of poem: 1 mark"
# 2023 OL Q4(a) "Title of poem – 1 mark"
NAME_ROW = re.compile(r'^((?:Name|Title) .+?|Author|Heading)(?:\s+x\s*|:\s*(?:Award\s+)?\(?|\s+[–-]\s+)(\d+)\s*marks?\b\)?\s*(.*)$')  # 2018 OL Q8(a) "Name of novel or short story: (1 mark)"
TITLE_AWARD = re.compile(r'^Award (\d+) marks? for any reasonable (?:title|heading)\.?$')  # 2024 OL Q6, beside its grid
# 2025 OL Q9: "Mark by impression Ex 15"; 2024 HL Q7 "Mark by impression ex 20.", OL Q11(c) "... Ex 10 x 3"
IMPRESSION = re.compile(r'^Mark\b.*?\b[Ee]x\s*(\d+)(?:\s*marks?\b.*|\s*x\s*(\d+)|\.|\s*\(\1\s*marks?\))?$')  # 2018 OL Q13(d) "Ex 5 (5 marks)"
TABLE_CUE = re.compile(r'^(Award in accordance with following table:|Mark .*in line with (?:the )?table below\.?'
                       r'|Mark Ex \d+ using the table below:'  # 2022 OL Q1, Q6, Q12
                       r'|Award \d+ marks in line with (?:Table \d+|table below)'  # 2024 OL Q5, Q9
                       r'|Mark by impression Ex \d+ using only the marks as outlined in Table \d+\.?'  # 2019 HL Q5
                       # 2017 OL Q5 "Mark by Impression Ex 5 marks using the marks as outlined in Table 1", Q10 "Mark each
                       # response by Impression Ex 4 marks using the marks as outlined in Table 4"
                       r'|Mark (?:each \w+ )?by [Ii]mpression Ex \d+ marks using the marks as outlined in Table \d+\.?)$')
INDICATIVE = re.compile(r'^(Indicative (material|responses|content|[Pp]oints)|References may be made to'
                        r'|Elements of effective [\w ]+ in the context of this task):$')
# 2025 HL Q10: "References may be made to:"; 2019 "Indicative Points:"; 2018 HL Q1 "Indicative content:", HL Q6
# "Elements of effective descriptive writing in the context of this task:"
RANGE = re.compile(r'^(\d+)\s*[-–]\s*(\d+)$')
CELL = re.compile(r'^(\d+)(?:\s*[-–]\s*(\d+))?$')  # a table cell: "6", or a range "4-5" (2023 HL Q6(d)), "8-7" (Q6(e))
# 2023 HL Q6: "(a) – (c) Award 2 + 2 + 2 marks", one equal price per tick-box part
# 2023 OL prices its short answers in a sentence: "Award 1 mark for Todd Douglas Miller.", "Award 2 marks (1 + 1) for
# Neil Armstrong and Buzz Aldrin", "Award 2 marks for – first human mission to land on moon or words to that effect."
AWARD_FOR = re.compile(r'^Award (\d+) marks?(?:\s*\((\d+(?:\s*\+\s*\d+)+)\))? for\s*(?:–\s*)?(.+?)\.?$')
# 2023 OL Q5 "Tick one box only in each case. (5 x 1 mark)"; Q12's head "(5 x 1 marks)"
# 2019 HL Q3 "(5 × 1 marks)", OL Q14 "(5 × 1 Marks)"
TIMES_MARK = re.compile(r'\((\d+)\s*[x×]\s*(\d+)\s*[Mm]arks?\)$')
# 2017 prints the price of each part once, at the right under the question's last part: OL Q1 "(4 × 5 marks)", HL Q4
# "5 × 1 marks" without brackets
TRAILING_PRICE = re.compile(r'^\(?(\d+)\s*[x×]\s*(\d+)\s*[Mm]arks?\)?$')
CORRECTION = re.compile(r'^(.+?[.?!]”?)\s*\(([^()]+)\)$')  # 2022 HL Q3: the paper's sentence, its correction after it
CAPPED = re.compile(r'^Award each correct answer (\d+) marks? up to a maximum of (\d+) marks?\.?$')  # 2022 HL Q7
EX_ONLY = re.compile(r'^Ex (\d+) marks?\.$')  # 2023 OL Q4(b) "Ex 3 marks." after its guidance, no "Mark by"
# 2017 OL Q16: "No marks awarded for (a) and (b)": the parts that name what (c) is about earn nothing
NO_MARKS = re.compile(r'^No marks awarded for \(([a-h])\)(?: and \(([a-h])\))?\.?$')
# 2017 OL Q11 prices the headline inside its guidance: "Reports should include a headline (2 marks)"
PRICED_IN_PROSE = re.compile(r'\b([A-Z]\w+ should include an? (\w+)) \((\d+) marks?\)')
AWARD_SUM = re.compile(r'^\(([a-z])\)\s*[-–]\s*\(([a-z])\)\s*Award (\d+)((?:\s*\+\s*\d+)+) marks?\.?$')
LEVEL = re.compile(r'^(High|Medium|Middle|Low)$')
POINT = re.compile(r'^•\s*(.+?)\s*\((\d+) marks?\)\s*[-–]\s*(.+)$')  # 2018 OL Q12 "• David Walliams (1 mark) - Capital Letters"
DIGITS = re.compile(r'^\d+$')


def norm(text):
    text = text.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    text = text.replace('…', '...').replace('–', '-').replace('\u2010', '-')  # 2022 OL Q9(a) "twenty‐seventh"
    return re.sub(r'[\s.]+', ' ', text).strip().lower()


def ticks_on(page):
    out = []
    for block in P.rawdict(page)['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                if 'Wingdings' not in span['font']:
                    continue
                for ch in span['chars']:
                    if ord(ch['c']) == 0xF0FC:
                        out.append(fitz.Rect(ch['bbox']))
    return out


def circles_on(page):
    """2018 HL Q7: the scheme rings the right word of each pair with a drawn rounded box (curves and lines, about
    33 x 22 pt). Returns (box, the words inside it)."""
    words = page.get_text('words')
    out = []
    for d in page.get_drawings():
        r = d['rect']
        if not (15 < r.height < 30 and 15 < r.width < 90) or not any(i[0] == 'c' for i in d['items']):
            continue
        inside = [w[4] for w in words if r.contains(fitz.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2))]
        if inside:
            out.append((r, ' '.join(inside)))
    return out


def cell_runs(l, rules, words):
    """2022 OL sets the names of two cells of its band table as one run ("Very Good Attempt Reasonable Attempt"):
    the table's rule between two of its words parts them."""
    mid = (l.y0 + l.y1) / 2
    cuts = [x for x, y0, y1 in rules if y0 <= mid <= y1 and l.x0 < x < l.x1]
    ws = [w for w in words if l.x0 - 1 <= w[0] and w[2] <= l.x1 + 1 and abs((w[1] + w[3]) / 2 - mid) < 4]
    if not cuts or len(ws) < 2:
        return [l]
    pieces = [[ws[0]]]
    for a, b in zip(ws, ws[1:]):
        if any(a[2] <= x <= b[0] for x in cuts):
            pieces.append([b])
        else:
            pieces[-1].append(b)
    if len(pieces) == 1:
        return [l]
    return [P.Line(l.page, (p[0][0], l.y0, p[-1][2], l.y1), P.clean(' '.join(w[4] for w in p)), l.bold, l.lead_bold)
            for p in pieces]


def scheme_lines(year, level):
    doc = P.open_pdf(P.paper_path(year, level, 'markingschemes'))
    pages, appendix = [], None
    for pno in range(1, doc.page_count + 1):
        page = doc[pno - 1]
        lines = []
        rules = [(d['rect'].x0, d['rect'].y0, d['rect'].y1) for d in page.get_drawings()
                 if d['rect'].width < 2 and d['rect'].height > 8]
        words = page.get_text('words') if rules else []
        for l in [piece for run in P.page_lines(page, pno) for piece in cell_runs(run, rules, words)]:
            if l.y0 > 760 and (P.FURNITURE.match(l.text) or l.text.startswith('Junior Cycle')):
                continue
            if l.y0 > 750 and (re.fullmatch(r'\[\d+\]', l.text) or re.fullmatch(
                    r'(?:\[\d+\]\s*)?(?:English\s*[–-]\s*)?(?:Higher|Ordinary) Level\s*[–-]\s*Marking Scheme', l.text)):
                continue  # 2017's foot: "[10]" over "English – Higher Level- Marking Scheme"; "[14] Ordinary Level – ..."
            if l.y0 > 715 and DIGITS.match(l.text) and 280 < l.x0 < 320:
                continue  # 2024 prints its page number higher, at y 729
            if lines and re.match(r'^x\s*\d+\s*marks?$', l.text) and abs(lines[-1].y0 - l.y0) < 3:
                # 2025 OL Q12 sets "Author" and its "x 1 mark" as two runs on one line
                prev = lines[-1]
                lines[-1] = P.Line(pno, (prev.x0, prev.y0, l.x1, prev.y1), prev.text + ' ' + l.text, prev.bold and l.bold,
                                   prev.lead_bold)
                continue
            if lines and re.match(r'^\d+\s*marks?$|^\(\d+\s*marks?\)$', l.text) and lines[-1].text.endswith(':') and abs(lines[-1].y0 - l.y0) < 3:
                # 2022 OL sets "Title of novel:" and its "1 mark" as two runs on one line; 2018 OL Q8(b) "Author:" and
                # "(1 mark)"
                prev = lines[-1]
                lines[-1] = P.Line(pno, (prev.x0, prev.y0, l.x1, prev.y1), prev.text + ' ' + l.text, prev.bold and l.bold,
                                   prev.lead_bold)
                continue
            lines.append(l)
        for l in lines:
            if l.text.startswith('Appendix') and appendix is None:
                appendix = pno
        pages.append({'no': pno, 'lines': lines, 'ticks': ticks_on(page), 'shapes': P.page_shapes(page),
                      'circles': circles_on(page)})
    return doc, pages, appendix


def blocks(year, level):
    """{(question, letter or None): [lines]} plus the question-level lines."""
    doc, pages, appendix = scheme_lines(year, level)
    out, qlevel, heads = {}, {}, {}
    q, key = None, None
    for pg in pages:
        if appendix and pg['no'] >= appendix:
            break
        # the banner is bold; 2018 also names the task in its regular-weight table of sections on page 6
        task = next((l for l in pg['lines'] if l.text.startswith('The Assessment Task') and l.bold), None)
        if task is not None:
            # 2019 marks the Classroom-Based Assessment's written task after the paper's last question (HL page 21,
            # OL page 25), under a banner of its own and with its own "Question 1" to "Question 3": not the paper's
            pg = dict(pg, lines=[l for l in pg['lines'] if (l.y0, l.x0) < (task.y0, task.x0)])
        if pg['no'] < 5 and not any(QHEAD.match(l.text) for l in pg['lines']):
            continue  # cover, note to teachers, general indicators, the general levels grid
        for l in pg['lines']:
            if P.inside(l, pg['shapes']['banners']):
                continue
            m = QHEAD.match(l.text)
            if m and l.bold and l.x0 < 80:
                q, key = int(m.group(1)), None
                heads[q] = {'page': pg['no'], 'y': l.y0, 'marks': int(m.group(2)) if m.group(2) else None,
                            'marksLine': l.text if m.group(2) else None}
                qlevel[q] = []
                continue
            if q is None:
                continue
            bm = P.BARE_MARKS.match(l.text)  # 2018 prints "15 marks" on the head's line, at its right
            mk = P.MARKS.match(l.text) or (bm if bm and l.x0 > 400 and not qlevel[q] and heads[q]['page'] == pg['no']
                                           and abs(l.y0 - heads[q]['y']) < 4 else None)
            if mk and heads[q]['marks'] is None and key is None:
                heads[q]['marks'], heads[q]['marksLine'] = int(mk.group(1)), l.text
                continue
            tm = TIMES_MARK.fullmatch(l.text)
            if tm and key is None and heads[q]['marks'] in (None, int(tm.group(1)) * int(tm.group(2))):
                # (2019 OL Q7 heads its question "(10 marks)" and prints "(5 × 2 marks)" under the stem)
                # 2023 OL Q12 heads its question "(5 x 1 marks)": five parts at one mark each
                heads[q].update(marks=int(tm.group(1)) * int(tm.group(2)), each=int(tm.group(2)), eachLine=l.text)
                continue
            tp = TRAILING_PRICE.fullmatch(l.text)
            if (tp and key is not None and l.x0 > 400 and heads[q].get('each') is None
                    and heads[q]['marks'] == int(tp.group(1)) * int(tp.group(2))):
                heads[q].update(each=int(tp.group(2)), eachLine=l.text)
                continue
            if key is None and AWARD_SUM.match(l.text):
                qlevel[q].append(l)  # 2023 HL Q6 "(a) – (c) Award 2 + 2 + 2 marks" prices the parts; it opens none
                continue
            lab = P.LABEL.match(l.text)
            # 2025 OL sets some labels in regular weight ("(a) How long can a chimpanzee live for?" at x 74.7, Q2's
            # "(a)" at x 85): a regular label counts only as the question's next letter, so prose that opens "(b)"
            # mid-block cannot start a part.
            nxt = 'a' if key is None else chr(ord(key[1]) + 1)
            # 2024 HL Q8 indents its bold "(a)" and "(b)" to x 106, under the question's "Title of poem:"
            if lab and (l.x0 < 90 and (l.lead_bold and l.x0 < 80 or lab.group(1) == nxt)
                        or l.x0 < 110 and l.lead_bold and lab.group(1) == nxt):
                key = (q, lab.group(1))
                out[key] = []
                if lab.group(2):
                    out[key].append(P.Line(l.page, (l.x0 + 18, l.y0, l.x1, l.y1), lab.group(2), True))
                continue
            (out[key] if key else qlevel[q]).append(l)
        if task is not None:
            break
    return doc, pages, appendix, heads, qlevel, out


def wraps(last, l):
    """A sentence carried on to the next printed line: it starts in lower case and the line above stops mid-sentence
    (2025 OL Q11(b) "... and it" / "sounds exciting, etc."; 2025 HL Q10 "Absence of date and" over a wide line gap)."""
    return l.text[:1].islower() and not last.text.startswith('•') and not re.search(r'[.:;!?]$', last.text.rstrip())


def paragraphs(lines):
    paras, cur, last = [], [], None
    cuts = {}  # paragraph index -> line positions where it carried on over a page or a gap
    for l in lines:
        if last is not None and (l.page != last.page or l.y0 - last.y1 > 8 or l.text.startswith('•')):
            if wraps(last, l):
                cuts.setdefault(len(paras), []).append(len(cur))
            else:
                # each bullet its own paragraph (2025 OL Q8(a) prints its answers as a bullet list)
                paras.append(cur)
                cur = []
        cur.append(l)
        last = l
    if cur:
        paras.append(cur)
    out = []
    for i, p in enumerate(paras):
        text = ' '.join(x.text for x in p)
        if i in cuts:
            # the scheme's flat text has the page's furniture between the two halves: each half is lifted
            edges = [0] + cuts[i] + [len(p)]
            JOINED[text] = [' '.join(x.text for x in p[a:b]) for a, b in zip(edges, edges[1:])]
        out.append(text)
    return out


JOINED = {}  # a joined bullet -> the printed lines it was joined from (for the lift check)


def bullets(lines):
    """Bullet lines with their wrapped continuations joined; other lines kept as they are."""
    out = []
    dash = None
    for l in lines:
        if l.text in ('-', '\u2013'):
            dash = l  # 2018 OL Q7 sets each sub-item's dash apart from its words, 2 pt higher
            continue
        if dash is not None:
            text, dash = f'{dash.text} {l.text}', None
            out.append([l, text, [text]])
            continue
        if out and not out[-1][1].startswith('•') and wraps(out[-1][0], l):
            out[-1][0] = l
            out[-1][1] += ' ' + l.text
            out[-1][2].append(l.text)
        elif l.text.startswith('•') or not out or not out[-1][1].startswith('•') or l.x0 <= out[-1][0].x0 + 2:
            out.append([l, l.text, [l.text]])
        else:
            out[-1][1] += ' ' + l.text
            out[-1][2].append(l.text)
    for _, text, parts in out:
        JOINED[text] = parts
    return [t for _, t, _ in out]


def small_table(lines, start):
    """A row of band names over a row of marks, printed after `start`."""
    after = [l for l in lines if (l.page, l.y0) > (start.page, start.y0)]
    rows = {}
    for l in after:
        if CELL.match(l.text):
            rows.setdefault((l.page, round(l.y0)), []).append(l)
    digit_rows = [v for v in rows.values() if len(v) >= 3]
    if not digit_rows:
        return None, []
    cells = sorted(min(digit_rows, key=lambda v: (v[0].page, v[0].y0)), key=lambda l: l.x0)
    # 2023 HL Q6(d) prints its cue at the foot of one page and its table at the head of the next
    top = start.y1 if start.page == cells[0].page else 0
    # (2017 OL Q7 sets "Table 2" a point into its cue line's foot: the table's head starts below the cue's top)
    heads = [l for l in after if l.page == cells[0].page and min(top - 1, start.y0 + 4 if top else 0) <= l.y0 < cells[0].y0 - 1
             and re.match(r'^Table \d+$', l.text)]
    labels = [l for l in after if l.page == cells[0].page and top - 1 <= l.y0 < cells[0].y0 - 1 and not CELL.match(l.text)
              and l not in heads]  # 2024 OL Q5(a) heads its table "Table 1": the cue names it
    return table_bands(cells, labels, heads)


def uncued_table(lines):
    """A table of band names over marks that no cue line introduces (2023 HL Q6(e) after its indicative list, Q9's
    table of errors): its header is the rows of two or more cells standing directly above the row of marks."""
    rows = {}
    for l in lines:
        if CELL.match(l.text):
            rows.setdefault((l.page, round(l.y0)), []).append(l)
    digit_rows = [v for v in rows.values() if len(v) >= 3]
    if not digit_rows:
        return None, []
    cells = sorted(min(digit_rows, key=lambda v: (v[0].page, v[0].y0)), key=lambda l: l.x0)
    above = {}
    for l in lines:
        if l.page == cells[0].page and l.y1 <= cells[0].y0 + 1 and not CELL.match(l.text):
            above.setdefault(round(l.y0), []).append(l)
    labels, edge = [], cells[0].y0
    for y in sorted(above, reverse=True):
        row = above[y]
        if len(row) < 2 or edge - max(x.y1 for x in row) > 20:
            break
        labels += row
        edge = min(x.y0 for x in row)
    if not labels:
        return None, []
    return table_bands(cells, labels, [])


def table_bands(cells, labels, heads):
    """Each column's printed name over its printed mark."""
    cols = [[] for _ in cells]
    for l in labels:
        cx = (l.x0 + l.x1) / 2
        i = min(range(len(cells)), key=lambda k: abs((cells[k].x0 + cells[k].x1) / 2 - cx))
        cols[i].append(l)
    bands = []
    for cell, col in zip(cells, cols):
        name = ' '.join(x.text for x in sorted(col, key=lambda x: x.y0))
        JOINED[name] = [x.text for x in sorted(col, key=lambda x: x.y0)]
        a, b = CELL.match(cell.text).groups()
        marks = [int(a)] if b is None else list(range(min(int(a), int(b)), max(int(a), int(b)) + 1))
        bands.append({'label': name, 'printed': cell.text, 'marks': marks})
    used = set(id(x) for x in labels) | set(id(x) for x in cells) | set(id(x) for x in heads)
    return bands, used


def quality_grid(lines):
    """The Quality of Response grid: band name, printed range, and bullets."""
    head = next((l for l in lines if l.text.startswith('Quality of')), None)
    if head is None:
        return None, None, set()
    grid = [l for l in lines if (l.page, l.y0) >= (head.page, head.y0 - 1)]
    levels = [l for l in grid if LEVEL.match(l.text) and l.x0 < 130]
    # The range column starts at its "Mark Range" heading: x 392 in 2024, past x 400 in 2025 and 2026.
    mr = next((l for l in grid if l.page == head.page and abs(l.y0 - head.y0) < 4 and l.text.startswith('Mark')), None)
    col = min(400, mr.x0 - 4) if mr else 400
    # 2023 OL Q10(b) prints its top band's range as one mark, "7"
    ranges = [l for l in grid if (RANGE.match(l.text) or DIGITS.match(l.text)) and l.x0 > col
              and (l.page, l.y0) > (head.page, head.y0 + 4)]
    ex = next((l for l in grid if re.match(r'^Ex \d+$', l.text) and l.x0 > col), None)
    if not levels or len(levels) != len(ranges):
        raise SystemExit(f'grid at p{head.page}: {len(levels)} band names, {len(ranges)} ranges')
    bands, used = [], set()
    for i, lev in enumerate(levels):
        lo = lev.y0 - 4
        hi = levels[i + 1].y0 - 4 if i + 1 < len(levels) and levels[i + 1].page == lev.page else 10_000
        desc = [l for l in grid if l.page == lev.page and lo <= l.y0 < hi and 140 < l.x0 < col]
        nxt = levels[i + 1] if i + 1 < len(levels) else None
        if nxt is not None and nxt.page == lev.page + 1:
            # the band runs on at the top of the next page, down to the next band's name (2025 HL Q4's Medium band)
            desc += [l for l in grid if l.page == nxt.page and l.y0 < nxt.y0 - 4 and 140 < l.x0 < col]
        own = [r for r in ranges if r.page == lev.page and lo <= r.y0 < hi
               or nxt is not None and nxt.page == lev.page + 1 and r.page == nxt.page and r.y0 < nxt.y0 - 4]
        # 2023 HL Q5(a): the Medium band's name ends one page and its range heads the next, beside the band's
        # last lines; the High band's range is nearer the name on the page, but it is not this band's
        rng = min(own or ranges, key=lambda r: (r.page != lev.page, abs(r.y0 - lev.y0)))
        a, b = (int(x) for x in (RANGE.match(rng.text).groups() if RANGE.match(rng.text) else (rng.text, rng.text)))
        bands.append({'label': lev.text, 'printed': rng.text, 'marks': list(range(min(a, b), max(a, b) + 1)),
                      'descriptor': bullets(desc)})
        used |= {id(lev), id(rng)} | {id(l) for l in desc}
    header = [l for l in grid if l.page == head.page and head.y0 - 1 <= l.y0 < levels[0].y0 - 4]
    used |= {id(l) for l in header}
    return bands, (ex.text if ex else None), used


def impression(text):
    m = IMPRESSION.match(text)
    out = {'text': text, 'ex': int(m.group(1))}
    if m.group(2):
        out['times'] = int(m.group(2))  # "Mark by impression Ex 10 x 3": three answers, one grid each
    return out


def appendix_marks(doc, appendix):
    """A table in the appendices that prices every ask ("Question / Marks", "1a 2", "2 20": 2024 HL Appendix 4):
    {(question, letter or None): (marks, page, printed row)}."""
    out = {}
    if not appendix:
        return out
    for i in range(appendix - 1, doc.page_count):
        lines = P.page_lines(doc[i], i + 1)
        for l in lines:
            m = re.match(r'^(\d{1,2})([a-e]?)$', l.text)
            if not m:
                continue
            cell = [r for r in lines if r is not l and abs(r.y0 - l.y0) < 3 and r.x0 > l.x1 + 40 and DIGITS.match(r.text)]
            if len(cell) == 1:
                out[(int(m.group(1)), m.group(2) or None)] = (int(cell[0].text), i + 1, f'{l.text} {cell[0].text}')
    return out


BOX_LABEL = re.compile(r'^(?:(?:Title|Name) of [A-Za-z ]+|Author|Director):$')  # 2024 HL Q3(b) "Title of play:": the paper's answer box; 2019 HL Q7(a) "Author:"


def reprint_lead(lines, used, asked):
    """The block's first paragraphs when they reprint the question in words of their own (2024 HL Q3(a) "If you were
    directing a Shakespearean play, would you use ...", Q1(e) "... to placate the Old Athenian?" where the paper
    prints "satisfy"; OL Q6 "Give your article a suitable title."): three in four of each one's words are the
    paper's. The first paragraph that is not ends the reprint."""
    paras = []
    for l in lines:
        if id(l) in used or l.text.strip() == '\u2713':
            continue
        if not paras or l.page != paras[-1][-1].page or l.y0 - paras[-1][-1].y1 > 8:
            paras.append([])
        paras[-1].append(l)
    lead = []
    for para in paras:
        words = re.findall(r'[a-z]+', norm(' '.join(x.text for x in para)))
        if (not words or re.match(r'^(Expect|Reward|Candidates|Allow|Mark|Award|Indicative)\b', para[0].text)
                or sum(w in asked for w in words) / len(words) < 0.75 or lead and len(words) < 6):
            # (a short line after the reprint is the paper's box, "Film/Novel:" in 2025 HL Q4, and stays the scheme's)
            break
        head = next((i for i, x in enumerate(para) if INDICATIVE.match(x.text)), None)
        if head is not None:
            lead += para[:head]  # 2019 HL Q2 sets "Indicative points:" 4pt under its reprint, in the same paragraph
            break
        lead += para
    return lead


def bare_(t):
    return re.sub(r"[ '\"\u2018\u2019\u201c\u201d]", '', norm(t))


def year_letters(lines):
    """The block letters its options A. B. C. on lines of their own (2018): then a lettered line is an option."""
    return any(l.text in ('A.', 'B.', 'C.', 'D.') for l in lines) or sum(bool(re.match(r'^[A-D]\. ', l.text)) for l in lines) >= 3


def read_block(lines, paper_leaf, page_ticks, circles=()):
    """Everything the scheme prints for one ask, by kind."""
    res = {'echo': [], 'tick': None, 'awardEach': None, 'nameRows': [], 'impression': None, 'bands': None,
           'gridHead': None, 'prose': [], 'indicative': [], 'notes': [], 'pages': sorted({l.page for l in lines})}
    used, used_later = set(), set()
    # 1. ticks: the paper's options, found on their own lines in the scheme
    opts = paper_leaf.get('options') or []
    if opts and paper_leaf.get('circled'):
        # 2018 HL Q7: the scheme reprints the sentence and rings the right word: the option inside a ring that
        # stands on one of the block's lines
        hits = [o for pno, r, inside in circles for l in lines
                if l.page == pno and l.y0 - 4 <= (r.y0 + r.y1) / 2 <= l.y1 + 4 for o in opts if norm(o) in norm(inside).split()]  # the ring is wider than its word: "/ their"
        if len(hits) != 1:
            raise SystemExit(f'expected one ringed word for options {opts}, found {hits}')
        res['tick'] = hits[0]
        res['circled'] = True
    elif opts and paper_leaf.get('keyed'):
        # 2017 HL Q4 reprints each sentence and sets the key's mark in the box at its right: a tick for "Correct", a
        # bold "x" for "Incorrect"
        line = lines[0]
        mid = (line.y0 + line.y1) / 2
        words = next((t[2] for t in page_ticks if t[0] == line.page), [])
        hits = (['Correct'] * sum(1 for t in page_ticks if t[0] == line.page and t[1].x0 > 400
                                  and abs((t[1].y0 + t[1].y1) / 2 - mid) < 8)
                + ['Incorrect'] * sum(1 for w in words if w[4] == 'x' and w[0] > 400 and abs((w[1] + w[3]) / 2 - mid) < 8))
        if len(hits) != 1 or not norm(line.text) == norm(paper_leaf['text']):
            raise SystemExit(f'expected one key mark beside {line.text!r}, found {hits}')
        res['tick'] = hits[0]
        res['echo'].append(line.text)
        used.add(id(line))
        used |= {id(l) for l in lines if l.x0 > 400 and l.text in ('\u2713', 'x')}
    elif opts and paper_leaf.get('lettered'):
        # 2017 HL Q5 reprints the options and sets the right one's letter in a box at the right; OL Q1 reprints only
        # the right option
        boxed = [l for l in lines if re.fullmatch(r'[A-D]', l.text) and l.x0 > 400]
        shown = [l for l in lines if re.match(r'^[A-D]\.\s', l.text)]
        letters = {l.text for l in boxed} if boxed else {l.text[0] for l in shown}
        hits = [o for o in opts if o[0] in letters]
        if len(hits) != 1 or any(not any(norm(l.text) == norm(o) for o in opts) for l in shown):
            raise SystemExit(f'expected one lettered answer for options {opts}, found {hits}')
        res['tick'] = hits[0]
        used |= {id(l) for l in boxed + shown}
    elif opts:
        found = []
        for k, l in enumerate(lines):
            # 2018 letters the reprinted options, the letter sometimes on the option's own line ("C. Ludicrous")
            ltext = re.sub(r'^[A-D]\.\s+', '', l.text) if year_letters(lines) else l.text
            for o in opts:
                if norm(ltext) == norm(o) or norm(ltext).startswith(norm(o) + ' ') or norm(o) in ('true', 'false') and norm(o) in norm(ltext).split():
                    found.append((o, l))
                elif len(norm(l.text)) >= 20 and norm(o).startswith(norm(l.text) + ' '):
                    # 2024 HL Q1(d) reprints an option over two lines and ticks it beside the second: the option
                    # is the lines that together print it, and the tick may stand beside any of them
                    text, span = l.text, [l]
                    for nxt in [x for x in lines[k + 1:k + 4] if x.text.strip() != '\u2713'][:2]:
                        if nxt.page != l.page or abs(nxt.x0 - l.x0) > 2 or nxt.y0 - span[-1].y1 > 6:
                            break
                        text, span = text + ' ' + nxt.text, span + [nxt]
                        if norm(text) == norm(o):
                            found += [(o, x) for x in span]
                            break
        hits = []
        for t in page_ticks:
            cands = [(o, l) for o, l in found if l.page == t[0] and abs((l.y0 + l.y1) / 2 - (t[1].y0 + t[1].y1) / 2) < 8]
            if not cands:
                continue
            if set(o for o, _ in cands) >= {'True', 'False'}:
                # one line prints "True [box] False [box]": the word nearest the tick on its left
                words = [w for w in t[2] if abs((w[1] + w[3]) / 2 - (t[1].y0 + t[1].y1) / 2) < 8 and w[2] <= t[1].x0 + 1
                         and w[4] in ('True', 'False')]
                o = max(words, key=lambda w: w[2])[4]
                hits.append(o)
            else:
                hits.append(cands[0][0])
        if len(hits) != 1:
            raise SystemExit(f'expected one tick for options {opts}, found {hits}')
        res['tick'] = hits[0]
        used |= {id(l) for _, l in found}
    if not opts and 'true or false' in ' '.join(paper_leaf.get('stem') or [paper_leaf['text']]).lower():
        # 2017 OL Q10: the scheme sets the answer "T" beside each statement, prices them "(2 × 1 marks)", and marks
        # each explanation on its table
        tf, tf_used = [], set()
        for l in lines:
            ans = [x for x in lines if x.page == l.page and re.fullmatch(r'[TF]', x.text) and x.x0 > 250
                   and abs((x.y0 + x.y1) / 2 - (l.y0 + l.y1) / 2) < 6]
            if l.x0 < 100 and len(ans) == 1 and norm(l.text) in norm(paper_leaf['text']):
                tf.append({'statement': l.text, 'answer': ans[0].text})
                tf_used |= {id(l), id(ans[0])}
        price = next((l for l in lines if TIMES_MARK.fullmatch(l.text.strip())), None)
        explain = next((l for l in lines if l.text == 'Explain your choice.'), None)
        if tf and price is not None and explain is not None and int(TIMES_MARK.fullmatch(price.text.strip()).group(1)) == len(tf):
            res['trueFalse'] = {'rows': tf, 'each': int(TIMES_MARK.fullmatch(price.text.strip()).group(2)),
                                'priceLine': price.text, 'explain': explain.text}
            used_later = tf_used | {id(price), id(explain)}  # after the grid's place is found: they stand above it
    # 2. tables and grids
    cue = next((l for l in lines if TABLE_CUE.match(l.text)), None)
    if cue is not None:
        bands, u = small_table(lines, cue)
        if bands:
            res['bands'] = bands
            used |= u
    if res['bands'] is None:
        bands, gh, u = quality_grid(lines)
        if bands:
            res['bands'], res['gridHead'] = bands, gh
            used |= u
    if res['bands'] is None:
        bands, u = uncued_table(lines)
        if bands:
            res['bands'] = bands
            used |= u
    # 3. line by line
    mode = 'prose'
    prose, ind = [], []
    last_echo = None
    res['prose_started'] = False
    grid_at = min(((l.page, l.y0) for l in lines if id(l) in used and res['bands'] and not res['tick']), default=None)
    used |= used_later
    asked_words = set(re.findall(r'[a-z]+', norm(paper_leaf['text'] + ' ' + ' '.join(paper_leaf.get('stem') or []))))
    lead = {id(x) for x in reprint_lead(lines, used, asked_words)}
    capped = next((l for l in lines if CAPPED.match(l.text)), None)
    if capped is not None:
        # 2022 HL Q7 matches six camera shots to six numbers and pays 2 marks a match up to 10: the scheme's table
        # of answers, a name and its number to a row, under a header row
        rows = {}
        for l in lines:
            if (l.page, l.y0) > (capped.page, capped.y0):
                rows.setdefault((l.page, round(l.y0)), []).append(l)
        table = [sorted(v, key=lambda x: x.x0) for _, v in sorted(rows.items())]
        table = [r for r in table if len(r) == 2]
        if len(table) > 1 and all(DIGITS.match(r[1].text) for r in table[1:]):
            res['capped'] = {'each': int(CAPPED.match(capped.text).group(1)), 'max': int(CAPPED.match(capped.text).group(2)),
                             'line': capped.text, 'head': [x.text for x in table[0]],
                             'rows': [[x.text for x in r] for r in table[1:]]}
            used |= {id(x) for r in table for x in r} | {id(capped)}
    for l in lines:
        if id(l) in used:
            continue
        cm = CORRECTION.match(l.text)
        if cm and bare_(cm.group(1)) == bare_(paper_leaf['text']):
            # 2022 HL Q3 reprints each sentence with its correction in brackets after it ("(accept)")
            res['echo'].append(cm.group(1))
            res['correction'] = {'verbatim': cm.group(2), 'line': l.text}
            last_echo = l
            continue
        tm = TIMES_MARK.search(l.text)
        if tm and not TIMES_MARK.fullmatch(l.text.strip()) and res['awardEach'] is None:
            # 2023 OL Q5's stem ends "Tick one box only in each case. (5 x 1 mark)": the price of each part
            res['awardEach'], res['awardEachRow'] = int(tm.group(2)), l.text
            res['echo'].append(l.text[:tm.start()].strip())
            last_echo = l
            continue
        if (P.MARKS.fullmatch(l.text.strip()) and l.x0 > 400 and last_echo is not None and l.page == last_echo.page
                and abs(l.y0 - last_echo.y0) < 3 and len(lines) == len(res['echo']) + 1):
            # 2017 OL Q3(a) "Name the film or play that you studied" with "(1 mark)" at its right and nothing
            # under it: the scheme prices the name the ask asks for
            res['nameRows'].append({'verbatim': ' '.join(res['echo']), 'marks': int(P.MARKS.match(l.text.strip()).group(1)),
                                    'note': '', 'line': ' '.join(res['echo'])})
            continue
        if id(l) in lead and not NAME_ROW.match(l.text):  # 2018 OL Q4(a) "Title of poem: 1 mark" opens like the ask
            res['echo'].append(l.text)
            last_echo = l
            continue
        if grid_at and (l.page, l.y0) > grid_at and mode == 'indicative':
            mode = 'after-grid'  # the indicative list ends where the band grid or table begins
        if l.text.strip() == '\u2713':
            continue  # a tick whose option sits on the line beside it (already read)
        bare = lambda t: re.sub(r"[ '\"]", '', norm(t))  # noqa: E731  quotes may differ: reported by echoMatches
        asked = bare(paper_leaf['text'] + ' ' + ' '.join(paper_leaf.get('stem') or []))
        follows_echo = last_echo is not None and l.page == last_echo.page and 0 <= l.y0 - last_echo.y1 < 8
        line_words = re.findall(r'[a-z]+', norm(l.text))
        beside_echo = last_echo is not None and l.page == last_echo.page and abs(l.y0 - last_echo.y0) < 3
        if mode == 'prose' and not res['prose_started'] and (
                beside_echo and re.fullmatch(r'\(\d+\)', l.text.strip()) or follows_echo and line_words
                and l.text.rstrip().endswith(')') and sum(w in asked_words for w in line_words) / len(line_words) >= 0.75):
            # 2019 HL Q7(a)'s reprint ends "(A citation is a statement" / "about the merits of a winner's work.) (5)"
            # where the paper prints "about the qualities and merits": the reprint's last line, closed by its bracket,
            # and the "(5)" set beside it
            res['echo'].append(l.text)
            last_echo = l
            continue
        if (mode == 'prose' and not res['prose_started'] and last_echo is None and len(bare(l.text)) > 20
                and bare(l.text) in paper_leaf.get('paperBare', '')):
            # 2019 HL Q5's block opens with the section's own lead-in, "Study the following text and answer question
            # five. The text is an infographic ...", printed on the paper above the infographic, not in Q5
            res['echo'].append(l.text)
            last_echo = l
            continue
        if bare(l.text) in asked and mode == 'prose' and (len(bare(l.text)) > (40 if res['prose_started'] else 3)
                                                          or follows_echo):
            # once the scheme's own prose has begun, a short line that ends on the question's words ("letter.", 2025
            # OL Q7) is the end of the scheme's sentence, not a reprint; a whole reprinted line still is (OL Q12)
            res['echo'].append(l.text)  # the scheme's reprint of the ask, bold or not
            last_echo = l
            continue
        m = POINT.match(l.text)
        if m and mode != 'indicative':
            # 2018 OL Q12 lists each insertion with its mark and what it is: a row of the mark, its two printed cells
            res['nameRows'].append({'verbatim': f'{m.group(1)} \u2014 {m.group(3)}', 'marks': int(m.group(2)), 'note': '',
                                    'line': l.text, 'cells': [m.group(1), m.group(3)]})
            continue
        if (re.fullmatch(r'\d+ marks?|\(\d+ marks?\)', l.text.strip()) and l.x0 > 400 and res['impression']
                and int(re.search(r'\d+', l.text).group()) == res['impression']['ex']):
            continue  # 2018 HL prints the price at the right of its "Mark by impression Ex 15" row: the same mark again
        if P.MARKS.fullmatch(l.text.strip()) and l.x0 > 400 and mode == 'prose':
            res['marksLine'] = l  # 2018 OL Q4(c) prints "(3 marks)" beside its guidance and no "Mark by": its mark
            continue
        m = NAME_ROW.match(l.text)
        if m:
            # before the bold rules: 2025 OL prints "(a) Name of poem x 1 mark" on its label's line, read as bold
            res['nameRows'].append({'verbatim': m.group(1).strip(), 'marks': int(m.group(2)), 'note': m.group(3).strip(),
                                    'line': l.text})
            continue
        if EX_ONLY.match(l.text) and mode != 'indicative':
            res['impression'] = {'text': l.text, 'ex': int(EX_ONLY.match(l.text).group(1))}
            mode = 'after-mark'
            continue
        if IMPRESSION.match(l.text) and l.bold and mode != 'indicative':
            # 2025 OL Q9 sets its whole impression line in bold
            res['impression'] = impression(l.text)
            mode = 'after-mark'
            continue
        if l.bold and mode == 'indicative':
            ind.append(l)  # a sub-heading inside the indicative list ("The Good", "Poster A")
            continue
        if l.bold:
            if mode == 'prose' and not res['prose_started']:
                res['echo'].append(l.text)  # a reprint that differs from the paper: reported below
            else:
                res['notes'].append(l.text)  # a bold examiner note
            continue
        if BOX_LABEL.match(l.text) and (l.x0 > 84 or not res.get('prose_started')):
            # (2019 HL Q7(a) reprints "Title of novel:" and "Author:" at the margin, inside the question's reprint)
            # the paper's box, reprinted without a mark at x 87 (2024); 2025 HL Q3 sets its "Name of poet:" at x 80
            # inside its guidance, and that card is released as it reads
            res.setdefault('boxes', []).append(l.text)
            continue
        m = TITLE_AWARD.match(l.text)
        if m:
            res['nameRows'].append({'verbatim': l.text, 'marks': int(m.group(1)), 'note': '', 'line': l.text})
            continue
        m = AWARD_SUM.match(l.text)
        if m:
            each = [int(m.group(3))] + [int(x) for x in re.findall(r'\d+', m.group(4))]
            if len(set(each)) == 1 and len(each) == ord(m.group(2)) - ord(m.group(1)) + 1:
                res['awardEach'], res['awardEachRow'], res['awardRange'] = each[0], l.text, (m.group(1), m.group(2))
                mode = 'prose'
                continue
        m = AWARD_EACH.search(l.text)
        if m:
            res['awardEach'] = int(m.group(1) or m.group(2))
            mode = 'prose'
            continue
        if IMPRESSION.match(l.text) or TABLE_CUE.match(l.text):
            if IMPRESSION.match(l.text):
                res['impression'] = impression(l.text)
            mode = 'after-mark'
            continue
        if INDICATIVE.match(l.text):
            mode = 'indicative'
            res['indicativeHead'] = l.text
            continue
        if (mode == 'indicative' and ind and l.x0 < 85 and not l.text.startswith('•') and ind[-1].text.startswith('•')
                and l.page == ind[-1].page and l.y0 - ind[-1].y1 > 15 and len(l.text) > 60):
            # 2024 OL Q5(b) prints its indicative list first, then a paragraph of its own prose; a short line there
            # heads the list's next group (2025 HL "Symbolism", "Explanation for question chosen:")
            mode = 'prose'
        if mode == 'indicative':
            ind.append(l)
        elif l.text.startswith('•') and mode != 'indicative' and (
                bare(l.text.lstrip('• ')) in asked
                or not res['prose_started'] and last_echo is not None and last_echo.text.startswith('•')):
            # (a bullet after a reprinted bullet is the reprint's next bullet, worded apart from the paper's: 2025
            # HL Q9 "aim to get reposts" where the paper prints "get reposts")
            # bullets outside an indicative list that the paper prints: its own task bullets reprinted. Others are
            # the scheme's answers (2025 OL Q8(a) "• 'A sound of thunder'") and stand as its prose.
            res['echo'].append(l.text)
        else:
            prose.append(l)
            res['prose_started'] = True
    res.pop('prose_started')
    # 2018 HL Q2 sets the paper's option letters apart from their words ("A." beside "Deceived ✓"): no reprinted words
    res['echo'] = [t for t in res['echo'] if not re.fullmatch(r'[A-D]\.', t)]
    priced_echo = [i for i, t in enumerate(res['echo']) if re.search(r'\?\s+\d+ marks?$', t)]
    if res['tick'] and res['awardEach'] is None and len(priced_echo) == 1:
        # 2018 OL Q5 prints each part's price at the end of its reprinted ask: "(a) What age ... now? 5 marks"
        i = priced_echo[0]
        em = re.search(r'\s+(\d+) marks?$', res['echo'][i])
        res['awardEach'], res['awardEachRow'] = int(em.group(1)), res['echo'][i]
        res['echo'][i] = res['echo'][i][:em.start()]
    ml = res.pop('marksLine', None)
    top = (max(m for b in res['bands'] for m in b['marks']) if res['bands'] else
           (res['impression'] or {}).get('ex'))
    if ml is not None:
        if top is not None and int(P.MARKS.match(ml.text.strip()).group(1)) == top:
            pass  # 2018 OL Q4(d): "(5 marks)" under the guidance, the top of the table below: the card shows it
        elif res['tick'] or res['bands'] or res['impression'] or res['nameRows'] or res['awardEach'] or res.get('capped'):
            prose.append(ml)  # read as before: a part priced some other way keeps the line where it stood
        else:
            res['impression'] = {'text': ml.text, 'ex': int(P.MARKS.match(ml.text.strip()).group(1))}
    res['prose'] = paragraphs(prose)
    tail = re.search(r'\s*\((\d+) marks?\)$', res['prose'][-1]) if res['prose'] and top is not None else None
    if tail and int(tail.group(1)) == top:
        res['prose'][-1] = res['prose'][-1][:tail.start()]  # 2018 OL Q8(c) ends its guidance "... chosen text. (4 marks)"
        if not res['prose'][-1]:
            res['prose'].pop()  # 2018 OL Q13(c) sets "(5 marks)" apart under its guidance: nothing of the paragraph is left
    res['indicative'] = bullets(ind)
    if not (res['tick'] or res['bands'] or res['impression'] or res['nameRows'] or res['awardEach'] or res.get('capped')
            or res.get('correction')):
        awards(res)
    return res


def answer_table(doc, lines):
    """The rows of a two-column answer table the block prints, as (left cell, right cell) pairs, top to bottom: the
    page's horizontal rules (under 2.5pt high, over 40 wide) between the block's first and last line split the rows,
    and an inner vertical rule splits the columns. None when the block prints no such table on one page."""
    if not lines or len({l.page for l in lines}) != 1:
        return None
    page = doc[lines[0].page - 1]
    top, foot = min(l.y0 for l in lines), max(l.y1 for l in lines) + 30
    draw = [d['rect'] for d in page.get_drawings()]
    ys = sorted({round(r.y0) for r in draw if r.height < 2.5 and r.width > 40 and top <= r.y0 <= foot})
    if len(ys) < 3:
        return None
    xs = sorted({round(r.x0) for r in draw if r.width < 2.5 and r.height > 8 and ys[0] - 2 <= r.y0 <= ys[-1]})
    if len(xs) < 3:
        return None
    split = xs[1:-1]
    if len(split) != 1:
        return None  # a table of more than two columns is not this
    rows = []
    for y0, y1 in zip(ys, ys[1:]):
        cell = [l for l in lines if y0 < (l.y0 + l.y1) / 2 < y1]
        left = ' '.join(l.text for l in cell if l.x1 <= split[0])
        right = ' '.join(l.text for l in cell if l.x0 >= split[0])
        if not left or not right:
            return None
        rows.append((left, right, [l.text for l in cell]))
    return rows


def awards(res):
    """2023 OL prices a short answer in prose: "Award 1 mark for Todd Douglas Miller." Each sentence is a row of
    its marks. "(1 + 1)" over "Neil Armstrong and Buzz Aldrin" is a row for each name; over "any two nouns
    identified in the poem" it is one row that takes 0, 1 or 2. Two sentences at different marks for one answer
    ("Award 1 mark for standard response.  Award 2 marks for candidate who attempts something more eye-catching.",
    Q13(a)) are a ladder: the answer earns one of them."""
    found, keep = [], []
    for para in res['prose']:
        sents = re.split(r'(?<=\.)\s+(?=Award )', para)
        hits = [AWARD_FOR.match(x) for x in sents]
        if all(hits):
            found += [(m, x) for m, x in zip(hits, sents)]
        else:
            keep.append(para)
    if not found:
        return
    if len({int(m.group(1)) for m, _ in found}) > 1:
        res['bands'] = [{'label': x, 'printed': m.group(1), 'marks': [int(m.group(1))], 'ladder': True}
                        for m, x in sorted(found, key=lambda f: -int(f[0].group(1)))]  # the higher mark first, as the grids print
        res['prose'] = keep
        return
    for m, x in found:
        marks, split, what = int(m.group(1)), m.group(2), m.group(3)
        what = re.sub(r'^identification of the following:\s*', '', what)  # 2022 OL Q12(a): the line it names
        each = [int(n) for n in re.findall(r'\d+', split or '')]
        names = what.split(' and ')
        if split and len(names) == len(each) and sum(each) == marks:
            res['nameRows'] += [{'verbatim': n, 'marks': k, 'note': '', 'line': x} for n, k in zip(names, each)]
        else:
            res['nameRows'].append({'verbatim': what, 'marks': marks, 'note': f'({split})' if split else '', 'line': x})
    res['prose'] = keep


def read(year, level, census=None):
    census = census or P.summary(year, level)
    doc, pages, appendix, heads, qlevel, out = blocks(year, level)
    words = {pg['no']: doc[pg['no'] - 1].get_text('words') for pg in pages}
    ticks = [(pg['no'], t, words[pg['no']]) for pg in pages for t in pg['ticks']]
    circles = [(pg['no'], r, inside) for pg in pages for r, inside in pg['circles']]
    paper = P.open_pdf(P.paper_path(year, level))
    paper_bare = re.sub(r"[ '\"]", '', norm(' '.join(pg.get_text() for pg in paper)))
    asks = []
    for leaf in census['leaves']:
        key = (leaf['q'], leaf['label'])
        qs = next(q for q in census['questions'] if q['n'] == leaf['q'])
        leaf = dict(leaf, stem=[qs['stem']] if qs.get('stem') else [], paperBare=paper_bare)
        own = out.get(key) if leaf['label'] else qlevel.get(leaf['q'])
        unlabelled = own is None and leaf['label'] == 'a' and (leaf['q'], 'b') in out
        if unlabelled:
            # 2025 OL Q12 prints part (a)'s rows ("Title of novel x 1 mark", "Author x 1 mark") under the question
            # head with no "(a)": what stands before "(b)" is (a)'s.
            own = qlevel.get(leaf['q'])
        if own is None:
            raise SystemExit(f'scheme prints no block for Q{leaf["q"]}({leaf["label"]})')
        res = read_block(own, leaf, ticks, circles)
        if leaf['label'] and not unlabelled:
            # what the question level prints applies to every part that lacks its own
            ql = read_block(qlevel.get(leaf['q'], []), dict(leaf, options=[]), [])
            for k in ('awardEach', 'impression', 'bands', 'gridHead'):
                if k == 'awardEach' and ql.get('awardRange') and not (
                        ql['awardRange'][0] <= leaf['label'] <= ql['awardRange'][1]):
                    continue  # "(a) – (c) Award 2 + 2 + 2 marks" prices (a) to (c) only
                if k == 'awardEach' and ql.get('awardEachRow') and res[k] is None:
                    res['awardEachRow'] = ql['awardEachRow']
                if res[k] in (None, []) and ql[k] not in (None, []):
                    res[k] = ql[k]
                    res.setdefault('inherited', []).append(k)
            res['questionProse'] = ql['prose']
            if ql['nameRows'] and leaf['label'] == min(l['label'] for l in census['leaves'] if l['q'] == leaf['q']):
                # 2022 OL Q13 prints "Name of poem: 1 mark" and "Name of poet: 1 mark" under the question, above (a):
                # the poem the parts are about is named with the first
                res['nameRows'] = ql['nameRows'] + res['nameRows']
                res['pages'] = sorted(set(res['pages']) | {heads[leaf['q']]['page']})
            res['pages'] = sorted(set(res['pages']) | ({heads[leaf['q']]['page']} if res.get('inherited') else set()))
        res['q'], res['label'] = leaf['q'], leaf['label']
        res['schemeQuestionMarks'] = heads[leaf['q']]['marks']
        res['paperQuestionMarks'] = qs['marks']
        res['echoMatches'] = bool(res['echo']) and norm(' '.join(res['echo'])).replace(' ', '') in norm(
            ' '.join(leaf['stem']) + ' ' + leaf['text']).replace(' ', '')
        asks.append(res)
    for res in asks:
        h = heads[res['q']]
        if res.get('correction') and h.get('each'):
            # "(5 x 1 marks)" on the head prices each corrected sentence
            c = res['correction']
            res['nameRows'] = [{'verbatim': c['verbatim'], 'marks': h['each'], 'note': '', 'line': c['line']}]
            res['awardEachRow'] = h['eachLine']
            res['pages'] = sorted(set(res['pages']) | {h['page']})
        if res['tick'] and res['awardEach'] is None and h.get('each'):
            res['awardEach'], res['awardEachRow'] = h['each'], h['eachLine']
            res['pages'] = sorted(set(res['pages']) | {h['page']})
        if res['tick'] and res['awardEach'] is None and res['label'] is None and h['marks'] == res['paperQuestionMarks']:
            # 2019 OL Q6 is one tick with no lettered parts, under "Question 6 (5 marks)": the tick earns the question
            res['awardEach'], res['awardEachRow'] = h['marks'], h['marksLine']
        if kind(res) == 'UNREAD' and h.get('each'):
            rows = answer_table(doc, qlevel.get(res['q']) if res['label'] is None else out[(res['q'], res['label'])])
            if rows and len(rows) - 1 == h['marks'] // h['each']:
                # 2019 HL Q3, OL Q14: "(5 × 1 marks)" over a two-column table, its first row the example the paper
                # prints completed: each other row is a mark line, "left — right", lifted from that row's cells
                res['nameRows'] = [{'verbatim': f'{a} — {b}', 'marks': h['each'], 'note': '', 'line': a, 'cells': cells}
                                   for a, b, cells in rows[1:]]
                res['awardEachRow'] = h['eachLine']
                res['pages'] = sorted(set(res['pages']) | {h['page']})
    for res in asks:
        h = heads[res['q']]
        if (kind(res) == 'UNREAD' and h.get('each') and res['label'] is None and res['prose']
                and h['marks'] == res['paperQuestionMarks'] and h['marks'] % h['each'] == 0):
            # 2017 HL Q7 "(5 × 1 marks)": five adjectives of the student's own, a mark each, and guidance on what
            # counts: a plain 0 to 5, the price line as its mark line
            res['impression'] = {'text': h['eachLine'], 'ex': h['marks']}
            res['pages'] = sorted(set(res['pages']) | {h['page']})
        for k, para in enumerate(res['prose']):
            nm = NO_MARKS.match(para)
            if nm:
                for other in asks:
                    if other['q'] == res['q'] and other['label'] in nm.groups() and kind(other) == 'UNREAD':
                        other['free'] = para
                res['prose'].pop(k)
                break
        pp = PRICED_IN_PROSE.search(' '.join(res['prose']))
        if pp and res['bands'] and not res['nameRows']:
            res['nameRows'] = [{'verbatim': pp.group(1), 'marks': int(pp.group(3)), 'note': '', 'line': pp.group(0),
                                'inProse': True}]
    priced = appendix_marks(doc, appendix)
    for res in asks:
        if res['tick'] and res['awardEach'] is None and (res['q'], res['label']) in priced:
            # 2024 HL prints no mark beside its ticks; its Appendix 4 prices each ask ("1a 2")
            res['awardEach'], page, res['awardEachRow'] = priced[(res['q'], res['label'])]
            res['pages'] = sorted(set(res['pages']) | {page})
    for res in asks:
        if kind(res) != 'UNREAD' or not res['label']:
            continue
        # 2024 OL Q9 prints its guidance once, under (b): "In each case, ..." and "Mark 2 × 5 in line with table
        # below.": the parts share it, each marked on its own table
        sib = [r for r in asks if r['q'] == res['q'] and r is not res and r['bands'] and r['prose']
               and r['prose'][0].startswith('In each case')]
        if len(sib) == 1:
            for k in ('bands', 'gridHead', 'prose', 'indicative', 'notes'):
                res[k] = sib[0][k]
            res['pages'] = sorted(set(res['pages']) | set(sib[0]['pages']))
            res['sharedFrom'] = sib[0]['label']
    return {'year': year, 'level': level, 'appendixPage': appendix, 'asks': asks}


def kind(a):
    if a.get('free'):
        return 'free'
    if a['tick']:
        return 'tick'
    if a.get('capped'):
        return 'capped'
    if a['nameRows'] and not a['bands']:
        return 'named'
    if a['bands'] or a['impression']:
        return 'band'  # 2025 HL Q2 and OL Q6(b) mark by impression with no grid: a plain 0 to Ex mark
    return 'UNREAD'


def main():
    year, level = int(sys.argv[1]), sys.argv[2]
    s = read(year, level)
    if '--json' in sys.argv:
        print(json.dumps(s, ensure_ascii=False, indent=1))
        return
    print(f"{year} {level}: {len(s['asks'])} asks; appendix from page {s['appendixPage']} (not read)")
    for a in s['asks']:
        k = kind(a)
        lab = f"Q{a['q']}" + (f"({a['label']})" if a['label'] else '')
        detail = (f"tick={a['tick']!r} each={a['awardEach']}" if k == 'tick' else
                  f"rows={[(r['verbatim'], r['marks']) for r in a['nameRows']]}" if k == 'named' else
                  f"ex={a['impression'] and a['impression']['ex']} bands={[(b['label'], b['printed']) for b in a['bands'] or []]}"
                  + (f" rows={[(r['verbatim'], r['marks']) for r in a['nameRows']]}" if a['nameRows'] else '')
                  if k == 'band' else f"capped {a['capped']['each']} to {a['capped']['max']}: {a['capped']['head']} {a['capped']['rows']}"
                  if k == 'capped' else 'NOTHING READ')
        print(f"  {lab:8} {k:6} p{a['pages']} echo={'ok' if a['echoMatches'] else 'DIFF'} prose={len(a['prose'])} "
              f"ind={len(a['indicative'])} notes={len(a['notes'])} {detail}")


if __name__ == '__main__':
    main()
