#!/usr/bin/env python3
# Copyright 2026 NextStepUni
# SPDX-License-Identifier: Apache-2.0
"""Maths wording, batch 2 (24 Dec 2026): the five cards batch 1 left until they had a picture.

    python3 scripts/markbank/authoring/lift_maths_pictured_20261224.py            (dry run: prints the plan)
    python3 scripts/markbank/authoring/lift_maths_pictured_20261224.py --write

2014 Foundation Paper 2 (Project Maths) Q8A(a), (b), (c) and 2026 Ordinary Paper 1 Q7(a)(i)-(ii) and
(a)(iii) had no picture of their printed question, so a retold sentence was the only place the card
showed the diagram or the timetable (batch 1 kept it for that reason). This cuts each question picture
with maths_question_figures.py, publishes it with publish_question_figures.py, binds it to the card, and
then replaces the retold stem:

  * 2026 Q7(a): the stem keeps only the setup the paper prints under (a), lifted from the text layer of
    the paper (the hash its ledger records); the sentence that retold the timetable goes, because the
    timetable is in the picture.
  * 2014 Q8A: no stem. The old one retold the diagram (now in the picture) and the paper's choice
    instruction "Answer either 8A or 8B.", which is not part of the question (2013 Q8A carries none).

The question texts are unchanged. The picture text is the stem and then the question text, as #445 and
batch 2 wrote it. Ids, marks and rows are unchanged.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import lift_maths_stems_20261129 as L  # noqa: E402

os.chdir(ROOT)
AUTHORED = 'scripts/markbank/authored/maths.json'
SIDECAR = 'scripts/markbank/authored/maths-question-figures.json'
OVERRIDES = 'scripts/markbank/authoring/maths_qfig_overrides.json'
CORRECTIONS = 'scripts/markbank/card-corrections.json'
FIGURES = 'components/MarkBank/figures.json'
GEN_2026 = 'scripts/markbank/authoring/maths/review_2026_ol_p1.py'
LEDGER_2026 = 'scripts/markbank/mathematics/reviews/2026-ordinary-p1.json'
LEDGER_2014 = 'scripts/markbank/mathematics/reviews/2014-foundation-p2-project.json'
RECORD = 'scripts/markbank/authoring/reviews/maths-wording-pictured-20261224.json'

CARDS_2026 = ['maths-2026-ol-p1-q7-a-i-ii', 'maths-2026-ol-p1-q7-a-iii']
CARDS_2014 = ['maths-2014-fl-p2-project-q8a-a', 'maths-2014-fl-p2-project-q8a-b', 'maths-2014-fl-p2-project-q8a-c']
KEYS = {'maths-2026-ol-p1-q7-a-i-ii': 'maths-2026-OL-ask-p1-q7-a-i',
        'maths-2026-ol-p1-q7-a-iii': 'maths-2026-OL-ask-p1-q7-a-iii',
        'maths-2014-fl-p2-project-q8a-a': 'maths-2014-FL-ask-p2-q8A-a',
        'maths-2014-fl-p2-project-q8a-b': 'maths-2014-FL-ask-p2-q8A-b',
        'maths-2014-fl-p2-project-q8a-c': 'maths-2014-FL-ask-p2-q8A-c'}
# The planner runs Q8A(c) on to the top of the next page, past "OR" into Question 8B. Its picture is the
# diagram band the planner gives (a) and (b), then (c)'s own two lines, which end at y 661 on page 12.
REGIONS = {'maths-2014-fl-p2-project-q8a-c': [{'page': 12, 'top': 126, 'bottom': 516},
                                              {'page': 12, 'top': 630, 'bottom': 665}]}


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def lift_2026_setup(old_stem):
    """The lines printed under Q7 (a) of 2026 OL P1, page 16, down to the timetable's first row."""
    import pymupdf
    path = 'examiner-reports/maths/papers/2026-ol-100-paper.pdf'
    assert sha(path) == json.load(open(LEDGER_2026))['paperSha256'], path
    page = pymupdf.open(path)[15]
    lines = []
    for b in page.get_text('dict')['blocks']:
        for ln in b.get('lines', []):
            t = ''.join(s['text'] for s in ln['spans'])
            if t.strip():
                lines.append((round(ln['bbox'][1]), ln['bbox'][0], t))
    lines.sort()
    start = next(y for y, x, t in lines if t.strip() == '(a)')
    stop = next(y for y, x, t in lines if t.strip() == 'Route')
    words = ' '.join(t for y, x, t in lines if start <= y < stop and t.strip() != '(a)')
    words = re.sub(r'\s+', ' ', words).strip()
    assert old_stem.startswith(words + ' '), (words, old_stem)
    return words


def run(*cmd, env=None):
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True,
                       env=dict(os.environ, **(env or {})))
    assert r.returncode == 0, (cmd, r.stdout[-1500:], r.stderr[-1500:])
    return r.stdout


