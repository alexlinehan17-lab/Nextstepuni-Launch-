import json, hashlib, fitz
from datetime import datetime, timezone
from pathlib import Path
root=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/accounting-priced-20261203')
repo=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Audit-Fixes-20261130')
inventory=json.loads((root/'own-boundary-page-inventory-20261203.json').read_text())
rows=json.loads((repo/'components/MarkBank/cards/accounting/rows.json').read_text())['cards']
cards={c['id']:c for c in json.loads((repo/'components/MarkBank/cards/accounting/authored.json').read_text())['cards']}
specs={
 '2023-hl-deferred-q9a':('2023-higher-deferred.json',[],[1]*6+[2]+[1]*8+[2]+[1]*37+[3], 'Complete Duffy opening finance, all six months forecasts, collection/payment patterns, discounts, operating/capital costs, loan repayment and month-end interest conditions retained with exact own(a) question. Complete own58-mark budget including all unpriced intermediate cells and all54 printed awards retained. Source heading July–December2023 disagrees with paper January–June2024; existing explicit allocation note preserved, no source rewrite.'),
 '2024-hl-q5b':('2024-higher.json',[34],[2,7,4,5,9,7,5,1], 'Complete Kelly current and comparative financial data, share price and stock-turnover10 given clause retained; own200000 loan at9%, equipment-upgrade purpose and support instruction remain exact. Both complete own40-mark pages retained including all eight blocks and conclusion. Existing Goodwin/Kelly source inconsistency note preserved.'),
 '2024-hl-q8bii':('2024-higher.json',[34],[3,2,3,2,3], 'Complete Touhy purchases, credit/cash sales, opening stock and exact FIFO method clause retained with own trading-account instruction. Full own13-mark statement plus associated unpriced purchases/sales workings retained. Separately priced closing-stock calculation and method-explanation rows are excluded; their values where present in own statement remain. No invented prices.'),
 '2024-ol-q6b':('2024-ordinary.json',[19],[2,6,2,6,2,8,2,8,2,6,6,6,6,3], 'Complete Davy comparative balance sheets and profit/loss context, exact own instruction and all six required headings retained. Whole own65-mark cash-flow statement includes five priced headings, unpriced Financing heading and unpriced intermediate outflow, and the shared debenture/net-financing six-mark row. Separate(a)30 and(c)5 source allocations excluded. Existing Rush/Davy source-name note preserved.'),
 '2026-hl-q5b':('2026-higher.json',[35],[7,5,6,8,6,5,3], 'Complete Power current/comparative financial data, share price and given two-month/30-percent credit terms retained; own debenture-holder assessment remains exact. Both complete own40-mark pages retained including alternative liquidity interpretations, all sector discussion and conclusion. Source text preserved without silent correction.'),
 '2026-hl-q8d':('2026-higher.json',[35],[1,1,1,1,3,3,3,2,3], 'Complete Jackson departmental costs, allocation bases, Job226 details and20-percent profit margin retained. Necessary service-cost transfer instruction to production1/2 on labour hours retained in full, without sibling labels or totals; predicate-free first candidate superseded after actual inspection. Exact own(d) selling-price question and entire own18-mark statement retained. Four one-mark materials/labour components remain distinct; unpriced subtotals are not separately awarded. Separate(c)/(e) prices excluded.')
}
for name,(fn,guide,alloc,finding) in specs.items():
 candidate=root/f'{name}-boundary-candidates-20261203.json'
 if name=='2026-hl-q8d':candidate=root/'2026-hl-q8d-boundary-candidates-complete-context-20261203.json'
 crops=json.loads(candidate.read_text());id=crops[0]['id'];actual=[x['marks'] for x in rows[id]['rows']]
 assert actual==alloc,(name,actual,alloc)
 assert sum(alloc)==cards[id]['totalMarks']
 for c in crops:
  assert hashlib.sha256(Path(c['crop']).read_bytes()).hexdigest()==c['imageSha256']
  assert hashlib.sha256((repo/c['source']).read_bytes()).hexdigest()==c['pdfSha256']
  page=fitz.open(repo/c['source'])[c['page']-1];rr=c['region']['r'];reconstructed=[rr[0]*page.rect.width,rr[1]*page.rect.height,rr[2]*page.rect.width,rr[3]*page.rect.height]
  assert max(abs(a-b) for a,b in zip(reconstructed,c['rect']))<0.00001
  c['actualView']=True
  if 'supersededCandidate' in c:c['supersededCandidate']['actualView']=True
 sourcepages=[]
 for key,v in inventory.items():
  if id in v['cards']:
   p=root/'source-pages'/f'{key}.png';assert p.exists()
   sourcepages.append({'key':key,'source':v,'imageSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'actuallyViewed':True})
 reviewed=json.loads((repo/'scripts/markbank/accounting/reviewed'/fn).read_text());assert reviewed['markingGuidePages']==guide
 d={'at':datetime.now(timezone.utc).isoformat(),'status':'OWN_ORIGINAL_BOUNDARIES_ACTUALLY_INSPECTED_NOT_RUNTIME_OR_VISUAL_ACCEPTANCE','id':id,'finding':finding,'crops':crops,'publishedAllocation':alloc,'markingGuidePagesRetained':guide,'generalGuidance':'Existing guide pages are appended canonically unchanged and have been actually inspected when present. No guidance from another year imported.','next':'Canonical boundary adapter and approved four-mode review remain required.','sourcePages':sourcepages}
 p=root/f'{name}-own-source-boundaries-20261203.json';assert not p.exists();p.write_text(json.dumps(d,indent=2)+'\n');print(name,hashlib.sha256(p.read_bytes()).hexdigest())
