#!/usr/bin/env python3
"""Index original issues against an exact-commit served-card snapshot.

This deliberately does not turn historical proposal reviews or matching IDs into
current-card sign-offs. Source and rendered verification are separate work.
"""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--snapshot', type=Path, required=True)
parser.add_argument('--commit', required=True)
parser.add_argument('--review-root', type=Path, required=True)
args = parser.parse_args()
audit = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text())
cards = read(args.snapshot)
by_id = {card['id']: card for card in cards}
issues = read(audit / 'issues.json')
prior = read(args.review_root / 'dist/handoff/verified-cases.json')
changed = set(read(audit / 'changed-card-ids.json'))
assert len(issues) == 203
examples = sorted({cid for issue in issues for cid in issue['example_ids']})
assert len(examples) == 211
assert set(examples) <= by_id.keys(), 'Original example missing from current export'
ledger_path = audit / 'issue-resolution-ledger.json'
existing = {item['id']: item for item in read(ledger_path)['issues']} if ledger_path.exists() else {}

def fingerprint(card):
    return hashlib.sha256(json.dumps(card, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

records = []
for issue in issues:
    item = dict(id=issue['id'], subject=issue['subject'], title=issue['title'], categories=issue['categories'],
                status='review_pending', examples=[], evidence=[], remaining='Verify current served behavior against the original paper and marking scheme; historical proposal findings are review leads only.')
    for cid in issue['example_ids']:
        card = by_id[cid]
        item['examples'].append(dict(cardId=cid, snapshotFingerprint=fingerprint(card),
            individualRepairRecorded=cid in changed,
            priorFindings=[dict(status=p['status'], finding=p.get('finding'), sourcePages=p.get('pdf_pages', p.get('source_pages')),
                                scope=p.get('verification_scope')) for p in prior if p.get('card_id') == cid]))
    # Never overwrite a later human/source-backed disposition on regeneration.
    if item['id'] in existing:
        for field in ['status', 'evidence', 'remaining']:
            item[field] = existing[item['id']][field]
    records.append(item)
output = dict(scope='All 203 original issues, covering 211 distinct examples. Candidate categories remain broader than these examples.',
    snapshot=dict(commit=args.commit, cards=len(cards), sha256=hashlib.sha256(args.snapshot.read_bytes()).hexdigest(),
                  fingerprintRule='SHA-256 of compact, sorted-key JSON with Unicode preserved, including _subject and _level.'),
    historicalEvidence='NextStepUni-MarkBank-Second-Opinion-20261130/dist/handoff/verified-cases.json',
    statusRule='Only explicit evidence-backed dispositions resolve an issue. A prior proposal finding, individual repair, candidate match or passing structural test does not resolve all of its categories.', issues=records)
ledger_path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
print(f'Indexed {len(records)} issues / {len(examples)} distinct current examples; preserved existing dispositions.')
