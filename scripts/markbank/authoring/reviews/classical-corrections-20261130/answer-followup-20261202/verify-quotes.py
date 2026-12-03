"""Check quoted answer text against the inspected original scheme extracts."""
from pathlib import Path
import json
import re

root = Path(__file__).parent
review = json.loads((root / 'corrections.json').read_text())
normal = lambda text: re.sub(r'\s+', ' ', text).strip()
# PDF text extraction interleaves the separate total-marks column in two lines.
column_interruptions = {
    'clas-2023-ol-q9a': ('despair, 10 overwhelmed', 'despair, overwhelmed'),
    'clas-2023-ol-q9c': ('both), 13 supported', 'both), supported'),
}
# These five headings are left-hand table cells, inspected in the page image.
# Text extraction interleaves each cell with the descriptors in the next column.
table_cells = {
    '22-25 Excellent/ Comprehensive': ['22-25', 'Excellent/', 'Comprehensive'],
    '19-21 Very Good / Full': ['19-21', 'Very Good /', 'Full'],
    '13-18 Good / Partial': ['13-18', 'Good /', 'Partial'],
    '7-12 Basic': ['7-12', 'Basic'],
    '1-6 Very Basic': ['1-6', 'Very Basic'],
}
checked = []
for record in review['records']:
    source = normal(' '.join((root / (page + '.txt')).read_text() for page in record['schemePages']))
    adjusted = source
    if record['id'] in column_interruptions:
        before, after = column_interruptions[record['id']]
        assert source.count(before) == 1
        adjusted = source.replace(before, after)
    for row in record['after']['rows']:
        for field in ['verbatim', 'contextNote']:
            for line in row.get(field, '').splitlines():
                quote = normal(line)
                if not quote:
                    continue
                if quote in source:
                    method = 'direct whitespace-normalized source match'
                elif quote in adjusted:
                    method = 'separate printed total column excluded'
                else:
                    assert record['id'] == 'clas-2025-hl-q11ai' and quote in table_cells, (record['id'], quote)
                    assert all(token in source for token in table_cells[quote])
                    method = 'inspected left-hand table cell; extraction interleaves columns'
                checked.append({'card': record['id'], 'field': field, 'text': line, 'method': method})
assert len(checked) == 102
report = {'cards': 19, 'quotedLines': len(checked), 'failures': [], 'checks': checked,
          'scope': 'Text fidelity only; original page inspection, scoring and own-question boundary checks remain separate evidence.'}
(root / 'quote-check.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print('102 quoted lines checked across 19 cards; no unexplained text differences.')
