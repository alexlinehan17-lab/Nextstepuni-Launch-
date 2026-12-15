#!/usr/bin/env python3
"""Paper Trail question tags for a carded JC Mathematics sitting, derived from its card filings.

    python3 scripts/markbank/authoring/jc_mathematics/jcm_tags.py 2026      (from the repository root)
    node scripts/paper-trail/topic-tags/build-tags.mjs --subject jc-mathematics

Per printed question: `primary` is the topic carrying the most of the question's marks across its
cards (a card's primary topic gets its marks; ties go to the earlier card), `secondary` the next
topic by marks, counting a card's additional topics at half weight. The Irish-version booklet prints
the same questions in the same order (answers lane: 13 = 13 chips at both levels), so it takes the
same tags. Rewrites only that year's entries in the wave file.
"""
import json
import sys
from collections import OrderedDict

TAGS = 'scripts/paper-trail/topic-tags/tags/jc-mathematics.json'
REVIEW = 'scripts/markbank/authoring/jc_mathematics/review/{year}-{level}.json'
FILE = {'higher': 'JC003ALP000{}.pdf', 'ordinary': 'JC003GLP000{}.pdf'}


def question_tags(review):
    weight = OrderedDict()
    for u in review['units']:
        q = u['printedParts'][0][1:].split('(')[0]
        w = weight.setdefault(q, OrderedDict())
        w[u['topicId']] = w.get(u['topicId'], 0) + 2 * int(u['scale'][:-1])
        for t in u['additionalTopicIds']:
            w[t] = w.get(t, 0) + int(u['scale'][:-1])
    out = []
    for q, w in weight.items():
        ranked = sorted(w.items(), key=lambda kv: -kv[1])          # stable: earlier card wins a tie
        tag = {'n': q, 'primary': ranked[0][0]}
        if len(ranked) > 1:
            tag['secondary'] = ranked[1][0]
        out.append(tag)
    return out


def main():
    year = int(sys.argv[1])
    tags = json.load(open(TAGS))
    tags = [t for t in tags if t['year'] != year]
    new = []
    for level in ('higher', 'ordinary'):
        q = question_tags(json.load(open(REVIEW.format(year=year, level=level))))
        for lang in ('ev', 'iv'):
            new.append({'subjectId': 'jc-mathematics', 'level': level, 'lang': lang, 'year': year,
                        'fileid': FILE[level].format(lang.upper()), 'paperKey': 'single', 'q': q})
    tags = new + tags                     # newest first; every other entry keeps its place and bytes
    open(TAGS, 'w').write(json.dumps(tags, ensure_ascii=False, indent=1) + '\n')
    for t in new[::2]:
        print(t['year'], t['level'], ' '.join(f"Q{x['n']}:{x['primary'][15:]}" + (f"/{x['secondary'][15:]}" if 'secondary' in x else '') for x in t['q']))


if __name__ == '__main__':
    main()
