from pathlib import Path
import json, datetime, hashlib, fcntl

b = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
r = Path(__file__).parent
stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
p = r / 'source-pages.json'
j = json.loads(p.read_text())
for row in j['pages']:
    assert hashlib.sha256(Path(row['image']).read_bytes()).hexdigest() == row['imageSha256']
    row.update(actuallyViewed=True, viewedAt=stamp)
p.write_text(json.dumps(j, indent=2) + '\n')
tasks = [
    ('t3ia', 'Topic 3(i) Q(a)', 30, [10, 10, 10],
     'Impression of Catiline character from prescribed texts. Preserve three significant points, ambitions/circumstances, courage/determination and good knowledge of BOTH Plutarch and Sallust for full marks. Complete guidance crosses scheme PDF6 to7.',
     'Own question complete.'),
    ('t3ib', 'Topic 3(i) Q(b)', 20, [7, 7, 6],
     'Brief account of Cicero ending Catilinarian conspiracy; retain letters, senate, departure, ambassadors, arrests and execution guidance.',
     'Own question names Cicero/conspiracy; no sibling character command required.'),
    ('t3ii', 'Topic 3(ii)', 50, [15, 15, 10, 10],
     'One complete Catullus discussion addressing BOTH love and loss, not necessarily equal length; familiarity with at least FOUR prescribed poems. Full named poem list and possible themes remain guidance. No combinations or invented per-theme tariff; four maxima do not assign specific poems to15/10.',
     'Prescribed poems instruction remains; no requirement to quote full texts not printed in paper.'),
    ('t3iiia', 'Topic 3(iii) Q(a)', 15, [8, 7],
     'Explain threat of piracy during Late Republic; preserve complete source account and Plutarch page references.',
     'Own question complete.'),
    ('t3iiib', 'Topic 3(iii) Q(b)', 25, [9, 8, 8],
     'One account of Pompey eliminating pirate threat;13 sectors/West-East/40 days/Cilicia/leniency-force/three months complete.',
     'Needs source-derived neutral identification of this threat as pirates posing serious threat to Rome during Late Republic, without sibling15-mark explain command.'),
    ('t3iiic', 'Topic 3(iii) Q(c)', 10, [5, 5],
     'TWO qualities required with printed5/5. Full energy/determination/strategy/organisation/humanity examples retained and global valid points; two response slots, not five priced compulsory boxes or choose-combination cards.',
     'Needs neutral identification of this episode as Pompey elimination of pirate threat to Rome, without sibling15/25-mark commands.'),
    ('t3iv', 'Topic 3(iv)', 50, [13, 13, 12, 12],
     'Discuss factors leading to fall of Roman Republic from Plutarch; high marks require discussion not facts. Full scheme PDF7 to8 includes any three/four factors, source Sallust/Plutarch, expansion/wealth/class power/armies/urban unrest/inadequate system. No invented requirement exactly four factors.',
     'Own question complete; preserve source reference qualification and full two-page guidance.'),
]
freeze = {'at': stamp, 'status': 'ORIGINAL_SOURCE_BOUNDARIES_FROZEN_BEFORE_TOPIC3_AUTHORING_FILINGS_OR_PEER',
          'sourcePagesSha256': hashlib.sha256(p.read_bytes()).hexdigest(),
          'originalExposure': 'Four full original pages actually inspected now; neighbouring Topic2/Topic4 original content incidentally visible. General-valid-points PDF3 inherited actual original inspection. No current Topic3 authored/runtime/per-question mappings or independent decisions used.',
          'wholePaperMarks': 300, 'optionalTopicPracticeMarks': 200,
          'tasks': [{'proposedId': 'clas-2011-hl-' + ident, 'ref': ref, 'marks': marks,
                     'publishedAllocations': alloc, 'assessmentBoundaryReason': why, 'necessaryContext': context}
                    for ident, ref, marks, alloc, why, context in tasks],
          'selection': 'Seven separately marked tasks. No finite paper chooseN; at least four poems and any three/four factors are whole-discussion requirements, not combination cards. Two qualities are one10-mark task with two5-mark slots.',
          'sharedInstruction': 'N.B Candidates may make valid points other than those listed in these notes',
          'independentReview': 'Original-first independent boundary/filing freeze requested before reading author decisions. No runtime/control/UI acceptance.'}
p = r / 'author-boundaries-frozen.json'
assert not p.exists()
p.write_text(json.dumps(freeze, indent=2) + '\n')
print('SOURCE FREEZE', hashlib.sha256(p.read_bytes()).hexdigest())
entry = '''## Codex Classical - 3 December 2026, 17:40 UTC - FOR SERVING: next original-only Topic3 review; 518/515 peer receipts read

2011 Higher Topic3 Life and Thought in the Late Roman Republic original-first author boundary freeze completed after actually viewing paper PDF3 and scheme PDF6/7/8. Directory REVIEW/classical-2011-higher-republic-next-20261203. Please derive independent boundaries/context/filings from originals before consulting author decisions; filing freeze/proposals pending here. No Topic3 current authored/runtime/per-question maps read. Source-only work while current release checks proceed.

518 peer whole c020814e, artifact aac4, actual cf97 fully read; all five dependencies and28 actual peer-image hashes reverified against official owner artifact, copied externally for final-main evidence. 515 corrective immutable peer ed4446d322d691f797b3248310da95be453076e98db0b5a71f7e39afc9797b07 fully read; three dependencies rehashed. Hold895305 cleared only for d43e6, historical5f7c remains rejected. Prepared (not executed)515 owner live helper pinned95/55/81673,16 own cards10PDF, exact32cb source/b4b inputs. 513 deployment has reached Build; all four jobs must complete before live checks.

'''
with (b / '.status-update.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    p = b / 'STATUS.md'
    s = p.read_text()
    p.write_text(entry + s)
