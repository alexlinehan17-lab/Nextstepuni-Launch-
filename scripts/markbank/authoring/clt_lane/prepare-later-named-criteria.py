"""Light source preparation. Candidates only; no authored/deck write."""
import copy
import hashlib
import json
import re
from pathlib import Path
import pymupdf

lane = Path(__file__).parent
out = lane / 'remaining-reviewed-preview'
criteria_ids = ['engagement', 'development', 'overall-evaluation']
labels = ['Engagement', 'Development', 'Overall Evaluation']
# Cell borders read from each PDF's original ruled table and checked against
# the seven viewed page captures. Keep the 2018 misplaced words literally.
tables = {
    '2018-hl': (36, [197.2, 290.5, 410.2, 497.0], [259.9, 377.6, 495.4, 656.3]),
    '2017-hl': (34, [164.7, 256.7, 429.0, 479.5], [123.5, 260.0, 410.9, 535.1]),
    '2015-hl': (21, [204.3, 306.0, 441.2, 482.8], [148.7, 245.8, 342.9, 480.5]),
    '2015-ol': (20, [168.7, 270.4, 405.6, 447.2], [190.2, 287.3, 384.4, 522.0]),
    '2014-hl': (29, [164.7, 257.1, 430.2, 481.2], [122.1, 258.5, 409.2, 533.1]),
}
evidence = []
by_tag = {}
for tag in ['2018-hl','2017-hl','2016-hl','2015-hl','2015-ol','2014-hl']:
    source = Path(f'examiner-reports/classical-studies/schemes/{tag}.pdf')
    page = pymupdf.open(source)[2]
    text = ' '.join(page.get_text().split())
    sentence = re.search(r'Examiners will make use of the full range of marks[^.]*\.',text)
    assert sentence, tag
    evidence.append({'sitting':tag,'file':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
                     'page':3,'fullRangeInstruction':sentence[0]})
for tag, (number, xs, ys) in tables.items():
    source = Path(f'examiner-reports/classical-studies/schemes/{tag}.pdf')
    page = pymupdf.open(source)[number-1]
    entry = {'sitting': tag, 'file': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
             'page': number, 'visuallyReviewed': True, 'criteria': []}
    for i, cid in enumerate(criteria_ids):
        cells = []
        for j in range(3):
            # The 2015 Times glyph boxes overlap their cell border even though
            # the visible text does not. Inset the selection vertically to
            # avoid including the neighbouring row's first/last glyph line.
            inset = 3 if tag.startswith('2015-') else 0
            box = [xs[j], ys[i]+inset, xs[j+1]-.3, ys[i+1]-.3-inset]
            text = ' '.join(page.get_textbox(pymupdf.Rect(box)).split())
            assert text, (tag, cid, box)
            cells.append({'box': box, 'text': text})
        assert cells[2]['text'] == ['40%','40%','20%'][i], (tag,cid,cells)
        if tag != '2018-hl':
            assert cells[0]['text'] == ['Engagement with the question',
                'The extent to which ideas are developed','The overall quality of the answer'][i], (tag,cid,cells)
        entry['criteria'].append({'criterionId': cid, 'cells': cells})
    evidence.append(entry)
    by_tag[tag] = entry

# These original tables do not define contiguous bands for every integer.
# Preserve the printed anchors as evidence; never interpolate missing bands.
for tag, number, box in [('2017-hl',34,[71,684,534,767]), ('2016-hl',31,[71,505,524,624]),
                         ('2014-hl',29,[71,677,535,756])]:
    source = Path(f'examiner-reports/classical-studies/schemes/{tag}.pdf')
    page = pymupdf.open(source)[number-1]
    entry = {'sitting': tag, 'file': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
             'page': number, 'visuallyReviewed': True, 'printedAnchorTable': {
                 'box': box, 'text': page.get_textbox(pymupdf.Rect(box)).strip()},
             'reviewNote': 'Keep the actual A–E anchors; no missing ranges or scale for another maximum are inferred.'}
    if tag == '2016-hl':
        entry['reviewNote'] += ' This appendix prints no qualitative criterion descriptions. Do not copy another year.'
    evidence.append(entry)

all_cards = {}
for report in json.loads((out / 'report.json').read_text()):
    all_cards.update({c['id']:c for c in json.loads((out / f"{report['sitting']}-cards.json").read_text())})
inventory = json.loads((out / 'named-criteria-inventory.json').read_text())
drafts = []
decisions = []
for item in inventory:
    card = copy.deepcopy(all_cards[item['id']])
    tag = re.match(r'^clas-(\d+-[ho]l)-', card['id'])[1]
    patterns = [r'Engagement\s*[,;:\-–]?\s*(\d+)', r'Development\s*[,;:\-–]?\s*(\d+)',
                r'Overall\s+Evaluation\s*[,;:\-–]?\s*(\d+)']
    maxima = [int(re.search(p,card['notes'],re.I)[1]) for p in patterns]
    assert sum(maxima) == card['totalMarks'], card['id']
    original_rows = card.pop('rows')
    guidance = '\n\n'.join(r['verbatim'] for r in original_rows)
    card.pop('tariffModel')
    card.pop('answerPresentation', None)
    card['kind'] = 'rubric'
    # 2017/2014 appendix captions specify 50-mark questions. Keep narrower
    # questions' own named criteria, without borrowing their descriptions.
    applicable = tag in by_tag and (tag not in ['2017-hl','2014-hl'] or card['totalMarks'] == 50)
    criterion_guidance = [[c['text'] for c in r['cells']] for r in by_tag[tag]['criteria']] if applicable else [[],[],[]]
    card['rubric'] = {'system':'language-writing', 'taskRequirements':[guidance],
                     'criteria':[{'id':cid,'label':label,'maxMarks':maximum,
                                  'permittedMarks':list(range(maximum+1)), 'guidance':criterion_guidance[i]}
                                 for i,(cid,label,maximum) in enumerate(zip(criteria_ids,labels,maxima))],
                     'markingGuideNote':'Assess the complete response using the marking scheme’s named criteria.'}
    card['notes'] += ' Prepared candidate only; appendix anchors and source-gate acceptance remain pending.'
    decisions.append({'id':card['id'], 'maxima':maxima, 'appendixDescriptionsIncluded':applicable,
                      'sourceGateAccepted':False, 'visualAccepted':False,
                      'printedAnchorTableReviewRequired':tag in ['2017-hl','2016-hl','2014-hl'],
                      'sourceTableTypoRetained':tag=='2018-hl'})
    drafts.append(card)
assert len(drafts) == 82 and len({c['id'] for c in drafts}) == 82
(out / 'named-criteria-source-evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
(out / 'named-criteria-candidates.json').write_text(json.dumps(drafts,ensure_ascii=False,indent=2)+'\n')
(out / 'named-criteria-preparation.json').write_text(json.dumps({'prepared':len(drafts),
    'authoredWritten':False, 'releaseReady':False, 'decisions':decisions},ensure_ascii=False,indent=2)+'\n')
for e in evidence:
    print(e['sitting'], e['page'], 'source evidence saved')
print('Prepared 82 named-criterion candidates; shared source acceptance and anchor-table decisions pending.')
