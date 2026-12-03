import subprocess,json,hashlib,datetime
from pathlib import Path
W=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Accounting-Release-20261203');E=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
def run(label,cmd):
 p=E/(label+'.log')
 with p.open('w')as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':label,'command':cmd,'exitCode':r.returncode,'logSha256':sha(p)});print(label,'exit',r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-6000:]);(E/'failed-checks.json').write_text(json.dumps(results,indent=2)+'\n');raise SystemExit(r.returncode)
run('all95-source',['node','--max-old-space-size=6144','scripts/markbank/serving-audit/capture-source.mjs',str(E/'all95-source.json')])
base=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Business-Release-20261203/scripts/markbank/audit-20261130/combined-release-20261203/serving-source.json');assert sha(base)=='1b8386e74df8e0fc9944c3332e478c400d6042bd179200299ce5797173c9cdcc'
before=json.loads(base.read_text());after=json.loads((E/'all95-source.json').read_text());m=json.loads((E/'reviewed-qa-manifest.json').read_text());ids=set(m['reviewIds'])
def norm(x):
 if isinstance(x,list):return[norm(v)for v in x]
 if isinstance(x,dict):return{k:norm(v)for k,v in x.items()}
 if isinstance(x,float)and x.is_integer():return int(x)
 return x
def ch(x):return hashlib.sha256(json.dumps(norm(x),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
expected={x['id']:ch(x)for x in m['cards']};assert set(expected)==ids
assert len(before['decks'])==len(after['decks'])==95
changed=[];unchanged=0
for b,a in zip(before['decks'],after['decks']):
 assert {k:v for k,v in b.items()if k!='cards'}=={k:v for k,v in a.items()if k!='cards'},(b['subjectId'],b['level'],'deck metadata/menu/filings drift')
 assert [x['id']for x in b['cards']]==[x['id']for x in a['cards']]
 for old,new in zip(b['cards'],a['cards']):
  cid=new['id']
  if cid in ids:assert new['hash']==expected[cid],(cid,'not exact QA whole object');changed.append(cid)
  else:assert old==new,(cid,'unreviewed whole object changed');unchanged+=1
assert len(changed)==24 and set(changed)==ids and unchanged==81655
(E/'runtime-preservation.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_EXACT24_QA_WHOLE_OBJECTS_AND_ALL_OTHER_81655_MAIN_OBJECTS','base':'db678e832810f2e8ba4e488feb3af84127b40e0b','baseSourceSha256':sha(base),'sourceSha256':sha(E/'all95-source.json'),'qaManifestSha256':sha(E/'reviewed-qa-manifest.json'),'decks':95,'subjects':55,'cards':81679,'reviewed24WholeObjectsExact':changed,'unchangedWholeObjects':unchanged,'allIdsOrderMetadataMenusAndFilingsExact':True,'limits':'Runtime data binding, not independent source or full visual acceptance.'},indent=2)+'\n');print('runtime preservation PASS24/81655',flush=True)
tests=['test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/markBankDeck.test.ts','test/accountingRows.test.tsx','test/markBankAccountingAnswerReview.test.ts','test/markBankAccounting.test.tsx','test/sourceBindingRegions.test.ts']
run('required-and-accounting-tests',['node','--max-old-space-size=6144','./node_modules/vitest/vitest.mjs','run','--maxWorkers=1',*tests])
run('app-types',['node','--max-old-space-size=8192','./node_modules/typescript/lib/tsc.js','--noEmit'])
run('test-types',['node','--max-old-space-size=12288','./node_modules/typescript/lib/tsc.js','--noEmit','-p','tsconfig.test.json'])
run('lint',['node','./node_modules/eslint/bin/eslint.js','components/MarkBank/cards/accounting/factory.ts','test/markBankAccounting.test.tsx','--max-warnings','0'])
(E/'local-checks.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_NARROW_RUNTIME_TESTS_TYPES_LINT_VISUAL_AND_SOURCE_PEER_PENDING','runtimeReceiptSha256':sha(E/'runtime-preservation.json'),'checks':results,'limits':'No independent source, complete visual, latest PR CI or release acceptance claim.'},indent=2)+'\n');print('All narrow local checks PASS',flush=True)
