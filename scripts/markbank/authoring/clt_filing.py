#!/usr/bin/env python3
"""File the ten-topic Classical Studies cards under the Topic Atlas headings (CARD-STANDARD 9).

    python3 scripts/markbank/authoring/clt_filing.py 2019 hl 2019 ol            # say what is settled and what is not
    python3 scripts/markbank/authoring/clt_filing.py 2019 hl 2019 ol --write    # write scripts/atlas-model/filings/classical-studies.json

Each part is filed by what that part asks. The evidence and the readings:

* the Atlas listing (data/examTopics/classical-studies.json): the headings under which the Atlas already lists the
  card's own question ("2019 - Section 3 - Question 8 - Part (i)" under Temples);
* a first reader, who reads every card of the sitting (findings/<year>-<level>.json, `filing`);
* where the listing does not give exactly the first reader's one heading, a second reader who does not see the
  first answer (findings/second-<year>-<level>.json); and a third reading where the two differ
  (findings/third-<year>-<level>.json).

Recorded as r1 (one reader, agreeing with the Atlas listing), r2 (two readers agreed) or r3 (a third settled it).
Nothing is filed that has not been read: a card with no settled heading stops the write.
"""
import argparse
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SUBJECT = 'classical-studies'
FILING = os.path.join(ROOT, 'scripts', 'atlas-model', 'filings', f'{SUBJECT}.json')
LISTING = os.path.join(ROOT, 'data', 'examTopics', f'{SUBJECT}.json')
AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', f'{SUBJECT}.json')
FINDINGS = os.path.expanduser('~/Documents/NextStepUni-MarkBank-Lanes-20261104/classical-studies/findings')
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
SLUGS = ('funerary-practices', 'greek-drama', 'mythology', 'philosophy', 'power-and-identity', 'roman-spectacle',
         'temples', 'world-of-heroes', 'art-and-material-culture')
ROMANS = ('i', 'ii', 'iii', 'iv', 'v')


def listing():
    """{(year, level word, topic number, roman): {heading slug}} from the Atlas's own question lists."""
    out = collections.defaultdict(set)
    data = json.load(open(LISTING))
    for level, block in data['levels'].items():
        for topic in block['topics']:
            slug = topic['id'].split(f'{SUBJECT}-{level}-', 1)[1]
            labels = []

            def walk(o):
                if isinstance(o, str) and re.match(r'^\d{4} - ', o):
                    labels.append(o)
                elif isinstance(o, list):
                    for x in o:
                        walk(x)
                elif isinstance(o, dict):
                    for x in o.values():
                        walk(x)
            walk(topic.get('officialQuestionHeadings'))
            for label in labels:
                m = re.match(r'^(\d{4}) - Section \w+ - Question (\d{1,2})(?: - (.*))?$', label)
                if not m or int(m.group(1)) > 2022:
                    continue
                year, n, tail = int(m.group(1)), int(m.group(2)), m.group(3) or ''
                romans = re.findall(r'\((i{1,3}|iv|v)\)', tail)
                if not romans and re.search(r'\bi-iv\b', tail):
                    romans = list(ROMANS[:4])
                for roman in romans or ROMANS:
                    out[(year, level, n, roman)].add(slug)
    return out


def _load(name):
    path = os.path.join(FINDINGS, name)
    return json.load(open(path)).get('filing', {}) if os.path.exists(path) else {}


def settle(sittings):
    """({card id: (slug, how)}, [card ids still to read], [(card id, first, second)] differing)."""
    cards = [c for c in json.load(open(AUTHORED))
             if any(c['id'].startswith(f'clas-{y}-{l}-') for y, l in sittings)]
    lists = listing()
    settled, second_needed, third_needed = {}, [], []
    for year, level in sittings:
        first = _load(f'{year}-{level}.json')
        second = _load(f'second-{year}-{level}.json')
        third = _load(f'third-{year}-{level}.json')
        for card in cards:
            if not card['id'].startswith(f'clas-{year}-{level}-'):
                continue
            m = re.match(r'Topic (\d{1,2})\((i{1,3}|iv|v)\)', card['section'])
            listed = lists.get((year, LEVEL_WORD[level], int(m.group(1)), m.group(2)), set())
            a = first.get(card['id'])
            if a not in SLUGS:
                second_needed.append(card['id'])        # not read yet: nothing to settle
                continue
            if listed == {a}:
                settled[card['id']] = (a, 'r1')
                continue
            b = second.get(card['id'])
            if b not in SLUGS:
                second_needed.append(card['id'])
                continue
            if a == b:
                settled[card['id']] = (a, 'r2')
                continue
            c = third.get(card['id'])
            if c in SLUGS:
                settled[card['id']] = (c, 'r3')
            else:
                third_needed.append((card['id'], a, b))
    return cards, settled, second_needed, third_needed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sittings', nargs='+')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--packet', help='write the cards still needing a second reading here (id, stem, question only)')
    args = ap.parse_args()
    pairs = [(int(args.sittings[i]), args.sittings[i + 1]) for i in range(0, len(args.sittings), 2)]
    cards, settled, second_needed, third_needed = settle(pairs)
    how = collections.Counter(h for _, h in settled.values())
    print(f'{len(cards)} cards: {len(settled)} settled {dict(how)}; {len(second_needed)} need a second reading; '
          f'{len(third_needed)} need a third')
    for cid, a, b in third_needed:
        card = next(c for c in cards if c['id'] == cid)
        print(f'   THIRD {cid}: {a} / {b} | {(card.get("stem") or "")[-90:]!r} {card["questionText"][:150]!r}')
    if args.packet:
        need = set(second_needed)
        packet = [{'id': c['id'], 'questionRef': c['questionRef'], 'stem': c.get('stem', ''),
                   'questionText': c['questionText']} for c in cards if c['id'] in need]
        json.dump(packet, open(args.packet, 'w'), ensure_ascii=False, indent=1)
        print(f'packet: {len(packet)} cards -> {args.packet}')
    if args.write:
        if second_needed or third_needed:
            raise SystemExit('not written: every card must have a settled heading')
        raw = open(FILING).read()
        filing = json.loads(raw)
        for card in cards:
            slug, h = settled[card['id']]
            filing['asks'][card['id']] = [[f'{SUBJECT}-{card["level"]}-{slug}'], h]
        with open(FILING, 'w') as fh:
            fh.write(json.dumps(filing, ensure_ascii=False, separators=(',', ':')) + '\n')
        print(f'written: {len(cards)} filings')
    return 0


if __name__ == '__main__':
    sys.exit(main())
