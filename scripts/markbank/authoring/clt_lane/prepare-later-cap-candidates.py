"""Ten reviewed whole-response ceilings using the existing grouped cap."""
import copy
import json
from pathlib import Path
lane=Path(__file__).parent
out=lane/'remaining-reviewed-preview'
rules={
 'clas-2014-hl-t2iiia':(20,'Maximum of 20 marks for a treatment of Siwah only.','a treatment of Siwah only'),
 'clas-2014-hl-t7iiia':(24,'Maximum of 24 marks if the collapsing centre is not treated.','the collapsing centre is not treated'),
 'clas-2014-hl-t10ivc':(20,'Maximum of 20 marks for the answer which fails to focus on the four brightly coloured Trojans.','the answer which fails to focus on the four brightly coloured Trojans'),
 'clas-2013-hl-t2ia':(17,'Omission of the failure of the Thebans to close the gates = max 17.','Omission of the failure of the Thebans to close the gates'),
 'clas-2013-hl-t2iiia':(7,'No mention of the epigonoi = max 7.','No mention of the epigonoi'),
 'clas-2013-hl-t5iii':(40,'Max 40 for treatment of Medea only.','treatment of Medea only'),
 'clas-2013-hl-t5ivb':(17,'Max 17 without the prediction.','without the prediction'),
 'clas-2013-hl-t6iv':(45,'Max 45 if the candidate only deals with Odysseus’ voyage.','the candidate only deals with Odysseus’ voyage'),
 'clas-2013-hl-t7ia':(30,'Max 30 without reference to the bleakness.','without reference to the bleakness'),
 'clas-2012-ol-t10iic':(20,'Max 20 if ‘continuous’ is not treated.','‘continuous’ is not treated'),
}
source={c['id']:c for c in json.loads((out/'published-scoring-cases.json').read_text())}
all_cards={}
for tag in ['2014-hl','2013-hl','2012-ol']:
    all_cards.update({c['id']:c for c in json.loads((out/f'{tag}-cards.json').read_text())})
cards=[]
for cid,(cap,line,prompt) in rules.items():
    c=copy.deepcopy(all_cards[cid]);s=source[cid]
    text='\n\n'.join(r['verbatim'] for r in c.pop('rows'))
    assert line in text and prompt in line
    steps=s['allocationsRead']
    assert sum(steps)==c['totalMarks'] and 0<cap<c['totalMarks']
    c.pop('tariffModel');c.pop('answerPresentation',None)
    c['kind']='rubric'
    c['rubric']={'system':'language-points','count':1,'taskRequirements':[text],
        'groups':[{'id':'response','label':'Complete response','rows':[],
                   'criteria':[{'id':f'allocation-{i}','label':f'{ordinal} published allocation',
                                'maxMarks':marks,'permittedMarks':list(range(marks+1)),'guidance':[]}
                               for i,(marks,ordinal) in enumerate(zip(steps,['First','Second','Third','Fourth','Fifth']),1)]}],
        'allocationCap':{'maxMarks':c['totalMarks'],'sourceText':s['sourceGuide'],'schemePages':s['sourcePages'],
            'limits':[{'id':'source-cap','maxMarks':cap,'when':{'flag':'source-cap-applies','prompt':prompt},
                       'sourceText':line,'schemePages':s['sourcePages']}]},
        'markingGuideNote':'Assess the complete response against the original guidance. The printed condition caps the combined award.'}
    c['notes']+=' Prepared grouped-cap candidate only; source gate and app acceptance pending.'
    cards.append(c)
(out/'published-cap-candidates.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
(out/'scoring-audit-correction.json').write_text(json.dumps({'id':'clas-2015-hl-t1iva',
    'previousRoute':'published-cap-or-deduction','correction':'The maximum of 5,000 is a historical government membership limit, not a marking cap.',
    'sourceQuote':'A law was passed stating that a maximum of 5,000 could be in the government, but in fact it would be far fewer.',
    'reclassifyAfterRunningCandidateCheck':True},indent=2)+'\n')
print('Prepared ten exact ceiling candidates; recorded one historical-number false positive.')
