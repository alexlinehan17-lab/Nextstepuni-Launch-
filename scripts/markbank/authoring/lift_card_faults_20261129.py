"""Lift the corrected text for the card faults found by the audit decisions page (29 Nov 2026).

    python3 scripts/markbank/authoring/lift_card_faults_20261129.py            # print what it lifts
    python3 scripts/markbank/authoring/lift_card_faults_20261129.py --write    # and apply it

Three named cards held words the SEC never printed:
  - maths-2012-ol-p2-q4-a: a reworded stem (shared by Q4(a)-(d) of both printed editions of the
    paper) and no High partial credit line (Q4(c) and (d) also lacked printed credit lines);
  - cons-2017-hl-q9-c: a "Note" written as a summary of the scheme's two test procedures;
  - agsci-2021-hl-q14c(i)-(iv): the Beef HealthCheck report and score key shortened and reworded.

Every string written here is cut out of the SEC paper or scheme PDF in paper-trail-corpus/ (the
archive copies the pipeline reads). Nothing is typed. The only characters this script supplies are
structure: the separators that set a printed table on one line (" — ", " | ", " · "), the bullets
and line breaks of a printed list, and glyph repair (a subscript or superscript digit the text layer
sets as a small plain digit). Each lift asserts what it expects to find, so a wrong page or block
stops the script instead of writing a wrong correction.

--write applies the lift where each subject's cards are corrected:
  - scripts/markbank/card-corrections.json for Mathematics and Agricultural Science (it survives
    regeneration of the authored files);
  - Construction Studies 2017 Higher is a source-reviewed sitting whose engine refuses build-time
    overrides: its reviewed record and the authored file are corrected together instead;
  - Mathematics also keeps its authored file and its independent review record equal to the
    correction, as the existing Mathematics corrections do (build-deck refuses a card whose prompt
    disagrees with its review), and the question crop's description and alt text, which quote the
    prompt as printed.
Card ids, conceptIds and marks never change.
"""
import hashlib
import json
import os
import re
import sys

import fitz

AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
CORPUS = os.path.join(ROOT, 'paper-trail-corpus')

SUB = {d: chr(0x2080 + i) for i, d in enumerate('0123456789')}
SUP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹'}


def ws(s):
    return re.sub(r'\s+', ' ', s.replace('\xa0', ' ')).strip()


def tidy(s):
    """One space between words; none before a full stop or comma (the gap a raised or lowered
    digit leaves in the text layer, "c₁ ." / "N/mm² .", is typesetting, not a printed space)."""
    return re.sub(r' ([.,])', r'\1', ws(s))


def page(archive, year, fileid, number):
    return fitz.open(os.path.join(CORPUS, archive, str(year), f'{fileid}.pdf'))[number - 1]


