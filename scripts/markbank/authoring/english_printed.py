#!/usr/bin/env python3
"""English, counted from the printed question papers alone.

    python3 scripts/markbank/authoring/english_printed.py            # every paper: printed parts, and the total
    python3 scripts/markbank/authoring/english_printed.py --check    # the committed record equals a fresh reading
    python3 scripts/markbank/authoring/english_printed.py --write    # rewrite the committed record

Every printed, separately marked part of a paper is one leaf, named by its printed address (the text or work it
sits under, its question number and its part letters). Nothing here opens a marking scheme, a card or a review
ledger: the papers are the eighty in `english-paper-inventory.json` (June 2010 to 2026, Higher and Ordinary,
Papers 1 and 2, and the deferred sittings), each checked against the sha256 the inventory records. This is the
denominator `reconcile.py english` counts the cards against.

The stored text order of these papers cannot be trusted (a work stored before the one printed above it, a line
drawn in overlapping pieces), so each line is rebuilt from where its letters sit on the page.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
INVENTORY = ('scripts', 'markbank', 'authored', 'english-paper-inventory.json')
RECORD = ('scripts', 'markbank', 'authored', 'english-printed-census.json')

MARK_END = re.compile(r'\(\s*(\d{1,3})\s*(?:marks?)?\s*\)\s*\.?\s*$', re.I)
EACH_PART = re.compile(r'Each\s+(?:part\s+|question\s+)?carries\s+(\d{1,3})\s+marks', re.I)
# "(ii)", and the 2010 Ordinary Paper 2 misprint "ii)" with no opening bracket.
ROMAN = re.compile(r'^\(?\s*(iii|ii|iv|i|v)\s*\)')
LETTER = re.compile(r'^\(\s*([a-d])\s*\)')
NUMBER = re.compile(r'^([1-9])\s?\.(?=\s|$)')
ROMANS = ['i', 'ii', 'iii', 'iv', 'v', '-']
LETTERS = ['a', 'b', 'c', 'd', '-']


class PaperError(AssertionError):
    pass


def page_lines(doc):
    """(page number, line text, starts-in-bold) for every printed line, top to bottom.

    Lines are rebuilt from the position of every printed character, not from the file's own text order: some
    papers store a page's blocks out of order (2015 Higher Paper 2 stores work D before work C; 2014 Ordinary
    Paper 2 stores half of one work after the next) and some draw a line in overlapping pieces (2011 Ordinary
    Paper 2, pages 11 to 16), so the stored order cannot be trusted and a piece's repeated letters are dropped.
    """
    out = []
    for index, page in enumerate(doc):
        chars = []
        for block in page.get_text('rawdict')['blocks']:
            for line in block.get('lines', []):
                # Upright text only: a rotated margin note is not a question line.
                if abs(line['dir'][0] - 1) > 0.01:
                    continue
                for span in line['spans']:
                    bold = bool(span['flags'] & 16) or 'bold' in span['font'].lower()
                    for ch in span['chars']:
                        c = ch['c'].replace('\xa0', ' ')
                        if not c.strip():
                            continue
                        x0, y0, x1, y1 = ch['bbox']
                        chars.append((ch['origin'][1], x0, x1, c, bold, span['size']))
        chars.sort(key=lambda t: (t[0], t[1]))
        rows = []
        for ch in chars:
            if rows and abs(rows[-1][0] - ch[0]) <= 2.5:
                rows[-1][1].append(ch)
            else:
                rows.append([ch[0], [ch]])
        for _, row in rows:
            row.sort(key=lambda t: t[1])
            text, last_x1, last = '', None, None
            for y, x0, x1, c, bold, size in row:
                if last is not None and c == last[3] and abs(x0 - last[1]) < 0.6:
                    continue  # the same letter drawn twice at one place
                if last_x1 is not None:
                    gap = x0 - last_x1
                    if gap > size * 1.2:
                        text += '   '
                    elif gap > size * 0.18:
                        text += ' '
                text += c
                last_x1, last = x1, (y, x0, x1, c)
            text = text.strip()
            if text:
                out.append((index + 1, text, row[0][4]))
    return out


class Node:
    __slots__ = ('label', 'kind', 'children', 'marks', 'page', 'each')

    def __init__(self, label, kind, page):
        self.label, self.kind, self.page = label, kind, page
        self.children, self.marks, self.each = [], None, None

    def child(self, label, kind, page):
        for node in self.children:
            if node.label == label and node.kind == kind:
                return node
        node = Node(label, kind, page)
        self.children.append(node)
        return node


def settle(node):
    """Sub-parts that share one printed tariff are one separately marked part: "(iii) (a) ... (b) ... (20)"
    prints a single mark after the last sub-part, so (iii) is the leaf. Sub-parts that each print a mark stay
    separate."""
    for child in node.children:
        settle(child)
    kids = node.children
    if len(kids) >= 2 and all(not k.children for k in kids) and kids[-1].marks is not None \
            and all(k.marks is None for k in kids[:-1]) and node.each is None:
        node.marks = kids[-1].marks
        node.children = []


def leaves_of(node, path=()):
    here = path + ((node.kind, node.label),)
    if not node.children:
        yield here, node
        return
    for child in node.children:
        yield from leaves_of(child, here)


def take_labels(text):
    """Leading printed labels of a line: an optional question number, then (a)-(d) and (i)-(v) in print order."""
    labels, rest = [], text
    match = NUMBER.match(rest)
    if match:
        labels.append(('number', match.group(1)))
        rest = rest[match.end():].lstrip()
    while True:
        roman, letter = ROMAN.match(rest), LETTER.match(rest)
        # "(i)" is a roman numeral here: English never letters a part as far as (i).
        if roman:
            labels.append(('roman', roman.group(1)))
            rest = rest[roman.end():].lstrip()
        elif letter:
            labels.append(('letter', letter.group(1)))
            rest = rest[letter.end():].lstrip()
        else:
            return labels, rest


def outline(lines, root, *, numbers=True):
    """Hang the printed labels of `lines` under `root`: number > first sub-label kind > second sub-label kind."""
    number = first = None
    first_kind = None
    current = root
    for page, text, _bold in lines:
        labels, _rest = take_labels(text)
        for kind, label in labels:
            if kind == 'number':
                if not numbers:
                    continue
                number = root.child(label, 'number', page)
                first, first_kind = None, None
                current = number
                continue
            parent = number if number is not None else root
            holder = parent if first is None or kind == first_kind else first
            # Labels are printed in order under their parent. One that is already there, or that skips ahead,
            # is a reference inside a sentence ("(a) above significantly influenced ..."), not a new part.
            series = ROMANS if kind == 'roman' else LETTERS
            done = [c.label for c in holder.children if c.kind == kind]
            if label != series[len(done)]:
                continue
            if holder is parent:
                first_kind = kind
                first = parent.child(label, kind, page)
                current = first
            else:
                current = first.child(label, kind, page)
        each = EACH_PART.search(text)
        if each:
            (number if number is not None else root).each = int(each.group(1))
        mark = MARK_END.search(text)
        if mark and current is not root and current.marks is None:
            current.marks = int(mark.group(1))
    settle(root)
    return root


# ------------------------------------------------------------------ Paper 1

TEXT_HEAD = re.compile(r'^TEXT\s+(1|2|3|I{1,3})\b(.*)$')
QUESTION_HEAD = re.compile(r'^QUESTION\s+([AB])\b\.?\s*(?:[–—-]\s*(\d{1,3})\s*marks)?', re.I)
TEXT_NUMBER = {'1': 1, '2': 2, '3': 3, 'I': 1, 'II': 2, 'III': 3}


def paper_1(doc, where):
    lines = page_lines(doc)
    # Composing: the page that prints "Each composition carries 100 marks."
    start = next((i for i, (_, t, _) in enumerate(lines) if re.search(r'Each composition carries\s+100\s+marks', t, re.I)), None)
    if start is None:
        raise PaperError(f'{where}: no "Each composition carries 100 marks" line')
    composing_page = lines[start][0]
    ordered = []
    for page, t, _ in lines[start:]:
        m = NUMBER.match(t)
        # Only the composing page's own list counts, in print order.
        if page == composing_page and m and m.group(1) == str(len(ordered) + 1):
            ordered.append(m.group(1))
    if ordered != list('1234567'):
        raise PaperError(f'{where}: composing titles read {ordered}, expected 1 to 7')

    text_no, mode = None, None
    blocks = []  # [text number, 'A'|'B', header marks, lines]
    for page, t, bold in lines[:start]:
        head = TEXT_HEAD.match(t)
        # A text's own heading ("TEXT 1 – ...", "TEXT I"), not a mention in a sentence.
        if head and (not head.group(2).strip() or re.match(r'^\s*[–—-]', head.group(2)) or bold):
            text_no, mode = TEXT_NUMBER[head.group(1)], None
            continue
        q = QUESTION_HEAD.match(t)
        if q and text_no and not re.match(r'^QUESTION\s+[AB]\s+(?:and|or|on|in)\b', t, re.I) \
                and (bold or re.fullmatch(r'QUESTION\s+[AB]\.?(?:\s*[–—-].*)?', t, re.I)):
            mode = q.group(1).upper()
            blocks.append([text_no, mode, int(q.group(2)) if q.group(2) else None, []])
            continue
        if mode and blocks:
            blocks[-1][3].append((page, t, bold))
    seen = [(b[0], b[1]) for b in blocks]
    expected = [(n, m) for n in (1, 2, 3) for m in ('A', 'B')]
    if seen != expected:
        raise PaperError(f'{where}: Question A/B blocks read {seen}, expected {expected}')
    leaves = []
    for number, mode, head_marks, body in blocks:
        if mode == 'B':
            marks = head_marks
            if marks is None:
                marks = next((int(m.group(1)) for _, t, _ in body for m in [MARK_END.search(t)] if m), None)
            leaves.append({'key': f't{number}-b', 'ref': f'Text {number} QB', 'marks': marks, 'page': body[0][0] if body else None})
            continue
        root = outline(body, Node(f't{number}', 'text', None), numbers=False)
        for path, node in leaves_of(root):
            parts = [label for kind, label in path[1:]]
            if not parts:
                raise PaperError(f'{where}: Text {number} Question A prints no parts')
            leaves.append({'key': f't{number}-a-' + '-'.join(parts), 'ref': f'Text {number} QA' + ''.join(f'({p})' for p in parts),
                           'marks': node.marks, 'page': node.page})
    for n in ordered:
        leaves.append({'key': f'composing-{n}', 'ref': f'Composing {n}', 'marks': 100, 'page': composing_page})
    return leaves


# ------------------------------------------------------------------ Paper 2

SECTION_HEADS = [
    ('single', re.compile(r'THE\s+SINGLE\s+TEXT')),
    ('comparative', re.compile(r'THE\s+COMPARATIVE\s+STUDY')),
    ('unseen', re.compile(r'UNSEEN\s+POE(?:M|TRY)')),
    ('prescribed', re.compile(r'PRESCRIBED\s+POE(?:TRY|MS?)')),
]
SECTION_MARKS = re.compile(r'\(\s*(\d{1,3})\s*MARKS\s*\)', re.I)
WORK_HEAD = re.compile(r'^([A-I])\.?(?:\s+(.*))?$')


def split_sections(lines, where):
    """The four parts of Paper 2, each from its own printed heading to the next, with the heading's tariff."""
    at = {}
    for index, (page, t, bold) in enumerate(lines):
        if page == 1:
            continue  # the cover lists the sections; the questions start on page 2
        for name, pattern in SECTION_HEADS:
            if name not in at and pattern.search(t) and (bold or t.isupper() or SECTION_MARKS.search(t)):
                at[name] = index
    missing = [name for name, _ in SECTION_HEADS if name not in at]
    if missing:
        raise PaperError(f'{where}: no printed heading for {missing}')
    order = sorted(at.items(), key=lambda kv: kv[1])
    if [name for name, _ in order] != ['single', 'comparative', 'unseen', 'prescribed']:
        raise PaperError(f'{where}: sections print in the order {[name for name, _ in order]}')
    out, tariff = {}, {}
    for (name, begin), end in zip(order, [i for _, i in order[1:]] + [len(lines)]):
        out[name] = lines[begin + 1:end]
        # The tariff is on the heading line or the line after it ("(60 MARKS)").
        for _, t, _ in lines[begin:begin + 3]:
            m = SECTION_MARKS.search(t)
            if m:
                tariff[name] = int(m.group(1))
                break
    return out, tariff


