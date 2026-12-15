"""Prepare a four-card subject-ledger reference attachment in memory; no release writes."""
import copy
import difflib
import hashlib
import json
import shutil
import subprocess
import sys
import types
from pathlib import Path

HERE = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
COMMIT = '6c0533a2b0adafd539b83c910383e1697a6e0edc'
assert shutil.disk_usage(R).free >= 8 * 1024**3
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
assert not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).strip()
blob = subprocess.check_output(['git','show',COMMIT+':test/fixtures/markBankBookletReference.json'],cwd=R)
assert hashlib.sha256(blob).hexdigest() == 'f1094f20c449878a7b01fa8fd9787e416145f7a823626ee904e66ba97e744136'
fixture = json.loads(blob)
ids = {c['id'] for c in fixture['cards']}
assert len(ids) == 4
base = {c['id']:c for c in json.loads((R/'scripts/markbank/authored/physics-and-chemistry.json').read_text())
        if c['year'] == 2026 and c['level'] == 'ordinary'}
source = R/'scripts/markbank/authoring/pc_all.py'
original = source.read_text()
anchor = "            card['_ctx'] = (q, a, ask, ' '.join(stems), answer_words, bool(spec.get('topic')))\n"
assert original.count(anchor) == 1
addition = '''            if spec.get('referenceMaterials'):
                # The four source-reviewed 2026 Ordinary Q8 asks need the exact
                # original Formulae and Tables pages. The shared deck builder
                # validates the document identity, edition and permitted pages.
                if self.deferred or self.year != 2026 or self.level != 'ol' or u.label not in {
                        'Q8(a)(i)', 'Q8(a)(ii)', 'Q8(a)(vi)', 'Q8(b)(i)'}:
                    raise ValueError(f'{u.label}: reference materials require a reviewed source binding')
                card['additionalSourceMaterials'] = spec['referenceMaterials']
'''
code = original.replace(anchor, addition+anchor)
sys.path.insert(0,str(R/'scripts/markbank/authoring'))
mod = types.ModuleType('pc_booklet_trial')
mod.__file__ = str(source)
exec(compile(code,str(source),'exec'),mod.__dict__)
ledger = mod.ledger_for(2026,'ol')
overrides = {}
for cid in ids:
    label = base[cid]['questionRef'].split(' ',2)[2]
    delta = {'referenceMaterials':[copy.deepcopy(fixture['source'])]}
    ledger.LEDGER.setdefault(label,{}).update(delta)
    overrides[label] = delta
def no_write(*args,**kwargs):
    raise AssertionError('The booklet trial never writes a release.')
mod.Sitting.write = no_write
def cached(self,card,spec,which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey','questionFigureIncludesPrompt','labelKey']
    for field in fields:
        if field in base[card['id']]:
            card[field] = copy.deepcopy(base[card['id']][field])
mod.Sitting._figure = cached
s = mod.Sitting(2026,'ol')
leaves,missing,bad = s.check_census()
actual = {c['id']:c for c in s.cards}
expected = copy.deepcopy(base)
for cid in ids:
    expected[cid]['additionalSourceMaterials'] = [copy.deepcopy(fixture['source'])]
differences = {cid:{'expected':c,'actual':actual.get(cid)} for cid,c in expected.items() if actual.get(cid)!=c}
report = {'status':'Diagnostic only','sharedSupportCommit':COMMIT,'cards':len(actual),'coveredParts':len(leaves),
          'added':sorted(actual.keys()-expected.keys()),'missingCards':sorted(expected.keys()-actual.keys()),
          'differences':differences,'censusMissing':missing,'badTotals':bad,'problems':s.problems,
          'attachmentCards':sorted(ids),'ledgerOverrides':overrides,
          'readerBeforeSha256':hashlib.sha256(original.encode()).hexdigest(),
          'readerAfterSha256':hashlib.sha256(code.encode()).hexdigest()}
p = HERE/'booklet-authoring-trial.json'
p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
assert actual == expected and not missing and not bad and not s.problems
assert not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).strip()
(HERE/'reader-booklet-attachment.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),code.splitlines(True),
    fromfile='a/scripts/markbank/authoring/pc_all.py',tofile='b/scripts/markbank/authoring/pc_all.py')))
report['status'] = 'Canonical in-memory trial accepted; four reference attachments only; all other fields exact; source/app release unchanged'
report['limits'] = 'Rebase this tiny insertion onto the post-PR7/deferred reader; shared support must be integrated; source-cut compatibility and four whole-card app reviews remain release gates.'
p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['status','cards','coveredParts','attachmentCards']}),flush=True)
