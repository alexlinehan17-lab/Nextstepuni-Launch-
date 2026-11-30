"""Check the existing parser against the preserved manual ledger.

Run through the plans tools/heavy.sh. This does not decide ask boundaries.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re, shutil, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = Path.cwd()
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n')
ledger = json.loads((HERE/'reading.json').read_text())
proof = json.loads((HERE/'before-reader.json').read_text())
assert sha(HERE/'reading.json') == proof['readingSha256']
assert sha(HERE/'READING.md') == proof['readingNoteSha256']
rows = json.loads((HERE/'existing-reader.json').read_text())
by = {tuple(row['key']):row for row in rows}
assert len(by)==len(rows)==87
for part in ledger['printedParts']:
    key = (f"Topic {part['topic']}({part['questionLabel']})", None, None if part['sourcePart']=='whole' else part['sourcePart'], None)
    row = by[key]
    assert row['marks']==part['marks'] and row['page']==part['paperPage']
changes = []
for topic, question, part in [(2,1,'a'),(8,1,'a'),(8,2,'a'),(8,3,'c'),(10,1,'a')]:
    selected = [a for a in ledger['asks'] if (a['topic'],a['question'],a['sourcePart'])==(topic,question,part)]
    original = next(a for a in ledger['printedParts'] if (a['topic'],a['question'],a['sourcePart'])==(topic,question,part))
    if 'sharedMarkingGroup' in selected[0]:
        reason=next(g['reason'] for g in ledger['sharedMarkingGroups'] if g['id']==selected[0]['sharedMarkingGroup'])
    else: reason=selected[0]['allocationInterpretation']
    changes.append(dict(address=original['address'],delta=len(selected)-1,paperPage=original['paperPage'],schemePage=original['schemePage'],reason=reason))
assert len(rows)+sum(c['delta'] for c in changes)==ledger['asksCounted']==95
text_faults=[dict(key=r['key'],text=r['text']) for r in rows if re.search(r'Turn Over|_{3,}',r['text'])]
assert {tuple(x['key']) for x in text_faults}=={('Topic 4(iv)',None,None,None),('Topic 9(iv)',None,'c',None)}
dump(HERE/'reader-comparison.json',dict(readerPath='scripts/markbank/authoring/cl_paper.py',readerSha256=sha(REPO/'scripts/markbank/authoring/cl_paper.py'),readerRows=len(rows),readerUniqueKeys=len(by),independentAsks=95,difference=8,changes=changes,pageFaults=[],printedPartMarksAndPagesMatched=87,textFaults=text_faults,printedDiscrepancies=ledger['printedMarkConflicts'],sourceWordingDiscrepancies=ledger['sourceWordingDiscrepancies'],sharedReaderChanged=False,beforeReaderLedgerHashStillMatches=True,beforeReaderNoteArchive='READING-before-reader.md'))
shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
assert sha(HERE/'READING-before-reader.md')==proof['readingNoteSha256']
with (HERE/'READING.md').open('a') as f:
    f.write('\n## Existing-reader comparison\n\nThe parser ran after the manual ledger and note were saved and hashed. It emits 87 unique rows. All 87 printed-part marks and paper pages match the manual record. The five documented boundaries add eight asks, giving 95. Two rows absorb footer text: T4(iv) takes the Group II/Turn Over furniture; T9(iv)(c) takes Topic 10/Turn Over. No shared reader is changed. The original pre-reader note is retained with its matching hash as `READING-before-reader.md`.\n')
before_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
unchanged=[]
for p in sorted(ROOT.glob('????-??/reading.json')):
    if p.parent==HERE: continue
    relative=p.relative_to(REPO).as_posix()
    old=subprocess.check_output(['git','show',f'HEAD:{relative}'])
    assert old==p.read_bytes()
    unchanged.append(dict(path=relative,sha256=sha(p)))
assert len(unchanged)==12
outside=subprocess.check_output(['git','diff','--name-only','cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d','--','.',':!scripts/markbank/authoring/reviews/classical-studies-20261130'],text=True).splitlines()
assert not outside, outside
required_log=ROOT/'first-four-required-checks.log'
assert '259 passed' in required_log.read_text()
dump(HERE/'preservation.json',dict(at=datetime.now(timezone.utc).isoformat(),previousHead=before_head,earlierLedgersUnchanged=unchanged,applicationAndSharedReaderDiffOutsideReview=[],requiredCheckEvidence=dict(path=required_log.relative_to(REPO).as_posix(),sha256=sha(required_log),checksPassed=259,reusedBecause='Application, shared readers and required check files remain byte-identical to the checked source-only baseline.')))
cmd=['python3',str(ROOT/'verify_measurement.py')]
result=subprocess.run(cmd,text=True,capture_output=True)
(HERE/'integrity.log').write_text(result.stdout+result.stderr)
dump(HERE/'integrity-run.json',dict(at=datetime.now(timezone.utc).isoformat(),command=cmd,exitCode=result.returncode))
assert result.returncode==0, result.stdout+result.stderr
progress=json.loads((ROOT/'measurement-progress.json').read_text())
assert progress['asksCounted']==876 and progress['availablePapersUnread']==20
assert progress['sourcePdfHashesVerified']==39
print(json.dumps(dict(sittingAsks=95,printedPartsMatched=87,earlierLedgersUnchanged=12,sourceHashesVerified=39,totalAsks=876,readings=13,unread=20,footerFaults=2)))
