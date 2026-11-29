"""Review evidence only. No production files, network, rendering or heavy work."""
import datetime, hashlib, json, pathlib, re, shutil, subprocess, unicodedata

P = pathlib.Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
U = P / 'REVIEW/2026-11-19-lcvp-r7-2023-2024'
N = '/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119'
CACHE = pathlib.Path('/Users/alexlinehan/Documents/Nextstepuni-Maths-Launch-Integration-20261030/tmp/pdfs/lcvp-review')
def sha(b): return hashlib.sha256(b).hexdigest()
def norm(s): return ' '.join(unicodedata.normalize('NFKC', s).split())
inp = json.loads((U/'independent-input.json').read_text())
extracts = json.loads((U/'second-reader-source-extracts.json').read_text())
hints = json.loads((U/'second-reader-filing-hints.json').read_text())
cards = {c['id']:c for c in inp['cards']}
raw = subprocess.check_output(['git','-C',N,'show',inp['main']+':scripts/markbank/authored/lcvp.json'])
live = json.loads(raw)
if isinstance(live,dict): live=live['cards']
liveids={c['id']:c for c in live}; concepts={c['conceptId'] for c in live}
assert len(live)==518
assert sha(raw)=='fffce0f1e7d347efc6835510377b27cfdc11105d540e8bd416e9556b79ae460f'
HEAD={
 'av':'link-modules-common-audio-visual',
 'intro':'link-modules-common-1-introduction-to-working-life',
 'job':'link-modules-common-1-job-seeking-skills',
 'skills':'link-modules-common-2-enterprise-skills',
 'activity':'link-modules-common-2-an-enterprise-activity',
 'business':'link-modules-common-2-local-business-enterprises',
 'community':'link-modules-common-2-local-voluntarycommunity-enterprises',
}
FIXED='The scheme prints no answer for this part.'
rows=[]
def add(key,pp,sp,alloc,reason,parts,controls,r4=None,paper_note=None):
 c=cards['lcvp-'+key]; year=c['year']; ps=[x for x in extracts if x['year']==year and x['kind']=='exampapers' and x['physicalPage'] in pp]; ss=[x for x in extracts if x['year']==year and x['kind']=='markingschemes' and x['physicalPage'] in sp]
 assert {x['physicalPage'] for x in ps}==set(pp); assert {x['physicalPage'] for x in ss}==set(sp)
 assert any(norm(c['questionText']) in norm(x['text']) for x in ps),(key,'question source')
 for q in alloc: assert q in norm(' '.join(x['text'] for x in ss)),(key,'allocation source',q)
 asks=[]
 for j,(span,marks,head,why,assessment) in enumerate(parts):
  span=span or c['questionText']; assert norm(span) in norm(c['questionText']),(key,span)
  cid=c['id'] if j==0 else c['id']+'-'+str(j+1)
  concept=c['conceptId'] if j==0 else c['conceptId']+'-r7-part-'+str(j+1)
  assert j==0 or (cid not in liveids and concept not in concepts)
  asks.append({'id':cid,'conceptId':concept,'identityStatus':'existing live identity preserved' if j==0 else 'proposed new identity, collision checked at pinned main','sourceQuestionSpan':span,'marks':marks,'headingIds':[HEAD[head]],'headingReason':why,'assessment':assessment,'fullQuestionContextRequired':c['questionText'],'precedingContextRequired':c['stem']})
 assert sum(x['marks'] for x in asks)==c['totalMarks']
 assert len({x['id'] for x in asks})==len(asks)
 missing=[]
 for target,scope,detail in r4 or []:
  missing.append({'askId':asks[target]['id'],'scope':scope,'finding':detail,'fixedLine':FIXED,'treatment':'printed marks with fixed-line criterion; retain every original marking direction' if scope=='whole' else 'retain all printed models; scoped fixed-line last notice with zero additional marks','archiveRecheck':'Not performed: SEC archive remains blocked; cached-source evidence only.'})
 rows.append({'liveId':c['id'],'liveConceptId':c['conceptId'],'liveInternalTopicId':c['topicId'],'printedAddress':c['questionRef'],'literalPaperQuestion':c['questionText'],'precedingContext':c['stem'],'existingTotalMarks':c['totalMarks'],'paperPrintedMarksNote':paper_note or 'Part allocation corroborated against original paper and scheme; see complete source pages.','decision':'split' if len(asks)>1 else ('retain-pending-shared-treatment' if key=='2023-cl-a6' else 'retain-whole'),'reason':reason,'printedAllocationQuotes':alloc,'asks':asks,'choiceAndLinkageControls':controls,'r4':missing,'paperPhysicalPages':pp,'schemePhysicalPages':sp,'schemePrintedPages':[p-1 for p in sp],'paperEvidence':ps,'completeSchemePageEvidence':ss,'hintEvidence':next(x for x in hints['rows'] if x['id']==c['id'])})

