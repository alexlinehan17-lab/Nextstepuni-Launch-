from pathlib import Path
import json,re,hashlib,datetime
r=Path(__file__).parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
regions=json.loads((r/'regions.json').read_text());R={x['key']:x for x in regions};assert len(R)==15 and all(x['actuallyInspected'] for x in regions)
for x in regions:assert sha(Path(x['imagePath']))==x['imageSha256'] and x['normalizedReconstructionTextExact']
norm=lambda s:' '.join(s.split())
general=norm(R['general-valid-points']['text']);assert general=='N.B Candidates may make valid points other than those listed in these notes'
quote=re.sub(r'^\(i\)\s*','',norm(R['plague-quotation']['text']))
def material(keys,scheme=False):
 rows=[R[k] for k in keys]
 d={'kind':'source-question','label':'ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION','title':'The original marking guidance for this question' if scheme else 'The printed question and necessary context','pages':list(dict.fromkeys(x['pdfPage'] for x in rows)),'regions':[{'p':x['pdfPage'],'r':x['region']} for x in rows],'sourceFileid':'LC008ALP000EV','attribution':'SEC Leaving Certificate Classical Studies 2011 Higher Level — © State Examinations Commission.','presentationNote':'The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.'}
 if scheme:d['documentKind']='scheme'
 return d
tasks=[('t1ia','i','a',35,[12,12,11]),('t1ib','i','b',15,[8,7]),('t1iia','ii','a',40,[10,20,10]),('t1iib','ii','b',10,[]),('t1iii','iii','',50,[13,13,12,12]),('t1iv','iv','',50,[17,17,16])]
cards=[];contracts=[]
for ident,roman,letter,total,allocations in tasks:
 raw=norm(R[ident+'-question']['text']);q=re.sub(r'^\('+roman+r'\)\s*','',raw);q=re.sub(r'\s*\('+str(total)+r'\)\s*$','',q)
 if ident=='t1iii':q=q.replace('(Bury and Meiggs) ','(Bury and Meiggs)\n\n',1)
 assert norm(q)==re.sub(r'\s*\('+str(total)+r'\)\s*$','',re.sub(r'^\('+roman+r'\)\s*','',raw))
 schemes=[ident+'-scheme-1',ident+'-scheme-2'] if ident=='t1iia' else [ident+'-scheme']
 source='\n'.join(R[k]['text'] for k in schemes);match=re.search(r'\b'+str(total)+r' marks\b',source);assert match
 source=source[match.start():].strip()
 # Preserve printed paragraphs; remove only PDF line wrapping within paragraphs.
 guidance='\n\n'.join(norm(p) for p in re.split(r'\n[ \t]*\n+',source) if p.strip())
 assert norm(guidance)==norm(source)
 if ident=='t1iib':
  rows=[{'id':'guidance','kind':'point','verbatim':guidance,'marks':None},{'id':'other-valid-points','kind':'point','verbatim':general,'marks':None}]
  assessment='Published whole10 with no component split: questionTotal/reference. No invented per-sentence award or fake model point.'
 elif ident=='t1iia':
  rows=[{'id':key,'kind':'criterion','verbatim':label,'marks':marks,'permittedMarks':list(range(marks+1)),'contextNote':(guidance+'\n\n'+general if i==0 else general)} for i,(key,label,marks) in enumerate([('line-up','Line-up',10),('progress','Progress',20),('conclusion','Conclusion',10)])]
  assessment='One40-mark account with exactly three named published criteria10/20/10. Complete two-page guidance appears before assessment. No separate cards or sentence prices.'
 else:
  assert sum(allocations)==total
  rows=[{'id':'response','kind':'criterion','verbatim':guidance,'marks':total,'permittedMarks':list(range(total+1)),'publishedAllocations':True,'parts':[{'id':'allocation-'+str(i+1),'verbatim':str(m),'marks':m,'permittedMarks':list(range(m+1))} for i,m in enumerate(allocations)],'contextNote':general}]
  assessment='Complete task before neutral published allocation controls. Source publishes maxima '+','.join(map(str,allocations))+'; intermediate integer practice placements are explicit user assessments, not printed SEC descriptors or assigned prices for named examples. No any-N checklist.'
 c={'id':'clas-2011-hl-'+ident,'subjectId':'classical-studies','level':'higher','year':2011,'section':'Topic 1('+roman+')','topicId':'classical-studies-legacy-1','conceptId':'2011-higher-athens-'+ident,'questionRef':'2011 HL Topic 1('+roman+')'+(' Q('+letter+')' if letter else ''),'questionText':q,'totalMarks':total,'coversAsks':1,'tariffModel':{'kind':'questionTotal' if ident=='t1iib' else 'fixed'},'rows':rows}
 questions=[ident+'-question']
 if ident in ['t1ia','t1ib']:c['stem']=quote;questions.insert(0,'plague-quotation')
 if ident=='t1ib':c['stem']='Context: The passage concerns the Great Plague of 430 BC in Athens.\n\n'+quote
 if ident=='t1iib':c['answerPresentation']='reference'
 c['sourceMaterial']=material(questions);c['additionalSourceMaterials']=[material(schemes+['general-valid-points'],True)];cards.append(c)
 contracts.append({'id':c['id'],'totalMarks':total,'questionRegions':questions,'schemeRegions':schemes+['general-valid-points'],'publishedAllocations':allocations,'proposedAssessment':assessment,'wholeTaskAndCompleteGuidance':True,'independentAcceptance':False})
