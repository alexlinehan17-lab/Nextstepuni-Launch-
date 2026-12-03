"""Apply three source-reviewed analytical allocations, preserving every other field."""
import copy
import json
from pathlib import Path

REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
          / 'analytical-scoring/corrections.json')


def restore_analytical_scoring(cards):
    result = copy.deepcopy(cards)
    for record in json.loads(REVIEW.read_text())['records']:
        matches = [card for card in result if card['id'] == record['id']]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {record['id']}")
        card = matches[0]
        reviewed = {key: value for key, value in card.items() if key != 'coversAsks'}
        if reviewed not in [record['before'], record['after']]:
            raise ValueError(f"{record['id']}: unreviewed source/scoring drift")
        covers = {'coversAsks': card['coversAsks']} if 'coversAsks' in card else {}
        card.clear()
        card.update(copy.deepcopy(record['after']))
        card.update(covers)
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    before = json.loads(args.manifest.read_text())
    after = restore_analytical_scoring(before)
    if after != before:
        args.manifest.write_text(json.dumps(after, ensure_ascii=False, indent=1) + '\n')