def main():
    write = '--write' in sys.argv
    authored, raw_a = L._load(AUTHORED)
    by_id = {c['id']: c for c in authored}
    old = {cid: by_id[cid] for cid in CARDS_2026 + CARDS_2014}
    assert all('questionFigureKey' not in c for c in old.values())
    setup = lift_2026_setup(old[CARDS_2026[0]]['stem'])
    assert old[CARDS_2026[1]]['stem'] == old[CARDS_2026[0]]['stem']
    new_stem = {**{cid: setup for cid in CARDS_2026}, **{cid: None for cid in CARDS_2014}}
    for cid in CARDS_2014:
        assert old[cid]['stem'].startswith('The original diagram shows'), cid
    for cid, s in new_stem.items():
        print(cid, '\n   stem was:', old[cid].get('stem'), '\n   stem now:', s)
    if not write:
        return

    # 1. The picture text and, for Q8A(c), the regions, then the crops and their publication.
    overrides, raw_o = L._load(OVERRIDES)
    for cid in new_stem:
        assert cid not in overrides, cid
        text = (new_stem[cid] + ' ' if new_stem[cid] else '') + old[cid]['questionText']
        overrides[cid] = {**({'regions': REGIONS[cid]} if cid in REGIONS else {}), 'description': text}
    L._save(OVERRIDES, overrides, 2, raw_o)
    for cid in new_stem:
        run('scripts/markbank/authoring/maths_question_figures.py', '--replace-card', cid)
    sidecar = json.load(open(SIDECAR))
    assert {cid: sidecar.get(cid) for cid in KEYS} == KEYS, {cid: sidecar.get(cid) for cid in KEYS}
    run('scripts/markbank/authoring/maths/publish_question_figures.py', '2026-ol-p1', '2014-fl-p2')
    figures = json.load(open(FIGURES))
    for cid, key in KEYS.items():
        text = (new_stem[cid] + ' ' if new_stem[cid] else '') + old[cid]['questionText']
        assert figures[key]['alt'] == L.PREFIX + text, (key, figures[key]['alt'])

    # 2. 2026: the generator carries the lifted setup and the picture; running it rebuilds the ledger
    # and the two cards in the authored deck.
    src = open(GEN_2026, encoding='utf-8').read()
    line = f"timetable = {old[CARDS_2026[0]]['stem']!r}\n"
    assert src.count(line) == 1
    src = src.replace(line, f'timetable = {setup!r}\n')
    for cid, suffix in zip(CARDS_2026, ('7-a-i-ii', '7-a-iii')):
        at = src.index(f"A('{suffix}', ")
        end = src.index('stem=timetable)', at)
        src = src[:end] + f"stem=timetable, extra={{'questionFigureKey': {KEYS[cid]!r}}})" + src[end + len('stem=timetable)'):]
    open(GEN_2026, 'w', encoding='utf-8').write(src)
    ledger_before = json.load(open(LEDGER_2026))
    run(GEN_2026, env={'MATHS_REVIEW_UPDATE': '1'})
    ledger_after = json.load(open(LEDGER_2026))
    for b, a in zip(ledger_before['cards'], ledger_after['cards']):
        if b['id'] in CARDS_2026:
            assert a == dict(b, stem=setup, questionFigureKey=KEYS[b['id']]), b['id']
        else:
            assert a == b, b['id']
    assert {k: v for k, v in ledger_before.items() if k != 'cards'} == {k: v for k, v in ledger_after.items() if k != 'cards'}

    # 3. 2014: no generator builds these cards, so the authored deck and the ledger are their sources.
    authored, raw_a = L._load(AUTHORED)
    for c in authored:
        if c['id'] in CARDS_2026:
            assert c == dict(old[c['id']], stem=setup, questionFigureKey=KEYS[c['id']]), c['id']
        elif c['id'] in CARDS_2014:
            c.pop('stem')
            c['questionFigureKey'] = KEYS[c['id']]
    L._save(AUTHORED, authored, 1, raw_a)
    ledger, raw_l = L._load(LEDGER_2014)
    for c in ledger['cards']:
        if c['id'] in CARDS_2014:
            assert c['stem'] == old[c['id']]['stem'], c['id']
            c['stem'] = ''  # the census test reads a stemless card as ''
    L._save(LEDGER_2014, ledger, 2, raw_l)

    # 4. The corrections file records each change.
    corrections, raw_c = L._load(CORRECTIONS)
    for cid in new_stem:
        ref = old[cid]['questionRef']
        why = ('the setup printed under (a), lifted from the text layer by lift_maths_pictured_20261224.py; the '
               'sentence that retold the timetable is cut' if new_stem[cid] else
               'no stem: the old one retold the diagram and the paper\'s choice "Answer either 8A or 8B.", which '
               'is not part of the question')
        reason = (f'24 Dec 2026: the stem retold the question in the app\'s words and the card had no picture of '
                  f'the printed question. The question is now shown as printed ({ref}), cut by '
                  f'maths_question_figures.py, and the stem is {why}. Rule of 23 Dec 2026: no question in our own '
                  f'words. Ids, marks and rows unchanged.')
        assert cid not in corrections['maths'], cid
        corrections['maths'][cid] = {'reason': reason, 'set': {'stem': new_stem[cid]}}
    L._save(CORRECTIONS, corrections, 1, raw_c)

    # 5. The record the corpus test reads.
    cards = [{'id': cid, 'year': old[cid]['year'], 'level': old[cid]['level'], 'questionRef': old[cid]['questionRef'],
              'questionFigureKey': KEYS[cid], 'stemBefore': old[cid]['stem'], 'stemAfter': new_stem[cid],
              'askBefore': old[cid]['questionText'], 'askAfter': old[cid]['questionText'],
              **({'regions': REGIONS[cid]} if cid in REGIONS else {})} for cid in new_stem]
    record = {'date': '2026-12-24',
              'rule': 'No question in our own words (23 Dec 2026): a retold question carries the printed words of '
                      'the paper, lifted by program, never typed.',
              'script': 'scripts/markbank/authoring/lift_maths_pictured_20261224.py',
              'papers': {'2026 OL Paper 1': 'LC003GLP100EV.pdf', '2014 FL Paper 2 (Project Maths)': 'LC003BLP230EV.pdf'},
              'counts': {'changed': len(cards), 'pictured': len(cards), 'noStemAfter': len(CARDS_2014)},
              'cards': cards}
    with open(RECORD, 'w', encoding='utf-8') as f:
        f.write(json.dumps(record, indent=1, ensure_ascii=False) + '\n')
    print('written')


if __name__ == '__main__':
    main()
