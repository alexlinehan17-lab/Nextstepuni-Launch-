"""Apply visually checked Classical Studies corrections without changing IDs.

This guards the legacy parser's output and can patch the committed authored
manifest without regenerating (and overwriting) unrelated manual corrections.
"""
import copy
import json
from pathlib import Path

REVIEW = Path(__file__).parent / 'reviews/classical-corrections-20261130/correction.json'


def apply_source_corrections(cards):
    review = json.loads(REVIEW.read_text(encoding='utf-8'))
    before, after = review['before'], review['after']
    identity = ('id', 'subjectId', 'level', 'year', 'section', 'topicId',
                'conceptId', 'questionRef', 'questionText', 'sourceMaterial')
    if any(before[key] != after[key] for key in identity):
        raise ValueError('Reviewed correction changed a preserved identity/source field')
    matches = [i for i, card in enumerate(cards) if card['id'] == review['id']]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {review['id']}; found {len(matches)}")
    index = matches[0]
    current = {key: value for key, value in cards[index].items() if key != 'coversAsks'}
    # The uncapped reader now supplies the reviewed complete passage before
    # the separate four-mark correction is applied. All other fields must
    # still match the original reviewed object exactly.
    complete_source_before = dict(before, stem=after['stem'])
    if current not in (before, complete_source_before, after):
        raise ValueError(f"{review['id']}: source correction needs review after input drift")
    result = copy.deepcopy(cards)
    result[index].update(copy.deepcopy(after))
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    cards = json.loads(args.manifest.read_text(encoding='utf-8'))
    corrected = apply_source_corrections(cards)
    if corrected != cards:
        args.manifest.write_text(json.dumps(corrected, ensure_ascii=False, indent=1) + '\n',
                                 encoding='utf-8')