assert len(cards)==6 and sum(c['totalMarks'] for c in cards)==200
findings={
 'S1':'Two original2011Higher PDFs bound by full SHA and exact fileID; no audio/video. Actual hosted links remain a release gate.',
 'S2':'Four original complete pages and15 own crops actually inspected. Mantinea40 guidance continues across schemePDF3 and4. Every normalized endpoint reconstructs original text exactly; all positive extents.',
 'S3':'Every full source task and its printed mark available; both shared Thucydides quotation and complete Nicias quotation retained. No diagram necessary. Approved four-mode readers not yet run.',
 'S4':'Both plague tasks carry full quotation/attribution; historian task additionally carries clearly separated neutral Great Plague of430BC inAthens context from sibling(a), without its assessed command or35marks. Nicias discussion carries complete Bury/Meiggs quote and opinion framing; Mantinea/Agis named explicitly. No unsupported snippets.',
 'S5':'Six separately marked tasks:35+15,40+10,50,50. Whole-paper group/choice requirements do not produce combinations. Named10/20/10 rubric components remain within one account.',
 'S6':'No gaps, word bank or supplied-grid answer. Original punctuation retained, only separate task-number/mark labels removed from question prose.',
 'S7':'No question table. Scheme comma-separated allocation maxima retained; lengthy indicative narrative is not converted into invented checklist items.',
 'S8':'Four unnamed allocation groups use the exact printed maxima; named Mantinea components10/20/10 are separate criteria in one card. No any-N response expansion or price per example.',
 'S9':'Complete general valid-other-points instruction accompanies each task. Shared quotation deliberately repeats for both independent plague cards; scoring pools remain per task.',
 'S10':'No authoring-status text in the student card. Original wee typo and Persian fleet wording remain exactly as printed; do not silently repair source discrepancies. Source-only qualification stays in review evidence.',
 'S11':'Exact35=12+12+11,15=8+7,40=10+20+10,whole10,50=13+13+12+12,50=17+17+16. Allocation maxima are explicit; no invented intermediate band descriptors. Paper300 selection is distinct from200 optional practice marks.',
 'S12':'No scheme illustration or required drawing. General note and all page continuations retained in readers.',
 'S13':'King Agis10 has a whole published total and no split, so reference/questionTotal. Other five preserve actual published splits; no confidence-only substitute for explicit allocations.',
 'S14':'Nicias and Persian discussions retain discussion-not-facts instruction and complete qualifying prose. Every long plague symptom/social-effect paragraph remains illustrative, not sentence-level scored answers.',
 'S15':'Each paragraph belongs to its exact2011 task; Mantinea continuation is joined in source order. No2010 scoring instruction imported. Both historical oddities retained as source, without fabricated correction.',
 'S16':'Full long plague and Nicias source spans inspectable. Crops actually viewed at native rendering; phone/laptop fit/200percent and scrolling remain mandatory runtime gates.',
 'MATHS':'No maths/formula. Original print remains available.',
 'O1':'Original smart quotation marks/apostrophes and source superscript day suffixes preserved by text extraction; no replacement-box glyphs observed in native crops.',
 'O2':'No accounting. Nicias’/Thucydides’ and every quoted apostrophe retained from own PDF.',
 'O3':'Complete guidance and neutral/named allocation controls need approved normal/Study four-mode browser proof before acceptance.',
 'O4':'No app-added underlining introduced; approved existing frame required.',
 'T1':'Task totals fixed separately; no200mark card, no arbitrary subdivision of unnamed development allocations by individual facts. Aggregate/missing-placement semantics need existing published-allocation control regression.',
 'T2':'Nicias opinion includes extent of responsibility and underlying enterprise, with all source qualifications; historian task requires specific references. No bare stance earns full marks automatically.',
 'T3':'No inferred numeric shares. Only explicit12/12/11,8/7,10/20/10,13/13/12/12,17/17/16. Whole10 receives no invented component allocation.',
 'T4':'Five scored cards require explicit placements within own published maxima; invalid values and incomplete callbacks must be rejected/kept unassessed. Whole10 reference must not manufacture a numeric award.'}
template=json.loads((r.parent/'classical-2026-ordinary-extended-next-20261203/audit-25-source-checks.json').read_text());assert len(findings)==25
for c in template['categories']:c['sourceDisposition']=findings[c['id']];c['releaseAccepted']=False
template['scope']='Six2011Higher Athens source proposals. Four complete pages and15 native crops actually inspected; original-source independent reconciliation and runtime/visual/live gates open.'
for name,value in [('cards-source-proposal.json',cards),('assessment-contracts.json',contracts),('audit-25-source-checks.json',template)]: (r/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
packet={'at':stamp,'status':'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED','tasks':6,'optionalPracticeMarks':200,'originalWholePaperMarks':300,'proposalSha256':sha(r/'cards-source-proposal.json'),'sourceRegionsSha256':sha(r/'regions.json'),'authorFilingFreezeSha256':sha(r/'author-filings-frozen.json'),'allocationContractsSha256':sha(r/'assessment-contracts.json'),'all25SourceCategoriesReviewed':True,'runtimeImported':False,'originalSourceExposureQualification':'Four original pages read first; accidental cross-year Atlas exposure before written boundary freeze disclosed. Independent original-first derivation required. No2011 old authored/runtime objects used.'}
(r/'review-packet.json').write_text(json.dumps(packet,indent=2)+'\n');print(json.dumps(packet,indent=2))
