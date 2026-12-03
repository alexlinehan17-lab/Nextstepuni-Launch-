#!/usr/bin/env python3
"""Source proposals only: the filing and conditional-runtime gates are separate."""
import copy
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
REGIONS = {r['key']: r for r in json.loads((OUT / 'regions.json').read_text())}
FROZEN = json.loads((OUT / 'author-boundaries-filings-frozen.json').read_text())
ATTRIBUTION = 'SEC Leaving Certificate Classical Studies 2024 Ordinary Level — © State Examinations Commission.'

Q10A = '''(a) 10 marks, banded:
1-5: very basic/basic (general); 6-10: partial/full (specific points, level of detail, quality of explanation/ link to statement)

• Indicative Material: Discussion of how man’s character or candidate’s opinion of character relates to what they do as a leader/ person with power.

Zero — Zero marks awarded.'''

Q10B = '''(b) 20 marks, 1-6 marks and 1-4 marks for Alexander; 1-6 marks and 1-4 marks for Caesar

• based on selection of relevant examples and level of detail given

Zero — Zero marks awarded.'''

CONDITIONS = '''Questions 12 – 16: 50 marks
Each of these questions has the same marking scheme, which is divided between two components:

• Development of material required to fully answer the question (30 marks)
• Overall quality of the answer (20 marks)

NB: Subdivided questions, such as Question 13 in this examination paper:

• Answer must address the full question (parts a and b), for more than one unit of development to be included in the marks for Development of Material

• Answer must address the full question (parts a and b), for its Overall Quality to be considered above the Low Quality range

• Material included in each part can be awarded to either part, where relevant, but in such a way so that it is not counted twice.'''

DEVELOPMENT = '''Development of Material (30 marks)

• Features of a unit of development: candidate makes relevant point, includes relevant evidence to support the point (knowledge/understanding) and makes some development of the point (analysis/elaboration/discussion).

• Indicative structure of units: (15 + 15), (10+10+10), (8+8+7+7)

• Each unit of development is marked based on the level of development:
11-15 marks for a well-developed point
8-10 marks for a developed point
1-7 marks for a basic point

Zero — Zero marks awarded.'''

QUALITY = '''Overall Quality (20 marks)

• Overall engagement with question and overall understanding of associated material

15-20 marks: Good Quality
o Focuses on the question; points are structured and supported by relevant and accurate evidence.

1-14 marks: Low Quality
o Limited engagement with the question; attempt to make points, but there is a lack of evidence/examples to support points made; relies mostly on narrative.

Zero — Zero marks awarded.'''

COMBINED = '''Guidance for the combined total: 50 marks across development and quality.

Descriptors for overall marks awarded to Questions 12-16

41-50 Very Good/ Full
Demonstrates a good knowledge of the material, but not all is relevant.
Selects very good evidence to support their points.
Addresses the question asked, but not always in a sustained and coherent manner.
Most ideas and/or points are purposeful and relevant.

31-40 Good/ Partial
Demonstrates a good knowledge of the material, but some is not relevant.
Selects good evidence, but not all is supportive of their points.
Some aspects of the question are not addressed.
Some ideas and/or points are purposeful and relevant.

21-30 Basic
Demonstrates some knowledge of the material, but many details are irrelevant.
Selects evidence, though does not adequately support points or opinions.
Many aspects of the question are not addressed.
Few ideas and/or points are purposeful and relevant.

1-20 Very Basic
Demonstrates limited knowledge or understanding of the material.
Selects few/no evidence to support points.
Most or all aspects of the question are not addressed.
Most or all ideas and/or points lack purpose and relevance.'''


def material(keys, scheme=False):
    regions = [REGIONS[k] for k in keys]
    value = dict(kind='source-question', label='ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',
                 title='The original marking guidance for this question' if scheme else 'The printed question and necessary context',
                 pages=list(dict.fromkeys(r['pdfPage'] for r in regions)),
                 regions=[dict(p=r['pdfPage'], r=r['region']) for r in regions],
                 sourceFileid='LC008GLP000EV', attribution=ATTRIBUTION,
                 presentationNote='The original printed material required for this question.')
    if scheme:
        value['documentKind'] = 'scheme'
    return value


def criterion(key, text, marks, guidance):
    return dict(id=key, kind='criterion', verbatim=text, marks=marks,
                permittedMarks=list(range(marks + 1)), contextNote=guidance)


def main():
    existing = json.loads((OUT / 'q10a-existing-authored.json').read_text())
    a = copy.deepcopy(existing)
    a.update(topicId='classical-studies-0-0', additionalTopicIds=['classical-studies-1-2'],
             tariffModel={'kind': 'fixed'}, totalMarks=10, coversAsks=1,
             rows=[criterion('discussion', 'Discussion', 10, Q10A)],
             sourceMaterial=material(['q10a-question']),
             additionalSourceMaterials=[material(['q10a-guidance', 'zero-annotation'], True)])
    a.pop('notes')
    assert a['id'] == existing['id'] and a['conceptId'] == existing['conceptId']
    assert a['questionText'] == existing['questionText'] and a['stem'] == existing['stem']
    cards = [a]
    for leader in ['alexander', 'caesar']:
        name = leader.title()
        cards.append(dict(id=f'clas-2024-ol-q10b-{leader}', subjectId='classical-studies',
                          level='ordinary', year=2024, section='A', topicId='classical-studies-2-3',
                          conceptId=f'{leader}-power-over-conquered-peoples-two-examples',
                          questionRef=f'2024 OL Q10(b) {name}',
                          stem='(b) Give two examples of how Alexander the Great and Julius Caesar used their power over the people they conquered.',
                          questionText=f'{name} 1:\n\n{name} 2:', tariffModel={'kind': 'fixed'},
                          totalMarks=10, coversAsks=1,
                          rows=[criterion('example-1', f'{name} 1', 6, Q10B),
                                criterion('example-2', f'{name} 2', 4, Q10B)],
                          sourceMaterial=material(['q10b-instruction', f'{leader}-1', f'{leader}-2']),
                          additionalSourceMaterials=[material(['q10b-guidance', 'zero-annotation'], True)]))
    cards.append(dict(id='clas-2024-ol-q13', subjectId='classical-studies', level='ordinary', year=2024,
                      section='B', topicId='classical-studies-3-2', conceptId='complete-extended-response-13',
                      questionRef='2024 OL Q13',
                      questionText='Answer (a) and (b).\n\n(a) Describe two responsibilities that women had in ancient Greek or Roman funerary practices.\n\n(b) Explain the importance of funerary practices in ancient Greece or Rome.',
                      tariffModel={'kind': 'fixed'}, totalMarks=50, coversAsks=1,
                      rows=[criterion('development', 'Development of material required to fully answer the question', 30,
                                      CONDITIONS + '\n\n' + DEVELOPMENT),
                            criterion('quality', 'Overall quality of the answer', 20, QUALITY + '\n\n' + COMBINED)],
                      sourceMaterial=material(['q13-question']),
                      additionalSourceMaterials=[material(['allocation-conditions', 'development', 'quality',
                                                           'combined-descriptors', 'zero-annotation'], True)]))
    assert [c['id'] for c in cards] == [t['id'] for t in FROZEN['tasks']]
    for c in cards:
        assert sum(r['marks'] for r in c['rows']) == c['totalMarks']
    target = OUT / 'cards-source-proposal.json'
    target.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
    print(hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
