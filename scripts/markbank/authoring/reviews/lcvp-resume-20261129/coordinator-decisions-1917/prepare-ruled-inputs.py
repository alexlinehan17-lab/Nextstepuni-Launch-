"""Prepare review-only LCVP inputs; never writes an application or canonical filing."""
from pathlib import Path
import copy, datetime, hashlib, json, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PLANS = ROOT.parent.parent
APP = Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
BASE = 'bf227d71c9e3f48ee0011f460a6ddee9fe717fdb'
NOW = datetime.datetime.now(datetime.timezone.utc).isoformat()

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

evidence = []
def freeze(source, name):
    target = HERE / 'evidence' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    evidence.append(dict(source=str(source), copy=str(target.relative_to(HERE)), sha256=digest(target)))
    return target

for name in ['2026-11-29-third-reader-decisions.md', '2026-11-29-blind-reread.json', '2026-11-29-blind-reread-input.json']:
    freeze(PLANS / 'REVIEW' / name, name)

status = (PLANS / 'STATUS.md').read_text()
entries = []
for marker in ['## Coordinator — 29 Nov 2026, 19:17 UTC — FOR CODEX:', '## Coordinator — 29 Nov 2026, 19:21 UTC — FOR CODEX:']:
    start = status.index(marker)
    end = status.find('\n\n', start)
    entries.append(status[start:end])
(HERE / 'coordinator-rulings.md').write_text('\n\n'.join(entries) + '\n')

candidate_path = ROOT / 'ledger-binding-review/candidate-905-source-prompts.json'
before = read(candidate_path)
assert digest(candidate_path) == '1154115f6324206924aa17f4e3b98ec0ca806ddbee5eb818a36806d4c692590f'
cards = copy.deepcopy(before)
by_id = {c['id']: c for c in cards}
assert len(by_id) == len(cards) == 905
changes = []
for name in ['approved-inputs/original-builder-diagnosis/proposed-source-labels-4-cards.json', 'eight-live-boundaries/original-2016-proposed-cards.json']:
    source = ROOT / name
    freeze(source, source.name)
    for proposed in read(source):
        old = by_id[proposed['id']]
        fields = [k for k in old.keys() | proposed.keys() if old.get(k) != proposed.get(k)]
        assert fields in [[], ['rows']], (proposed['id'], fields)
        if fields:
            changes.append(dict(cardId=old['id'], fields=fields, beforeRows=old['rows'], afterRows=proposed['rows'], source=name))
            old['rows'] = copy.deepcopy(proposed['rows'])
assert len(changes) == 5
assert all({k:v for k,v in a.items() if k != 'rows'} == {k:v for k,v in b.items() if k != 'rows'} for a,b in zip(before,cards))
assert sum(a == b for a,b in zip(before,cards)) == 900
dump('candidate-905-ruled.json', cards)
dump('row-changes.json', dict(at=NOW, changedCards=5, otherCardsUnchanged=900, identityQuestionAndMarksUnchanged=True, changes=changes))

base = json.loads(subprocess.check_output(['git','show',BASE+':scripts/atlas-model/filings/lcvp.json'],cwd=APP))
allowed = {h for group in base['groups'] for h in group['topics']}
asks = copy.deepcopy(base['asks'])
origins = {k: ['Submitted branch '+BASE] for k in asks}
inputs = ['approved-inputs/effective-approved-filings.json', '2010-replay-inputs/original-filing-additions.json', '2011-corrected-inputs/filing-additions-45.json', '2012-replay-inputs/original-filing-additions.json', '2013-replay-inputs/original-filing-additions.json', '2022-deferred-replay-inputs/original-filing-additions.json', '2023-deferred-corrected-inputs/original-filing-additions.json']
input_counts = []
for name in inputs:
    value = read(ROOT/name)
    additions = value.get('asks', value)
    input_counts.append(dict(path=name,sha256=digest(ROOT/name),filings=len(additions)))
    for card_id, filing in additions.items():
        asks[card_id] = filing
        origins.setdefault(card_id,[]).append(name)

suffix = dict(career='1-career-investigation',intro='1-introduction-to-working-life',job='1-job-seeking-skills',work='1-work-placement',activity='2-an-enterprise-activity',skills='2-enterprise-skills',business='2-local-business-enterprises',community='2-local-voluntarycommunity-enterprises',audio='audio-visual')
def headings(codes):
    return ['link-modules-common-'+suffix[c] for c in codes.split('+')]

