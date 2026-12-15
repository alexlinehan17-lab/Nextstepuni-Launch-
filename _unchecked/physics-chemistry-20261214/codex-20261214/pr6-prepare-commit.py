"""Stage only the reviewed PR6 release, after every local acceptance gate."""
import hashlib,json,subprocess,sys
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
S='physics-and-chemistry'
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def read(p):return json.loads(Path(p).read_text())
def base(p):return json.loads(git('show','HEAD:'+p))
assert git('branch','--show-current')=='claude/pc-2012-2013-20261215'
assert not git('diff','--cached','--name-only'),'Real index must start empty'
for name in ['pr6-generation-complete.json','pr6-final-filing-complete.json','pr6-photo-corrections-complete.json','pr6-context-refinements-complete.json']:
    assert (O/name).exists(),name
checks=read(O/'pr6-final-code-checks.json')
assert all(checks[k]==0 for k in ['typecheck','typecheck-test','lint','new-test-lint']),checks
review=read(O/'pr6-final-local-test-review.json')
assert review['unexpectedFailures']==0 and len(review['reviewedSparseFailures'])==37
assert hashlib.sha256((O/'pr6-final-tests.json').read_bytes()).hexdigest()==review['reportSha256']
for seed in ['0','1']:assert 'TOTAL DIFF 0' in (O/f'pr6-context-shipped-repro-{seed}.log').read_text()
photos=read(O/'pr6-photo-review/final-acceptance.json')
assert photos['acceptedCaptures']==96 and photos['unresolvedVisualFindings']==0
for p,h in read(O/'pr6-final-photo-source.json').items():
    assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,('Photo input changed',p)
subprocess.run([sys.executable,str(O/'audit-pr6.py')],cwd=R,check=True)
a={c['id']:c for c in read(R/f'scripts/markbank/authored/{S}.json')}
draft=read(O/'pr6-cuts/authored.json')[0]['cards']
for c in draft:
    assert a[c['id']]=={k:v for k,v in c.items() if k not in {'questionFigure','figure','paperFileid','kind'}},c['id']
allowed={f'components/MarkBank/cards/{S}/higher.ts',f'components/MarkBank/cards/{S}/ordinary.ts',
 f'components/MarkBank/cards/pictures/{S}.json','components/MarkBank/cards/sizes.json',
 f'components/MarkBank/figures-{S}.json','components/landing/subjectShowcase.json',
 f'data/atlasModel/{S}.json',f'scripts/atlas-model/filings/{S}.json',f'scripts/markbank/authored/{S}.json',
 'scripts/markbank/authoring/pc_all.py','scripts/markbank/authoring/pc_scheme.py',
 'scripts/markbank/coverage-baseline.json','scripts/markbank/pictures/page-choices.json',
 'scripts/markbank/pictures/verify-receipt.json','test/fixtures/atlasModelKnownMisses.json',
 'test/fixtures/studyclixModelTopicDifferences.json'}
tracked=set(git('diff','--name-only').splitlines());assert tracked<=allowed,tracked-allowed
files=set(tracked)|{'test/physicsChemistry2012Brownian.test.ts','test/physicsChemistry2013Titration.test.ts'}
for year in [2013,2012]:
    for level in ['hl','ol']:
        files.add(f'scripts/markbank/authoring/pc_{year}_{level}.py')
        files.add(f'examiner-reports/{S}/schemes/{year}-{level}.md')
p=f'components/MarkBank/figures-{S}.json';old,new=base(p),read(R/p)
for key in set(new)-set(old):
    assert '-2012-' in key or '-2013-' in key,key
    files.add('public/'+new[key]['src'].lstrip('/'))
p=f'components/MarkBank/cards/pictures/{S}.json';old,new=base(p),read(R/p)
oldpre={row[0] for row in old['previews']}
for row in new['previews']:
    if row[0] not in oldpre:
        assert '/2012-' in row[0] or '/2013-' in row[0],row[0]
        files.add('public/'+row[0].lstrip('/'))
assert all((R/f).is_file() for f in files)
(O/'pr6-release-files.json').write_text(json.dumps(sorted(files),indent=2)+'\n')
subprocess.run(['git','diff','--check'],cwd=R,check=True)
subprocess.run(['git','add','--',*sorted(files)],cwd=R,check=True)
assert set(git('diff','--cached','--name-only').splitlines())==files
print('Staged',len(files),'reviewed release files; future 2010/2011/deferred work remains outside this commit.')
