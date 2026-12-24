"""Save exact source discrepancies and boundary decisions before authoring."""
import json
from pathlib import Path
lane = Path(__file__).parent
out = lane / 'remaining-reviewed-preview'
cards = {}
for tag in ['2016-ol','2015-hl','2013-ol']:
    cards.update({c['id']:c for c in json.loads((out/f'{tag}-cards.json').read_text())})
cases = [
    {'id':'clas-2016-ol-t6ia', 'kind':'wording-note',
     'paperQuote':'Odysseus', 'schemeQuote':'Poseidon is an enemy of Oedipus',
     'contextNote':'The paper asks about Odysseus. The marking scheme’s opening sentence says “Poseidon is an enemy of Oedipus”; the rest of the answer refers to Odysseus.',
     'why':'Preserve the printed name error and the actual Odyssey explanation. No award changes.'},
    {'id':'clas-2016-ol-t7ivb', 'kind':'source-conflict',
     'paperQuote':'Summarise your chosen poem.',
     'schemeQuote':'the candidate’s explanation of whether or not he/she enjoyed it',
     'contextNote':'Unscored practice: The paper asks “Summarise your chosen poem.” The marking scheme instead refers to “the candidate’s explanation of whether or not he/she enjoyed it”.',
     'why':'The scheme assesses an enjoyment explanation, while the paper requests a summary. Do not score the different task.'},
    {'id':'clas-2015-hl-t10ivc', 'kind':'wording-note',
     'paperQuote':'Describe one difference', 'schemeQuote':'Two points (5,5) (10 marks)',
     'contextNote':'The paper asks you to “Describe one difference”; the marking scheme prints “Two points (5,5) (10 marks)”.',
     'why':'Keep both instructions. Two points need not mean two differences; do not rewrite the question.'},
]
for case in cases:
    c=cards[case['id']]
    text='\n\n'.join(r['verbatim'] for r in c['rows'])
    assert case['paperQuote'] in c['questionText']
    assert case['schemeQuote'] in text
    case.update({'questionText':c['questionText'],'completeGuidance':text,
                 'appliedToAuthored':False, 'visualAccepted':False})
c=cards['clas-2013-ol-t2iv']
text='\n\n'.join(r['verbatim'] for r in c['rows'])
extra=next(p for p in text.split('\n\n') if p.startswith('Bessus was '))
assert text.count(extra)==1 and 'Bessus' not in c['questionText']
assert all(name in c['questionText'] for name in ['Olympias','Roxane','Parmenio'])
cases.append({'id':c['id'],'kind':'extra-source-answer','questionText':c['questionText'],
              'completeGuidance':text,'omitSourceParagraph':extra,
              'retainNamedChoices':['Olympias','Roxane','Parmenio'],
              'why':'The printed question offers only these three people; the scheme adds Bessus, who is not an available choice. Keep the three requested source answers and their printed choose-two contract.',
              'appliedToAuthored':False,'visualAccepted':False})
(out/'source-clarification-candidates.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
print('Saved four exact source clarification/boundary decisions; no authored card changed.')
