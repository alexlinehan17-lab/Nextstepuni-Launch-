"""Encode the completed manual source reading, before consulting cl_paper."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil

HERE = Path(__file__).resolve().parent
assert not (HERE/'existing-reader.json').exists()
assert not (HERE/'reading.json').exists()
# Each entry is one question: printed marks, corresponding scheme PDF pages.
# These values are transcribed from the inspected paper and complete scheme.
topics = {
 1: [([35,15],[4,4]),([50],[4]),([20,20,10],[6,6,6]),([25,15,10],[7,7,7])],
 2: [([10,10,15,15],[8,8,8,8]),([40,10],[8,9]),([10,25,15],[9,9,9]),([50],[10])],
 3: [([10,20,20],[11,11,11]),([35,15],[11,11]),([35,15],[12,12]),([50],[12])],
 4: [([35,15],[13,13]),([25,25],[13,14]),([50],[14]),([25,25],[15,15])],
 5: [([35,15],[16,16]),([25,25],[16,16]),([35,15],[17,17]),([25,25],[17,17])],
 6: [([30,20],[18,18]),([20,15,15],[18,18,18]),([35,15],[18,19]),([10,10,15,15],[19,19,20,20])],
 7: [([15,15,20],[20,20,20]),([20,20,10],[21,21,21]),([35,15],[21,22]),([30,10,10],[22,22,22])],
 8: [([10,10,20,10],[23,23,23,23]),([10,10,10,20],[23,23,23,24]),([10,10,10,20],[24,24,24,24]),([10,10,20,10],[24,24,24,25])],
 9: [([35,15],[25,25]),([30,10,10],[25,26,26]),([35,15],[26,26]),([20,15,15],[27,27,27])],
 10:[([10,15,15,10],[27,27,27,27]),([20,10,10,10],[28,28,28,28]),([25,10,15],[28,28,29]),([10,15,25],[29,29,29])],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:6,9:7,10:8}
romans = ['i','ii','iii','iv']
printed, asks, groups, totals = [], [], [], []
def address(topic, question, part):
    return f'T{topic} Q({romans[question-1]})'+(f'({part})' if part != 'whole' else '')
for topic, questions in topics.items():
    for question, (marks, pages) in enumerate(questions,1):
        assert sum(marks)==50
        totals.append(dict(topic=topic,question=question,expectedMarks=50,paperPage=paper_pages[topic]))
        for i,(mark,scheme) in enumerate(zip(marks,pages)):
            part = 'whole' if len(marks)==1 else chr(ord('a')+i)
            row=dict(address=address(topic,question,part),topic=topic,question=question,questionLabel=romans[question-1],sourcePart=part,paperPage=paper_pages[topic],schemePage=scheme,marks=mark)
            printed.append(row)
            asks.append(dict(row,part=part))
def split(topic,question,part,suffixes,*,point_marks=None,each=None,reason):
    original=address(topic,question,part)
    i=next(i for i,a in enumerate(asks) if a['address']==original)
    old=asks[i]
    rows=[dict(old,address=address(topic,question,part+'-'+suffix),part=part+'-'+suffix,marks=each) for suffix in suffixes]
    if each is None:
        assert sum(point_marks)==old['marks']
        group=dict(id=original,topic=topic,question=question,paperPage=old['paperPage'],schemePage=old['schemePage'],totalMarks=old['marks'],addresses=[r['address'] for r in rows],unassignedPointMarks=point_marks,reason=reason)
        groups.append(group)
        for row in rows:row['sharedMarkingGroup']=original
    else:
        assert each*len(rows)==old['marks']
        for row in rows:row['allocationInterpretation']=reason
    asks[i:i+1]=rows
split(4,2,'b',['drusus','germanicus'],point_marks=[7,6,6,6],reason='Two points on each named man, with four point values 7+6+6+6. Do not assign thirteen or twelve to a particular man.')
split(5,1,'a',['jason','creon','aegeus'],point_marks=[12,12,11],reason='One manipulation example for each named man. Paper order Jason/Creon/Aegeus differs from scheme order Creon/Aegeus/Jason; unequal values remain unassigned.')
split(5,2,'b',['jocasta-death','oedipus-reaction'],point_marks=[13,12],reason='The paper asks for her death and his reaction; the scheme explicitly describes her death and his injuries with 13+12. Retain two responses without assigning the unequal values.')
split(9,2,'a',['food','housing','private-property'],each=10,reason='Paper specifies three areas; scheme gives three explained rules at 10+10+10. This reading maps one rule to each named area; independent boundary/allocation review required.')
split(9,3,'a',['wisdom','courage','self-discipline'],point_marks=[12,12,11],reason='The paper names three qualities and the scheme explicitly requires an explanation of each. Unequal point values are not bound to individual qualities.')
split(10,1,'c',['woman-description','roman-portrait'],point_marks=[8,7],reason='Two separate requests, description and Roman portrait characteristics, followed by two scheme points 8+7. First-reader boundary interpretation; the scheme does not explicitly bind a point to each request. Independent review required; no named mark allocation made.')
continuations={'T1 Q(ii)':[5],'T2 Q(ii)(a)':[9],'T4 Q(ii)(a)':[14],'T4 Q(iii)':[15],'T6 Q(iii)(a)':[19],'T7 Q(iii)(a)':[22],'T8 Q(iv)(c)':[25],'T9 Q(ii)(a)':[26],'T10 Q(iii)(b)':[29]}
figures={(8,1):([1],['A']),(8,2):([1],['B']),(8,3):([2],['C']),(8,4):([3],['D']),(10,1):([4],['E','F']),(10,2):([5],['G']),(10,3):([5],['H']),(10,4):([6],['I','J'])}
for row in asks:
    source_address=address(row['topic'],row['question'],row['sourcePart'])
    if source_address in continuations:row['schemeContinuationPages']=continuations[source_address]
    pair=figures.get((row['topic'],row['question']))
    if pair:row['paperXPages'],row['paperXFigures']=pair
assert len(printed)==104 and len(asks)==113
assert len({r['address'] for r in asks})==113
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert list(counts.values())==[9,10,8,8,11,11,11,16,14,15]
ledger=dict(sitting='2021-ol',readAt=datetime.now(timezone.utc).isoformat(),method='Independent visual paper reading and complete scheme-text cross-check, saved before existing-reader output',paperStructure='Ten topics, four 50-mark questions per topic; candidates answer four with one per group, for 200. Total offered across every alternative is 2000.',printedPartsCount=104,asksCounted=113,newCardsAuthored=0,questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,33)),individualQuestionRendersInspected=list(range(2,9)),individualWrittenSchemeRendersInspected=[14,16,20,23,24,25,26,27,28,29],individualIllustrationRendersInspected=list(range(1,7)),inspectionNote='Full paper/scheme text and every overview inspected. All question-bearing paper pages and all six illustrated Paper X pages inspected individually; its pages 7–8 explicitly have no examination material. Selected scheme renders check response boundaries and the printed mark conflict. First reading, not independent second review.',sharedMarkingGroups=groups,printedMarkConflicts=[dict(address='T8 Q(i)(c)',paperPage=6,schemePage=23,paperMarks=20,schemeMarks=20,schemePointMarks=[7,6,6],schemePointMarksSum=19,note='Both source totals print twenty, while the three scheme point values sum to nineteen. Preserve both; do not silently correct the source.')],markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n')
note=HERE/'READING.md'
assert note.exists()
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256(note.read_bytes()).hexdigest(),asks=113,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2021-ol'
evidence=HERE/'source-images';evidence.mkdir()
for name in ['paper-03.png','paper-04.png','paper-06.png','paper-07.png','paper-08.png','scheme-14.png','scheme-16.png','scheme-20.png','scheme-23.png','scheme-25.png','scheme-26.png','scheme-27.png','illustrations-04.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps({'printedParts':104,'asks':113,'byTopic':counts,'readerRunYet':False}))
