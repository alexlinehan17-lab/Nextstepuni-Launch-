"""Read-only rehearsal of the remaining source builders, never saving a deck."""
import sys,json,hashlib,copy,importlib,datetime
from pathlib import Path
sys.dont_write_bytecode=True
old=Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Continuation-20261106')
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
out=root/'scripts/markbank/authoring/reviews/russian-resume-20261129/builder-preflight'
out.mkdir(exist_ok=True)
sys.path.insert(0,str(old/'scripts/markbank/authoring'))
from ru_no_answer import annotate_no_answers
expected={c['id']:c for c in json.loads((old/'scripts/markbank/authored/russian-reviewed.json').read_text())}
sittings=[(2016,'hl'),(2015,'ol'),(2015,'hl'),(2014,'ol'),(2014,'hl'),(2013,'ol'),(2013,'hl'),(2012,'ol'),(2012,'hl'),(2011,'ol'),(2011,'hl'),(2010,'ol'),(2010,'hl')]
results=[]
def strip_dates(c):
 c=copy.deepcopy(c)
 if 'review' in c:c['review'].pop('reviewedAt',None)
 return c
for year,short in sittings:
 name=f'ru_review_{year}_{short}';module=importlib.import_module(name)
 raw=module.build(); before={c['id']:copy.deepcopy(c) for c in raw};cards=annotate_no_answers(raw)
 differences=[]
 for c in cards:
  if strip_dates(c)!=strip_dates(expected[c['id']]):
   a,b=strip_dates(c),strip_dates(expected[c['id']]);differences.append({'id':c['id'],'fields':[k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)]})
 missing=sorted(k for k,c in expected.items() if c['year']==year and c['level']==('higher' if short=='hl' else 'ordinary') and k not in {x['id'] for x in cards})
 changed=[c['id'] for c in cards if before[c['id']]!=c]
 result={'sitting':f'{year}-{short}','builtCards':len(cards),'expectedCards':sum(c['year']==year and c['level']==('higher' if short=='hl' else 'ordinary') for c in expected.values()),'savedNoticeNormalization':changed,'differencesFromReviewedAuthoredCards':differences,'missingCards':missing,'sourceModuleSha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),'ok':not differences and not missing}
 results.append(result);print(json.dumps(result),flush=True)
 (out/f'{year}-{short}.json').write_text(json.dumps(result,indent=2)+'\n')
(out/'summary.json').write_text(json.dumps({'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mode':'read-only builders; no save_reviewed, no runtime regeneration, no existing card files written','results':results,'allPassed':all(r['ok'] for r in results)},indent=2)+'\n')
assert all(r['ok'] for r in results),'Inspect exact differences before replay'
