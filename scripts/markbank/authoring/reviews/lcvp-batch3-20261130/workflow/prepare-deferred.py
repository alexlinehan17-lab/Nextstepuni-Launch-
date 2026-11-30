"""Install one previously read deferred sitting; leave shared application code untouched."""
from pathlib import Path
import copy, datetime, hashlib, json, re, shutil, subprocess, sys
import fitz

root=Path.cwd()
plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
review=plans/'REVIEW/2026-11-29-lcvp-source-counts'
prep=plans/'codex-resume-20261129/lcvp-batch3-preparation'
year=int(sys.argv[1]); assert year in [2022,2023]
git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch3-20261130'
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
base=git('rev-parse','HEAD')
out=root/f'scripts/markbank/authoring/reviews/lcvp-batch3-20261130/{year}-deferred'
assert not out.exists()
read=lambda p:json.loads(Path(p).read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')

patch=read(review/f'sitting-patches/{year}-deferred.json')
assert not patch['before'] and not patch['retainedIds'] and not patch['deletionIds']
cards=copy.deepcopy(patch['after']); ids={c['id'] for c in cards}
assert len(ids)==len(cards)==patch['countedAsks']=={2022:48,2023:52}[year]
candidate={c['id']:c for c in read(review/'answer-source-review/2011-paper-scheme-differences/candidate-905.json')}
assert all(c==candidate[c['id']] for c in cards)
authored=root/'scripts/markbank/authored/lcvp.json';before=read(authored)
assert not ids.intersection(c['id'] for c in before)
reading=read(review/f'{year}-deferred-reading.json')
assert reading['asksCountedFromPapers']==len(cards)
for source in reading['sources']:
    assert sha(root/source['path'])==source['sha256']
    with fitz.open(root/source['path']) as doc:
        assert len(doc)==source['pages'] and source['pagesRead']==list(range(1,len(doc)+1))
census=read(review/f'ledger-source-census/sittings/{year}-deferred.json')
bindings=[b for b in read(review/'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')['bindings'] if b['cardId'] in ids]
assert {b['sourceAskId'] for b in bindings}=={r['sourceAskId'] for r in census['rows']}
assert len(bindings)==len(ids)==census['count']
assert sum(c['totalMarks'] for c in cards)==census['offeredMarks']=={2022:230,2023:235}[year]
for b in bindings:
    c=candidate[b['cardId']]
    assert all(c[k]==b[k] for k in ['conceptId','questionRef','questionText'])
    assert c['totalMarks']==b['marks']
filing_path=root/'scripts/atlas-model/filings/lcvp.json';filing=read(filing_path)
decisions=read(review/'coordinator-decisions-1917/filings-905-draft.json')
assert all(filing[k]==decisions[k] for k in ['v','subject','headingSource','groups'])
assert not ids.intersection(filing['asks'])
selected={cid:decisions['asks'][cid] for cid in sorted(ids)}
addresses=[r for r in read(prep/'deferred-addresses-with-filings.json')['rows'] if r['year']==year]
assert len(addresses)==18 and {p['cardId'] for r in addresses for p in r['parts']}==ids
for row in addresses:
    for p in row['parts']:
        assert p['questionText']==candidate[p['cardId']]['questionText']
        assert p['finalHeadingIds']==selected[p['cardId']][0]
wave_path=root/'scripts/paper-trail/topic-tags/tags/link-modules-deferred.json'
waves=read(wave_path) if wave_path.exists() else []
assert all(w['year']!=year for w in waves)
wave=next(w for w in read(prep/'link-modules-deferred-source-wave.candidate.json') if w['year']==year)
source_inputs=read(review/'complete-draft-generator-2118/generator-result.json')['inputs']
to_copy={name:source_inputs[name] for name in [
    f'scripts/markbank/authoring/lcvp/{year}-cl-deferred-review.json',
    f'examiner-reports/lcvp/schemes/{year}-cl-deferred.md']}
for name,info in to_copy.items():
    assert sha(info['source'])==info['sha256'] and not (root/name).exists()

media={'recordingDownloaded':False,'playbackVerified':False,'unpublishedClaim':False}
if year==2023:
    inventory=read(root/'scripts/markbank/authoring/lcvp/media-inventory-20261110.json')
    record=next(r for r in inventory if r.get('year')==year and r.get('sitting')=='deferred')
    assert record['fileid']=='LC462CLP031EV.mov' and record['sampleOnly']
    url=record['officialDownloadUrl']
    assert url=='https://www.examinations.ie/archive/deferredexams/2023/LC462CLP031EV.mov'
    template=copy.deepcopy(next(c['videoMaterial'] for c in before if c['id']=='lcvp-2023-cl-a1'))
    template.update(title='2023 LCVP deferred audiovisual examination',playbackUrl=url,canonicalUrl=url,
        secFileid=record['fileid'],attribution='State Examinations Commission — original 2023 Common Level English deferred audiovisual recording.')
    for c in cards:
        if c['section']=='A': c['videoMaterial']=copy.deepcopy(template)
    media.update(status='Recording identity from saved SEC inventory; hosting and playback remain open.',inventoryRecord=record,attachedCardIds=[c['id'] for c in cards if c['section']=='A'])
else:
    media.update(status='2022 deferred recording identity remains unverified with the audio owner.',affectedCardIds=[c['id'] for c in cards if c['section']=='A'],candidateMediaUnchanged=True)

out.mkdir(parents=True)
for name,value in [('patch.json',patch),('applied-cards.json',cards),('paper-reading.json',reading),('source-census.json',census),('bindings.json',bindings),('filings.json',selected),('atlas-addresses.json',addresses),('media-status.json',media)]:write(out/name,value)
provenance=read(review/'coordinator-decisions-1917/filing-provenance.json')
write(out/'filing-provenance.json',{cid:provenance['origins'][cid] for cid in sorted(ids)})
for row in census['rows']:
    for evidence in row['evidence']:
        source=review/'ledger-source-census'/evidence['copy']
        assert sha(source)==evidence['sha256']
        target=out/evidence['copy'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
for name,info in to_copy.items():shutil.copyfile(info['source'],root/name)
authored.write_text(json.dumps(before+cards,ensure_ascii=False,indent=1)+'\n')
filing['asks'].update(selected);filing_path.write_text(json.dumps(filing,ensure_ascii=False,separators=(',',':'))+'\n')
write(wave_path,waves+[wave])
fixture=root/'test/fixtures/lcvpDeferredReviewed.ts'
earlier=re.findall(r"'((?:lcvp-)[^']+)'",fixture.read_text()) if fixture.exists() else []
assert not set(earlier).intersection(ids)
fixture.write_text('// Exact identities from separately read deferred paper censuses.\nexport const LCVP_DEFERRED_ADDED_IDS = [\n'+''.join(f"  '{cid}',\n" for cid in sorted(earlier+list(ids)))+'] as const;\n')
preservation=root/'test/markBankCardPreservation.test.ts';text=preservation.read_text()
if not earlier:
    text="import { LCVP_DEFERRED_ADDED_IDS } from './fixtures/lcvpDeferredReviewed';\n"+text
    text=text.replace('...LCVP_2014_ADDED_IDS,','...LCVP_DEFERRED_ADDED_IDS, ...LCVP_2014_ADDED_IDS,')
    text=text.replace('retains all 249 reviewed LCVP additions beside the unchanged original 314 identities','retains the reviewed LCVP additions beside the unchanged original 314 identities')
    text=text.replace('expect(lcvpAdditionIds.size).toBe(249);','expect(lcvpAdditionIds.size).toBe(249 + LCVP_DEFERRED_ADDED_IDS.length);')
    text=text.replace('expect(LCVP_COMMON).toHaveLength(563);','expect(LCVP_COMMON).toHaveLength(563 + LCVP_DEFERRED_ADDED_IDS.length);')
    assert text.count('...LCVP_DEFERRED_ADDED_IDS,')==2
    preservation.write_text(text)
# The existing year tests explicitly cover June; deferred uses the same year prefix.
main_test=root/f'test/markBankLcvp{year}.test.ts';text=main_test.read_text()
old=f"const all = CARDS.filter(c => c.id.startsWith('lcvp-{year}-cl-'));"
assert old in text
main_test.write_text(text.replace(old,f"const all = CARDS.filter(c => c.id.startsWith('lcvp-{year}-cl-') && !c.id.includes('-deferred-'));"))
if year==2023:
    fixture=root/'test/fixtures/hostedAudioMissing.ts';text=fixture.read_text()
    entry="  'video/2023/LC462CLP031EV-deferred.mov', // Coordinator ruling 19 Nov 2026 (CARD-STANDARD 10g): SEC archive blocked; owner: audio-hosting lane. Exact deferred identity in saved 10 Nov inventory.\n"
    assert entry not in text
    anchor="  'video/2023/LC462CLP031EV.mov',"
    line=next(line for line in text.splitlines(keepends=True) if line.startswith(anchor))
    fixture.write_text(text.replace(line,line+entry))
write(out/'prepared.json',{'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'base':base,'year':year,'sitting':'deferred','sourceAsks':len(cards),'newCards':len(cards),'existingAuthoredCardsUnchanged':len(before),'newFilings':len(ids),'sourceInputs':to_copy,'existingSourceReadingsRevalidated':True,'newReadingClaimed':False,'media':media['status'],'checksPending':True})
print(json.dumps({'year':year,'asks':len(cards),'base':base,'checksPending':True}))
