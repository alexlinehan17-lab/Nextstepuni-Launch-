"""Apply reviewed Classical scoring only after the source reader has finished.

This module is not connected to clt_all until the shared source contract lands.
The catalog binds each complete reader card before replacing scoring fields.
Questions, context, photographs and identities cannot be changed by an overlay.
"""
import copy
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCORING_FIELDS = frozenset(['kind', 'rows', 'rubric', 'tariffModel', 'answerPresentation'])


def fingerprint(card):
    encoded = json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(encoded).hexdigest()


def apply_scoring_patch(card, contract):
    """Fail closed if any source metadata or guidance changed since review."""
    if fingerprint(card) != contract['readerSha256']:
        raise ValueError(f'{card["id"]}: reviewed reader output changed')
    patch = contract['scoring']
    if not patch or set(patch) - SCORING_FIELDS:
        raise ValueError(f'{card["id"]}: contract may replace scoring fields only')
    output = {key: copy.deepcopy(value) for key, value in card.items() if key not in SCORING_FIELDS}
    output.update(copy.deepcopy(patch))
    return output


def apply_reviewed_contracts(cards, year, level):
    catalog = json.loads((HERE / 'clt_scoring_contracts.json').read_text())
    prefix = f'clas-{year}-{level}-'
    contracts = {cid: entry for cid, entry in catalog['cards'].items() if cid.startswith(prefix)}
    if not contracts:
        return cards
    found = {card['id'] for card in cards}
    if set(contracts) - found:
        raise ValueError(f'Missing reviewed Classical source cards: {sorted(set(contracts) - found)}')
    output = [apply_scoring_patch(card, contracts[card['id']]) if card['id'] in contracts else card
              for card in cards]
    reviewed = [card for card in output if card['id'] in contracts]
    check = subprocess.run(['node', str(HERE / 'clt_contractcheck.mjs')],
                           input=json.dumps(reviewed), text=True, capture_output=True, cwd=ROOT)
    if check.returncode:
        raise ValueError('Classical scoring source gate refused the overlay: ' + check.stderr.strip())
    return output
