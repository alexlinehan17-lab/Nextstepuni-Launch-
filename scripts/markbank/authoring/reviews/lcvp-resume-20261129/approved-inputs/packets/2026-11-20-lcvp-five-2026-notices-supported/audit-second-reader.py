from pathlib import Path
import json,hashlib,subprocess,datetime,copy,unicodedata,re
import fitz
U=Path(__file__).parent;R=U.parent;N='/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119';H=lambda b:hashlib.sha256(b).hexdigest();sha=lambda p:H(p.read_bytes());norm=lambda s:' '.join(unicodedata.normalize('NFKC',s).split());fixed='The scheme prints no answer for this part.'
expected={'proposal.json':'144fa08b3f21cb0f210cba2280f644355688cfc18447d4fcacf7c30ebe193c8d','proposed-cards.json':'e2d694170d4532935603c6dcdfa537843f39289453a82cf596e17c3b500e8c37'}
for n,h in expected.items():assert sha(U/n)==h
frozenInputs={n:sha(U/n) for n in ['proposal.json','proposed-cards.json','proposed-filings.json','review.html','prepare-review.py','validation.json']}
p=json.loads((U/'proposal.json').read_text());cards=json.loads((U/'proposed-cards.json').read_text());filings=json.loads((U/'proposed-filings.json').read_text());ids={c['id'] for c in cards};assert len(ids)==len(cards)==len(p['pairs'])==5
assert cards==[x['after'][0] for x in p['pairs']]
raw=subprocess.check_output(['git','-C',N,'show',p['main']+':scripts/markbank/authored/lcvp.json']);baseline=json.loads(raw);byid={x['id']:x for x in baseline};assert len(baseline)==518
results=[];inputs={};originals={};images={};sourcePages={};partial=whole=wholeRows=0
for pair in p['pairs']:
 b=pair['before'];a=pair['after'][0];cid=b['id'];assert b==byid[cid]
 assert {k:v for k,v in b.items() if k!='rows'}=={k:v for k,v in a.items() if k!='rows'}
 assert sum(x['marks'] for x in a['rows'])==b['totalMarks'];assert len({r['id'] for r in a['rows']})==len(a['rows'])
 if pair['scope']=='partial' or cid=='lcvp-2026-cl-c4c':
  partial+=int(pair['scope']=='partial');whole+=int(pair['scope']=='whole');assert a['rows'][:-1]==b['rows'];new=a['rows'][-1]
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
assert partial==3 and whole==2 and wholeRows==1 and sum(x['totalMarks'] for x in cards)==33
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
assert len(overlap)==11
for n,h in frozenInputs.items():assert sha(U/n)==h
for path,info in inputs.items():assert sha(Path(path))==info['sha256']
code=subprocess.check_output(['git','-C',N,'show',p['main']+':scripts/markbank/build-deck.mjs'],text=True)
needle="if (r.verbatim !== UNPRINTED_ANSWER || r.kind !== 'criterion' || (c.rows.length !== 1 && !last)"
assert needle in code
section=code[code.index('    if (r.unprinted) {'):code.index('      continue;',code.index('    if (r.unprinted) {'))+len('      continue;')]
checks=[]
for c in cards:
 for i,r in enumerate(c['rows']):
  if not r.get('unprinted'):continue
  last=len(c['rows'])>1 and i==len(c['rows'])-1 and all(not x.get('unprinted') and not x.get('ask') for x in c['rows'][:-1])
  ok=r['verbatim']==fixed and r['kind']=='criterion' and (len(c['rows'])==1 or last) and not c.get('answerVariants')
  assert ok,c['id'];checks.append({'id':c['id'],'rowId':r['id'],'onlyRow':len(c['rows'])==1,'finalNoticeAfterPrintedRows':last,'passesPinnedGeneratorPredicate':ok})
