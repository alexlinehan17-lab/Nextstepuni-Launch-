"""Read-only canonical trial for Alex's approved linked indicator pair."""
from pathlib import Path
import copy, difflib, hashlib, json, sys, types
D=Path(__file__).resolve().parent.parent
J=Path(__file__).resolve().parent
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
sys.path.insert(0,str(D))
import trial
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
assert read(D/'linked-indicator-alex-approval.json')['userAnswer']=='Approve the linked 6-mark card'
loader=(D/'load_trial.py').read_text()
old=" (HERE/'deferred-controls.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),code.splitlines(True),fromfile='a/scripts/markbank/authoring/pc_all.py',tofile='b/scripts/markbank/authoring/pc_all.py')))"
assert loader.count(old)==1
loader=loader.replace(old," (Path("+repr(str(J/'base-reader.py.txt'))+")).write_text(code)")
module=types.ModuleType('pc_deferred_link_base');module.__file__=str(D/'load_trial.py')
exec(compile(loader,module.__file__,'exec'),module.__dict__)
base=module.load()
original=(J/'base-reader.py.txt').read_text()
code=original
old='        self._cards()\n'
assert code.count(old)==1
code=code.replace(old,old+'        self._link_deferred_indicator_pair()\n')
needle='    def _merge_inline_romans(self):\n'
assert code.count(needle)==1
code=code.replace(needle,(J/'reader-method.py.txt').read_text()+needle)
(J/'pc_all-linked-trial.py').write_text(code)
mod=types.ModuleType('pc_linked_indicator_trial');mod.__file__=str(R/'scripts/markbank/authoring/pc_all.py')
exec(compile(code,mod.__file__,'exec'),mod.__dict__)
def no_write(*a,**k):raise RuntimeError('No production writes in the linked indicator trial')
mod.Sitting.write=no_write
ledger=base.ledger_for(2022,'hl',True)
assert not hasattr(ledger,'LINKED_INDICATOR_PAIR')
ledger.LINKED_INDICATOR_PAIR='Q10(b)(i)–(ii)'
# Reuse the reviewed figure metadata without rendering or touching PNG files.
figures=read(D/'review-figures-current.json')
def reviewed_figure(self,card,spec,which):
    f=spec[which];solution=which=='solution'
    key=f'physics-and-chemistry-{card["id"][3:]}-{"scheme" if solution else "paper"}'
    assert key in figures,key
    value=figures[key]
    assert value['sourcePage']==f['page'] and value['sourceRect']==[round(v) for v in f['rect']] and value['alt']==f['alt'],key
    path=R/'public'/value['src'].lstrip('/')
    assert hashlib.md5(path.read_bytes()).hexdigest()==value['md5']
    self.figures[key]=copy.deepcopy(value)
    if solution:card['figureKey']=key
    else:
        card['questionFigureKey']=key
        card['questionFigureIncludesPrompt']=bool(f.get('prompt'))
        if f.get('labels'):card['labelKey']=[{'letter':a,'meaning':b,'askedInThisQuestion':c} for a,b,c in f['labels']]
mod.Sitting._figure=reviewed_figure
s=mod.Sitting(2022,'hl',deferred=True)
leaves,missing,bad=s.check_census()
assert not s.problems and not missing and not bad,(s.problems,missing,bad)
prior=read(D/'review-cards-current.json');before={c['id']:c for c in prior};after={c['id']:c for c in s.cards}
removed={'pc-2022-hl-deferred-q10-b-i','pc-2022-hl-deferred-q10-b-ii'}
new='pc-2022-hl-deferred-q10-b-i-ii'
assert set(before)-set(after)==removed and set(after)-set(before)=={new}
assert all(before[cid]==after[cid] for cid in set(before)&set(after))
assert len(after)==143 and len(leaves)==95
assert sum(c['totalMarks'] for c in before.values())==sum(c['totalMarks'] for c in after.values())==964
write(J/'authored.json',s.cards)
write(J/'linked-card.json',after[new])
(J/'reader-linked-indicator.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),code.splitlines(True),fromfile='a/scripts/markbank/authoring/pc_all.py',tofile='b/scripts/markbank/authoring/pc_all.py')))
ledger_file=D/'pc_2022_hl_deferred.py';old_ledger=ledger_file.read_text();new_ledger=old_ledger+'\n# Alex approved the linked6-mark indicator exception on15December2026.\nLINKED_INDICATOR_PAIR = "Q10(b)(i)–(ii)"\n'
(J/'pc_2022_hl_deferred.py').write_text(new_ledger)
(J/'ledger-linked-indicator.patch').write_text(''.join(difflib.unified_diff(old_ledger.splitlines(True),new_ledger.splitlines(True),fromfile='a/scripts/markbank/authoring/pc_2022_hl_deferred.py',tofile='b/scripts/markbank/authoring/pc_2022_hl_deferred.py')))
write(J/'canonical-trial.json',{'status':'Canonical proposal passed; scorer/app/filing/release checks owed','cards':143,'coveredParts':len(leaves),'totalMarks':964,'unchangedCards':142,'removedDraftIds':sorted(removed),'newCard':new,'approvalSha256':sha(D/'linked-indicator-alex-approval.json'),'priorCardsSha256':sha(D/'review-cards-current.json'),'readerSha256':sha(J/'pc_all-linked-trial.py'),'ledgerSha256':sha(J/'pc_2022_hl_deferred.py'),'authoredSha256':sha(J/'authored.json'),'schemeProofExtra':s.md_extra[-1]})
print('143cards,95coveredparts,964marks;142othercards exact; approved linked pair canonical trial passed')
