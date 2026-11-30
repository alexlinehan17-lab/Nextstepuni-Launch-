"""Generate and check one new LCVP sitting. Run through tools/heavy.sh."""
from pathlib import Path
import datetime, hashlib, importlib.util, json, os, re, shutil, subprocess, sys

ROOT = Path.cwd()
PLANS = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
SOURCE_REVIEW = PLANS / 'REVIEW/2026-11-29-lcvp-source-counts'
YEAR = int(sys.argv[1])
assert YEAR in [2022,2023]
assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'codex/lcvp-batch3-20261130'
EVIDENCE = ROOT / f'scripts/markbank/authoring/reviews/lcvp-batch3-20261130/{YEAR}-deferred'
PREPARED = json.loads((EVIDENCE / 'prepared.json').read_text())
BASE = PREPARED['base']
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == BASE
OUT = EVIDENCE / ('checks-' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
OUT.mkdir()

def read(p): return json.loads(Path(p).read_text())
def write(name, data): (OUT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(',',':')) + '\n')
def previous(path): return json.loads(subprocess.check_output(['git', 'show', BASE + ':' + path]))
def run(name, cmd, allowed=(0,), env=None):
    power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
    percent = re.search(r'(\d+)%', power)
    assert 'AC Power' in power or (percent and int(percent.group(1)) > 25), 'Hold new heavy commands at 25%'
    with (OUT / (name + '.log.txt')).open('w') as f:
        result = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env=env)
    print(name, result.returncode, flush=True)
    if result.returncode not in allowed:
        print((OUT / (name + '.log.txt')).read_text()[-10000:], flush=True)
        raise SystemExit(result.returncode or 1)
    return result.returncode

def capture(name):
    scratch = ROOT / 'tmp/lcvp-batch3'
    scratch.mkdir(parents=True, exist_ok=True)
    js = "const e=require('esbuild'),f=require('fs');e.buildSync({entryPoints:['components/MarkBank/cards/lcvp/common.ts'],bundle:true,platform:'node',format:'cjs',outfile:process.argv[1]});f.writeFileSync(process.argv[2],JSON.stringify(require(process.argv[1]).CARDS)+'\\n');"
    run(name, ['node', '-e', js, str(scratch / (name + '.cjs')), str(OUT / (name + '.json'))])
    return read(OUT / (name + '.json'))

if len(sys.argv) == 4 and sys.argv[2] == '--resume':
    initial = EVIDENCE / sys.argv[3]
    assert initial.is_dir() and initial.parent == EVIDENCE
    before, after = read(initial / 'runtime-before.json'), read(initial / 'runtime-after.json')
    for name in ['runtime-before.json', 'runtime-after.json', 'deck.log.txt']:
        shutil.copyfile(initial / name, OUT / name)
else:
    before = capture('runtime-before')
    run('deck', ['node', 'scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/lcvp.json'])
    after = capture('runtime-after')
old = {c['id']:c for c in before}
new = {c['id']:c for c in after}
assert len(new) == len(after) == len(before) + PREPARED['newCards']
assert all(new[cid] == c for cid, c in old.items()), 'An existing runtime card changed'
patch = read(EVIDENCE / 'patch.json')
assert set(new) - set(old) == set(patch['newIds'])
binding = {b['cardId']:b for b in read(EVIDENCE / 'bindings.json')}
empty_context_notes = []
for authored in read(EVIDENCE / 'applied-cards.json'):
    c = new[authored['id']]
    for field in ['id', 'subjectId', 'year', 'level', 'topicId', 'conceptId', 'questionRef', 'questionText', 'totalMarks', 'rows', 'tariffModel', 'sourceMaterial']:
        expected = authored[field]
        if field == 'rows':
            expected = [{k:v for k,v in row.items() if not (k == 'contextNote' and v == '')} for row in expected]
            empty_context_notes.extend({'cardId':c['id'], 'rowId':row['id']}
                for row in authored['rows'] if row.get('contextNote') == '')
        assert c[field] == expected, (c['id'], field)
    for field in ['stem', 'videoMaterial', 'additionalSourceMaterials']:
        assert c.get(field, '') == authored.get(field, ''), (c['id'], field)
    assert c['paperFileid'] == 'LC462CLP000EV-deferred', (c['id'], c['paperFileid'])
    assert c['questionText'] == binding[c['id']]['questionText']