decisions = []
def settle(ids, codes, method, evidence_note):
    for card_id in ids.split():
        assert card_id in by_id, card_id
        value = [headings(codes), method]
        assert set(value[0]) <= allowed
        decisions.append(dict(cardId=card_id,filing=value,methodEvidence=evidence_note,previousPreparedFiling=asks.get(card_id)))
        asks[card_id] = value
        origins.setdefault(card_id,[]).append(evidence_note)

older = [
('lcvp-2010-cl-a5','job+audio','r3'),
('lcvp-2012-cl-a3 lcvp-2012-cl-a6','skills','r3'),
('lcvp-2013-cl-a3','audio','r3'),
('lcvp-2013-cl-c3a lcvp-2013-cl-c3c lcvp-2013-cl-c3c-2','community','r2'),
('lcvp-2013-cl-c3b lcvp-2013-cl-c6c','skills','r2'),
('lcvp-2023-cl-deferred-a4','intro+audio','r3'),
('lcvp-2023-cl-deferred-a6','work+audio','r3')]
for ids,codes,method in older:
    settle(ids,codes,method,'Third-reader file; coordinator final at 19:17 UTC, item 5.')
assert len(decisions)==11
eight = [
('lcvp-2015-cl-c1a lcvp-2015-cl-c1a-2','activity'),
('lcvp-2016-cl-b2a lcvp-2016-cl-b2aii','community'),
('lcvp-2017-cl-a5 lcvp-2017-cl-a5-2','career+audio'),
('lcvp-2017-cl-c4a lcvp-2017-cl-c4a-2','business'),
('lcvp-2018-cl-c1d lcvp-2018-cl-c1d-2 lcvp-2018-cl-c1d-3','business'),
('lcvp-2021-cl-a6i lcvp-2021-cl-a6i-2','job+audio'),
('lcvp-2025-cl-b3ii','community'),
('lcvp-2025-cl-b3ii-2','activity+community'),
('lcvp-2025-cl-c6c lcvp-2025-cl-c6c-2','intro')]
for ids,codes in eight:
    settle(ids,codes,'r3','third reading, confirmed by a blind fourth')
assert len(decisions)==28
for ids,codes,method in [
('lcvp-2023-cl-c4c lcvp-2023-cl-c4c-2 lcvp-2023-cl-c4c-3 lcvp-2023-cl-c4c-4','business','r2'),
('lcvp-2023-cl-c5d lcvp-2023-cl-c5d-2','intro','r3'),
('lcvp-2025-cl-c2b lcvp-2025-cl-c2b-2','job','r3'),
('lcvp-2023-cl-deferred-c4b lcvp-2023-cl-deferred-c4b-2 lcvp-2023-cl-deferred-c4b-3','community','r2')]:
    settle(ids,codes,method,'Third-reader file; coordinator final at 19:17 UTC, item 6.')
assert len(decisions)==39
dump('final-39-filings.json',decisions)
settle('lcvp-2026-cl-b3iii lcvp-2025-cl-b3i lcvp-2025-cl-b3iii','activity+community','r3','Coordinator 19:17 action-plan ruling: both the task and community activity headings.')
dump('action-plan-live-filings.json',decisions[39:])

my_ids = ['lcvp-2021-cl-c3a','lcvp-2021-cl-c3b','lcvp-2021-cl-c3b-2','lcvp-2021-cl-c3c','lcvp-2021-cl-c3d','lcvp-2022-cl-c5c','lcvp-2024-cl-c3a','lcvp-2024-cl-c3b','lcvp-2024-cl-c3c','lcvp-2024-cl-c3d','lcvp-2024-cl-c3d-2','lcvp-2025-cl-c1c','lcvp-2025-cl-c1d']
bindings = read(ROOT/'ledger-binding-review/source-card-bindings-proposed.json')
binding_by_id = {b['cardId']:b for b in bindings['bindings']}
review=[]
for year in [2021,2022,2024,2025]:
    folder=ROOT/('2025-june-boundary-review' if year==2025 else f'whole-subject-measurement/earlier-full-readings/{year}')
    root_path=freeze(folder/'census-root-frozen.json',f'{year}-full-root.json')
    second_path=freeze(folder/'census-second-reader.json',f'{year}-full-second.json')
    first=read(root_path); second=read(second_path)
    for card_id in [i for i in my_ids if i.startswith(f'lcvp-{year}-')]:
        b=binding_by_id[card_id]; ref=b['sourceAskId'].split(':')[-1]
        rr=next(r for r in first['rows'] if r['ref']==ref)
        sr,sa=next((r,a) for r in second['rows'] for a in r['asks'] if a.get('id')==card_id)
        same=rr['headingIds']==sa['headingIds']
        record=dict(cardId=card_id,questionText=by_id[card_id]['questionText'],sourceBinding=b,first=rr,second=sa,firstExposure={k:first[k] for k in ['at','reader','secondCensusSeen','earlierExposure'] if k in first},secondExposure={k:second[k] for k in ['frozenAt','stage','exposure','priorPacketPreservation'] if k in second},firstEvidence=str(root_path.relative_to(HERE)),secondEvidence=str(second_path.relative_to(HERE)),fullReadingsAgree=same,existingPreparedFiling=asks.get(card_id))
        review.append(record)
        if same:
            settle(card_id,'+'.join(next(k for k,v in suffix.items() if h=='link-modules-common-'+v) for h in rr['headingIds']),'r2','Saved independent full-paper readings agree; original dates/exposure retained in my-own-place-review.json.')
