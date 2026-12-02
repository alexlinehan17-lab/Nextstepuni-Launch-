"""Apply only the source-proven StudyClix differences after the first batch run.

Run through heavy.sh. Retain the failed run, use the official writer, and repeat
the focused suite. Passed type/build checks are reused because only this test
fixture changes; every source and runtime file is checked unchanged.
"""
from pathlib import Path
import datetime,hashlib,json,os,re,shutil,subprocess,sys
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch2-20261129'
initial=Path(sys.argv[1]).resolve();assert initial.parent==root/'tmp/lcvp-batch2'
original=json.loads((initial/'results.json').read_text())
assert original['head']==git('rev-parse','HEAD')
assert {r['check']:r['exitCode'] for r in original['results']}=={'subject-tests':1,'typecheck':0,'typecheck-test':0,'build':0}
log=(initial/'subject-tests.log.txt').read_text()
failed=set(re.findall(r'FAIL\s+(test/[^\s]+)',log))
assert failed=={'test/studyclixQuestionParity.test.ts'}, failed
review=root/'scripts/markbank/authoring/reviews/lcvp-batch2-20261129/late-main-refresh'
projection=json.loads((review/'study-heading-projection.json').read_text())
assert projection['newCount']==25 and projection['resolvedCount']==0
assert all(r['referenceTopic'] in ['link-modules-common-audio-visual','link-modules-common-case-study'] for r in projection['newDifferences'])
fixture=root/'test/fixtures/studyclixModelTopicDifferences.json'
before=json.loads(fixture.read_text())
expected=sorted(set(before['subjects']['link-modules'])|{r['key'] for r in projection['newDifferences']})
snapshot={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in git('ls-files','components','scripts/markbank/authored','scripts/atlas-model/filings','data/atlasModel').splitlines() if (root/p).is_file()}
out=root/('tmp/lcvp-batch2/full-repaired-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));out.mkdir()
shutil.copytree(initial,review/initial.name,dirs_exist_ok=False)
(out/'fixture-before.json').write_text(json.dumps(before,indent=2)+'\n')
def run(name,command,env=None):
    power=subprocess.check_output(['pmset','-g','batt'],text=True);charge=re.search(r'(\d+)%',power)
    assert 'AC Power' in power or (charge and int(charge[1])>25)
    with (out/(name+'.log.txt')).open('w') as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,**(env or {})}).returncode
    print(name,code,flush=True);return code
vitest=['node','node_modules/vitest/vitest.mjs','run'];workers=['--maxWorkers=1','--pool=threads']
writer=run('official-fixture-writer',vitest+['test/studyclixQuestionParity.test.ts']+workers,{'STUDYCLIX_MODEL_DIFFERENCES_WRITE':'1','STUDYCLIX_MODEL_REFILED':'link-modules'})
assert writer in [0,1]
after=json.loads(fixture.read_text())
assert {s:v for s,v in after['subjects'].items() if s!='link-modules'}=={s:v for s,v in before['subjects'].items() if s!='link-modules'}
assert after['subjects']['link-modules']==expected
code=run('subject-tests',vitest+original['tests']+workers)
for p,h in snapshot.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
reused={}
for name in ['typecheck','typecheck-test','build']:
    source=initial/(name+'.log.txt');shutil.copyfile(source,out/source.name)
    reused[name]={'source':str(source.relative_to(root)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'reason':'Only the StudyClix test fixture changed; application, authored cards, filings and models are byte-identical.'}
report={**original,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':[{'check':'subject-tests','exitCode':code}]+[r for r in original['results'] if r['check']!='subject-tests'],'initialBatch':str(initial.relative_to(root)),'reusedChecks':reused,'officialWriterExit':writer,'newSourceProvenDifferences':25,'otherSubjectsUnchanged':True}
(out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
print(str(out),flush=True)
raise SystemExit(code)
