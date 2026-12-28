"""Printed tasks in the reviewed LCA papers, independent of the authored cards."""
from hashlib import sha256
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REVIEWS = ROOT / 'scripts' / 'markbank' / 'lca'
ARCHIVE = Path(os.environ.get('PAPER_TRAIL_CORPUS', ROOT / 'paper-trail-corpus'))


def reviewed_sittings(subject):
    for path in sorted((REVIEWS / subject).glob('*.json')):
        record = json.loads(path.read_text(encoding='utf-8'))
        year, fileid = record['year'], record['fileid']
        if path.stem != str(year) or fileid != 'LB850CLP000EV.pdf':
            raise ValueError(f'Unexpected Hair and Beauty source in {path.name}')
        for kind, field in [('exampapers', 'paperSha256'), ('markingschemes', 'schemeSha256')]:
            source = ARCHIVE / kind / str(year) / fileid
            # A checkout without the private archive uses the pinned paper
            # inventory. A partial or different archive must not pass quietly.
            if ARCHIVE.is_dir() and (not source.is_file() or sha256(source.read_bytes()).hexdigest() != record[field]):
                raise ValueError(f'{year} {kind}/{fileid} differs from the reviewed source')
        yield record


def census_hair_and_beauty(subject):
    papers = []
    for review in reviewed_sittings(subject):
        # Four sections. Both choices are available in the bank. The paper
        # asks for ONE question per section, so the sitting is worth 240.
        pages = review['pagesByQuestion']
        if len(pages) != 8 or any(len(row) != 5 for row in pages):
            raise ValueError(f"{review['year']} expected Q1-Q8, each with (a)-(e)")
        leaves = [{'key': [q, letter, None], 'page': page, 'marks': 12}
                  for q, row in enumerate(pages, 1)
                  for letter, page in zip('abcde', row)]
        papers.append({'year': review['year'], 'level': 'cl', 'paper': None,
                       'fileid': review['fileid'], 'leaves': leaves, 'leafCount': len(leaves),
                       'marksSum': 240, 'marksQuestions': 4, 'availableMarks': 480, 'flags': []})
    if not papers:
        raise ValueError(f'No reviewed LCA papers for {subject}')
    return {'subject': subject, 'mode': 'merged', 'papers': papers}
