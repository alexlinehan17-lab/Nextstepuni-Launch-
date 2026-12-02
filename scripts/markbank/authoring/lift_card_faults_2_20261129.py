"""Lift the corrected text for three more card faults (29 Nov 2026, second pass).

    python3 scripts/markbank/authoring/lift_card_faults_2_20261129.py            # print what it lifts
    python3 scripts/markbank/authoring/lift_card_faults_2_20261129.py --write    # and apply it

Alex approved these three on 29 Nov 2026:
  - ja-2011-ol-3b-1, row (v): the SEC scheme prints "(v) d. で" where the paper prints で as option b and
    has no option d. The card keeps the scheme's row; its note was an instruction written for card
    builders ("Source discrepancy: ... Preserve the answer text で and both literal labels.") and becomes
    one plain line a student can read after the reveal (CARD-STANDARD 10f), in the wording Alex approved.
  - agsci-2025-hl-q1a: the "A: Aberdeen Angus" row carried a description of both bull photographs that the
    scheme does not print. The rows become the scheme's own lines and marks, nothing more.
  - de-2014-ol-at-b, point A: the scheme prints "Ich heiβe .... Ich bin ... Jahre alt. Ich komme aus
    Irland." but sets its first words in a font with no text mapping (Times New Roman Bold drawn by glyph
    id), so the card carried only "Ich bin ... Jahre alt. Ich komme aus Irland.". The words are read here
    by glyph id, the way scripts/markbank/glyph_ids.py reads an unnamed glyph, and checked against the
    rendered page.

Every exam word written here is cut out of the SEC paper or scheme PDF in paper-trail-corpus/. Nothing is
typed. The Japanese note is the app's own sentence (Alex's approved wording); the only exam words in it,
"d. で", are the scheme's printed answer and are lifted from it. Each lift asserts what it expects to find,
so a wrong page or block stops the script instead of writing a wrong correction.

--write applies the lift where each subject's cards are produced:
  - Japanese: the reviewed 2011 Ordinary record (authoring/reviews/japanese-2011-ol.json). Its generator,
    ja_reviewed_2011_ol.py, builds the same note from its own scheme selector, so a regeneration writes
    the same record; japanese-reviewed.mjs then publishes components/MarkBank/cards/japanese/reviewed.json.
  - Agricultural Science: scripts/markbank/card-corrections.json (it survives regeneration of the
    authored file, which agsci_2025_hl.py writes with the description).
  - German: the scheme's extracted text (examiner-reports/german/schemes/2014-ol.md, the text the build
    checks every marking line against) has its one unreadable run replaced by the glyph-id reading, and
    the authored card (authored/german.json) gains the opening. de_writing.py, reading the repaired text,
    generates the same card.
Card ids, conceptIds, topicIds and marks never change.
"""
import collections
import glob
import json
import os
import re
import sys

import fitz

AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
CORPUS = os.path.join(ROOT, 'paper-trail-corpus')
sys.path.insert(0, os.path.dirname(AUTH))
import glyph_ids  # noqa: E402

fitz.TOOLS.mupdf_display_errors(False)


def page(archive, year, fileid, number):
    return fitz.open(os.path.join(CORPUS, archive, str(year), f'{fileid}.pdf'))[number - 1]


def lines(pg, clip=None):
    """The text layer's lines: (x0, y0, x1, y1, text)."""
    out = []
    for block in pg.get_text('dict', clip=clip)['blocks']:
        for line in block.get('lines', []):
            text = re.sub(r'\s+', ' ', ''.join(span['text'] for span in line['spans'])).strip()
            if text:
                out.append((*line['bbox'], text))
    return out


lifted = {}

