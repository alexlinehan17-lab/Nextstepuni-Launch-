"""Apply the reviewed Classical audit repairs and refuse unrelated input drift."""
import copy
import json
from pathlib import Path

REVIEW = (Path(__file__).parent / 'reviews/classical-corrections-20261130'
          / 'audit-four/corrections.json')


def apply_audit_corrections(cards):
    result = copy.deepcopy(cards)
    for record in json.loads(REVIEW.read_text(encoding='utf-8'))['cards']:
        before, after = record['before'], record['after']
        for field in ('id', 'conceptId', 'subjectId', 'level', 'year', 'section', 'questionRef', 'topicId', 'totalMarks'):
            if before[field] != after[field]:
                raise ValueError(f"{record['id']}: protected identity/total changed")
        matches = [i for i, card in enumerate(result) if card['id'] == record['id']]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {record['id']}; found {len(matches)}")
        index = matches[0]
        current = {key: value for key, value in result[index].items() if key != 'coversAsks'}
        if current not in (before, after):
            raise ValueError(f"{record['id']}: audit correction needs review after input drift")
        coverage = result[index].get('coversAsks')
        result[index] = copy.deepcopy(after)
        if coverage is not None:
            result[index]['coversAsks'] = coverage
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    cards = json.loads(args.manifest.read_text(encoding='utf-8'))
    corrected = apply_audit_corrections(cards)
    if corrected != cards:
        args.manifest.write_text(json.dumps(corrected, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
