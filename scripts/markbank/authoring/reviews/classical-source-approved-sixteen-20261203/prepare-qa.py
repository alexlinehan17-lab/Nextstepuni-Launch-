from pathlib import Path
import subprocess,json,hashlib,datetime,sys
source=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
qa=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Design-QA-20261201')
head=sys.argv[1];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==head
baseline='f003300783a3b83870e992fb53d10a678fc6f831';accepted='0906265a5b022a84b25fe75222824c2b20c6ff2d'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=qa,text=True).strip()==baseline
assert subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=qa)==b''
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads((qa/'classical-followup-review-inputs/integration.json').read_text())
for p,h in old['frame'].items():assert sha((qa/p).read_bytes())==h
folder=qa/'classical-sixteen-review-inputs';folder.mkdir(exist_ok=False)
(folder/'entry.tsx').write_text((qa/'classical-followup-review-inputs/entry.tsx').read_text().replace('__classicalFollowupReview','__classicalSixteenReview'))
(qa/'classical-sixteen-review.html').write_text((qa/'classical-followup-review.html').read_text().replace('classical-followup-review-inputs','classical-sixteen-review-inputs'))
s=(qa/'classical-followup-review-inputs/verify.mjs').read_text()
u=subprocess.check_output(['git','show',accepted+':conditional-review-inputs/verify.mjs'],cwd=qa,text=True)
start=u.index('    if (card.conditionalMarks) {');end=u.index('    } else {',start)
block=u[start:end].replace('if (card.conditionalMarks) {','if (card.conditionalMarks?.unitGroups?.length) {',1).replace('ownQualityLimit(card)',"card.conditionalMarks.rows.find(row => row.rowId === 'quality').maximumWithoutAll")
start=s.index('    if (card.conditionalMarks?.unitGroups?.length) {');end=s.index('    } else if (card.conditionalMarks)',start)
s=s[:start]+block+s[end:]
s=s.replace('classical-followup-review','classical-sixteen-review').replace('CLASSICAL_FOLLOWUP','CLASSICAL_SIXTEEN').replace('__classicalFollowupReview','__classicalSixteenReview').replace('__classical-followup-frame','__classical-sixteen-frame')
(folder/'verify.mjs').write_text(s)
paths=['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203/cards.json','test/classicalSourceApprovedSixteen.test.tsx','test/conditionalUnitCountYears.test.tsx','test/classical2025OrdinaryTopicFiling.test.ts','test/fixtures/classicalConditionalHigher2024to2026.json','types/markBank.ts','utils/markBankConditionalMarks.mjs']
overlays={}
for p in paths:
 b=(source/p).read_bytes();assert b==subprocess.check_output(['git','show',head+':'+p],cwd=source);q=qa/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);overlays[p]=sha(b)
p='components/MarkBank/SessionScreen.tsx';b=(qa/p).read_bytes();assert b==subprocess.check_output(['git','show',accepted+':'+p],cwd=qa);assert sha(b)=='944be33e9ef6d8f9e0202a0aead80c05f92f466cd63b548c5ddae5384b27d867'
application={p:h for p,h in overlays.items() if p.startswith(('components/','types/','utils/','data/'))};application[p]=sha(b)
js="""const fs=require('node:fs'),vm=require('node:vm'),ts=require(process.cwd()+'/node_modules/typescript');const ids=new Set(JSON.parse(fs.readFileSync('scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203/cards.json')).map(c=>c.id));const all=[];for(const level of ['higher','ordinary']){const exports={};vm.runInNewContext(ts.transpileModule(fs.readFileSync('components/MarkBank/cards/classical-studies/'+level+'.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});all.push(...exports.CARDS.filter(c=>ids.has(c.id)));}if(all.length!==16)throw Error('Missing canonical card');process.stdout.write(JSON.stringify(all,null,2)+'\\n');"""
cards=subprocess.check_output(['node','-e',js],cwd=source);(folder/'cards.json').write_bytes(cards)
integration={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'qaBaseline':baseline,'approvedFrame':old['approvedFrame'],'sourceHead':head,'sourceWorkingTree':False,'cards':16,'additions':4,'repairs':12,'expectedCases':80,'frame':old['frame'],'application':application,'exactSourceOverlays':overlays,'cardsSha256':sha(cards),'acceptedSessionSha256':application[p],'acceptedConditionalQA':accepted,'scope':'Four Higher additions and twelve stable-ID Ordinary repairs; all phone/laptop light/dark, four conditional tasks also Study. Own full questions/guidance/readers, max-three positive unit counts, quality10/12, fixed80/50/30, zero/reassignment and changed-pending. QA must never merge.'}
(folder/'integration.json').write_text(json.dumps(integration,indent=2)+'\n')
(folder/'session-binding.json').write_text(json.dumps({'acceptedQA':accepted,'acceptedSessionSha256':application[p],'sourceSessionSha256':sha((source/p).read_bytes()),'sourceSessionExactlyAcceptedImplementation120698':(source/p).read_bytes()==subprocess.check_output(['git','show','120698f0b:'+p],cwd=source),'basis':'Reuse exact independently accepted090 approved-frame Session and conditional browser block; helper/current types and all canonical cards copied exactly from committed source. Frame26files remain55f6.'},indent=2)+'\n')
w=(qa/'.github/workflows/classical-design-review.yml').read_text().replace('reviewed-source-followup:','reviewed-source-sixteen:').replace('test/classicalSourceApprovedFollowup.test.tsx test/conditionalUnitCount.test.tsx test/conditionalAssessment2024.test.tsx','test/classicalSourceApprovedSixteen.test.tsx test/conditionalUnitCountYears.test.tsx test/classical2025OrdinaryTopicFiling.test.ts').replace('classical-followup-review-inputs','classical-sixteen-review-inputs').replace('CLASSICAL_FOLLOWUP','CLASSICAL_SIXTEEN').replace('classical-followup-${','classical-sixteen-${').replace('classical-approved-followup-${','classical-approved-sixteen-${')
(qa/'.github/workflows/classical-design-review.yml').write_text(w)
print(json.dumps({'sourceHead':head,'cards':16,'cases':80,'sourceOverlays':len(overlays),'frameFilesExact':len(old['frame']),'acceptedSessionSha256':application[p]},indent=2))
