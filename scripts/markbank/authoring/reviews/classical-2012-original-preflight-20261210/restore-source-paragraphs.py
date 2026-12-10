#!/usr/bin/env python3
"""Create explicit v2 source successors; retain all v1 evidence unchanged."""
import copy
import datetime
import hashlib
import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
normalize = lambda text: re.sub(r'\s+', ' ', text).strip()
geometry_path = root / 'higher-guidance-paragraph-geometry.json'
geometry = json.loads(geometry_path.read_text())
assert geometry['guidanceBlocksChecked'] == 82 and geometry['generalIntroductionChecked']
assert len(geometry['candidates']) == 29
assert all(x['blankGapPdfPoints'] > 10 for x in geometry['candidates'])
by_label = {}
for row in geometry['candidates']:
    by_label.setdefault(row['label'], []).append(row)


def restore(block, label):
    previous = copy.deepcopy(block)
    lines = block['lines']
    assert block['text'] == '\n'.join(x['text'] for x in lines)
    breaks = []
    for row in by_label.get(label, []):
        matches = [i for i, line in enumerate(lines) if line['page'] == row['page']
                   and line['text'] == row['newParagraphLine']]
        assert len(matches) == 1 and matches[0] > 0, (label, row)
        index = matches[0]
        assert lines[index-1]['page'] == row['page']
        assert lines[index-1]['text'] == row['precedingLine']
        breaks.append({'lineIndex': index, 'page': row['page'], 'anchor': row['newParagraphLine'],
                       'blankGapPdfPoints': row['blankGapPdfPoints']})
    indexes = {x['lineIndex'] for x in breaks}
    block['text'] = ''.join(('' if i == 0 else '\n\n' if i in indexes else '\n') + line['text']
                            for i, line in enumerate(lines))
    assert normalize(block['text']) == normalize(previous['text'])
    if breaks:
        block['textSha256'] = hashlib.sha256(block['text'].encode()).hexdigest()
        block['paragraphBreaksBefore'] = breaks
    return breaks


bindings = []
corrected = {}
for name, original_sha in geometry['inputs'].items():
    source = root / name
    assert sha(source) == original_sha
    old = json.loads(source.read_text())
    new = copy.deepcopy(old)
    changed = []
    for row in new['contracts']:
        breaks = restore(row['scheme'], row['sourceKey'])
        if breaks:
            changed.append({'sourceKey': row['sourceKey'], 'breaks': breaks})
    general = restore(new['generalScheme'], 'generalScheme')
    new['paragraphRevision'] = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'previousSourceContractsSha256': original_sha, 'geometrySha256': sha(geometry_path),
        'scope': 'Restore verified original blank paragraph separators only. No normalized words, marks, context, task boundaries or source-region coordinates change. No automatic break at a physical page continuation.',
        'ownGuidanceChanged': changed, 'generalIntroductionBreaks': len(general),
        'independentSuccessorAcceptance': False}
    target = root / name.replace('.json', '-v2.json')
    assert not target.exists()
    target.write_text(json.dumps(new, ensure_ascii=False, indent=2)+'\n')
    corrected[name] = new
    bindings.append({'input': name, 'inputSha256': original_sha, 'output': target.name,
                     'outputSha256': sha(target), 'changedOwnTasks': [x['sourceKey'] for x in changed],
                     'ownBlankSeparatorsRestored': sum(len(x['breaks']) for x in changed),
                     'generalBlankSeparatorsRestored': len(general)})

