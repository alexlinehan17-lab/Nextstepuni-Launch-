"""Apply reviewed deferred topics in OUT only after an exact in-memory trial."""
import copy
import hashlib
import importlib
import inspect
import json
import shutil
from pathlib import Path
import load_trial

HERE = Path(__file__).parent
ROOT = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
receipt_path = HERE / 'topic-repair-complete.json'
assert not receipt_path.exists(), 'Already completed; collect its receipt instead of rerunning.'
source = HERE / 'pc_2022_hl_deferred.py'
before = source.read_text()
cards_path = HERE / 'review-cards-current.json'
original = json.loads(cards_path.read_text())
repairs = json.loads((HERE / 'topic-repair-proposals.json').read_text())
choices = json.loads((HERE / 'explicit-filing-decisions.json').read_text())
mod = load_trial.load()
ledger = importlib.import_module('pc_2022_hl_deferred')
assert Path(ledger.__file__).resolve() == source.resolve()

direct = {'Q1(d)': '1-3', 'Q1(l)': '6-2', 'Q2(iii)': '0-2', 'Q2(v)': '0-0',
          'Q5(c)': '6-11', 'Q7(f)': '8-1', 'Q7(g)': '8-1', 'Q7(p)': '8-4',
          'Q9(a)(ii)': '8-3', 'Q9(a)(iii)': '8-3',
          'Q11(d)(i)': '8-4', 'Q11(d)(ii)': '8-4'}
splits = [('Q5(a)', 1, '6-11'), ('Q5(a)', 2, '6-11'), ('Q5(b)', 2, '6-15'),
          ('Q6(a)(iii)', 1, '5-9'), ('Q6(b)', 2, '6-5'),
          ('Q12(a)', 2, '8-1'), ('Q12(a)', 3, '8-1')]
tail = '\n# 15 December 2026: all144 deferred asks read for curriculum/Atlas filing.\n'
for key, node in direct.items():
    tail += f"LEDGER.setdefault({key!r}, {{}})['topic'] = {'physics-and-chemistry-' + node!r}\n"
for key, index, node in splits:
    tail += f"LEDGER[{key!r}]['split'][{index}]['topic'] = {'physics-and-chemistry-' + node!r}\n"
exec(compile(tail, 'reviewed-deferred-topic-delta', 'exec'), ledger.__dict__)

figures = json.loads((HERE / 'review-figures-current.json').read_text())
def cached(self, card, spec, which):
    f = spec[which]
    solution = which == 'solution'
    key = f'physics-and-chemistry-{card["id"][3:]}-{"scheme" if solution else "paper"}'
    a = figures[key]
    assert a['sourcePage'] == f['page'] and a['sourceRect'] == [round(v) for v in f['rect']], key
    path = ROOT / 'public' / a['src'].lstrip('/')
    assert hashlib.md5(path.read_bytes()).hexdigest() == a['md5'], key
    self.figures[key] = a
    if solution:
        card['figureKey'] = key
    else:
        card['questionFigureKey'] = key
        card['questionFigureIncludesPrompt'] = bool(f.get('prompt'))
        if f.get('labels'):
            card['labelKey'] = [{'letter': a, 'meaning': b, 'askedInThisQuestion': c} for a,b,c in f['labels']]
mod.Sitting._figure = cached
s = mod.Sitting(2022, 'hl', deferred=True)
leaves, missing, bad = s.check_census()
assert not s.problems and not missing and not bad, (s.problems, missing, bad)
assert len(s.cards) == 144 and sum(c['totalMarks'] for c in s.cards) == 964
expected = copy.deepcopy(original)
for c in expected:
    if c['id'] in repairs:
        change = repairs[c['id']]
        assert c['topicId'] == change['from']
        c['topicId'] = change['to']
assert s.cards == expected, [c['id'] for c,e in zip(s.cards,expected) if c != e]
assert s.figures == figures

# Exercise the existing filing function against the draft without touching release files.
fn = inspect.getsource(mod.write_filing)
old = "cards = json.load(open(AUTHORED, encoding='utf-8'))"
assert fn.count(old) == 1
fn = fn.replace(old, 'cards = draft_cards')
assert fn.count('    asks = {}') == 1
fn = fn.replace('    asks = {}', "    shipped |= {c['id'] for c in cards}\n    asks = {}")
old = "path = os.path.join(ROOT, 'scripts', 'atlas-model', 'filings', f'{SUBJECT}.json')"
assert fn.count(old) == 1
fn = fn.replace(old, 'path = preview_path')
auto_path = HERE / 'filing-automatic-preview.json'
review_path = HERE / 'filing-reviewed-preview.json'
scope = {**mod.__dict__, 'draft_cards': s.cards, 'preview_path': str(auto_path)}
exec(compile(fn, 'deferred-filing-preview', 'exec'), scope)
scope['write_filing']()
scope['FILING_READ'] = {**mod.FILING_READ, **{k: tuple(v) for k,v in choices.items()}}
scope['preview_path'] = str(review_path)
scope['write_filing']()
auto = json.loads(auto_path.read_text())['asks']
reviewed = json.loads(review_path.read_text())['asks']
assert set(reviewed) == set(choices)
assert all(reviewed[k][0] == ['physics-and-chemistry-common-' + v[0]] for k,v in choices.items())
delta = {k: {'automatic': auto[k], 'reviewed': reviewed[k], 'observation': choices[k][1]}
         for k in reviewed if auto[k][0] != reviewed[k][0]}

# Publish only after all guards pass. These are draft files inside this OUT directory.
(HERE / 'review-cards-before-topic-repairs.json').write_text(cards_path.read_text())
(HERE / 'ledger-before-topic-repairs.py.txt').write_text(before)
source.write_text(before + tail)
cards_path.write_text(json.dumps(s.cards, ensure_ascii=False, indent=2))
(HERE / 'filing-comparison.json').write_text(json.dumps(delta, ensure_ascii=False, indent=2) + '\n')
text_path = HERE / 'text-only-cards.json'
text_cards = json.loads(text_path.read_text())
for c in text_cards:
    if c['id'] in repairs:
        assert c['topicId'] == repairs[c['id']]['from']
        c['topicId'] = repairs[c['id']]['to']
text_path.write_text(json.dumps(text_cards, ensure_ascii=False, indent=2))
receipt = {'status': 'Deferred draft topic repairs verified and applied in OUT only',
           'cards': 144, 'marks': 964, 'coveredParts': len(leaves),
           'topicChanges': len(repairs), 'allOtherCardFields': 'exact',
           'figures': len(figures), 'allFigureBytesAndMetadata': 'exact',
           'filingChoices': len(choices), 'differentFromAutomaticHeading': len(delta),
           'sourceSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
           'cardsSha256': hashlib.sha256(cards_path.read_bytes()).hexdigest(),
           'pending': 'App generation, full acceptance and Alex indicator decision remain owed.'}
receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
