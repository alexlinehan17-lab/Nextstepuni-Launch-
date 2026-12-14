#!/usr/bin/env python3
"""Hebrew Studies in the Topic Atlas: its question rows and its filing.

    python3 scripts/markbank/authoring/heb_atlas.py

Writes, from the authored deck (scripts/markbank/authored/hebrew-studies.json):

  * scripts/paper-trail/topic-tags/tags/hebrew-studies.json: one Atlas row per
    printed question, "A1" to "D2", eight a paper. A row's headings are its
    parts' headings: the section topic its part (c) essay is on (primary) and
    the prescribed texts its passage is from (secondary);
  * scripts/atlas-model/filings/hebrew-studies.json: each card under its own
    heading (CARD-STANDARD 9), the heading list being the syllabus's own
    sections, topics and texts (curriculum.ts), since the Atlas had no list of
    its own for this subject.

Then run build-tags.mjs and build-ask-topics.mjs, which generate the files the
app reads. Never edit those by hand.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper as PP                                              # noqa: E402

ROOT = PP.ROOT
AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'hebrew-studies.json')
TAGS = os.path.join(ROOT, 'scripts', 'paper-trail', 'topic-tags', 'tags', 'hebrew-studies.json')
FILING = os.path.join(ROOT, 'scripts', 'atlas-model', 'filings', 'hebrew-studies.json')
FILEID = {'higher': 'LC009ALP000EV.pdf', 'ordinary': 'LC009GLP000EV.pdf'}


def curriculum_strands():
    """The Hebrew Studies strands and subtopics from curriculum.ts, as written there."""
    src = open(os.path.join(ROOT, 'curriculum.ts'), encoding='utf-8').read()
    start = src.index('"id": "hebrew-studies",')
    end = src.index('"id": "arabic",', start)
    block = src[start:end]
    import re
    strands = []
    for m in re.finditer(r'"id": "(hebrew-studies-\d)",\s*"name": "([^"]+)",\s*"subtopics": \[(.*?)\]', block, re.S):
        topics = re.findall(r'"id": "(hebrew-studies-\d-\d)",\s*"name": "([^"]+)"', m.group(3))
        strands.append((m.group(1), m.group(2), topics))
    assert len(strands) == 4 and all(len(t) >= 6 for _, _, t in strands), strands
    return strands


def main():
    cards = json.load(open(AUTHORED, encoding='utf-8'))
    papers = {}
    for c in cards:
        sec, q, letter = c['section'], int(c['questionRef'].split(' Q')[1][0]), c['id'][-1]
        key = (c['year'], c['level'])
        row = papers.setdefault(key, {}).setdefault(f'{sec}{q}', {})
        row['c' if letter == 'c' else 'ab'] = row.get('c' if letter == 'c' else 'ab', set()) | {c['topicId']}
    tags = []
    for (year, level), rows in sorted(papers.items(), key=lambda kv: (-kv[0][0], kv[0][1])):
        assert sorted(rows) == [f'{s}{n}' for s in 'ABCD' for n in (1, 2)], (year, level, sorted(rows))
        q = []
        for n in sorted(rows):
            r = rows[n]
            assert len(r['c']) == 1 and len(r['ab']) == 1, (year, level, n, r)
            q.append({'n': n, 'primary': next(iter(r['c'])), 'secondary': next(iter(r['ab']))})
        tags.append({'subjectId': 'hebrew-studies', 'level': level, 'lang': 'ev', 'year': year,
                     'fileid': FILEID[level], 'paperKey': 'single', 'q': q})
    with open(TAGS, 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(tags, ensure_ascii=False, indent=2) + '\n')
    filing = {
        'v': 1,
        'subject': 'hebrew-studies',
        'headingSource': 'curriculum outline (the Topic Atlas has no exam-topic headings for this subject): '
                         'the syllabus sections, their topics and each topic\'s prescribed texts',
        'groups': [{'id': sid, 'level': 'all', 'label': name, 'topics': [t for t, _ in topics]}
                   for sid, name, topics in curriculum_strands()],
        # Filed by what each part asks: (a) and (b) on the passage's prescribed
        # texts, (c) on the topic (heb_all.py). One heading each, from the
        # card's own topic, which is a heading of the list ('x').
        'asks': {c['id']: [[c['topicId']], 'x'] for c in sorted(cards, key=lambda c: c['id'])},
    }
    with open(FILING, 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(filing, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(tags)} papers, {sum(len(t["q"]) for t in tags)} Atlas rows -> {TAGS}')
    print(f'{len(filing["asks"])} asks filed under {sum(len(g["topics"]) for g in filing["groups"])} headings -> {FILING}')


if __name__ == '__main__':
    main()
