"""Resolve metadata for an exact union of already-reviewed release snapshots.

This replays their unchanged per-paper measurements; it does not claim a fresh
PDF reading. The original paper inventories must agree. Runtime fingerprints
and generated indexes still require regeneration on the combined checkout.
"""
import copy
import json
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(sys.argv[1])
base = 'cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d'
heads = {447:'45f75826b',451:'0f94ea1c9',452:'2274aa8b8',455:'5b7902288',456:'22a0cf8cf',457:'bd7ebfbfc',458:'61c747362',459:'b0ac3b033'}
report = json.loads((root/'report.json').read_text())
evidence = {'method':__doc__,'papers':{},'resolutions':{},'regenerationRequired':[]}


def read(ref,path):
    return subprocess.check_output(['git','show',ref+':'+path])


def save(path,data,reason):
    target=root/path;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(data if isinstance(data,bytes) else (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
    evidence['resolutions'][path]=reason
    report['pending'].pop(path,None)
    report['files'][path]={'method':reason,'prs':list(heads)}


# Preserve all three independent historical resumptions verbatim. The latest
# source batch's original path remains a historical record, not a union claim.
resume='scripts/markbank/authoring/reviews/russian-resume-20261129/resume.json'
for number in [447,451,452]:
    save(f'scripts/markbank/serving-audit/release-inputs/pr-{number}-resume.json',read(heads[number],resume),'verbatim original evidence snapshot')
save(resume,read(heads[452],resume),'retain PR 452 historical snapshot; all three originals saved separately')

# Counts come from the merged card records, not the sum of branch totals.
russian=json.loads((root/'components/MarkBank/cards/russian/reviewed.json').read_text())
lcvp=(root/'components/MarkBank/cards/lcvp/common.ts').read_text()
lcvp_ids=re.findall(r'\bid: "(lcvp-[^"]+)"',lcvp)
assert len(lcvp_ids)==len(set(lcvp_ids))==905
assert len(russian)==len({c['id'] for c in russian})==1495
sizes=json.loads(read(base,'components/MarkBank/cards/sizes.json'))
sizes['lcvp']={'common':len(lcvp_ids)}
sizes['russian']={level:sum(c['level']==level for c in russian) for level in ['higher','ordinary']}
save('components/MarkBank/cards/sizes.json',sizes,'count exact merged card identities; other subjects unchanged')

# A paper's old machine-counted parts and its independently reviewed asks are
# different measures (LCVP 820 parts / 905 asks). Retain that distinction.
ledgers={}
review=root/'scripts/markbank/authoring/reviews'
for number,batch in [(447,7),(451,8),(452,9)]:
    ledgers[number]=json.loads((review/f'russian-release-refresh-batch{batch}-20261130/ledger.json').read_text())
for number,batch in [(455,2),(456,3),(457,4),(458,5),(459,6)]:
    expected=json.loads(read(heads[number],'components/MarkBank/cards/sizes.json'))['lcvp']['common']
    candidates=[]
    for folder in review.glob(f'lcvp-batch{batch}-*'):
        for path in folder.rglob('printed-part-ledger.json'):
            value=json.loads(path.read_text())
            if value['cards']==expected:
                stamp=re.search(r'checks-(\d{8}T\d{6}Z)',str(path))
                candidates.append((stamp[1] if stamp else '',str(path),value))
    assert candidates,(number,'no final-head ledger at the exact card count')
    _,path,value=max(candidates)
    ledgers[number]=value
    evidence.setdefault('ledgerSources',{})[str(number)]=str(pathlib.Path(path).relative_to(root))

def paper_key(p):
    return (p['year'],p['level'],p.get('paper'))

baseline=json.loads(read(base,'scripts/markbank/coverage-baseline.json'))
for subject,numbers,start in [('russian',[447,451,452],447),('lcvp',[455,456,457,458,459],459)]:
    inventories=[json.loads(read(heads[n],'scripts/markbank/coverage-baseline.json'))[subject]['papers'] for n in numbers]
    assert all(v==inventories[0] for v in inventories), 'source paper inventory drift'
    papers={paper_key(p):copy.deepcopy(p) for p in ledgers[start]['papers']}
    for n in numbers:
        for p in ledgers[n]['papers']:
            key=paper_key(p)
            assert key in papers,('paper scope changed',subject,key)
            if subject=='russian':
                owns = n==447 or (n==451 and (p['year'],p['level']) in [(2010,'ol'),(2011,'hl'),(2011,'ol'),(2012,'hl')]) or (n==452 and (p['year'],p['level'])==(2010,'hl'))
            else:
                year=p['year'];deferred=p.get('paper')=='Deferred'
                owns=(n==455 and 2010<=year<=2013) or (n==456 and (deferred or year in [2015,2016])) or (n==457 and not deferred and 2017<=year<=2020) or (n==458 and not deferred and 2021<=year<=2024) or (n==459 and not deferred and year in [2025,2026])
            if owns:
                assert p['covered']==p['leaves'] and not p['open'] and not p['excluded'],(n,key,'paper not complete')
                papers[key]=copy.deepcopy(p)
    assert all(p['covered']==p['leaves'] and not p['open'] and not p['excluded'] for p in papers.values())
    leaves=sum(p['leaves'] for p in papers.values())
    assert leaves==({'russian':1496,'lcvp':820}[subject])
    baseline[subject].update(cards=sum(sizes[subject].values()),leaves=leaves,covered=leaves,open=0,excluded=0,orphans=0,coveragePct=100.0,papers=inventories[0])
    # These two values deliberately remain unchanged until the real fingerprint
    # functions run on the combined checkout. The draft must not pass them yet.
    evidence['papers'][subject]=list(papers.values())
save('scripts/markbank/coverage-baseline.json',baseline,'replay disjoint completed-paper ledgers with identical source inventories; fingerprints pending')

# Use every approved explicit additions fixture, while leaving the original
# 314-card fingerprint and all other subject baselines intact.
path='test/markBankCardPreservation.test.ts'
test=read(base,path).decode()
imports=[];additions=[]
for n in [455,456,457,458,459]:
    incoming=read(heads[n],path).decode()
    for line in incoming.splitlines():
        if line.startswith('import { LCVP_') and line not in test and line not in imports:
            imports.append(line)
    row=re.search(r'^const lcvpAdditionIds = .+$',incoming,re.M)[0]
    for identifier in re.findall(r'\.\.\.(LCVP_\w+)',row):
        if identifier not in additions:additions.append(identifier)
test='\n'.join(imports)+'\n'+test
test=re.sub(r'^const lcvpAdditionIds = .+$','const lcvpAdditionIds = new Set<string>(['+', '.join('...'+n for n in additions)+']);',test,flags=re.M)
assert len(additions)==19,additions
check="""  it('retains the exact reviewed LCVP union beside the original 314 identities', () => {
    const added = LCVP_COMMON.filter(card => lcvpAdditionIds.has(card.id));
    expect(added.map(card => card.id).sort()).toEqual([...lcvpAdditionIds].sort());
    expect(lcvpAdditionIds.size).toBe(591);
    expect(LCVP_COMMON).toHaveLength(905);
  });
"""
test=test.replace("describe('Mark Bank card preservation', () => {\n","describe('Mark Bank card preservation', () => {\n"+check)
save(path,test.encode(),'combine approved addition fixtures; preserve frozen identity fingerprints')

# Do not invent dictionary indexes or landing totals. Remote generation will
# replace these known base bytes and return an exact patch before release.
for path in ['data/paperTrail/paperTopicTags-runtime.json','data/paperTrail/topicTags.ts','components/landing/subjectShowcase.json']:
    save(path,read(base,path),'base placeholder, generator must replace before release')
    evidence['regenerationRequired'].append(path)
evidence['regenerationRequired'].append('scripts/markbank/coverage-baseline.json: contentHash and refsHash')
(root/'metadata-resolution.json').write_text(json.dumps(evidence,indent=2)+'\n')
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'pending':report['pending'],'counts':{s:sizes[s] for s in ['russian','lcvp']},'regenerationRequired':evidence['regenerationRequired']},indent=2))