spec = importlib.util.spec_from_file_location('check_lcvp_source_asks', SOURCE_REVIEW / 'ask-coverage-review/check_lcvp_source_asks.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
coverage = audit.audit(after, read(ROOT / 'scripts/markbank/authoring/exclusions/lcvp.json'),
    SOURCE_REVIEW / 'ledger-source-census', SOURCE_REVIEW / 'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')
write('source-ask-coverage.json', coverage)
sitting = next(p for p in coverage['papers'] if p['sitting'] == f'{YEAR}-deferred')
assert sitting['asks'] == sitting['covered'] == PREPARED['newCards'] and sitting['open'] == 0
assert not any(coverage[k] for k in ['orphans', 'duplicateIdentities', 'unreadSourceRecords', 'excluded'])
run('tags', ['node', 'scripts/paper-trail/topic-tags/build-tags.mjs', '--subject', 'link-modules'])
run('model', ['node', 'scripts/atlas-model/build-ask-topics.mjs', 'lcvp'])
model = read(ROOT / 'data/atlasModel/lcvp.json')
placed = {card[0]: q for q in model['questions'] for card in q[5]}
filings = read(EVIDENCE / 'filings.json')
for cid in patch['newIds']:
    q = placed[cid]
    assert q[:4] == ['link-modules', YEAR, 'common', 'LC462CLP000EV-deferred.pdf'], (cid, q[:4])
    entry = next(a for a in q[5] if a[0] == cid)
    assert sorted(model['topics'][i]['id'] for i in entry[1]) == sorted(filings[cid][0]), cid
addresses = read(EVIDENCE / 'atlas-addresses.json')
actual_questions = [q for q in model['questions'] if q[:4] == ['link-modules', YEAR, 'common', 'LC462CLP000EV-deferred.pdf']]
assert len(actual_questions) == len(addresses) == 18
for address in addresses:
    q = next(q for q in actual_questions if q[4] == address['n'])
    assert {a[0] for a in q[5]} == {p['cardId'] for p in address['parts']}
    for a in q[5]: assert sorted(model['topics'][i]['id'] for i in a[1]) == sorted(filings[a[0]][0])
run('cardlint', ['python3', 'scripts/markbank/authoring/cardlint.py', 'lcvp'])
reconcile_exit = run('reconcile', ['python3', 'scripts/markbank/authoring/reconcile.py', 'lcvp', '--baseline', 'write', '--json', str(OUT / 'printed-part-ledger.json')], allowed=tuple(range(121)))
ledger = read(OUT / 'printed-part-ledger.json')
assert reconcile_exit == min(120, ledger['open'] + len(ledger['orphans']) + len(ledger['unparsed']) + len(ledger['staleExclusions']))
assert not ledger['orphans'] and not ledger['unparsed'] and not ledger['staleExclusions'] and not ledger['excluded']
assert 'baseline written:' in (OUT / 'reconcile.log.txt').read_text(), 'The coverage update must pass its no-regression check'
printed = [p for p in ledger['papers'] if p['year'] == YEAR and p.get('paper') == 'Deferred']
assert len(printed) == 1 and printed[0]['covered'] == printed[0]['leaves'] > 0
assert not printed[0]['open'] and not printed[0]['excluded']
run('showcase', ['node', 'scripts/build-subject-showcase.mjs'])
run('landing', ['node', 'scripts/landing/ask-topics.mjs'])
env = dict(os.environ, ATLAS_MISSES_WRITE='1')
run('known-misses', ['node', 'node_modules/vitest/vitest.mjs', 'run', 'test/atlasModelChecks.test.ts', '-t', 'runs both checks across every subject', '--maxWorkers=1', '--pool=threads'], env=env)
for relative, key, subject in [
    ('test/fixtures/atlasModelKnownMisses.json','cards','lcvp'),
    ('test/fixtures/atlasModelKnownMisses.json','questions','link-modules'),
]:
    was, now = previous(relative)[key], read(ROOT / relative)[key]
    assert {k:v for k,v in was.items() if k != subject} == {k:v for k,v in now.items() if k != subject}
    assert set(now[subject]) <= set(was[subject])
run('required', ['node', 'node_modules/vitest/vitest.mjs', 'run',
    'test/markBankCardPreservation.test.ts', 'test/curriculumRegistry.test.ts', 'test/markBankDeck.test.ts',
    'test/markBankCoverage.test.ts', 'test/atlasModelChecks.test.ts', 'test/atlasModelLink.test.ts',
    'test/markBankLcvpDeferredReviewed.test.ts', 'test/markBankLcvpIdentity.test.ts',
    'test/paperTrailAnswers.test.ts', 'test/markBankLcvpDeferredSources.test.ts', f'test/markBankLcvp{YEAR}.test.ts',
    'test/markBankHostedAudio.test.tsx', 'test/markBankVideoMaterial.test.tsx', '--maxWorkers=1', '--pool=threads'])
run('lint', ['node', 'node_modules/eslint/bin/eslint.js', 'test/markBankCardPreservation.test.ts',
    'test/markBankLcvpDeferredReviewed.test.ts', 'test/fixtures/lcvpDeferredReviewed.ts', f'test/markBankLcvp{YEAR}.test.ts', '--max-warnings', '0'])
for relative in subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASE, 'components/MarkBank/cards', 'scripts/markbank/authored', 'data/atlasModel', 'scripts/atlas-model/filings'], text=True).splitlines():
    if '/lcvp/' in relative or relative.endswith('/lcvp.json') or relative.endswith('/sizes.json') or relative.endswith('/headings.json'):
        continue
    assert (ROOT / relative).read_bytes() == subprocess.check_output(['git','show',BASE+':'+relative]), relative
