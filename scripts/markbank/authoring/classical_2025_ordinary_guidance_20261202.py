#!/usr/bin/env python3
"""Append fourteen independently source-checked 2025 Ordinary tasks."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
import fitz
from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = '2cd2aaa34c788a72058ec6c08b46c3bfccd5febf'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-2025-ordinary-guidance-20261202'
SOURCE = REVIEW.parent / 'classical-studies-20261130/2025-ol'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'

def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)

def norm(text):
    return ' '.join(text.split())

def clean(text):
    return re.sub(r'\n\s*\d+\s*$', '', text).strip()

def part(text, label):
    match = re.search(r'(?m)^\s*\(' + label + r'\)\s+', text)
    assert match, (label, text)
    return clean(re.split(r'(?m)^\s*\([a-d]\)\s+', text[match.end():], maxsplit=1)[0])

def blocks(text):
    """Keep bullets and bands as semantic blocks; join only PDF line wrapping."""
    text = clean(text)
    text = re.sub(r'(?m)^\s*(?=•|(?:\d+(?:-\d+)?(?: marks?)?:))', '\n\n', text)
    return '\n\n'.join(norm(p) for p in re.split(r'\n\s*\n', text) if norm(p))

def build():
    sources = json.loads((SOURCE / 'sources.json').read_text())
    for filename in ['sources.json', 'paper-pages.json', 'scheme-pages.json', 'reading.json']:
        assert (SOURCE / filename).read_text() == old(str((SOURCE / filename).relative_to(ROOT)))
    for source in sources:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    for filename, imagekey in [('full-pages.json', 'imagePath'), ('regions.json', 'reviewPath')]:
        for item in json.loads((REVIEW / filename).read_text()):
            assert item['visuallyChecked'] is True
            assert hashlib.sha256((ROOT / item['sourcePath']).read_bytes()).hexdigest() == item['sourceSha256']
            assert hashlib.sha256((ROOT / item[imagekey]).read_bytes()).hexdigest() == item['imageSha256']
    regions = {r['key']: r for r in json.loads((REVIEW / 'regions.json').read_text())}
    paper = json.loads((SOURCE / 'paper-pages.json').read_text())
    scheme = json.loads((SOURCE / 'scheme-pages.json').read_text())
    zero = norm(scheme[5]['text'].split('General Information:', 1)[1].split('Section A:', 1)[0]).removeprefix('- ')
    assert zero == '0 marks given if an answer is not attempted or not valid according to marking scheme.'
    bodies = {n: paper[p-1]['text'].split('Leaving Certificate Examination', 1)[0].split('(30 marks)', 1)[-1].strip()
              for n, p in [(1, 3), (2, 4), (7, 9), (10, 12)]}
    stems = {n: norm(re.split(r'(?m)^\s*\(a\)\s+', bodies[n], maxsplit=1)[0]) for n in bodies}
    prefix, quote = stems[7].split('It is the life', 1)
    stems[7] = prefix.strip() + '\n\nIt is the life' + quote
    lead, a = stems[10].split('Extract A: Euripides’ Medea', 1)
    a, b = a.split('Extract B: Sophocles’ Philoctetes', 1)
    stems[10] = '\n\n'.join([lead.strip(), 'Extract A: Euripides’ Medea ☐', a.strip(), 'Extract B: Sophocles’ Philoctetes ☐', b.strip()])
    assert stems[10].endswith('Say something to me.') and 'Horace' not in stems[10]

    figures = json.loads(old(FIGURES))
    for key in ['image-a', 'images-b-c']:
        r = regions[key]
        data = (ROOT / 'public' / r['src'].lstrip('/')).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r['imageSha256']
        figures['classical-studies-2025-ol-guidance-' + key] = {
            **{k: r[k] for k in ['src', 'alt', 'attribution']}, 'md5': hashlib.md5(data).hexdigest()}

    def scalar(entry, marks, allowed):
        text = blocks(entry)
        descriptor, *guidance = text.split('\n\n')
        descriptor = re.sub(r'^' + str(marks) + r' marks\s*[:,]?\s*', '', descriptor)
        return [{'id': 'response', 'kind': 'criterion', 'verbatim': descriptor,
                 'marks': marks, 'permittedMarks': allowed, 'contextNote': '\n\n'.join([*guidance, zero])}]

    def essay_rows(page, development, quality):
        devlabel = 'Development of material required to fully answer the question'
        quallabel = 'Overall quality of the answer'
        assert f'{devlabel} ({development} marks)' in norm(page)
        assert f'{quallabel} ({quality} marks)' in norm(page)
        dev = page.split(f'Development of Material ({development} marks)', 1)[1].split(f'Overall Quality ({quality} marks)', 1)[0]
        qual = page.split(f'Overall Quality ({quality} marks)', 1)[1]
        allowed = sorted({a+b for a in [0,4,7,10] for b in [0,4,7,10]}) if development == 20 else list(range(31))
        rows = [
            {'id': 'development', 'kind': 'criterion', 'verbatim': devlabel, 'marks': development,
             'permittedMarks': allowed, 'contextNote': blocks(dev) + '\n\n' + zero},
            {'id': 'quality', 'kind': 'criterion', 'verbatim': quallabel, 'marks': quality,
             'permittedMarks': list(range(quality+1)), 'contextNote': blocks(qual) + '\n\n' + zero},
        ]
        if development == 20:
            assert '10 marks for each unit of development' in norm(dev)
            rows[0]['parts'] = [{'id': f'unit-{i}', 'verbatim': f'Unit of development {i}', 'marks': 10,
                                 'permittedMarks': [0,4,7,10]} for i in [1,2]]
        else:
            assert 'Indicative structure of units: (15 + 15), (10+10+10), (8+8+7+7)' in norm(dev)
        return rows

    # Read each right-hand table cell independently: PDF text ordering otherwise
    # interleaves its left-hand band label inside the four descriptor sentences.
    scheme_path = next(s['path'] for s in sources if s['role'] == 'scheme')
    table_page = fitz.open(ROOT / scheme_path)[13]
    bands = []
    for limits, label, top, bottom in [('41-50', 'Very Good/Full', .148, .237), ('31-40', 'Good/Partial', .237, .324),
                                      ('21-30', 'Basic', .324, .413), ('1-20', 'Very Basic', .413, .500)]:
        text = norm(table_page.get_text(clip=fitz.Rect(.245*table_page.rect.width, top*table_page.rect.height,
                                                      .955*table_page.rect.width, bottom*table_page.rect.height)))
        assert text.startswith('Demonstrates ') and text.count('.') == 4, (limits, text)
        bands.append({'marks': limits, 'label': label, 'descriptor': text})
    overall = 'Guidance for the combined total: 50 marks across development and quality.\n\nDescriptors for overall marks awarded to Questions 12-16\n\n'
    overall += '\n\n'.join(f"{b['marks']} marks: {b['label']}\n{b['descriptor']}" for b in bands)

    cards, records = [], []
    filings = json.loads(old(FILINGS))
    def add(key, address, question, marks, topic, headings, rows, readerkeys, stem=None, figure=None, section='A', source_note=''):
        # A bare "banded" descriptor belongs to the allocation column.
        # Show the band descriptions as the answer and the zero rule once.
        if key in {'q2c', 'q7c', 'q11a-explanation'}:
            row, = rows
            assert row['verbatim'].endswith('banded')
            guidance, rule = row['contextNote'].rsplit('\n\n', 1)
            assert rule == zero and guidance
            row.update(verbatim=guidance.replace('\n\n', '\n'), contextNote=rule)
        rs = [regions[k] for k in readerkeys]
        card = {'id': 'clas-2025-ol-' + key, 'subjectId': 'classical-studies', 'level': 'ordinary', 'year': 2025,
                'section': section, 'topicId': 'classical-studies-' + topic, 'conceptId': concept_for(question),
                'questionRef': '2025 OL ' + address, 'questionText': question, 'tariffModel': {'kind': 'fixed'},
                'totalMarks': marks, 'coversAsks': 1, 'rows': rows}
        if stem: card['stem'] = stem
        if figure: card.update(questionFigureKey='classical-studies-2025-ol-guidance-' + figure, questionFigureIncludesPrompt=False)
        label = {'image-a':'Image A', 'images-b-c':'Images B and C'}.get(figure, 'PRINTED EXTRACT' if key.startswith('q11a-') else 'PRINTED QUESTION')
        card['sourceMaterial'] = {'kind': 'source-illustration' if figure else 'source-question', 'label': label,
            'title': label.title(), 'pages': list(dict.fromkeys(r['pdfPage'] for r in rs)),
            'regions': ([{'p':r['pdfPage'],'r':r['region']} for r in rs] if len(set(r['pdfPage'] for r in rs)) < len(rs) else [r['region'] for r in rs]),
            'sourceFileid': 'LC008GLP004BV' if figure else 'LC008GLP000EV',
            'attribution': 'SEC Leaving Certificate Classical Studies 2025 Ordinary Level' + (', Paper X' if figure else '') + ' — © State Examinations Commission.',
            'presentationNote': 'The original printed source required for this question.'}
        cards.append(card)
        heading_ids = ['classical-studies-ordinary-' + h for h in headings]
        filings['asks'][card['id']] = [heading_ids, 'x']
        records.append({'id': card['id'], 'questionText': question, 'completeStem': stem, 'headings': heading_ids,
            'assessmentRows': rows, 'readerRegionKeys': readerkeys, 'section11': 'Only the own task, plus necessary shared source context; no adjacent separately assessed ask.',
            'selectionAnalysis': 'Printed internal choices stay together; open facts, examples, works and and/or do not expand into combinations.', 'sourceNote': source_note})

    s1 = scheme[5]['text'].split('1.',1)[1].split('2.',1)[0]
    s2 = scheme[5]['text'].split('2.',1)[1]
    fact_entry = norm(part(s1, 'b'))
    assert fact_entry == '12 marks, 4 marks each, any valid facts about Zeus.'
    facts = [{'id':'facts','kind':'criterion','verbatim':'any valid facts about Zeus.','marks':12,
              'permittedMarks':[0,4,8,12], 'contextNote':fact_entry+'\n'+zero,
              'parts':[{'id':f'fact-{i}','verbatim':f'Fact {i}','marks':4,'permittedMarks':[0,4]} for i in [1,2,3]]}]
    add('q1b','Q1(b)',norm(part(bodies[1],'b')),12,'3-0',['mythology'],facts,['image-a'],
        stems[1]+'\n\nEarlier information categories: Greek Name, Roman Name, Symbol.', 'image-a',
        source_note='The earlier grid category labels supply neutral context for “other”; its ask and answers are not imported. Three facts,4each; no model facts are printed or invented.')
    add('q1c','Q1(c)',norm(part(bodies[1],'c')),12,'3-0',['mythology'],scalar(part(s1,'c'),12,[0,6,10,12]),['image-a'],stems[1],'image-a')
    for key,label,marks,steps in [('q2b','b',12,[0,6,10,12]),('q2c','c',10,[0,5,10])]:
        question = norm(part(bodies[2],label))
        if label == 'b': question = question.replace(' Chosen Image:', '\n\nChosen Image:')
        add(key,f'Q2({label})',question,marks,'3-1',['temples'],scalar(part(s2,label),marks,steps),['images-b-c'],stems[2],'images-b-c')
    add('q7c','Q7(c)',norm(part(bodies[7],'c')),10,'2-2',['power-and-identity'],
        scalar(part(scheme[8]['text'].split('7. 30 marks',1)[1],'c'),10,[0,6,10]),['q7c-question'],stems[7])
    add('q10b','Q10(b)',norm(part(bodies[10],'b')),8,'1-2',['greek-drama'],
        scalar(part(scheme[10]['text'].split('10. 30 marks',1)[1],'b'),8,[0,4,8]),['q10-passages','q10b-question'],stems[10])

    p11 = paper[13]['text'].split('Leaving Certificate Examination',1)[0]
    quote = p11.split('Read the following extract',1)[1].split('(a)',1)[0].strip()
    quote = 'Read the following extract ' + '\n'.join(line.strip() for line in quote.splitlines())
    assert quote.startswith('Read the following extract from Horace’s Odes 3.29.')
    assert 'can fill the sky with dark cloud.' in quote
    prompt = part(p11,'a').split('Lines:',1)[0]
    lines, tail = prompt.split('Explain your answer.',1)
    topics = [norm(x) for x in tail.split('') if norm(x)]
    assert topics == ['divine will and fate','human decision and responsibility']
    lines_question = norm(lines) + '\n\n' + '\n'.join('• '+t for t in topics)
    s11 = part(scheme[11]['text'],'a')
    assert norm(s11).startswith('20 marks: 5 marks for any valid lines + 15 marks for explanation, banded')
    add('q11a-lines','Q11(a) Lines',lines_question,5,'3-3',['philosophy'],
        [{'id':'lines','kind':'criterion','verbatim':'any valid lines','marks':5,'permittedMarks':[0,5],
          'contextNote':'5 marks for any valid lines\n'+zero}],['q11-quote'],quote,section='B',
        source_note='Own5-mark lines task, exact question minus separately marked explanation. Both topic alternatives and all10poem lines retained; no model quotation invented. Reader shows complete original poem only.')
    explanation = s11.split('+',1)[1]
    add('q11a-explanation','Q11(a) Explanation','Explain your answer.',15,'3-3',['philosophy'],
        scalar(explanation,15,[0,5,10,15]),['q11-quote'],
        quote+'\n\nThe chosen lines describe Horace’s views on one of the following points:\n'+'\n'.join('• '+t for t in topics),section='B',
        source_note='Own15-mark explanation task. Neutral dependency context names the chosen lines/topic, with the full original poem; the separate5-mark line-selection ask is omitted.')
    raw = part(paper[14]['text'].split('Optional Planning Space:',1)[0],'b')
    sections = re.split(r'\((i{1,3})\)\s+',raw)
    assert len(sections)==7
    question = norm(sections[0])
    for i in [1,3,5]:
        body = re.sub(r'\s+OR\s*$', '',sections[i+1]).strip()
        question += '\n\n'+('OR\n\n' if i>1 else '')+f'({sections[i]}) '+norm(body)
    add('q11b','Q11(b)',question,30,'3-3',['philosophy'],essay_rows(scheme[11]['text'],20,10),['q11b-question'],section='B',
        source_note='One choose-one task, three philosophy prompts, same20+10guide. Two development units follow the printed20total/10each. No imported2026qualifiers.')
    essay_specs = {12:('1-0',['greek-drama','roman-spectacle']),
                   13:('3-0',['funerary-practices','greek-drama','mythology','philosophy','power-and-identity','roman-spectacle','temples','world-of-heroes']),
                   14:('0-0',['world-of-heroes']),15:('2-3',['power-and-identity']),16:('1-2',['greek-drama'])}
    for q,(topic,headings) in essay_specs.items():
        text = re.split(rf'Question {q}\s+\(50 marks\)',paper[16]['text'],maxsplit=1)[1]
        question = norm(re.split(r'\n\s*OR\s*\n|Leaving Certificate',text,maxsplit=1)[0])
        rows = essay_rows(scheme[12]['text'],30,20)
        rows[1]['contextNote'] += '\n\n'+overall
        add(f'q{q}',f'Q{q}',question,50,topic,headings,rows,[f'q{q}-question'],section='B',
            source_note='Own numbered alternative, flexible30development+20quality. Full four-band overall50guide retained as explicitly combined-total guidance, without another scored row. Canonical existing headings match the crosswalk and the paper’s scope.')
    additional = {'clas-2025-ol-q12': ['classical-studies-1-3'], 'clas-2025-ol-q13': ['classical-studies-0-0', 'classical-studies-1-0', 'classical-studies-1-3', 'classical-studies-2-0', 'classical-studies-3-1', 'classical-studies-3-2', 'classical-studies-3-3']}
    for card, record in zip(cards, records):
        if card['id'] in additional:
            card['additionalTopicIds'] = additional[card['id']]
            record['additionalTopicIds'] = additional[card['id']]
    assert len(cards)==14 and sum(c['totalMarks'] for c in cards)==364
    return cards,figures,filings,{'base':BASE,'sources':sources,'cards':records,'overallBands':bands,
        'preservation':'Every553prior object/identity/join retained. Existing2025composites and conditional allocations are separate repair scope, not duplicated or recertified.',
        'generalZero':zero,'wholeQuestionGuidance':'2025OL PDF14 belongs to whole50, never an additional criterion or20-mark quality scale.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');args=p.parse_args()
    cards,figures,filings,record=build();original=old(MANIFEST);before=json.loads(original)
    assert len(before)==553 and not ({c['id'] for c in before}&{c['id'] for c in cards})
    if args.write:
        for path,after in [(MANIFEST,before+cards),(FIGURES,figures),(FILINGS,filings)]:
            assert json.loads((ROOT/path).read_text()) in [json.loads(old(path)),after],path
        suffix=json.dumps(cards,ensure_ascii=False,indent=2)[1:-1].strip('\n')
        (ROOT/MANIFEST).write_text(original.rstrip()[:-1].rstrip()+',\n'+suffix+'\n]\n')
        (ROOT/FIGURES).write_text(json.dumps(figures,ensure_ascii=False,indent=2)+'\n')
        (ROOT/FILINGS).write_text(json.dumps(filings,ensure_ascii=False,separators=(',',':'))+'\n')
        (REVIEW/'cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
        (REVIEW/'source-records.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    for path,after in [(MANIFEST,before+cards),(FIGURES,figures),(FILINGS,filings)]:assert json.loads((ROOT/path).read_text())==after
    print('Fourteen 2025 Ordinary tasks /364marks; all553prior full authored objects and joins unchanged.')

if __name__=='__main__':main()
