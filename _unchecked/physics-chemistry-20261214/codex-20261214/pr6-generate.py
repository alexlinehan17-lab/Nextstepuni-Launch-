"""Generate the reviewed 2013/2012 batch; invoke only through heavy.sh."""
import json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
OUT=Path(__file__).parent
os.chdir(ROOT)
def guard():
    if shutil.disk_usage(ROOT).free < 8*1024**3: raise SystemExit(75)
def run(label,args,ok=(0,),env=None):
    guard(); print(label,flush=True)
    with (OUT/f'pr6-{label}.log').open('w') as f:
        r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,env=env)
    assert r.returncode in ok,(label,r.returncode)
    return r.returncode
def read(p): return json.loads(Path(p).read_text())
guard()
auth=Path('scripts/markbank/authored/physics-and-chemistry.json')
old={c['id']:c for c in json.loads(subprocess.check_output(['git','show','HEAD:'+str(auth)]))}
assert len(old)==3647 and not any(c['year'] in [2013,2012] for c in old.values())
draft={c['id']:c for c in read(OUT/'pr6-cuts/authored.json')[0]['cards']}
assert len(draft)==562
if not {'--resume-runtime','--resume-cuts'} & set(sys.argv):
    for year in [2013,2012]:
        for level in ['hl','ol']:
            run(f'write-{year}-{level}',[sys.executable,'scripts/markbank/authoring/pc_all.py',str(year),level,'--write'])
new={c['id']:c for c in read(auth)}
assert len(new)==4209
assert all(new[k]==v for k,v in old.items()),'Existing card changed'
assert set(new)-set(old)==set(draft),'Draft IDs differ'
strip={'questionFigure','figure','paperFileid','kind'}
differences=[]
for cid,expected in draft.items():
    expected={k:v for k,v in expected.items() if k not in strip}
    if new[cid]!=expected:
        differences.append({'id':cid,'fields':[k for k in expected.keys()|new[cid].keys() if expected.get(k)!=new[cid].get(k)]})
(OUT/'pr6-draft-comparison.json').write_text(json.dumps(differences,indent=2))
assert not differences,differences
if not {'--resume-runtime','--resume-cuts'} & set(sys.argv):
    run('deck',['node','scripts/markbank/build-deck.mjs',str(auth)])
if '--resume-cuts' not in sys.argv:
    run('runtime',['node','scripts/markbank/pictures/dump-runtime.mjs',str(OUT/'pr6-runtime.json'),'authored'])
runtime=read(OUT/'pr6-runtime.json')
actual=[c for deck in runtime if deck['subjectId']=='physics-and-chemistry' for c in deck['cards'] if c['id'] in draft]
assert len(actual)==562 and len({c['id'] for c in actual})==562
for c in actual:
    expected=draft[c['id']]
    for k in ['questionText','stem','paperFileid']:
        assert c.get(k)==expected.get(k),(c['id'],k,c.get(k),expected.get(k))
    for k in ['sourceMaterial','additionalSourceMaterials']:
        def source(v):
            if isinstance(v,list):return [source(i) for i in v]
            return {a:b for a,b in v.items() if a!='presentationNote'} if isinstance(v,dict) else v
        assert source(c.get(k))==source(expected.get(k)),(c['id'],k)
    for k in ['questionFigure','figure']:
        a,b=c.get(k),expected.get(k)
        assert bool(a)==bool(b),(c['id'],k)
        if a:
            for f in ['src','alt','attribution','includesPrompt','solution']:
                assert a.get(f)==b.get(f),(c['id'],k,f,a.get(f),b.get(f))
            assert a['srcHash']==b['md5'],(c['id'],k,'image bytes')
actual_path=OUT/'pr6-cuts/actual-runtime.json'
actual_path.write_text(json.dumps([{'subjectId':'physics-and-chemistry','level':'mixed','cards':actual}],ensure_ascii=False))
actualout=OUT/'pr6-cuts/actual-auto';actualout.mkdir(exist_ok=True)
if '--resume-cuts' not in sys.argv:
    run('measure-new',['node','scripts/markbank/pictures/measure.mjs',str(actual_path),'--out',str(OUT/'pr6-cuts/actual-faults.json')])
    sys.path.insert(0,str(ROOT/'scripts/markbank/pictures'))
    import build
    build.OUT=str(actualout);build.PREVIEWS=str(actualout/'previews')
    fault=read(OUT/'pr6-cuts/actual-faults.json')
    _,report=build.build_subject(('physics-and-chemistry',actual,{r['id']:r for r in fault['rows']},set(fault['shown']),False))
    (actualout/'report.json').write_text(json.dumps(report,ensure_ascii=False))
def expanded_cuts(d):
    # Runtime visits levels before years; numeric cut/preview indices therefore
    # differ from the draft. Resolve both tables before comparing source geometry.
    return {'meta':d['meta'],'printedWords':sorted(d.get('printedWords',[])),
            'cards':{cid:[[v[0],[d['cuts'][i] for i in v[1]],
                           {p:d['previews'][i] for p,i in v[2].items()} if len(v)>2 else {}]
                          for v in rows] for cid,rows in d['cards'].items()}}
assert expanded_cuts(read(actualout/'physics-and-chemistry.json'))==expanded_cuts(read(OUT/'pr6-cuts/physics-and-chemistry.json')),'Actual automatic source regions/previews differ from reviewed draft'
print('All 562 actual cards and 28 automatic cut stacks match the reviewed draft',flush=True)
choices_path=Path('scripts/markbank/pictures/page-choices.json')
choices=read(choices_path);props={k:v for k,v in read(OUT/'pr6-cuts/proposals.json').items() if not k.startswith('_')}
assert len(props)==28 and set(props)<=set(draft)
assert not set(props)&set(choices),'Unexpected existing choice'
choices.update(props);choices_path.write_text(json.dumps(choices,ensure_ascii=False,indent=2)+'\n')
run('filing',[sys.executable,'-c','import sys; sys.path.insert(0,"scripts/markbank/authoring"); import pc_all; print(pc_all.write_filing())'])
run('ask-topics',['node','scripts/atlas-model/build-ask-topics.mjs','physics-and-chemistry'])
if run('atlas-write',['npx','vitest','run','test/atlasModelChecks.test.ts'],ok=(0,1),env={**os.environ,'ATLAS_MISSES_WRITE':'1'})==1:
    run('atlas-check',['npx','vitest','run','test/atlasModelChecks.test.ts'])
run('showcase',['node','scripts/build-subject-showcase.mjs'])
run('landing',['node','scripts/landing/ask-topics.mjs'])
run('pictures',[sys.executable,'scripts/markbank/pictures/build.py','--subject','physics-and-chemistry','--jobs','1','--report',str(OUT/'pr6-picture-report.json')])
run('picture-verify',[sys.executable,'scripts/markbank/pictures/verify.py'])
run('receipt',[sys.executable,str(OUT.parent/'merge_receipt.py')])
run('reconcile',[sys.executable,'scripts/markbank/authoring/reconcile.py','physics-and-chemistry','--baseline','write'],ok=(0,120))
print('PR6 canonical generation completed; app review and release checks still required.',flush=True)
(OUT/'pr6-generation-complete.json').write_text(json.dumps({'base':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'cards':4209,'added':562,'draftCardComparison':'equal','automaticCutComparison':'equal','handCuts':28},indent=2))