add('2023-cl-a6',[3,5,6,7],[5],
 ['Award 6 marks to all candidates due to the incorrect positioning of this question under the heading for Part 2 rather than for Part 3.','Three valid reasons','2 x 3 marks (0/3)'],
 'One printed audiovisual ask. The final scheme awards six marks to everyone for a misplaced question; its subordinate figures cannot replace that unconditional award. Leave the already-pending shared treatment intact.',
 [(None,6,'av','Recalls Odhran’s actions in the audiovisual sequence.','Unconditional six-mark historical award; no new scoring implementation proposed.')],
 ['Retain all eight printed models and both conflicting subordinate figures, Three valid reasons and 2 x 3 marks (0/3).','Paper page 6 places A6 after Part 2 on page 5; Part 3 starts page 7. Preserve the scheme correction.','Existing card binds LC462CLP031EV.mov; prior LIVE-TREATMENTS-HANDOFF.md records pending shared scoring and source work. This review neither re-fetches nor independently verifies a replacement recording.'])

add('2023-cl-b2ii',[9,11],[6,7],['Three valid points- no repetition of points','Must have one advantage and one disadvantage and one other','3 x 2 marks (1 + 1)'],
 'The third response can come from either category, so neither category has a fixed independent maximum. Keep the constrained three-response choice together.',
 [(None,6,'intro','Tests employees’ advantages and disadvantages of remote working.','Three responses at 2 marks each, with 1+1 within each.')],
 ['One advantage, one disadvantage, one other from either pool; no repetition.','Preserve all ten advantage and seven disadvantage models across scheme pages 6–7.','Retain the complete Ballyfert case, paper page 9.'])

add('2023-cl-b3i',[9,12],[7],['2 x 3 mark (1+1+1)','1m for type','1m for example','1m for advantage','Any relevant advantage – no repetition'],
 'Three distinct printed instructions ask for types, examples and advantages. The scheme names one mark for each component for both research methods: 2+2+2.',
 [('Identify two different types of research that may have been used by the Community Development Committee',2,'skills','Identifies research methods.','Two types at one mark each.'),('and give an example of each.',2,'skills','Applies research methods through examples.','One example for each of the same two types, one mark each.'),('Give an advantage of each method.',2,'skills','Evaluates research methods.','One advantage per same method at one mark each.')],
 ['Keep both selected types visible for examples and advantages; do not invent an automatic cross-card deduction.','Retain Primary/Field and Secondary/Desk, seven primary examples and four secondary examples plus etc.','No repetition of advantages. Keep complete Ballyfert case.'],
 [(2,'whole','Only Any relevant advantage – no repetition is supplied; no advantage model is printed.')])

add('2023-cl-b3ii',[9,12],[7,8],['Three valid areas','3 x 2 (1 + 1) mark','No marks for headings'],
 'The opening sentence is context. The student describes three chosen planning areas; the scheme gives no separately awarded naming task.',
 [(None,6,'activity','Tests planning the committee’s enterprise activity.','Three described areas at 2 marks each (1+1); zero for headings alone.')],
 ['Exclude areas already mentioned in the case. Preserve the complete case.','Keep all seven models; source continues onto scheme page 8. No marks for headings.'],
 [(0,'partial','Option 3 is only Advertising. Because headings earn no marks, its required description is absent; retain the heading and scope the notice to that missing description.')])

add('2023-cl-c2a',[19],[11],['Two valid duties','2 x 2 (1 + 1)'],
 'The committee sentence supplies context; the sole answered task is explaining two secretary duties. No separate award for the setup.',
 [(None,4,'skills','Tests the committee secretary’s duties.','Two duties at 2 marks each, 1+1.')],
 ['Preserve all seven printed duty models and the careers-exhibition stem.','Retain the paper’s committe spelling; the scheme spells committee.'])

