import json,subprocess,copy,hashlib,re
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(description='Prove the scoped boundary patch against the supplied pre-patch commit.')
parser.add_argument('--base', required=True)
args=parser.parse_args()
r=Path(__file__).resolve().parents[5];root='scripts/markbank/authoring/reviews/applied-boundaries-20261201'
review=json.loads((r/root/'review.json').read_text()); by={x['cardId']:x for x in review['records']}
def before(path): return subprocess.check_output(['git','show',args.base+':'+path],cwd=r)
f='components/MarkBank/cards/applied-maths/reviewed.json';old=json.loads(before(f));new=json.loads((r/f).read_bytes());assert [x['id'] for x in old]==[x['id'] for x in new]
changed=[]
for a,b in zip(old,new):
 if a==b:continue
 cid=a['id'];assert cid in by,cid
 rec=by[cid]; expected=copy.deepcopy(a);expected['sourceMaterial']['regions']=rec['paperRegions']
 if rec.get('solutionBoundary'):
  expected['rubric']['solution']['regions']=[rec['solutionBoundary']['region']]
  for x,y in zip(expected['rubric']['allocations'],b['rubric']['allocations']):
   x['region']=y['region']
   reg=y['region'];outer=rec['solutionBoundary']['region'];assert reg['p']==rec['solutionBoundary']['page']
   assert all([reg['r'][0]>=outer[0],reg['r'][1]>=outer[1],reg['r'][2]<=outer[2],reg['r'][3]<=outer[3]]),cid
 assert expected==b,f'Unexpected field change: {cid}'
 changed.append(cid)
assert set(changed)==set(by),(changed,list(by))
assert json.loads((r/'scripts/markbank/authored/applied-maths-steps-residue.json').read_text())['cards']==[]
runtime={}
for level in ['higher','ordinary']:
 f=f'components/MarkBank/cards/applied-maths/{level}.ts';assert before(f)==(r/f).read_bytes()
 ids=re.findall(r'^    id: "([^"]+)"',before(f).decode(),re.M); original=set(ids)
 ids += [x['id'] for x in new if x['level']==level and x['id'] not in original]
 assert len(ids)==len(set(ids));runtime[level]=len(ids)
f='components/MarkBank/cards/applied-maths/reviewed.ts';assert before(f)==(r/f).read_bytes()
f='data/examTopics/applied-mathematics-reviewed-questions.json';assert before(f)==(r/f).read_bytes()
for path in (r/'scripts/markbank/authoring/translated/applied-maths').glob('*.json'):
 oldt=json.loads(before(str(path.relative_to(r))));newt=json.loads(path.read_text())
 for x,y in zip(oldt['papers'],newt['papers']):x['canonicalReviewSha256']=y['canonicalReviewSha256']
 assert oldt==newt,path
map_changes=json.loads((r/root/'paper-trail-map-changes.json').read_text())
for path in sorted({item['file'] for item in map_changes}):
 expected=json.loads(before(path)); actual=json.loads((r/path).read_text())
 for item in [item for item in map_changes if item['file']==path]:
  keys=item['pointer'].strip('/').split('/'); target=expected
  for key in keys[:-1]: target=target[int(key)] if isinstance(target,list) else target[key]
  key=int(keys[-1]) if isinstance(target,list) else keys[-1]
  assert target[key]==item['before'],item
  target[key]=item['after']
 assert expected==actual,path
proof=dict(base=subprocess.check_output(['git','rev-parse',args.base],cwd=r,text=True).strip(),reviewedCards=len(new),unchangedFullObjects=len(new)-len(changed),changed=changed,runtimeCardCounts=runtime,atlasRowsAndRuntimeFactoriesUnchanged=True,nativeIrishCoordinatesWordingAndScoringUnchanged=True,stepsResidue=0,paperTrailMapChanges=map_changes)
(r/root/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