def split_works(lines, letters):
    """Blocks under the printed work / mode / poem letters: a bold line that is the letter, alone or with its title."""
    blocks, current = {}, None
    for page, t, bold in lines:
        head = WORK_HEAD.match(t)
        if head and head.group(1) in letters and head.group(1) not in blocks:
            title = (head.group(2) or '').strip()
            # In bold: "A", "A.", "A RELATIONSHIPS", "A      kitchenette building". Not in bold, only a letter set apart
            # from a title in capitals ("I   KING LEAR – William Shakespeare"): never a sentence that opens with "A".
            spaced = t[1:4] == '   ' or t[1:2] == '.'
            capitals = bool(re.match(r'^[A-Z][A-Z’\'?!,:.]+(?:\s|$)', title))
            # A poem headed by an extract ("A Lines 17 – 52 from A CHRISTMAS CHILDHOOD"): bold, the next letter due,
            # and a title in capitals somewhere in the line.
            due = head.group(1) == letters[len(blocks)] and bool(re.search(r'\b[A-Z]{4,}\b', title))
            if (bold and (not title or spaced or capitals or due)) or (not bold and spaced and capitals):
                current = head.group(1)
                blocks[current] = []
                continue
        if current:
            blocks[current].append((page, t, bold))
    return blocks