# --- Japanese 2011 Ordinary Level, Section 3B Q1(v) ---------------------------------------------
# Scheme LC058GLP000EV page 10 prints the answers to 3B Q1 one per part: "(v)" then "d. で" and
# "2 marks". The paper (LC058GLP000EV page 10, read from the rendered page: its Japanese is not in the
# text layer) prints (v) as "学校 a. へ b. で c. が 勉強します。", three options and no d; the card's
# question text and row (v) already carry that printed line.
s10 = page('markingschemes', 2011, 'LC058GLP000EV', 10)
scheme_text = s10.get_text()
m = re.search(r'\(v\)\s*\n\s*(d\.\s*で)\s*\n\s*2 marks', scheme_text)
assert m, scheme_text[:400]
JA_ANSWER = re.sub(r'\s+', ' ', m.group(1)).strip()
assert JA_ANSWER == 'd. で', JA_ANSWER
JA_NOTE = f'The scheme prints this answer as {JA_ANSWER}; on the paper で is option b, and there is no option d.'
lifted['ja-2011-ol-3b-1 row (v) note'] = JA_NOTE

# --- Agricultural Science 2025 Higher Level, Q1(a) ----------------------------------------------
# Scheme LC024ALP000EV page 12 (printed 12): under "Q1 (a) Identify both cattle breeds in A and B." it
# prints "A: Aberdeen Angus", "B: Hereford" and, in the Marks column, "5+1". Nothing else.
s12 = page('markingschemes', 2025, 'LC024ALP000EV', 12)
L12 = sorted(lines(s12), key=lambda l: (round(l[1]), l[0]))
q1 = [l for l in L12 if l[4] == 'Q1' and l[0] < 100]
part_a = [l for l in L12 if l[4] == '(a)' and q1 and abs(l[1] - q1[0][1]) < 3]
part_b = [l for l in L12 if l[4] == '(b)' and q1 and l[1] > q1[0][1]]
assert len(q1) == 1 and len(part_a) == 1 and part_b, (q1, part_a, part_b)
block = [l for l in L12 if q1[0][1] - 1 <= l[1] < part_b[0][1] - 1]
answer_lines = [l[4] for l in block if 140 < l[0] < 450]
marks_lines = [l[4] for l in block if l[0] > 450]
assert answer_lines == ['Identify both cattle breeds in A and B.', 'A: Aberdeen Angus', 'B: Hereford'], answer_lines
assert marks_lines == ['5+1'], marks_lines
lifted['agsci-2025-hl-q1a rows'] = {'answers': answer_lines[1:], 'marks': marks_lines[0]}

# --- German 2014 Ordinary Level, Äußerung zum Thema (b), point A ---------------------------------
# Scheme LC011GLP000EV page 18 (printed 16). Its point-A model line begins with a run set in a CID font
# ("TimesNewRoman,Bold") that has no text mapping: the text layer reports each glyph's id as its
# character (",FK\x03KHLȕH\x03\x11\x11"), so no extraction can read it. Each glyph is read here by its
# font family and glyph id: glyph_ids.json's byCidGlyphId where it knows the id, and otherwise by the
# same rule derive_glyph_ids.py uses to build that table: the sane sightings of the same family and id
# in CID fonts elsewhere (here every German paper and scheme in the corpus), unanimous or refused.
DE_SCHEME = os.path.join(CORPUS, 'markingschemes', '2014', 'LC011GLP000EV.pdf')
d18 = fitz.open(DE_SCHEME)[17]
origin, unnamed = glyph_ids.page_glyphs(d18), glyph_ids.page_unnamed(d18)
target = None
for block in d18.get_text('rawdict')['blocks']:
    for line in block.get('lines', []):
        text = ''.join(ch['c'] for span in line['spans'] for ch in span['chars'])
        if 'Ich bin ... Jahre alt. Ich komme aus Irland.' in text:
            assert target is None, 'two candidate lines'
            target = line
assert target is not None
raw_line = ''.join(ch['c'] for span in target['spans'] for ch in span['chars'])
glyphs = []  # (rawdict character, (family, gid) or None when the glyph has a text mapping)
for span in target['spans']:
    for ch in span['chars']:
        key = (round(ch['origin'][0], 2), round(ch['origin'][1], 2))
        glyphs.append((ch['c'], origin[key] if key in unnamed else None))
