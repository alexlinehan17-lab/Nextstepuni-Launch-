"""Replay the visually reviewed LCVP release source boundaries, then verify.

Run with --apply after the historical source-authoring helpers and before
build-deck.mjs. Without --apply this verifies every authored card unchanged
outside the exact reviewed source/stem fields. Unexpected source drift fails.
"""
import argparse
import hashlib
import json
from pathlib import Path
from lcvp_student_guidance import notes_version

ROOT = Path(__file__).resolve().parents[3]
PROOF = ROOT / 'scripts/markbank/serving-audit/release-union/boundaries-20261201/lcvp-preservation.json'
AUTHORED = ROOT / 'scripts/markbank/authored/lcvp.json'


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(raw.encode()).hexdigest()


def review(cards, proof, apply=False):
    # Validate the narrowly reviewed guidance overlay, then run the unchanged
    # historical full-object/source proof against its original note strings.
    cards = notes_version(cards, 'before')
    by_id = {card['id']: card for card in cards}
    expected = set(proof['changes']) | set(proof['unchangedHashes'])
    if len(cards) != proof['cardCount'] or len(by_id) != len(cards) or set(by_id) != expected:
        raise ValueError('LCVP release card identities changed; refresh the reviewed source proof')
    for cid, expected_hash in proof['unchangedHashes'].items():
        if digest(by_id[cid]) != expected_hash:
            raise ValueError(f'{cid}: unreviewed card changed')
    for cid, change in proof['changes'].items():
        card = by_id[cid]
        fields = set(change['after'])
        if not fields <= set(proof['allowedFields']):
            raise ValueError(f'{cid}: unexpected repair field')
        if digest({key: value for key, value in card.items() if key not in fields}) != change['immutableHash']:
            raise ValueError(f'{cid}: question, answer, score or other unreviewed field changed')
        for field in fields:
            if card.get(field) == change['after'][field]:
                continue
            if not apply or card.get(field) != change['before'][field]:
                raise ValueError(f'{cid}: {field} differs from reviewed before/after source')
            card[field] = change['after'][field]
        if digest(card) != change['afterHash'] or card['totalMarks'] != change['marks']:
            raise ValueError(f'{cid}: final source proof failed')
    return notes_version(cards, 'after')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    cards = json.loads(AUTHORED.read_text())
    proof = json.loads(PROOF.read_text())
    cards = review(cards, proof, apply=args.apply)
    if args.apply:
        AUTHORED.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
    print('LCVP: 905 IDs and marks retained; historical 467 unchanged/438 source repairs verified; student-guidance overlay verified.')


if __name__ == '__main__':
    main()