def describe(path):
    return ''.join(f'({label})' for kind, label in path)


def numbered_leaves(body, section_key, section_ref, where, default_marks=None):
    root = outline(body, Node(section_key, 'section', None))
    out = []
    for path, node in leaves_of(root):
        labels = path[1:]
        if not labels or labels[0][0] != 'number':
            raise PaperError(f'{where}: {section_ref} prints a part outside a numbered question: {labels}')
        number, subs = labels[0][1], labels[1:]
        marks = node.marks
        if marks is None:
            # "Answer ONE of the following: [Each part carries 30 marks]", or the block's own "Each question carries".
            owner = next((c for c in root.children if c.label == number), None)
            marks = (owner.each if owner is not None else None) or root.each or default_marks
        out.append({'key': f'{section_key}-q{number}' + ''.join(f'-{label}' for _, label in subs),
                    'ref': f'{section_ref} Q{number}' + describe(subs), 'marks': marks, 'page': node.page})
    return out


def paper_2(doc, level, where):
    lines = page_lines(doc)
    sections, tariff = split_sections(lines, where)
    leaves = []

    single = split_works(sections['single'], 'ABCDEFGHI')
    if not single:
        raise PaperError(f'{where}: no Single Text works read')
    for letter in sorted(single):
        body = single[letter]
        if level == 'hl':
            root = outline(body, Node(letter, 'work', None), numbers=False)
            for path, node in leaves_of(root):
                parts = [label for _, label in path[1:]]
                if not parts:
                    raise PaperError(f'{where}: Single Text {letter} prints no parts')
                leaves.append({'key': f'single-{letter.lower()}-' + '-'.join(parts),
                               'ref': f'Single Text {letter}' + ''.join(f'({p})' for p in parts),
                               'marks': node.marks if node.marks is not None else tariff.get('single'), 'page': node.page})
        else:
            leaves += numbered_leaves(body, f'single-{letter.lower()}', f'Single Text {letter}', where)

    modes = split_works(sections['comparative'], 'ABCD')
    if not modes:
        raise PaperError(f'{where}: no Comparative modes read')
    for letter in sorted(modes):
        leaves += numbered_leaves(modes[letter], f'comparative-{letter.lower()}', f'Comparative {letter}', where)

    leaves += numbered_leaves(sections['unseen'], 'unseen', 'Unseen Poetry', where)

    if level == 'hl':
        numbers = []
        for page, t, _ in sections['prescribed']:
            m = NUMBER.match(t)
            if m and m.group(1) == str(len(numbers) + 1):
                numbers.append((m.group(1), page))
        for n, page in numbers:
            leaves.append({'key': f'prescribed-{n}', 'ref': f'Prescribed Poetry Q{n}', 'marks': tariff.get('prescribed', 50), 'page': page})
    else:
        poems = split_works(sections['prescribed'], 'ABCDEFGH')
        if not poems:
            raise PaperError(f'{where}: no Prescribed Poetry poems read')
        for letter in sorted(poems):
            leaves += numbered_leaves(poems[letter], f'prescribed-{letter.lower()}', f'Prescribed Poetry {letter}', where)
    return leaves


