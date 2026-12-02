"""Restore inspected source paragraph boundaries without changing any source word."""
import copy
import json
from pathlib import Path

REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
          / 'paragraphs/source-paragraphs.json')
FOLLOWUP_REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
                   / 'paragraph-followup-20261202/source-paragraphs.json')


def restore_source_paragraphs(cards):
    result = copy.deepcopy(cards)
    records = (json.loads(REVIEW.read_text())['records']
               + json.loads(FOLLOWUP_REVIEW.read_text())['records'])
    if len({record['id'] for record in records}) != len(records):
        raise ValueError('Duplicate reviewed paragraph identity')
    for record in records:
        if record['before'].split() != record['after'].split():
            raise ValueError(f"{record['id']}: paragraph proposal changes words")
        matches = [card for card in result if card['id'] == record['id']]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {record['id']}")
        card = matches[0]
        if any(card.get(k) != v for k, v in record['identity'].items()):
            raise ValueError(f"{record['id']}: source identity drift")
        if card.get('stem') not in [record['before'], record['after']]:
            raise ValueError(f"{record['id']}: unreviewed stem drift")
        card['stem'] = record['after']
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    before = json.loads(args.manifest.read_text())
    after = restore_source_paragraphs(before)
    if after != before:
        args.manifest.write_text(json.dumps(after, ensure_ascii=False, indent=1) + '\n')
