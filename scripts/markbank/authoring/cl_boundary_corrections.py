"""Apply inspected question boundaries while preserving every unrelated field."""
import copy
import json
from pathlib import Path

REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
          / 'question-boundaries/corrections.json')


def apply_boundary_corrections(cards):
    result = copy.deepcopy(cards)
    for record in json.loads(REVIEW.read_text())['cards']:
        matches = [card for card in result if card['id'] == record['id']]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {record['id']}; got {len(matches)}")
        card = matches[0]
        for field in ('id', 'year', 'level', 'questionRef', 'topicId'):
            if card[field] != record['before'][field]:
                raise ValueError(f"{card['id']}: source identity drifted")
        # Five pre-existing manual scoring differences remain in cl_all's
        # output. This source-only overlay must never overwrite those fields.
        for field in record['changedFields']:
            if card.get(field) not in (record['before'].get(field), record['after'].get(field)):
                raise ValueError(f"{card['id']}: unreviewed {field} drift")
            card[field] = copy.deepcopy(record['after'][field])
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    before = json.loads(args.manifest.read_text())
    after = apply_boundary_corrections(before)
    if after != before:
        args.manifest.write_text(json.dumps(after, ensure_ascii=False, indent=1) + '\n')