add('2023-cl-c2d',[19,21],[12],['3 x 3 marks','(1+1+1)','Name & Explain'],
 'One task describes three other development stages. Name & Explain accompanies three unlabelled one-mark components; it does not explicitly assign one mark to naming and two to explaining. Do not invent that separate allocation.',
 [(None,9,'skills','Tests stages of team development.','Three stage descriptions at 3 marks each, printed 1+1+1.')],
 ['Forming is given, not an additional answer. Preserve full Storming, Norming and Performing models.','Keep paper team development and scheme group development wording distinct.'])

add('2023-cl-c3c',[22,23],[14],['Three valid points','3 X 2 marks (1+1)','No repetition of expansions'],
 'Identify and explain describes each chosen benefit, but the scheme does not allocate the two marks separately to those semantic tasks. Preserve the three-response card.',
 [(None,6,'business','Tests business benefits of social media.','Three benefits at 2 marks each, 1+1.')],
 ['Keep all eight models; no repetition of expansions.'])

add('2023-cl-c3d',[22,24],[14],['3 x 3 marks (1 + 1 + 1)'],
 'Negative reviews are context, followed by one question about improving online reputation. The scheme gives marks to three responses.',
 [(None,9,'business','Tests improving a business’s online reputation.','Three responses at 3 marks each, 1+1+1.')],
 ['Keep all eight printed action models. Their brevity alone is not absence of an answer.'])

add('2023-cl-c4b',[25],[15],['Two valid reasons','2 x 2 marks (1+1)'],
 'Consider the location supplies the selected-business context, with no separate naming mark. The answered task is outlining two reasons.',
 [(None,4,'business','Tests reasons for a local business’s location.','Two reasons at 2 marks each, 1+1.')],
 ['Retain the chosen local business and all six source models.'],
 [(0,'partial','Option 4 Legal/Environmental issues is only a category; no particular reason linking it to the chosen location is printed. Retain all other printed reasons, including terse but actual reasons such as Availability of suitable workforce.')])

add('2023-cl-c4d',[25,27],[16],['Three methods explained','3 x 3 marks (1+1+1)','No repetition of reasons','1 for Method','1 for Explanation of Method','1 for reason of choosing Method'],
 'Explain methods is one printed task worth two marks per method (method plus explanation). Give reasons for choosing is the second separately allocated task worth one per method: 6+3.',
 [('Explain three methods a business may use to evaluate its success.',6,'business','Tests methods of evaluating business success.','Three method-and-explanation responses at 2 marks, 1+1.'),('Give reasons why the business may have chosen these methods.',3,'business','Justifies selected business evaluation methods.','Three distinct reasons at one mark each, matched to the same methods.')],
 ['Preserve all eight printed indicator/method models, including full slash alternatives.','No repetition of reasons; retain the same three methods as preceding context.'],
 [(1,'whole','The eight models describe success indicators or comparisons, but print no separate reason for selecting each method. Preserve them as method guidance; do not invent the missing justifications.')])

add('2023-cl-c5d',[28,30],[18],['3 answers','3 x 3 marks (1+1+1)','Statement & 2 expansions'],
 'The paper asks what employers can do, then separately asks Explain your answers. The scheme expressly labels one statement and two expansions within each three-mark response, supporting 3+6.',
 [('What can an employer do to attract potential employees to their organisation?',3,'intro','Tests employment offers that attract workers.','Three action statements at one mark each.'),('Explain your answers.',6,'intro','Explains employment offers that attract workers.','Two one-mark expansions for each of the same three statements.')],
 ['Keep the recruitment-shortage sentence and workplace stem with both parts.','Preserve all fifteen action models, with their printed examples and clarifications.','Link explanation to the same three actions; no invented cross-card scoring rule.'],
 [(1,'partial','The scheme requires two expansions for each statement but supplies bare actions for options 1, 3, 5, 7, 8, 9, 10, 11, 14 and 15, and does not give two expansions for every other option either. Retain all examples/clarifications it does print; scope the notice to missing expansions, not the action pool.')])