needed = sorted({g for _, g in glyphs if g})
assert needed and all(fam == 'TimesNewRoman' for fam, _ in needed), needed

table = glyph_ids.load_table()
sightings = collections.defaultdict(collections.Counter)
german_pdfs = sorted(glob.glob(os.path.join(CORPUS, 'exampapers', '*', 'LC011*EV.pdf'))
                     + glob.glob(os.path.join(CORPUS, 'markingschemes', '*', 'LC011*EV.pdf')))
assert len(german_pdfs) > 100, len(german_pdfs)
want = {gid for _, gid in needed}
for path in german_pdfs:
    for pg in fitz.open(path):
        cids = glyph_ids.cid_fonts(pg)
        for sp in pg.get_texttrace():
            name = re.sub(r'^[A-Z]{6}\+', '', sp.get('font', ''))
            if name not in cids or glyph_ids.family(sp.get('font', '')) != 'TimesNewRoman':
                continue
            for code, gid, *_ in sp['chars']:
                if gid in want and code != 0xFFFD:
                    sightings[gid][chr(code)] += 1
reading = {}
for fam, gid in needed:
    seen = sightings[gid]
    assert len(seen) == 1, (gid, dict(seen))  # unanimous, or refused
    text = next(iter(seen))
    known = table['cid'].get(f'{fam}|{gid}')
    assert known in (None, text), (gid, known, text)  # never contradicts the shared table
    reading[(fam, gid)] = text
DE_GLYPH_EVIDENCE = {f'TimesNewRoman|{gid}': {'reads': reading[('TimesNewRoman', gid)], 'saneSightings': sum(sightings[gid].values()),
                                              'inSharedTable': f'TimesNewRoman|{gid}' in table['cid']}
                     for _, gid in needed}
DE_LINE = ''.join(reading[g] if g else c for c, g in glyphs)
# The unreadable run is the line's opening, up to the first glyph with a text mapping.
first_mapped = next(i for i, (_, g) in enumerate(glyphs) if g is None)
DE_RAW_RUN = raw_line[:first_mapped]
DE_RUN = DE_LINE[:first_mapped]
assert all(g for _, g in glyphs[:first_mapped]) and not any(g for _, g in glyphs[first_mapped:]), glyphs
assert DE_RAW_RUN == ',FK\x03KHLȕH\x03\x11\x11', repr(DE_RAW_RUN)
assert DE_LINE == 'Ich heiβe .... Ich bin ... Jahre alt. Ich komme aus Irland.', DE_LINE
lifted['de-2014-ol-at-b point A line'] = DE_LINE
lifted['de-2014-ol-at-b glyph evidence'] = DE_GLYPH_EVIDENCE


