"""Apply the eight additional own-context findings, after the first capture/check pass."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
os.chdir(R);S='physics-and-chemistry'
def read(p):return json.loads(Path(p).read_text())
def run(name,args,allowed=(0,)):
    assert shutil.disk_usage(R).free>=8*1024**3
    print('context '+name,flush=True)
    with (O/f'pr6-context-{name}.log').open('w') as log:r=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode in allowed,(name,r.returncode)

assert (O/'pr6-before-context-refinements.json').exists()
assert (O/'pr6-context-cut-review.json').exists()
# The source overrides an acid-name-only 3 with 6, so the complete volume
# criterion permits only the explicitly attainable 0, 6 and 9 awards.
pre_path=R/f'scripts/markbank/authored/{S}.json'
pre={c['id']:c for c in read(pre_path)}
run('volume-helper',[sys.executable,str(O/'finish-2013-hl-review.py')])
run('volume-write',[sys.executable,'scripts/markbank/authoring/pc_all.py','2013','hl','--write'])
post={c['id']:c for c in read(pre_path)}
assert set(pre)==set(post) and {cid for cid in post if post[cid]!=pre[cid]}=={'pc-2013-hl-q9-e'}
assert all(post['pc-2013-hl-q9-e'].get(k)==v for k,v in pre['pc-2013-hl-q9-e'].items() if k!='rows')
assert next(r for r in post['pc-2013-hl-q9-e']['rows'] if r.get('route')=='volumes')['permittedMarks']==[0,6,9]
run('volume-deck',['node','scripts/markbank/build-deck.mjs',str(pre_path)])
plan=read(O/'pr6-context-refinements-plan.json')
auth=R/f'scripts/markbank/authored/{S}.json'
old={c['id']:c for c in read(O/'pr6-before-context-refinements.json')}
new={c['id']:c for c in read(auth)}
changed={cid:sorted(k for k in set(c)|set(old[cid]) if c.get(k)!=old[cid].get(k)) for cid,c in new.items() if c!=old[cid]}
expected={cid:['stem'] for cid in plan};expected['pc-2013-hl-q9-e']=['rows']
assert changed==expected,changed
fig=read(R/f'components/MarkBank/figures-{S}.json');key=plan['pc-2012-hl-q6-b-5']['figure']
cut=R/f'components/MarkBank/cards/pictures/{S}.json'
def resolved(d):return {cid:[[v[0],[d['cuts'][i] for i in v[1]],{p:d['previews'][i] for p,i in v[2].items()} if len(v)>2 else {}] for v in rows] for cid,rows in d['cards'].items()}
before=resolved(read(O/'pr6-before-context-cuts.json'));after=resolved(read(cut))
assert set(before)-set(after)=={'pc-2013-hl-q8-b-5'} and all(after[k]==before[k] for k in after)
run('picture-verify',[sys.executable,'scripts/markbank/pictures/verify.py'])
run('receipt',[sys.executable,str(O.parent/'merge_receipt.py')])
run('reconcile',[sys.executable,'scripts/markbank/authoring/reconcile.py',S,'--baseline','write'],(0,120))
p=O/'pr6-cuts/authored.json';pack=read(p)
for c in pack[0]['cards']:
    if c['id'] in plan:c['stem']=new[c['id']]['stem']
    if c['id']=='pc-2013-hl-q9-e':c['rows']=new[c['id']]['rows']
    if c['id']=='pc-2012-hl-q6-b-5':c['questionFigure']=fig[key]
p.write_text(json.dumps(pack,ensure_ascii=False))
paths=read(O/'pr6-photo-source.json')
(O/'pr6-final-photo-source.json').write_text(json.dumps({p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},indent=2)+'\n')
run('capture',['bash',str(O/'capture-pr6-context.sh')])
run('subject-suite',['npx','vitest','run','test/markBankDeck','test/markBankPicturesOnCard','test/markBankCoverage','test/atlasModelLink','test/atlasModelChecks','test/markBankServing','test/studyclixQuestionParity','test/physicsChemistry2012Brownian','test/physicsChemistry2013Titration','--reporter=json','--outputFile='+str(O/'pr6-final-tests.json')],(0,1))
run('classify-tests',[sys.executable,str(O/'classify-pr6-tests.py')])
run('test-types',['npm','run','typecheck:test'])
run('new-test-lint',['npx','eslint','test/physicsChemistry2013Titration.test.ts','--max-warnings','0'])
(O/'pr6-final-code-checks.json').write_text(json.dumps({'typecheck':0,'typecheck-test':0,'lint':0,'new-test-lint':0,'note':'App typecheck and full lint passed initially; test types rerun after linking existing functions dependencies; new scoring test linted.'},indent=2)+'\n')
for seed in ['0','1']:
    os.environ['PYTHONHASHSEED']=seed;os.environ['SHIPPED']='2026 2025 2024 2023 2022 2021 2019 2018 2017 2016 2015 2014'
    run('shipped-repro-'+seed,[sys.executable,str(O.parent/'cuts-20261212/repro.py')])
    assert 'TOTAL DIFF 0' in (O/f'pr6-context-shipped-repro-{seed}.log').read_text()
(O/'pr6-context-refinements-complete.json').write_text(json.dumps({'changedFields':changed,'other4200Cards':'exact','oneFigure':key,'printedCuts':'806 stacks exact; one reviewed obsolete decorative ice cut removed','subjectSuite':'all subject and structural checks pass; 37 reviewed other-subject sparse assets missing','review':'36 new captures awaiting personal inspection'},indent=2)+'\n')
print('Context refinements generated and checked; app visual acceptance still required.',flush=True)