def read_paper(path, year, level, paper, deferred=False):
    where = f"{year} {level.upper()} Paper {paper}{' (deferred)' if deferred else ''}"
    with fitz.open(path) as doc:
        rows = paper_1(doc, where) if paper == 1 else paper_2(doc, level, where)
    prefix = f"english-{year}-{level}{'-deferred' if deferred else ''}-p{paper}-"
    head = f'{year} {level.upper()} Paper {paper} '
    tail = ' — Deferred sitting' if deferred else ''
    seen = set()
    for row in rows:
        row['id'] = prefix + row.pop('key')
        row['questionRef'] = head + row.pop('ref') + tail
        if row['id'] in seen:
            raise PaperError(f'{where}: {row["id"]} read twice')
        seen.add(row['id'])
    return rows


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def printed_papers():
    """Each inventory paper with its printed parts, or with `error` when it could not be read.

    A paper that is missing, is not the file the inventory names, or does not read is reported as unread and
    contributes no parts: it never makes the total smaller without saying so.
    """
    with open(os.path.join(ROOT, *INVENTORY), encoding='utf-8') as handle:
        inventory = json.load(handle)['papers']
    papers = []
    for record in inventory:
        level = {'higher': 'hl', 'ordinary': 'ol'}[record['level']]
        deferred = record.get('sitting') == 'deferred'
        source = record['questionPaper']
        paper = {'id': record['id'], 'year': record['year'], 'level': level, 'paper': record['paper'],
                 'deferred': deferred, 'file': source['path'], 'sha256': source['sha256'], 'parts': []}
        path = os.path.join(ROOT, source['path'])
        if not os.path.exists(path):
            paper['error'] = f"paper not found: {source['path']}"
        elif sha256_of(path) != source['sha256']:
            paper['error'] = f"not the paper the inventory names (sha256 differs): {source['path']}"
        else:
            try:
                paper['parts'] = read_paper(path, record['year'], level, record['paper'], deferred=deferred)
            except (PaperError, RuntimeError, ValueError) as problem:
                paper['error'] = f'the printed paper did not read: {problem}'
        papers.append(paper)
    return papers


