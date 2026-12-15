"""Correct the three new cards found in actual app review; within heavy.sh."""
import json,os,shutil,subprocess,sys,hashlib
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
os.chdir(R)
def run(name,args,allowed=(0,)):
    assert shutil.disk_usage(R).free>=8*1024**3
    print('photo-fix '+name,flush=True)
    with (O/f'pr6-photo-fix-{name}.log').open('w') as log:
        r=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode in allowed,(name,r.returncode)
p=R/'scripts/markbank/authored/physics-and-chemistry.json'
old={c['id']:c for c in json.loads(p.read_text())}
(O/'pr6-before-photo-corrections.json').write_text(json.dumps(list(old.values()),ensure_ascii=False))
imagep=R/'components/MarkBank/figures-physics-and-chemistry.json';oldimages=imagep.read_bytes()
cutp=R/'components/MarkBank/cards/pictures/physics-and-chemistry.json';oldcuts=cutp.read_bytes()
for level in ['hl','ol']:
    run('helper-'+level,[sys.executable,str(O/f'finish-2012-{level}-review.py')])
    run('write-'+level,[sys.executable,'scripts/markbank/authoring/pc_all.py','2012',level,'--write'])
new={c['id']:c for c in json.loads(p.read_text())}
assert set(new)==set(old) and len(new)==4209
changed={cid:[k for k in set(c)|set(old[cid]) if c.get(k)!=old[cid].get(k)] for cid,c in new.items() if c!=old[cid]}
expected={'pc-2012-hl-q8-d-2':['stem'],'pc-2012-hl-q8-d-3':['stem'],'pc-2012-ol-q4-b-3':['rows']}
assert changed==expected,changed
assert imagep.read_bytes()==oldimages,'Figure changed'
for cid in ['pc-2012-hl-q8-d-2','pc-2012-hl-q8-d-3']:
    assert new[cid]['stem']==old[cid]['stem'].split('the type of ',1)[1]
b=new['pc-2012-ol-q4-b-3'];assert b['totalMarks']==12
for route in ['smoke','pollen']:
    rows=[r for r in b['rows'] if r.get('route')==route]
    assert len(rows)==3 and rows[-1]['verbatim']=='Observation: description of motion observed'
    assert rows[-1]['marks']==3 and rows[0]['group']['claimMax']==2 and rows[0]['group']['perOption']==3
assert all(r.get('route') for r in b['rows'])
run('deck',['node','scripts/markbank/build-deck.mjs',str(p)])
run('pictures',[sys.executable,'scripts/markbank/pictures/build.py','--subject','physics-and-chemistry','--jobs','1','--report',str(O/'pr6-final-picture-report.json')])
assert cutp.read_bytes()==oldcuts,'Printed cuts changed after a text/control-only fix'
run('reconcile',[sys.executable,'scripts/markbank/authoring/reconcile.py','physics-and-chemistry','--baseline','write'],(0,120))
draftp=O/'pr6-cuts/authored.json';pack=json.loads(draftp.read_text())
for c in pack[0]['cards']:
    for k in changed.get(c['id'],[]):c[k]=new[c['id']][k]
draftp.write_text(json.dumps(pack,ensure_ascii=False))
paths=json.loads((O/'pr6-photo-source.json').read_text())
(O/'pr6-fixed-photo-source.json').write_text(json.dumps({p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},indent=2))
run('capture',['bash',str(O/'capture-pr6-fixes.sh')])
(O/'pr6-photo-corrections-complete.json').write_text(json.dumps({'changedFields':changed,'other4206Cards':'exact','figures':'exact','printedCuts':'exact','review':'replacement app captures awaiting visual acceptance'},indent=2)+'\n')
