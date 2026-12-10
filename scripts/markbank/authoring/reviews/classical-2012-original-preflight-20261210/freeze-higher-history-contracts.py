#!/usr/bin/env python3
"""Freeze a bounded original-only inventory, without reading authored cards/filings.

The originals' 72-page visual sweep is a separate prerequisite. This extractor
preserves full source text and physical-page provenance; it does not choose crops,
write product cards, claim independent review, or establish release acceptance.
"""
import datetime
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
OUTPUT = ROOT / 'higher-history-source-contracts.json'
digest = lambda body: hashlib.sha256(body).hexdigest()


def load_lines(name):
    result = []
    for page, body in enumerate((ROOT / name).read_text().split('\f'), 1):
        for line in body.splitlines():
            if re.match(r'^\s*GROUP\s+[IVX]+:\s*Topics\s', line, re.I):
                continue
            if line.strip() and not re.fullmatch(r'\s*(?:\d+|Page \d+ of \d+)\s*', line):
                result.append({'page': page, 'text': line.strip()})
    return result


def section(lines, topic):
    starts = [(i, int(m[1])) for i, line in enumerate(lines)
              if (m := re.match(r'^Topic\s+(\d+)[.:]', line['text']))]
    start, = [i for i, number in starts if number == topic]
    end = next((i for i, number in starts if i > start), len(lines))
    return lines[start + 1:end]


def groups(lines, pattern):
    matches = [(i, re.match(pattern, line['text'])) for i, line in enumerate(lines)]
    matches = [(i, match) for i, match in matches if match]
    return [(match[1], lines[start:matches[n+1][0] if n+1 < len(matches) else len(lines)])
            for n, (start, match) in enumerate(matches)]


def strip_leading(lines, pattern):
    lines = [dict(line) for line in lines]
    lines[0]['text'] = re.sub(pattern, '', lines[0]['text'], count=1).strip()
    return [line for line in lines if line['text']]


def block(lines):
    text = '\n'.join(line['text'] for line in lines)
    return {'physicalPages': sorted({line['page'] for line in lines}),
            'text': text, 'textSha256': digest(text.encode()), 'lines': lines}


# These allocations were read against the original pages, not inferred from
# example counts. A missing split is deliberately represented by null.
allocations = {
    't1ia': [10, 10, 10, 10], 't1ib': None, 't1ii': [13, 13, 12, 12],
    't1iii': [13, 13, 12, 12], 't1iva': [10, 10, 10], 't1ivb': [10, 10],
    't2ia': [7, 7, 6], 't2ib': [10, 10, 10], 't2iia': [8, 7],
    't2iib': [9, 8, 8], 't2iic': [5, 5], 't2iiia': None,
    't2iiib': [8, 7], 't2iiic': [7, 3], 't2iv': [13, 13, 12, 12],
    't3ia': [7, 7, 6], 't3ib': [10, 10, 10], 't3iia': [9, 8, 8],
    't3iib': [8, 7], 't3iic': None, 't3iii': [13, 13, 12, 12],
    't3iv': [13, 13, 12, 12],
    't4ia': [7, 7, 6], 't4ib': [8, 7], 't4ic': [8, 7],
    't4iia': [10, 10], 't4iib': [10, 10, 10],
    't4iii': [13, 13, 12, 12], 't4iv': [13, 13, 12, 12],
}
requirements = {
    't1ia': ['Two developed points on EACH speech; preserve the printed 20 (10,10) / 20 (10,10) structure. Cleon and Diodotus are required aspects of one printed summary, not a choose-one pool or four named factual checkboxes.'],
    't1ib': ['Impression out of 10; do not price the vote and the second ship separately.'],
    't1ii': ['Discussion is required for full marks; the narrative examples are flexible, unpriced guidance.'],
    't1iii': ['Discuss restless and undisciplined ambition rather than merely narrating Alcibiades; preserve the guidance continuation onto physical page 5.'],
    't1iva': ['Three reasons; the printed lo9nger remains visible in the original scheme. No silent source correction.'],
    't1ivb': ['Agreement or disagreement may use Thucydides or the candidate’s own informed perspective; modern examples are explicitly allowed.'],
    't2ia': ['Three explained examples; preserve both main aspects and other valid examples without assigning the fixed 7,7,6 to named events.'],
    't2ib': ['Three developed points; do not convert the two main events in the prose into a two-slot or event-priced contract.'],
    't2iic': ['Two aspects; both siege and capture must be covered.'],
    't2iiia': ['Impression out of 25; the account is guidance rather than a list of priced sentences.'],
    't2iiib': ['Arrian/Plutarch comparison concerns the burning of Persepolis; preserve the printed destruction the destruction wording in the source.'],
    't2iiic': ['The published split is 7,3; the source does not label these as a fixed price for choosing a particular historian. Opinion, reasons and reference to BOTH texts are required for full marks; either conclusion is acceptable.'],
    't2iv': ['Prescribed texts and the candidate’s view are required for full marks; equal treatment is not required. Four developed qualities suffice, but a longer less-developed list with support may also earn high marks. The scheme misprints the question label as (iii); paper identity is (iv).'],
    't3iic': ['The scheme prints a whole 10-mark brief account, with no component split.'],
    't3iii': ['At least one point on EACH character; equal treatment is not required. Discussion/judgement is required.'],
    't3iv': ['At least one point from EACH writer; complete guidance continues onto physical page 9. Scheme label (i) is erroneous; paper identity is (iv).'],
    't4ia': ['This part concerns aesthetic improvements.'],
    't4ib': ['This part concerns safety of the city.'],
    't4iib': ['Preserve the guidance continuation onto physical page 10 and the allowance to question source bias, which is not necessary for high marks.'],
    't4iv': ['Opinion and clear reference to the Annals are required; preserve the full discussion of bias rather than presenting the prose as a compulsory checklist.'],
}
extra_context = {
    't2iiib': {'from': 't2iiia', 'required': ['the burning of Persepolis by Alexander'],
               'rule': 'Carry the event as neutral context; do not attach the sibling command or its 25 marks.'},
    't2iiic': {'from': ['t2iiia', 't2iiib'], 'required': ['the burning of Persepolis by Alexander', 'Plutarch', 'Arrian'],
               'rule': 'Both accounts and their event must be identified before the ask. Carry neutral context, without the sibling commands or their marks.'},
}