old=R/'2026-11-20-lcvp-five-2026-notices';oldHashes={'proposal.json':'9f476b7deb584a69f0dd9f8dcb0caffd176569f654af717c08587f907bca3298','proposed-cards.json':'698da7ba2ccc987bf7ba76e4ad759e77bf56be81cdc206b5f68186ace406a7b8'}
for n,h in oldHashes.items():assert sha(old/n)==h
oldCards={c['id']:c for c in json.loads((old/'proposed-cards.json').read_text())};changed=[c['id'] for c in cards if c!=oldCards[c['id']]];assert changed==['lcvp-2026-cl-c4c']
standard=R.parent/'CARD-STANDARD.md';standardHash=sha(standard)
standardInterpretation={'section':3,'path':str(standard),'sha256':standardHash,'literalText':"The card's only row, a `criterion`, printed marks; or its LAST row where the scheme prints fewer answers than it pays for.",'exactCase':'C4(c) preserves eight printed assessment criteria but has no model email; a zero-mark fixed notice follows them.','generatorResult':'Accepted by the exact current last-row predicate.','boundary':'Section 3 does not expressly distinguish final notices following only printed criteria from final notices following printed model answers. This audit establishes the literal accepted form and R4 source fidelity, not a new general ruling.','coordinatorAction':'Record that the existing last-notice form covers this printed-criteria/no-model case before release; no shared-code change is needed. This is a clarification flag, not a claim that the source scope or generator fails.'}
audit={'signedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'signedBy':'Codex /root/russian_independent_review','signatureType':'Named reviewer attestation with SHA256 file integrity; no private-key signature claimed.','auditType':'Exact supported revision audit after independent full-source reading; not a new census.','result':'SOURCE/PRESERVATION/OVERLAP/GENERATOR-PREDICATE PASS; narrow standard interpretation flagged for coordinator record.','proposalMain':p['main'],'baselineAuthoredSha256':H(raw),'immutableInputs':frozenInputs,'cards':results,'counts':{'cards':5,'marks':33,'partialNoticeCards':3,'wholeNoticeCards':2,'cardsWithFinalZeroMarkNotice':4,'singleUnprintedCriterionCards':1,'newCards':0,'baselineOtherCards':513,'earlierApprovalPacketsChecked':11,'overlappingCards':0,'originalPDFsHashChecked':len(originals),'schemePhysicalPagesTextRechecked':len(sourcePages),'evidenceImagesHashChecked':len(images)},'originals':list(originals.values()),'sourcePagesTextRechecked':list(sourcePages.values()),'originalReadingFiles':inputs,'evidenceImages':images,'earlierApprovalPacketCheck':overlap,'generatorConditionEvidence':{'sourcePath':'scripts/markbank/build-deck.mjs','mainPin':p['main'],'fileSha256':H(code.encode()),'sourceExcerpt':section,'predicateReproducedWithoutRunningGenerator':True,'perCard':checks},'standardInterpretation':standardInterpretation,'previousUnsubmittedRevision':{'directory':str(old),'immutableHashes':oldHashes,'changedCards':changed,'otherFourCardsExactlyPreserved':True,'change':'C4(c) restores the eight exact baseline criterion/point rows and adds one final zero-mark fixed notice. All eight original one-mark controls remain.'},'blockingTechnicalIssues':[],'limitations':['This is the prepared candidate at the named main pin, not current-main integration or a browser/scoring execution.','Notice scopes were checked against previously visually read originals and fresh original PDF text; no new image render or view pass.','No full generator, application build or heavy command was run. The unprinted-row pass reproduces its exact pinned condition only.','No proposal/HTML/filing/application change or SEC request; archive recheck and eventual current-main comparison remain pending.','The older unsubmitted five-card packet and the thirteen-card audit/proposal remain immutable. Previously reported separate two-row issues are not fixed by this revision.','No approval is inferred or application authorized.']}
f=U/'second-reader-exact-proposal-audit.json';assert not f.exists();f.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
lines=['# Exact supported five-notice audit','',f"Signed by **{audit['signedBy']}**, {audit['signedAt']}.",'',
'**The five source scopes, preservation checks, overlap checks and exact generator predicate pass.** One narrow standard-interpretation point is recorded for the coordinator below. This is an audit of the revised proposal, not approval or release clearance.','',
f"Proposal SHA256: `{expected['proposal.json']}`. Proposed cards SHA256: `{expected['proposed-cards.json']}`.",'',
'All five identities, concepts, questions, stems, internal topics, source bindings and the same 33 marks remain. A8, B2(ii) and C2(b) keep every prior row and gain a final zero-mark partial notice. C4(c) now keeps every original email component row unchanged and adds one final zero-mark notice. C4(d) keeps one nine-mark criterion, moving its exact original criterion text into the guidance with the fixed no-answer line. Every original model, criterion, marking direction and score control is retained.','',
'Only C4(c) differs from the frozen earlier unsubmitted five-card proposal. Its eight original one-mark email controls are restored. All four other cards are exactly unchanged. All five notices pass the literal current generator rule: one unprinted criterion, or a final unprinted criterion after rows which are neither unprinted nor asks. This was checked directly from the pinned source without running the generator.','',
'| Card | Verified notice scope |','|---|---|',
'| A8 | Missing expansions for options 3, 5, 6, 7 and 8; all eleven factors and Etc. preserved. |',
'| B2(ii) | Missing expansions for options 1–5; all eight options and full Slí Abhaile case preserved. |',
'| C2(b) | Missing explanations for options 1 and 3; all eight methods/examples preserved. |',
'| C4(c) | No model email; all eight printed components and their one-mark controls preserved. |',
'| C4(d) | No model personal evaluation; five areas retained, any three responses at three marks, no compulsory career response invented. |','',
'No candidate overlaps any of the eleven earlier approval-bearing LCVP packets, including the thirteen-notice packet. Both original PDF hashes, five original scheme-page text extractions and seven copied-image hashes were checked. Every proposed heading matches the frozen independent reading.','',
'**Coordinator interpretation to record:** CARD-STANDARD section 3 permits a final notice where the scheme prints fewer answers than it gives marks for. C4(c) has printed assessment criteria and no model email. The current generator explicitly accepts the proposed final-notice form after those printed rows. The standard does not spell out the all-criteria/no-model case separately. Record that this falls within the existing last-notice treatment before release; this audit does not create a broader rule. No shared-code change is needed.','',
'All proposal, card, HTML, filing and validation files remain unchanged. The earlier failed proposal also remains immutable. No SEC request, rendering, heavy command, full generator, build, browser run or scoring execution occurred. The two-row issues already reported for 2024 C4(d)(ii) and subsequently identified for 2015 C5(d) remain separate amendment work for the parent.','',
f"Audit JSON SHA256: `{sha(f)}`.",'',
'The signature is a named reviewer attestation with file hashes, not a private-key signature. Parent owns backup, coordinator clarification and any approval/application step.','']
r=U/'SECOND-READER-EXACT-PROPOSAL-AUDIT.md';assert not r.exists();r.write_text('\n'.join(lines))
manifest={'signedBy':audit['signedBy'],'at':audit['signedAt'],'files':[{'path':x.name,'bytes':x.stat().st_size,'sha256':sha(x)} for x in [Path(__file__),f,r]],'proposalFilesVerifiedUnchanged':frozenInputs};mf=U/'second-reader-audit-manifest.json';assert not mf.exists();mf.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
for n,h in frozenInputs.items():assert sha(U/n)==h
for n,h in oldHashes.items():assert sha(old/n)==h
assert sha(standard)==standardHash
print(json.dumps({'auditSha256':sha(f),'reportSha256':sha(r),'manifestSha256':sha(mf),'counts':audit['counts'],'technicalIssues':[]}))