proposal_path = root / 'history-cards-source-proposal.json'
assert sha(proposal_path) == 'eb0749504a73981dd0d0d61bd73049ba20d85495333afffe3114d54a064dd247'
old_cards = json.loads(proposal_path.read_text())
new_cards = copy.deepcopy(old_cards)
contracts = {x['sourceKey']: x for x in corrected['higher-history-source-contracts.json']['contracts']}
changed_cards = []
for before, after in zip(old_cards, new_cards):
    key = after['id'].removeprefix('clas-2012-hl-')
    guide = re.sub(r'^\([a-c]\)\s*', '', contracts[key]['scheme']['text'])
    assert normalize(guide) == normalize(before['rows'][0]['verbatim'])
    assert guide.split('\n')[0] == before['rows'][0]['verbatim'].split('\n')[0]
    after['rows'][0]['verbatim'] = guide
    if before != after:
        expected = copy.deepcopy(before)
        expected['rows'][0]['verbatim'] = guide
        assert after == expected
        changed_cards.append(after['id'])
assert all(before['sourceMaterial'] == after['sourceMaterial'] and
           before['additionalSourceMaterials'] == after['additionalSourceMaterials']
           for before, after in zip(old_cards, new_cards))
target = root / 'history-cards-source-proposal-v2.json'
assert not target.exists()
target.write_text(json.dumps(new_cards, ensure_ascii=False, indent=2)+'\n')
reference_ids = [card['id'] for card in old_cards if card.get('answerPresentation') == 'reference']
receipt = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status': 'PARAGRAPH_ONLY_SUCCESSORS_AWAIT_INDEPENDENT_EXACT_COMPARISON',
    'geometry': {'path': geometry_path.name, 'sha256': sha(geometry_path), 'blocksChecked': 82,
                 'candidateGapsReviewed': 29, 'rangePdfPoints': [10.2079, 24.0093]},
    'contracts': bindings,
    'proposal': {'input': proposal_path.name, 'inputSha256': sha(proposal_path),
                'output': target.name, 'outputSha256': sha(target), 'changedCards': changed_cards},
    'preservation': {'all29NormalizedGuidanceWordsAndOrderUnchanged': True,
                    'all29WholeObjectsUnchangedExceptGuideBlankSeparators': True,
                    'allQuestionStemMarkAllocationFilingAndSourceRegionFieldsUnchanged': True,
                    'allFirstLinesUsedBySharedRecognizerUnchanged': True},
    'priorThreeReferenceAcceptance': {'wordAndMarkSemanticsUnchangedForAllThree': True,
        'byteIdenticalIds': [x for x in reference_ids if x not in changed_cards],
        'blankSeparatorOnlyIds': [x for x in reference_ids if x in changed_cards],
        'scope': 'Existing acceptance remains bound to v1. The two v2 reference guides gaining original heading/body spacing require exact successor comparison; no source words or score changed.'},
    'cropRebinding': {'scope': 'All original region coordinates, selected lines and full original PDF render pixels are unchanged. Existing actual crop receipts bind v1; this receipt explicitly links v2 whitespace-only text to those same regions. No new render or visual app acceptance is claimed.',
        'historyRegionsSha256': sha(root/'higher-history-source-regions-prepared.json'),
        'historyActualReviewSha256': sha(root/'higher-history-actual-crop-review.json'),
        'literatureCorrectedRegionsSha256': sha(root/'higher-literature-source-regions-corrected.json'),
        'literatureActualReviewSha256': sha(root/'higher-literature-actual-crop-review.json'),
        'artPreparedRegionsSha256': sha(root/'higher-art-philosophy-source-regions-prepared.json')},
    'productChanges': 0, 'scriptSha256': sha(pathlib.Path(__file__)),
    'limitations': 'No shared-code, app data, runtime, control or release acceptance. V1 files remain byte-for-byte unchanged. Art/philosophy own guidance has no detected blank separator; only its full general-introduction transcript gains its original paragraphs.'}
out = root/'source-paragraph-correction-20261210.json'
assert not out.exists()
out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({'receiptSha256': sha(out), 'contracts': bindings,
                  'proposalSha256': sha(target), 'changedHistoryCards': len(changed_cards),
                  'references': receipt['priorThreeReferenceAcceptance']}, ensure_ascii=False))
