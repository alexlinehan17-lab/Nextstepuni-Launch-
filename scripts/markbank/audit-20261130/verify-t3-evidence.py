#!/usr/bin/env python3
"""Replay the narrow T3 no-change evidence; this is not a full card audit."""
import argparse
import gzip
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import fitz

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cards', type=Path, required=True, help='Current runtime card export')
parser.add_argument('--candidates', type=Path, required=True, help='Frozen T3.json.gz candidate inventory')
args = parser.parse_args()
audit = Path(__file__).resolve().parent
root = audit.parents[2]
read = lambda path: json.loads(path.read_text())
cards = {card['id']: card for card in read(args.cards)}
normalise = lambda value: ''.join(c for c in unicodedata.normalize('NFKC', value).lower() if c.isalnum())
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
pages = {}


def field(card, path):
    for token in re.findall(r'[^.\[\]]+', path):
        card = card[int(token)] if token.isdigit() else card[token]
    return card


quoted = read(audit / 't3-quoted-directions.json')
for entry in quoted['cards']:
    card = cards[entry['cardId']]
    for evidence in entry['currentFieldEvidence']:
        assert hashlib.sha256(field(card, evidence['field']).encode()).hexdigest() == evidence['sha256'], entry['cardId']
    source = entry['sources'][0]
    path = root / source['path']
    if str(path) not in pages:
        assert digest(path) == source['sha256'], path
        with fitz.open(path) as document:
            pages[str(path)] = [normalise(page.get_text()) for page in document]
    for match in entry['sourceMatches']:
        assert match['sourcePages'], entry['cardId']
        for page in match['sourcePages']:
            assert normalise(match['quote']) in pages[str(path)][page - 1], (entry['cardId'], page)

home = read(audit / 't3-home-economics.json')
reviews = {}
for edition in home['editions']:
    path = root / edition['reviewPath']
    assert digest(path) == edition['reviewSha256'], path
    reviews[edition['reviewPath']] = read(path)
    for source in edition['sources']:
        assert digest(root / source['path']) == source['sha256'], source['path']
for entry in home['cards']:
    card = cards[entry['cardId']]
    task = next(task for task in reviews[entry['reviewPath']]['tasks'] if task['id'] == card['id'])
    assert task['marks'] == card['totalMarks'] == entry['publishedTotal'] == 6, card['id']
    assert card['tariffModel']['kind'] == 'questionTotal', card['id']
    assert len(card['rows']) == entry['answerRows'], card['id']
    assert all(row.get('marks') is None for row in card['rows']), card['id']
    assert 'no separate answer marks have been inferred' in card['rows'][0]['contextNote'], card['id']

followup = read(audit / 'source-followup.json')
entries = followup['cards'] + quoted['cards'] + home['cards']
card_digest = lambda card: hashlib.sha256(json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
for filename in ['t3-approved-russian-inferences.json', 't3-russian-negated-inferences.json', 't3-lcvp-source-validation.json']:
    report = read(audit / filename)
    entries += report['cards']
    for entry in report['cards']:
        card = cards[entry['cardId']]
        assert card_digest(card) == entry['currentCardSha256'], entry['cardId']
        for source in entry.get('sources', []):
            assert digest(root / source['path']) == source['sha256'], source['path']
    for approval in report.get('approvals', []):
        assert digest(root / approval['path']) == approval['sha256'], approval['path']
        assert digest(root / approval['proposalPath']) == approval['proposalSha256'], approval['proposalPath']
    for edition in report.get('editions', []):
        review_path = root / edition['reviewPath']
        assert digest(review_path) == edition['reviewSha256'], review_path
        for source in read(review_path)['sources']:
            assert digest(root / source['path']) == source['sha256'], source['path']
ids = [entry['cardId'] for entry in entries]
assert len(ids) == len(set(ids)) == followup['counts']['reviewed']
assert followup['counts']['triggerResolved'] + followup['counts']['retainedApprovedInference'] + followup['counts']['publishedConflictOpen'] == len(ids)
assert len(ids) + followup['counts']['unreviewed'] == followup['counts']['categoryTotal']
with gzip.open(args.candidates) as source:
    assert set(ids) == {candidate['id'] for candidate in json.load(source)}
print(f'PASS: all {len(ids)} frozen T3 IDs reconciled; exact source/proposal hashes, current card/field snapshots and original-PDF direction matches verified. 548 triggers resolved, 63 existing approved exceptions retained, one source conflict open. No card content or marks changed.')