paper_name = 'exampapers-LC008ALP000EV.txt'
scheme_name = 'markingschemes-LC008ALP000EV.txt'
paper, scheme = load_lines(paper_name), load_lines(scheme_name)
roman_pattern = r'^\((i|ii|iii|iv)\)\s*'
part_pattern = r'^\(([a-c])\)\s*'
contracts = []
for topic in range(1, 5):
    pq, sq = groups(section(paper, topic), roman_pattern), groups(section(scheme, topic), roman_pattern)
    assert len(pq) == len(sq) == 4
    assert [label for label, _ in pq] == ['i', 'ii', 'iii', 'iv']
    for (roman, paper_lines), (scheme_label, scheme_lines) in zip(pq, sq):
        pbody = strip_leading(paper_lines, roman_pattern)
        sbody = strip_leading(scheme_lines, roman_pattern)
        pparts, sparts = groups(pbody, part_pattern), groups(sbody, part_pattern)
        assert [label for label, _ in pparts] == [label for label, _ in sparts]
        if pparts:
            first = next(i for i, line in enumerate(pbody) if re.match(part_pattern, line['text']))
            stem = pbody[:first]
        else:
            stem = []
            pparts, sparts = [('', pbody)], [('', sbody)]
        for (letter, qlines), (_, slines) in zip(pparts, sparts):
            key = f't{topic}{roman}{letter}'
            assert key in allocations
            printed_mark = re.search(r'\((\d+)\)\s*$', qlines[-1]['text'])
            assert printed_mark, (key, qlines[-1])
            marks = int(printed_mark[1])
            splits = allocations[key]
            if splits:
                assert sum(splits) == marks
            own_question = strip_leading(qlines, part_pattern) if letter else [dict(line) for line in qlines]
            own_question[-1]['text'] = re.sub(r'\s*\(\d+\)\s*$', '', own_question[-1]['text'])
            contract = {
                'sourceKey': key, 'topic': topic, 'paperAddress': f'Topic {topic} ({roman})' + (f'({letter})' if letter else ''),
                'schemePrintedQuestionLabel': scheme_label,
                'labelAnomaly': scheme_label != roman,
                'totalMarks': marks, 'question': block(own_question),
                'printedQuestionWithMark': block(qlines), 'sharedStem': block(stem) if stem else None,
                'additionalContext': extra_context.get(key), 'scheme': block(slines),
                'publishedAllocations': splits,
                'assessmentScope': 'One complete response at this separately printed mark boundary.',
                'assessmentKind': 'published-allocation-response' if splits else 'published-whole-total-reference',
                'requirements': requirements.get(key, []),
                'finiteSelection': False,
                'selectionReason': 'No finite answer-choice pool is printed within this task; required topics/aspects and illustrative scheme examples are not extra cards.',
                'visualCropAcceptance': False, 'runtimeAccepted': False, 'releaseAccepted': False,
            }
            if key == 't1ia':
                contract['publishedGroups'] = [{'scope': 'Cleon', 'marks': 20, 'allocations': [10, 10]},
                                               {'scope': 'Diodotus', 'marks': 20, 'allocations': [10, 10]}]
            contracts.append(contract)