def census_papers():
    """The rows `paper_census.census('english')` returns: one per paper, one leaf per printed part."""
    rows = []
    for paper in printed_papers():
        row = {
            'year': paper['year'], 'level': paper['level'],
            'paper': f"Paper {paper['paper']}" + (' (deferred sitting)' if paper['deferred'] else ''),
            'leafCount': len(paper['parts']),
            'leaves': [{'key': [part['id']], 'label': part['questionRef'], 'text': '', 'status': 'printed',
                        'marks': part['marks']} for part in paper['parts']],
            'marksSum': None, 'marksQuestions': 0, 'flags': [],
        }
        if paper.get('error'):
            row['error'] = paper['error']
        rows.append(row)
    return rows


def record_of(papers):
    """The committed record: every paper's printed parts as [id, printed reference, marks]."""
    return {
        'rule': 'Read from the printed question papers alone by english_printed.py; never edited by hand. '
                'One row per printed, separately marked part.',
        'paperCount': len(papers),
        'partCount': sum(len(paper['parts']) for paper in papers),
        'papers': [{'id': paper['id'], 'file': paper['file'], 'sha256': paper['sha256'],
                    'parts': [[part['id'], part['questionRef'], part['marks']] for part in paper['parts']]}
                   for paper in papers],
    }


def main(argv):
    papers = printed_papers()
    unread = [paper for paper in papers if paper.get('error')]
    for paper in papers:
        print(f"{paper['id']}: " + (f"UNREAD, {paper['error']}" if paper.get('error')
                                     else f"{len(paper['parts'])} printed parts"))
    print(f"{len(papers) - len(unread)} of {len(papers)} papers read, "
          f"{sum(len(paper['parts']) for paper in papers)} printed parts")
    if unread:
        return 1
    path = os.path.join(ROOT, *RECORD)
    text = json.dumps(record_of(papers), ensure_ascii=False, indent=1) + '\n'
    if '--write' in argv:
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(text)
        print(f'wrote {os.path.relpath(path, ROOT)}')
    elif '--check' in argv:
        if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
            print(f'stale {os.path.relpath(path, ROOT)}; run english_printed.py --write', file=sys.stderr)
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
