#!/usr/bin/env python3
"""Prepare bounded source-only successors; no product edit or PDF rendering."""
import copy
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORPUS = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus/exampapers/2012')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
load = lambda name: json.loads((ROOT / name).read_text())
inputs = {
    'higher-existing-shapes13-cards-proposal-context-v3.json': '1a6b2ae1b88048fd5c1f43be805830eed9396038ac5ab2f2727adb0e7da43c0a',
    'ordinary-literature-whole18-cards-proposal.json': '0a448f4d610669eddf246cdd47960b0c9d555bd79e4f3b63d52f21c9fd6f9195',
    'ordinary-history-art-whole31-cards-proposal.json': 'cdddad4126f97135191f09158590e02eba45a3bda8138afab3d4215c4f554b1d',
}
outputs = {
    'higher-existing-shapes13-cards-proposal-context-v3.json': 'higher-existing-shapes13-cards-proposal-scale17-v1.json',
    'ordinary-literature-whole18-cards-proposal.json': 'ordinary-literature-whole18-cards-proposal-scale17-v1.json',
    'ordinary-history-art-whole31-cards-proposal.json': 'ordinary-history-art-whole31-cards-proposal-scale17-v1.json',
}
originals = {
    'LC008ALP000EV': 'e46a9384a817c928f4ed7ab6b5beb1ab49da937a5632d5dcd129980716335b55',
    'LC008GLP000EV': '259ba704998431fb09e453a43c23774e06c816f9ef61d58c1b34f2df24c37531',
}
for fileid, expected in originals.items():
    assert sha(CORPUS / (fileid + '.pdf')) == expected
finding = 'source-fragment-scale-inventory-20261211.json'
assert sha(ROOT / finding) == 'c662ea3eb80b22f533417667f1f0c680db4543ebdd7c6aba29bc85330cc0f60d'
inventory = load(finding)['affectedCards']
affected = {row['id']: row for row in inventory}
assert len(affected) == 17
changes, prepared, unchanged = [], {}, 0
for name, expected in inputs.items():
    assert sha(ROOT / name) == expected, name
    old = load(name)
    new = copy.deepcopy(old)
    for before, after in zip(old, new):
        if before['id'] not in affected:
            assert before == after
            unchanged += 1
            continue
        regions = before['sourceMaterial']['regions']
        assert regions == affected[before['id']]['regions']
        assert len({region['p'] for region in regions}) == 1
        assert all(not region.get('h') for region in regions)
        left = min(region['r'][0] for region in regions)
        right = max(region['r'][2] for region in regions)
        changed_regions = []
        for i, original in enumerate(regions):
            x0, y0, x1, y1 = original['r']
            assert 0 <= left <= x0 < x1 <= right <= 1
            assert 0 <= y0 < y1 <= 1
            updated = copy.deepcopy(original)
            updated['r'] = [left, y0, right, y1]
            holes = []
            if left < x0:
                holes.append([left, y0, x0, y1])
            if x1 < right:
                holes.append([x1, y0, right, y1])
            if holes:
                updated['h'] = holes
            # The complement of disjoint full-height boundary masks is exactly
            # the previously accepted source rectangle, with no sibling ink.
            visible_left = holes[0][2] if holes and holes[0][0] == left and holes[0][2] == x0 else left
            visible_right = holes[-1][0] if holes and holes[-1][2] == right and holes[-1][0] == x1 else right
            assert [visible_left, y0, visible_right, y1] == original['r']
            assert abs((right-left)*(y1-y0) - sum((h[2]-h[0])*(h[3]-h[1]) for h in holes) - (x1-x0)*(y1-y0)) < 1e-12
            after['sourceMaterial']['regions'][i] = updated
            if updated != original:
                changed_regions.append({'index': i, 'retainedOriginalRectangle': original, 'replacement': updated})
        restored = copy.deepcopy(after)
        restored['sourceMaterial']['regions'] = regions
        assert restored == before
        assert all(abs((region['r'][2]-region['r'][0])-(right-left)) < 1e-12 for region in after['sourceMaterial']['regions'])
        changes.append({'id': before['id'], 'input': name, 'output': outputs[name],
                        'sourceFileid': before['sourceMaterial']['sourceFileid'],
                        'originalPdfSha256': originals[before['sourceMaterial']['sourceFileid']],
                        'commonHorizontalSpan': [left, right], 'regions': changed_regions})
    prepared[outputs[name]] = (json.dumps(new, ensure_ascii=False, indent=2) + '\n').encode()
assert len(changes) == 17 and unchanged == 45
assert sum(len(c['regions']) for c in changes) == 21
for name, body in prepared.items():
    path = ROOT / name
    assert not path.exists()
    path.write_bytes(body)
receipt = {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status': 'PREPARED_SOURCE_ONLY_SCALE_SUCCESSOR_REQUIRES_INDEPENDENT_AND_ACTUAL_UI',
    'priorSourceHead': '820fcf3802951b89df69790d43aaece297a221ec',
    'findingSha256': sha(ROOT / finding),
    'inputBindings': inputs,
    'originalPdfBindings': originals,
    'outputBindings': {name: hashlib.sha256(body).hexdigest() for name, body in prepared.items()},
    'preparationScriptSha256': sha(Path(__file__)),
    'changedCards': changes,
    'otherWholeCardsExactlyPreserved': unchanged,
    'filingsAndAllOtherFilesUnchanged': True,
    'geometryProof': 'Each visible rectangle after the existing h boundary masks is exactly the original rectangle. All regions on each changed printed-question source use a common horizontal span. No sibling content or marks are exposed.',
    'preserved': 'Every question, stem, row, published total, guidance, source file, page, visible original rectangle, inline illustration, identity, topic, and all filings. Previously corrected T9ivc remains exact.',
    'sharedProductEdit': False,
    'localRenderOrAppBuild': False,
    'productImported': False,
    'sourceIndependentAcceptancePending': True,
    'freshActualUiRequired': True,
    'releaseAccepted': False,
}
path = ROOT / 'source-fragment-scale-successor17-20261211.json'
assert not path.exists()
path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'changedCards': len(changes), 'changedRegions': sum(len(c['regions']) for c in changes), 'unchangedCards': unchanged, 'outputs': receipt['outputBindings'], 'receiptSha256': sha(path)}))