for relative in ['scripts/markbank/coverage-baseline.json', 'components/MarkBank/cards/sizes.json']:
    was, now = previous(relative), read(ROOT / relative)
    assert {k:v for k,v in was.items() if k != 'lcvp'} == {k:v for k,v in now.items() if k != 'lcvp'}, relative
relative = 'components/landing/subjectShowcase.json'
was, now = previous(relative), read(ROOT / relative)
assert [s for s in was if s['id'] != 'link-modules'] == [s for s in now if s['id'] != 'link-modules']
for relative in ['data/paperTrail/paperTopicTags.json']:
    was, now = previous(relative), read(ROOT / relative)
    assert [p for p in was if p['subjectId'] != 'link-modules'] == [p for p in now if p['subjectId'] != 'link-modules']
relative = 'data/paperTrail/topicLabels.json'
was, now = previous(relative), read(ROOT / relative)
assert {k:v for k,v in was.items() if not k.startswith('lcvp-')} == {k:v for k,v in now.items() if not k.startswith('lcvp-')}
result = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), base=BASE, year=YEAR, sitting='deferred',
    sourceAsks=sitting['asks'], coveredAsks=sitting['covered'], newCards=PREPARED['newCards'],
    existingRuntimeCardsByteIdentical=len(before), allExistingIdsConceptsMarksPreserved=True,
    exactReviewedQuestionAnswerAndMarkFieldsPreserved=True, newFilings=PREPARED['newFilings'],
    emptyOptionalContextNotesOmitted=empty_context_notes,
    sourceAskOpen=0, allNewCardsReachSameHeadingAtlasQuestion=True, all18DeferredAtlasQuestionsHaveExactlyTheirFiledCards=True, mediaComplete=False, otherSubjectFilesByteIdentical=True,
    sourceAskAudit=coverage['coveredAsks'], sourceAskTotal=coverage['sourceAsks'],
    remainingWholeSubjectSourceAsks=coverage['openAsks'],
    printedPartMeasure='See printed-part-ledger.json; the reported 2010 C6(d) reader fault remains a separate shared dependency.',
    wholeSubjectComplete=False)
write('validation.json', result)
(EVIDENCE / 'latest-check.json').write_text(json.dumps({'directory':OUT.name,**result},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result), flush=True)
