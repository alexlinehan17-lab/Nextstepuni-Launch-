"""Encode the completed manual 2020 Higher reading before cl_paper runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil

HERE = Path(__file__).resolve().parent
assert not (HERE / 'existing-reader.json').exists()
assert not (HERE / 'reading.json').exists()
# Printed part marks and corresponding scheme PDF starting pages, transcribed
# from the paper and complete scheme, not generated from the existing reader.
topics = {
 1: [([20,20,10],[4,5,6]),([35,15],[6,6]),([50],[6]),([30,20],[7,7])],
 2: [([15,25,10],[8,8,9]),([10,30,10],[9,9,9]),([30,5,15],[10,10,10]),([50],[10])],
 3: [([25,15,10],[12,12,12]),([50],[12]),([20,30],[13,13]),([35,15],[14,14])],
 4: [([40,10],[15,15]),([30,20],[15,15]),([15,35],[16,16]),([50],[17])],
 5: [([30,20],[18,18]),([50],[18]),([40,10],[19,20]),([50],[20])],
 6: [([35,15],[20,21]),([50],[21]),([35,15],[22,23]),([50],[23])],
 7: [([30,20],[23,24]),([50],[24]),([50],[25]),([25,25],[26,26])],
 8: [([10,20,20],[26,26,27]),([10,30,10],[27,27,27]),([10,10,10,20],[27,28,28,28]),([5,5,25,15],[28,28,28,29])],
 9: [([30,20],[29,29]),([50],[30]),([25,15,10],[30,31,31]),([30,10,10],[31,31,32])],
 10:[([15,30,5],[32,32,32]),([5,25,10,10],[33,33,33,33]),([15,25,10],[33,33,34]),([20,15,15],[34,34,34])],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:6,9:7,10:8}
romans = ['i','ii','iii','iv']
printed, asks, groups, totals = [], [], [], []
def address(topic, question, part):
    return f'T{topic} Q({romans[question-1]})' + (f'({part})' if part != 'whole' else '')
for topic, questions in topics.items():
    for question, (marks, pages) in enumerate(questions, 1):
        assert sum(marks) == 50
        totals.append(dict(topic=topic, question=question, expectedMarks=50, paperPage=paper_pages[topic]))
        for i, (mark, scheme) in enumerate(zip(marks, pages)):
            part = 'whole' if len(marks)==1 else chr(ord('a')+i)
            row = dict(address=address(topic,question,part), topic=topic, question=question, questionLabel=romans[question-1], sourcePart=part, paperPage=paper_pages[topic], schemePage=scheme, marks=mark)
            printed.append(row)
            asks.append(dict(row, part=part))
def split(topic, question, part, suffixes, *, point_marks=None, each=None, reason):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address']==original)
    old = asks[i]
    rows = [dict(old,address=address(topic,question,part+'-'+suffix),part=part+'-'+suffix,marks=each) for suffix in suffixes]
    if each is None:
        assert sum(point_marks)==old['marks']
        groups.append(dict(id=original,topic=topic,question=question,paperPage=old['paperPage'],schemePage=old['schemePage'],totalMarks=old['marks'],addresses=[r['address'] for r in rows],unassignedPointMarks=point_marks,reason=reason))
        for row in rows: row['sharedMarkingGroup']=original
    else:
        assert each*len(rows)==old['marks']
        for row in rows: row['allocationInterpretation']=reason
    asks[i:i+1]=rows
split(2,1,'a',['alexander','darius'],point_marks=[8,7],reason='Scheme explicitly requires a coherent description of each leader\'s preparations with 8+7; unequal values remain unassigned to either named leader.')
split(8,1,'a',['type','use'],each=5,reason='Paper asks separately for vase type and use; scheme gives two points at 5+5.')
split(8,2,'a',['building','location'],each=5,reason='Paper asks separately for building identity and location; scheme gives two points at 5+5.')
split(8,3,'c',['d','e'],each=5,reason='Paper asks for the era of each specified sculpture; scheme gives two points at 5+5.')
split(10,1,'a',['bb','c','g','f','n'],each=3,reason='Five fixed plan labels, with explicit five times three marks in the scheme.')
continuations={'T1 Q(i)(a)':[5],'T1 Q(iii)':[7],'T1 Q(iv)(b)':[8],'T2 Q(i)(b)':[9],'T2 Q(iv)':[11],'T3 Q(ii)':[13],'T3 Q(iii)(b)':[14],'T4 Q(ii)(b)':[16],'T5 Q(ii)':[19],'T6 Q(i)(a)':[21],'T6 Q(ii)':[22],'T7 Q(i)(a)':[24],'T7 Q(ii)':[25],'T8 Q(i)(b)':[27],'T8 Q(iv)(c)':[29],'T9 Q(iii)(a)':[31],'T9 Q(iv)(b)':[32],'T10 Q(iii)(b)':[34],'T10 Q(iv)(c)':[35]}
figures={(8,1):([1],['A']),(8,2):([2],['B','C']),(8,3):([3],['D','E']),(8,4):([4],['F']),(10,1):([5],['G']),(10,2):([6],['H']),(10,3):([6],['I']),(10,4):([7],['J','K'])}
for row in asks:
    source_address=address(row['topic'],row['question'],row['sourcePart'])
    if source_address in continuations: row['schemeContinuationPages']=continuations[source_address]
    pair=figures.get((row['topic'],row['question']))
    if pair: row['paperXPages'],row['paperXFigures']=pair
assert len(printed)==87 and len(asks)==95
assert len({a['address'] for a in asks})==95
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert list(counts.values())==[8,11,8,7,6,6,6,17,9,17]
ledger=dict(sitting='2020-hl',readAt=datetime.now(timezone.utc).isoformat(),method='Independent visual paper reading and complete scheme-text cross-check, saved before existing-reader output',paperStructure='Ten topics, four 50-mark questions per topic; candidates answer six from four topics with one topic per group, for 300. Total offered across every alternative is 2000.',printedPartsCount=87,asksCounted=95,newCardsAuthored=0,questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,39)),individualQuestionRendersInspected=list(range(2,9)),individualWrittenSchemeRendersInspected=[8,13,26,27,28,32,34,36,37],individualIllustrationRendersInspected=list(range(1,8)),inspectionNote='Full paper/scheme text and every overview inspected. All question-bearing pages and seven illustrated Paper X pages inspected individually. Paper X page 8 has no examination material. Scheme Appendix 1 pages 36-37 inspected; page 38 is the back cover. First reading, not independent second review.',sharedMarkingGroups=groups,printedMarkConflicts=[dict(address='T3 Q(iii)(a)',paperPage=3,schemePage=13,paperMarks=20,schemeMarks=20,schemePointMarks=[7,6,6],schemePointMarksSum=19,note='Both totals print twenty; scheme components add to nineteen. Preserve both.'),dict(address='T10 Q(iii)(c)',paperPage=8,schemePage=34,paperMarks=10,schemeMarks=5,note='The paper prints ten and the scheme one point at five with a five-mark total. Paper question total is fifty, scheme part totals forty-five. No live-mark decision made.')],sourceWordingDiscrepancies=[dict(address='T8 Q(ii)(b)/(c)',schemePage=27,note='The design answer says white marble figures on black marble; the materials answer says black marble figures on Eleusinian limestone. Preserve both for section 10f context.'),dict(address='T6 Q(iv)',schemePage=23,note='Extra (i) marker in scheme; the paper prints one unlettered comparison.')],markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n')
note=HERE/'READING.md'
assert note.exists()
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256(note.read_bytes()).hexdigest(),asks=95,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2020-hl'
evidence=HERE/'source-images'; evidence.mkdir()
for name in ['paper-02.png','paper-03.png','paper-06.png','paper-08.png','scheme-08.png','scheme-13.png','scheme-26.png','scheme-27.png','scheme-28.png','scheme-32.png','scheme-34.png','scheme-36.png','scheme-37.png','illustrations-05.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=87,asks=95,byTopic=counts,readerRunYet=False)))
