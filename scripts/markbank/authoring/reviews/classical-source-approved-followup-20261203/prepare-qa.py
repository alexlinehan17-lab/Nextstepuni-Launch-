from pathlib import Path
import subprocess,json,hashlib,datetime,shutil,sys
source=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Ordinary-20261202')
qa=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Design-QA-20261201')
head=sys.argv[1];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==head
baseline='e2a70e8a2dfee4b9cdb81e427fe7c4edb54af7c8';accepted='62052001b7401cf4d070a16486c83e6b8cd97294'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=qa,text=True).strip()==baseline
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads((qa/'classical-next-review-inputs/integration.json').read_text())
for p,h in old['frame'].items():assert sha((qa/p).read_bytes())==h
folder=qa/'classical-followup-review-inputs';folder.mkdir(exist_ok=True)
entry=(qa/'classical-next-review-inputs/entry.tsx').read_text().replace('__classicalNextReview','__classicalFollowupReview');(folder/'entry.tsx').write_text(entry)
html=(qa/'classical-next-review.html').read_text().replace('classical-next-review-inputs','classical-followup-review-inputs');(qa/'classical-followup-review.html').write_text(html)
s=(qa/'classical-next-review-inputs/verify.mjs').read_text()
u=subprocess.check_output(['git','show',accepted+':conditional-review-inputs/verify.mjs'],cwd=qa,text=True)
needle='    if (card.conditionalMarks) {';start=u.index(needle);end=u.index('    } else {',start);block=u[start:end].replace(needle,'    if (card.conditionalMarks?.unitGroups?.length) {',1)
s=s.replace(needle,block+'    } else if (card.conditionalMarks) {',1)
s=s.replace("assert.equal(await groups.nth(1).getByRole('button', { name: /^Award 11 marks/ }).count(), 0);","const qualityLimit = card.conditionalMarks.rows.find(row => row.rowId === card.rows[1].id).maximumWithoutAll;\n      assert.equal(await groups.nth(1).getByRole('button', { name: new RegExp(`^Award ${qualityLimit + 1} marks`) }).count(), 0);")
s=s.replace("await award(0, 15); await award(1, 10); await captureControls('lower-25');","await award(0, 15); await award(1, qualityLimit); await captureControls(`lower-${15 + qualityLimit}`);")
s=s.replace("assert.match(await guidance.innerText(), flow === 'normal' ? /You claimed 25 of 50 marks/ : /25 \\/ 50 self-assessed marks/);","assert.ok((await guidance.innerText()).includes(flow === 'normal' ? `You claimed ${15 + qualityLimit} of 50 marks` : `${15 + qualityLimit} / 50 self-assessed marks`));")
s=s.replace('classical-next-review','classical-followup-review').replace('CLASSICAL_NEXT','CLASSICAL_FOLLOWUP').replace('__classicalNextReview','__classicalFollowupReview').replace('__classical-next-frame','__classical-followup-frame')
assert 'lower-25' not in s and '/You claimed 25' not in s
(folder/'verify.mjs').write_text(s)
paths=['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203/cards.json','test/classicalSourceApprovedFollowup.test.tsx','test/conditionalUnitCount.test.tsx','test/conditionalAssessment2024.test.tsx','test/fixtures/classicalConditionalHigher2023.json','test/fixtures/classicalConditionalAssessment2024.json','types/markBank.ts','utils/markBankConditionalMarks.mjs']
overlays={}
for p in paths:
 b=(source/p).read_bytes();assert b==subprocess.check_output(['git','show',head+':'+p],cwd=source);q=qa/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);overlays[p]=sha(b)
# This is the already independently accepted approved-frame Session, not the source branch's older presentation.
p='components/MarkBank/SessionScreen.tsx';b=subprocess.check_output(['git','show',accepted+':'+p],cwd=qa);assert sha(b)=='944be33e9ef6d8f9e0202a0aead80c05f92f466cd63b548c5ddae5384b27d867';(qa/p).write_bytes(b)
application={p:h for p,h in overlays.items() if p.startswith(('components/','types/','utils/','data/'))};application[p]=sha(b)
js="""const fs=require('node:fs'),vm=require('node:vm'),ts=require(process.cwd()+'/node_modules/typescript');const ids=new Set(JSON.parse(fs.readFileSync('scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203/cards.json')).map(c=>c.id));const all=[];for(const level of ['higher','ordinary']){const exports={};vm.runInNewContext(ts.transpileModule(fs.readFileSync('components/MarkBank/cards/classical-studies/'+level+'.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});all.push(...exports.CARDS.filter(c=>ids.has(c.id)));}if(all.length!==9)throw Error('Missing canonical card');process.stdout.write(JSON.stringify(all,null,2)+'\\n');"""
cards=subprocess.check_output(['node','-e',js],cwd=source);(folder/'cards.json').write_bytes(cards)
integration={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'qaBaseline':baseline,'approvedFrame':old['approvedFrame'],'sourceHead':head,'sourceWorkingTree':False,'cards':9,'expectedCases':52,'frame':old['frame'],'application':application,'exactSourceOverlays':overlays,'cardsSha256':sha(cards),'acceptedSessionSha256':application[p],'acceptedConditionalQA':accepted,'scope':'Nine exact canonical source tasks. All phone/laptop light/dark; four conditional tasks also Study. Full question/guidance/readers, max-three positive unit counts, explicit zero/reassignment, own quality10 or14, fixed80/50 and changed-pending. QA must never merge.'}
(folder/'integration.json').write_text(json.dumps(integration,indent=2)+'\n')
(folder/'session-binding.json').write_text(json.dumps({'acceptedQA':accepted,'acceptedSessionSha256':application[p],'sourceSessionSha256':sha((source/p).read_bytes()),'sourceSessionExactlyAcceptedImplementation120698':(source/p).read_bytes()==subprocess.check_output(['git','show','120698f0b:'+p],cwd=source),'basis':'Reuse exact independently accepted620 approved-frame Session; helper/current types and canonical cards copied exactly from committed source. Frame26files remain55f6.'},indent=2)+'\n')
w=(qa/'.github/workflows/classical-design-review.yml').read_text().replace('reviewed-source-next:','reviewed-source-followup:').replace('test/classicalSourceApproved2023To2025.test.tsx test/conditionalAssessment.test.tsx','test/classicalSourceApprovedFollowup.test.tsx test/conditionalUnitCount.test.tsx test/conditionalAssessment2024.test.tsx').replace('classical-next-review-inputs','classical-followup-review-inputs').replace('CLASSICAL_NEXT','CLASSICAL_FOLLOWUP').replace('classical-next-${','classical-followup-${').replace('classical-approved-next-${','classical-approved-followup-${')
(qa/'.github/workflows/classical-design-review.yml').write_text(w)
print(json.dumps({'sourceHead':head,'cards':9,'cases':52,'sourceOverlays':len(overlays),'frameFilesExact':len(old['frame']),'acceptedSessionSha256':application[p]},indent=2))
