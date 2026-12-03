#!/usr/bin/env python3
"""Source-only proposals. Conditional runtime support remains a gate."""
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
REGIONS = {r['key']: r for r in json.loads((OUT / 'regions.json').read_text())}
FROZEN = json.loads((OUT / 'author-boundaries-filings-frozen.json').read_text())
ATTRIBUTION = 'SEC Leaving Certificate Classical Studies 2024 Higher Level — © State Examinations Commission.'

QUESTIONS = {'11b': 'Read this quotation by Classics Professor Barry Strauss, and answer the questions which follow.\n\nNo conqueror has ever dared to co-opt the conquered as brilliantly as Alexander did when he declared himself to be the king of Asia—and acted the part. No soldier-statesman has ever combined the carrot with the stick—pardons and military force—as deftly as Caesar.\n\n(b) Answer one of the following questions.\n\n(i) Discuss how either Alexander or Caesar rose to power.\nIn your answer, refer to the political tensions at the time.\n\nOR\n\n(ii) Analyse the qualities that made Alexander or Caesar powerful leaders.\nSupport your answer with reference to at least one source you have studied.\n\nOR\n\n(iii) The measure of a man is what he does with power.\n\nTo what extent does this statement apply to the character of Alexander or Caesar?', '12': 'Evaluate the impact of abandonment on any character(s) from your course.\nYou may use material from any Strand(s) on your course.', '13': 'Evaluate the extent to which the Odyssey could be considered anti-war poetry.\nSupport your answer with evidence from the text.', '14': '(a) Discuss the significance of one god/ goddess in ancient Roman society. Support your answer with evidence from any Strand(s) on your course.\n\n(b) How does Horace’s poetry relate to the role of religion in ancient Rome? In your answer discuss how Horace’s Odes/ Epodes deal with human responsibility, divine will and/or fate.', '15': 'Analyse the attributes of the epic hero Aeneas that you consider relevant in today’s world.\nUse evidence from Virgil’s Aeneid to support your analysis.', '16': '“And indeed there are characteristic and specific vices in this city... the obsession with actors and the passion for gladiatorial shows and horse racing. How much room does a mind preoccupied with such things have for the noble arts?” - Tacitus, Annals of Imperial Rome\n\n(a) To what extent do you consider the above quote an accurate reflection of the role of spectacle in Roman society? Refer to this quote and other sources you have studied.\n\n(b) In your opinion, how does the significance of entertainment in modern Irish society compare with spectacle in ancient Rome?'}

CONDITIONS = 'Question 11 (b) – Question 16: 80 mark essay style questions\n\nFor each of these essay style questions a common marking scheme is employed and it is divided into two components:\n\n• Development of material required to fully answer the question (60 marks)\n• Overall quality of the answer (20 marks)\n\nNB: Subdivided questions, such as Question 14 and 16 in this examination paper:\n\n• Answer must address the full question (parts a and b), for more than three units of development to be included in the marks for Development of Material\n\n• Answer must address the full question (parts a and b), for its Overall Quality to be considered above the Low Quality range\n\n• Material included in each part can be awarded to either part, where relevant, but in such a way so that it is not counted twice.'

DEVELOPMENT = 'Development of Material (60 marks)\n\n• 15 marks per unit of development\n\n• Features of a unit of development: candidate makes relevant point, includes relevant evidence to support the point (knowledge/understanding) and develops the point (analysis/elaboration/discussion).\n\n• Each unit of development is marked based on its level of development:\n\n14-15 for a highly-developed point\n\n12-13 for a well-developed point\n\n10-11 marks for a developed point\n\n3-9 marks for a basic point\n\n• Look for 4 units of development (P1, P2, P3, P4)\n\nZero — Zero marks awarded.'

EXAMPLE = '''Example of essay structure with four Units of Development

Point/ Paragraph 1: Makes point, includes evidence and makes development.

Point/ Paragraph 2: Expands on previous point by including new evidence and new/ further development.
OR
Makes new point, includes evidence and makes development.

Point/ Paragraph 3: Expands on previous point by including new evidence and new/ further development.
OR
Makes new point, includes evidence and makes development.

Point/ Paragraph 4: Expands on previous point by including new evidence and new/ further development.
OR
Makes new point, includes evidence and makes development.'''

QUALITY = '''Overall Quality (20 marks)

• Overall engagement with question and overall understanding of associated material

16-20: High Quality

• analysis / evaluation is coherent, well-structured, and supported by relevant, accurate and varied points.

11-15: Good Quality

• analysis focuses on the question; points are well-structured and supported by relevant and accurate evidence.

1-10: Low Quality

• limited engagement with the question; attempt to make points, but there is a lack of evidence/examples to support points made; relies mostly on narrative.

Zero — Zero marks awarded.'''

