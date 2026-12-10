#!/usr/bin/env python3
"""Freeze Ordinary Topics5–7 from originals; no app imports or control decisions."""
import datetime
import hashlib
import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()


def load(name):
    result = []
    for page, body in enumerate((root / name).read_text().split('\f'), 1):
        blank = False
        for line in body.splitlines():
            if not line.strip():
                blank = True
                continue
            if re.match(r'^\s*GROUP\s+[IVX]+:\s*Topics', line) or re.fullmatch(r'\s*(?:\d+|Page \d+ of \d+)\s*', line):
                continue
            result.append({'page': page, 'text': line.strip(), 'blankBefore': blank and bool(result) and result[-1]['page'] == page})
            blank = False
    return result


def section(lines, topic):
    starts = [(i, int(m[1])) for i, line in enumerate(lines)
              if (m := re.match(r'^Topic\s+(\d+)[.:]', line['text']))]
    start, = [i for i, number in starts if number == topic]
    end = next((i for i, _ in starts if i > start), len(lines))
    return lines[start + 1:end]


def groups(lines, pattern):
    starts = [(i, m) for i, line in enumerate(lines) if (m := re.match(pattern, line['text']))]
    return [(m[1], lines[i:starts[n + 1][0] if n + 1 < len(starts) else len(lines)])
            for n, (i, m) in enumerate(starts)]


def strip_leading(lines, pattern):
    lines = [dict(line) for line in lines]
    lines[0]['text'] = re.sub(pattern, '', lines[0]['text'], count=1).strip()
    return [line for line in lines if line['text']]


def block(lines):
    text = ''.join(('\n\n' if line['blankBefore'] else '\n') + line['text'] if i else line['text']
                   for i, line in enumerate(lines))
    return {'physicalPages': sorted({line['page'] for line in lines}), 'text': text,
            'textSha256': sha(text.encode()), 'lines': lines}


# Each boundary below was frozen after viewing paper4–5 and scheme8–10.
allocations = {'t5ib':[13,12], 't5iiia':[15,15], 't5iiib':[10,10], 't6ivc':[13,12]}
requirements = {
 't5ia':['Whole25 impression; both Oedipus’ reaction and his accusation required. No staged reaction prices.'],
 't5ib':['At least two disclosures or hints by Tiresias; source13/12 retained without fixed prices for the illustrative revelations.'],
 't5iia':['Whole30 impression for a reasonably comprehensive meeting account, with all essential details retained.'],
 't5iib':['Whole20 impression; one important point linking asylum in Athens to the revenge plan. No borrowed component split.'],
 't5iiia':['Two reasons at15/15; complete source examples and the Chorus quotation retained.'],
 't5iiib':['Two points at10/10 about the daughters’ future; open source examples retained.'],
 't5iv':['Whole50 impression; knowledge of at least THREE characters. This is a whole analytical response, not a finite printed selection pool or character subcards.'],
 't6ia':['Whole15 impression; both distrust and destruction of the Horse are required, with no published division of15.'],
 't6ib':['Whole25 impression; reasonably detailed serpent attack. Original source says his son; preserve that wording.'],
 't6ic':['One whole10 point: Laocoon’s death persuaded the Trojans to bring the Horse inside.'],
 't6iia':['Whole15 for a straightforward account of the funeral-shroud trick.'],
 't6iib':['Whole25 impression; complete reunion/test guidance retained without invented priced steps.'],
 't6iic':['Any one valid opinion supported by reference, whole10. Examples are not compulsory qualities.'],
 't6iiia':['Whole40 impression for a reasonably full and accurate Cyclops encounter. Do not assign equal prices to narrative events.'],
 't6iiib':['Whole10; ONE supported reason is required, not both illustrative reasons. Keep the question’s evaluative wording.'],
 't6iva':['Whole15 impression; throngs and different treatment of buried/unburied are required, no invented named split.'],
 't6ivb':['Whole10; complete burial condition, ferryman, rejection and hundred-year wandering guidance retained.'],
 't6ivc':['Source13/12 explicitly accompanies his own future AND that of his descendants. Preserve both required areas and the complete named/nested source wording; faithful control representation needs assessment.'],
 't7ia':['Whole35 impression for the complete Sabine-women account. No implied price per event.'],
 't7ib':['The entire local published guidance is (b)15 marks.Impression. No substantive model answer is published here. Preserve the honest whole15 and do not borrow the preceding narrative as this question’s answer.'],
 't7iia':['Whole30: both losses of Eurydice are required; the condition imposed by Persephone remains complete. No invented15/15 split.'],
 't7iib':['Whole10 for Orpheus’ death; complete published narrative retained without extra prices.'],
 't7iic':['Whole10 for one explanation supported by reference to this exact poem. Either supported reaction is allowed.'],
 't7iii':['Whole50 impression, maximum35 if either women in general OR Cynthia in particular is omitted. Preserve this conditional cap and all cited poems; no inferred25/25. The scheme prints an extraneous(a) label, retained.'],
 't7iv':['Whole50 impression, maximum35 if either life OR death is omitted. Range of Horace poems required but naming every poem explicitly unnecessary. No inferred25/25.'],
}
contexts = {
 't5iib':{'from':'t5iia','required':['Euripides’ play Medea','the meeting between Medea and King Aegeus']},
 't5iiib':{'from':'t5iiia','required':['Sophocles’ play Oedipus the King']},
 't6ib':{'from':'t6ia','required':['Virgil’s Aeneid']},
 't6ic':{'from':'t6ia','required':['Virgil’s Aeneid','the Wooden Horse']},
 't6iic':{'from':'t6iia','required':['Homer’s Odyssey']},
 't6iiib':{'from':'t6iiia','required':['Odysseus’ encounter with the Cyclops in Homer’s Odyssey']},
 't6ivb':{'from':'t6iva','required':['the bank of the River Styx']},
 't7iib':{'from':'t7iia','required':['Virgil’s Orpheus and Eurydice']},
 't7iic':{'from':'t7iia','required':['Virgil’s Orpheus and Eurydice']},
}
paper_name, scheme_name = 'exampapers-LC008GLP000EV.txt', 'markingschemes-LC008GLP000EV.txt'
paper, scheme = load(paper_name), load(scheme_name)
roman_pattern, part_pattern = r'^\((i|ii|iii|iv)\)\s*', r'^\(([a-c])\)\s*'
contracts=[]
for topic in range(5,8):
 pq,sq=groups(section(paper,topic),roman_pattern),groups(section(scheme,topic),roman_pattern)
 assert [a for a,_ in pq]==[a for a,_ in sq]==['i','ii','iii','iv']
 for (roman,plines),(_,slines) in zip(pq,sq):
  pb,sb=strip_leading(plines,roman_pattern),strip_leading(slines,roman_pattern)
  pparts,sparts=groups(pb,part_pattern),groups(sb,part_pattern)
  if not pparts:pparts,sparts,stem=[('',pb)],[('',sb)],[]
  else:
   assert [a for a,_ in pparts]==[a for a,_ in sparts]
   first=next(i for i,line in enumerate(pb) if re.match(part_pattern,line['text']));stem=pb[:first]
  for (letter,qlines),(_,guidance) in zip(pparts,sparts):
   key=f't{topic}{roman}{letter}';assert key in requirements
   found=re.findall(r'\((\d+)\)\s*$',qlines[-1]['text']);assert len(found)==1
   total=int(found[0]);splits=allocations.get(key)
   if splits:assert sum(splits)==total
   own=strip_leading(qlines,part_pattern) if letter else [dict(line) for line in qlines]
   own[-1]['text']=re.sub(r'\s*\(\d+\)\s*$','',own[-1]['text'])
   entry={'sourceKey':key,'topic':topic,'paperAddress':f'Topic {topic} ({roman})'+(f'({letter})' if letter else ''),'totalMarks':total,'question':block(own),'printedQuestionWithMark':block(qlines),'sharedStem':block(stem) if stem else None,'additionalContext':contexts.get(key),'scheme':block(guidance),'publishedAllocations':splits,'assessmentKind':'conditional-cap-whole-impression' if key in ['t7iii','t7iv'] else 'published-whole-total-limited-guidance' if key=='t7ib' else 'published-allocation-with-named-required-areas' if key=='t6ivc' else 'published-allocation-response' if splits else 'published-whole-total','requirements':requirements[key],'finiteSelection':False,'paragraphGeometryChecked':False,'visualCropAcceptance':False,'independentAcceptance':False,'runtimeAccepted':False,'releaseAccepted':False}
   if key in ['t7iii','t7iv']:entry['conditionalCap']={'maximumWhenEitherRequiredAreaOmitted':35,'fullTaskMaximum':50,'requiredAreas':['women in general','Cynthia in particular'] if key=='t7iii' else ['life','death']}
   if key=='t7iii':entry['sourceLabelNote']='Scheme prints(iii)(a) for the unlettered paper question. Preserve printed label in source while attaching to Topic7(iii).'
   contracts.append(entry)
