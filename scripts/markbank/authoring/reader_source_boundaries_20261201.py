"""Two source-reviewed reader bindings for the #442 release.

No question, answer or scoring edits. Each replacement is guarded against the
complete original sourceMaterial object and the exact inspected source PDF.
"""
import copy
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = Path(__file__).parent / 'reviews/three-faults-reader-20261201/source-reader-boundaries.json'
FIXES = {item['id']: item for item in json.loads(MANIFEST.read_text())['fixes']}


def apply_to_card(card):
    fix = FIXES.get(card['id'])
    if not fix:
        return False
    source = ROOT / 'paper-trail-corpus' / fix['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == fix['sha256'], f"Source changed: {source}"
    if card['sourceMaterial'] == fix['authoredAfter']:
        return False
    assert card['sourceMaterial'] == fix['authoredBefore'], f"Reader binding drifted: {card['id']}"
    card['sourceMaterial'] = copy.deepcopy(fix['authoredAfter'])
    return True


if __name__ == '__main__':
    # Japanese's canonical source generator applies the same guarded helper.
    # German keeps its existing authored packet; update only the reviewed task.
    path = ROOT / 'scripts/markbank/authored/german.json'
    cards = json.loads(path.read_text())
    selected = [card for card in cards if card['id'] == 'de-2014-ol-at-b']
    assert len(selected) == 1
    # Exercise the actual German source generator as well as the authored
    # replacement. Its expected alias points to this exact verified PDF.
    fix = FIXES['de-2014-ol-at-b']
    source = ROOT / 'paper-trail-corpus' / fix['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == fix['sha256']
    alias = ROOT / 'examiner-reports/german/papers/2014-ol-000-paper.pdf'
    alias.parent.mkdir(parents=True, exist_ok=True)
    if not alias.exists():
        shutil.copyfile(source, alias)
    assert hashlib.sha256(alias.read_bytes()).hexdigest() == fix['sha256']
    import de_all
    import de_writing
    generated = next(card for card in de_writing.cards(
        2014, 'ol', de_all.card_id, de_all.question_ref, de_all.concept_for)
        if card['id'] == fix['id'])
    assert generated['sourceMaterial'] == fix['authoredAfter']
    if apply_to_card(selected[0]):
        path.write_text(json.dumps(cards, ensure_ascii=False, indent=1) + '\n')
    print('German option(b) reader binding verified against the inspected paper.')
