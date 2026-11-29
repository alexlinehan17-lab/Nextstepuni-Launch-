#!/usr/bin/env python3
"""Lithuanian English-answer questions: the scheme's printed marking lines, added to the cards they govern
(languages-q3 lane, 29 Nov 2026; fault from the card-faults pass, coordinator ruling 29 Nov).

    python3 scripts/markbank/authoring/lt_english_guidance.py          # print what would change
    python3 scripts/markbank/authoring/lt_english_guidance.py --write  # write scripts/markbank/authored/lithuanian.json

Under the English-answer reading questions the Higher schemes 2022-2026 and the 2024 Ordinary scheme print
lines no card carried: "Candidates must discuss any of following details and provide their own point of
view.", "If no point of view provided award 3 marks.", "No reference to the text – minus 1 mark". Each line
is lifted from the scheme page (text layer, the question's own block after the page's "Answer question(s)
... in English" line), checked against the scheme text the bank traces (examiner-reports/lithuanian/schemes),
and appended, quoted exactly, to the card's first-row note, which is shown after the reveal. No row, mark,
id or conceptId changes: the lines are guidance, as printed, never a row or a mark of their own.
"""
import json
import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'lithuanian.json')
CORPUS = os.path.join(ROOT, 'paper-trail-corpus', 'markingschemes')
MD = os.path.join(ROOT, 'examiner-reports', 'lithuanian', 'schemes')

# (year, level, scheme page, printed letter) -> card. Read from the pages: each block starts at the question's
# own letter after the page's "Answer question(s) ... in English" line.
TARGETS = {
    (2022, 'hl', 6, 'i'): 'lt-2022-hl-a-1-i', (2022, 'hl', 9, 'i'): 'lt-2022-hl-a-2-i',
    (2023, 'hl', 6, 'j'): 'lt-2023-hl-a-1-j', (2023, 'hl', 8, 'j'): 'lt-2023-hl-a-2-j', (2023, 'hl', 8, 'k'): 'lt-2023-hl-a-2-k',
    (2024, 'hl', 5, 'j'): 'lt-2024-hl-a-1-j', (2024, 'hl', 8, 'j'): 'lt-2024-hl-a-2-j', (2024, 'hl', 8, 'k'): 'lt-2024-hl-a-2-k',
    (2024, 'ol', 5, 'j'): 'lt-2024-ol-a-1-j', (2024, 'ol', 7, 'i'): 'lt-2024-ol-a-2-i',
    (2025, 'hl', 5, 'j'): 'lt-2025-hl-a-1-j', (2025, 'hl', 7, 'j'): 'lt-2025-hl-a-2-j', (2025, 'hl', 7, 'k'): 'lt-2025-hl-a-2-k',
    (2026, 'hl', 5, 'j'): 'lt-2026-hl-a-1-j', (2026, 'hl', 7, 'j'): 'lt-2026-hl-a-2-j', (2026, 'hl', 7, 'k'): 'lt-2026-hl-a-2-k',
}
LINE = re.compile(r'^(Candidates must discuss|If no point of view|No reference to the text)')
LEAD = ' The scheme also prints:'


def _norm(t):
    return re.sub(r'\s+', ' ', t.replace('\xa0', ' ')).strip()


def lines_for(year, level, page):
    """letter -> the printed guidance lines of that question's block, in print order."""
    code = 'A' if level == 'hl' else 'G'
    text = fitz.open(os.path.join(CORPUS, str(year), f'LC550{code}LP000EV.pdf'))[page - 1].get_text()
    raw = [_norm(l) for l in text.split('\n') if _norm(l)]
    start = next(i for i, l in enumerate(raw) if re.match(r'^Answer questions? \(', l) and 'English' in l)
    out, letter, i = {}, None, start + 1
    while i < len(raw):
        m = re.match(r'^\(([a-z])\)(\s|$)', raw[i])
        if m:
            letter = m.group(1)
        elif letter and LINE.match(raw[i]):
            line = raw[i]
            # a line the page wraps runs on to its full stop ("... of at least / one project.")
            while line.startswith('Candidates must') and not line.endswith('.') and i + 1 < len(raw):
                i += 1
                line = f'{line} {raw[i]}'
            out.setdefault(letter, []).append(line)
        i += 1
    return out


def main():
    write = '--write' in sys.argv
    cards = json.load(open(AUTHORED, encoding='utf-8'))
    by_id = {c['id']: c for c in cards}
    pages = {}
    for (year, level, page, letter), cid in TARGETS.items():
        got = pages.setdefault((year, level, page), lines_for(year, level, page)).get(letter)
        if not got:
            raise SystemExit(f'{cid}: no printed line under ({letter}) on {year} {level} p{page}')
        md = _norm(open(os.path.join(MD, f'{year}-{level}.md'), encoding='utf-8').read())
        for line in got:
            if line not in md:
                raise SystemExit(f'{cid}: {line!r} is not in the scheme text {year}-{level}.md')
        row = by_id[cid]['rows'][0]
        note = row.get('contextNote', '')
        added = LEAD + ' ' + ' '.join(f'“{l}”' for l in got)
        if LEAD in note:
            assert note.endswith(added), f'{cid}: a different printed line is already on the card'
            continue
        row['contextNote'] = note + added
        print(f'{cid} ({year} {level.upper()} scheme p{page}, ({letter})):{added}')
    if write:
        with open(AUTHORED, 'w', encoding='utf-8') as fh:
            json.dump(cards, fh, ensure_ascii=False, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
