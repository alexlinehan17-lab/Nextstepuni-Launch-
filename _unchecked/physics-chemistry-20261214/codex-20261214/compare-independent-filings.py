"""Validate delivered readings, prepare Pass C differences, and export only settled choices.

No production writes. Usage: python3 compare-independent-filings.py pr6|pr7|deferred
"""
import hashlib
import json
import sys
from pathlib import Path

D = Path(__file__).parent / 'independent-filings'
batch = sys.argv[1]
assert batch in ('pr6', 'pr7', 'deferred')
if '--linked-deferred' in sys.argv:
    assert batch == 'deferred'
    D = D / 'deferred-linked'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, value: p.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
source = D / f'{batch}-second-reading-input.json'
packet = read(source)
summary = read(D / 'audit-summary.json')[batch]
assert sha(source) == summary['inputSha256'], 'The assigned input changed'
assert sha(D / f'{batch}-first-reading.json') == summary['firstReadingSha256'], 'The first reading changed after assignment'
assert sha(D / f'{batch}-evidence-audit.json') == summary['evidenceAuditSha256'], 'The evidence classification changed'
first = read(D / f'{batch}-first-reading.json')
cards = {c['id']: c for c in packet['cards']}
assert len(cards) == len(packet['cards']) == summary['secondReadingRequired']
allowed = set(packet['allowedHeadings'])

def validate(p, ids):
    result = read(p)
    assert set(result) == set(ids), {'missing': sorted(set(ids)-result.keys()), 'extra': sorted(result.keys()-set(ids))}
    for cid, v in result.items():
        assert isinstance(v.get('headings'), list) and 1 <= len(v['headings']) <= 2, (cid, 'heading count')
        assert len(set(v['headings'])) == len(v['headings']) and set(v['headings']) <= allowed, cid
        assert isinstance(v.get('reason'), str) and 1 <= len(v['reason'].split()) <= 12, (cid, 'reason')
        assert isinstance(v.get('reader'), str) and v['reader'].strip(), (cid, 'reader identity')
        assert isinstance(v.get('evidence'), list), (cid, 'source evidence list')
        for e in v['evidence']:
            assert isinstance(e, dict) and 'path' in e and 'sha256' in e, (cid, e)
            assert sha(Path(e['path'])) == e['sha256'], (cid, 'changed source evidence', e)
    return result

second_path = D / f'{batch}-second-reading.json'
if not second_path.exists():
    print(json.dumps({'batch': batch, 'status': 'Independent second reading not delivered', 'required': len(cards)}))
    raise SystemExit(2)
second = validate(second_path, cards)
agreed = {cid: {'headings': v['headings'], 'how': 'r2', 'reason': v['reason']}
          for cid, v in second.items() if set(v['headings']) == set(first[cid]['headings'])}
disputed = {cid: {'first': first[cid], 'second': second[cid]} for cid in cards if cid not in agreed}
comparison = {'batch': batch, 'inputSha256': sha(source),
              'firstSha256': sha(D / f'{batch}-first-reading.json'), 'secondSha256': sha(second_path),
              'agreed': agreed, 'disagreements': disputed, 'status': 'Awaiting third readings' if disputed else 'All required readings agree'}
write(D / f'{batch}-comparison.json', comparison)
third_path = D / f'{batch}-third-reading.json'
if disputed:
    third_input = {k: v for k, v in packet.items() if k != 'cards'}
    third_input['instructions'] = ('Pass C under CARD-STANDARD section 9 and standard-model/stage1/READING.md. '
        'The source owner and any second reader for these cards are ineligible. Decide from each own ask and answer. '
        'Two prior choices are supplied as Pass C permits; either or a third choice is allowed. Return every exact ID '
        'with headings (one; two only when the own answer needs both), reason (1-12 words), truthful reader identity, '
        'and evidence (actually viewed local paths with SHA256). Write ' + batch + '-third-reading.json beside this packet. '
        'No source/deck/filing/release edit, helper or SEC request. Check the shared assignment before starting.')
    third_input['cards'] = [dict(cards[cid], twoReadings={'first': first[cid]['headings'], 'second': second[cid]['headings']})
                            for cid in sorted(disputed)]
    third_input['parentInputSha256'] = sha(source)
    third_input['secondReadingSha256'] = sha(second_path)
    dest = D / f'{batch}-third-reading-input.json'
    if dest.exists():
        assert read(dest) == third_input, 'Do not replace an assigned third-reader input'
    else:
        write(dest, third_input)
    if not third_path.exists():
        print(json.dumps({'batch': batch, 'agreed': len(agreed), 'thirdRequired': len(disputed),
                          'thirdInputSha256': sha(dest), 'status': 'Third-reader packet ready; no production changes'}))
        raise SystemExit(3)
    third = validate(third_path, disputed)
    for cid, v in third.items():
        assert v['reader'] != second[cid]['reader'], (cid, 'Same second and third reader')
        agreed[cid] = {'headings': v['headings'], 'how': 'r3', 'reason': v['reason']}
assert set(agreed) == set(cards)
receipt = {'batch': batch, 'status': 'All required independent filing readings settled; integration still required',
           'inputSha256': sha(source), 'secondSha256': sha(second_path),
           'thirdSha256': sha(third_path) if disputed else None,
           'settledByMatchingEvidence': summary['settledByMatchingEvidence'],
           'decisions': agreed}
write(D / f'{batch}-settled-filings.json', receipt)
print(json.dumps({'batch': batch, 'independentlySettled': len(agreed), 'thirdDecisions': len(disputed), 'status': receipt['status']}))
