"""Run within the queued heavy check after photos; change filing only."""
import json,subprocess,sys,os,shutil,hashlib
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
os.chdir(R);S='physics-and-chemistry'
assert shutil.disk_usage(R).free>=8*1024**3
photos=json.loads((O/'pr6-photo-source.json').read_text())
assert all(hashlib.sha256((R/p).read_bytes()).hexdigest()==h for p,h in photos.items())
f=R/f'scripts/atlas-model/filings/{S}.json';before=json.loads(f.read_text())
sys.path.insert(0,str(R/'scripts/markbank/authoring'));import pc_all
pc_all.write_filing();after=json.loads(f.read_text())
changes={cid:{'before':before['asks'][cid],'after':value,'reason':pc_all.FILING_READ[cid][1]}
         for cid,value in after['asks'].items() if before['asks'].get(cid)!=value}
assert len(changes)==45 and all(cid.startswith(('pc-2012-','pc-2013-')) for cid in changes),(len(changes),'Unexpected filing change')
(O/'pr6-final-filing-review.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
for name,args in [('ask-topics',['node','scripts/atlas-model/build-ask-topics.mjs',S]),
                  ('showcase',['node','scripts/build-subject-showcase.mjs']),
                  ('landing',['node','scripts/landing/ask-topics.mjs'])]:
    assert shutil.disk_usage(R).free>=8*1024**3
    with (O/f'pr6-final-{name}.log').open('w') as log:
        r=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode==0,name
p=R/'test/fixtures/studyclixModelTopicDifferences.json';old=json.loads(p.read_text())
review=json.loads((O/'pr6-study-headings-review.json').read_text())
expected=set(old['subjects'][S])|{r['pin'] for r in review}
with (O/'pr6-study-pins-write.log').open('w') as log:
    r=subprocess.run(['npx','vitest','run','test/studyclixQuestionParity.test.ts'],stdout=log,stderr=subprocess.STDOUT,
        env={**os.environ,'STUDYCLIX_MODEL_DIFFERENCES_WRITE':'1','STUDYCLIX_MODEL_REFILED':S})
assert r.returncode in (0,1)
new=json.loads(p.read_text())
assert {k:v for k,v in old['subjects'].items() if k!=S}=={k:v for k,v in new['subjects'].items() if k!=S},'Other subject pins changed'
assert set(new['subjects'][S])==expected,{'unreviewed':sorted(set(new['subjects'][S])-expected),'resolved':sorted(expected-set(new['subjects'][S]))}
assert all(hashlib.sha256((R/p).read_bytes()).hexdigest()==h for p,h in photos.items()),'Photographed card content changed'
(O/'pr6-final-filing-complete.json').write_text(json.dumps({'readAsks':562,'additionalExplicitFilings':len(changes),'newReviewedStudyClixDifferences':len(review),'pins':len(expected),'cardPhotoInputs':'unchanged'},indent=2)+'\n')
print('Final filing generated; 562 asks read, 45 additional explicit assignments, 20 reviewed StudyClix differences',flush=True)
