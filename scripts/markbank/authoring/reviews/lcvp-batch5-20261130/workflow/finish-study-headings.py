"""Finish the official writer's output after documenting its two resolved entries."""
from pathlib import Path
import datetime,hashlib,json,os,re,shutil,subprocess
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch5-20261130'
assert git('diff','--name-only')=='test/fixtures/studyclixModelTopicDifferences.json'
review=root/'scripts/markbank/authoring/reviews/lcvp-batch5-20261130'
initial=root/'tmp/lcvp-batch5/full-20261130T114245Z'
first=root/'tmp/lcvp-batch5/full-repaired-20261130T114947Z'
original=json.loads((initial/'results.json').read_text())
assert original['head']==git('rev-parse','HEAD')
assert {r['check']:r['exitCode'] for r in original['results']}=={'subject-tests':1,'typecheck':0,'typecheck-test':0,'build':0}
projection=json.loads((review/'study-heading-projection.json').read_text());assert (projection['newCount'],projection['resolvedCount'])==(1,2)
before=json.loads((first/'fixture-before.json').read_text());after=json.loads((root/'test/fixtures/studyclixModelTopicDifferences.json').read_text())
assert {s:v for s,v in after['subjects'].items() if s!='link-modules'}=={s:v for s,v in before['subjects'].items() if s!='link-modules'}
expected=sorted((set(before['subjects']['link-modules'])|{r['key'] for r in projection['newDifferences']})-{r['key'] for r in projection['resolvedDifferences']})
assert after['subjects']['link-modules']==expected
shutil.copytree(first,review/'initial-comparison-writer',dirs_exist_ok=False)
snapshot={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in git('ls-files','components','scripts/markbank/authored','scripts/atlas-model/filings','data/atlasModel').splitlines() if (root/p).is_file()}
out=root/('tmp/lcvp-batch5/full-repaired-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));out.mkdir()
shutil.copyfile(first/'official-fixture-writer.log.txt',out/'official-fixture-writer.log.txt')
shutil.copyfile(first/'fixture-before.json',out/'fixture-before.json')
power=subprocess.check_output(['pmset','-g','batt'],text=True);charge=re.search(r'(\d+)%',power)
assert 'AC Power' in power or (charge and int(charge[1])>25)
with (out/'subject-tests.log.txt').open('w') as f:
 code=subprocess.run(['node','node_modules/vitest/vitest.mjs','run',*original['tests'],'--maxWorkers=1','--pool=threads'],stdout=f,stderr=subprocess.STDOUT).returncode
print('subject-tests',code,flush=True)
if code:print((out/'subject-tests.log.txt').read_text()[-6000:],flush=True)
for p,h in snapshot.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
assert git('diff','--name-only')=='test/fixtures/studyclixModelTopicDifferences.json'
reused={}
for name in ['typecheck','typecheck-test','build']:
 source=initial/(name+'.log.txt');shutil.copyfile(source,out/source.name)
 reused[name]={'source':str(source.relative_to(root)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'reason':'Only the comparison test fixture changed; application, authored cards, filings and models are byte-identical.'}
report={**original,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':[{'check':'subject-tests','exitCode':code}]+[r for r in original['results'] if r['check']!='subject-tests'],'initialBatch':str(initial.relative_to(root)),'reusedChecks':reused,'officialWriterExit':1,'newSourceProvenDifferences':1,'resolvedSourceProvenDifferences':2,'otherSubjectsUnchanged':True,'firstWrapperFailure':'Expected additions only; the writer also removed two resolved entries. Both now have retained source/filing evidence. No card or filing changed.'}
(out/'results.json').write_text(json.dumps(report,indent=2)+'\n');print(str(out),flush=True)
raise SystemExit(code)
