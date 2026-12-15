"""Read-only live-fix preview: no deck, figure or reader file is written."""
import sys,json,re,hashlib,subprocess
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'scripts/markbank/authoring'))
import pc_all
original_live=pc_all.PCC.PP.LIVE_YEARS
pc_all.PCC.PP.LIVE_YEARS=set()
def figure_ref(self,card,spec,which):
 f=spec[which];solution=which=='solution'
 key=f'physics-and-chemistry-{card["id"][3:]}-{"scheme" if solution else "paper"}'
 if solution:card['figureKey']=key
 else:
  card['questionFigureKey']=key;card['questionFigureIncludesPrompt']=bool(f.get('prompt'))
  if f.get('labels'):card['labelKey']=[{'letter':a,'meaning':b,'askedInThisQuestion':c} for a,b,c in f['labels']]
pc_all.Sitting._figure=figure_ref
live={c['id']:c for c in json.loads((ROOT/'scripts/markbank/authored/physics-and-chemistry.json').read_text()) if c['year'] in [2025,2026]}
preview={};checks=[]
for year in [2026,2025]:
 for level in ['hl','ol']:
  s=pc_all.Sitting(year,level);leaves,missing,bad=s.check_census()
  checks.append({'year':year,'level':level,'cards':len(s.cards),'problems':s.problems,'missing':missing,'badTotals':bad})
  preview.update({c['id']:c for c in s.cards})
diff=[]
for cid in sorted(live.keys() & preview.keys()):
 a,b=live[cid],preview[cid];fields=[k for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)]
 if fields:diff.append({'id':cid,'fields':fields,'before':{k:a.get(k) for k in fields},'after':{k:b.get(k) for k in fields}})
report={'status':'UNREVIEWED preview; do not apply wholesale','base':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'checks':checks,'added':sorted(preview.keys()-live.keys()),'removed':sorted(live.keys()-preview.keys()),'changes':diff}
(OUT/'ungated-preview-current.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(OUT/'ungated-cards-current.json').write_text(json.dumps(list(preview.values()),ensure_ascii=False,indent=2))
print('Live',len(live),'preview',len(preview),'changes',len(diff),'added',report['added'],'removed',report['removed'])
print('Immutable changes',[(x['id'],[k for k in x['fields'] if k in ['conceptId','totalMarks','id']]) for x in diff if set(x['fields']) & {'conceptId','totalMarks','id'}])
for c in checks:print(c)
