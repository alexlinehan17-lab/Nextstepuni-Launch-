#!/usr/bin/env python3
"""Add four reviewed Higher tasks and repair twelve Ordinary tasks with stable identities."""
import argparse, copy, hashlib, json, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE='ee39064c3d1cc1e2bc0841f72b9af92cb242f92a'
REVIEW=ROOT/'scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203'
CONTRACTS=ROOT/'scripts/markbank/authoring/reviews/classical-source-contracts-20261203'
PATHS=['scripts/markbank/authored/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','scripts/markbank/authoring/exclusions/classical-studies.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def original(p):return json.loads(subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT))
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
 selection=json.loads((REVIEW/'selection.json').read_text());cards=json.loads((REVIEW/'cards.json').read_text());filings=json.loads((REVIEW/'filings.json').read_text())
 assert sha(REVIEW/'cards.json')==selection['cardsSha256'] and sha(REVIEW/'filings.json')==selection['filingsSha256']
 before=original(PATHS[0]);byid={c['id']:c for c in before};assert len(before)==727
 added=set(selection['addedCardIds']);repaired=set(selection['repairedCardIds']);assert len(added)==4 and len(repaired)==12
 accepted={}
 for folder,digest in selection['sourceBundles'].items():
  p=CONTRACTS/folder/'cards-source-proposal.json';assert sha(p)==digest;accepted.update({c['id']:c for c in json.loads(p.read_text())})
 fixture=ROOT/'test/fixtures/classicalConditionalHigher2024to2026.json';assert sha(fixture)==selection['fixtureSha256'];fixtures={c['id']:c for c in json.loads(fixture.read_text())}
 assert len(fixtures)==4
 for c in fixtures.values():assert {k:v for k,v in c.items() if k!='conditionalMarks'}==accepted[c['id']]
 assert len(cards)==len({c['id'] for c in cards})==16
 correction=REVIEW/'source-region-correction/coordinate-contract.json'
 assert sha(correction)==selection['sourceRegionCorrectionSha256']
 correction=json.loads(correction.read_text())
 assert correction['correctedCardsSha256']==selection['cardsSha256']
 assert len(correction['rectangles'])==27 and len(correction['changes'])==65
 for c in cards:
  expected=copy.deepcopy(fixtures.get(c['id'],accepted[c['id']]))
  if c['id'] in repaired:expected['conceptId']=byid[c['id']]['conceptId']
  for change in correction['changes']:
   if change['id']!=c['id']:continue
   materials=[expected['sourceMaterial']] if change['field']=='sourceMaterial' else expected['additionalSourceMaterials']
   region=materials[change['materialIndex']]['regions'][change['regionIndex']]
   assert region['r']==change['before'];region['r']=change['after']
   x0,y0,x1,y1=region['r'];assert 0<=x0<x1<=1 and 0<=y0<y1<=1
  assert c==expected;assert sum(r['marks'] for r in c['rows'])==c['totalMarks']
  if c['level']=='higher':
   assert c['conditionalMarks']['unitGroups'][0]['rowIds']==['p1','p2','p3','p4']
   assert c['conditionalMarks']['unitGroups'][0]['maximumPositiveWithoutAll']==3
   assert c['conditionalMarks']['rows'][0]['maximumWithoutAll']==(12 if c['year']==2025 else 10)
  else:assert 'conditionalMarks' not in c and c['totalMarks']==(30 if c['id'].endswith('q11b') else 50)
 assert set(byid)&{c['id'] for c in cards}==repaired
 replacements={c['id']:c for c in cards if c['id'] in repaired}
 after=[replacements.get(c['id'],c) for c in before]+[c for c in cards if c['id'] in added]
 assert [c['id'] for c in after[:727]]==[c['id'] for c in before]
 assert all(c==byid[c['id']] for c in after if c['id'] not in added|repaired)
 oldfilings=original(PATHS[1]);newfilings=copy.deepcopy(oldfilings);assert len(newfilings['asks'])==727
 for f in filings:
  c=next(c for c in cards if c['id']==f['id']);assert f['topicId']==c['topicId'] and f['additionalTopicIds']==c.get('additionalTopicIds',[]);newfilings['asks'][f['id']]=[f['headings'],'x']
 assert len(newfilings['asks'])==731 and all(newfilings['asks'][k]==v for k,v in oldfilings['asks'].items() if k not in repaired)
 refs=set()
 for c in cards:
  m=re.fullmatch(r'clas-(\d{4})-(hl|ol)-q(\d+)([a-z]?)',c['id']);assert m;year,level,num,part=m.groups();refs.add(f'{year} {level.upper()} Q{num}'+(f'({part})' if part else ''))
 excluded=original(PATHS[2]);resolved=[e for e in excluded if any(e['ref']==ref or e['ref'].startswith(ref+'(') for ref in refs)];remaining=[e for e in excluded if e not in resolved]
 outputs=[after,newfilings,remaining]
 for p,d in zip(PATHS,outputs):
  predecessor=json.loads(subprocess.check_output(['git','show',correction['predecessorHead']+':'+p],cwd=ROOT))
  assert json.loads((ROOT/p).read_text()) in [original(p),predecessor,d],p
 if args.write:
  for p,d in zip(PATHS,outputs):
   options={'separators':(',',':')} if p==PATHS[1] else {'indent':1 if p==PATHS[2] else 2};(ROOT/p).write_text(json.dumps(d,ensure_ascii=False,**options)+'\n')
  (REVIEW/'resolved-exclusions.json').write_text(json.dumps(resolved,indent=2)+'\n')
 proof={'base':BASE,'authoredBefore':727,'authoredAfter':731,'allPreviousIdsConceptIdsAndOrderExact':all((a['id'],a['conceptId'])==(b['id'],b['conceptId']) for a,b in zip(after,before)),'otherPreviousCompleteObjectsUnchanged':715,'previousFilingsOutsideRepairsPreserved':715,'newExactSourceCards':4,'repairedSourceCards':12,'resolvedExclusions':[e['ref'] for e in resolved],'sourceBundles':selection['sourceBundles'],'conditionalFixtureFieldsExact':True,'written':args.write,'runtimeAccepted':False,'approvedVisualAccepted':False,'liveAccepted':False}
 (REVIEW/'authoring-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
if __name__=='__main__':main()
