"""Keep disjoint excerpts from the same original line in one masked strip."""
import copy
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
load = lambda name: json.loads((ROOT / name).read_text())
base_name = 'source-fragment-scale-successor17-20261211.json'
assert sha(ROOT / base_name) == '073298e61e2a741e03a7d3f68863b680bd952c862e76c3434200c64510056802'
base = load(base_name)
initial = {row['id']: row for row in load('source-fragment-scale-inventory-20261211.json')['affectedCards']}
targets = {'clas-2012-ol-t5iib', 'clas-2012-ol-t6ic', 'clas-2012-ol-t3ivb'}
proofs, outputs = [], {}
for name in ['ordinary-literature-whole18-cards-proposal-scale17-v1.json', 'ordinary-history-art-whole31-cards-proposal-scale17-v1.json']:
    assert sha(ROOT / name) == base['outputBindings'][name]
    previous = load(name)
    current = copy.deepcopy(previous)
    for before, after in zip(previous, current):
        if before['id'] not in targets:
            assert before == after
            continue
        regions = before['sourceMaterial']['regions']
        assert len(regions) == 3
        assert regions[0]['p'] == regions[1]['p']
        assert regions[0]['r'] == regions[1]['r']
        original = initial[before['id']]['regions'][:2]
        a, b = [entry['r'] for entry in original]
        left, top, right, bottom = regions[0]['r']
        assert a[1] == b[1] == top and a[3] == b[3] == bottom
        assert left <= a[0] < a[2] < b[0] < b[2] <= right
        holes = [[left, top, a[0], bottom], [a[2], top, b[0], bottom], [b[2], top, right, bottom]]
        holes = [hole for hole in holes if hole[2] > hole[0]]
        merged = {'p': regions[0]['p'], 'r': regions[0]['r'], 'h': holes}
        expected_ink_area = ((a[2] - a[0]) + (b[2] - b[0])) * (bottom - top)
        assert abs((right-left)*(bottom-top) - sum((h[2]-h[0])*(h[3]-h[1]) for h in holes) - expected_ink_area) < 1e-12
        after['sourceMaterial']['regions'] = [merged, regions[2]]
        restored = copy.deepcopy(after)
        restored['sourceMaterial']['regions'] = regions
        assert restored == before
        proofs.append({'id': before['id'], 'priorTwoRegions': regions[:2], 'retainedOriginalRectangles': original,
                       'replacementSingleLine': merged, 'ownQuestionRegionUnchanged': regions[2],
                       'proof': 'Two disjoint visible intervals on the same original printed line; complement masks preserve their union exactly, including their original relative position and intervening blanked gap.'})
    output = name.replace('-v1.json', '-v2.json')
    path = ROOT / output
    assert not path.exists()
    path.write_text(json.dumps(current, ensure_ascii=False, indent=2) + '\n')
    outputs[output] = sha(path)
assert {proof['id'] for proof in proofs} == targets
receipt = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'status': 'PREPARED_SOURCE_ONLY_SAME_LINE_SUCCESSOR_REQUIRES_INDEPENDENT_AND_ACTUAL_UI',
           'priorSourceHead': 'a995e39fcb2e57c1a28e9c4ba30ebb3ac2d56b13',
           'scale17BaseReceiptSha256': sha(ROOT / base_name), 'changes': proofs,
           'unchangedCardsRelativeToScale17': 59,
           'finalProposalBindings': {'higher-existing-shapes13-cards-proposal-scale17-v1.json': base['outputBindings']['higher-existing-shapes13-cards-proposal-scale17-v1.json'], **outputs},
           'preparationScriptSha256': sha(Path(__file__)),
           'preserved': 'All17 corrected common spans and original visible pixels; all wording, marks, guidance, identities, own questions, inline illustrations and filings. Only the3same-line pairs are consolidated.',
           'sharedProductEdit': False, 'localRenderOrAppBuild': False, 'productImported': False,
           'sourceIndependentAcceptancePending': True, 'freshActualUiRequired': True, 'releaseAccepted': False}
p = ROOT / 'source-fragment-scale-same-line-v2-20261211.json'
assert not p.exists()
p.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'changedCards': 3, 'outputs': outputs, 'receiptSha256': sha(p)}))
