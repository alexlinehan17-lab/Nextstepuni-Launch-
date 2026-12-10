#!/usr/bin/env python3
"""Freeze Ordinary Topics8–10 from originals; no app imports or control decisions."""
import datetime
import hashlib
import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()


def load(name):
    result = []
    for page, body in enumerate((root / name).read_text().split('\f'), 1):
        blank = False
        for line in body.splitlines():
            if not line.strip():
                blank = True
                continue
            if re.match(r'^\s*GROUP\s+[IVX]+:\s*Topics', line) or re.fullmatch(r'\s*(?:\d+|Page \d+ of \d+)\s*', line):
                continue
            result.append({'page': page, 'text': line.strip(), 'blankBefore': blank and bool(result) and result[-1]['page'] == page})
            blank = False
    return result


def section(lines, topic):
    starts = [(i, int(m[1])) for i, line in enumerate(lines)
              if (m := re.match(r'^Topic\s+(\d+)[.:]', line['text']))]
    start, = [i for i, number in starts if number == topic]
    end = next((i for i, _ in starts if i > start), len(lines))
    return lines[start + 1:end]


def groups(lines, pattern):
    starts = [(i, m) for i, line in enumerate(lines) if (m := re.match(pattern, line['text']))]
    return [(m[1], lines[i:starts[n + 1][0] if n + 1 < len(starts) else len(lines)])
            for n, (i, m) in enumerate(starts)]


def strip_leading(lines, pattern):
    lines = [dict(line) for line in lines]
    lines[0]['text'] = re.sub(pattern, '', lines[0]['text'], count=1).strip()
    return [line for line in lines if line['text']]


def block(lines):
    text = ''.join(('\n\n' if line['blankBefore'] else '\n') + line['text'] if i else line['text']
                   for i, line in enumerate(lines))
    return {'physicalPages': sorted({line['page'] for line in lines}), 'text': text,
            'textSha256': sha(text.encode()), 'lines': lines}



