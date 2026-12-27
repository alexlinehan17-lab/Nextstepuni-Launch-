"""Keep language and selection instructions with their own printed tasks."""
import json
import re
from pathlib import Path

_RULES = json.loads(Path(__file__).with_name('eu-answer-rules.json').read_text(encoding='utf-8'))
_HALF = ' The scheme awards half marks for an answer given in the wrong language.'
_ENGLISH = ('The examination prints this question in English and it is '
            'answered in English or in Irish, not in ')
_POLISH = 'The examination prints this question in Polish and it is answered in POLISH.'


def _example(row):
    # The answer text and the descriptor share a single, whole-response price.
    # The note previously buried the answer under a long list of descriptors.
    note = row['contextNote']
    m = re.search(r'(?: The scheme prints| Its points for this task)?, as examples, not a checklist: “', note)
    if not m:
        return
    example, *trailing = re.split(r'”\. (?=(?:It |The ))', note[m.end():], maxsplit=1)
    example = example.removesuffix('”.')
    label = note[:m.start()].strip()
    if label.endswith('”'):
        label += '.'
    row['contextNote'] = '\n'.join([label, 'The scheme gives examples.', row['verbatim'], *trailing])
    row['verbatim'] = example


def _tick(card, rule):
    # A tick has no answer language. A note may also identify a particular
    # statement in a multi-row table. Preserve each such label.
    if rule.get('question'):
        card['questionText'] = rule['question']
    for row in card['rows']:
        text = row.get('contextNote', '')
        if 'The examination prints this question' not in text or _HALF not in text:
            continue
        label = text.split('The examination prints this question', 1)[0].strip().removesuffix(':')
        note = '\n'.join(filter(None, (label, rule.get('instruction'))))
        if note:
            row['contextNote'] = note
        else:
            del row['contextNote']


def _medals(row):
    # Year, place and medal are one line. The paper asks for two medals.
    # A six-item menu allowed six details about four different medals.
    if 'group' not in row:
        return
    options = row.pop('group')['options']
    assert len(options) == 12
    lines = [' '.join(options[i:i + 3]) for i in range(0, 12, 3)]
    instruction = '6 marks: 6 x 1 marks\nAny two lines'
    row.update(kind='criterion', marks=6, permittedMarks=list(range(7)),
               verbatim='\n'.join(lines),
               contextNote=instruction + '\n' + row['contextNote'].split(' The scheme prices the table')[0])


def apply_rules(cards):
    for card in cards:
        uid = card['id']
        if not card.get('rows'):
            continue
        if uid in _RULES['ticks']:
            _tick(card, _RULES['ticks'][uid])
            continue
        first = card['rows'][0]
        if uid in _RULES['examples']:
            _example(first)
        if uid == 'por-2022-ol-a-3-g':
            _medals(first)
        if uid == 'por-2015-hl-ii-1':
            # Printed page number in the middle of a sentence continued on p4.
            first['verbatim'] = first['verbatim'].replace(' 2\x03 \x03 \x03 ', ' ')
        if uid in ('pl-2019-hl-i-6-b', 'pl-2025-ol-a-3-g-iii'):
            first['contextNote'] = first['contextNote'].replace(_ENGLISH + 'Polish.', _POLISH)
        if (uid.startswith('pl-') and card['year'] < 2022
                or uid.startswith('por-') and card['year'] < 2022 and card['year'] != 2020):
            # These 23 schemes do not print the later wrong-language penalty.
            for row in card['rows']:
                if 'contextNote' in row:
                    row['contextNote'] = row['contextNote'].replace(_HALF, '')
    return cards
