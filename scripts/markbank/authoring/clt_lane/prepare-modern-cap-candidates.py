"""Use the existing language-points allocation cap for three modern sources.

Source-gate and app acceptance remain pending. No authored card is written.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0,'scripts/markbank/authoring')
from cl_topics import current_topic
from hist_topics import concept_for
lane=Path(__file__).parent
review=json.loads((lane/'review-newer-parts.json').read_text())
cards=[]
for part in review['parts']:
    if part['id'] not in ['clas-2025-hl-q7a','clas-2025-hl-q7b','clas-2025-hl-q9c']: continue
    guidance=part['guidance'].strip()
    strategy=part['id'].endswith(('q7a','q7b'))
    maxima=[7,7,6] if strategy else [6]
    limit=14 if strategy else 3
    condition=guidance.split('**',1)[1].strip()
    prompt='military or political is not addressed' if strategy else 'Greek and Roman roles/ practices are confused'
    assert prompt in condition
    note='The scheme prints three strategy allocations of 7, 7 and 6, in any order. Assess each strategy against the original guidance.' if strategy else 'Assess the developed point against the original guidance. The printed condition caps the total without adding an answer requirement.'
    card={'id':part['id'],'subjectId':'classical-studies','level':'higher','year':2025,'section':'A',
          'topicId':current_topic(part['questionText']), 'conceptId':concept_for(part['questionText']),
          'questionRef':part['questionRef'],'questionText':part['questionText'],
          'totalMarks':part['marks'],'kind':'rubric','coversAsks':1,
          'rubric':{'system':'language-points','count':len(maxima),
                    'taskRequirements':[guidance],
                    'groups':[{'id':f'response-{i}','label':f'Strategy {i}' if strategy else 'Developed point',
                               'rows':[], 'criteria':[{'id':f'response-{i}-quality',
                                   'label':f'Strategy {i}' if strategy else 'Developed point',
                                   'maxMarks':maximum,
                                   'permittedMarks':list(range(maximum+1)) if strategy else [0,2,4,6],
                                   'guidance':[]}]}
                              for i,maximum in enumerate(maxima,1)],
                    'allocationCap':{'maxMarks':part['marks'],
                        'sourceText':guidance.splitlines()[0] if not strategy else guidance.split('1 –',1)[0].strip(),
                        'schemePages':[part['schemePage']],
                        'limits':[{'id':'source-cap','maxMarks':limit,
                                   'when':{'flag':'source-cap-applies','prompt':prompt},
                                   'sourceText':condition,'schemePages':[part['schemePage']]}]},
                    'markingGuideNote':note},
          'notes':'Prepared source candidate using the existing grouped allocation cap. No model answer is printed or invented. Shared source-gate and current-design acceptance pending.'}
    assert card['topicId'] and sum(maxima)==card['totalMarks'] and not part['photoLetters']
    cards.append(card)
(lane/'modern-cap-candidates.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
print('Prepared three complete grouped-cap candidates; no authored write.')
