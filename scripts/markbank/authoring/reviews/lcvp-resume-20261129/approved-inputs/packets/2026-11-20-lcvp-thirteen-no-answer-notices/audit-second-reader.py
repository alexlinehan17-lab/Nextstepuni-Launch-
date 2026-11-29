from pathlib import Path
import json,hashlib,subprocess,datetime,copy,unicodedata,re
import fitz
U=Path(__file__).parent;R=U.parent;N='/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119';H=lambda b:hashlib.sha256(b).hexdigest();sha=lambda p:H(p.read_bytes());norm=lambda s:' '.join(unicodedata.normalize('NFKC',s).split());fixed='The scheme prints no answer for this part.'
expected={'proposal.json':'e37b242e7f05d78c7c38e1bd2db06f0c6522a19f2242c1a2d7d7cc542ea09997','proposed-cards.json':'a89d2f6c3ae08c22cdf2e8131f20b19f720014d3961023896bb48b4b7101ada2'}
for n,h in expected.items():assert sha(U/n)==h
frozenInputs={n:sha(U/n) for n in ['proposal.json','proposed-cards.json','proposed-filings.json','review.html','prepare-review.py','validation.json','approval-request.json']}
p=json.loads((U/'proposal.json').read_text());cards=json.loads((U/'proposed-cards.json').read_text());filings=json.loads((U/'proposed-filings.json').read_text());ids={c['id'] for c in cards};assert len(ids)==len(cards)==len(p['pairs'])==13
assert cards==[x['after'][0] for x in p['pairs']]
raw=subprocess.check_output(['git','-C',N,'show',p['main']+':scripts/markbank/authored/lcvp.json']);baseline=json.loads(raw);byid={x['id']:x for x in baseline};assert len(baseline)==518
results=[];inputs={};originals={};images={};sourcePages={};partial=whole=wholeRows=0
for pair in p['pairs']:
 b=pair['before'];a=pair['after'][0];cid=b['id'];assert b==byid[cid]
 assert {k:v for k,v in b.items() if k!='rows'}=={k:v for k,v in a.items() if k!='rows'}
 assert sum(x['marks'] for x in a['rows'])==b['totalMarks'];assert len({r['id'] for r in a['rows']})==len(a['rows'])
 if pair['scope']=='partial':
  partial+=1;assert a['rows'][:-1]==b['rows'];new=a['rows'][-1]
  assert new=={'id':'unprinted-answer','kind':'criterion','verbatim':fixed,'marks':0,'unprinted':True,'contextNote':pair['reason']}
  restored=copy.deepcopy(a);restored['rows'].pop();assert restored==b
  changes=['One final zero-mark unprinted notice; every existing row byte-equivalent as JSON values.']
 else:
  whole+=1;assert pair['scope']=='whole';assert len(b['rows'])==len(a['rows']);changes=[]
  restored=copy.deepcopy(a)
  for i,(old,new) in enumerate(zip(b['rows'],a['rows'])):
   assert new['verbatim']==fixed and new['unprinted'] is True
   assert new['contextNote']==f"Printed criterion: {old['verbatim']} {old.get('contextNote','')} The scheme gives marks for the response but supplies no model answer."
   assert {k:v for k,v in new.items() if k not in ['verbatim','unprinted','contextNote']}=={k:v for k,v in old.items() if k not in ['verbatim','unprinted','contextNote']}
   restored['rows'][i]=old;wholeRows+=1
   changes.append('Row '+old['id']+': fixed notice replaces criterion display; exact old criterion and guidance retained in contextNote; all controls unchanged.')
  assert restored==b
 d=Path(pair['sourceCensus']);sf=d/'census-second-reader.json';assert sha(sf)==pair['secondSha256'];s=json.loads(sf.read_text());inputs[str(sf)]={'sha256':sha(sf),'kind':'own original frozen full-source census'}
 rf=d/'census-root-frozen.json';assert sha(rf)==pair['rootSha256'];inputs[str(rf)]={'sha256':sha(rf),'kind':'other reader hash checked only, not needed for original-scope decision'}
 row=next(x for x in s['rows'] if x['existingId']==cid);assert len(row['asks'])==1 and row['asks'][0]['marks']==b['totalMarks']
 assert pair['independentReadings']['second']==row['r4'];assert len(row['r4'])==1 and row['r4'][0]['scope']==pair['scope']
 assert pair['paperPhysicalPages']==row['paperPhysicalPages'] and pair['schemePhysicalPages']==row['schemePhysicalPages']
 assert pair['fullSchemeBlock']=='\n\n'.join(f"Scheme physical page {x['physicalPage']}\n{x['text']}" for x in row['fullSchemePages'])
 assert filings['asks'][cid]==[row['asks'][0]['headingIds'],'r2']
 for src in s['sources']:
  f=Path(src['path']);assert sha(f)==src['sha256'];originals[str(f)]={**src,'pages':len(fitz.open(f))}
  if src['kind']=='markingschemes':
   with fitz.open(f) as doc:
    for page in row['fullSchemePages']:
     t=doc[page['physicalPage']-1].get_text();assert norm(t)==norm(page['text']);sourcePages[str(f)+'#'+str(page['physicalPage'])]={'source':str(f),'physicalPage':page['physicalPage'],'extractedTextSha256':H(t.encode())}
 for rel in pair['sourceImages']:
  f=U/rel;h=sha(f);assert any(x['sha256']==h for x in s['viewedImages']);images[rel]={'sha256':h,'bytes':f.stat().st_size,'matchesPreviouslyViewedOriginalContact':True}
 results.append({'id':cid,'marks':b['totalMarks'],'scope':pair['scope'],'noticeScopeMatchesOwnFrozenFinding':True,'ownFinding':row['r4'][0]['finding'],'proposalScope':pair['reason'],'allOriginalIdentityQuestionContextAndInternalTopicFieldsUnchanged':True,'allPrintedModelsCriteriaAndGuidancePreserved':True,'allScoreControlsUnchanged':True,'sourcePaperPages':row['paperPhysicalPages'],'sourceSchemePages':row['schemePhysicalPages'],'headingMatchesOwnFrozenReading':True,'exactChanges':changes})
