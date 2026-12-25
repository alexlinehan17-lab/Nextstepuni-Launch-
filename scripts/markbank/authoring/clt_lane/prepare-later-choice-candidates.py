"""Prepare the fifteen non-conflicting printed choose-two questions."""
import copy
import json
import re
from pathlib import Path
lane=Path(__file__).parent
out=lane/'remaining-reviewed-preview'
rules={
 'clas-2018-ol-t1iv':[9,8,8], 'clas-2018-ol-t2ii':[9,8,8], 'clas-2018-ol-t4iii':[9,8,8],
 'clas-2017-ol-t2iii':[9,8,8], 'clas-2017-ol-t4ii':[9,8,8],
 'clas-2016-ol-t1ii':[9,8,8], 'clas-2016-ol-t2iii':[9,8,8], 'clas-2016-ol-t4iv':[9,8,8],
 'clas-2014-ol-t2iii':[13,12], 'clas-2013-ol-t1iv':[25], 'clas-2013-ol-t2iv':[25],
 'clas-2012-ol-t1iv':[13,12], 'clas-2012-ol-t3iii':[13,12],
 'clas-2010-ol-t1iv':[13,12], 'clas-2010-ol-t4iv':[25],
}
all_cards={}
for tag in {re.match(r'clas-(\d+-[ho]l)-',cid)[1] for cid in rules}:
    all_cards.update({c['id']:c for c in json.loads((out/f'{tag}-cards.json').read_text())})
clarifications={c['id']:c for c in json.loads((out/'source-clarification-candidates.json').read_text())}
cards=[]
evidence=[]
for cid,steps in rules.items():
    c=copy.deepcopy(all_cards[cid])
    assert c['totalMarks']==50 and sum(steps)==25
    assert 'any two' in c['questionText']
    rows=c.pop('rows')
    assert not any(r.get('contextNote','').startswith('Unscored practice:') for r in rows)
    text='\n\n'.join(r['verbatim'] for r in rows if r['id']!='other-valid-points')
    general=[r['verbatim'] for r in rows if r['id']=='other-valid-points']
    question=c['questionText']
    if cid=='clas-2012-ol-t3iii':
        options=[part.strip().rstrip('?') for part in re.split(r'\b[a-c]\)\s*',question)[1:]]
    else:
        options=[part.strip().lstrip('- ').rstrip('.') for part in question.split(':',1)[1].split(';')]
    assert len(options)==3 and all(option in question for option in options),cid
    if len(steps)>1:
        allocation_pattern=r'\(\s*'+r'\s*,\s*'.join(map(str,steps))+r'\s*[.,]?\s*\)'
        assert re.search(allocation_pattern,text),cid
    else:
        assert '25' in text,cid
    requirements=[text]
    omitted=None
    if cid in clarifications:
        omitted=clarifications[cid]['omitSourceParagraph']
        assert text.count(omitted)==1
        requirements=[part.strip() for part in text.split(omitted) if part.strip()]
        assert len(requirements)==2
    # The general valid-points note is printed in the introduction, not
    # adjacent to each question. Keep it as its own exact source passage.
    requirements.extend(general)
    c.pop('tariffModel');c.pop('answerPresentation',None)
    c['kind']='rubric'
    c['rubric']={'system':'language-points','count':2,'taskRequirements':requirements,
        'groups':[{'id':f'option-{i}','label':option,'rows':[],
                   'criteria':[{'id':f'option-{i}-allocation-{j}',
                                'label':f'{ordinal} published allocation' if len(steps)>1 else 'Complete response',
                                'maxMarks':marks,'permittedMarks':list(range(marks+1)),'guidance':[]}
                               for j,(marks,ordinal) in enumerate(zip(steps,['First','Second','Third']),1)]}
                  for i,option in enumerate(options,1)],
        'markingGuideNote':'Choose the two printed options you answered, then assess each complete response against the original guidance.'}
    c['notes']+=' Prepared choose-two candidate only; source gate and app acceptance pending.'
    cards.append(c)
    evidence.append({'id':cid,'questionOptions':options,'choose':2,'marksPerResponse':25,
                     'allocationsPerResponse':steps,'omittedUnaskedParagraph':omitted,
                     'authoredWritten':False,'releaseReady':False})
(out/'choice-candidates.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
(out/'choice-candidate-source-decisions.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
print('Prepared fifteen complete choose-two candidates, excluding both source-conflicting questions.')
