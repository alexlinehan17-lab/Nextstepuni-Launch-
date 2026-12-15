"""Read-only production view: run the current filing function over reviewed drafts."""
import inspect,json,sys
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
sys.path.insert(0,str(R/'scripts/markbank/authoring'));import pc_all
cards=json.loads((O/'pr7-cuts/authored.json').read_text())[0]['cards']
assert len(cards)==604
src=inspect.getsource(pc_all.write_filing)
old="cards = json.load(open(AUTHORED, encoding='utf-8'))"
assert src.count(old)==1;src=src.replace(old,'cards = draft_cards')
old='    asks = {}';assert src.count(old)==1
src=src.replace(old,"    shipped |= {c['id'] for c in cards}\n"+old)
old="path = os.path.join(ROOT, 'scripts', 'atlas-model', 'filings', f'{SUBJECT}.json')"
assert src.count(old)==1;src=src.replace(old,'path = preview_path')
scope={**pc_all.__dict__,'draft_cards':cards,'preview_path':str(O/'pr7-filing-preview.json')}
exec(compile(src,'pr7-in-memory-filing','exec'),scope)
scope['write_filing']()
filing=json.loads((O/'pr7-filing-preview.json').read_text())['asks']
rows=[{'id':c['id'],'question':c['questionText'],'stem':c.get('stem'),
       'heading':(filing[c['id']][0][0] or 'MISSING').split('-common-')[-1],'method':filing[c['id']][1]} for c in cards]
(O/'pr7-filing-review-input.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print('604 draft assignments written in OUT only')
