"""Canonical source-only photon-context trial; never write release data."""
from pathlib import Path
import copy,hashlib,json,sys,types
L=Path(__file__).parent
O=L.parent
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
sys.path[:0]=[str(O/'deferred'),str(R/'scripts/markbank/authoring')]
import trial
receipt=read(L/'combined-live-repairs-trial.json')
reader=L/'pc_all-combined-live-trial.py'
assert sha(reader)==receipt['generatedReaderSha256']
expected=read(L/'combined-live-repairs-cards.json')
before={k:v for k,v in expected.items() if v['year']==2025 and v['level']=='higher'}
mod=types.ModuleType('pc_post_preview_photons');mod.__file__=str(R/'scripts/markbank/authoring/pc_all.py')
exec(compile(reader.read_text(),mod.__file__,'exec'),mod.__dict__)
def no_write(*a,**k):raise RuntimeError('No production writes in the photon-context trial')
mod.Sitting.write=no_write
ledger=mod.ledger_for(2025,'hl',False)
for label,delta in read(L/'combined-live-repairs-ledger-overrides.json')['2025-hl'].items():ledger.LEDGER.setdefault(label,{}).update(copy.deepcopy(delta))
label='Q6(b)(v)';cid='pc-2025-hl-q6-b-v'
stem='Under certain conditions photons cause electrons to be released from the surface of a metal.'
delta={'qfigure':None,'stem':[stem],'picture':True,'picturePage':7,'glue':False}
ledger.LEDGER[label].update(copy.deepcopy(delta))
def cached(self,card,spec,which):
 fields=['figureKey'] if which=='solution' else ['questionFigureKey','questionFigureIncludesPrompt','labelKey']
 for field in fields:
  if field in before[card['id']]:card[field]=copy.deepcopy(before[card['id']][field])
mod.Sitting._figure=cached
s=mod.Sitting(2025,'hl');leaves,missing,bad=s.check_census();assert not s.problems and not missing and not bad,(s.problems,missing,bad)
actual={c['id']:c for c in s.cards};assert set(actual)==set(before)
want=copy.deepcopy(before[cid]);want['stem']=stem
for key in ['questionFigureKey','questionFigureIncludesPrompt']:assert key in want;want.pop(key)
assert actual[cid]==want,(actual[cid],want)
assert all(actual[k]==before[k] for k in before if k!=cid)
assert actual[cid]['rows']==before[cid]['rows'] and actual[cid]['totalMarks']==3
write(L/'post-preview-photons-card.json',actual[cid])
write(L/'post-preview-photons-ledger-override.json',{'2025-hl':{label:delta}})
write(L/'post-preview-photons-trial.json',{'status':'One canonical source-context delta passed; original-crop/app checks still owed','card':cid,'sittingCards':len(actual),'unchangedCards':len(actual)-1,'coveredParts':len(leaves),'before':before[cid],'after':actual[cid],'readerSha256':sha(reader),'baseCardsSha256':sha(L/'combined-live-repairs-cards.json'),'sourceProposalSha256':sha(O/'live-cut-review/post-preview-spectrum-photons-coils-proposed.json'),'scoringUnchanged':True})
print(len(actual),'canonical2025HLcards;',len(actual)-1,'exact unchanged; photoncontext restored and redundantwidefigure removed; scoring exact')
