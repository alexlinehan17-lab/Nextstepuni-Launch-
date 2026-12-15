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
assert (O/'pr6-photo-corrections-complete.json').exists()
checks=read(O/'pr6-local-check-results.json');assert checks=={'subject-suite':1,'typecheck':0,'typecheck-test':2,'lint':0},checks
review=read(O/'pr6-initial-failure-review.json')
for name,digest in review['logs'].items():assert hashlib.sha256((O/name).read_bytes()).hexdigest()==digest
assert review['sparseAssetFailures']==37 and review['missingFunctionsModules']==13
plan=read(O/'pr6-context-refinements-plan.json')
auth=R/f'scripts/markbank/authored/{S}.json';old={c['id']:c for c in read(auth)}
backup=O/'pr6-before-context-refinements.json';assert not backup.exists();backup.write_bytes(auth.read_bytes())
fpath=R/f'components/MarkBank/figures-{S}.json';oldfig=read(fpath)
cut=R/f'components/MarkBank/cards/pictures/{S}.json';oldcuts=cut.read_bytes()
for year in [2013,2012]:
    for level in ['hl','ol']:
        run(f'helper-{year}-{level}',[sys.executable,str(O/f'finish-{year}-{level}-review.py')])
        run(f'write-{year}-{level}',[sys.executable,'scripts/markbank/authoring/pc_all.py',str(year),level,'--write'])
new={c['id']:c for c in read(auth)};assert set(new)==set(old) and len(new)==4209
changed={cid:[k for k in set(c)|set(old[cid]) if c.get(k)!=old[cid].get(k)] for cid,c in new.items() if c!=old[cid]}
expected={cid:['stem'] for cid in plan};expected['pc-2013-hl-q9-e']=['rows']
assert {k:sorted(v) for k,v in changed.items()}==expected,changed
scoring=new['pc-2013-hl-q9-e'];assert scoring['totalMarks']==18 and len(scoring['rows'])==5
volume=next(r for r in scoring['rows'] if r.get('route')=='volumes')
assert volume['permittedMarks']==[0,6,9] and volume['marks']==9 and not volume.get('parts')
assert 'correct acid without deduction shown...6' in volume['contextNote']
calc=next(r for r in scoring['rows'] if r.get('route')=='calculation')
assert [r['marks'] for r in calc['parts']]==[3,3,3]
assert calc['parts'][-1]['permittedMarks']==[0,2,3]
assert scoring['rows'][-1]['permittedMarks']==[0,2,3]
for cid,v in plan.items():
    stem=old[cid]['stem'];assert stem.startswith(v['removePrefix'])
    expected=stem[len(v['removePrefix']):]
    if v.get('stopBefore'):expected=expected.split(v['stopBefore'],1)[0]
    assert new[cid]['stem']==expected,(cid,new[cid]['stem'],expected)
fig=read(fpath);key=plan['pc-2012-hl-q6-b-5']['figure']
assert set(fig)==set(oldfig)
assert {k for k in fig if fig[k]!=oldfig[k]}=={key}
assert fig[key]['sourceRect']==[189,256,441,272] and fig[key]['sourcePage']==5
assert {k for k in set(fig[key])|set(oldfig[key]) if fig[key].get(k)!=oldfig[key].get(k)} <= {'sourceRect','md5','alt'}
run('deck',['node','scripts/markbank/build-deck.mjs',str(auth)])
run('pictures',[sys.executable,'scripts/markbank/pictures/build.py','--subject',S,'--jobs','1','--report',str(O/'pr6-context-picture-report.json')])
assert cut.read_bytes()==oldcuts,'Printed cuts changed; inspect before proceeding'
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
for seed in ['0','1']:
    os.environ['PYTHONHASHSEED']=seed;os.environ['SHIPPED']='2026 2025 2024 2023 2022 2021 2019 2018 2017 2016 2015 2014'
    run('shipped-repro-'+seed,[sys.executable,str(O.parent/'cuts-20261212/repro.py')])
    assert 'TOTAL DIFF 0' in (O/f'pr6-context-shipped-repro-{seed}.log').read_text()
(O/'pr6-context-refinements-complete.json').write_text(json.dumps({'changedFields':changed,'other4200Cards':'exact','oneFigure':key,'printedCuts':'exact','subjectSuite':'all subject and structural checks pass; 37 reviewed other-subject sparse assets missing','review':'36 new captures awaiting personal inspection'},indent=2)+'\n')
print('Context refinements generated and checked; app visual acceptance still required.',flush=True)
