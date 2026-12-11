#!/usr/bin/env python3
"""Every Hebrew Studies card, 2010-2019, from the papers and schemes on disk.

    python3 scripts/markbank/authoring/heb_all.py            # report
    python3 scripts/markbank/authoring/heb_all.py --write    # authored/hebrew-studies.json

One card per printed ask (heb_paper.py), 24 a sitting. Two kinds:

  * a sitting with a published scheme (2010, 2014, 2018, 2019 Higher; 2015
    Ordinary): a marking-grid card (`rubric`, the `french` grid system, as the
    Arabic grid asks are), its rows its own sitting's grid for its part, lifted
    word for word by heb_scheme.py;
  * a sitting with none (2010, 2011, 2014, 2018, 2019 Ordinary; 2011, 2015
    Higher): the question as printed, the paper's own marks, and the one fixed
    line "The SEC published no marking scheme for this paper." (R4; `noScheme`).

The Hebrew a card needs is a picture of the printed paper (heb_crops.py): the
passage for every (a) and (b), and for a part that prints Hebrew of its own,
the passage with the part beneath it, standing in for the typed words.

Filing (the syllabus, SCSEC19): each section's Question 1 is set on its first
topic and Question 2 on its second ("two passages of prescribed Hebrew text
will be given, one relating to each of the two topics"), which every one of
the 96 (c) essay titles bears out. Parts (a) and (b) ask about the passage, a
prescribed Old Testament or Mishnah text, and are filed under that topic's
texts; part (c) is the essay on the topic itself and is filed under the topic.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heb_paper as H                                           # noqa: E402
import heb_scheme as HS                                         # noqa: E402

ROOT = HS.ROOT
OUT = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'hebrew-studies.json')
MANIFEST = os.path.join(ROOT, 'components', 'MarkBank', 'figures-hebrew-studies.json')
NO_SCHEME = 'The SEC published no marking scheme for this paper.'
LEVEL = {'hl': 'higher', 'ol': 'ordinary'}

# curriculum.ts: hebrew-studies-<section>-<n>. Per section, the first topic is
# n=0 (texts 1 and 2), the second n=3 (texts 4 and 5).
SECTION_INDEX = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
# The passages that are Mishnah, not Old Testament, read on the page: 2011
# Section A Q1 is Peah 1:1 ("אלו דברים שאין להם שעור") and Section B Q2 is
# Avot 1:12-14 (headed "משנה יב", Hillel and Shammai), at both levels. Every
# other passage on the twelve papers is Old Testament.
MISHNAH = {(2011, 'A', 1), (2011, 'B', 2)}

# The SEC's misprinted part letters (paper.py MISPRINTS): said on the card, so
# the letter in the picture and the card's own reference do not confuse.
PRINTED_LETTER = {
    (2011, 'ol', 'B', 1, 'c'): '(b)',
    (2011, 'ol', 'C', 2, 'b'): '(a)',
    (2011, 'ol', 'C', 2, 'c'): '(b)',
}

PRACTICE = {
    'a-points': ['The scheme prints one marking grid for every part (a) on this paper, not an answer to this passage. '
                 'Give each of your three points a mark on its row.'],
    'a-translation': ['The scheme prints one marking grid for every part (a) on this paper, not an answer to this passage.'],
    'b-note': ['The scheme prints one marking grid for every question of this kind, not an answer. '
               'Give each of your two points a mark on its row.'],
    'b-short-note': ['The scheme prints its two-point grid for questions worded "Write a brief note on…"; '
                     'a question worded "Write a short note on…" is marked the same way. '
                     'Give each of your two points a mark on its row.'],
    'b-parse-split': ['The scheme prints one marking grid for every parsing question, not the answers. '
                      'Take the three words in any order: each has a row for its translation and a row for its parsing.'],
    'b-parse-whole': ['The scheme prints one marking grid for every parsing question, not the answers. '
                      'It gives translating and parsing equal marks and no mark per word, so the 25 marks are placed as one.'],
    'b-title': ['The scheme prints one marking grid for every title question, not a title for this passage.'],
    'b-other': ['The scheme prints its two-point grid for questions worded "Write a brief note on…" '
                'and no split of its own for a question worded like this one, so it is marked the same way. '
                'Give each of your two points a mark on its row.'],
    'c-points': ['The scheme prints one marking grid for every essay on this paper, not an answer. '
                 'Give each of your points, and your quotations or references, a mark on its row.'],
    'c-routes': ['The scheme prints one marking grid for every essay on this paper, not an answer. '
                 'It accepts three points or four: place what your points earn together on the first row.'],
}


def topic_for(year, a):
    base = SECTION_INDEX[a.section]
    theme = 0 if a.question == 1 else 3
    if a.letter == 'c':
        return f'hebrew-studies-{base}-{theme}'
    texts = theme + (2 if (year, a.section, a.question) in MISHNAH else 1)
    return f'hebrew-studies-{base}-{texts}'


def card_id(year, level, a):
    return f'heb-{year}-{level}-{a.section.lower()}-q{a.question}-{a.letter}'


def build(year, level, manifest, binding):
    P = H.HebPaper(year, level)
    S = HS.Scheme(year, level) if HS.has_scheme(year, level) else None
    cards, refused = [], []
    for a in P.asks():
        ref = f'{year} {level.upper()} {a.ref}'
        base = {
            'id': card_id(year, level, a),
            'subjectId': 'hebrew-studies',
            'level': LEVEL[level],
            'year': year,
            'section': a.section,
            'topicId': topic_for(year, a),
            'conceptId': f'heb-{year}-{a.section.lower()}-q{a.question}-{a.letter}',
            'questionRef': ref,
            'questionText': a.text,
            'totalMarks': a.marks,
        }
        if a.marks not in (25, 50):
            refused.append((ref, f'printed marks {a.marks}'))
            continue
        bind = binding.get((a.section, a.question, a.letter), {})
        if bind.get('printed'):
            key = bind['printed']
            base['questionFigureKey'] = key
        elif bind.get('passage'):
            base['questionFigureKey'] = bind['passage']
            base['questionFigureIncludesPrompt'] = False
        if base.get('questionFigureKey') and base['questionFigureKey'] not in manifest:
            refused.append((ref, f'picture {base["questionFigureKey"]} is not catalogued'))
            continue
        printed = PRINTED_LETTER.get((year, level, a.section, a.question, a.letter))
        if S is None:
            card = {**base, 'tariffModel': {'kind': 'questionTotal'}, 'noScheme': True,
                    'rows': [{'id': 'r-1', 'kind': 'criterion', 'verbatim': NO_SCHEME, 'marks': None,
                              'contextNote': ('The SEC archive lists this paper and no marking scheme for it '
                                              '(the archive listing of 31 August 2026; see the search record of 8 December 2026).')}],
                    'notes': (f'The examination prints this part at {a.marks} marks. {NO_SCHEME}'
                              + (f' The paper prints this part\'s letter as {printed}: it is part ({a.letter}) '
                                 f'of the question.' if printed else ''))}
            cards.append(card)
            continue
        g = HS.grid(S, a.letter, a.text)
        criteria = [{'id': cid, 'label': label, 'maxMarks': m, 'permittedMarks': list(range(m + 1)), 'guidance': []}
                    for cid, label, m in g['criteria']]
        if sum(c['maxMarks'] for c in criteria) != a.marks:
            refused.append((ref, f'grid totals {sum(c["maxMarks"] for c in criteria)}, the paper prints {a.marks}'))
            continue
        card = {**base, 'kind': 'rubric',
                'rubric': {'system': 'french', 'taskRequirements': g['lines'], 'criteria': criteria,
                           'markingGuideNote': '', 'practiceNotes': PRACTICE[g['kind']]},
                'schemePages': g['pages']}
        cards.append(card)
    return cards, refused


def main():
    import heb_crops as C
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    manifest = json.load(open(MANIFEST, encoding='utf-8'))
    allc, allr = [], []
    for y, l in H.sittings():
        _png, refused_crops, binding = C.crops(y, l)
        if refused_crops:
            allr += [(f'{y} {l}', f'crop {r}: {w}') for r, w in refused_crops]
        cards, refused = build(y, l, manifest, binding)
        kind = 'grid' if HS.has_scheme(y, l) else 'no scheme'
        print(f'{y} {l.upper()}: {len(cards)} cards ({kind}), {len(refused)} refused')
        allc += cards
        allr += refused
    for ref, why in allr:
        print(f'   REFUSED {ref}: {why}')
    ids = [c['id'] for c in allc]
    assert len(ids) == len(set(ids)), 'duplicate card id'
    print(f'{len(allc)} cards, {sum(1 for c in allc if c.get("noScheme"))} carry the no-scheme line')
    if args.write:
        with open(OUT, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps(allc, ensure_ascii=False, indent=1) + '\n')
        print(f'-> {OUT}')
    return 1 if allr else 0


if __name__ == '__main__':
    sys.exit(main())