add('2023-cl-c6a',[31],[19],['1m for subject, 1m for operation of business','Two subjects named (1 +1)','How the subject was useful in understanding the operation of the business (1+1)'],
 'Naming two subjects and outlining each subject’s business usefulness are separate printed instructions and separately allocated components: 2+2.',
 [('Name two Leaving Certificate subjects you are studying',2,'business','Selects subjects used to understand business operations.','Two subjects at one mark each.'),('and outline how both would be useful in helping you to understand the operation of a business.',2,'business','Connects school subjects to business operations.','One usefulness statement for each named subject, one mark each.')],
 ['Retain the full visit-out/visit-in stem and the same two chosen subjects on the second part.','The scheme gives only criteria; do not invent subjects or usefulness examples.'],
 [(0,'whole','Two subjects named is a criterion with no example subject.'),(1,'whole','How the subject was useful is a criterion with no model usefulness answer.')])

add('2023-cl-c6d',[31,33],[19],['3 x 3 marks (1 + 1+ 1)'],
 'State and explain is not assigned separate semantic marks by the scheme. Keep one response set at the printed 3×3 allocation.',
 [(None,9,'skills','Tests why an organised learning activity should be evaluated.','Three reasons at 3 marks each, 1+1+1.')],
 ['Preserve all six printed evaluation suggestions and the visit context.','The whole-question business hint does not replace the part’s evaluation skill.'],
 [(0,'partial','Suggestions 2 Skills learned/improved, 3 Recommendations for improvement/what would you do better and 4 How they worked as a team state areas for evaluation but do not explain the reason for evaluating them. Retain all six suggestions and scope the notice to missing explanations.')])

add('2023-cl-c7b',[34],[20],['1m for enterprise e.g. Fast food restaurant','3 X 2 marks (1 + 1) impacts on stakeholders','Statement & expansion'],
 'Identify one enterprise and explain stakeholder impacts are separately answered and expressly allocated 1+6. The impacts remain one three-response choice.',
 [('Identify an enterprise that has an active CSR policy',1,'business','Identifies an enterprise with a CSR policy.','One enterprise at one mark.'),('and explain how this policy impacts on the stakeholders (e.g. employees, suppliers etc.) of this enterprise.',6,'business','Tests CSR effects on business stakeholders.','Three stakeholder impacts at 2 marks each, 1+1.')],
 ['Retain the chosen enterprise on the second part.','Keep the printed Fast food restaurant example; do not replace it with an invented named company or call the entire answer absent.','Preserve all seven stakeholder models.'])

add('2023-cl-c7d',[34,36],[21],['4 x 2 marks (1 +1)','Statement and expansion','Any relevant example that supports a workplace where employees feel respected and included.'],
 'One task asks for four outlined action examples. Statement and expansion are components of each example, not two separately printed tasks.',
 [(None,8,'intro','Tests actions supporting inclusion in the workplace.','Four examples at 2 marks each, statement plus expansion.')],
 ['Preserve all thirteen suggested examples, list not exhaustive and Etc.','Keep every printed detail; do not manufacture expansions.'],
 [(0,'partial','Options 3 Pay equity, 4 Mix up teams, 5 Wheel chair accessibility, 7 Multilingual signage and 11 Workplace crèche print a statement only, without its required expansion. Scope the notice to these missing expansions; retain the complete pool.')])

add('2024-cl-b3iii',[9,12],[5],['4 marks – Option 1m','+ 3 valid reasons 3@1m'],
 'The selected option and reasons are separate printed questions and separately allocated 1+3. Each remains an open choice, with the reasons linked to the selected route.',
 [('Which option would you recommend for Sandra?',1,'business','Chooses between two business development options.','One option at one mark.'),('Give reasons for your choice.',3,'business','Justifies the chosen business development option.','Three valid reasons at one mark each, within selected route.')],
 ['Preserve full So Soft by Sandra case and the sentence giving both options.','Retain six sale-route and eight department-store-route reasons. The student chooses one route; do not add both routes together.'],
 paper_note='Paper page 12 prints 14 marks for all B3 parts together; scheme page 5 allocates four to (iii).')

add('2024-cl-c1bi',[16],[6],['Type of Research 1m','Explanation 3@1m','Type of Research = Desk/Secondary (1m)'],
 'The research term and its explanation are separate printed questions with explicit allocations 1+3.',
 [('What is the term used to describe this type of market research?',1,'skills','Identifies the research method shown by published data.','One term at one mark; Desk/Secondary.'),('Explain your answer.',3,'skills','Explains the research method shown by published data.','Three one-mark explanation components from the full printed model.')],
 ['Retain the original table and source attribution: Forecast Growth in Irish Economy, 2022–2025, 9.5/2.9/2.6/2.3, centralbank.ie 2023.','Preserve the complete definition of desk research after reveal.','Carry the chosen term and original table into the explanation part.'],
 paper_note='Paper page 16 gives six marks for C1(b)(i)–(ii) together; scheme page 6 assigns four to (i), 1+3.')

