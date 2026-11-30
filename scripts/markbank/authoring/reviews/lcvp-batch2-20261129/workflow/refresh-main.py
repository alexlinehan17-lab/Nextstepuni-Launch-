"""Regenerate the four-sitting branch after the coordinator's late release.

Run through heavy.sh, after committing all four sittings and starting the merge.
No merge to main, commit, push or deploy is performed here.
"""
from pathlib import Path
import datetime, importlib.util, json, os, re, subprocess, sys

root = Path.cwd()
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
pin = sys.argv[1]
assert re.fullmatch(r'[0-9a-f]{40}', pin)
git = lambda *a: subprocess.check_output(['git', *a], text=True).strip()
assert git('branch', '--show-current') == 'codex/lcvp-batch2-20261129'
assert git('rev-parse', 'MERGE_HEAD') == pin
head = git('rev-parse', 'HEAD')
base = '08ebc24130e4022c966279c7fcb692a802ec4e1a'
review = root / 'scripts/markbank/authoring/reviews/lcvp-batch2-20261129/late-main-refresh'
review.mkdir(parents=True, exist_ok=True)
read = lambda p: json.loads(Path(p).read_text())
old = lambda p: json.loads(subprocess.check_output(['git', 'show', pin+':'+p]))
holder = int(Path('/private/tmp/claude-501/nsu-heavy.lock/pid').read_text())
pid, ancestors = os.getpid(), []
while pid > 1:
    ancestors.append(pid)
    pid = int(subprocess.check_output(['ps', '-o', 'ppid=', '-p', str(pid)]))
assert holder in ancestors, 'Run through tools/heavy.sh'
for path in ['components/MarkBank/cards/lcvp/common.ts', 'scripts/markbank/authored/lcvp.json', 'scripts/atlas-model/filings/lcvp.json']:
    assert subprocess.check_output(['git','show',pin+':'+path]) == subprocess.check_output(['git','show',base+':'+path]), ('Incoming LCVP changed; inspect before combining',path)
result = dict(main=pin, branchBeforeMerge=head, results=[])
def run(name, command, allowed=(0,), env=None):
    power = subprocess.check_output(['pmset','-g','batt'],text=True)
    charge = re.search(r'(\d+)%',power)
    assert 'AC Power' in power or (charge and int(charge[1]) > 25)
    with (review/(name+'.log.txt')).open('w') as log:
        code = subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,**(env or {})}).returncode
    result['results'].append(dict(check=name,exitCode=code))
    (review/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,code,flush=True)
    if code not in allowed:
        print((review/(name+'.log.txt')).read_text()[-8000:],flush=True)
        raise SystemExit(code or 1)
    return code

generated = ['components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json',
    'data/atlasModel/lcvp.json','data/atlasModel/headings.json','scripts/markbank/coverage-baseline.json',
    'test/fixtures/atlasModelKnownMisses.json','test/fixtures/studyclixModelTopicDifferences.json',
    'public/assets/landing/ask/topics.json']
conflicts = git('diff','--name-only','--diff-filter=U').splitlines()
assert set(conflicts) <= set(generated), ('Non-generated merge conflicts need inspection',conflicts)
subprocess.run(['git','checkout',pin,'--',*generated],check=True)
run('deck',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/lcvp.json'])
scratch = root/'tmp/lcvp-batch2'; scratch.mkdir(parents=True,exist_ok=True)
js = "const e=require('esbuild'),f=require('fs');e.buildSync({entryPoints:['components/MarkBank/cards/lcvp/common.ts'],bundle:true,platform:'node',format:'cjs',outfile:process.argv[1]});f.writeFileSync(process.argv[2],JSON.stringify(require(process.argv[1]).CARDS,null,2)+'\\n');"
run('runtime',['node','-e',js,str(scratch/'late-runtime.cjs'),str(review/'runtime.json')])
last = read(review.parent/'2013/latest-check.json')
expected = read(review.parent/'2013'/last['directory']/'runtime-after.json')
actual = read(review/'runtime.json')
assert actual == expected and len(actual) == 744, 'Runtime differs from the four checked sitting commits'
source = plans/'REVIEW/2026-11-29-lcvp-source-counts'
spec = importlib.util.spec_from_file_location('lcvp_source_asks',source/'ask-coverage-review/check_lcvp_source_asks.py')
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
coverage = audit.audit(actual,read(root/'scripts/markbank/authoring/exclusions/lcvp.json'),
    source/'ledger-source-census',source/'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')
(review/'source-ask-coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n')
assert coverage['coveredAsks'] == 686 and coverage['sourceAsks'] == 905 and coverage['openAsks'] == 219
assert not any(coverage[k] for k in ['orphans','duplicateIdentities','unreadSourceRecords','excluded'])
for year,count in [(2010,48),(2011,45),(2012,47),(2013,41)]:
    sitting = next(p for p in coverage['papers'] if p['sitting'] == f'{year}-main')
    assert sitting['asks'] == sitting['covered'] == count and sitting['open'] == 0
run('model',['node','scripts/atlas-model/build-ask-topics.mjs','lcvp'])
run('cardlint',['python3','scripts/markbank/authoring/cardlint.py','lcvp'])
code = run('reconcile',['python3','scripts/markbank/authoring/reconcile.py','lcvp','--baseline','write','--json',str(review/'ledger.json')],tuple(range(121)))
ledger = read(review/'ledger.json')
assert code == min(120,ledger['open']+len(ledger['orphans'])+len(ledger['unparsed'])+len(ledger['staleExclusions']))
assert not ledger['orphans'] and not ledger['unparsed'] and not ledger['excluded'] and not ledger['staleExclusions']
assert 'baseline written:' in (review/'reconcile.log.txt').read_text()
run('showcase',['node','scripts/build-subject-showcase.mjs'])
run('landing',['node','scripts/landing/ask-topics.mjs'])
run('known-misses',['node','node_modules/vitest/vitest.mjs','run','test/atlasModelChecks.test.ts','-t','runs both checks across every subject','--maxWorkers=1','--pool=threads'],env={'ATLAS_MISSES_WRITE':'1'})
for path in ['components/MarkBank/cards/sizes.json','scripts/markbank/coverage-baseline.json']:
    assert {k:v for k,v in read(root/path).items() if k!='lcvp'} == {k:v for k,v in old(path).items() if k!='lcvp'}, path
path='components/landing/subjectShowcase.json'
assert [s for s in read(root/path) if s['id']!='link-modules'] == [s for s in old(path) if s['id']!='link-modules']
path='test/fixtures/atlasModelKnownMisses.json'; before,after=old(path),read(root/path)
for key,own in [('cards','lcvp'),('questions','link-modules')]:
    assert {k:v for k,v in after[key].items() if k!=own} == {k:v for k,v in before[key].items() if k!=own}
    assert set(after[key][own]) <= set(before[key][own])
changes = git('diff',pin,'--name-only','--','components/MarkBank/cards','scripts/markbank/authored','data/atlasModel','scripts/atlas-model/filings').splitlines()
allowed={'components/MarkBank/cards/lcvp/common.ts','components/MarkBank/cards/sizes.json','scripts/markbank/authored/lcvp.json','data/atlasModel/lcvp.json','scripts/atlas-model/filings/lcvp.json'}
assert set(changes) <= allowed, changes
assert not git('diff','--name-only','--diff-filter=U')
result.update(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    runtimeCards=744,exactPreRefreshRuntimePreserved=True,sourceAsksCovered=686,sourceAsksTotal=905,
    otherSubjectCardsAndGeneratedEntriesPreserved=True,fullBatchChecksPending=True)
(review/'results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
