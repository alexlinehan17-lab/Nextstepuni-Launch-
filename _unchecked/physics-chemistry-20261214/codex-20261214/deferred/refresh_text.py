"""Regenerate draft card text while reusing unchanged, already-rendered figures."""
import json,hashlib
from pathlib import Path
import load_trial
OUT=Path(__file__).parent;ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
prior=json.loads((OUT/'review-figures-current.json').read_text());mod=load_trial.load()
def cached(self,card,spec,which):
 f=spec[which];solution=which=='solution'
 key=f'physics-and-chemistry-{card["id"][3:]}-{"scheme" if solution else "paper"}'
 a=prior[key]
 assert a['sourcePage']==f['page'] and a['sourceRect']==[round(v) for v in f['rect']],key
 path=ROOT/'public'/a['src'].lstrip('/')
 assert hashlib.md5(path.read_bytes()).hexdigest()==a['md5'],key
 self.figures[key]=a
 if solution:card['figureKey']=key
 else:
  card['questionFigureKey']=key;card['questionFigureIncludesPrompt']=bool(f.get('prompt'))
  if f.get('labels'):card['labelKey']=[{'letter':a,'meaning':b,'askedInThisQuestion':c} for a,b,c in f['labels']]
mod.Sitting._figure=cached
s=mod.Sitting(2022,'hl',deferred=True);leaves,missing,bad=s.check_census()
assert not s.problems and not missing and not bad,(s.problems,missing,bad)
assert set(s.figures)==set(prior)
(OUT/'review-cards-current.json').write_text(json.dumps(s.cards,ensure_ascii=False,indent=2))
print('Refreshed',len(s.cards),'cards;',len(s.figures),'cached figure bytes/rectangles unchanged; coverage',len(leaves))
