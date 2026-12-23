#!/usr/bin/env python3
"""Topic Atlas filing for JC Mathematics, and the blind packet for a second reader.

    python3 scripts/markbank/authoring/jc_mathematics/jcm_filings.py <packet.json>     (from the repository root)

Writes scripts/atlas-model/filings/jc-mathematics.json from every review ledger: each card's
part-level topic (and its second topic, when its own parts need both), decided by the first
reader ("r1"); the reason for each sits in the ledger (review/<year>-<level>.json). Headings are
the curriculum.ts jc-mathematics outline: the Atlas has no Junior Cycle exam-topic headings.

The packet (CARD-STANDARD 9: "a second reader decides independently without seeing the first
answer") carries each card's question words, its crop and pages, and the heading list. It
carries no filing, no reason and no card topic.
"""
import glob
import json
import os
import re
import sys

FILING = 'scripts/atlas-model/filings/jc-mathematics.json'


def headings():
    s = open('curriculum.ts', encoding='utf-8').read()
    i = s.index('"id": "jc-mathematics"')
    j = s.find('\n  {\n    "id": "jc-', i + 10)
    seg = s[i:j if j > 0 else None]
    return [(m.group(1), m.group(2)) for m in
            re.finditer(r'"id": "(jc-mathematics-\d+-\d+)",\s*\n\s*"(?:name|title)": "([^"]*)"', seg)]


def main():
    out_packet = sys.argv[1]
    heads = headings()
    assert len(heads) == 34, len(heads)
    reviews = sorted(glob.glob('scripts/markbank/authoring/jc_mathematics/review/*.json'))
    asks, packet = {}, []
    cards = {c['id']: c for c in json.load(open('scripts/markbank/authored/jc-mathematics.json'))}
    for path in reviews:
        r = json.load(open(path))
        for u in r['units']:
            asks[u['id']] = [[u['topicId']] + u['additionalTopicIds'], 'r1']
            c = cards[u['id']]
            packet.append(dict(
                id=u['id'], ref=c['questionRef'], level=c['level'], year=c['year'], marks=c['totalMarks'],
                stem=c.get('stem', ''), questionText=c['questionText'],
                crop=os.path.abspath(f"public/exam-figures/jc-mathematics/markbank/{c['questionFigureKey']}.png"),
                paper=os.path.abspath(f"examiner-reports/jc-mathematics/papers/{c['year']}-{'hl' if c['level'] == 'higher' else 'ol'}-paper.pdf"),
                pages=c['sourceMaterial']['pages']))
    topics = [h for h, _ in heads]
    filing = dict(v=1, subject='jc-mathematics',
                  headingSource='curriculum.ts jc-mathematics outline (Junior Cycle Mathematics: no exam-topic headings yet)',
                  groups=[dict(id='jc-mathematics-higher', level='higher', label='Higher Level', topics=topics),
                          dict(id='jc-mathematics-ordinary', level='ordinary', label='Ordinary Level', topics=topics)],
                  asks=dict(sorted(asks.items())))
    open(FILING, 'w', encoding='utf-8').write(json.dumps(filing, ensure_ascii=False, indent=1) + '\n')
    instructions = ('File each card under the heading for what ITS parts ask (one heading; two only when the '
                    'parts need both), from the crop and the question words. Do not look at the cards\' topicId, '
                    'the filing, the review ledgers or anyone else\'s answers. Record: card id, heading id(s), a '
                    'reason of twelve words or fewer (standard-model/stage1/READING.md).')
    json.dump(dict(subject='jc-mathematics', instructions=instructions,
                   headings=[dict(id=h, name=n) for h, n in heads], cards=packet),
              open(out_packet, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(asks), 'filed;', len(packet), 'cards in the blind packet ->', out_packet)


if __name__ == '__main__':
    main()
