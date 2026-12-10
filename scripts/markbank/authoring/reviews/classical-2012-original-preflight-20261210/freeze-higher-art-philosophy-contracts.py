#!/usr/bin/env python3
"""Freeze a bounded original-only inventory, without reading authored cards/filings.

The originals' 72-page visual sweep is a separate prerequisite. This extractor
preserves full source text and physical-page provenance; it does not choose crops,
write product cards, claim independent review, or establish release acceptance.
"""
import datetime
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
OUTPUT = ROOT / 'higher-art-philosophy-source-contracts.json'
digest = lambda body: hashlib.sha256(body).hexdigest()


def load_lines(name):
    result = []
    for page, body in enumerate((ROOT / name).read_text().split('\f'), 1):
        for line in body.splitlines():
            if re.match(r'^\s*GROUP\s+[IVX]+:\s*Topics\s', line, re.I):
                continue
            if line.strip() and not re.fullmatch(r'\s*(?:\d+|Page \d+ of \d+)\s*', line):
                result.append({'page': page, 'text': line.strip()})
    return result


def section(lines, topic):
    starts = [(i, int(m[1])) for i, line in enumerate(lines)
              if (m := re.match(r'^Topic\s+(\d+)[.:]', line['text']))]
    start, = [i for i, number in starts if number == topic]
    end = next((i for i, number in starts if i > start), len(lines))
    return lines[start + 1:end]


def groups(lines, pattern):
    matches = [(i, re.match(pattern, line['text'])) for i, line in enumerate(lines)]
    matches = [(i, match) for i, match in matches if match]
    return [(match[1], lines[start:matches[n+1][0] if n+1 < len(matches) else len(lines)])
            for n, (start, match) in enumerate(matches)]


def strip_leading(lines, pattern):
    lines = [dict(line) for line in lines]
    lines[0]['text'] = re.sub(pattern, '', lines[0]['text'], count=1).strip()
    return [line for line in lines if line['text']]


def block(lines):
    text = '\n'.join(line['text'] for line in lines)
    return {'physicalPages': sorted({line['page'] for line in lines}),
            'text': text, 'textSha256': digest(text.encode()), 'lines': lines}



