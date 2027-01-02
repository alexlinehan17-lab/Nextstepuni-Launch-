"""Printed tasks in the reviewed LCA papers, independent of the authored cards."""
from hashlib import sha256
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REVIEWS = ROOT / 'scripts' / 'markbank' / 'lca'
ARCHIVE = Path(os.environ.get('PAPER_TRAIL_CORPUS', ROOT / 'paper-trail-corpus'))


AGRICULTURE = 'lca-agriculture-horticulture'
HOTEL = 'lca-hotel-catering-and-tourism'
SOCIAL = 'lca-social-education'
OFFICE = 'lca-office-admin-and-customer'
ROMANS = ('i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii')
BOOKLETS = {
    SOCIAL: ('LB815CLP000EV.pdf', 19),
    HOTEL: ('LB833CLP000EV.pdf', 8),
    OFFICE: ('LB847CLP000EV.pdf', 8),
    AGRICULTURE: ('LB832CLP000EV.pdf', 7),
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
        # As in Paper Trail, the 2010 and 2011 Office written schemes were
        # filed under 016. The 000 scheme in those years is for the tasks.
        scheme = 'LB847CLP016EV.pdf' if subject == OFFICE and year in (2010, 2011) else fileid
        if record.get('schemeFileid', fileid) != scheme:
            raise ValueError(f'Unexpected {subject} scheme in {path.name}')
        for kind, name, field in [('exampapers', fileid, 'paperSha256'), ('markingschemes', scheme, 'schemeSha256')]:
            source = ARCHIVE / kind / str(year) / name
            # A checkout without the private archive uses the pinned paper
            # inventory. A partial or different archive must not pass quietly.
            if ARCHIVE.is_dir() and (not source.is_file() or sha256(source.read_bytes()).hexdigest() != record[field]):
                raise ValueError(f'{year} {kind}/{name} differs from the reviewed source')
        yield record


def social_written(review):
    # A is a 35-mark listening test. In B, answer ten questions out of
    # fifteen. In C, answer C1 and two more. Price all the written options.
    year = review['year']
    multiple, long = review['multipleChoicePages'], review['writtenQuestions']
    if len(multiple) + len(long) != BOOKLETS[SOCIAL][1] or len(long) != 4:
        raise ValueError(f'{year} expected B1–15 and C1–4')
    leaves = [{'key': ['B', q, None, None], 'page': page, 'marks': 2}
              for q, page in enumerate(multiple, 1)]
    # Some questions start on one page and continue on the next.
    turns = dict(review.get('writtenPageTurns', {}))
    for section, questions in enumerate(long, 1):
        if len(questions) != 5 or sum(sum(marks) for _, marks in questions) != 15:
            raise ValueError(f'{year} C{section} needs five tasks worth 15 marks in total')
        for q, (page, marks) in enumerate(questions, 1):
            if not 1 <= len(marks) <= 26 or any(type(m) is not int or m <= 0 for m in marks):
                raise ValueError(f'{year} C{section} Q{q} invalid tariffs')
            for index, value in enumerate(marks):
                letter = chr(97 + index) if len(marks) > 1 else None
                part_page = turns.pop(f'C{section}.{q}.{letter}', page) if index else page
                leaves.append({'key': [f'C{section}', q, letter, None], 'page': part_page, 'marks': value})
    if turns:
        raise ValueError(f'{year} unused page turns: {sorted(turns)}')
    if any(type(leaf['page']) is not int or leaf['page'] < 1 for leaf in leaves):
        raise ValueError(f'{year} invalid page in written section')
    return {'year': year, 'level': 'cl', 'paper': None, 'fileid': review['fileid'],
            'leaves': leaves, 'leafCount': len(leaves), 'marksSum': 65, 'marksQuestions': 13,
            'availableMarks': sum(leaf['marks'] for leaf in leaves), 'flags': []}


def census_applied(subject):
    _, n = BOOKLETS[subject]
    papers = []
    for review in reviewed_sittings(subject):
        if subject == SOCIAL:
            papers.append(social_written(review))
            continue
        # A practice deck includes all the choices. In Agriculture students
        # answer 12 of Q1's 18 parts and four of Q2–7. Other booklets ask
        # for four whole questions. Hotel carries 200 marks, the rest 240.
        pages = review['pagesByQuestion']
        if subject == 'lca-hair-and-beauty' and review['year'] >= 2023:
            marks = [[12] * 5 for _ in range(n)]
        else:
            marks = review['marksByQuestion']
        if len(pages) != n or len(marks) != n:
            raise ValueError(f"{review['year']} expected Q1-Q{n}")
        agriculture = subject == AGRICULTURE
        expected_marks = [[10] * 18] + [[3, 6, 9, 12]] * 6
        if agriculture and review['year'] == 2014:
            # The 2014 marking scheme weights Q2–4 and Q7 differently.
            expected_marks[1:4] = [[1, 6, 11, 12]] * 3
            expected_marks[6] = [1, 6, 9, 14]
        if agriculture and review['year'] == 2015:
            # Scheme pp. 13–14. Q5(c) gives 9 marks for instruments and 4 for climate.
            expected_marks[4] = [4, 9, 13, 4]
        if agriculture and review['year'] == 2021:
            # Scheme pp. 13–14 give Q5(c) 3 + 6 + 2 and Q5(d) 4 + 4 + 2.
            expected_marks[4] = [3, 6, 11, 10]
        if agriculture and marks != expected_marks:
            raise ValueError(f"{review['year']} unexpected Agriculture / Horticulture tariffs")
        # Office papers price the Roman parts separately. Some tasks, such
        # as the cash book, have only a letter and carry one whole tariff.
        roman_rows = review.get('marksByRoman')
        if subject == OFFICE and (not roman_rows or len(roman_rows) != n):
            raise ValueError(f"{review['year']} missing Office subparts")
        leaves = []
        for q, (page_row, mark_row) in enumerate(zip(pages, marks), 1):
            expected = (180 if q == 1 else 30) if agriculture else (50 if subject == HOTEL else 60)
            if (not 1 <= len(page_row) <= 26 or len(page_row) != len(mark_row)
                    or any(type(m) is not int or m <= 0 for m in mark_row) or sum(mark_row) != expected
                    or any(type(page) is not int or page < 1 for page in page_row)):
                raise ValueError(f"{review['year']} Q{q} needs a page and tariff per part, totalling {expected} marks")
            if roman_rows and len(roman_rows[q - 1]) != len(mark_row):
                raise ValueError(f"{review['year']} Q{q} mismatch in printed parts")
            for index, (page, tariff) in enumerate(zip(page_row, mark_row)):
                letter = chr(97 + index)
                subparts = roman_rows[q - 1][index] if roman_rows else None
                if subparts is None:
                    leaves.append({'key': [q, letter, None], 'page': page, 'marks': tariff})
                    continue
                if (not 1 <= len(subparts) <= len(ROMANS) or any(type(m) is not int or m <= 0 for m in subparts)
                        or sum(subparts) != tariff):
                    raise ValueError(f"{review['year']} Q{q}({letter}) invalid subpart tariffs")
                for roman, value in zip(ROMANS, subparts):
                    ref = f'{q}({letter})({roman})'
                    start = review.get('continuations', {}).get(ref, page)
                    leaves.append({'key': [q, letter, roman], 'page': start, 'marks': value})
        papers.append({'year': review['year'], 'level': 'cl', 'paper': None,
                       'fileid': review['fileid'], 'leaves': leaves, 'leafCount': len(leaves),
                       'marksSum': 200 if subject == HOTEL else 240, 'marksQuestions': 5 if agriculture else 4,
                       'availableMarks': sum(map(sum, marks)), 'flags': []})
    if not papers:
        raise ValueError(f'No reviewed LCA papers for {subject}')
    return {'subject': subject, 'mode': 'sections' if subject == SOCIAL else 'merged', 'papers': papers}