add('2024-cl-c2d',[19,21],[8,9],['9 marks 3@3m (1 + 1 + 1)','Method, expansion, and reason method chosen','No repetition of reason allowed'],
 'Two printed tasks: describe the methods (method plus expansion), then justify each selection. The three named one-mark components support 6+3.',
 [('Describe three methods that could be used to evaluate the visit in.',6,'skills','Tests methods for evaluating an organised learning activity.','Three method-and-expansion responses at 2 marks, 1+1.'),('Give one reason for each method chosen.',3,'skills','Justifies selected evaluation methods.','One reason for each of the same three methods, one mark each.')],
 ['Preserve all seven full models over scheme pages 8–9, including explanations and selection reasons.','No repetition of reasons. Keep visit-in stem and same three chosen methods.'])

add('2024-cl-c3d',[22,24],[10],['9 marks 3@3m (1 + 1 + 1)','Challenge/Issue 1m + 2 ways to overcome 1m, 1m'],
 'Identifying issues and explaining ways to overcome them are separate printed instructions with explicit allocations: three issues at one mark and two one-mark ways for each, 3+6.',
 [('Identify three issues that might arise in local communities.',3,'community','Identifies issues affecting local communities.','Three issues at one mark each.'),('Explain how these issues may be overcome.',6,'community','Applies ways of addressing local community issues.','Two distinct ways for each of the same three issues, one mark each.')],
 ['Retain the same three chosen issues with the second part.','Preserve the full seven-row issue/ways table and Any other relevant point.','The scheme requires two ways per issue, not one way with two invented expansions.','Housing shows Discussion with council/politicians. Preserve this wording; do not automatically count the slash as two independent actions.'],
 [(1,'partial','For Education/school places the only model is Contact Dept. of Education to increase places. A second way is not printed. Retain this model and every other table row; scope the notice to the missing additional way.')])

add('2024-cl-c5c',[28,29],[13],['Identify the Resource = 1m','Why needed = 1m','6 marks 3@2m (1 + 1)','Any relevant statement why the resource is needed for the Apprenticeship Fair'],
 'The two printed tasks identify resources then explain why each is needed; the scheme names one mark for each, three times: 3+3.',
 [('Identify the resources needed to run this Apprenticeship Fair.',3,'activity','Identifies resources for the class’s enterprise activity.','Three resources at one mark each.'),('Outline why each resource is needed.',3,'activity','Justifies resources for the class’s enterprise activity.','One reason for each of the same three resources, one mark each.')],
 ['Retain the full Apprenticeship Fair stem and same three resources.','Preserve all six resource models and every printed example.','Any reason must relate to the Apprenticeship Fair.'],
 [(1,'partial','Options 1 Exhibitors, 3 Materials, 4 Facilities and 5 Finance list people/items/examples without a model explaining why they are needed. Options 2 and 6 do supply purpose clauses. Keep all six and scope the fixed-line notice to absent reasons.')])

add('2024-cl-c6c',[31,32],[14],['6 marks 3@2m (1 + 1)'],
 'The opening four-day sentence is context. One task describes three employee benefits; no separate allocation for a second task.',
 [(None,6,'intro','Tests employees’ benefits from a four-day working week.','Three benefits at 2 marks each, 1+1.')],
 ['Keep all six printed benefit models. The scheme hyphenates four-day; the paper does not.'])

add('2024-cl-c7d',[34,36],[16],['9 marks 3@3m (1 + 1 + 1)'],
 'Although the paper asks for actions and explanation, the scheme gives only three unlabelled one-mark components per response. Unlike 2023 C5(d), it does not print Statement & 2 expansions. Keep the combined nine-mark card rather than infer a 3+6 division.',
 [(None,9,'intro','Tests employment practices that retain staff.','Three responses at 3 marks each, printed 1+1+1.')],
 ['Retain the staffing-shortage context and all fourteen printed actions/examples.','No automatic semantic reassignment of the three components.'],
 [(0,'partial','For actions 5 work from home, 6 holidays, 7 promotions, 8 upskilling, 10 inclusive hiring and 11 respect/fairness/equality, no explanatory expansion accompanies the action. Retain all fourteen models, including their examples, and scope the notice to the missing explanations.')])

