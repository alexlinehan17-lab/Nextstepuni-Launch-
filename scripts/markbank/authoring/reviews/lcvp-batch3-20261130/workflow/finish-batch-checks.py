"""Repair only the two source-proven count expectations after the full run finishes."""
from pathlib import Path
import datetime,hashlib,json,re,shutil,subprocess,sys
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch3-20261130'
initial=Path(sys.argv[1]).resolve();assert initial.parent==root/'tmp/lcvp-batch3'
original=json.loads((initial/'results.json').read_text());assert original['head']==git('rev-parse','HEAD')
assert {r['check']:r['exitCode'] for r in original['results']}=={'subject-tests':1,'typecheck':0,'typecheck-test':0,'build':0}
assert set(re.findall(r'FAIL\s+(test/[^\s]+)',(initial/'subject-tests.log.txt').read_text()))=={'test/linkModulesExamTopics.test.ts','test/markBankLcvpSourceLinks.test.tsx'}
review=root/'scripts/markbank/authoring/reviews/lcvp-batch3-20261130'
out=review/'batch-verification';out.mkdir()
shutil.copytree(initial,out/'initial-full-run')
wave=json.loads((root/'scripts/paper-trail/topic-tags/tags/link-modules-deferred.json').read_text())
assert [(p['year'],len(p['q'])) for p in wave]==[(2022,18),(2023,18)]
total=sum(len(p['q']) for p in json.loads((root/'data/paperTrail/paperTopicTags.json').read_text()) if p['subjectId']=='link-modules')
assert total==295+36==331
census=json.loads((review/'2016-main/source-census.json').read_text());assert census['count']==44
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
changes=[('test/linkModulesExamTopics.test.ts','questions: 295,','questions: 331,'),('test/markBankLcvpSourceLinks.test.tsx','expect(cards).toHaveLength(39);','expect(cards).toHaveLength(44);')]
for name,old,new in changes:
    p=root/name;s=p.read_text();assert s.count(old)==1
    (out/('original-'+p.name)).write_text(s);p.write_text(s.replace(old,new))
results=[]
def run(name,command):
    with (out/(name+'.log.txt')).open('w') as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT).returncode
    results.append({'check':name,'exitCode':code});print(name,code,flush=True)
    if code:print((out/(name+'.log.txt')).read_text()[-6000:],flush=True)
run('subject-tests',['node','node_modules/vitest/vitest.mjs','run',*original['tests'],'--maxWorkers=1','--pool=threads'])
run('lint',['node','node_modules/eslint/bin/eslint.js',*[name for name,_,_ in changes],'--max-warnings','0'])
assert set(git('diff','--name-only').splitlines())=={name for name,_,_ in changes}
for name,old,new in changes:
    assert (out/('original-'+Path(name).name)).read_text().replace(old,new)==(root/name).read_text()
reused={}
for name in ['typecheck','typecheck-test','build']:
    p=initial/(name+'.log.txt');shutil.copyfile(p,out/p.name)
    reused[name]={'source':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'reason':'Only two integer expectations in subject tests changed; all application files, test structure, types, source cards, filings and generated data are unchanged.'}
assert not (root/'dist').exists()
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':git('rev-parse','HEAD'),'initialBatch':str(initial.relative_to(root)),'results':results+[r for r in original['results'] if r['check']!='subject-tests'],'testFiles':len(original['tests']),'reusedChecks':reused,'distRemoved':True,'onlyTwoTestIntegerExpectationsChanged':True}
(out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
print(str(out),flush=True)
raise SystemExit(any(r['exitCode'] for r in results))
