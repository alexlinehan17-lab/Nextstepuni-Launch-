#!/usr/bin/env python3
"""Derive own-task regions from the frozen source text, without rendering/building.

Output is preparation, not visual acceptance. Coordinates are normalized endpoints
(x0,y0,x1,y1), matching the production reader, not x/y/width/height.
"""
import datetime
import hashlib
import json
import pathlib
import re

import fitz

ROOT = pathlib.Path(__file__).resolve().parent
contract_file = ROOT / 'higher-art-philosophy-source-contracts.json'
contracts = json.loads(contract_file.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda text: re.sub(r'\s+', '', text)
documents = {}
for source in contracts['sources']:
    path = pathlib.Path(source['path'])
    assert sha(path) == source['sha256']
    documents['picture' if 'LC008ALP004EV' in str(path) else ('paper' if '/exampapers/' in str(path) else 'scheme')] = fitz.open(path)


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


def normalize(page_number, rect, page):
    assert 0 <= rect.x0 < rect.x1 <= page.rect.width
    assert 0 <= rect.y0 < rect.y1 <= page.rect.height
    return {'p': page_number, 'x0': rect.x0 / page.rect.width, 'y0': rect.y0 / page.rect.height,
            'x1': rect.x1 / page.rect.width, 'y1': rect.y1 / page.rect.height}


def regions_for(kind, block, label):
    result = []
    for number in block['physicalPages']:
        page = documents[kind][number - 1]
        actual = rows(page)
        wanted = [line['text'] for line in block['lines'] if line['page'] == number and line['text']]
        # A tariff heading can repeat on this page. Match the complete ordered
        # source block rather than selecting the first copy of that heading.
        candidates = [actual[start:start+len(wanted)] for start in range(len(actual)-len(wanted)+1)
                      if all(norm(line) in norm(row['text'])
                             for line, row in zip(wanted, actual[start:start+len(wanted)]))]
        assert len(candidates) == 1, (label, kind, number, 'complete-block matches', len(candidates), wanted)
        found = candidates[0]
        assert found
        top, bottom = min(row['rect'].y0 for row in found), max(row['rect'].y1 for row in found)
        # Full line width retains the original labels and marks, which may be
        # separate PDF text blocks. The vertical boundary excludes neighbouring asks.
        above = [row['rect'].y1 for row in actual if row['rect'].y1 <= top and row not in found]
        below = [row['rect'].y0 for row in actual if row['rect'].y0 >= bottom and row not in found]
        crop_top = max(top - 1.5, max(above) + .05 if above else 0)
        crop_bottom = min(bottom + 1.5, min(below) - .05 if below else page.rect.height)
        assert crop_top <= top and crop_bottom >= bottom
        rect = fitz.Rect(30, crop_top, page.rect.width - 25, crop_bottom)
        included = [row for row in actual if row['rect'].y0 >= rect.y0 and row['rect'].y1 <= rect.y1]
        expected = {id(row) for row in found}
        assert all(id(row) in expected for row in included), (label, 'unrequested neighbouring line',
                                                             [row['text'] for row in included if id(row) not in expected])
        region = normalize(number, rect, page)
        result.append({'label': label, 'kind': kind, 'region': region,
                       'expectedText': '\n'.join(wanted), 'originalRows': [row['text'] for row in included],
                       'wholeOwnTextMatched': True, 'neighbouringLinesExcluded': True,
                       'actuallyViewedAsCrop': False})
    return result


def fragment(text, label, number, anchor=None):
    page = documents['paper'][number - 1]
    matches = page.search_for(text)
    if anchor:
        enclosing = page.search_for(anchor)
        assert len(enclosing) == 1, (anchor, enclosing)
        matches = [rect for rect in matches if enclosing[0].contains(rect)]
    assert len(matches) == 1, (text, matches)
    rect = matches[0]
    rect = fitz.Rect(rect.x0 - .2, rect.y0 - .2, rect.x1 + .2, rect.y1 + .2)
    extracted = page.get_textbox(rect).strip()
    if norm(extracted) != norm(text):
        # Preserve a directly adjacent printed punctuation mark in full instead
        # of clipping it, without admitting any sibling command or marks.
        assert extracted in [text + suffix for suffix in [',', '.']], (text, extracted)
        padded = page.search_for(extracted)
        if anchor:
            padded = [r for r in padded if enclosing[0].contains(r)]
        assert len(padded) == 1, (extracted, padded)
        rect = fitz.Rect(padded[0].x0 - .2, padded[0].y0 - .2, padded[0].x1 + .2, padded[0].y1 + .2)
        assert page.get_textbox(rect).strip() == extracted
    return {'label': label, 'kind': 'paper', 'region': normalize(number, rect, page),
            'expectedText': extracted, 'requiredNeutralContext': text, 'originalRows': [extracted], 'wholeOwnTextMatched': True,
            'neighbouringLinesExcluded': True, 'actuallyViewedAsCrop': False,
            'scope': 'Only necessary neutral source context; no sibling command or marks.'}


figure_path = ROOT / 'higher-art-figure-boundary-preflight.json'
figures = json.loads(figure_path.read_text())
assert set(figures['figures']) == set('ABCDEFGH')

def picture_region(letter, key):
    info = figures['figures'][letter]
    page = documents['picture'][info['page']-1]
    rect = fitz.Rect(info['rectPdfPoints'])
    inside = [image for image in page.get_image_info() if rect.contains(fitz.Rect(image['bbox']))]
    assert len(inside) == 1, (letter, 'complete own embedded image count', len(inside))
    for other in page.get_image_info():
        if other not in inside:
            assert not rect.intersects(fitz.Rect(other['bbox'])), (letter, 'neighbouring illustration')
    if letter == 'E':
        text = page.get_textbox(rect)
        assert len(re.findall(r'\ba\b', text)) == 2 and re.search(r'\bk\b', text), text
    return {'label': key + '-photograph-' + letter, 'kind': 'picture',
            'sourceFileid': 'LC008ALP004EV', 'region': normalize(info['page'], rect, page),
            'expectedText': 'Complete original Photograph ' + letter + ' and all internal labels.',
            'requiredFigure': letter, 'originalImageBounds': list(inside[0]['bbox']),
            'wholeEmbeddedImageContained': True, 'neighbouringImagesExcluded': True,
            'actuallyViewedAsCrop': False, 'note': info['note'],
            'publishedCredit': figures['credits']['A-D' if letter in 'ABCD' else 'E-H']}

output = []
for contract in contracts['contracts']:
    key = contract['sourceKey']
    paper = []
    if contract['sharedStem']:
        paper += regions_for('paper', contract['sharedStem'], key + '-shared-stem')
    if contract['additionalContext']:
        context = contract['additionalContext']
        parent = next(c for c in contracts['contracts'] if c['sourceKey'] == context['from'])
        number = parent['question']['physicalPages'][0]
        anchor = next(line['text'] for line in parent['question']['lines'] if context['required'] in line['text'])
        paper.append(fragment(context['required'], key + '-necessary-context', number, anchor))
    paper += regions_for('paper', contract['printedQuestionWithMark'], key + '-question')
    scheme = regions_for('scheme', contract['scheme'], key + '-scheme')
    if contract.get('additionalSchemeContext'):
        scheme += regions_for('scheme', contract['additionalSchemeContext'], key + '-see-above-guidance')
    picture = [picture_region(contract['requiredPaperXFigure'], key)] if contract['requiredPaperXFigure'] else []
    output.append({'sourceKey': key, 'paper': paper, 'scheme': scheme, 'picture': picture})

general = regions_for('scheme', contracts['generalScheme'], 'general-marking-guidance')
result = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'TEXT_AND_GEOMETRY_PREPARATION_ONLY_CROPS_NOT_YET_VIEWED',
          'sourceContractSha256': sha(contract_file), 'figurePreflightSha256': sha(figure_path), 'scriptSha256': sha(pathlib.Path(__file__)),
          'coordinates': 'Normalized x0,y0,x1,y1 endpoints, physical PDF pages one-based.',
          'tasks': output, 'generalScheme': general,
          'counts': {'tasks': len(output), 'paperRegions': sum(len(c['paper']) for c in output),
                     'schemeRegions': sum(len(c['scheme']) for c in output), 'generalRegions': len(general), 'pictureRegions': sum(len(c['picture']) for c in output)},
          'remaining': 'Render and inspect every actual crop and bind source material to current approved reader. No product files changed.'}
path = ROOT / 'higher-art-philosophy-source-regions-prepared.json'
assert not path.exists(), 'Preserve prior region receipts'
path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'sha256': sha(path), **result['counts']}, indent=2))
