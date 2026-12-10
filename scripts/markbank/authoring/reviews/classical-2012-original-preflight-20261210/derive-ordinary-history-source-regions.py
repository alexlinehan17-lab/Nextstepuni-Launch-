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
contract_file = ROOT / 'ordinary-history-source-contracts.json'
contracts = json.loads(contract_file.read_text())
supplement = json.loads((ROOT / 'ordinary-general-guidance.json').read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda text: re.sub(r'\s+', '', text)
documents = {}
for source in supplement['sources']:
    path = pathlib.Path(source['path'])
    assert sha(path) == source['sha256']
    documents['paper' if '/exampapers/' in str(path) else 'scheme'] = fitz.open(path)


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
        crop_top = top  # Original font box; omit padding that previously admitted neighbouring descenders.
        crop_bottom = min(bottom + 1.5, min(below) - .05 if below else page.rect.height)
        assert crop_top <= top and crop_bottom >= bottom
        # Ordinary roman labels begin left of the Higher paper's 30pt margin.
        # Contain the complete original row, including separate labels/tariffs.
        # Text-line rectangles include trailing spaces, sometimes outside the
        # page. Word rectangles bound the actual printed labels/text/tariffs.
        own_words = [fitz.Rect(word[:4]) for word in page.get_text('words')
                     if any(word[1] >= row['rect'].y0 - .01 and word[3] <= row['rect'].y1 + .01 for row in found)]
        assert own_words
        crop_left = max(0, min(30, min(word.x0 for word in own_words) - 1.5))
        crop_right = min(page.rect.width, max(page.rect.width - 25, max(word.x1 for word in own_words) + 1.5))
        rect = fitz.Rect(crop_left, crop_top, crop_right, crop_bottom)
        assert all(rect.contains(word) for word in own_words), (label, 'own printed word clipped')
        included = [row for row in actual if row['rect'].y0 >= rect.y0 and row['rect'].y1 <= rect.y1]
        expected = {id(row) for row in found}
        assert all(id(row) in expected for row in included), (label, 'unrequested neighbouring line',
                                                             [row['text'] for row in included if id(row) not in expected])
        region = normalize(number, rect, page)
        result.append({'label': label, 'kind': kind, 'region': region,
                       'expectedText': '\n'.join(wanted), 'originalRows': [row['text'] for row in included],
                       'wholeOwnTextMatched': True, 'wholeOwnTextBoxContained': True, 'neighbouringLinesExcluded': True,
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
        assert extracted in [text + suffix for suffix in [',', '.', '?']], (text, extracted)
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
        for index, required in enumerate(context['required']):
            anchor = next(line['text'] for line in parent['question']['lines'] if required in line['text'])
            paper.append(fragment(required, key + '-necessary-context-' + str(index + 1), number, anchor))
    paper += regions_for('paper', contract['printedQuestionWithMark'], key + '-question')
    scheme = regions_for('scheme', contract['scheme'], key + '-scheme')
    if contract.get('additionalSchemeContext'):
        scheme += regions_for('scheme', contract['additionalSchemeContext'], key + '-see-above-guidance')
    output.append({'sourceKey': key, 'paper': paper, 'scheme': scheme})

general = regions_for('scheme', supplement['generalScheme'], 'general-marking-guidance')
result = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'TEXT_AND_GEOMETRY_PREPARATION_ONLY_CROPS_NOT_YET_VIEWED',
          'sourceContractSha256': sha(contract_file), 'generalSupplementSha256': sha(ROOT / 'ordinary-general-guidance.json'), 'scriptSha256': sha(pathlib.Path(__file__)),
          'coordinates': 'Normalized x0,y0,x1,y1 endpoints, physical PDF pages one-based.',
          'tasks': output, 'generalScheme': general,
          'counts': {'tasks': len(output), 'paperRegions': sum(len(c['paper']) for c in output),
                     'schemeRegions': sum(len(c['scheme']) for c in output), 'generalRegions': len(general)},
          'remaining': 'Render and inspect every actual crop and bind source material to current approved reader. No product files changed.'}
result['supersedesRegionsSha256'] = sha(ROOT / 'ordinary-history-source-regions-prepared.json')
result['correction'] = 'Contain complete own PDF text boxes horizontally, restoring clipped left roman-label opening parentheses. Source text and vertical boundaries unchanged.'
path = ROOT / 'ordinary-history-source-regions-corrected.json'
assert not path.exists(), 'Preserve prior region receipts'
path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'sha256': sha(path), **result['counts']}, indent=2))
