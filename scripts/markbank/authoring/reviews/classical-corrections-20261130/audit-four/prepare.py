"""Prepare source-lifted repairs for the four named Classical audit examples.

Reads the pinned pre-repair manifest, never the moving working manifest.
Only whitespace is normalised in lifted examination/scheme text.
"""
import copy
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = '152d69fa5b3d8483aa0db73fa73e26761b33b7ff'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'


def text(name):
    return (HERE / name).read_text(encoding='utf-8')


def flat(value):
    return re.sub(r'\s+', ' ', value).strip()


def between(value, start, end):
    assert value.count(start) == 1, start
    result = value.split(start, 1)[1]
    assert end in result, end
    return flat(result.split(end, 1)[0])


def build():
    original = json.loads(subprocess.check_output(['git', 'show', BASE + ':' + MANIFEST], text=True))
    cards = {card['id']: card for card in original}
    records = []

    def save(card_id, after, issue, source_pages, fields, disposition):
        before = cards[card_id]
        assert before['id'] == after['id'] and before['conceptId'] == after['conceptId']
        assert before['totalMarks'] == after['totalMarks']
        changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
        assert changed == sorted(fields), (card_id, changed, fields)
        records.append(dict(id=card_id, issue=issue, before=before, after=after,
                            changedFields=changed, sourcePages=source_pages, disposition=disposition))

    card_id = 'clas-2022-hl-t10ivc'
    after = copy.deepcopy(cards[card_id])
    question = text('2022-hl-paper-8.txt').split('(iv)', 1)[1]
    after['questionText'] = between(question, '(c)', '(25)')
    after['sourceMaterial'].update(sourceFileid='LC008ALP004EV', regions=[[0.09, 0.09, 0.90, 0.42]])
    save(card_id, after, 'classical-studies-issue-1',
         ['2022-hl-paper-8', '2022-hl-paperx-7', '2022-hl-scheme-34', '2022-hl-scheme-35'],
         ['questionText', 'sourceMaterial'],
         'Confirmed footer contamination removed; complete Photograph I region retained. '
         'Existing 9+8+8 discursive scoring remains a separate unresolved acceptance item, not priced example sentences.')

    card_id = 'clas-2023-hl-q10b'
    after = copy.deepcopy(cards[card_id])
    paper = text('2023-hl-paper-12.txt')
    after['questionText'] = between(paper, '(b)', 'Text A:')
    previous_part = between(paper, '(a)', '(b)')
    after['stem'] += '\n\n(a) ' + previous_part
    scheme = text('2023-hl-scheme-10.txt').split('10.', 1)[1].split('(b)', 1)[1]
    allocation = flat(scheme.split('Examples:', 1)[0])
    # The last 6 is the right-hand whole-part total, not part of the sentence.
    assert allocation.endswith(' 6'), allocation
    allocation = allocation[:-2]
    examples = 'Examples: ' + between(scheme, 'Examples:', '*Inclusion')
    qualification = '*Inclusion' + scheme.split('*Inclusion', 1)[1]
    qualification = flat(qualification.rsplit('\n', 3)[0])
    assert qualification.endswith('for full marks.'), qualification
    labels = re.findall(r'Text [AB]:', paper.split('(b)', 1)[1])
    assert labels == ['Text A:', 'Text B:']
    after['rows'] = [dict(id='r-1', kind='criterion', verbatim=examples, marks=6,
                          permittedMarks=[0, 6], contextNote=allocation + '\n' + qualification,
                          parts=[dict(id=label[5].lower(), verbatim=label, marks=3,
                                      permittedMarks=[0, 1, 2, 3]) for label in labels])]
    after['notes'] = allocation
    save(card_id, after, 'classical-studies-issue-2',
         ['2023-hl-paper-12', '2023-hl-scheme-3', '2023-hl-scheme-10'],
         ['questionText', 'stem', 'rows', 'notes'],
         'Full passages previously restored; printed response labels now identify the two assessment components. '
         'Previous part (a) is supplied as context for other techniques. Published 1–3 each and no-terminology condition restored. '
         'Old r-1 yes/no claims cannot stand in for the two new component placements.')

    # The same Photograph B source is required by all four sibling parts.
    siblings = sorted(card_id for card_id in cards if card_id.startswith('clas-2021-ol-t8ii')
                      and card_id[-1] in 'abcd' and len(card_id) == len('clas-2021-ol-t8iid'))
    assert siblings == ['clas-2021-ol-t8iia', 'clas-2021-ol-t8iib', 'clas-2021-ol-t8iic', 'clas-2021-ol-t8iid']
    for card_id in siblings:
        after = copy.deepcopy(cards[card_id])
        assert after['sourceMaterial']['label'] == 'PAPER X — Photograph B'
        assert after['sourceMaterial']['pages'] == [1]
        after['sourceMaterial'].update(sourceFileid='LC008GLP004EV', regions=[[0.09, 0.575, 0.79, 0.885]])
        save(card_id, after, 'classical-studies-issue-3',
             ['2021-ol-paper-6', '2021-ol-paperx-1', '2021-ol-scheme-24'], ['sourceMaterial'],
             'Correct booklet and PDF page retained; inspected region starts at B and contains the complete printed photograph. '
             'No photograph A or source-label-only claim. Existing two-point discursive scoring on part (d) remains separately open.')

    card_id = 'clas-2022-ol-t3ivb'
    after = copy.deepcopy(cards[card_id])
    paper = text('2022-ol-paper-3.txt').split('(iv)', 1)[1].split('Topic 4.', 1)[0]
    after['stem'] = '(a) ' + between(paper, '(a)', '(20)')
    after['sourceMaterial'] = dict(
        kind='source-question', label='Topic 3(iv)', title='The printed question',
        pages=[3], regions=[[0.09, 0.33, 0.92, 0.388]], sourceFileid='LC008GLP000EV',
        attribution='SEC Classical Studies 2022 Ordinary Level examination paper — © State Examinations Commission.',
        presentationNote='Read the exact source as it appeared in the examination paper, then answer the question above.')
    scheme = text('2022-ol-scheme-13.txt')
    paragraph = between(scheme, '\n(b)\n', 'One point.')
    allocation = flat(scheme.split('One point.', 1)[1].split('(c)', 1)[0])
    after['tariffModel'] = {'kind': 'fixed'}
    general = text('2022-ol-scheme-3.txt')
    full_range = flat(general[general.index('Examiners will make use'):])
    full_range = re.sub(r'\s+1$', '', full_range)
    # Join the source's line-wrapped compound, retaining its printed hyphen.
    full_range = full_range.replace('sub- question', 'sub-question')
    after['rows'] = [dict(id='r-1', kind='criterion', verbatim=paragraph, marks=10,
                          permittedMarks=list(range(11)), contextNote='One point. ' + allocation + '\n' + full_range)]
    after['notes'] = 'One point. ' + allocation
    save(card_id, after, 'classical-studies-issue-4',
         ['2022-ol-paper-3', '2022-ol-scheme-3', '2022-ol-scheme-13'],
         ['stem', 'sourceMaterial', 'rows', 'tariffModel', 'notes'],
         'Previous part supplies Pharsalus and its setting without giving its answer. '
         'One complete analytical source paragraph replaces four fragments; published whole 10 and full-range rule retained. '
         'No per-sentence awards or invented quality bands.')

    out = dict(base=BASE, auditBaseline='cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d',
               reviewedAt='2026-12-01', sourceReview='Full-page visual review by the author; independent review still required.',
               cards=records, pending=['independent source review', 'current approved-design phone/laptop light/dark review',
                                      'existing ordered-discursive scoring on 2022HL Topic10(iv)(c) and 2021OL Topic8(ii)(d)',
                                      'live verification after latest-head CI and serialized main merge'])
    (HERE / 'corrections.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print(f'Prepared {len(records)} source-backed corrections; application manifest unchanged.')


if __name__ == '__main__':
    build()
