"""Restore source passages checked against the original Classical Studies pages."""
import copy
import json
from pathlib import Path

REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
          / 'full-stems/full-stems.json')


def restore_source_stems(cards):
    review = json.loads(REVIEW.read_text(encoding='utf-8'))
    audit_path = REVIEW.parent.parent / 'audit-four/corrections.json'
    audit_after = {r['id']: r['after'] for r in json.loads(
        audit_path.read_text(encoding='utf-8'))['cards']}
    result = copy.deepcopy(cards)
    for record in review['cards']:
        matches = [card for card in result if card['id'] == record['id']]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {record['id']}; found {len(matches)}")
        card = matches[0]
        # A later source review adds the previous part to Q10(b)'s complete
        # passage and moves its response labels to the assessment components.
        # Accept only the complete reviewed object, never arbitrary new text.
        if {k: v for k, v in card.items() if k != 'coversAsks'} == audit_after.get(card['id']):
            continue
        if any(card.get(key) != value for key, value in record['identity'].items()):
            raise ValueError(f"{record['id']}: source identity changed; review the passage again")
        if card.get('stem') not in (record['beforeStem'], record['readerStem'],
                                   record['afterStem']):
            raise ValueError(f"{record['id']}: source passage changed; review before replacing")
        card['stem'] = record['afterStem']
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    cards = json.loads(args.manifest.read_text(encoding='utf-8'))
    restored = restore_source_stems(cards)
    if restored != cards:
        args.manifest.write_text(json.dumps(restored, ensure_ascii=False, indent=1) + '\n',
                                 encoding='utf-8')