COMBINED = '''Guidance for the combined total: 80 marks across development and quality.

Grade descriptors for overall marks awarded to Questions 11b-16

72-80 H1
Demonstrates a thorough and detailed knowledge of the material.
Selects excellent evidence to support their points and discussion.
Addresses the question asked in a sustained and coherent manner.
All ideas/ points are purposeful and relevant, and all demonstrate highly creative/ critical thinking.
• At least two highly-developed points

64-71 H2
Demonstrates very good knowledge of the material.
Selects very good evidence to support their points and discussion.
Addresses the question, but not always in a sustained and coherent manner.
Most ideas/ points are purposeful and relevant, and most demonstrate creative/ critical thinking.
• Mostly well-developed points

56-63 H3
Demonstrates a good knowledge of the material, but some is not relevant.
Selects good evidence, but not all is supportive of their points and discussion.
Some aspects of the question are not addressed in a sustained and coherent manner.
Most ideas/ points are purposeful and relevant, and many demonstrate creative/ critical thinking.
• Some well-developed points

48-55 H4
Demonstrates a good knowledge of the material.
Selects evidence to support points, but discussion is limited.
Some aspects of the question are not addressed in a coherent manner.
Some ideas/ points are purposeful and relevant, and some creative/critical thinking is shown.

40-47 H5
Demonstrates some knowledge of the material, but many are irrelevant details.
Selects weak or irrelevant evidence that does not adequately support points and discussion.
Many aspects of the question are not addressed in a coherent manner.
Few ideas/ points are purposeful and relevant, and a basic level of creative/critical thinking is shown.

1-39 H6-8
Demonstrates limited knowledge or understanding of the material.
Selects few/no evidence to support of their points and discussion.
Most or all aspects of the question are not addressed, and there is no coherent structure.
Most or all ideas / points lack purpose and relevance, and at most a very basic level of creative/critical thinking is shown.'''


def material(keys, scheme=False):
    regions = [REGIONS[k] for k in keys]
    item = dict(kind='source-question',
                label='ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',
                title='The original marking guidance for this question' if scheme else 'The printed question and necessary context',
                pages=list(dict.fromkeys(r['pdfPage'] for r in regions)),
                regions=[dict(p=r['pdfPage'], r=r['region']) for r in regions],
                sourceFileid='LC008ALP000EV', attribution=ATTRIBUTION,
                presentationNote='The original printed material required for this question.')
    if scheme:
        item['documentKind'] = 'scheme'
    return item

def main():
    cards = []
    for task in FROZEN['tasks']:
        task = copy.deepcopy(task)
        number = task['id'].removeprefix('clas-2024-hl-q')
        first_context = CONDITIONS
        first_context += '\n\n' + DEVELOPMENT + '\n\n' + EXAMPLE
        rows = [dict(id=f'p{n}', kind='criterion', verbatim=f'P{n}', marks=15,
                     permittedMarks=[0, *range(3, 16)],
                     contextNote=first_context if n == 1 else DEVELOPMENT)
                for n in range(1, 5)]
        rows.append(dict(id='quality', kind='criterion', verbatim='Overall quality of the answer',
                         marks=20, permittedMarks=list(range(21)), contextNote=QUALITY + '\n\n' + COMBINED))
        c = dict(id=task['id'], subjectId='classical-studies', level='higher', year=2024,
                 section='B', topicId=task['topicId'], conceptId=f'complete-extended-response-{number}',
                 questionRef=f'2024 HL Q{number}', questionText=QUESTIONS[number],
                 tariffModel={'kind': 'fixed'}, totalMarks=80, coversAsks=1, rows=rows,
                 sourceMaterial=material(['q11b-quotation', 'q11b-question'] if number == '11b' else ['optional-allocation', f'q{number}-question']),
                 additionalSourceMaterials=[material(['allocation-conditions', 'development', 'quality', 'unit-example', 'combined-descriptors', 'zero-annotation'], True)])
        if task.get('additionalTopicIds'):
            c['additionalTopicIds'] = task['additionalTopicIds']
        assert sum(r['marks'] for r in rows) == 80
        cards.append(c)
    assert len(cards) == 6
    target = OUT / 'cards-source-proposal.json'
    target.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
    pending = dict(at=datetime.now(timezone.utc).isoformat(), status='SOURCE_PROPOSAL_ONLY_NOT_RUNTIME_READY',
                   sourceProposalSha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                   conditionalIds=[f'clas-2024-hl-q{n}' for n in [14, 16]],
                   runtimeGate='Shared owner must supply supported unit-aware metadata and controls: incomplete task allows at most THREE development units and quality at most10, not four smaller units under45. Stable denominator80; invalidate/reassess incompatible stored awards on confirmation changes; no full-marks bypass.',
                   q12Filing='Independent source-contract a6d93a56 accepts0-2 only under the prior open-question ruling. All any-character/any-Strands wording unchanged.',
                   allCardsNeed='Independent exact wording/25-category acceptance, canonical preservation, approved design review, latest-main CI and live proof.',
                   runtimeImported=False)
    (OUT / 'runtime-gates.json').write_text(json.dumps(pending, indent=2) + '\n')
    print(f'Six source-only proposals: {pending["sourceProposalSha256"]}')

if __name__ == '__main__':
    main()