assert len(review)==13 and sum(r['fullReadingsAgree'] for r in review)==8
older_files=[]
for folder in ['2026-11-19-lcvp-unlettered-asks','2026-11-19-lcvp-r7-2023-2024']:
    for name in ['root-reader-frozen.json','second-reader.json','reader-comparison.json']:
        older_files.append(str(freeze(PLANS/'REVIEW'/folder/name,folder+'/'+name).relative_to(HERE)))
dump('my-own-place-review.json',dict(at=NOW,asks=13,liveParents=11,fullReadingAgreements=8,fullReadingDifferences=5,earlierAgreedFilingsForFourDifferentAsks=True,earlierEvidence=older_files,method='Existing independent readings preserved, not new or blind readings. Eight full-census agreements are prepared. Four earlier approved filings remain in the draft unchanged; the five later full-census differences are shown to the coordinator rather than silently overriding earlier approvals.',cases=review,pendingCoordinator=[r['cardId'] for r in review if not r['fullReadingsAgree']]))

extra=sorted(set(asks)-set(by_id))
assert not extra, extra
missing=sorted(set(by_id)-set(asks))
assert not missing, missing
assert all(set(v[0])<=allowed and (v[1] in ['r1','r2','r3','xa'] or (v[1]=='rs' and v==base['asks'].get(k))) for k,v in asks.items())
draft=copy.deepcopy(base);draft['asks']=dict(sorted(asks.items()))
dump('filings-905-draft.json',draft)
dump('filing-provenance.json',dict(base=BASE,inputs=input_counts,origins=origins))
live_moves=[dict(cardId=i,before=base['asks'][i],after=v) for i,v in asks.items() if i in base['asks'] and base['asks'][i][0] != v[0]]
dump('filing-changes-against-submitted.json',live_moves)
for b in bindings['bindings']:
    c=by_id[b['cardId']]
    assert b['conceptId']==c['conceptId'] and b['marks']==c['totalMarks'] and b['questionText']==c['questionText'] and b['questionRef']==c['questionRef']
bindings['candidateSha256']=digest(HERE/'candidate-905-ruled.json')
bindings['rowOnlyRulingsApplied']=dict(sourceCandidateSha256=digest(candidate_path),evidence='row-changes.json',sourceIdentityQuestionMarksAndPagesUnchanged=True)
dump('source-card-bindings-proposed.json',bindings)
dump('evidence-manifest.json',evidence)
dump('summary.json',dict(at=NOW,status='Prepared review data only; submitted branches frozen.',cards=905,filings=905,finalThirdReaderFilings=39,additionalActionPlanLiveFilings=3,myOwnPlaceAgreements=8,myOwnPlaceLaterReadingDifferences=5,sourceRowRepairs=4,unneeded2016NoticeRemoved=True,otherCardsUnchanged=900,questionsMarksIdentitiesUnchanged=True,bindings=905,liveHeadingChangesAgainstSubmitted=len(live_moves),pendingFilingIds=[r['cardId'] for r in review if not r['fullReadingsAgree']],candidateSha256=digest(HERE/'candidate-905-ruled.json'),applicationChanged=False,generatedOrBrowserChecksClaimed=False))
print(json.dumps(read(HERE/'summary.json'),indent=2))
