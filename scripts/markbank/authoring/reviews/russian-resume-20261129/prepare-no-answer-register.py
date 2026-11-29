"""Index existing R4 evidence for the complete approved Russian deck, read-only."""
from pathlib import Path
import collections, datetime, hashlib, json
root=Path.cwd();review=Path(__file__).resolve().parent;archive=review/'replay-inputs'
read=lambda p: json.loads(Path(p).read_text())
current={c['id']:c for c in read(root/'components/MarkBank/cards/russian/reviewed.json')}
future={**current,**{c['id']:c for c in read(archive/'approved-runtime-targets.json')}}
authored={c['id']:c for c in read(root/'scripts/markbank/authored/russian-reviewed.json')}
authored.update({c['id']:c for c in read(archive/'scripts/markbank/authored/russian-reviewed.json')})
line='The scheme prints no answer for this part.'
body=lambda c:{k:v for k,v in c.items() if k!='qa'}
rows=[];hashes={}
for cid,card in sorted(future.items(),key=lambda x:(-x[1]['year'],x[1]['level'],x[0])):
 if line not in json.dumps(card,ensure_ascii=False):continue
 source=authored[cid]['review'];notice=source['noPrintedAnswer']
 assert notice['fixedLine']==line and notice['schemePages']
 evidence=notice['evidence']
 if evidence.startswith('reviews/'):evidence='scripts/markbank/authoring/'+evidence
 candidates=[root/evidence,archive/evidence]
 path=next((p for p in candidates if p.is_file()),None)
 assert path is not None,(cid,evidence)
 short='hl' if card['level']=='higher' else 'ol'
 pdf=f"examiner-reports/russian/schemes/{card['year']}-{short}.pdf"
 if pdf not in hashes:hashes[pdf]=hashlib.sha256((root/pdf).read_bytes()).hexdigest()
 rows.append({'id':cid,'year':card['year'],'level':card['level'],'questionRef':card['questionRef'],'printedCardMarks':card['totalMarks'],
  'futureSittingReplayRequired':cid not in current or body(card)!=body(current[cid]),
  'schemeCitation':card['schemeCitation'],'schemePath':pdf,'schemeSha256':hashes[pdf],
  'schemePages':notice['schemePages'],'evidenceInRepository':str(path.relative_to(root)),
  'evidenceSha256':hashlib.sha256(path.read_bytes()).hexdigest()})
assert len(rows)==99
result={'preparedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'scope':'Approved full Russian deck projected after the remaining sitting replays; not an origin/main completion report',
 'fixedLine':line,'cardsContainingNotice':len(rows),'futureSittingReplayRequired':sum(r['futureSittingReplayRequired'] for r in rows),
 'note':'The notice can apply to only part of a card; any answers and marking guidance actually printed by the scheme remain. Each evidence file and original scheme was found and hashed. No fresh SEC request or recording download was made.',
 'noSchemeNoticeCards':sum('The SEC published no marking scheme for this paper.' in json.dumps(c) for c in future.values()),
 'noRecordingNoticeCards':sum('The recording for this question has not been published.' in json.dumps(c) for c in future.values()),
 'recordingCaveat':'A count of zero notice cards does not verify playback; browser previews deliberately block recording requests.',
 'cards':rows}
(review/'no-answer-register.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='cards'},indent=2))
