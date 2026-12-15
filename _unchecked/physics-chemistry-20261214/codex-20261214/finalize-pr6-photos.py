"""Consolidate already personally inspected captures, with exact file/input hashes."""
import json,hashlib
from pathlib import Path
O=Path(__file__).parent;R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');T=O.parent.parent/'tools/card-photos';P=O/'pr6-photo-review'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
progress=read(P/'context-review-progress.json');assert len(progress)==18
context=[]
for package in ['PC6CTX','PC6CTXDARK']:
 for c in read(T/'samples'/f'{package}.json')['cards']:
  name=f'{package}-{c["card"]}.jpg';r=progress[name]
  assert r['verdict']=='accepted' and sha(P/name)==r['sha256']
  for size in ['laptop','phone']:
   root=T/'shots'/package/'after/pc';im=root/f'{c["card"]}-{size}-{c["show"]}.png';log=root/f'{c["card"]}-{size}.log'
   assert 'DONE' in log.read_text()[-200:]
   context.append({'package':package,'id':c['card'],'size':size,'state':c['show'],'path':str(im),'sha256':sha(im),'verdict':'accept','note':r['note']})
assert len(context)==36
accepted=[r for r in read(P/'original-review.json') if r['verdict']=='accept']+read(P/'first-fixes-accepted.json')+context
assert len(accepted)==96
assert len({(r['package'],r['id'],r['size'],r['state']) for r in accepted})==96
for row in accepted:assert sha(row['path'])==row['sha256'],row['path']
inputs=read(O/'pr6-final-photo-source.json')
for path,h in inputs.items():assert sha(R/path)==h,path
(P/'context-accepted.json').write_text(json.dumps(context,indent=2)+'\n')
(P/'final-acceptance.json').write_text(json.dumps({'acceptedCaptures':96,'unresolvedVisualFindings':0,'sourceInputs':inputs,'captures':accepted,'note':'48 original accepted captures,12 first replacements,36 context/scoring replacements. Superseded original findings excluded. All images personally inspected at laptop and phone sizes in light and dark.'},indent=2)+'\n')
print('96 actual application views accepted,0 unresolved visual findings, source bytes and captures bound.')
