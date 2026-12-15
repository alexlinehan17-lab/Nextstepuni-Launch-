"""Bound the release to the four reviewed sittings and preserve existing content."""
import hashlib,json,subprocess
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
O=Path(__file__).parent
S='physics-and-chemistry'
def read(p):return json.loads((R/p).read_text())
def base(p):return json.loads(subprocess.check_output(['git','show','HEAD:'+p],cwd=R))
def equal_old(p,field=None):
    a,b=base(p),read(p)
    if field:a,b=a[field],b[field]
    assert all(k in b and v==b[k] for k,v in a.items()),(p,'existing value changed')
    return set(b)-set(a)
p=f'scripts/markbank/authored/{S}.json'
old={c['id']:c for c in base(p)};now={c['id']:c for c in read(p)}
added=set(now)-set(old)
assert len(old)==3647 and len(added)==562 and len(now)==4209
assert all(now[k]==v for k,v in old.items())
assert all(now[k]['year'] in (2012,2013) for k in added)
assert equal_old(f'scripts/atlas-model/filings/{S}.json','asks')==added
figs=equal_old(f'components/MarkBank/figures-{S}.json')
assert all('-2012-' in k or '-2013-' in k for k in figs)
catalog=read(f'components/MarkBank/figures-{S}.json')
for k in figs:
    f=catalog[k];p=R/'public'/f['src'].lstrip('/')
    assert p.exists() and hashlib.md5(p.read_bytes()).hexdigest()==f['md5'],(k,'figure bytes')
choices=equal_old('scripts/markbank/pictures/page-choices.json')
assert len(choices)==27 and choices<=added
assert "pc-2013-hl-q8-b-5" not in choices
def resolved(d):
    return {cid:[[v[0],[d['cuts'][i] for i in v[1]],
                  {p:d['previews'][i] for p,i in v[2].items()} if len(v)>2 else {}]
                 for v in rows] for cid,rows in d['cards'].items()}
p=f'components/MarkBank/cards/pictures/{S}.json';a,b=resolved(base(p)),resolved(read(p))
assert all(k in b and b[k]==v for k,v in a.items()),'Old printed cut changed'
assert set(b)-set(a)<=added
for p in ['scripts/markbank/coverage-baseline.json','components/MarkBank/cards/sizes.json']:
    a,b=base(p),read(p);assert {k:v for k,v in a.items() if k!=S}=={k:v for k,v in b.items() if k!=S},p
p='test/fixtures/atlasModelKnownMisses.json';a,b=base(p),read(p)
for section in ['cards','questions']:
    assert {k:v for k,v in a[section].items() if k!=S}=={k:v for k,v in b[section].items() if k!=S},section
assert not b['cards'].get(S) and len(b['questions'][S])==48
r=read('scripts/markbank/pictures/verify-receipt.json')
for k in ['furniture','lead_ins','neighbours','unreadable']:
    assert not any(cid.startswith('pc-') for cid in r[k]),(k,'subject fault')
report=json.loads((O/'pr6-picture-report.json').read_text())[S]
for k in ['left','doubt','nothing_left']:
    assert not set(report[k])&added,(k,'new card unresolved')
receipt={'base':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
         'cards':4209,'added':562,'preservedCards':3647,'preservedFilings':3647,
         'addedFigures':len(figs),'newHandCuts':len(choices),'preservedPrintedCuts':len(resolved(base(f'components/MarkBank/cards/pictures/{S}.json'))),
         'atlasCardsWithoutQuestion':0,'atlasQuestionsWithoutCard':48,
         'newPictureFaults':0,'otherSubjectBaselinesAndMisses':'unchanged'}
(O/'pr6-release-audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