# Frozen from the original question5–6, scheme10–12 and PaperX1–5, re-viewed in full.
allocations={'t8ib':[13,12],'t8iic':[10,10,10],'t8iiid':[10,10],'t8ivb':[13,12],'t9ivb':[13,12],'t10iic':[10,10,10],'t10iiib':[10,10],'t10iiic':[10,10],'t10iva':[7,7,6],'t10ivb':[10,10]}
named={'t8ic':{'a':5,'b':5,'c':5},'t8iiia':{'Hermes':5,'Dionysos':5},'t9ib':{'role of first class':5,'role of second class':5,'role of third class':5},'t10iiia':{'Achilles':5,'Diomedes OR Odysseus':5}}
requirements={
 't8ia':['Doric: whole identification10. FigureA includes all original vector labels and arrows.'],
 't8ib':['Two pieces of evidence13/12. All published examples retained; no fixed feature prices.'],
 't8ic':['Three named labels a/pediment,b/triglyph,c/architrave at5each. Preserve the printed vector letters/arrows with the photograph.'],
 't8iia':['Kouros: whole identification10. Do not reveal identification in necessary context.'],
 't8iib':['Exclusive alternative: Early Archaic10 OR Archaic7. Maximum10, never17; these are not two cumulative components.'],
 't8iic':['Any THREE correctly chosen features10each; no printed finite choice pool or substantive illustrative features. Retain the complete honest guidance.'],
 't8iiia':['Hermes5 AND Dionysos5, two named identities within whole10.'],
 't8iiib':['Praxiteles: whole10. FigureC/shared stem supplies the referent without revealing identities.'],
 't8iiic':['Whole10: 4th Century, including original superscript th in the PDF.'],
 't8iiid':['Two10-mark responses; retain the exact source wording very nature rendering of the drapery.'],
 't8iva':['Whole15: Gaul killing himself and his wife. Retain both figures in full, including the raised blade and fallen wife.'],
 't8ivb':['13/12; complete published stylistic guidance retained, including original grammatical irregularities.'],
 't8ivc':['Whole10 for an informed explanation of personal response. No required positive opinion.'],
 't9ia':['Whole25 impression; all elements of the Magnificent Myth required, but no substantive narrative is published locally.'],
 't9ib':['Three named class roles5each. Entire local guidance is the tariff heading; no substantive model answer published. Shared three-classes stem retained.'],
 't9ic':['Whole10 for any one informed reason; no required choice of class.'],
 't9iia':['Whole40 impression; adequate treatment of food, housing AND private property required. No invented split.'],
 't9iib':['Whole10: one reason. Neutral context restores the food/housing/property referents without borrowing the sibling command or marks.'],
 't9iiia':['Whole35 for a clear Cave account including all important elements. Do not invent priced narrative steps.'],
 't9iiib':['Whole15 for a clear understanding. Neutral Cave context required; no substantive model answer published locally.'],
 't9iva':['Whole25 for a clear explanation of the origin of society; no substantive model answer published locally.'],
 't9ivb':['13/12; complete primitive-to-civilized society account retained, with original primitive-society context.'],
 't10ia':['Pont du Gard: whole10. Include whole FigureE; its central dark fold seam belongs to the original photograph.'],
 't10ib':['Whole30 impression: comprehensive description, all three levels, roadway, conduit dimensions2m by1m, local limestone and protruding maintenance blocks retained. No inferred feature split.'],
 't10ic':['Whole10. Practical OR aesthetic points allowed, not both mandatory. Neutral aqueduct context and FigureE retained.'],
 't10iia':['Trajan’s Column: whole10. Include entire FigureF.'],
 't10iib':['Dacian campaign: whole10. Neutral monument context and FigureF retained without revealing the identification.'],
 't10iic':['Three10-mark responses, maximum20 if continuous style omitted. This is ONE named condition; never invent a second condition to fit a helper. Structure AND relief are relevant; full linking-figure/continuous-narrative guidance retained.'],
 't10iiia':['Achilles5 AND (Diomedes OR Odysseus)5. Maximum10, not three names at5 each. FigureG full composition retained.'],
 't10iiib':['10/10; the narrative covers disguise as a girl and discovery by Odysseus/Diomedes. Preserve both areas and full published narrative.'],
 't10iiic':['10/10; full colour, expression, arms/spears and scattered-object examples retained as open examples.'],
 't10iva':['7/7/6; entire theatre design description retained, with original named location shared stem and full FigureH.'],
 't10ivb':['10/10; source explicitly credits overlap with part(a). Do not penalize repeated relevant description or remove that permission.'],
 't10ivc':['Whole10 for one point about the canvas awning; corbels may also earn marks. Not separate compulsory points or an invented split.'],
}
contexts={
 't9iib':{'from':'t9iia','required':['food, housing and private property']},
 't9iiib':{'from':'t9iiia','required':['Plato’s Simile of the Cave']},
 't9ivb':{'from':'t9iva','required':['the origin of society']},
 't10ib':{'from':'t10ia','required':['the aqueduct shown in Photograph E on Paper X']},
 't10ic':{'from':'t10ia','required':['the aqueduct shown in Photograph E on Paper X']},
 't10iib':{'from':'t10iia','required':['the monument shown in Photograph F on Paper X']},
 't10iic':{'from':'t10iia','required':['the monument shown in Photograph F on Paper X']},
}
figures={8:{'i':'A','ii':'B','iii':'C','iv':'D'},10:{'i':'E','ii':'F','iii':'G','iv':'H'}}
paper_name,scheme_name='exampapers-LC008GLP000EV.txt','markingschemes-LC008GLP000EV.txt'
paper,scheme=load(paper_name),load(scheme_name)
roman_pattern,part_pattern=r'^\((i|ii|iii|iv)\)\s*',r'^\(([a-d])\)\s*'
contracts=[]
for topic in range(8,11):
 pq,sq=groups(section(paper,topic),roman_pattern),groups(section(scheme,topic),roman_pattern)
 assert [a for a,_ in pq]==[a for a,_ in sq]==['i','ii','iii','iv']
 for (roman,plines),(_,slines) in zip(pq,sq):
  pb,sb=strip_leading(plines,roman_pattern),strip_leading(slines,roman_pattern)
  pparts,sparts=groups(pb,part_pattern),groups(sb,part_pattern)
  assert [a for a,_ in pparts]==[a for a,_ in sparts]
  first=next(i for i,line in enumerate(pb) if re.match(part_pattern,line['text']));stem=pb[:first]
  for (letter,qlines),(_,guidance) in zip(pparts,sparts):
   # Topic10 is the last actual source topic; omit later blank-page booklet metadata.
   if topic==10 and roman=='iv' and letter=='c':
    guidance=[line for line in guidance if line['page']==12]
    qlines=[line for line in qlines if line['page']==6]
   key=f't{topic}{roman}{letter}';assert key in requirements
   found=re.findall(r'\((\d+)\)\s*$',qlines[-1]['text']);assert len(found)==1,(key,qlines)
   total=int(found[0]);splits=allocations.get(key)
   if splits:assert sum(splits)==total
   if key in named:assert sum(named[key].values())==total
   own=strip_leading(qlines,part_pattern)
   own[-1]['text']=re.sub(r'\s*\(\d+\)\s*$','',own[-1]['text'])
   kind='published-allocation-response' if splits else 'published-whole-total'
   if key in named:kind='published-named-components'
   if key=='t8iib':kind='published-exclusive-alternatives'
   if key=='t10iic':kind='published-allocation-with-single-conditional-cap'
   if key=='t9ib':kind='published-named-components-limited-guidance'
   entry={'sourceKey':key,'topic':topic,'paperAddress':f'Topic {topic} ({roman})({letter})','totalMarks':total,'question':block(own),'printedQuestionWithMark':block(qlines),'sharedStem':block(stem) if stem else None,'additionalContext':contexts.get(key),'scheme':block(guidance),'publishedAllocations':splits,'namedComponents':named.get(key),'assessmentKind':kind,'requirements':requirements[key],'requiredPaperXFigure':figures.get(topic,{}).get(roman),'finiteSelection':False,'paragraphGeometryChecked':False,'visualCropAcceptance':False,'independentAcceptance':False,'runtimeAccepted':False,'releaseAccepted':False}
   if key=='t8iib':entry['exclusiveAlternatives']={'Early Archaic':10,'Archaic':7,'maximum':10}
   if key=='t10iic':entry['conditionalCap']={'maximumWhenRequiredAreaOmitted':20,'fullTaskMaximum':30,'requiredAreas':['continuous style'],'requiredAreaCount':1}
   if key=='t10iiia':entry['alternativeWithinComponent']={'required':'Achilles','secondIdentityAnyOf':['Diomedes','Odysseus'],'marksPerComponent':5}
   if key=='t10ivb':entry['overlapCreditedWith']='t10iva'
   contracts.append(entry)
