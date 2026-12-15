"""Light draft inspection during storage hold; no image/render/release files written."""
import load_trial,json
pc_all=load_trial.load()
from pathlib import Path
# Do not render or claim visual acceptance. This only inspects source text/tariffs.
pc_all.Sitting._figure=lambda *args:None
s=pc_all.Sitting(2022,'hl',deferred=True)
leaves,missing,bad=s.check_census()
print('CARDS',len(s.cards),'MARKS',sum(c['totalMarks'] for c in s.cards),'COVERAGE',len(leaves)-len(missing),'/',len(leaves))
print('UNCOVERED',missing,'TOTAL',bad)
for name in ['problems','uncovered','totals','unsplit']:
 print(name,getattr(s,name,None))
Path(__file__).with_name('text-only-cards.json').write_text(json.dumps(s.cards,ensure_ascii=False,indent=2))
