#!/usr/bin/env python3
"""Freeze Ordinary Topics1–4 from originals; no app imports or control decisions."""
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


allocations = {
    't1ia': [10, 10, 10], 't1ib': [10, 10], 't1iia': None, 't1iib': [14, 13, 13],
    't1iiia': [10, 10], 't1iiib': [10, 10], 't1iiic': None, 't1iv': None,
    't2ia': None, 't2ib': None, 't2ic': [5, 5], 't2iia': None, 't2iib': [7, 7, 6],
    't2iic': None, 't2iii': [17, 17, 16], 't2iva': [8, 7], 't2ivb': [12, 12, 11],
    't3ia': None, 't3ib': [10, 10, 10], 't3ic': None, 't3iia': [10, 10, 10],
    't3iib': [10, 10], 't3iii': None, 't3iva': None, 't3ivb': None,
    't4ia': [12, 12, 11], 't4ib': None, 't4ii': None,
    't4iiia': [12, 12, 11], 't4iiib': None, 't4iv': [17, 17, 16],
}
requirements = {
    't1ib': ['Two supported points may favour or oppose Pericles, or mix the two positions.'],
    't1iia': ['Any one point defining the Hermae suffices; no extra prices for statue, location and purpose.'],
    't1iib': ['Complete investigation, postponed trial, recall and escape guidance retained as one40-mark response.'],
    't1iiia': ['Any two Athenian arguments; the six illustrative bullets are an open guidance menu, not six mandatory marks or separate cards.'],
    't1iiib': ['Any two Melian arguments; the five bullets are an open guidance menu, not five mandatory marks or separate cards.'],
    't1iiic': ['Whole10-mark outcome; no published component split.'],
    't1iv': ['ONE50-mark card with the entire three-person pool. Choose two25-mark notes, each internally13/12. Never publish pair combinations or require all three.'],
    't2ia': ['History of the knot is explicitly not required. Whole15 marks.'],
    't2ib': ['Both possible methods in Arrian Book2 paragraph3 are required for high marks; no invented numeric split of25.'],
    't2ic': ['Two character qualities at5/5; the examples do not form compulsory fixed factual rows.'],
    't2iia': ['Whole20-mark deception/crossing account; examples are not separately priced.'],
    't2iib': ['Three points at7/7/6 must include at least one on the crossing and at least one on the battle.'],
    't2iic': ['One10-mark point with some knowledge of the meeting.'],
    't2iii': ['Three valid instances of increasingly violent behaviour; preserve the open examples and prescribed-text requirement.'],
    't2iva': ['Two causes must include sending the Macedonians back to Greece and enlisting the epigonai.'],
    't2ivb': ['Both Philip and Alexander must be covered within the published12/12/11 allocation; do not assign those values to invented named events.'],
    't3ia': ['One10-mark point: Roman general who led the Spanish revolt.'],
    't3ib': ['Tactics and decisive engagements are required. Retain the original odd wording like Mention; do not silently rewrite the scheme.'],
    't3ic': ['One10-mark point: murdered by his own party; names explicitly not required.'],
    't3iia': ['Cover inland security and dangers to morality of coastal cities; temptation to idleness/luxury is also stated.'],
    't3iii': ['ONE50-mark card retaining all three headings. Choose two25-mark answers, each13/12. Never create three paired cards or require all three headings.'],
    't3iva': ['Impression40; the affair must run from ecstatic happiness in The Effects of Love to bitterness in A Prayer. No invented stages with marks.'],
    't3ivb': ['Whole10 for an opinion with one valid explanation showing knowledge of the poems.'],
    't4ia': ['Three developed points12/12/11 covering main life aspects and death in island exile.'],
    't4ib': ['Whole15 for one opinion supported by reference to the text.'],
    't4ii': ['Combined50-mark response containing both printed asks and the Suetonius quotation. Preserve paper40/10 and quote both conflicting scheme lines. Never add to60 or infer a new scheme40 award.'],
    't4iiia': ['Three developed points12/12/11; preserve the original penalties foe wording.'],
    't4iiib': ['Impression15 on Livia life and/or character; no requirement to cover both or invented priced subpoints.'],
    't4iv': ['Three points17/17/16 covering a range of the career; preserve the source range Suetonius paragraphs1–21.'],
}
contexts = {
    't2ic': {'from': 't2ib', 'required': ['Alexander solved the puzzle of the Gordian Knot.']},
    't2iib': {'from': 't2iia', 'required': ['the Indian king Porus', 'the Hydaspes river']},
    't2iic': {'from': 't2iia', 'required': ['the Hydaspes river']},
    't3iib': {'from': 't3iia', 'required': ['Rome’s Natural Advantages']},
    't3ivb': {'from': 't3iva', 'required': ['Catullus’ love affair with Lesbia', 'the poems on your course']},
    't4ib': {'from': 't4ia', 'required': ['Julia, Augustus’ only daughter']},
}
pools = {
    't1iv': ['Demosthenes, the Athenian general', 'Brasidas, the Spartan general', 'Archidamus, the Spartan king'],
    't3iii': ['methods of warfare', 'geography', 'physical appearance and clothing'],
}
paper_name, scheme_name = 'exampapers-LC008GLP000EV.txt', 'markingschemes-LC008GLP000EV.txt'
paper, scheme = load(paper_name), load(scheme_name)
roman_pattern, part_pattern = r'^\((i|ii|iii|iv)\)\s*', r'^\(([a-c])\)\s*'
contracts = []
for topic in range(1, 5):
    pq, sq = groups(section(paper, topic), roman_pattern), groups(section(scheme, topic), roman_pattern)
    assert [a for a, _ in pq] == [a for a, _ in sq] == ['i', 'ii', 'iii', 'iv']
    for (roman, plines), (_, slines) in zip(pq, sq):
        pb, sb = strip_leading(plines, roman_pattern), strip_leading(slines, roman_pattern)
        group_key = f't{topic}{roman}'
        combined = group_key == 't4ii'
        whole_pool = group_key in pools
        pparts, sparts = groups(pb, part_pattern), groups(sb, part_pattern)
        if combined or whole_pool or not pparts:
            pparts, sparts, stem = [('', pb)], [('', sb)], []
        else:
            assert [a for a, _ in pparts] == [a for a, _ in sparts]
            first = next(i for i, line in enumerate(pb) if re.match(part_pattern, line['text']))
            stem = pb[:first]
        for (letter, qlines), (_, guidance) in zip(pparts, sparts):
            key = group_key + letter
            assert key in allocations
            marks = re.findall(r'\((\d+)(?:\s*,\s*(\d+))?\)\s*$', qlines[-1]['text'])
            assert len(marks) == 1
            total = 50 if combined else sum(int(n) for n in marks[0] if n)
            splits = allocations[key]
            if splits:
                assert sum(splits) == total
            own = strip_leading(qlines, part_pattern) if letter else [dict(line) for line in qlines]
            if not combined:
                own[-1]['text'] = re.sub(r'\s*\(\d+(?:\s*,\s*\d+)?\)\s*$', '', own[-1]['text'])
            entry = {'sourceKey': key, 'topic': topic, 'paperAddress': f'Topic {topic} ({roman})' + (f'({letter})' if letter else ''),
                     'totalMarks': total, 'question': block(own), 'printedQuestionWithMark': block(qlines),
                     'sharedStem': block(stem) if stem else None, 'additionalContext': contexts.get(key),
                     'scheme': block(guidance), 'publishedAllocations': splits,
                     'assessmentKind': 'finite-pool' if whole_pool else 'combined-conflicting-published-total' if combined else 'published-allocation-response' if splits else 'published-whole-total',
                     'requirements': requirements.get(key, []), 'finiteSelection': whole_pool,
                     'paragraphGeometryChecked': False, 'visualCropAcceptance': False,
                     'independentAcceptance': False, 'runtimeAccepted': False, 'releaseAccepted': False}
            if whole_pool:
                entry['selection'] = {'choose': 2, 'options': pools[key], 'marksPerChosenOption': 25,
                                      'allocationsWithinEachChosenOption': [13, 12], 'cardCount': 1}
            if combined:
                entry['printedPaperPartMarks'] = {'a': 40, 'b': 10}
                entry['conflictResolution'] = json.loads((root / 'ordinary-t4ii-source-contract-resolution.json').read_text())
            contracts.append(entry)
