#!/usr/bin/env python3
"""Import nine independently reviewed Classical tasks with accepted conditional fixtures."""
import argparse, copy, hashlib, json, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE='7c9baef9b8ef18a6d3829979d134f1dc4b7b43bd'
REVIEW=ROOT/'scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203'
CONTRACTS=ROOT/'scripts/markbank/authoring/reviews/classical-source-contracts-20261203'
PATHS=['scripts/markbank/authored/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','scripts/markbank/authoring/exclusions/classical-studies.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def original(p):return json.loads(subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT))
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
 selection=json.loads((REVIEW/'selection.json').read_text());cards=json.loads((REVIEW/'cards.json').read_text());filings=json.loads((REVIEW/'filings.json').read_text())
 assert sha(REVIEW/'cards.json')==selection['cardsSha256'] and sha(REVIEW/'filings.json')==selection['filingsSha256']
 bundles={'2023-higher-extended':'af65c8e59ef3eeb1304e3c02664abd47d73c5eac0314ea3307efe0ec83cb5a27','2024-ordinary-remaining':'5a5e1e8f3e9acae04b2e5c5cae06d18aabadbab625e17cf907ea1a6ba6b33535','2026-higher-extended':'88ea099f73b2b5ab4d939925d9f8a0de64895a2c153ff18381b2451413a29e84'}
 accepted={}
 for folder,digest in bundles.items():
  p=CONTRACTS/folder/'cards-source-proposal.json';assert sha(p)==digest;accepted.update({c['id']:c for c in json.loads(p.read_text())})
 fixtures={}
 for file,digest in [('classicalConditionalAssessment2024.json','d5c9e81fe0779ede722d2ed078363003fcbbc0b2e8cacd910c0cf53972ebf9a7'),('classicalConditionalHigher2023.json','2851aecab49f0bb1ebcaf7d62e8087980fff0f2893c4c4a9ad7e16ba11b29518')]:
  p=ROOT/'test/fixtures'/file;assert sha(p)==digest;values=json.loads(p.read_text());values=values if isinstance(values,list) else [values]
  for c in values:
   assert {k:v for k,v in c.items() if k!='conditionalMarks'}==accepted[c['id']];fixtures[c['id']]=c
 assert len(cards)==len({c['id'] for c in cards})==9
 for c in cards:
  assert c==fixtures.get(c['id'],accepted[c['id']]);assert sum(r['marks'] for r in c['rows'])==c['totalMarks']
  if c['id'].startswith('clas-2023-hl-'):
   assert c['conditionalMarks']['unitGroups'][0]['rowIds']==['p1','p2','p3','p4'];assert c['conditionalMarks']['unitGroups'][0]['maximumPositiveWithoutAll']==3;assert c['conditionalMarks']['rows'][0]['maximumWithoutAll']==10
  elif c['year']==2026:assert 'conditionalMarks' not in c and c['totalMarks']==80
  else:assert c['totalMarks']==50 and [r['maximumWithoutAll'] for r in c['conditionalMarks']['rows']]==[15,14]
 before=original(PATHS[0]);assert len(before)==718 and not({c['id'] for c in before}&{c['id'] for c in cards});after=before+cards
 oldfilings=original(PATHS[1]);newfilings=copy.deepcopy(oldfilings)
 assert len(newfilings['asks'])==718
 for f in filings:
  c=next(c for c in cards if c['id']==f['id']);assert f['topicId']==c['topicId'] and f['additionalTopicIds']==c.get('additionalTopicIds',[]);newfilings['asks'][f['id']]=[f['headings'],'x']
 assert len(newfilings['asks'])==727 and all(newfilings['asks'][k]==v for k,v in oldfilings['asks'].items())
 refs=set()
 for c in cards:
  m=re.fullmatch(r'clas-(\d{4})-(hl|ol)-q(\d+)([a-z]?)',c['id']);assert m;year,level,num,part=m.groups();refs.add(f'{year} {level.upper()} Q{num}'+(f'({part})' if part else ''))
 excluded=original(PATHS[2]);resolved=[e for e in excluded if any(e['ref']==ref or e['ref'].startswith(ref+'(') for ref in refs)];remaining=[e for e in excluded if e not in resolved]
 assert len(resolved)==7,[e['ref'] for e in resolved]
 outputs=[after,newfilings,remaining]
 for p,d in zip(PATHS,outputs):assert json.loads((ROOT/p).read_text()) in [original(p),d],p
 if args.write:
  for p,d in zip(PATHS,outputs):
   options={'separators':(',',':')} if p==PATHS[1] else {'indent':1 if p==PATHS[2] else 2};(ROOT/p).write_text(json.dumps(d,ensure_ascii=False,**options)+'\n')
  (REVIEW/'resolved-exclusions.json').write_text(json.dumps(resolved,indent=2)+'\n')
 proof={'base':BASE,'authoredBefore':718,'authoredAfter':727,'allPreviousCompleteObjectsAndOrderExact':after[:718]==before,'previousFilingsPreserved':718,'newExactSourceCards':9,'resolvedExclusions':[e['ref'] for e in resolved],'sourceBundles':bundles,'conditionalFixtureFieldsExact':True,'written':args.write,'runtimeAccepted':False,'approvedVisualAccepted':False,'liveAccepted':False}
 (REVIEW/'authoring-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
if __name__=='__main__':main()