# Read from the originals. Null means no component split, never a guessed split.
allocations = {
 't8ia':[5,5], 't8ib':[5,5,5,5], 't8ic':[7,5,4,4],
 't8iia':None, 't8iib':[5,5,5,5], 't8iic':[7,7,6],
 't8iiia':[5,5], 't8iiib':None, 't8iiic':[10,10,10], 't8iiid':None,
 't8iva':None, 't8ivb':None, 't8ivc':[7,7,6], 't8ivd':[10,10],
 't9ia':[10,10,10], 't9ib':[5,5], 't9ic':[7,3],
 't9ii':[13,13,12,12], 't9iii':[13,13,12,12],
 't9iva':[10,10], 't9ivb':[10,10], 't9ivc':[10],
 't10ia':[3,3,3,3,3], 't10ib':[13,12], 't10ic':[10],
 't10iia':None, 't10iib':[5,5,5,5,5], 't10iic':[5,5], 't10iid':[10],
 't10iiia':[9,8,8], 't10iiib':[13,12],
 't10iva':None, 't10ivb':None, 't10ivc':[10,10,10]
}
requirements={
 't8ia':'Type and use,5 each; retain named relationship, not interchangeable slots. Complete guidance mentions monument and drink offerings without giving each use another5.',
 't8ib':'Four descriptive elements, including BOTH upper and lower scene; retain funerary scene and geometric patterns.',
 't8ic':'Named period7 plus three features5,4,4. Preserve nested structure and complete examples; do not make all four slots interchangeable.',
 't8iia':'Paper asks designer AND time, but scheme explicitly awards10 for EITHER. Libon of Elis10 OR Early Classical10; Classical7. Maximum10, never20. Retain the discrepancy and exact source wording.',
 't8iib':'Four descriptive points using correct architectural terms; both plan and temple required. Full source includes materials and decorative architectural detail.',
 't8iic':'Three fully described sculptural aspects7,7,6. East/west pediments and metopes are named; later Zeus statue also permitted for marks. Preserve the entire physical16→17 continuation.',
 't8iiia':'Poseidon5 plus identification evidence5. Preserve source evidence from incomplete trident/dolphin without additional awards.',
 't8iiib':'Whole5. Hellenistic around200BC;130BC also explicitly accepted. Period/date alternatives are not cumulative.',
 't8iiic':'Three developed points10,10,10. Current statue sourceC required; do not treat narrative details as compulsory fact prices.',
 't8iiid':'One other sculpture from Melos; open named example, not a finite choice pool. Scheme gives Aphrodite of Melos for5.',
 't8iva':'Whole5 for location; a sketch is optional, not compulsory.',
 't8ivb':'Whole5 for the Great Panathenaic Procession. Peplos context retained; no additional priced task.',
 't8ivc':'Three fully described aspects7,7,6; complete procession account and relief-depth description retained.',
 't8ivd':'Two supported reasons10,10 for agreement OR disagreement, directly referring to the frieze. Other art may support the argument; no correct mandatory stance.',
 't9ia':'Three explanatory points10,10,10 on physical education; all guidance and soldier-athlete distinction retained.',
 't9ib':'Two aspects of the diet5,5. Carry physical-education/ideal-state context from(a); examples are not all compulsory.',
 't9ic':'Published7,3; source requires more than one reason and valid reference. It does NOT assign7 to agreement and3 to explanation. Either conclusion is permitted.',
 't9ii':'Four developed points13,13,12,12; reference to Dion’s austerity required for full marks. Either judgement accepted.',
 't9iii':'Four developed points13,13,12,12; complete physical18→19 continuation including Sophists and Large and Powerful Animal myth.',
 't9iva':'Two developed points10,10 on the origin of primitive society; listed occupations are illustrative, not extra cards.',
 't9ivb':'Two developed points10,10 on transition from primitive to civilised community; preserve source expansion and trade context.',
 't9ivc':'One developed point10 on the causes of war. Do not separately price demand,land,trade and armies.',
 't10ia':'FIVE identified features at3 each:aa decumanus,c forum,f market,g theatre,k Severan forum. aa are the two endpoints of one road label. Preserve the corrected five-award reading; total15.',
 't10ib':'Two developed points13,12 on two main development stages; Hadrian/Hunting Baths may also earn marks. Complete physical19→20 continuation required.',
 't10ic':'One developed point10; complete harbour history and silting explanation retained.',
 't10iia':'Constantine,5. Reconstructed interior and common Basilica Nova stem retained.',
 't10iib':'FIVE features5each, total25; existing generic allocation helper only allows2–4 parts, so a separate shared extension is needed before numeric import. Full description preserved.',
 't10iic':'Two uses5,5, with all source alternatives retained. Not three compulsory uses or extra marks for each example.',
 't10iid':'One distinctive feature10. The multiple source characteristics are alternatives/guidance, not separate10-mark awards.',
 't10iiia':'Three developed typically Roman elements9,8,8, using sculptureG; ancestor portraits and funerary relationship remain guidance.',
 't10iiib':'Two OTHER examples of portrait sculpture, impression13,12, fully discussed for range AND vitality. Open examples, no finite pool or combinatorial expansion; sourceG remains the comparison context.',
 't10iva':'Garden of Livia at Prima Porta,5. Scheme repeats(iii) but paper identity is(iv).',
 't10ivb':'Whole15 for fresco process; no per-step allocation is printed. Retain full original including mortar/lime/marble layers, pigments, panels,tempera/wax and style.',
 't10ivc':'Three developed supported reasons10,10,10; either opinion and other paintings allowed. Retain all-four-seasons observation and complete source ending.'
}
assert set(requirements)==set(allocations)
context={
 't8ib':{'from':'t8ia','required':'the type of vase shown in Photograph A on Paper X','reason':'the vase and its image must be identified; carry neutral source context without sibling command/marks'},
 't8ic':{'from':'t8ia','required':'the type of vase shown in Photograph A on Paper X','reason':'it refers to the same pictured vase'},
 't9ib':{'from':'t9ia','required':'physical education in his ideal state','reason':'training is the physical education described by Socrates in the parent task'},
 't9ic':{'from':'t9ia','required':'physical education in his ideal state','reason':'keep the scope of the views being evaluated'},
 't10ivb':{'from':'t10iva','required':'the wall painting shown in Photograph H on Paper X','reason':'This painting must retain its illustration and original caption'},
 't10ivc':{'from':'t10iva','required':'the wall painting shown in Photograph H on Paper X','reason':'this painting must retain its illustration and original caption'}
}
figure_by_question={'t8i':'A','t8ii':'B','t8iii':'C','t8iv':'D','t10i':'E','t10ii':'F','t10iii':'G','t10iv':'H'}
paper_name='exampapers-LC008ALP000EV.txt';scheme_name='markingschemes-LC008ALP000EV.txt'
paper=[line for line in load_lines(paper_name) if line['page']<=6]
scheme=[line for line in load_lines(scheme_name) if line['page']<=21]
roman_pattern=r'^\((i|ii|iii|iv)\)\s*';part_pattern=r'^\(([a-d])\)\s*'
contracts=[]
for topic in range(8,11):
 pq,sq=groups(section(paper,topic),roman_pattern),groups(section(scheme,topic),roman_pattern)
 assert len(pq)==len(sq)==4,(topic,len(pq),len(sq))
 assert [label for label,_ in pq]==['i','ii','iii','iv']
 for (roman,plines),(slabel,slines) in zip(pq,sq):
  pbody=strip_leading(plines,roman_pattern);sbody=strip_leading(slines,roman_pattern)
  pp,sp=groups(pbody,part_pattern),groups(sbody,part_pattern)
  assert [label for label,_ in pp]==[label for label,_ in sp]
  if pp:
   first=next(i for i,line in enumerate(pbody) if re.match(part_pattern,line['text']));stem=pbody[:first]
  else: stem=[];pp,sp=[('',pbody)],[('',sbody)]
  for (letter,qlines),(_,mlines) in zip(pp,sp):
   key=f't{topic}{roman}{letter}';assert key in allocations
   m=re.search(r'\((\d+)\)\s*$',qlines[-1]['text']);assert m,(key,qlines[-1]);marks=int(m[1]);parts=allocations[key]
   if parts: assert sum(parts)==marks
   q=strip_leading(qlines,part_pattern) if letter else [dict(x) for x in qlines]
   q[-1]['text']=re.sub(r'\s*\(\d+\)\s*$','',q[-1]['text'])
   contracts.append({'sourceKey':key,'topic':topic,'paperAddress':f'Topic {topic} ({roman})'+(f'({letter})' if letter else ''),'schemePrintedQuestionLabel':slabel,'labelAnomaly':slabel!=roman,'totalMarks':marks,'publishedAllocations':parts,'question':block(q),'printedQuestionWithMark':block(qlines),'sharedStem':block(stem) if stem else None,'additionalContext':context.get(key),'scheme':block(mlines),'requirements':requirements[key],'requiredPaperXFigure':figure_by_question.get(f't{topic}{roman}'),'finiteSelection':False,'selectionReason':'No finite task-internal answer-choice pool. Required named features remain within the original task. One other sculpture/two other portraits are open examples, not fixed pools.','sourceCropAccepted':False,'controlEligible':False,'independentAcceptance':False,'releaseAccepted':False})