assert partial==10 and whole==3 and wholeRows==4 and sum(x['totalMarks'] for x in cards)==77
# Exhaust all approval-bearing LCVP review directories, including nonstandard card filenames.
found=subprocess.check_output(['rg','--files',str(R),'-g','*approval*.json'],text=True).splitlines();dirs=sorted({Path(x).parent for x in found if 'lcvp' in x and Path(x).parent!=U});overlap=[]
for d in dirs:
 auth=sorted(d.glob('*approval*.json'));payloads=sorted(set(d.glob('*proposed*cards.json'))|set(d.glob('*proposed*authored*.json')))
 assert payloads,d
 candidateIds=set();records=[]
 for f in payloads:
  j=json.loads(f.read_text());assert isinstance(j,list),f;ci={x['id'] for x in j};candidateIds|=ci;records.append({'file':str(f),'sha256':sha(f),'cards':len(ci)})
 hit=sorted(ids&candidateIds);assert not hit,(d,hit)
 overlap.append({'directory':str(d),'approvalEvidence':[{'file':str(f),'sha256':sha(f)} for f in auth],'candidateFiles':records,'candidateIds':sorted(candidateIds),'overlap':hit})
assert len(overlap)==10
for n,h in frozenInputs.items():assert sha(U/n)==h
for path,info in inputs.items():assert sha(Path(path))==info['sha256']
audit={'signedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'signedBy':'Codex /root/russian_independent_review','signatureType':'Named reviewer attestation with SHA256 file integrity; no cryptographic private-key signature claimed.','auditType':'Exact prepared proposal audit after independent full-source readings; not a new census.','result':'PASS — no source-scope, preservation or earlier-approval overlap issue found.','proposalMain':p['main'],'baselineAuthoredSha256':H(raw),'immutableInputs':frozenInputs,'cards':results,'counts':{'cards':13,'marks':77,'partialNotices':10,'wholeNoticeCards':3,'wholeNoticeRows':4,'newCards':0,'baselineOtherCards':505,'earlierApprovalPacketsChecked':10,'overlappingCards':0,'originalPDFsHashChecked':len(originals),'schemePhysicalPagesTextRechecked':len(sourcePages),'evidenceImagesHashChecked':len(images)},'originals':list(originals.values()),'sourcePagesTextRechecked':list(sourcePages.values()),'originalReadingFiles':inputs,'evidenceImages':images,'earlierApprovalPacketCheck':overlap,'limitations':['Notice scope was audited against own previously visually read originals and rechecked original PDF text; no new image render or image-view pass in this exact-proposal audit.','No production write, current-main integration, browser check, scoring execution, SEC request, or archive recheck.','Pinned-main preservation is established at the proposal main only. Coordinator must compare against then-current main before application.','No opinion added on unrelated existing card behavior. Exact prior scoring controls are preserved.','The three whole notices relocate printed criterion wording into contextNote; it is preserved in the authored payload. Actual current UI presentation has not been rerun here.','Approval remains a separate user decision. This audit does not apply or authorize any change.'],'issues':[]}
f=U/'second-reader-exact-proposal-audit.json';assert not f.exists();f.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
lines=['# Exact thirteen-notice proposal audit','',f"Signed by **{audit['signedBy']}**, {audit['signedAt']}.",'',
'**Pass: no issue found in the exact proposed changes.** All thirteen notice scopes match my frozen 2022–2025 source findings. This is a review of the prepared proposal after the independent readings, not a new independent census or release clearance.','',
f"Proposal SHA256: `{expected['proposal.json']}`. Proposed cards SHA256: `{expected['proposed-cards.json']}`.",'',
'All thirteen IDs, concepts, questions, stems, internal topics, source bindings and the same 77 marks are preserved. Ten partial notices append a final zero-mark row and leave every earlier row exactly unchanged. Three whole-notice cards cover four criterion rows: their original criterion wording and complete guidance move into the context note, while every original row identity, mark, response control and permitted score remains unchanged. All printed model pools and marking directions remain present.','',
'| Card | Scope | Exact missing content |','|---|---|---|']
shorts=['Six learning-experience names: descriptions absent.','Secretary skills 8 and 9: why explanations absent.','Teamwork option 7: benefit explanation absent.','Seven skill names: expansions absent.','Teamwork option 4: required expansion absent.','Ten characteristics: Sandra-linked explanations absent.','Business-failure reasons: only missing required expansions; every actual example retained.','Questionnaire: no model questions; relevance, no-repetition and 0/2 controls retained.','Diary evaluation: no model; compulsory career criterion and other application choices retained.','Six consultation methods: required expansions absent.','Recreation option 6: particular skill example/expansion absent.','Visit information: headings only, no content model; no marks for headings retained.','Fundraising report: actual descriptive account absent; all area/component labels retained.']
for r,t in zip(results,shorts):lines.append(f"| {r['id']} | {r['scope']} | {t} |")
lines+=['',
'All ten earlier LCVP approval-bearing review folders were checked, including the six linked pairs and their nonstandard proposed-card filename. No card in this proposal overlaps any earlier approved or pending candidate payload. The detailed audit records each prior payload and approval-file hash. Source-image copies match the earlier actually viewed original contacts; eight original PDF hashes and twelve distinct scheme-page text extractions were checked. All thirteen proposed headings also match my frozen readings.','',
'The proposal, card file, HTML, filings, preparation script, validation file and approval request remain unchanged. No application file was edited. No SEC request, render, heavy command, build, browser run or scoring execution occurred. Fresh archive checking and comparison with main at integration time remain outstanding. The fixed no-answer notices do not erase the existing criteria or award new marks.','',
f"Audit JSON SHA256: `{sha(f)}`.",'',
'The signature is a named reviewer attestation with file hashes; it is not a private-key signature. Parent owns backup and any approval/application steps.','']
r=U/'SECOND-READER-EXACT-PROPOSAL-AUDIT.md';assert not r.exists();r.write_text('\n'.join(lines))
manifest={'signedBy':audit['signedBy'],'at':audit['signedAt'],'files':[{'path':x.name,'bytes':x.stat().st_size,'sha256':sha(x)} for x in [Path(__file__),f,r]],'proposalFilesVerifiedUnchanged':frozenInputs};mf=U/'second-reader-audit-manifest.json';assert not mf.exists();mf.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
for n,h in frozenInputs.items():assert sha(U/n)==h
print(json.dumps({'auditSha256':sha(f),'reportSha256':sha(r),'manifestSha256':sha(mf),'counts':audit['counts'],'issues':[]}))
