#!/usr/bin/env python3
"""Check english_printed.py against the live English cards. Usage: check_against_cards.py <repo tree>

Reads every paper in the tree's english-paper-inventory.json from print, then compares the printed parts with the
published cards plus the declared identical printings (english-printed-duplicates.json). Changes nothing.
Result on 14 December 2026: 80 papers, 3,160 printed parts, 3,105 cards, 55 declared identical printings, no
printed part without a card, no card that is not printed, no reference or mark missing.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import english_printed as ep  # noqa: E402

ep.ROOT = os.path.abspath(sys.argv[1])
R = ep.ROOT + '/'
papers = ep.printed_papers()
cards = {}
for level in ('higher', 'ordinary'):
    for card in json.load(open(R + f'components/MarkBank/cards/english/published-{level}.json'))['cards']:
        cards[card['id']] = card['questionRef']
dups = json.load(open(R + 'scripts/markbank/authored/english-printed-duplicates.json'))['duplicates']
printed = {part['id']: part['questionRef'] for paper in papers for part in paper['parts']}
print('papers', len(papers), 'unread', [paper['id'] for paper in papers if paper.get('error')])
print('printed parts', len(printed), '| cards', len(cards), '| declared identical printings', len(dups))
print('printed, with no card and not a declared identical printing:', sorted(set(printed) - set(cards) - set(dups)))
print('cards not read from print:', sorted(set(cards) - set(printed)))
print('declared identical printings not read from print:', sorted(set(dups) - set(printed)))
print('references that differ:', [k for k in cards if k in printed and printed[k] != cards[k]])
print('identical printing whose canonical card is not live:', [d for d, e in dups.items() if e['canonical'] not in cards])
print('parts with no marks read:', [part['id'] for paper in papers for part in paper['parts'] if part['marks'] is None])