assert len(contracts)==34 and sum(x['totalMarks'] for x in contracts)==600
assert {x['sourceKey'] for x in contracts if x['labelAnomaly']}=={'t10iva','t10ivb','t10ivc'}
for topic in range(8,11):
 for roman in ['i','ii','iii','iv']: assert sum(x['totalMarks'] for x in contracts if x['paperAddress'].startswith(f'Topic {topic} ({roman})'))==50
rows={x['sourceKey']:x for x in contracts}
rows['t8ia']['namedCriteria']=[{'label':'vase type','marks':5},{'label':'use','marks':5}]
rows['t8ic']['publishedGroups']=[{'scope':'period','marks':7},{'scope':'three typical features','marks':13,'allocations':[5,4,4]}]
rows['t8iia']['exclusiveAwardRoutes']=[{'answer':'Libon of Elis','marks':10},{'answer':'Early Classical','marks':10},{'answer':'Classical','marks':7}]
rows['t8iiia']['namedCriteria']=[{'label':'god','marks':5},{'label':'identifying evidence','marks':5}]
rows['t10ia']['namedCriteria']=[{'label':label,'marks':3} for label in ['aa','c','f','g','k']]
rows['t10iiib']['publishedGroups']=[{'scope':'first other portrait chosen','marks':13},{'scope':'second other portrait chosen','marks':12}]
hits=[]
for topic in range(8,11):
 for line in section(paper,topic):
  if re.search(r'\b(?:choose|either|one of|any\s+(?:one|two|three|four|five|\d+)|answer\s+(?:one|two|three|four|five|\d+))\b',line['text'],re.I): hits.append(line)
assert not hits,hits
inventory=json.loads((ROOT/'original-input-inventory.json').read_text());sources=[{k:x[k] for k in ['path','bytes','sha256','pages','textSha256']} for x in inventory['records'] if '/LC008ALP' in x['path']]
assert len(sources)==3
for x in sources: assert digest(pathlib.Path(x['path']).read_bytes())==x['sha256']
history=json.loads((ROOT/'higher-history-source-contracts.json').read_text())
record={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SOURCE_ONLY34_HIGHER_ART_PHILOSOPHY_CONTRACTS_NO_CROPS_OR_IMPORT','scope':'2012Higher Topics8–10;34 candidate source tasks across12 optional50-mark questions,600 available marks, not the300 examination total.','originalVisualReviewSha256':digest((ROOT/'actual-original-page-review.json').read_bytes()),'sources':sources,'generalScheme':history['generalScheme'],'scriptSha256':digest(pathlib.Path(__file__).read_bytes()),'priorExposure':'All72 original physical pages reviewed; current authored inventory revealed zero2012cards. Current shared heading labels/provider catalogue read, but no current2012 authored content,2012 per-card filings or old2012 proposals.','contracts':contracts,'selectionScanHits':hits,'remaining':['Derive and inspect own source crops, including all eight PaperX images and necessary context.','Validate picture labels/caps, particularly E aa as one road; reconcile own regions with shared image augmentation.','Independently review source boundaries, every published constraint and all25 categories.','Decide truthful current discovery filings without changing shared taxonomy.','Current approved reader/control/runtime/UI acceptance and serialized release remain open.']}
assert not OUTPUT.exists();OUTPUT.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'sha256':digest(OUTPUT.read_bytes()),'tasks':len(contracts),'questionContexts':len(context),'imageTasks':sum(bool(x['requiredPaperXFigure']) for x in contracts),'sourceLabelAnomalies':[x['sourceKey'] for x in contracts if x['labelAnomaly']]}))
