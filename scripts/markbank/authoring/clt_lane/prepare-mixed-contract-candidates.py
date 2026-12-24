"""Eight original named/mixed response allocations, without pricing examples."""
import copy
import json
from pathlib import Path
lane=Path(__file__).parent
out=lane/'remaining-reviewed-preview'
specs={
 'clas-2017-hl-t2iib':[('A coherent account of the battle.',[5,5,5]),('Explanation.',[5])],
 'clas-2017-hl-t8ic':[('Three elements of the scene:',[5,5,5]),('Decoration:',[5])],
 'clas-2017-hl-t8iiid':[('Artistic style:',[8,7]),('Artistic quality:',[8,7])],
 'clas-2017-hl-t10ib':[('Description.',[6,6,6]),('Difference.',[7])],
 'clas-2017-hl-t10ivc':[('Three points of description',[7,7,6]),('Artistic quality.',[10])],
 'clas-2012-hl-t1ia':[('Cleon',[10,10]),('Diodotus',[10,10])],
 'clas-2013-hl-t1iva':[('Nicias',[10,10]),('Alcibiades',[10,10])],
}
all_cards={}
for tag in ['2017-hl','2016-hl','2013-hl','2012-hl']:
    all_cards.update({c['id']:c for c in json.loads((out/f'{tag}-cards.json').read_text())})
cards=[]
decisions=[]
for cid,groups in specs.items():
    c=copy.deepcopy(all_cards[cid])
    assert c.get('answerPresentation')=='reference',cid
    rows=c.pop('rows')
    requirements=[r['verbatim'] for r in rows]
    text='\n\n'.join(requirements)
    assert sum(sum(marks) for _,marks in groups)==c['totalMarks']
    assert all(label in text for label,_ in groups)
    if cid=='clas-2013-hl-t1iva':assert text.count('Two points (10+10)')==2
    c.pop('tariffModel');c.pop('answerPresentation',None)
    criteria=[]
    for group_index,(label,steps) in enumerate(groups,1):
        for allocation,marks in enumerate(steps,1):
            name=label.rstrip('.:') + (f' — allocation {allocation}' if len(steps)>1 else '')
            criteria.append({'id':f'component-{group_index}-allocation-{allocation}','label':name,
                             'maxMarks':marks,'permittedMarks':list(range(marks+1)),'guidance':[]})
    c['kind']='rubric';c['rubric']={'system':'language-writing','taskRequirements':requirements,
        'criteria':criteria,'markingGuideNote':'Assess the named parts of your complete response against the original guidance. The examples have no separate prices.'}
    c['notes']+=' Prepared mixed/named contract only; shared source gate and app acceptance pending.'
    cards.append(c);decisions.append({'id':cid,'publishedComponents':groups,'total':c['totalMarks']})

cid='clas-2016-hl-t8iid';c=copy.deepcopy(all_cards[cid]);rows=c.pop('rows');text='\n\n'.join(r['verbatim'] for r in rows)
fact='It dates from 460 BC so it is technically early classical temple.'
assert fact+' (5)' in text and '(5, 5). (15 marks)' in text and c['totalMarks']==15
c.pop('tariffModel');c.pop('answerPresentation',None);c['kind']='rubric'
c['rubric']={'system':'language-points','count':1,'taskRequirements':[r['verbatim'] for r in rows],
    'groups':[{'id':'response','label':'Complete response','rows':[{'id':'era','text':fact,'marks':5}],
               'criteria':[{'id':f'reason-{i}','label':f'Reason {i}','maxMarks':5,'permittedMarks':list(range(6)),'guidance':[]} for i in [1,2]]}],
    'markingGuideNote':'Claim the printed era answer, then assess the two reasons against the original guidance.'}
c['notes']+=' Prepared mixed factual/reasons contract only; shared source gate and app acceptance pending.'
cards.append(c);decisions.append({'id':cid,'factualEra':{'text':fact,'marks':5},'reasonAllocations':[5,5],'total':15})
(out/'mixed-contract-candidates.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
(out/'mixed-contract-source-decisions.json').write_text(json.dumps({'cases':decisions,'authoredWritten':False,'releaseReady':False},ensure_ascii=False,indent=2)+'\n')
print('Prepared eight named/mixed contracts from their original allocations.')