# --- Apply -------------------------------------------------------------------------------------
def load(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        raw = f.read()
    return json.loads(raw), raw.endswith('\n')


def dump(data, indent, newline):
    return json.dumps(data, indent=indent, ensure_ascii=False) + ('\n' if newline else '')


JA_OLD_SUFFIX = (' — Source discrepancy: scheme labels で as d, but the paper labels it b and has no d option. '
                 'Preserve the answer text で and both literal labels.')
AGSCI_OLD_CONTEXT = ('Two bulls photographed side by side. A is solid black, deep-bodied and hornless, in a rope halter. '
                     'B is dark red with a white face, white underline, white flank patches and white lower legs.')
AGSCI_REASON = ('29 Nov 2026: the "A: Aberdeen Angus" row carried a description of both bull photographs written for the app '
                '("Two bulls photographed side by side. A is solid black ..."), which the scheme does not print. The rows are now the '
                'scheme\'s own lines only, from the 2025 Higher Level marking scheme, page 12, Q1(a): "A: Aberdeen Angus", '
                '"B: Hereford", marked "5+1" (lift_card_faults_2_20261129.py). The photographs still ship as the card\'s figure '
                'with their own description; marks unchanged. Found by the audit decisions page; Alex approved 29 Nov 2026.')
DE_OLD_GUIDANCE = 'Ich bin ... Jahre alt. Ich komme aus Irland.'


def apply():
    staged = []

    # Japanese: the reviewed 2011 Ordinary record, written as ja_reviewed_2011_ol.py writes it.
    ja_path = 'scripts/markbank/authoring/reviews/japanese-2011-ol.json'
    review, ja_nl = load(ja_path)
    card = [c for c in review['cards'] if c['id'] == 'ja-2011-ol-3b-1']
    assert len(card) == 1
    row = card[0]['rows'][4]
    assert row['verbatim'] == JA_ANSWER and row['marks'] == 2, row
    printed = card[0]['taskGroups'][4]['label']
    assert 'b. で' in printed and 'd.' not in printed and printed in card[0]['questionText'], printed
    assert row['contextNote'] == printed + JA_OLD_SUFFIX, row['contextNote']
    row['contextNote'] = f'{printed} — {JA_NOTE}'
    staged.append((ja_path, dump(review, 2, ja_nl)))

    # Agricultural Science: a correction that sets the rows to the scheme's lines and marks.
    corrections, corr_nl = load('scripts/markbank/card-corrections.json')
    authored, _ = load('scripts/markbank/authored/agricultural-science.json')
    agsci = [c for c in authored if c['id'] == 'agsci-2025-hl-q1a']
    assert len(agsci) == 1
    rows = agsci[0]['rows']
    assert [r['verbatim'] for r in rows] == lifted['agsci-2025-hl-q1a rows']['answers'], rows
    assert [r['marks'] for r in rows] == [5, 1] and agsci[0]['tariffModel'] == {'kind': 'fixed', 'notation': '5+1'}, rows
    assert rows[0].get('contextNote') == AGSCI_OLD_CONTEXT and 'contextNote' not in rows[1], rows
    assert 'agsci-2025-hl-q1a' not in corrections['agricultural-science']
    new_rows = [{k: v for k, v in r.items() if k != 'contextNote'} for r in rows]
    corrections['agricultural-science']['agsci-2025-hl-q1a'] = {'reason': AGSCI_REASON, 'set': {'rows': new_rows}}
    staged.append(('scripts/markbank/card-corrections.json', dump(corrections, 1, corr_nl)))

    # German: the scheme text the build reads, and the authored card.
    md_path = 'examiner-reports/german/schemes/2014-ol.md'
    with open(os.path.join(ROOT, md_path), encoding='utf-8') as f:
        md = f.read()
    old_md_line = raw_line.rstrip()
    assert md.count(old_md_line + '\n') == 1 and md.count(DE_RAW_RUN) == 1, 'scheme text line not found once'
    md = md.replace(old_md_line + '\n', old_md_line.replace(DE_RAW_RUN, DE_RUN, 1) + '\n')
    assert md.count(DE_LINE + '\n') == 1
    staged.append((md_path, md))

    german, de_nl = load('scripts/markbank/authored/german.json')
    de = [c for c in german if c['id'] == 'de-2014-ol-at-b']
    assert len(de) == 1
    point_a = [k for k in de[0]['rubric']['criteria'] if k['id'] == 'a']
    assert len(point_a) == 1 and point_a[0]['maxMarks'] == 2, point_a
    guidance = point_a[0]['guidance']
    assert guidance[0] == 'A. (2) Give your name, age and country of origin.' and guidance[1] == DE_OLD_GUIDANCE, guidance
    guidance[1] = DE_LINE
    staged.append(('scripts/markbank/authored/german.json', dump(german, 1, de_nl)))

    # Nothing is written until every assertion above has passed.
    for path, text in staged:
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
            f.write(text)


if __name__ == '__main__':
    print(json.dumps(lifted, indent=1, ensure_ascii=False))
    if '--write' in sys.argv:
        apply()
        print('written')
