from pathlib import Path
import subprocess,json,hashlib,datetime,sys
source=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
qa=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Design-QA-20261201')
head=sys.argv[1];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==head
baseline='11482d5b5b7134a78a9d51872a9cebd4ce454ce2';accepted='0906265a5b022a84b25fe75222824c2b20c6ff2d'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=qa,text=True).strip()==baseline
assert subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=qa)==b''
sha=lambda b:hashlib.sha256(b).hexdigest()
folder=qa/'classical-sixteen-review-inputs';old=json.loads((folder/'integration.json').read_text())
for p,h in old['frame'].items():assert sha((qa/p).read_bytes())==h
oldcards=json.loads((folder/'cards.json').read_text())
paths=['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203/cards.json','test/classicalSourceApprovedSixteen.test.tsx','test/conditionalUnitCountYears.test.tsx','test/classical2025OrdinaryTopicFiling.test.ts','test/fixtures/classicalConditionalHigher2024to2026.json','types/markBank.ts','utils/markBankConditionalMarks.mjs']
overlays={}
for p in paths:
 b=(source/p).read_bytes();assert b==subprocess.check_output(['git','show',head+':'+p],cwd=source);q=qa/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);overlays[p]=sha(b)
p='components/MarkBank/SessionScreen.tsx';b=(qa/p).read_bytes();assert b==subprocess.check_output(['git','show',accepted+':'+p],cwd=qa);assert sha(b)=='944be33e9ef6d8f9e0202a0aead80c05f92f466cd63b548c5ddae5384b27d867'
application={p:h for p,h in overlays.items() if p.startswith(('components/','types/','utils/','data/'))};application[p]=sha(b)
js="""const fs=require('node:fs'),vm=require('node:vm'),ts=require(process.cwd()+'/node_modules/typescript');const ids=new Set(JSON.parse(fs.readFileSync('scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203/cards.json')).map(c=>c.id));const all=[];for(const level of ['higher','ordinary']){const exports={};vm.runInNewContext(ts.transpileModule(fs.readFileSync('components/MarkBank/cards/classical-studies/'+level+'.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});all.push(...exports.CARDS.filter(c=>ids.has(c.id)));}if(all.length!==16)throw Error('Missing canonical card');process.stdout.write(JSON.stringify(all,null,2)+'\\n');"""
cards=subprocess.check_output(['node','-e',js],cwd=source);(folder/'cards.json').write_bytes(cards)

newcards=json.loads(cards)
assert [c for c in newcards if c['level']=='higher']==[c for c in oldcards if c['level']=='higher']
old.update(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),qaBaseline=baseline,sourceHead=head,application=application,exactSourceOverlays=overlays,cardsSha256=sha(cards),expectedCases=48,reviewedLevel='ordinary',higherWholeReview='e44a4c35b540f189bef21646de28c5ae8e8f14d7c6c0f6692a9aee8c53536d6f',coordinateCorrection='625d2f003028e76649a639308be3c273841fb0a7717e7a8fa2daf5fd6737fea9')
(folder/'integration.json').write_text(json.dumps(old,indent=2)+'\n')
w=qa/'.github/workflows/classical-design-review.yml';text=w.read_text();assert 'level: [higher, ordinary]' in text;w.write_text(text.replace('level: [higher, ordinary]','level: [ordinary]'))
print(json.dumps({'sourceHead':head,'cases':48,'HigherExactUnchangedAndWholeAccepted':True,'frameFilesExact':26,'overlays':len(overlays)},indent=2))
