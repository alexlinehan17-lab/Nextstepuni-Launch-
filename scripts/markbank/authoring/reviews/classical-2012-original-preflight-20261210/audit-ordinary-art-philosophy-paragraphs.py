#!/usr/bin/env python3
"""Read original PDF line geometry for every frozen Ordinary art/philosophy guidance block."""
import hashlib
import json
import pathlib
import re
import fitz

root = pathlib.Path(__file__).resolve().parent
pdf = pathlib.Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus/markingschemes/2012/LC008GLP000EV.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest() == '51dc1493d071405fce23c8465bd659bef2153ee94128828626d9e3278564667d'
doc = fitz.open(pdf)
norm = lambda text: re.sub(r'\s+', '', text)

def rows(page):
    lines = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            text = ''.join(span['text'] for span in line['spans']).strip()
            if text:
                lines.append((fitz.Rect(line['bbox']), text))
    result = []
    for rect, text in sorted(lines, key=lambda item: (item[0].y0, item[0].x0)):
        if result and abs(result[-1]['top'] - rect.y0) < 2:
            result[-1]['parts'].append((rect, text))
        else:
            result.append({'top': rect.y0, 'parts': [(rect, text)]})
    for row in result:
        parts = sorted(row['parts'], key=lambda item: item[0].x0)
        row['text'] = ' '.join(text for _, text in parts)
        row['rect'] = fitz.Rect(min(r.x0 for r, _ in parts), min(r.y0 for r, _ in parts),
                                max(r.x1 for r, _ in parts), max(r.y1 for r, _ in parts))
    return result


def inspect(block, label):
    candidates = []
    for number in block['physicalPages']:
        actual = rows(doc[number-1])
        wanted = [line['text'] for line in block['lines'] if line['page'] == number and line['text']]
        found = [actual[start:start+len(wanted)] for start in range(len(actual)-len(wanted)+1)
                 if all(norm(line) in norm(row['text']) for line, row in zip(wanted, actual[start:start+len(wanted)]))]
        assert len(found) == 1, (label, number, len(found))
        for index in range(1, len(found[0])):
            before, after = found[0][index-1:index+1]
            gap = after['rect'].y0 - before['rect'].y1
            provided = [line for line in block['lines'] if line['page'] == number and line['text']][index]['blankBefore']
            if gap > 4 or provided:
                candidates.append({'label': label, 'page': number, 'precedingLine': wanted[index-1],
                    'newParagraphLine': wanted[index], 'serializedBlankBefore': provided, 'blankGapPdfPoints': round(gap, 4),
                    'precedingBBox': list(before['rect']), 'nextBBox': list(after['rect'])})
    return candidates

inputs = ['ordinary-art-philosophy-source-contracts.json', 'ordinary-general-guidance.json']
results = []
data = json.loads((root / inputs[0]).read_text())
for row in data['contracts']:
    results += inspect(row['scheme'], row['sourceKey'])
general = json.loads((root / inputs[1]).read_text())
results += inspect(general['generalScheme'], 'generalScheme')
receipt = {'status': 'ORIGINAL_GEOMETRY_CANDIDATES_FOR_REVIEW_NOT_AUTOMATIC_ACCEPTANCE',
           'inputs': {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in inputs},
           'guidanceBlocksChecked': 34, 'generalIntroductionChecked': True,
           'pageBoundaries': 'No paragraph break is inferred solely because a paragraph crosses a physical PDF page.',
           'candidates': results}
path = root/'ordinary-art-philosophy-guidance-paragraph-geometry.json'
assert not path.exists()
path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+'\n')
for row in results:
    print(row['label'], 'p'+str(row['page']), row['blankGapPdfPoints'], 'blank='+str(row['serializedBlankBefore']), repr(row['newParagraphLine']))