assert len(contracts) == len(allocations) == 29
assert sum(c['totalMarks'] for c in contracts) == 800
assert {c['sourceKey'] for c in contracts if c['labelAnomaly']} == {'t2iv', 't3iv'}
for topic in range(1, 5):
    for roman in ['i', 'ii', 'iii', 'iv']:
        assert sum(c['totalMarks'] for c in contracts if c['paperAddress'].startswith(f'Topic {topic} ({roman})')) == 50

# The declaration is checked against the actual source words, not only the table.
selection_hits = []
classified_nonselections = {
    '(iv)  Alexander was one of the most successful military commanders of all time. In your view, what qualities':
        'Descriptive one of the most successful, not an instruction to select one answer.'
}
for topic in range(1, 5):
    for line in section(paper, topic):
        if re.search(r'\b(?:choose|either|one of|any\s+(?:one|two|three|four|five|\d+)|answer\s+(?:one|two|three|four|five|\d+))\b', line['text'], re.I):
            assert line['text'] in classified_nonselections, line
            selection_hits.append({**line, 'classification': classified_nonselections[line['text']]})
assert {row['text'] for row in selection_hits} == set(classified_nonselections)
review_path = ROOT / 'actual-original-page-review.json'
inventory = json.loads((ROOT / 'original-input-inventory.json').read_text())
sources = [{k: row[k] for k in ['path', 'bytes', 'sha256', 'pages', 'textSha256']}
           for row in inventory['records'] if row['path'].endswith('/LC008ALP000EV.pdf')]
assert len(sources) == 2
for row in sources:
    source = pathlib.Path(row['path'])
    assert source.stat().st_size == row['bytes'] and digest(source.read_bytes()) == row['sha256']
for name in [paper_name, scheme_name]:
    assert digest((ROOT/name).read_bytes()) in {row['textSha256'] for row in sources}
record = {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status': 'ORIGINAL_ONLY_BOUNDED_SOURCE_CONTRACTS_FROZEN_NOT_AUTHORED_OR_RELEASE_ACCEPTANCE',
    'scope': '2012 Higher Classical Studies Topics 1–4 only; 29 separately marked source tasks, 800 available marks across 16 optional 50-mark questions. The examination total is 300, not 800.',
    'current2012AuthoredOrFilingsRead': False, 'independentSecondReaderAcceptance': False,
    'originalVisualReviewSha256': digest(review_path.read_bytes()),
    'sources': sources, 'scriptSha256': digest(pathlib.Path(__file__).read_bytes()),
    'wholePaperSelection': 'Choose four topics across the three groups and answer six questions. This examination-level choice does not create card combinations or alter any task tariff.',
    'generalScheme': block(scheme[scheme.index(next(line for line in scheme if line['text'] == 'Introduction')):
                                  scheme.index(next(line for line in scheme if re.match(r'^Topic\s+1[.:]', line['text'])))]),
    'selectionScanHitsInScope': selection_hits, 'contracts': contracts,
    'remaining': ['Reconcile with actual current authored identities and complete objects only after this freeze.',
                  'Decide own-task source regions and independently validate crops and complete text.',
                  'Freeze part-level curriculum/discovery filing against the current registry/catalog.',
                  'Apply all 25 audit categories, source/control checks and current approved UI acceptance before importing/releasing.'],
}
assert not OUTPUT.exists(), 'Do not silently rewrite an independently frozen inventory'
OUTPUT.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'file': str(OUTPUT), 'sha256': digest(OUTPUT.read_bytes()), 'tasks': len(contracts),
                  'allocatedResponses': sum(c['publishedAllocations'] is not None for c in contracts),
                  'wholeTotals': [c['sourceKey'] for c in contracts if c['publishedAllocations'] is None]}, indent=2))
