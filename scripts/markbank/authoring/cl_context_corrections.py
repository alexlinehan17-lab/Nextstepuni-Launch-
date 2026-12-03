"""Remove a source passage attached to the wrong Classical Studies question."""
import copy
import json
from pathlib import Path

REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
          / 'crito-context/correction.json')


def apply_context_corrections(cards):
    review = json.loads(REVIEW.read_text(encoding='utf-8'))
    before, after = review['before'], review['after']
    unchanged = lambda card: {k: v for k, v in card.items()
                              if k not in ('stem', 'sourceMaterial')}
    if unchanged(before) != unchanged(after) or 'stem' in after:
        raise ValueError('Context correction changed question identity or scoring')
    source_identity = lambda source: {k: v for k, v in source.items()
                                     if k not in ('kind', 'label', 'title', 'presentationNote')}
    if source_identity(before['sourceMaterial']) != source_identity(after['sourceMaterial']):
        raise ValueError('Context correction changed the original document binding')
    matches = [i for i, card in enumerate(cards) if card['id'] == review['id']]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {review['id']}; found {len(matches)}")
    index = matches[0]
    current = {k: v for k, v in cards[index].items() if k != 'coversAsks'}
    if current not in (before, after):
        raise ValueError(f"{review['id']}: context correction needs review after input drift")
    result = copy.deepcopy(cards)
    result[index] = copy.deepcopy(after)
    if 'coversAsks' in cards[index]:
        result[index]['coversAsks'] = cards[index]['coversAsks']
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    cards = json.loads(args.manifest.read_text(encoding='utf-8'))
    corrected = apply_context_corrections(cards)
    if corrected != cards:
        args.manifest.write_text(json.dumps(corrected, ensure_ascii=False, indent=1) + '\n',
                                 encoding='utf-8')
