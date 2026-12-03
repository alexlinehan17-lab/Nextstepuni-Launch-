#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Source-only proposals. Conditional runtime support remains a gate."""
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
REGIONS = {r['key']: r for r in json.loads((OUT / 'regions.json').read_text())}
FROZEN = json.loads((OUT / 'author-boundaries-filings-frozen.json').read_text())
ATTRIBUTION = 'SEC Leaving Certificate Classical Studies 2025 Higher Level — © State Examinations Commission.'

QUESTIONS = {'11b': 'Read this extract from Odes 3.29 by Horace and answer the questions which follow.\n'
        '\n'
        'God foresees all future time and hides\n'
        'What is to come in mist and darkness.\n'
        'He smiles if mortals fret too much.\n'
        '\n'
        'Make sure you deal calmly\n'
        'With what is here. Everything else\n'
        'Flows by like a river, now gliding peacefully\n'
        'In mid-channel down to the Tuscan sea…\n'
        '\n'
        'A man will be happy and in control\n'
        'Of his life if he can say at each day’s end,\n'
        '‘I have lived’. Tomorrow Father Jupiter\n'
        'Can fill the sky with dark cloud\n'
        '\n'
        'Or cloudless sunlight, but he will not\n'
        'Annul what is behind us, nor\n'
        'Will he remake or cancel\n'
        'What the flying hour has brought.\n'
        '\n'
        '(b) Answer one of the following questions.\n'
        '\n'
        '(i) How does Plato’s Crito explore the concept of ‘living well’ when faced with the '
        'inevitability of death? Support your answer with examples from the text.\n'
        '\n'
        'OR\n'
        '\n'
        '(ii) Do you think that Socrates’ views on ‘living well’ are relevant today? Explain your '
        'answer using examples from Plato’s Crito.\n'
        '\n'
        'OR\n'
        '\n'
        '(iii) Compare Socrates’ concept of justice in Plato’s Crito with the portrayal of justice '
        'in any other text you have studied on your course.',
 '12': 'Answer (a) and (b).\n'
       '\n'
       '(a) Explain the concept of what it means to be ‘civilised’ and ‘barbarian’ in the '
       'Greco-Roman world.\n'
       '\n'
       '(b) Discuss this concept in regard to at least one text you have studied. You may use '
       'material from any of the four strands on your course.',
 '13': 'Assess the civic, political, social, and religious importance of at least one temple on '
       'your course.',
 '14': 'In your opinion, does Odysseus place his own interests or his men’s interests first in '
       'Homer’s Odyssey? Justify your answer with evidence from the Odyssey.',
 '15': 'Evaluate the strategy, tactics and outcome of at least one major military engagement by '
       'either Alexander the Great or Julius Caesar.',
 '16': '“Tragedy is a performance of an action that is serious, complete, and of a certain '
       'magnitude. Through pity and fear Tragedy effects the proper catharsis of emotions.” '
       '(Aristotle)\n'
       '\n'
       'Discuss this quote with reference to your study of ancient Greek Tragedy. Support your '
       'answer with analysis of the text and/or performance of Euripides’ Medea or Sophocles’ '
       'Philoctetes.'}

CONDITIONS = ('Question 11 (b) – Question 16: 80 mark essay style questions\n'
 '\n'
 'For each of these essay style questions a common marking scheme is employed and it is divided '
 'into two components:\n'
 '\n'
 '• Development of material required to fully answer the question (60 marks)\n'
 '• Overall quality of the answer (20 marks)\n'
 '\n'
 'NB: Subdivided questions, such as Question 12 in this examination paper:\n'
 '\n'
 '• Answer must address the full question (parts a and b), for more than three units of '
 'development to be included in the marks for Development of Material\n'
 '\n'
 '• Answer must address the full question (parts a and b), for its Overall Quality to be '
 'considered above the Low Quality range\n'
 '\n'
 '• Material included in each part can be awarded to either part, where relevant, but in such a '
 'way so that it is not counted twice.')

DEVELOPMENT = ('Development of Material (60 marks)\n'
 '\n'
 '• 15 marks per unit of development\n'
 '\n'
 '• Features of a unit of development:\n'
 '  ○ makes relevant point, includes relevant evidence to support the point '
 '(knowledge/understanding), and develops the point (analysis/elaboration/discussion).\n'
 '\n'
 '• Each unit of development is marked based on its level of development:\n'
 '\n'
 '• 15 for a highly-developed point\n'
 '• 13-14 for a well-developed point\n'
 '• 11-12 marks for a developed point\n'
 '• 3-10 marks for a basic point\n'
 '\n'
 '• Look for 4 units of development (P1, P2, P3, P4)\n'
 '\n'
 'Zero — Zero marks awarded.')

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

QUALITY = ('Overall Quality (20 marks)\n'
 '\n'
 '• Overall engagement with question and overall understanding of associated material\n'
 '\n'
 '18-20: High Quality\n'
 '\n'
 '• analysis / evaluation is coherent, well-structured, and supported by relevant, accurate and '
 'varied points.\n'
 '\n'
 '13-17: Good Quality\n'
 '\n'
 '• analysis focuses on the question; points are well-structured, and supported by relevant and '
 'accurate evidence.\n'
 '\n'
 '1-12: Low Quality\n'
 '\n'
 '• limited engagement with the question; attempt to make points, but there is a lack of '
 'evidence/examples to support points made; relies mostly on narrative.\n'
 '\n'
 'Zero — Zero marks awarded.')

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
        number = task['id'].removeprefix('clas-2025-hl-q')
        first_context = CONDITIONS
        first_context += '\n\n' + DEVELOPMENT + '\n\n' + EXAMPLE
        rows = [dict(id=f'p{n}', kind='criterion', verbatim=f'P{n}', marks=15,
                     permittedMarks=[0, *range(3, 16)],
                     contextNote=first_context if n == 1 else DEVELOPMENT)
                for n in range(1, 5)]
        rows.append(dict(id='quality', kind='criterion', verbatim='Overall quality of the answer',
                         marks=20, permittedMarks=list(range(21)), contextNote=QUALITY + '\n\n' + COMBINED))
        c = dict(id=task['id'], subjectId='classical-studies', level='higher', year=2025,
                 section='B', topicId=task['topicId'], conceptId=f'complete-extended-response-{number}',
                 questionRef=f'2025 HL Q{number}', questionText=QUESTIONS[number],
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
                   conditionalIds=[f'clas-2025-hl-q{n}' for n in [12]],
                   runtimeGate='Shared owner must supply supported unit-aware metadata and controls: incomplete task allows at most THREE development units and quality at most12, not four smaller units under45. Stable denominator80; invalidate/reassess incompatible stored awards on confirmation changes; no full-marks bypass.',
                   filings='Own author freeze recorded; independent source boundary/filing reconciliation pending. All open choices unchanged.',
                   allCardsNeed='Independent exact wording/25-category acceptance, canonical preservation, approved design review, latest-main CI and live proof.',
                   runtimeImported=False)
    (OUT / 'runtime-gates.json').write_text(json.dumps(pending, indent=2) + '\n')
    print(f'Six source-only proposals: {pending["sourceProposalSha256"]}')

if __name__ == '__main__':
    main()
