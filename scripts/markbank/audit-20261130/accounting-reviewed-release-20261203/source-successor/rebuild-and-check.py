import subprocess,json,hashlib,datetime
from pathlib import Path
W=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Accounting-Release-20261203');E=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
def run(label,cmd):
 p=E/(label+'.log')
 with p.open('w')as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':label,'command':cmd,'exitCode':r.returncode,'logSha256':sha(p)});print(label,'exit',r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-5000:]);(E/'failed-checks.json').write_text(json.dumps(results,indent=2)+'\n');raise SystemExit(r.returncode)
run('canonical-accounting',['python3','scripts/markbank/accounting/build.py','--build'])
a=json.loads((W/'components/MarkBank/cards/accounting/authored.json').read_text());expected=json.loads((E/'expected-authored-successor.json').read_text());assert a==expected,'Unexpected authored delta'
base=json.loads(subprocess.check_output(['git','show','HEAD:components/MarkBank/cards/accounting/authored.json'],cwd=W));assert [x['id']for x in base['cards']]==[x['id']for x in a['cards']]
changed=[x['id']for x,y in zip(a['cards'],base['cards'])if x!=y];assert set(changed)=={'acc-2013-hl-q5(b)','acc-2017-hl-q5(b)','acc-2022-hl-q7(b)','acc-2023-hl-deferred-q9(a)'},changed
run('all95-source',['node','--max-old-space-size=6144','scripts/markbank/serving-audit/capture-source.mjs',str(E/'all95-source.json')])
b=json.loads((E.parent/'narrow-release-preparation/all95-source.json').read_text());a=json.loads((E/'all95-source.json').read_text());assert len(a['decks'])==len(b['decks'])==95
runtimeChanges=[];unchanged=0
for old,new in zip(b['decks'],a['decks']):
 assert {k:v for k,v in old.items()if k!='cards'}=={k:v for k,v in new.items()if k!='cards'}
 assert [x['id']for x in old['cards']]==[x['id']for x in new['cards']]
 for x,y in zip(old['cards'],new['cards']):
  if x!=y:runtimeChanges.append(y['id'])
  else:unchanged+=1
assert sorted(runtimeChanges)==sorted(changed) and unchanged==81675,(runtimeChanges,unchanged)
assert subprocess.check_output(['git','show','HEAD:components/MarkBank/cards/accounting/rows.json'],cwd=W)==(W/'components/MarkBank/cards/accounting/rows.json').read_bytes()
tests=['test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/markBankDeck.test.ts','test/accountingRows.test.tsx','test/markBankAccountingAnswerReview.test.ts','test/markBankAccounting.test.tsx','test/sourceBindingRegions.test.ts','test/markBankAccountingReviewed24.test.tsx']
run('eight-required-accounting-suites',['node','--max-old-space-size=6144','./node_modules/vitest/vitest.mjs','run','--maxWorkers=1',*tests])
run('app-types',['node','--max-old-space-size=8192','./node_modules/typescript/lib/tsc.js','--noEmit'])
run('test-types',['node','--max-old-space-size=12288','./node_modules/typescript/lib/tsc.js','--noEmit','-p','tsconfig.test.json'])
run('lint',['node','./node_modules/eslint/bin/eslint.js','test/markBankAccountingReviewed24.test.tsx','--max-warnings','0'])
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_FOUR_SOURCE_CORRECTIONS_CANONICAL_RUNTIME_TESTS_TYPES_LINT_APPROVED_QA_AND_PEER_PENDING','previousHead':'367e664dde1980c2b042d848ddd75310c95f21d5','authoredChanged':changed,'unchangedAuthoredTasks':1438,'unchangedRuntimeObjects':unchanged,'unchangedRows':True,'all95RuntimeSha256':sha(E/'all95-source.json'),'checks':results,'limits':'Independent source reconciliation and fresh affected approved QA remain open; no release approval.'}
(E/'checks.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
