"""Apply the exact source-reviewed, previously approved 2025–2026 correction set."""
from pathlib import Path
import datetime,hashlib,json,re,shutil,subprocess,sys
import fitz
root=Path.cwd();year=int(sys.argv[1]);assert year in [2025,2026]
plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
review=plans/'REVIEW/2026-11-29-lcvp-source-counts'
git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
read=lambda p:json.loads(Path(p).read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
assert git('branch','--show-current')=='codex/lcvp-batch6-20261130'
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
base=git('rev-parse','HEAD');out=root/f'scripts/markbank/authoring/reviews/lcvp-batch6-20261130/{year}-main';assert not out.exists()
patch=read(review/f'sitting-patches/{year}-main.json');assert not patch['deletionIds']
authored=root/'scripts/markbank/authored/lcvp.json';before=read(authored);old={c['id']:c for c in before}
assert all(old[c['id']]==c for c in patch['before'])
assert set(patch['retainedIds'])=={c['id'] for c in patch['before']}
assert not set(patch['newIds']).intersection(old)
changes={c['id']:c for c in patch['after']}
assert set(changes)==set(patch['retainedIds'])|set(patch['newIds'])
for cid in patch['retainedIds']:
    assert all(changes[cid][k]==old[cid][k] for k in ['id','conceptId','subjectId','year','level','topicId'])
groups=[g for g in read(review/'sitting-patches/approval-group-checks.json') if g['beforeId'] in patch['retainedIds']]
question_only = set()
assert {g['beforeId'] for g in groups} == set(patch['retainedIds'])

for g in groups:
    assert old[g['beforeId']]['totalMarks']==g['unchangedCombinedMarks']==sum(changes[cid]['totalMarks'] for cid in g['afterIds'])
candidate={c['id']:c for c in read(review/'answer-source-review/2011-paper-scheme-differences/candidate-905.json') if c['year']==year and '-deferred-' not in c['id']}
assert len(candidate)=={2025:52,2026:47}[year]==patch['countedAsks']
assert all(c==candidate[c['id']] for c in patch['after'])
after=[changes.get(c['id'],c) for c in before]+[changes[cid] for cid in patch['newIds']]
assert {c['id']:c for c in after if c['year']==year and '-deferred-' not in c['id']}==candidate
census=read(review/f'ledger-source-census/sittings/{year}-main.json')
reading=read(root/f'scripts/markbank/authoring/lcvp/{year}-cl-main-review.json')
assert reading['visualSweep']['paper'] and reading['visualSweep']['writtenScheme']
for s in reading['sources']:
    assert sha(root/s['path'])==s['sha256']
    with fitz.open(root/s['path']) as doc:assert len(doc)==s['pages']
bindings=[b for b in read(review/'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')['bindings'] if b['cardId'] in candidate]
assert len(bindings)==census['count']==len(candidate)
assert {b['sourceAskId'] for b in bindings}=={r['sourceAskId'] for r in census['rows']}
for b in bindings:
    c=candidate[b['cardId']];assert all(c[k]==b[k] for k in ['conceptId','questionRef','questionText']);assert c['totalMarks']==b['marks']
assert sum(c['totalMarks'] for c in candidate.values())==census['offeredMarks']
fp=root/'scripts/atlas-model/filings/lcvp.json';filing=read(fp)
decisions=read(review/'coordinator-decisions-1917/filings-905-draft.json')
assert all(filing[k]==decisions[k] for k in ['v','subject','headingSource','groups'])
selected={cid:decisions['asks'][cid] for cid in sorted(candidate)}
filing_only={cid:value for cid,value in selected.items() if cid not in changes and filing['asks'][cid]!=value}
my_place=read(review/'coordinator-decisions-1917/my-own-place-review.json')
my_cases={c['cardId']:c for c in my_place['cases']}
filing_changes=[]
action_ids={'lcvp-2025-cl-b3i','lcvp-2025-cl-b3iii','lcvp-2026-cl-b3iii'}
action_headings=['link-modules-common-2-an-enterprise-activity','link-modules-common-2-local-voluntarycommunity-enterprises']
provenance=read(review/'coordinator-decisions-1917/filing-provenance.json')
for cid,value in filing_only.items():
    assert old[cid]==candidate[cid], 'Filing-only correction must not change card content'
    if cid in action_ids:
        assert value==[action_headings,'r3']
        assert any('Coordinator 19:17 action-plan ruling' in v for v in provenance['origins'][cid])
        case={'cardId':cid,'ruling':'An action plan for a community project carries BOTH headings, An Enterprise Activity and Local Voluntary/Community Enterprises.','provenance':provenance['origins'][cid]}
        authority='Coordinator 2026-11-29 19:17 FINDINGS (2): explicit action-plan filing-only ruling.'
    else:
        case=my_cases[cid]
        assert case['fullReadingsAgree'] and cid not in my_place['pendingCoordinator']
        assert case['first']['headingIds']==case['second']['headingIds']==value[0]
        authority='Coordinator 2026-11-29 19:17 FINDINGS (1): two independent readings then re-file; list for coordinator.'
    filing_changes.append({'cardId':cid,'before':filing['asks'][cid],'after':value,'authority':authority,'case':case})

out.mkdir(parents=True)
write(out/'filing-only-changes.json',filing_changes)
write(out/'remaining-filing-review.json', [case for cid,case in my_cases.items() if cid in candidate and cid in my_place['pendingCoordinator']])
for name,data in [('patch.json',patch),('applied-cards.json',list(candidate.values())),('source-census.json',census),('paper-reading.json',reading),('bindings.json',bindings),('filings.json',selected),('approved-group-marks.json',groups)]:write(out/name,data)
for row in census['rows']:
    for evidence in row['evidence']:
        source=review/'ledger-source-census'/evidence['copy'];assert sha(source)==evidence['sha256'];target=out/evidence['copy'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
if question_only:
    write(out/'question-layout-authority.json', {'source':'STATUS.md, Card-faults agent 2, 2026-11-29 20:04 UTC FOR CODEX', 'instruction':'Fix the two-column term order in your lanes.', 'ids':sorted(question_only), 'onlyChangedField':'questionText', 'marksIdsConceptsUnchanged':True})
provenance=read(review/'coordinator-decisions-1917/filing-provenance.json');write(out/'filing-provenance.json',{cid:provenance['origins'][cid] for cid in candidate})
# Preserve the old assertions before updating the expectations affected by approved splits.
shutil.copyfile(root/f'test/markBankLcvp{year}.test.ts',out/'previous-sitting-test.ts')
authored.write_text(json.dumps(after,ensure_ascii=False,indent=1)+'\n')
filing['asks'].update({cid:selected[cid] for cid in set(changes)|set(filing_only)});fp.write_text(json.dumps(filing,ensure_ascii=False,separators=(',',':'))+'\n')
fixture=root/'test/fixtures/lcvpBatch6Added.ts';earlier=re.findall(r"'(lcvp-[^']+)'",fixture.read_text()) if fixture.exists() else []
assert not set(earlier).intersection(patch['newIds'])
fixture.write_text('// New identities from Alex-approved source-bound splits.\nexport const LCVP_BATCH6_ADDED_IDS = [\n'+''.join(f"  '{cid}',\n" for cid in sorted(earlier+patch['newIds']))+'] as const;\n')
preserve=root/'test/markBankCardPreservation.test.ts';text=preserve.read_text()
if not earlier:
    text="import { LCVP_BATCH6_ADDED_IDS } from './fixtures/lcvpBatch6Added';\n"+text
    assert text.count('...LCVP_2014_ADDED_IDS,') == 2
    text=text.replace('...LCVP_2014_ADDED_IDS,','...LCVP_BATCH6_ADDED_IDS, ...LCVP_2014_ADDED_IDS,')
    text,n=re.subn(r'expect\(lcvpAdditionIds.size\).toBe\(([^;]+)\);',r'expect(lcvpAdditionIds.size).toBe(\1 + LCVP_BATCH6_ADDED_IDS.length);',text);assert n==1
    text,n=re.subn(r'expect\(LCVP_COMMON\).toHaveLength\(([^;]+)\);',r'expect(LCVP_COMMON).toHaveLength(\1 + LCVP_BATCH6_ADDED_IDS.length);',text);assert n==1
    assert text.count('...LCVP_BATCH6_ADDED_IDS,')==2
    preserve.write_text(text)
write(out/'prepared.json',{'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'base':base,'year':year,'sitting':'main','sourceAsks':len(candidate),'newCards':len(patch['newIds']),'retainedCorrections':len(patch['retainedIds']),'newFilings':len(patch['newIds']),'filingOnlyChanges':len(filing_only),'paperFileid':Path(next(s['path'] for s in census['sources'] if s['role']=='paper')).stem,'approvedGroups':len(groups),'existingIdentitiesPreserved':True,'approvedGroupTotalMarksPreserved':True,'checksPending':True})
print(json.dumps({'year':year,'newCards':len(patch['newIds']),'retainedCorrections':len(patch['retainedIds']),'sourceAsks':len(candidate),'base':base}))