assert len(rows)==22
allasks=[a for r in rows for a in r['asks']]
assert len(allasks)==33 and len({a['id'] for a in allasks})==33
assert sum(a['marks'] for a in allasks)==149
for r in rows:
 c=liveids[r['liveId']]
 assert c['conceptId']==r['liveConceptId'] and c['topicId']==r['liveInternalTopicId']
 assert r['asks'][0]['id']==c['id'] and r['asks'][0]['conceptId']==c['conceptId']
for a in allasks:
 assert len(a['headingReason'].split())<=12
allowed={h for g in json.loads((P/'standard-model/stage1r/lists/lcvp.json').read_text())['groups'] for h in g['topics']}
assert all(set(a['headingIds'])<=allowed for a in allasks)

# Only contacts actually viewed in this assignment are copied. No rendering.
seen={2023:{'paper':[1,2,3,5,6,7,8,9],'scheme':[2,3,4,5,6]},2024:{'paper':[3,4,5,6,7,8,9],'scheme':[2,3,4]}}
evidence=U/'second-reader-evidence'; evidence.mkdir(exist_ok=True)
images=[]
for year,kinds in seen.items():
 for kind,ns in kinds.items():
  for n in ns:
   src=CACHE/f'{year}-main'/(f'{kind}-{n:02d}.png');dest=evidence/f'{year}-{kind}-{n:02d}.png';shutil.copyfile(src,dest)
   images.append({'originalCachedPath':str(src),'reviewCopy':str(dest),'sha256':sha(dest.read_bytes()),'year':year,'kind':kind,'physicalPages':list(range(4*n-3,4*n+1)),'actuallyViewed':True})
assert len(images)==23
sources={}
for x in extracts:
 p=pathlib.Path(x['path']); assert sha(p.read_bytes())==x['sha256']
 sources[x['path']]={'path':x['path'],'resolvedPath':x['resolvedPath'],'sha256':x['sha256']}
out={
 'frozenAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'independent second-reader proposal frozen before root comparison; not approval or release clearance',
 'mainPin':inp['main'],'liveAuthoredFileSha256':sha(raw),'inputSha256':sha((U/'independent-input.json').read_bytes()),
 'scope':'22 selected June English-version live LCVP cards, 2023/2024; heuristic flags are not a complete sitting census.',
 'exposure':'I saw existing card bodies, internal topic hints and earlier related source reviews; A6 shared-treatment issue was known. I did not open root decisions or another reader’s decisions for this packet. This is an independent source decision, not pristine blindness. Immutable pre-existing main Atlas hints were consulted as evidence after source reading.',
 'rules':['PLAN R4, R7, R9, R12','CARD-STANDARD sections 3, 5, 9','standard-model/stage1/READING.md'],
 'summary':{'liveCardsRead':22,'splitCards':sum(r['decision']=='split' for r in rows),'retainedWhole':sum(r['decision']=='retain-whole' for r in rows),'retainedPendingSharedTreatment':1,'proposedAsks':33,'marksPreserved':149,'liveIdsAndConceptIdsPreserved':22,'newProposedIds':11,'wholeR4Notices':sum(n['scope']=='whole' for r in rows for n in r['r4']),'partialR4Notices':sum(n['scope']=='partial' for r in rows for n in r['r4']),'sourcePDFs':len(sources),'cachedContactImagesActuallyViewed':len(images)},
 'limitations':['No production/card/filing changes. No browser or scoring check.','No SEC/network request: R4 archive recheck remains outstanding under the existing blocked-archive handling.','No rendering, build or heavy command; original cached contacts and lightweight local PDF text/hash reads only.','A6 unconditional-award and wrong-recording issues remain with the already-pending shared treatment; no replacement media verification or scoring was invented.','Proposed identifiers and headings require parent comparison and any live-change approval; this packet applies nothing.'],
 'sources':list(sources.values()),'images':images,'decisions':rows}
(U/'second-reader.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'file':str(U/'second-reader.json'),'sha256':sha((U/'second-reader.json').read_bytes()),'summary':out['summary']},indent=2))