def chars(pg, clip):
    """Every character inside `clip`, with its size and box, from the raw text layer."""
    out = []
    for block in pg.get_text('rawdict', clip=clip)['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                for ch in span['chars']:
                    # A character belongs to the clip when its middle does: a clip touching the line
                    # above or below must not pull that line's characters in.
                    middle = (ch['bbox'][1] + ch['bbox'][3]) / 2
                    if clip.y0 <= middle <= clip.y1 and clip.x0 <= ch['bbox'][0] <= clip.x1:
                        out.append({'c': ch['c'], 'size': span['size'], 'bbox': ch['bbox']})
    return out


def line_text(pg, clip, body=10):
    """The text inside `clip` read left to right, as ONE printed line.

    Characters are ordered by position, not by the text layer's order (an equation editor writes
    "P(−3, 4)" as six runs in no particular order). A digit set smaller than `body` points is a
    subscript when it sits below the body text's baseline and a superscript when it sits above.
    A space goes wherever the print leaves a gap: the text layer's own space characters overlap a
    lowered digit ("c", " ", "₂" at x 246, 251, 252), so they are dropped and every gap of more
    than 0.15 em between two printed characters is read as one space."""
    cs = [c for c in chars(pg, clip) if c['c'].strip()]
    assert cs, clip
    base = max(c['bbox'][3] for c in cs if c['size'] >= body)
    cs.sort(key=lambda c: c['bbox'][0])
    out, prev = '', None
    for c in cs:
        ch = c['c']
        if c['size'] < body and ch in SUB:
            ch = SUB[ch] if c['bbox'][3] > base + 0.5 else SUP[ch]
        if prev is not None and c['bbox'][0] - prev['bbox'][2] > 0.15 * max(prev['size'], c['size']):
            out += ' '
        out += ch
        prev = c
    return tidy(out)


def lines(pg, clip=None):
    """The text layer's lines inside `clip`: (x0, y0, x1, y1, text)."""
    out = []
    for block in pg.get_text('dict', clip=clip)['blocks']:
        for line in block.get('lines', []):
            text = ws(''.join(span['text'] for span in line['spans']))
            if text:
                out.append((*line['bbox'], text))
    return out


lifted = {}

# --- Mathematics 2012 Ordinary Level Paper 2, Question 4 -------------------------------------
# 2012 printed two Ordinary Level Paper 2 editions with the same Question 4: LC003GLP200EV (scheme
# LC003GLP000EV) and LC003GLP230EV (scheme LC003GLP030EV); the deck carries a card set for each
# (maths-2012-ol-p2-q4-* and maths-2012-ol-p2-project-q4-*), and the (a) and (b) cards of both share
# one question crop. The stem of all eight said "Two circles c₁ and c₂ have equal radius. c₁ has
# centre (0, 0) and cuts the x-axis at (5, 0). Use the original diagram."; both papers say "The
# diagram shows two circles c₁ and c₂ of equal radius. c₁ has centre (0, 0) and it cuts the x-axis
# at (5, 0)." Q4(d)'s stem also restated (c)'s lead-in in other words; (c)'s own printed sentences
# (page 7) replace it. Page 61 of each scheme gives every part a Scale with Low and High partial
# credit bullets; the cards for (a), (c) and (d) lacked some of them.
EDITIONS = (('LC003GLP200EV', 'LC003GLP000EV', '[59]', 'maths-2012-ol-p2-q4-'),
            ('LC003GLP230EV', 'LC003GLP030EV', '[61]', 'maths-2012-ol-p2-project-q4-'))
MATHS_STEM = {}
MATHS_ROWS = {}
for paper_id, scheme_id, folio, prefix in EDITIONS:
    p6 = page('exampapers', 2012, paper_id, 6)
    head = p6.search_for('Question 4')
    assert len(head) == 1, (paper_id, head)
    first = p6.search_for('The diagram shows two circles')
    second = p6.search_for('has centre (0, 0) and it cuts the')
    part_a = p6.search_for('Find the equation of')
    assert len(first) == 1 and len(second) == 1 and len(part_a) == 1, (paper_id, first, second, part_a)
    assert head[0].y1 < first[0].y0 < second[0].y0 < part_a[0].y0, paper_id
    s1 = line_text(p6, fitz.Rect(50, first[0].y0 - 2, 345, second[0].y0 - 1))
    s2 = line_text(p6, fitz.Rect(50, second[0].y0 - 2, 345, part_a[0].y0 - 2))
    assert s1 == 'The diagram shows two circles c₁ and c₂ of equal radius.', (paper_id, s1)
    assert s2 == 'c₁ has centre (0, 0) and it cuts the x-axis at (5, 0).', (paper_id, s2)

    p7 = page('exampapers', 2012, paper_id, 7)
    # search_for may return one phrase as several boxes on one line; take the line they share.
    touch = p7.search_for('The two circles touch at')
    joining = p7.search_for('is on the line joining the two centres')
    assert touch and max(r.y0 for r in touch) - min(r.y0 for r in touch) < 6, (paper_id, touch)
    assert len(joining) == 1, (paper_id, joining)
    touch = [fitz.Rect(min(r.x0 for r in touch), min(r.y0 for r in touch), max(r.x1 for r in touch), max(r.y1 for r in touch))]
    c1 = line_text(p7, fitz.Rect(80, touch[0].y0 - 2, 345, joining[0].y0 - 2))
    c2 = line_text(p7, fitz.Rect(80, joining[0].y0 - 2, 345, joining[0].y1 + 1))
    assert c1 == 'The two circles touch at P(−3, 4).', (paper_id, c1)
    assert c2 == 'P is on the line joining the two centres.', (paper_id, c2)
    for part in 'abc':
        MATHS_STEM[prefix + part] = f'{s1} {s2}'
    MATHS_STEM[prefix + 'd'] = f'{s1} {s2} {c1} {c2}'

    # Scheme page 61: one bullet ("\uf0a7") per line under "Low partial credit:" / "High partial
    # credit:", parts headed "(a)" to "(d)". The "2" of r² is a raised 8-point digit.
    s61 = page('markingschemes', 2012, scheme_id, 61)
    text = ws(s61.get_text())
    assert text.startswith(f'{folio} Question 4 (a) Scale 10C (0, 4, 7, 10)'), (scheme_id, text[:60])
    part, band, bands = None, None, {}
    for x0, y0, x1, y1, t in sorted(lines(s61), key=lambda l: (round(l[1]), l[0])):
        m = re.match(r'\(([abcd])\)', t)
        if m and x0 < 80:
            part, band = m.group(1), None
            bands[part] = {'Low': [], 'High': []}
            continue
        if t in ('Low partial credit:', 'High partial credit:'):
            band = t.split()[0]
            continue
        if t.startswith('\uf0a7') and part and band:
            bullet = line_text(s61, fitz.Rect(x0 + 8, y0 - 1.5, 560, y1 + 1))
            bands[part][band].append(bullet)
    assert sorted(bands) == ['a', 'b', 'c', 'd'], (scheme_id, bands)
    assert bands['a']['High'] == ['An almost correct response e.g. mishandles r².'], bands['a']
    assert bands['d']['High'][0].endswith('but fails to finish.'), bands['d']
    for part, levels in bands.items():
        assert levels['Low'] and levels['High'], (scheme_id, part, levels)
        MATHS_ROWS[prefix + part] = ([f'Low Partial Credit — {b}' for b in levels['Low']]
                                     + [f'High Partial Credit — {b}' for b in levels['High']])
lifted['maths-stems'] = MATHS_STEM
lifted['maths-rows'] = MATHS_ROWS

# --- Construction Studies 2017 Higher Level, Q9(c) ---------------------------------------------
# Scheme LC029ALP000EV, PDF pages 20-21 (printed 18-19): under (c) the scheme prints the Slump Test
# procedure and the Cube Test as bullet lists. The card's Note summarised both in its own words.
s20 = page('markingschemes', 2017, 'LC029ALP000EV', 20)
s21 = page('markingschemes', 2017, 'LC029ALP000EV', 21)
start = s20.search_for('Slump Test')
assert len(start) == 1, start
stop = s21.search_for('Ceist 10')
assert len(stop) == 1, stop


def scheme_list(pg, y0, y1):
    """Headings and bullets between y0 and y1, wrapped lines joined to their bullet."""
    items = []
    for block in pg.get_text('dict', clip=fitz.Rect(0, y0, 600, y1))['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            text = ''
            for span in spans:
                t = span['text']
                if span['size'] < 9 and t.strip() in SUP:
                    t = SUP[t.strip()] + (' ' if t.endswith(' ') else '')
                text += t
            text = ws(text)
            x0 = line['bbox'][0]
            if text == '•':
                items.append(['•', ''])
            elif items and items[-1][0] == '•' and x0 > 60:
                items[-1][1] = ws(items[-1][1] + ' ' + text)
            else:
                items.append(['', text])
    return items


body = scheme_list(s20, start[0].y0 - 1, 760) + scheme_list(s21, 50, stop[0].y0 - 1)
# Page furniture between the two pages: the folio ("- 18 -") and the running header's rule.
body = [(kind, text) for kind, text in body if not re.fullmatch(r'- ?\d+ ?-|_+', text)]
assert body[:2] == [('', '(c)'), ('', 'Slump Test')], body[:2]
body = body[1:]  # the part letter; the card is Q9(c)
assert ('', 'Procedure:') in body and ('', 'Cube Test') in body, body
note_lines = []
for kind, text in body:
    text = tidy(text)
    if kind == '•':
        note_lines.append(f'• {text}')
    else:
        note_lines.append(text.removeprefix('(c) '))
assert len([line for line in note_lines if line.startswith('• ')]) == 24, note_lines
assert note_lines[-1] == '• the crushing strength is recorded as N/mm².', note_lines[-1]
lifted['cons-q9-c-note'] = '\n'.join(note_lines)

# --- Agricultural Science 2021 Higher Level, Q14(c) --------------------------------------------
# Paper LC024ALP000EV, page 28. The four cards carried four different shortenings of the printed
# report (one even an "abattoir data" sentence of its own); all four get the paper's words, in the
# paper's order: the opening, the score key, the report, its sex key and its source line.
p28 = page('exampapers', 2021, 'LC024ALP000EV', 28)
L = lines(p28)


def text_between(x0, x1, y0, y1):
    return ws(' '.join(t for lx0, ly0, lx1, ly1, t in sorted(L, key=lambda l: (round(l[1]), l[0]))
                       if x0 <= lx0 < x1 and y0 <= ly0 < y1))


opening = text_between(80, 600, 50, 105)
analyse = text_between(80, 600, 105, 125)
assert opening.startswith('The following is a Beef HealthCheck report.') and opening.endswith('meat inspections.'), opening
assert analyse == 'Analyse and interpret the report and answer the questions that follow.', analyse
key_title = [t for x0, y0, x1, y1, t in L if 130 < y0 < 150]
assert key_title == ['Beef HealthCheck Report'], key_title
heads = {t: (x0, y0) for x0, y0, x1, y1, t in L if 145 < y0 < 176}
assert set(heads) == {'Liver results', 'Lung Results', 'Liver lesions result in reduced performance',
                      'Lung lesions result in reduced performance'}, heads
# Each column's heading and the line under it, read off the page by position.
liver_head, liver_sub = [t for t, (x, y) in sorted(heads.items(), key=lambda h: h[1][1]) if x < 300]
lung_head, lung_sub = [t for t, (x, y) in sorted(heads.items(), key=lambda h: h[1][1]) if x > 300]
# The score badges are separate 16-point digits beside each description; a description belongs to
# the badge level with its first line. The text layer has no digit for the fourth lung badge (it is
# drawn, not typeset); the rendered page prints "4" there, beside "Lung other:".
badges = sorted((round(y0), round(x0), t) for x0, y0, x1, y1, t in L if t in '12345' and 180 < y0 < 450 and x0 < 330)
liver_badges = [(y, t) for y, x, t in badges if x < 100]
lung_badges = [(y, t) for y, x, t in badges if x > 300]
assert [t for _, t in liver_badges] == ['1', '2', '3', '4', '5'], liver_badges
assert [t for _, t in lung_badges] == ['1', '2', '3'], lung_badges


def key_column(x0, x1, starts, badge_list, extra=None):
    starts_at = sorted(y0 for lx0, y0, lx1, ly1, t in L if x0 <= lx0 < x1 and 185 < y0 < 460
                       and any(t.startswith(s) for s in starts))
    assert len(starts_at) == len(starts), (starts, starts_at)
    rows = []
    for i, y in enumerate(starts_at):
        end = starts_at[i + 1] if i + 1 < len(starts_at) else 460
        cell = text_between(x0, x1, y - 1, end - 1)
        near = [t for by, t in badge_list if abs(by - y) < 15]
        if not near and extra and cell.startswith(extra[0]):
            near = [extra[1]]
        assert len(near) == 1, (cell, near)
        rows.append(f'{near[0]} {tidy(cell)}')
    return rows


liver = key_column(95, 300, ['Normal liver:', 'Liver damage by fluke but no live fluke:',
                             'Liver damage by fluke and live fluke:', 'Liver other:', 'Liver abscess:'], liver_badges)
lung = key_column(340, 600, ['Normal lung:', 'Limited lung damage:', 'Extensive lung damage:', 'Lung other:'],
                  lung_badges, extra=('Lung other:', '4'))
assert liver[1].endswith('(ii) has undergone ‘self ‐ cure’ or (iii) live fluke may have been present but not observed.'), liver[1]

report_title = [t for x0, y0, x1, y1, t in L if 465 < y0 < 480]
assert report_title == ['Beef HealthCheck Report'], report_title
table = {}
for x0, y0, x1, y1, t in L:
    if 480 < y0 < 605:
        table.setdefault(round(y0), []).append((x0, t))
grid = [[t for _, t in sorted(cells)] for _, cells in sorted(table.items())]
assert grid[0] == ['Tag', 'Sex', 'Age (months)', 'Carcase (kg)', 'Liver Score', 'Lung Score'], grid[0]
assert len(grid) == 8 and all(len(row) == 6 for row in grid), grid
sexes = [t for x0, y0, x1, y1, t in sorted(L, key=lambda l: l[0]) if 610 < y0 < 632]
assert sexes == ['A = young bull', 'B = bull', 'C = steer', 'D = cow', 'E = heifer'], sexes
source = text_between(300, 600, 632, 655)
assert source == '(Adapted from Animal Health Ireland, 2019)', source

lifted['agsci-q14c-stem'] = (
    f'{opening} {analyse} '
    f'{key_title[0]} — {liver_head} ({liver_sub}) — ' + ' '.join(liver)
    + f' {lung_head} ({lung_sub}) — ' + ' '.join(lung)
    + f' {report_title[0]} — ' + ' | '.join(grid[0]) + ': '
    + ' · '.join(' | '.join(row) for row in grid[1:]) + '. '
    + ' | '.join(sexes) + '. ' + source)


# --- Apply -----------------------------------------------------------------------------------
def load(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        raw = f.read()
    return json.loads(raw), raw.endswith('\n')


def save(path, data, indent, newline):
    with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, indent=indent, ensure_ascii=False) + ('\n' if newline else ''))


OLD_Q4 = 'Two circles c₁ and c₂ have equal radius. c₁ has centre (0, 0) and cuts the x-axis at (5, 0). Use the original diagram.'
OLD_Q4D = OLD_Q4 + ' The circles touch at P(−3, 4), which lies on the line joining their centres.'
MATHS_REASON = {
    'stem': ('The stem was reworded ("Two circles c₁ and c₂ have equal radius ... Use the original diagram."). '
             'Restored word for word from the 2012 Ordinary Level Paper 2 ({paper}), page 6, Question 4: "The diagram '
             'shows two circles c₁ and c₂ of equal radius. c₁ has centre (0, 0) and it cuts the x-axis at (5, 0)." '
             'Lifted from the text layer with the subscripts repaired by glyph size (lift_card_faults_20261129.py); '
             'found by the audit decisions page, 29 Nov 2026.'),
    'd': (' Q4(d) also restated the lead-in of Q4(c) in other words ("which lies on the line joining their centres"); '
          'Q4(c)\'s own printed sentences (page 7) replace it.'),
    'rows': (' The scheme ({scheme}, page 61, printed {folio}) prints {missing} for this part, which the card did not '
             'carry in full; {what}. One point per printed bullet, as on the other Mathematics cards. Marks unchanged.'),
}


CONS_OLD_NOTE = ('Such as, the slump test: an oiled mould on a level plate filled in three layers, each tamped 25 times; '
                 'the mould lifted and the slump measured, the same for all batches on the job. Or the cube test: cubes '
                 'cast in three layers, cured in water and crushed at 7, 14, 21 and 28 days.')
CONS_Q9C_HASH_BEFORE = 'd411eca79e0b78a619d25ef297dc2fb5b79496f54faa593462a6860379ae4c93'
CONS_REASON = ('29 Nov 2026: the Note carried a summary written for the app, not the scheme\'s words (it also blurred the two tests: the '
               'scheme tamps the slump test 25 times and the cube test 6 times). Replaced by the scheme\'s own procedure '
               'lists for (c), word for word from the 2017 Higher Level marking scheme, PDF pages 20-21 (printed 18-19): '
               '"Slump Test", "Procedure:" and its eleven bullets, "Cube Test" and its thirteen bullets '
               '(lift_card_faults_20261129.py). Marks unchanged; found by the audit decisions page, 29 Nov 2026.')
AGSCI_IDS = ['agsci-2021-hl-q14ci', 'agsci-2021-hl-q14cii', 'agsci-2021-hl-q14ciii', 'agsci-2021-hl-q14civ']
AGSCI_REASON = ('The stem shortened and reworded the printed Beef HealthCheck report and its score key (the four Q14(c) '
                'cards each carried a different shortening). Restored word for word from the 2021 Higher Level paper, '
                'page 28, in the paper\'s order: the opening, the score key (liver 1-5, lung 1-4, with each printed '
                'explanation), the report, its sex key and its source line; only the separators that set the two '
                'printed tables on one line are the app\'s (lift_card_faults_20261129.py). Found by the audit decisions '
                'page, 29 Nov 2026.')


def apply():
    corrections, nl_corr = load('scripts/markbank/card-corrections.json')
    authored, nl_auth = load('scripts/markbank/authored/maths.json')
    review_path = 'scripts/markbank/mathematics/reviews/2012-ordinary-p2.json'
    review, nl_rev = load(review_path)
    project_path = 'scripts/markbank/mathematics/reviews/2012-ordinary-p2-project.json'
    project_review, nl_prj = load(project_path)
    figures, nl_fig = load('components/MarkBank/figures.json')
    overrides, nl_ovr = load('scripts/markbank/authoring/maths_qfig_overrides.json')
    cons, nl_cons = load('scripts/markbank/authored/construction-studies.json')
    agsci, _ = load('scripts/markbank/authored/agricultural-science.json')

    by_id = {card['id']: card for card in authored}
    rev_by_id = {card['id']: card for card in review['cards']}
    rev_by_id.update({card['id']: card for card in project_review['cards']})
    fig_alt, fig_alt_old, staged = {}, {}, []
    for paper_id, scheme_id, folio, prefix in EDITIONS:
        for part in 'abcd':
            cid = prefix + part
            old = OLD_Q4D if part == 'd' else OLD_Q4
            new = MATHS_STEM[cid]
            card, rev = by_id[cid], rev_by_id[cid]
            assert card['stem'] == old and rev['stem'] == old, cid
            assert rev['questionText'] == card['questionText'], cid
            key = card['questionFigureKey']
            assert figures[key]['alt'] in (f'The question as printed on the paper — {old} {card["questionText"]}',
                                           fig_alt.get(key)), (key, figures[key]['alt'])
            assert overrides[cid]['description'] == f'{old} {card["questionText"]}', cid
            assert cid not in corrections['maths'], cid
            card['stem'] = rev['stem'] = new
            if key not in fig_alt:
                fig_alt_old[key] = (figures[key]['alt'], f'The question as printed on the paper — {new} {card["questionText"]}')
            fig_alt[key] = figures[key]['alt'] = f'The question as printed on the paper — {new} {card["questionText"]}'
            overrides[cid]['description'] = f'{new} {card["questionText"]}'
            fields = {'stem': new}
            reason = MATHS_REASON['stem'].format(paper=paper_id)
            if part == 'd':
                reason += MATHS_REASON['d']

            # Rows: keep every existing row (and its id) in the scheme's order; complete a row cut
            # short; add the bullets the card lacked.
            rows, want = card['rows'], MATHS_ROWS[cid]
            assert all(re.match(r'(Low|High) Partial Credit — ', row['verbatim']) for row in rows), rows
            template = {k: v for k, v in rows[0].items() if k not in ('id', 'verbatim')}
            assert template == {'kind': 'point', 'marks': None, 'contextNote': rows[0]['contextNote']}, template
            numbers = [int(row['id'].rsplit('-', 1)[1]) for row in rows]
            assert all(row['id'] == f'{cid}-solution-{n}' for row, n in zip(rows, numbers)), rows
            used, out, added, completed = set(), [], [], []
            for text in want:
                same = [row for row in rows if row['id'] not in used and row['verbatim'] == text]
                cut = [row for row in rows if row['id'] not in used and row['verbatim'] != text
                       and len(row['verbatim'].strip()) > 40 and text.startswith(row['verbatim'].strip())]
                if same:
                    row = same[0]
                elif cut:
                    row = {**cut[0], 'verbatim': text}
                    completed.append(text)
                else:
                    numbers.append(max(numbers) + 1)
                    row = {'id': f'{cid}-solution-{numbers[-1]}', **template, 'verbatim': text}
                    row = {k: row[k] for k in ('id', 'kind', 'verbatim', 'marks', 'contextNote')}
                    added.append(text)
                used.add(row['id'])
                out.append(row)
            assert used >= {row['id'] for row in rows}, (cid, rows)
            if added or completed:
                what = []
                if added:
                    what.append('added ' + '; '.join(f'"{t}"' for t in added))
                if completed:
                    what.append('completed the line cut short as ' + '; '.join(f'"{t}"' for t in completed))
                reason += MATHS_REASON['rows'].format(scheme=scheme_id, folio=folio, what=' and '.join(what),
                                                      missing=f'{len(want)} partial-credit lines')
                card['rows'] = out
                fields['rows'] = out
            corrections['maths'][cid] = {'reason': reason, 'set': fields}

    # The Mathematics generator's own inputs for these papers (authoring/maths/review_2012_ol_p2*.py
    # read them) and the crop catalogue carry the same prompt and rows, so a later regeneration
    # starts from the corrected text. The correction above still pins the shipped rows and their ids.
    for paper_id, scheme_id, folio, prefix in EDITIONS:
        edition = '2012-ol-p2' + ('-project' if 'project' in prefix else '')
        src_path = f'scripts/markbank/authoring/maths/{edition}-source-review.json'
        pres_path = f'scripts/markbank/authoring/maths/{edition}-presentation.json'
        src, nl_src = load(src_path)
        pres, nl_pres = load(pres_path)
        assert src['paperFileid'].removesuffix('.pdf') == paper_id, (src_path, src['paperFileid'])
        for part in 'abcd':
            cid, suffix = prefix + part, f'4-{part}'
            task = [t for t in src['tasks'] if t['suffix'] == suffix]
            assert len(task) == 1 and task[0]['stem'] == (OLD_Q4D if part == 'd' else OLD_Q4), (src_path, suffix)
            task[0]['stem'] = MATHS_STEM[cid]
            view = pres['tasks'][suffix]
            assert all(text in [row['verbatim'] for row in by_id[cid]['rows']] for text in view['rows']), (pres_path, suffix)
            view['rows'] = [row['verbatim'] for row in by_id[cid]['rows']]
        staged.append((src_path, src, 2 if nl_src else -2))
        staged.append((pres_path, pres, 2 if nl_pres else -2))
    # The catalogue mixes entries written with and without ASCII escapes, so each description is
    # replaced in place, in its entry's own style, and the file is otherwise left byte for byte.
    catalogue_path = os.path.join(ROOT, 'scripts/markbank/authored/maths-question-figures-catalogue.json')
    with open(catalogue_path, encoding='utf-8') as f:
        catalogue = f.read()
    for key, (old, new) in sorted(fig_alt_old.items()):
        at = catalogue.index(f'"file": "{key}.png"')
        assert catalogue.count(f'"file": "{key}.png"') == 1, key
        start = catalogue.index('"description": ', at)
        end = catalogue.index('\n', start)
        value = catalogue[start + len('"description": '):end]
        assert json.loads(value) == old, (key, value)
        ascii_style = '\\u' in value
        catalogue = catalogue[:start] + '"description": ' + json.dumps(new, ensure_ascii=ascii_style) + catalogue[end:]
    staged.append(('scripts/markbank/authored/maths-question-figures-catalogue.json', catalogue, 'text'))

    # Construction Studies 2017 Higher is a source-reviewed sitting (construction_2017_higher.py on the
    # shared engine construction_paper.py): its reviewed record is the source, the authored deck input
    # must equal it card for card, and the engine refuses any build-time override for the sitting. So
    # the Note is corrected in the reviewed record and the authored file together, hash-linked in the
    # review ledger the way construction_rows.py links its own revisions.
    cons_review_path = 'scripts/markbank/authored/construction-studies-2017-higher-reviewed.json'
    cons_review, nl_cr = load(cons_review_path)
    cons_tasks = {t['card']['id']: t['card'] for t in cons_review['tasks']}
    cons_by_id = {card['id']: card for card in cons}
    card_hash = lambda c: hashlib.sha256(json.dumps(c, ensure_ascii=False, sort_keys=True).encode()).hexdigest()  # noqa: E731
    assert card_hash(cons_tasks['cons-2017-hl-q9-c']) == CONS_Q9C_HASH_BEFORE
    for cid, row_id in (('cons-2017-hl-q9-c', 'note'), ('cons-2017-hl-q9-complete', 'c-note')):
        assert cons_by_id[cid] == cons_tasks[cid], cid
        before = card_hash(cons_tasks[cid])
        for card in (cons_by_id[cid], cons_tasks[cid]):
            target = [row for row in card['rows'] if row['id'] == row_id]
            assert len(target) == 1 and target[0]['contextNote'] == CONS_OLD_NOTE and target[0]['verbatim'] == 'Note', target
            target[0]['contextNote'] = lifted['cons-q9-c-note']
        assert cons_by_id[cid] == cons_tasks[cid], cid
        assert not [k for k in corrections['construction-studies'] if k.startswith('cons-2017-hl-')], cid
        after = card_hash(cons_tasks[cid])
        # The ledger link construction_rows.record() makes: a card with a correction (or revision)
        # record keeps it, gains its current hash under supersededSha256 and moves correctedSha256 to
        # the new hash; a card without one gains a revisions entry linking the two hashes.
        fixes = [x for x in cons_review['corrections'] + cons_review.get('revisions', []) if x['cardId'] == cid]
        if fixes:
            assert len(fixes) == 1 and fixes[0]['correctedSha256'] == before, (cid, fixes)
            fixes[0].setdefault('supersededSha256', []).append(before)
            fixes[0]['correctedSha256'] = after
            fixes[0]['reason'] += ' ' + CONS_REASON
        else:
            cons_review.setdefault('revisions', []).append(
                {'cardId': cid, 'priorSha256': before, 'correctedSha256': after, 'reason': CONS_REASON})

    agsci_by_id = {card['id']: card for card in agsci}
    for cid in AGSCI_IDS:
        assert agsci_by_id[cid]['stem'].startswith('The following is a Beef HealthCheck report'), cid
        assert cid not in corrections['agricultural-science'], cid
        corrections['agricultural-science'][cid] = {'reason': AGSCI_REASON, 'set': {'stem': lifted['agsci-q14c-stem']}}

    # Nothing is written until every assertion above has passed.
    for path, data, how in staged:
        if how == 'text':
            json.loads(data)
            with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
                f.write(data)
        else:
            save(path, data, abs(how), how > 0)
    save('scripts/markbank/card-corrections.json', corrections, 1, nl_corr)
    save('scripts/markbank/authored/maths.json', authored, 1, nl_auth)
    save(review_path, review, 2, nl_rev)
    save(project_path, project_review, 2, nl_prj)
    save('scripts/markbank/authored/construction-studies.json', cons, 2, nl_cons)
    save(cons_review_path, cons_review, 2, nl_cr)
    save('components/MarkBank/figures.json', figures, 1, nl_fig)
    save('scripts/markbank/authoring/maths_qfig_overrides.json', overrides, 2, nl_ovr)


if __name__ == '__main__':
    print(json.dumps(lifted, indent=1, ensure_ascii=False))
    if '--write' in sys.argv:
        apply()
        print('written')
