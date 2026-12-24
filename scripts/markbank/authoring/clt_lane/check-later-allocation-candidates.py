"""Validate scratch allocation drafts; leave authored cards and source corpus alone."""
import json
import subprocess
import sys
import re
import shutil
from pathlib import Path
import pymupdf
free=shutil.disk_usage('/').free/(1024**3)
battery=subprocess.check_output(['pmset','-g','batt'],text=True)
percent=re.search(r'(\d+)%;',battery)
if free < 8 or ('AC Power' not in battery and percent and int(percent[1]) < 30):
    raise SystemExit(f'HELD: resource gate at acquisition; {free:.1f} GiB free; {battery.strip()}')
sys.path.insert(0,'scripts/markbank/authoring')
from clt_all import Sitting, card_id, unit_label
from clt_scheme import CltScheme
lane=Path(__file__).parent
out=lane/'remaining-reviewed-preview'
route=json.loads((out/'scoring-route-inventory.json').read_text())
expected={d['id'] for d in route['decisions'] if d['status']=='existing-contract-candidate'}
suffix=''
if len(sys.argv)>1:
    requested=set(sys.argv[1:])
    assert requested<=expected, sorted(requested-expected)
    expected=requested
    suffix='-additional'
reports=[]
selected=[]
for path in sorted(out.glob('*-published-candidate-ledger.json')):
    tag=path.name.removesuffix('-published-candidate-ledger.json')
    year,level=tag.split('-')
    s=Sitting(int(year),level)
    s.ledger=json.loads(path.read_text())
    s.S=CltScheme(int(year),level,relabel=s.ledger.get('relabel'),opens=s.ledger.get('opens'))
    needed={cid for cid in expected if cid.startswith(f'clas-{tag}-')}
    if not needed: continue
    all_asks=list(s.P.asks())
    drafts=[]
    for ask in all_asks:
        if card_id(int(year),level,ask.key) in needed:
            drafts.append(s._draft(ask,[a for a in all_asks if a.key[0]==ask.key[0]]))
    s._trace(drafts)
    cards=[s._finish(d) for d in drafts]
    assert not s.flags, (tag,s.flags)
    assert all(c is not None for c in cards)
    assert {c['id'] for c in cards}==needed
    for c in cards:
        assert c['tariffModel']=={'kind':'fixed'} and len(c['rows'])==1
        assert c['rows'][0].get('publishedAllocations')
    selected.extend(cards)
    reports.append({'sitting':tag,'allocationCards':len(cards),'sourceFlags':[]})
    print(tag,len(cards),'source-traced allocation candidates',flush=True)
assert len(selected)==len(expected)
candidate_path=out/f'published-allocation-candidates{suffix}.json'
candidate_path.write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n')
module=Path('utils/markBankPublishedAllocations.mjs').resolve().as_uri()
script=f"""import {{readFileSync}} from 'node:fs';
import {{isPublishedAllocationRow}} from {json.dumps(module)};
const cards=JSON.parse(readFileSync({json.dumps(str(candidate_path))},'utf8'));
if(cards.some(c=>!isPublishedAllocationRow(c.rows[0]))) throw Error('Rejected candidate row');
console.log('PASS: shared predicate accepts all {len(selected)} source-traced candidates');"""
subprocess.run(['node','--input-type=module','-e',script],check=True)
(out/f'published-allocation-candidate-proof{suffix}.json').write_text(json.dumps({'prepared':len(selected),
    'reports':reports,'sourceFlags':0,'predicateAccepted':len(selected),'authoredWritten':False,
    'sourceClarificationsStillRequired':['clas-2016-ol-t6ia','clas-2015-hl-t10ivc'],
    'visualAccepted':False,'releaseReady':False},indent=2)+'\n')
for level in ['hl','ol']:
    doc=pymupdf.open(f'examiner-reports/classical-studies/schemes/2014-{level}.pdf')
    target=lane/f'codex-review/2014-{level}-glyph-intro-p3.png'
    if not target.exists(): doc[2].get_pixmap(dpi=110).save(target)
print('Allocation source check finished; authored data unchanged.',flush=True)