assert len(contracts)==len({c['sourceKey'] for c in contracts})==25
assert sum(c['totalMarks'] for c in contracts)==600
for topic in range(5,8):assert sum(c['totalMarks'] for c in contracts if c['topic']==topic)==200
for c in contracts:
 if c['additionalContext']:
  parent=next(x for x in contracts if x['sourceKey']==c['additionalContext']['from'])
  for phrase in c['additionalContext']['required']:assert phrase in parent['question']['text']
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ORIGINAL_FIRST_SOURCE_CONTRACTS_NO_CARD_IMPORT_OR_CONTROL_ACCEPTANCE','scope':'Ordinary2012Topics5–7:25 separately marked tasks;600optionalmarks.','originalVisualReviewSha256':sha((root/'actual-original-page-review.json').read_bytes()),'paperTextSha256':sha((root/paper_name).read_bytes()),'schemeTextSha256':sha((root/scheme_name).read_bytes()),'generalGuidanceSha256':sha((root/'ordinary-general-guidance.json').read_bytes()),'priorExposure':'Full original72-page review, Higher2012 accepted sources, OrdinaryTopics1–4 source review. No existing2012Ordinary literature filings or card implementations inspected. Original paper4–5 and scheme8–10 re-viewed before this freeze.','contracts':contracts,'selectionScanHits':[{'sourceKey':c['sourceKey'],'field':field,'line':line['text'],'classification':'SOURCE_REQUIREMENT_OR_OPEN_EXAMPLES_NOT_A_FINITE_PAPER_CHOICE_POOL'} for c in contracts for field in ['question','scheme'] for line in c[field]['lines'] if re.search(r'\b(any|either|both|at least|one|two|three|all|or|and/or)\b',line['text'],re.I)],'paragraphPolicy':'Original source blank separators retained by extraction; geometry audit still required before acceptance. No break is inferred at a physical-page boundary.','scriptSha256':sha(pathlib.Path(__file__).read_bytes()),'remaining':'Verify paragraph geometry and every actual source crop, independent source comparison/filings, faithful controls including35caps and limited-guidance case, approved UI/runtime and release.'}
p=root/'ordinary-literature-source-contracts.json';assert not p.exists();p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'contracts':len(contracts),'optionalMarks':600,'sha256':sha(p.read_bytes())}))
