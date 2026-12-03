from pathlib import Path
import json, hashlib, subprocess, shutil, datetime

ROOT = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/accounting-priced-20261203')
LAB = ROOT / 'compiler-lab'
CHECKS = ROOT / 'compiler-checks'
CHECKS.mkdir(exist_ok=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
load = lambda p: json.loads(p.read_text())
def write(p, value): p.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
def build(name):
    p = subprocess.run(['python3', 'scripts/markbank/accounting/build.py', '--build'], cwd=LAB,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (CHECKS / (name+'.log')).write_text(p.stdout)
    print(name, p.returncode, flush=True)
    if p.returncode:
        print(p.stdout[-3000:]); raise SystemExit(p.returncode)
    return load(LAB / 'components/MarkBank/cards/accounting/authored.json')

before = load(ROOT / 'compiler-before/authored.json')
baseline_files = load(CHECKS / 'baseline-generated-files.json')

receipts = [ROOT / f for f in ['2011-hl-q5b-own-source-boundaries-20261203.json', '2012-hl-q5b-own-source-boundaries-20261203.json', '2013-hl-q5b-own-source-boundaries-context-successor-20261203.json', '2014-hl-own-source-boundaries-20261203.json', '2015-ol-q6a-own-source-boundaries-20261203.json', '2017-hl-q5b-own-source-boundaries-20261203.json', '2018-hl-q5b-own-source-boundaries-20261203.json', '2018-hl-q6a-notes-own-source-boundaries-20261203.json', '2019-hl-q5b-own-source-boundaries-20261203.json', '2020-hl-q4d-own-source-boundaries-20261203.json', '2020-hl-q5b-own-source-boundaries-20261203.json', '2022-hl-deferred-q4a-notes-own-source-boundaries-20261203.json', '2022-hl-deferred-q5b-own-source-boundaries-20261203.json', '2022-hl-q5b-own-source-boundaries-20261203.json', '2022-hl-q7b-own-source-boundaries-20261203.json', '2022-ol-q7c-own-source-boundaries-20261203.json', '2023-hl-deferred-q9a-own-source-boundaries-20261203.json', '2024-hl-q5b-own-source-boundaries-20261203.json', '2024-hl-q8bii-own-source-boundaries-20261203.json', '2024-ol-q6b-own-source-boundaries-20261203.json', '2026-hl-q5b-own-source-boundaries-20261203.json', '2026-hl-q8d-own-source-boundaries-20261203.json']]
contracts = {}
for p in receipts:
    v=load(p)
    for crop in v.get('crops',v.get('sources',[])):
        assert crop['actualView'] and sha(Path(crop['crop'])) == crop['imageSha256']
        ident=crop.get('id',v.get('id')); rec=contracts.setdefault(ident,{'paper':[],'scheme':[],'receipt':p.name,'receiptSha256':sha(p)})
        rec['paper' if any(x in crop['source'] for x in ['/exampapers/','/deferredexams/']) else 'scheme'].append(crop['region'])
contracts['acc-2014-hl-q5(c)']['paper'].insert(0,contracts['acc-2014-hl-q5(b)']['paper'][0])
assert len(contracts)==24
modified_reviews=[]
for p in (LAB/'scripts/markbank/accounting/reviewed').glob('*.json'):
    v=load(p);changed=False
    for task in v['tasks']:
        ident=f'acc-{v["year"]}-{"hl" if v["level"]=="higher" else "ol"}-{"deferred-" if v.get("sitting")=="deferred" else ""}q{task["key"]}'
        if ident not in contracts:continue
        c=contracts[ident];task['paperRegions']=c['paper'];task['schemeRegions']=c['scheme']
        task['sourceBoundaryReview']={'receipt':c['receipt'],'sha256':c['receiptSha256'],
            'scope':'Own question, complete necessary context, own marking guidance and associated workings; published wording and allocations unchanged.'}
        changed=True
    if changed:write(p,v);modified_reviews.append(p.name)
correspondence_updates=[]
for p in (LAB/'scripts/markbank/accounting/correspondence').glob('*.json'):
    v=load(p)
    if v['englishReview'] in modified_reviews:
        old=v['englishReviewSha256'];v['englishReviewSha256']=sha(LAB/'scripts/markbank/accounting/reviewed'/v['englishReview']);write(p,v)
        correspondence_updates.append({'file':p.name,'old':old,'new':v['englishReviewSha256'],'scope':'English own-region metadata only; all translated source, task correspondence and allocation fields preserved.'})
after=build('twentyfour-reviewed-boundaries')
assert [c['id'] for c in after['cards']]==[c['id'] for c in before['cards']]
changes=[]
for old,new in zip(before['cards'],after['cards']):
    if old==new:continue
    ident=old['id'];assert ident in contracts
    keys=[key for key in old.keys()|new.keys() if old.get(key)!=new.get(key)]
    assert set(keys)=={'paperRegions','schemeRegions'},(ident,keys)
    c=contracts[ident];assert new['paperRegions']==c['paper']
    assert new['schemeRegions'][:len(c['scheme'])]==c['scheme']
    changes.append({'id':ident,'changedFields':sorted(keys),'marks':new['totalMarks'],'paperRegions':new['paperRegions'],'schemeRegions':new['schemeRegions']})
assert len(changes)==24
generated_changes=[p for p,h in baseline_files.items() if sha(LAB/p)!=h]
assert len(generated_changes)==16 and all(p.startswith('public/paper-answers/') for p in generated_changes),generated_changes
for c in changes:
    card=next(x for x in after['cards'] if x['id']==c['id'])
    sidecar=load(LAB/'public/paper-answers'/str(card['year'])/(card['paperFileid']+'.json'))
    q=next(x for x in sidecar['q'] if x['n']==card['taskKey'])
    assert q['paperRegion']==c['paperRegions']
    assert q.get('schemeRegion',q.get('region'))==c['schemeRegions']
    assert q['practiceTask']['prompt']==card['questionText'] and q['practiceTask']['marks']==card['totalMarks']
write(CHECKS/'twentyfour-boundary-canonical-preservation.json',{'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status':'ISOLATED_CANONICAL_BUILD_PASS_NOT_RUNTIME_UI_ACCEPTANCE','sourceHead':'d26792a827b49c97720247cb4d324448f3387473',
    'cardsBefore':len(before['cards']),'cardsAfter':len(after['cards']),'unchangedCards':len(after['cards'])-24,
    'baselineCardsExact':True,'baselineEvidence':'seven-boundary-canonical-preservation.json','changes':changes,'modifiedReviewManifests':modified_reviews,'correspondenceMetadataOnly':correspondence_updates,
    'generatedSidecarsChanged':generated_changes,'allOtherGeneratedSourceFilesExact':True,'markBankAtlasRegionsEqual':True,
    'completeFlag':after['complete'],'finalization':'Not requested; full runtime/source/design verification is still required.',
    'inputs':[{ 'file':p.name,'sha256':sha(p)} for p in receipts],
    'rawLogs':{n:sha(CHECKS/n) for n in ['baseline-optional-adapter.log','twentyfour-reviewed-boundaries.log']}})
print('PASS',len(after['cards']),'cards / 24 source-region changes only / 16 Atlas sidecars',flush=True)
