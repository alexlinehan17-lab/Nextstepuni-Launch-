"""Check only the newly corrected reference classification and its source."""
import json
import subprocess
import sys
import re
import shutil
from pathlib import Path
sys.path.insert(0,'scripts/markbank/authoring')
from clt_all import Sitting
lane=Path(__file__).parent
out=lane/'remaining-reviewed-preview'
free=shutil.disk_usage('/').free/(1024**3)
battery=subprocess.check_output(['pmset','-g','batt'],text=True)
percent=re.search(r'(\d+)%;',battery)
if free<8 or ('AC Power' not in battery and percent and int(percent[1])<30):
    raise SystemExit(f'HELD: resource gate; {free:.1f} GiB free; {battery.strip()}')
subprocess.run(['npx','vitest','run','test/classicalTenTopicReader.test.ts','-t',
                'reads distinct named source totals','--maxWorkers=1'],check=True)
s=Sitting(2013,'hl');s.ledger=json.loads((out/'2013-hl-ledger.json').read_text())
asks=list(s.P.asks());ask=next(a for a in asks if a.key==('Topic 1(iv)',None,'a',None))
d=s._draft(ask,[a for a in asks if a.key[0]==ask.key[0]])
s._trace([d]);c=s._finish(d)
assert c and not s.flags
assert c['answerPresentation']=='reference' and c['totalMarks']==40
assert all(r['marks'] is None for r in c['rows'])
assert '\n'.join(r['verbatim'] for r in c['rows']).count('Two points (10+10)')==2
path=out/'2013-hl-cards.json';cards=json.loads(path.read_text());old=next(v for v in cards if v['id']==c['id'])
for key in ['id','subjectId','year','level','section','topicId','conceptId','questionRef','questionText','totalMarks','coversAsks','stem','sourceMaterial']:
    assert old.get(key)==c.get(key),key
cards=[c if v['id']==c['id'] else v for v in cards];path.write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
path=out/'published-scoring-cases.json';cases=json.loads(path.read_text());u=s.S.units[ask.key]
assert c['id'] not in {v['id'] for v in cases}
cases.append({'id':c['id'],'totalMarks':40,'sourceGuide':u.guide_text,'allocationsRead':u.alloc,
              'questionText':c['questionText'],'sourcePages':u.pages,
              'guidance':'\n\n'.join(r['verbatim'] for r in c['rows']),'releaseReady':False})
path.write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
(out/'2013-named-guidance-proof.json').write_text(json.dumps({'id':c['id'],'paperTotal':40,
    'namedResponseTotals':[20,20],'innerAllocations':[[10,10],[10,10]],
    'sourceFlags':0,'authoredWritten':False,'releaseReady':False},indent=2)+'\n')
print('PASS: complete Nicias/Alcibiades guidance and both10+10 allocations restored; no authored change.',flush=True)