assert len(contracts)==len({c['sourceKey'] for c in contracts})==34
assert sum(c['totalMarks'] for c in contracts)==600
for topic in range(8,11):assert sum(c['totalMarks'] for c in contracts if c['topic']==topic)==200
for c in contracts:
 if c['additionalContext']:
  parent=next(x for x in contracts if x['sourceKey']==c['additionalContext']['from'])
  for phrase in c['additionalContext']['required']:assert phrase in parent['question']['text']
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ORIGINAL_FIRST_SOURCE_CONTRACTS_NO_CARD_IMPORT_OR_CONTROL_ACCEPTANCE','scope':'Ordinary2012Topics8–10:34 separately marked tasks;600optionalmarks.','originalVisualReviewSha256':sha((root/'actual-original-page-review.json').read_bytes()),'paperTextSha256':sha((root/paper_name).read_bytes()),'schemeTextSha256':sha((root/scheme_name).read_bytes()),'generalGuidanceSha256':sha((root/'ordinary-general-guidance.json').read_bytes()),'paperXSha256':'8d3fbdb58539f5bac1a4fdcaaac91ee1c0c053811016476191f804464486e702','priorExposure':'Full original72-page review, accepted Higher2012 sources, OrdinaryTopics1–7 source work. No existing2012Ordinary art/philosophy filings or card implementations inspected. Original question5–6, scheme10–12 and PaperX1–5 re-viewed before this freeze.','contracts':contracts,'selectionScanHits':[{'sourceKey':c['sourceKey'],'field':field,'line':line['text'],'classification':'SOURCE_REQUIREMENT_OR_OPEN_EXAMPLES_NOT_A_FINITE_PAPER_CHOICE_POOL'} for c in contracts for field in ['question','scheme'] for line in c[field]['lines'] if re.search(r'\b(any|either|both|at least|one|two|three|all|or|and/or)\b',line['text'],re.I)],'paragraphPolicy':'Original source blank separators retained; geometry audit required. No break inferred solely at physical-page boundary.','scriptSha256':sha(pathlib.Path(__file__).read_bytes()),'remaining':'Verify paragraph geometry and every actual source crop/figure; independent source comparison/filings, faithful controls including single cap, alternatives and cumulative credit; approvedUI/runtime and release.'}
p=root/'ordinary-art-philosophy-source-contracts.json';assert not p.exists();p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'contracts':len(contracts),'optionalMarks':600,'sha256':sha(p.read_bytes())}))
