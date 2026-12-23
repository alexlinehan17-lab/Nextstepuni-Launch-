#!/usr/bin/env python3
"""Keep Mandarin writing questions complete and distinguish Atlas from legacy ids.

Usage: python3 scripts/markbank/authoring/man_atlas_sources.py 2025 2026
The older Ordinary answer maps call printed Q6 "5". Keep those full-paper
identities; publish a separate printed-question map for the Topic Atlas.
"""
import argparse
import copy
import json
from pathlib import Path
import re

from man_more import Docs, _grid
from man_paper import FURNITURE
import man_text

ROOT = Path(__file__).resolve().parents[3]


def rows(d, which):
    out = []
    for number in range(1, d.pages(which) + 1):
        page = d.doc(which)[number - 1]
        sitting = (d.year, d.level) if which == 'written' else None
        for row in man_text.page_rows(page, sitting, number,
                                      ignore_actualtext=which == 'scheme' and (d.year, d.level) == (2023, 'hl')):
            text = ' '.join(g[2] for g in row['groups'])
            if text and not FURNITURE.match(text):
                out.append({**row, 'text': text, 'page': number})
    return out


def scheme_region(d, question):
    printed = rows(d, 'scheme')
    starts = [i for i, row in enumerate(printed) if re.match(rf'^Questions? {question}\b', row['text'])]
    assert len(starts) == 1, (d.year, question, starts)
    start = starts[0]
    if question == 5:
        if start and printed[start - 1]['text'].startswith('WRITING'):
            start -= 1
        end = next(i for i in range(start + 1, len(printed)) if re.match(r'^Question 6\b', printed[i]['text']))
        selected = printed[start:end]
    else:
        last_page = max(_grid(d)[1])
        # 2024 Ordinary starts listening below the writing grid on the same
        # page. A page boundary alone would include unrelated answers.
        end = next((i for i in range(start + 1, len(printed))
                    if re.search(r'LISTENING\s+COMPREHENSION', printed[i]['text'], re.I)), len(printed))
        selected = [r for r in printed[start:end] if r['page'] <= last_page]
    regions = []
    for number in sorted({r['page'] for r in selected}):
        page = d.doc('scheme')[number - 1]
        part = [r for r in selected if r['page'] == number]
        top = max(0, min(r['y'] for r in part) - 13)
        bottom = min(page.rect.height, max(r['y'] for r in part) + 13)
        for table in page.find_tables(strategy='lines').tables:
            if top <= table.bbox[1] <= bottom:
                bottom = max(bottom, min(page.rect.height, table.bbox[3] + 4))
        regions.append({'p': number, 'r': [0, round(top / page.rect.height, 6), 1, round(bottom / page.rect.height, 6)]})
    return regions


def build(year, level, cards):
    d = Docs(year, level)
    fileid = Path(d.paths['written']).resolve().name
    path = ROOT / 'public/paper-anchors' / str(year) / (fileid + '.json')
    if path.exists():
        anchors = json.loads(path.read_text())
    else:
        heads = {}
        for row in rows(d, 'written'):
            if row['page'] < (4 if level == 'hl' else 3):
                continue
            match = re.match(r'^Question ([1-6])\b', row['text'])
            if match:
                n = match[1]
            elif year == 2024 and level == 'ol' and row['text'].startswith('Section B'):
                n = '5'  # The instruction page numbers this otherwise headless task.
            else:
                continue
            assert n not in heads, (year, level, n)
            height = d.doc('written')[row['page'] - 1].rect.height
            heads[n] = {'n': n, 'pP': row['page'], 'pY': [round((row['y'] - 13) / height, 4), 1],
                        'region': [{'p': 1}], 'mode': 'pagejump', 'conf': .5}
        assert set(heads) == set('123456'), (year, level, heads)
        anchors = {'v': 1, 'paperFileid': fileid, 'schemeFileid': '', 'component': '000', 'band': [1, 1],
                   'copyright': '© State Examinations Commission', 'paperOnly': 1, 'q': [heads[n] for n in '123456']}
    for q in (5, 6):
        parts = [c for c in cards if c['year'] == year and c['level'] == {'hl':'higher','ol':'ordinary'}[level]
                 and c['section'] == 'B' and f' Q{q}(' in c['questionRef']]
        assert parts, (year, level, q)
        regions = [r for c in parts for r in c['sourceMaterial']['regions']]
        final_page = max(r['p'] for r in regions)
        row = next(r for r in anchors['q'] if r['n'] == str(q))
        if q == 5:
            section = next((r for r in rows(d, 'written')
                            if r['page'] == row['pP'] and re.match(r'^Section B\b', r['text'])), None)
            if section:
                height = d.doc('written')[row['pP'] - 1].rect.height
                row['pY'][0] = min(row['pY'][0], round(max(0, section['y'] - 13) / height, 4))
        row.update(endP=final_page, endY=max(r['r'][3] for r in regions if r['p'] == final_page))
        if level == 'ol' and q == 6:
            # The last blank writing grid can start below the final prompt's
            # text crop. The whole-question reader retains that response grid.
            page = d.doc('written')[final_page - 1]
            bottoms = [min(1, (t.bbox[3] + 4) / page.rect.height)
                       for t in page.find_tables(strategy='lines').tables]
            # Some blank character grids are filled thin rectangles, which
            # find_tables does not recognise as lines (2023 Ordinary p13).
            rules = [drawing['rect'] for drawing in page.get_drawings()
                     if min(drawing['rect'].width, drawing['rect'].height) < 1
                     and max(drawing['rect'].width, drawing['rect'].height) >= 10
                     and drawing['rect'].y1 < page.rect.height * .92]
            bottoms.extend((r.y1 + 4) / page.rect.height for r in rules)
            row['endY'] = round(max([row['endY'], *bottoms]), 6)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(anchors, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n')
    legacy_path = ROOT / 'scripts/paper-trail/answers' / str(year) / (fileid + '.json')
    if level != 'ol' or not legacy_path.exists():
        return None
    legacy = json.loads(legacy_path.read_text())
    fifth = next((q for q in legacy['q'] if q['n'] == '5'), None)
    if not fifth or fifth.get('label') != 'Writing · Q6':
        return None
    topic = copy.deepcopy(legacy)
    topic['q'] = [q for q in topic['q'] if q['n'] in '1234']
    assert len(topic['q']) == 4
    for n in (5, 6):
        q = copy.deepcopy(next(q for q in anchors['q'] if q['n'] == str(n)))
        q.update(label=f'Writing · Q{n}', mode='crop', conf=1.0, region=scheme_region(d, n))
        topic['q'].append(q)
    assert topic['q'][:4] == legacy['q'][:4]
    out = ROOT / 'public/paper-topic-answers' / str(year) / (fileid + '.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(topic, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n')
    return f'mandarin-chinese|{year}|{fileid}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('years', type=int, nargs='+')
    args = parser.parse_args()
    cards = json.loads((ROOT / 'scripts/markbank/authored/mandarin-chinese.json').read_text())
    for year in sorted(set(args.years)):
        for level in ('hl', 'ol'):
            override = build(year, level, cards)
            print(year, level, 'complete writing anchors;', override or 'no legacy numbering conflict')


if __name__ == '__main__':
    main()
