import sys,re,json
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
OUT=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214')
sys.path.insert(0,str(ROOT/'scripts/markbank/authoring'))
from pc_all import Sitting
y,l,first,last=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); s=Sitting(y,l)
(OUT/f'{y}-{l}-review-cards.json').write_text(json.dumps(s.cards,ensure_ascii=False,indent=2))
for c in s.cards:
 q=int(re.search(r'-q(\d+)',c['id'])[1])
 if not first<=q<=last:continue
 print('\n'+c['id']+' | '+str(c['totalMarks'])+' marks | '+c['questionText'])
 if c.get('stem'):print('STEM: '+c['stem'])
 for r in c['rows']:
  print('ROW',r.get('route',''),r.get('marks') if r.get('marks') is not None else r.get('group'),r['verbatim'] if r.get('marks') is not None else '')
  if r.get('contextNote'):print('NOTE',r['contextNote'])
 if c.get('notes'):print('NOTES',c['notes'])
 if c.get('questionFigureKey'):print('QUESTION FIG',c['questionFigureKey'])
 if c.get('figureKey'):print('ANSWER FIG',c['figureKey'])
print('PROBLEMS',s.problems)
