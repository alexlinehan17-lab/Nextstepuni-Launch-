"""Printed tasks in the reviewed LCA papers, independent of the authored cards."""
from hashlib import sha256
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REVIEWS = ROOT / 'scripts' / 'markbank' / 'lca'
ARCHIVE = Path(os.environ.get('PAPER_TRAIL_CORPUS', ROOT / 'paper-trail-corpus'))


BOOKLETS = {
    'lca-hair-and-beauty': ('LB850CLP000EV.pdf', 8),
    'lca-childcare-community-care': ('LB846CLP000EV.pdf', 10),
}


def reviewed_sittings(subject):
    expected_file, _ = BOOKLETS[subject]
    for path in sorted((REVIEWS / subject).glob('*.json')):
        record = json.loads(path.read_text(encoding='utf-8'))
        year, fileid = record['year'], record['fileid']
        if path.stem != str(year) or fileid != expected_file:
            raise ValueError(f'Unexpected {subject} source in {path.name}')
        for kind, field in [('exampapers', 'paperSha256'), ('markingschemes', 'schemeSha256')]:
            source = ARCHIVE / kind / str(year) / fileid
            # A checkout without the private archive uses the pinned paper
            # inventory. A partial or different archive must not pass quietly.
            if ARCHIVE.is_dir() and (not source.is_file() or sha256(source.read_bytes()).hexdigest() != record[field]):
                raise ValueError(f'{year} {kind}/{fileid} differs from the reviewed source')
        yield record


def census_applied_pairs(subject):
    _, n = BOOKLETS[subject]
    papers = []
    for review in reviewed_sittings(subject):
        # Both choices in each section are available for practice. Students
        # answer one question in each of four sections for 240 marks.
        pages = review['pagesByQuestion']
        if subject == 'lca-hair-and-beauty' and review['year'] >= 2023:
            marks = [[12] * 5 for _ in range(n)]
        else:
            marks = review['marksByQuestion']
        if len(pages) != n or len(marks) != n:
            raise ValueError(f"{review['year']} expected Q1-Q{n}")
        leaves = []
        for q, (page_row, mark_row) in enumerate(zip(pages, marks), 1):
            if (not 1 <= len(page_row) <= 26 or len(page_row) != len(mark_row)
                    or any(type(m) is not int or m <= 0 for m in mark_row) or sum(mark_row) != 60
                    or any(type(page) is not int or page < 1 for page in page_row)):
                raise ValueError(f"{review['year']} Q{q} needs a page and tariff per part, totalling 60 marks")
            for index, (page, tariff) in enumerate(zip(page_row, mark_row)):
                leaves.append({'key': [q, chr(97 + index), None], 'page': page, 'marks': tariff})
        papers.append({'year': review['year'], 'level': 'cl', 'paper': None,
                       'fileid': review['fileid'], 'leaves': leaves, 'leafCount': len(leaves),
                       'marksSum': 240, 'marksQuestions': 4, 'availableMarks': 60 * n, 'flags': []})
    if not papers:
        raise ValueError(f'No reviewed LCA papers for {subject}')
    return {'subject': subject, 'mode': 'merged', 'papers': papers}
