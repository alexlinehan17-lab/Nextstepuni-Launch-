#!/usr/bin/env python3
"""Hosted paper anchors for the Lithuanian written papers whose answer map is numbered
against a different run than the Topic Atlas (languages-q3 lane, 29 Nov 2026).

    python3 scripts/paper-trail/lithuanian_anchors.py          # write public/paper-anchors/<year>/<fileid>.json
    python3 scripts/paper-trail/lithuanian_anchors.py --check  # rebuild in memory, fail if a committed file differs

The Atlas lists each 2022-2026 written paper by its printed questions: Higher 1-5 (Reading
Comprehension 1 and 2, then Questions 3-5), Ordinary 1-5 (Reading Comprehension 1-3, then
Questions 4 and 5). The Topic Atlas card finds a row's crop by the same number in the paper's
answer map, and seven maps number something else:
  - 2024 and 2025 Higher (EV and IV): the 21 reading sub-parts, RC1 (a)-(j) and RC2 (a)-(k);
  - 2022 Ordinary (EV and IV) and 2024 Ordinary EV: five regions labelled Q1-Q5 that sit inside
    the reading texts (2022: all on page 11, Reading Comprehension 3; 2024: pages 7 and 10).
Row 3 of 2024 Higher (Question 3, a written task) would show "Reading Comprehension 1 (c)".
These files give each row its printed start instead, read from the paper's own headings
("Pirma užduotis" ... "Penkta užduotis", first to fifth task), and its label from the paper's
own instruction page ("Reading Comprehension 1", "Question 3"; IV "Léamhthuiscint 1",
"Ceist 3"). components/PaperTrail/vaultResolve.ts prefers them for exactly these papers
(VAULT_PREFER_ANCHOR_PAPERS). Positions only: no text, no scheme claim (mode pagejump).
"""
import json
import os
import re
import sys
import unicodedata

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CORPUS = os.path.join(ROOT, 'paper-trail-corpus', 'exampapers')
OUT = os.path.join(ROOT, 'public', 'paper-anchors')

# (year, fileid): the papers whose committed answer map is numbered against another run.
PAPERS = [
    (2022, 'LC550GLP000EV.pdf'), (2022, 'LC550GLP000IV.pdf'),
    (2024, 'LC550ALP000EV.pdf'), (2024, 'LC550ALP000IV.pdf'), (2024, 'LC550GLP000EV.pdf'),
    (2025, 'LC550ALP000EV.pdf'), (2025, 'LC550ALP000IV.pdf'),
]
ORDINALS = ['Pirma', 'Antra', 'Trečia', 'Ketvirta', 'Penkta']   # first .. fifth task, as printed
HEAD = re.compile(r'^(Pirma|Antra|Trečia|Ketvirta|Penkta) užduot')
LABEL = re.compile(r'(Reading Comprehension|Léamhthuiscint|Question|Ceist) (\d)\b')
FURNITURE_TOP, FURNITURE_BOTTOM = 0.06, 0.90   # running header band / footer band (exam name, page number)


def norm(text):
    return unicodedata.normalize('NFC', text.replace('\xa0', ' ')).strip()


def lines(page):
    h = page.rect.height
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            text = norm(''.join(span['text'] for span in line['spans']))
            if text:
                yield text, line['bbox'][1] / h, line['bbox'][3] / h


def labels(doc):
    """number -> the paper's own name for it, from the instruction page (page 3)."""
    found = {}
    page = ' '.join(text for text, _, _ in lines(doc[2]))   # a label can wrap ("Question" / "5 (a)")
    for name, k in LABEL.findall(page):
        found.setdefault(int(k), f'{name} {k}')
    return found


def anchors(year, fileid):
    doc = fitz.open(os.path.join(CORPUS, str(year), fileid))
    heads = []
    for i in range(3, len(doc)):
        for text, y0, _ in lines(doc[i]):
            m = HEAD.match(text)
            if m:
                heads.append((ORDINALS.index(m.group(1)) + 1, i + 1, y0))
    if [k for k, _, _ in heads] != [1, 2, 3, 4, 5]:
        raise SystemExit(f'{year} {fileid}: printed task headings read as {heads}')
    named = labels(doc)
    if sorted(named) != [1, 2, 3, 4, 5]:
        raise SystemExit(f'{year} {fileid}: instruction page names {named}')
    # The last task has no next heading: its crop ends at its last printed line (the lined
    # writing pages after it carry no text), within three pages of its start.
    k5, p5, _ = heads[-1]
    end_p, end_y = p5, None
    for p in range(p5, min(len(doc) - 1, p5 + 3) + 1):
        body = [y1 for text, y0, y1 in lines(doc[p - 1]) if FURNITURE_TOP < y0 < FURNITURE_BOTTOM]
        if not body:
            break          # the first page of writing lines: the task's print has ended
        end_p, end_y = p, max(body)
    q = []
    for k, page, y in heads:
        row = {'n': str(k), 'label': named[k], 'pP': page, 'pY': [round(y, 4), 1],
               'region': [{'p': 1}], 'mode': 'pagejump', 'conf': 0.5}
        if k == k5:
            row['endP'], row['endY'] = end_p, round(min(1.0, end_y + 0.01), 4)
        q.append(row)
    return {'v': 1, 'paperFileid': fileid, 'schemeFileid': '', 'component': '000', 'band': [1, 1],
            'copyright': '© State Examinations Commission', 'paperOnly': 1, 'q': q}


def main():
    check = '--check' in sys.argv
    stale = []
    for year, fileid in PAPERS:
        text = json.dumps(anchors(year, fileid), ensure_ascii=False, indent=1) + '\n'
        path = os.path.join(OUT, str(year), f'{fileid}.json')
        if check:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
                stale.append(path)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)
        print(year, fileid, [(r['n'], r['label'], r['pP'], r['pY'][0]) for r in json.loads(text)['q']])
    if stale:
        raise SystemExit(f'stale or missing: {stale}')


if __name__ == '__main__':
    main()
