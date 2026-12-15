"""Draft source ledger overrides and trial them in memory. Never writes release files."""
import copy, hashlib, json, re, shutil, sys
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry'); O=Path(__file__).parent
assert shutil.disk_usage(R).free>=8*1024**3
sys.path.insert(0,str(R/'scripts/markbank/authoring'))
import importlib.util, pc_paper
module_spec=importlib.util.spec_from_file_location('pc_all_live_trial',O/'pc_all-live-trial.py')
pc_all=importlib.util.module_from_spec(module_spec);sys.modules[module_spec.name]=pc_all
module_spec.loader.exec_module(pc_all)
assert pc_all.PCC.PP.LIVE_YEARS=={2025,2026}
base={c['id']:c for c in json.loads((R/'scripts/markbank/authored/physics-and-chemistry.json').read_text())}
plan=json.loads((O/'reviewed-text-plan.json').read_text())['planned']
removal=json.loads((O.parent/'live-cut-review/picture-removal-plan.json').read_text())
for cid,v in removal.items():
 if cid in plan:
  assert plan[cid]['before']==v['before']
 plan[cid]=v
assert len(plan)==101
for cid,v in plan.items():
 assert base[cid]==v['before'],('Stale proposal base',cid)
 for k in ['id','conceptId','rows','totalMarks','tariffModel','year','level']:
  assert v['proposed'][k]==v['before'][k],('Immutable delta',cid,k)
def norm(t): return ' '.join((t or '').split())
papers={}; cache={}; misses=[]; specs={}; lifts={}
def lift_exact(p,text):
 key=(p.year,p.path,text)
 if key not in cache:
  h=p.lift(text)
  cache[key]=h if h and h[1]>=.95 and norm(h[0])==norm(text) else None
 return cache[key]
def pieces(p,text):
 if not text:return []
 rest=norm(text); result=[]
 while rest:
  ends=[len(rest)]+[m.start() for m in reversed(list(re.finditer(' ',rest)))]
  for end in ends:
   piece=rest[:end];h=lift_exact(p,piece)
   if h:
    result.append({'text':h[0],'score':h[1],'firstToken':h[2],'lastToken':h[3],
                   'pages':sorted({p.segs[p.owner[i]].page for i in range(h[2],h[3]+1)})})
    rest=rest[end:].strip();break
  else:return None,rest
 return result,None
for cid,v in plan.items():
 c=v['proposed'];year=c['year'];level='hl' if c['level']=='higher' else 'ol';key=(year,level)
 if key not in papers:papers[key]=pc_paper.Paper(year,level)
 paper=papers[key];label=c['questionRef'].split(' ',2)[2];mod=pc_all.ledger_for(year,level)
 spec=copy.deepcopy(mod.LEDGER.get(label,{}));proof={}
 if c.get('stem')!=v['before'].get('stem'):
  result,bad=pieces(paper,c.get('stem','')) if c.get('stem') else ([],None)
  if bad:misses.append({'id':cid,'field':'stem','remaining':bad});continue
  spec['stem']=[x['text'] for x in result];proof['stem']=result
 if c['questionText']!=v['before']['questionText']:
  previous_glyphs=paper.glyph_labels
  if cid=='pc-2025-ol-q9-b-ii':paper.glyph_labels=True
  h=lift_exact(paper,c['questionText']);paper.glyph_labels=previous_glyphs
  if not h:misses.append({'id':cid,'field':'questionText','remaining':c['questionText']});continue
  spec['question']=h[0];proof['question']={'text':h[0],'score':h[1],'firstToken':h[2],'lastToken':h[3]}
 # Preserve this reviewed card's explicit picture/topic decision, regardless of contextual auto-detection.
 spec['picture']=bool(c.get('sourceMaterial'));spec['topic']=c['topicId']
 if v.get('ledgerFigure'):spec['qfigure']=copy.deepcopy(v['ledgerFigure'])
 if cid in ['pc-2025-hl-q12-c-i','pc-2025-hl-q9-c-iv','pc-2026-ol-q9-a-iii']:
  spec['glue']=False;spec['keepStem']=True
 if cid in ['pc-2025-ol-q5-b-i','pc-2026-ol-q5-b-i','pc-2026-hl-q11-d-iv','pc-2026-hl-q11-d-v']:
  spec['keepStem']=True
 if cid in ['pc-2025-hl-q11-b-ii','pc-2025-hl-q6-b-v']:
  assert len(c['sourceMaterial']['pages'])==1
  spec['picturePage']=c['sourceMaterial']['pages'][0]
 specs.setdefault(f'{year}-{level}',{})[label]=spec;lifts[cid]=proof
(O/'ledger-lift-trial.json').write_text(json.dumps({'status':'Source lift diagnostic; no release file written','misses':misses,'lifts':lifts,'overrides':specs},indent=2,ensure_ascii=False)+'\n')
print('Lifted',len(lifts),'of',len(plan),'card proposals;',len(misses),'require exact source resolution',flush=True)
if misses:
 for v in misses:print(v,flush=True)
 sys.exit(1)
# The source manifests/images stay untouched during text/source-attachment trial.
def figure_ref(self,card,spec,which):
 old=base[card['id']]
 if which=='qfigure' and plan.get(card['id'],{}).get('ledgerFigure'):
  card['questionFigureKey']='physics-and-chemistry-'+card['id'][3:]+'-paper'
  card['questionFigureIncludesPrompt']=False
  return
 names=['figureKey'] if which=='solution' else ['questionFigureKey','questionFigureIncludesPrompt','labelKey']
 for k in names:
  if k in old:card[k]=copy.deepcopy(old[k])
pc_all.Sitting._figure=figure_ref
actual={};checks=[]
for (year,level),paper in papers.items():
 mod=pc_all.ledger_for(year,level);mod.LEDGER.update(copy.deepcopy(specs[f'{year}-{level}']))
 s=pc_all.Sitting(year,level);leaves,missing,bad=s.check_census()
 checks.append({'year':year,'level':level,'cards':len(s.cards),'problems':s.problems,'missing':missing,'badTotals':bad})
 actual.update({c['id']:c for c in s.cards})
expected={cid:(plan[cid]['proposed'] if cid in plan else c) for cid,c in base.items() if c['year'] in [2025,2026]}
diff=[]
for cid in sorted(expected.keys()&actual.keys()):
 a,b=expected[cid],actual[cid];fields=[k for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)]
 if fields:diff.append({'id':cid,'fields':fields,'expected':{k:a.get(k) for k in fields},'actual':{k:b.get(k) for k in fields}})
report={'status':'In-memory trial only; source/code/release/app acceptance still required','checks':checks,'added':sorted(actual.keys()-expected.keys()),'removed':sorted(expected.keys()-actual.keys()),'differences':diff}
(O/'ledger-generation-trial.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
(O/'ledger-trial-cards.json').write_text(json.dumps(list(actual.values()),indent=2,ensure_ascii=False)+'\n')
print('640-card trial:',len(actual),'cards;',len(diff),'differences;',report['added'],report['removed'],flush=True)
for c in checks:print(c,flush=True)
assert not report['added'] and not report['removed'] and not diff
assert all(not(c['problems'] or c['missing'] or c['badTotals']) for c in checks)