assert len(contracts) == len({c['sourceKey'] for c in contracts}) == 31
assert sum(c['totalMarks'] for c in contracts) == 800
assert sum(c['finiteSelection'] for c in contracts) == 2
for topic in range(1, 5):
    assert sum(c['totalMarks'] for c in contracts if c['topic'] == topic) == 200
checkpoint = json.loads((root / 'original-review-checkpoint.json').read_text())
result = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': '31_ORIGINAL_ONLY_BOUNDARIES_FROZEN_PARAGRAPHS_CROPS_FILINGS_AND_CONTROLS_OPEN',
          'scope': '2012 Ordinary Topics1–4 only; 31 proposed units, not an independent completeness claim.',
          'originalVisualReviewSha256': checkpoint['actualReviewSha256'],
          'paperTextSha256': sha((root / paper_name).read_bytes()), 'schemeTextSha256': sha((root / scheme_name).read_bytes()),
          'priorExposure': 'Original72-page sweep, reviewed T4ii conflict resolution and Higher2012 sources only. Existing2012 authored inventory showed zero cards; no existing2012 Ordinary filings inspected.',
          'contracts': contracts,
          'selectionScanHits': [{'sourceKey': c['sourceKey'], 'classification': 'ONE_COMPLETE_TWO_OF_THREE_POOL', 'choose': 2} for c in contracts if c['finiteSelection']],
          'paragraphPolicy': 'Preserve extracted blank separators within a physical page; do not insert a paragraph at a mere page continuation. Compare all boundaries to original PDF geometry before acceptance.',
          'scriptSha256': sha(pathlib.Path(__file__).read_bytes()),
          'remaining': ['Original paragraph geometry and complete own crops', 'Independent source and filing review', 'Faithful current controls without invented source prices', 'Runtime/current-frame QA and release']}
dest = root / 'ordinary-history-source-contracts.json'
assert not dest.exists(), 'Preserve prior frozen contracts'
dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'contracts': len(contracts), 'finitePools': 2, 'combinedContradiction': 1,
                  'optionalMarks': 800, 'sha256': sha(dest.read_bytes()), 'productChanges': 0}))
