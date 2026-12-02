#!/usr/bin/env python3
"""Shared machinery for independently reviewed Geography sittings.

A reviewed sitting is described by a hand-written ledger module
(``geography_review_<year>_<hl|ol>.py``) recording, for every separately
priced task, the printed boundary, the published tariff, the canonical topic,
the Topic Atlas topics, the official sources the task needs and every finite
printed route. The ledger never types examination wording: it names VERBATIM
anchors, and this module lifts the question text from the question paper and
the marking guidance from the marking scheme between those anchors. A missing
or ambiguous anchor, a tariff that no scheme line prints, a criterion total
that does not equal the printed task tariff, or a task total that does not
equal the paper's printed question tariff stops generation.
"""

from __future__ import annotations

import difflib
import hashlib
import itertools
import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

import fitz
from geography_audit_20261201 import apply as apply_audit_repair


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
PAPER_ROOT = os.path.join(ROOT, 'examiner-reports', 'geography', 'papers')
# Crops of official documents bound to cards, rendered by geography_figures.py.
FIGURE_ROOT = os.path.join(ROOT, 'public', 'exam-figures', 'geography', 'markbank')
FIGURE_URL = '/exam-figures/geography/markbank/'
SCHEME_ROOT = os.path.join(ROOT, 'examiner-reports', 'geography', 'schemes')
CORPUS_ROOT = os.path.join(ROOT, 'paper-trail-corpus', 'exampapers')
MARKING_ROOT = os.path.join(ROOT, 'paper-trail-corpus', 'markingschemes')
# The SEC's deferred sittings (2022-2025) are papers of their own, harvested
# beside June's; Paper Trail files each booklet as "<fileid>-deferred.pdf".
DEFERRED_CORPUS_ROOT = os.path.join(ROOT, 'paper-trail-corpus', 'deferredexams')
DEFERRED_MARKING_ROOT = os.path.join(ROOT, 'paper-trail-corpus', 'deferredmarkingschemes')
# A deferred card's reference is June's form plus this, after any route label.
DEFERRED_REF = ' — Deferred sitting'
LEVEL_CODE = {'higher': 'A', 'ordinary': 'G'}

LEVEL_SHORT = {'higher': 'hl', 'ordinary': 'ol'}
LEVEL_REF = {'higher': 'HL', 'ordinary': 'OL'}

# Symbol-font glyphs the SEC PDFs use for ticks and bullets. They are mapped
# to their printed meaning, never deleted, so "ticking (✓)" survives.
GLYPHS = {
    '\u27a2': '•',  # the arrowhead bullet some schemes print
    '\uf050': '✓',  # the Wingdings 2 tick the 2022 papers print in "ticking (✓)"
    '\uf020': ' ',  # the Symbol-font space set after a bullet
    '': '✓', '': '•', '': '•', '': '•', '': '•',
    '­': '', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl',
    'ﬃ': 'ffi', 'ﬄ': 'ffl', '\xa0': ' ', ' ': ' ',
    ' ': ' ', '‐': '-', '‑': '-', '‒': '-', '−': '-',
}


def clean(value: str) -> str:
    for bad, good in GLYPHS.items():
        value = value.replace(bad, good)
    return value


def compact(value: str) -> str:
    return re.sub(r'\s+', ' ', clean(value)).strip()


def sha256(path: str) -> str:
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def slug(value: str, limit: int = 72) -> str:
    value = unicodedata.normalize('NFKD', value)
    value = ''.join(char for char in value if not unicodedata.combining(char))
    value = value.lower().replace('’', '').replace("'", '')
    value = re.sub(r'[^a-z0-9]+', '-', value).strip('-')
    return value[:limit].rstrip('-') or 'route'


# Symbol-font glyphs whose ToUnicode some scheme gets wrong (the 2014 schemes
# print the Wingdings arrowhead bullet as "¾"), keyed by font family and glyph
# id. Derived from the corpus by geography_glyphs.py, never typed.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'glyphmap-geography.json'), encoding='utf-8') as _handle:
    GLYPH_IDS = {family: {int(gid): row['char'] for gid, row in ids.items()}
                 for family, ids in json.load(_handle).items()}


def _undecoded(code: int) -> bool:
    return code == 0xFFFD or 0x0100 < code < 0x2000


class Document:
    """One SEC PDF read as compacted page text and as printed lines."""

    def __init__(self, path: str):
        if not os.path.exists(path):
            raise AssertionError(f'missing source PDF {os.path.relpath(path, ROOT)}')
        self.path = path
        self.doc = fitz.open(path)
        self._text: dict[int, str] = {}
        self._repairs: dict[int, dict[tuple[float, float], str]] = {}

    def glyph_repairs(self, page: int) -> dict[tuple[float, float], str]:
        """Drawing origin -> character for each glyph on the page that the
        text layer fails to decode and the derived glyph-id map names."""
        if page not in self._repairs:
            out: dict[tuple[float, float], str] = {}
            for trace in self.doc[page - 1].get_texttrace():
                name = trace['font'].split('+')[-1]
                ids = next((ids for family, ids in GLYPH_IDS.items()
                            if name.startswith(family)), None)
                if not ids:
                    continue
                for code, gid, origin, _bbox in trace['chars']:
                    if gid in ids and _undecoded(code):
                        out[tuple(origin)] = ids[gid]
            self._repairs[page] = out
        return self._repairs[page]

    def __len__(self) -> int:
        return len(self.doc)

    def page_text(self, page: int) -> str:
        if page not in self._text:
            raw = self.doc[page - 1].get_text('text', sort=True)
            # A compound word broken at its own hyphen ("six-" / "figure") is
            # one printed word: keep the hyphen, drop the line break.
            raw = re.sub(r'(?<=[A-Za-z])-[ \t]*\n[ \t]*(?=[a-z])', '-', raw)
            self._text[page] = compact(raw)
        return self._text[page]

    def lift(self, page: int, start: str, end: str | None = None,
             nth: int | None = None) -> str:
        """The printed text from ``start`` through ``end`` (both inclusive).

        ``nth`` picks one occurrence of an anchor the page prints more than
        once; without it the anchor must be unique on the page."""
        text = self.page_text(page)
        start = compact(start)
        hits = [m.start() for m in re.finditer(re.escape(start), text)]
        if nth is None and len(hits) != 1:
            raise AssertionError(
                f'{os.path.basename(self.path)} p{page}: start anchor {start!r} '
                f'found {len(hits)} times')
        if nth is not None and len(hits) <= nth:
            raise AssertionError(
                f'{os.path.basename(self.path)} p{page}: start anchor {start!r} '
                f'has no occurrence {nth}')
        begin = hits[nth or 0]
        if end is None:
            return text[begin:begin + len(start)]
        end = compact(end)
        stop = text.find(end, begin)
        if stop < 0:
            raise AssertionError(
                f'{os.path.basename(self.path)} p{page}: end anchor {end!r} '
                f'not found after {start!r}')
        return text[begin:stop + len(end)]

    def lines(self, page: int, clip: tuple[float, float, float, float] | None = None
              ) -> list[str]:
        """Printed lines in reading order, with same-baseline cells joined and
        wrapped bullet continuations folded into their bullet."""
        pdf_page = self.doc[page - 1]
        rect = None
        if clip is not None:
            w, h = pdf_page.rect.width, pdf_page.rect.height
            rect = fitz.Rect(clip[0] * w, clip[1] * h, clip[2] * w, clip[3] * h)
        fragments: list[tuple[float, float, float, str, float]] = []
        repairs = self.glyph_repairs(page)
        # A page with an undecoded glyph is read character by character so
        # each one is replaced at its own drawing origin; every other page
        # reads exactly as before.
        mode = 'rawdict' if repairs else 'dict'

        def span_text(span: dict[str, Any]) -> str:
            if mode == 'dict':
                return span['text']
            return ''.join(repairs.get(tuple(char['origin']), char['c']) for char in span['chars'])

        for block in pdf_page.get_text(mode, clip=rect)['blocks']:
            for line in block.get('lines', ()):
                text = clean(''.join(span_text(span) for span in line['spans']))
                if text.strip():
                    # The text's own baseline: a raised ordinal ("3rd") lifts
                    # the line's box but not its baseline.
                    base = max(span['origin'][1] for span in line['spans'])
                    fragments.append((line['bbox'][1], line['bbox'][0],
                                      line['bbox'][3], text, base))
        fragments.sort()
        rows: list[list[Any]] = []
        for top, left, bottom, text, base in fragments:
            # One printed row: tops within 2.5pt, or a lone bullet glyph on the
            # baseline of the line beside it (whose superscript raised its top).
            lone = text.strip() == '•' or [c for _, c in rows[-1][2]] == ['•'] if rows else False
            if rows and (abs(rows[-1][0] - top) <= 2.5
                         or (lone and abs(rows[-1][4] - base) <= 1.0)):
                rows[-1][2].append((left, text))
                rows[-1][3] = max(rows[-1][3], bottom)
            else:
                rows.append([top, left, [(left, text)], bottom, base])
        out: list[tuple[float, float, float, str, bool]] = []
        for top, _left, cells, bottom, _base in rows:
            cells.sort()
            # A wrapped line is sometimes set at the bullet's x with leading
            # spaces standing in for the indent.
            padded = bool(re.match(r'^ {3,}\S', cells[0][1]))
            # Separate printed cells of one row (an allocation and its marks)
            # with a visible divider; the words of each cell are untouched.
            joined = ' · '.join(c for c in (compact(text) for _, text in cells) if c)
            # A bullet glyph set as its own cell belongs to the text beside it.
            joined = re.sub(r'^• · ', '• ', joined)
            joined = re.sub(r'^•(?=\S)', '• ', joined)
            if joined:
                out.append((cells[0][0], top, bottom, joined, padded))
        merged: list[str] = []
        bullet_x: float | None = None
        last_bottom = 0.0
        for left, top, bottom, text, padded in out:
            if text.startswith('•'):
                bullet_x = left
                merged.append(text)
            elif (bullet_x is not None and merged and merged[-1].startswith('•')
                  and (bullet_x + 8 <= left <= bullet_x + 40
                       or (padded and abs(left - bullet_x) < 4))
                  and top - last_bottom < 9
                  and not re.fullmatch(r'\[\d+m\]|\d{1,2}', text)):
                # A wrapped bullet continues at the text indent, directly
                # below; a table or page number after a gap is not part of it.
                merged[-1] = f'{merged[-1]} {text}'
            else:
                bullet_x = None
                merged.append(text)
            last_bottom = bottom
        return merged

    def table_rows(self, page: int, start: str, end: str | None = None) -> str:
        """The printed rows from the one holding ``start`` through the one
        holding ``end``, every cell divided by " · " and nothing retyped."""
        lines = self.lines(page)
        start = compact(start)
        hits = [i for i, line in enumerate(lines) if start in line]
        if len(hits) != 1:
            raise AssertionError(
                f'{os.path.basename(self.path)} p{page}: row {start!r} in {len(hits)} lines')
        last = hits[0]
        if end is not None:
            end = compact(end)
            later = [i for i in range(hits[0], len(lines)) if end in lines[i]]
            if not later:
                raise AssertionError(
                    f'{os.path.basename(self.path)} p{page}: row end {end!r} '
                    f'not found after {start!r}')
            last = later[0]
        return ' · '.join(lines[hits[0]:last + 1])

    def table_lines(self, page: int, start: str) -> list[str]:
        """Rows of the ruled table whose first row holds ``start``."""
        start = compact(start)
        found = []
        for table in self.doc[page - 1].find_tables().tables:
            rows = [[compact(cell or '') for cell in row] for row in table.extract()]
            if rows and start in ' '.join(rows[0]):
                found.append([' · '.join(cell for cell in row if cell) for row in rows])
        if len(found) != 1:
            raise AssertionError(
                f'{os.path.basename(self.path)} p{page}: table {start!r} found {len(found)}')
        return [row for row in found[0] if row]

    def line_slice(self, page: int, start: str, end: str | None,
                   clip: tuple[float, float, float, float] | None = None,
                   after: str | None = None, keep_digits: bool = False) -> list[str]:
        """Printed lines from the one holding ``start`` up to (excluding) the
        first later line holding ``end``; to the page foot when ``end`` is None.

        ``after`` scopes the search to lines after a unique block heading, for
        a scheme that prints the same allocation line under several questions."""
        lines = self.lines(page, clip)
        start = compact(start)
        offset = 0
        if after is not None:
            heads = [i for i, line in enumerate(lines) if compact(after) in line]
            if len(heads) != 1:
                raise AssertionError(
                    f'{os.path.basename(self.path)} p{page}: block {after!r} '
                    f'in {len(heads)} lines')
            offset = heads[0]
        hits = [i for i, line in enumerate(lines) if i >= offset and start in line]
        if not hits or (after is None and len(hits) != 1):
            raise AssertionError(
                f'{os.path.basename(self.path)} p{page}: scheme start {start!r} '
                f'in {len(hits)} lines')
        first = hits[0]
        if end is None:
            last = len(lines)
        else:
            end = compact(end)
            later = [i for i in range(first + 1, len(lines)) if end in lines[i]]
            if not later:
                raise AssertionError(
                    f'{os.path.basename(self.path)} p{page}: scheme end {end!r} '
                    f'not found after {start!r}')
            last = later[0]
        out = lines[first:last]
        # Page furniture: a bare printed page number or the running footer
        # ("Leaving Certificate Examination 2025" / "Geography – Higher level,
        # Part Two · 31") is never guidance. A slice that ends above the page
        # foot may keep bare numerals ('keep_digits'): 2010 HL Part One Q9(ii)
        # prints its second answer as a lone "2".
        furniture = (r'Leaving Certificate Examination \d{4}|Page \d+ of \d+|'
                     r'Geography\s*[–-]\s*(?:Higher|Ordinary) level,.*')
        if not keep_digits:
            furniture = r'\d{1,2}|' + furniture
        return [line for line in out if not re.fullmatch(furniture, line)]


@dataclass(frozen=True)
class Lift:
    """A verbatim span of the question paper.

    ``row`` lifts the printed table rows from the one holding ``start``
    through the one holding ``end`` as one line, each printed cell kept and
    divided by " · " (a table pool the paper prints as cells, not bullets).

    ``table`` lifts the ruled table whose first row holds ``start``, read
    cell by cell (one line per printed row), for a term list whose wrapped
    cell ("Magma / chamber") the text layer splits across baselines."""
    page: int
    start: str
    end: str | None = None
    booklet: int | None = None
    nth: int | None = None
    row: bool = False
    table: bool = False


@dataclass(frozen=True)
class SchemeSlice:
    page: int
    start: str
    end: str | None
    clip: tuple[float, float, float, float] | None = None
    after: str | None = None
    table: bool = False
    keep_digits: bool = False


@dataclass(frozen=True)
class Figure:
    """A crop of one official SEC document, bound to a card.

    geography_figures.py renders it to FIGURE_ROOT/<name>.png from
    ``document`` ('paper' for the task's booklet, 'scheme', or a companion
    kind: 'map', 'legend', 'aerial'), one-based ``page`` and ``rect`` in PDF
    points (x0, y0, x1, y1). The card records the file's MD5, so a changed
    crop fails ``geography_cards.py --check``. A ``solution`` crop (the
    scheme's own answer drawing) is held back until the scheme is revealed.
    ``alt`` describes what is visible and never names the answer."""
    name: str
    document: str
    page: int
    rect: tuple[float, float, float, float]
    alt: str
    attribution: str
    solution: bool = False


def figure_record(figure: Figure) -> dict[str, Any]:
    path = os.path.join(FIGURE_ROOT, f'{figure.name}.png')
    if not os.path.exists(path):
        raise AssertionError(f'{figure.name}: crop not rendered; run geography_figures.py --write')
    with open(path, 'rb') as handle:
        digest = hashlib.md5(handle.read()).hexdigest()
    return {'candId': figure.name, 'src': FIGURE_URL + f'{figure.name}.png', 'srcHash': digest,
            'alt': figure.alt, 'lettersVisible': [], 'attribution': figure.attribution,
            **({'solution': True} if figure.solution else {})}


@dataclass(frozen=True)
class Criterion:
    label: str
    max: int
    permitted: tuple[int, ...]
    kind: str  # 'exact' | 'srp'
    lines: tuple[str, ...]  # anchors; each must hit exactly one sliced scheme line


@dataclass(frozen=True)
class Route:
    slug: str
    label: str
    card_id: str
    legacy: bool
    replace: tuple[tuple[str, str], ...] = ()
    keep_bullets: tuple[str, ...] | None = None
    prompt: tuple[Lift, ...] | None = None
    scheme: tuple[SchemeSlice, ...] | None = None
    criteria: tuple[Criterion, ...] | None = None
    topic: str | None = None
    atlas: tuple[str, ...] | None = None
    # A route whose printed choice is the evidence itself ("the aerial
    # photograph OR the Ordnance Survey map") carries only that evidence.
    sources: tuple[str, ...] | None = None
    # Card ids this route's card absorbs: shipped combination cards of a
    # choose-N-of-M pool that is now one card (choice is not a route).
    absorbs: tuple[str, ...] = ()


@dataclass(frozen=True)
class Task:
    key: str
    part: int
    question: str           # printed number: '2', '2B', '13'
    sub: str                # printed part address: '', '(i)', '(ii)(a)'
    marks: int
    page: int               # paper page holding the ask
    title: Lift
    prompt: tuple[Lift, ...]
    scheme: tuple[SchemeSlice, ...]
    criteria: tuple[Criterion, ...]
    topic: str
    atlas: tuple[str, ...]
    sources: tuple[str, ...]
    card_id: str
    legacy: bool
    stem: tuple[Lift, ...] = ()
    routes: tuple[Route, ...] = ()
    row_labels: tuple[Lift | None, ...] = ()
    # A short factual note shown with the scheme (how to use this guide), for
    # a fact about the sitting's sources or allocation the student needs.
    note: str = ''
    # A crop of an official document shown on the card (see Figure).
    figure: Figure | None = None
    # A crop of the question paper's own print of the ask (instruction,
    # printed terms and diagram), shown before the reveal in place of the
    # typeset stem; never a solution.
    question_figure: Figure | None = None
    # Marks the paper prints that the published scheme allocates to no line
    # (2020 OL 9C prices 27 of its printed 30). They stay in the printed
    # total, are never derived into a criterion, and require a note.
    unpriced: int = 0
    # Card ids absorbed by this task's single card (see Route.absorbs).
    absorbs: tuple[str, ...] = ()


def sums(*options: Sequence[int]) -> tuple[int, ...]:
    """Every total reachable by awarding one value from each printed line."""
    totals = {0}
    for values in options:
        totals = {total + value for total in totals for value in values}
    return tuple(sorted(totals))


def steps(maximum: int, step: int) -> tuple[int, ...]:
    return tuple(range(0, maximum + 1, step))


def evens(maximum: int, step: int = 2) -> tuple[int, ...]:
    return tuple(range(0, maximum + 1, step))


def upto(maximum: int) -> tuple[int, ...]:
    return tuple(range(0, maximum + 1))


def srp(label: str, count: int, line: str | Sequence[str], value: int = 2) -> Criterion:
    lines = (line,) if isinstance(line, str) else tuple(line)
    return Criterion(label, count * value, evens(count * value, value), 'srp', lines)


def fixed(label: str, marks: int, line: str | Sequence[str],
          permitted: Sequence[int] | None = None, kind: str = 'exact') -> Criterion:
    lines = (line,) if isinstance(line, str) else tuple(line)
    return Criterion(label, marks, tuple(permitted) if permitted else (0, marks), kind, lines)


def pool(id_prefix: str, items: Sequence[str], k: int) -> tuple[str, tuple[str, ...]]:
    """Choice is not a route: a printed choose-k-of-M pool (k >= 2) is ONE card.

    Returns the id of the first printed combination (kept so saved progress
    survives) and the ids of every other combination, which that card absorbs."""
    if k < 2:
        raise AssertionError('a choose-one pool is a route per printed option')
    combos = ['-'.join(slug(item, 34) for item in combo)
              for combo in itertools.combinations(items, k)]
    return id_prefix + combos[0], tuple(id_prefix + combo for combo in combos[1:])


def ref_label(year: int, level: str, task: Task) -> str:
    return f'{year} {LEVEL_REF[level]} Part {task.part} Q{task.question}{task.sub}'


@dataclass
class Sitting:
    year: int
    level: str
    papers: dict[int, Document]
    scheme: Document
    deferred: bool = False

    @classmethod
    def open(cls, year: int, level: str, deferred: bool = False) -> 'Sitting':
        """The sitting's official documents: the examiner-reports copies where
        they exist (2021-2026), else the harvested Paper Trail corpus. From 2020
        Part One and Part Two are separate booklets (042, 043); before 2020 one
        booklet (000) printed both, so both parts read the same document. A
        deferred sitting reads its own booklets and scheme from the deferred
        corpus."""
        short, code = LEVEL_SHORT[level], LEVEL_CODE[level]
        if deferred:
            return cls(year=year, level=level, deferred=True, papers={
                part: Document(os.path.join(DEFERRED_CORPUS_ROOT, str(year),
                                            f'LC005{code}LP04{part + 1}EV.pdf'))
                for part in (1, 2)}, scheme=Document(os.path.join(
                    DEFERRED_MARKING_ROOT, str(year), f'LC005{code}LP000EV.pdf')))

        def paper_path(part: int) -> str:
            copy = os.path.join(PAPER_ROOT, f'{year}-{short}-04{part + 1}-paper.pdf')
            if os.path.exists(copy):
                return copy
            booklet = os.path.join(CORPUS_ROOT, str(year), f'LC005{code}LP04{part + 1}EV.pdf')
            if os.path.exists(booklet):
                return booklet
            return os.path.join(CORPUS_ROOT, str(year), f'LC005{code}LP000EV.pdf')

        papers: dict[int, Document] = {}
        for part in (1, 2):
            path = paper_path(part)
            shared = [document for document in papers.values() if document.path == path]
            papers[part] = shared[0] if shared else Document(path)
        scheme = os.path.join(SCHEME_ROOT, f'{year}-{short}.pdf')
        if not os.path.exists(scheme):
            scheme = os.path.join(MARKING_ROOT, str(year), f'LC005{code}LP000EV.pdf')
        return cls(year=year, level=level, papers=papers, scheme=Document(scheme))

    def lift(self, part: int, item: Lift) -> str:
        if item.table:
            return '\n'.join(self.papers[item.booklet or part].table_lines(item.page, item.start))
        if item.row:
            return self.papers[item.booklet or part].table_rows(
                item.page, item.start, item.end)
        return self.papers[item.booklet or part].lift(
            item.page, item.start, item.end, item.nth)

    def scheme_lines(self, piece: SchemeSlice) -> list[str]:
        if piece.table:
            return self.scheme.table_lines(piece.page, piece.start)
        return self.scheme.line_slice(
            piece.page, piece.start, piece.end, piece.clip, piece.after, piece.keep_digits)


FURNITURE = re.compile(r'\[\d+m\]|(?:Sub\s*[-–]?\s*total|Total)\s+\d+m|\d{1,2}')
JOINERS = {'the', 'of', 'and', 'for', 'to', 'be', 'a', 'an', 'awarded', 'out', 'can', 'in',
           'on', 'with', 'from', 'than', 'that', 'by', 'or', 'labelling'}


def clean_directions(lines: list[str]) -> list[str]:
    """Scheme directions as printed, with tariff furniture removed and lines
    the PDF wrapped mid-sentence rejoined."""
    out: list[str] = []
    for line in lines:
        if FURNITURE.fullmatch(line):
            continue
        if (out and not re.search(r'[.:;!?)]$', out[-1]) and not line.startswith('•')
                and (line[:1].islower() or out[-1].split()[-1].lower() in JOINERS)):
            out[-1] = f'{out[-1]} {line}'
        else:
            out.append(line)
    return out


ECHO_LABEL = re.compile(r'^\((i|ii|iii|iv|v|vi|vii|viii|ix|x)\)\s*(?:·\s*)?')


def _words(value: str) -> list[str]:
    return re.sub(r'[^\w]+', ' ', value.lower()).split()


def repeats_question(direction: str, question: str) -> bool:
    """Whether a scheme line only reprints the card's own question.

    Several schemes (most 2017-2021 Ordinary) print each question again above
    its allocation. Shown as an examiner direction that is the question twice.
    A line repeats the question when, without its part label, it is one of the
    question's printed lines (a bullet item too), or a run of at least four of
    its words (the scheme wraps a question line across two of its own), or,
    labelled with a part the question prints, at least three quarters of its
    words follow the question's in order (the scheme's reprint words a
    question slightly differently: "in detail", "expenditure" for "amount")."""
    said = _words(ECHO_LABEL.sub('', direction.strip()))
    if not said:
        return False
    asked = _words(question)
    run = ' '.join(said)
    lines = {' '.join(_words(ECHO_LABEL.sub('', line.strip()))) for line in question.splitlines()}
    if run in lines or (len(said) >= 4 and f' {run} ' in f" {' '.join(asked)} "):
        return True
    label = ECHO_LABEL.match(direction.strip())
    printed = set(re.findall(r'(?m)^\((i|ii|iii|iv|v|vi|vii|viii|ix|x)\)', question))
    if label and label.group(1) in printed and len(said) >= 4:
        matcher = difflib.SequenceMatcher(None, said, asked, autojunk=False)
        return sum(block.size for block in matcher.get_matching_blocks()) >= 0.75 * len(said)
    return False


def display(text: str) -> str:
    """Restore the paper's line structure for bullets and lettered items."""
    text = re.sub(r'\s*•\s*', '\n• ', text)
    text = re.sub(r'\s+(?=\((?:a|b|c|d)\)\s)', '\n', text)
    # A superscript unit loses its raise in the text layer ("km2").
    text = re.sub(r'\bkm2\b', 'km²', text)
    # So does the raised "o" the paper prints as a degree sign ("(oC)").
    text = text.replace('(oC)', '(°C)')
    return text.strip()


def build_task_cards(sitting: Sitting, task: Task, fileid: str,
                     companions: dict[str, dict[str, Any]],
                     topic_ids: set[str]) -> list[dict[str, Any]]:
    """Every practice card for one reviewed task (one per finite route)."""
    year, level = sitting.year, sitting.level
    title = sitting.lift(task.part, task.title)
    stem_parts = [sitting.lift(task.part, item) for item in task.stem]
    def prompt_for(items: Sequence[Lift]) -> str:
        return '\n'.join(display(sitting.lift(task.part, item)) for item in items)
    if task.marks <= 0:
        raise AssertionError(f'{task.key}: no tariff')
    routes = task.routes or (Route('', '', task.card_id, task.legacy),)
    if task.routes and task.routes[0].card_id != task.card_id:
        raise AssertionError(f'{task.key}: the first route must keep the task id')
    cards = []
    for route in routes:
        # The card shows the printed question verbatim. A choose-ONE route
        # names its printed option in questionRef; it never trims or rewrites
        # the printed text. Both anchors are still checked against the paper.
        text = prompt_for(route.prompt or task.prompt)
        for old, _option in route.replace:
            if text.count(old) != 1:
                raise AssertionError(f'{task.key} {route.slug}: route text {old!r} '
                                     f'found {text.count(old)} times')
        if route.keep_bullets is not None:
            if len(route.keep_bullets) != 1:
                raise AssertionError(
                    f'{task.key} {route.slug}: a choose-N-of-M pool (N >= 2) is one '
                    'card, not a route per combination')
            bullets = [line for line in text.splitlines() if line.startswith('• ')]
            keep = [f'• {item}' for item in route.keep_bullets]
            if not set(keep) <= set(bullets):
                raise AssertionError(f'{task.key} {route.slug}: {keep} not in {bullets}')
        scheme_slices = route.scheme or task.scheme
        lines: list[str] = []
        for piece in scheme_slices:
            lines.extend(sitting.scheme_lines(piece))
        criteria = route.criteria or task.criteria
        if task.unpriced < 0 or (task.unpriced and not task.note):
            raise AssertionError(f'{task.key}: an unpriced remainder needs a note saying so')
        if sum(c.max for c in criteria) + task.unpriced != task.marks:
            raise AssertionError(
                f'{task.key} {route.slug}: criteria total '
                f'{sum(c.max for c in criteria)} + unpriced {task.unpriced} '
                f'!= printed tariff {task.marks}')
        used: set[int] = set()
        criteria_out = []
        row_labels = [None if item is None else sitting.lift(task.part, item)
                      for item in task.row_labels]
        if row_labels and len(row_labels) != len(criteria):
            raise AssertionError(f'{task.key}: {len(row_labels)} printed rows for '
                                 f'{len(criteria)} scheme rows')
        for index, criterion in enumerate(criteria, start=1):
            if (min(criterion.permitted) != 0 or max(criterion.permitted) != criterion.max
                    or len(set(criterion.permitted)) != len(criterion.permitted)):
                raise AssertionError(f'{task.key}: bad permitted marks for {criterion.label}')
            guidance = []
            for anchor in criterion.lines:
                # '=' demands the whole printed line, for a line that is also
                # a substring of its neighbour ("2 + 2 marks"); '?' marks a
                # heading only some of the scheme's pages print.
                optional = anchor.startswith('?')
                anchor = anchor.lstrip('?')
                # '@n' picks the nth of several identical printed lines.
                nth = None
                if re.search(r'@\d+$', anchor):
                    anchor, nth = anchor.rsplit('@', 1)
                    nth = int(nth)
                if anchor.startswith('='):
                    hits = [i for i, line in enumerate(lines) if line == compact(anchor[1:])]
                else:
                    hits = [i for i, line in enumerate(lines) if compact(anchor) in line]
                if optional and not hits:
                    continue
                if nth is not None:
                    hits = hits[nth:nth + 1]
                if len(hits) != 1:
                    raise AssertionError(
                        f'{task.key} {route.slug}: criterion line {anchor!r} '
                        f'hit {len(hits)} scheme lines in {lines!r}')
                used.add(hits[0])
                guidance.append(lines[hits[0]])
            label = (row_labels[index - 1] if row_labels and row_labels[index - 1]
                     else criterion.label)
            criteria_out.append({
                'id': f'c{index}',
                'label': label,
                'maxMarks': criterion.max,
                'permittedMarks': list(criterion.permitted),
                'guidanceKind': criterion.kind,
                'guidance': guidance,
            })
        directions = [line for line in clean_directions(
            [line for i, line in enumerate(lines) if i not in used])
            if not repeats_question(line, text)]
        topic = route.topic or task.topic
        topic_id = f'geography-{topic}'
        if topic_id not in topic_ids:
            raise AssertionError(f'{task.key}: unknown canonical topic {topic_id}')
        atlas = list(route.atlas or task.atlas)
        if not atlas:
            raise AssertionError(f'{task.key}: no Topic Atlas topic')
        sources = []
        for source in (route.sources if route.sources is not None else task.sources):
            if source == 'page':
                sources.append({
                    'kind': 'source-illustration',
                    'label': f'PART {task.part} · Q{task.question}',
                    'title': 'Official question page',
                    'pages': [task.page],
                    'attribution': (
                        f'State Examinations Commission Geography {LEVEL_REF[level]} '
                        f'question paper {year}'
                        + (', deferred examination' if sitting.deferred else '')
                        + ' — © State Examinations Commission.'),
                    'presentationNote': (
                        'Official examination layout, reproduced page-for-page so every '
                        'printed map, chart, photograph and source remains in context.'),
                })
            else:
                sources.append(dict(companions[source]))
        ref = ref_label(year, level, task)
        kinds = {c['guidanceKind'] for c in criteria_out}
        card: dict[str, Any] = {
            'id': route.card_id,
            'year': year,
            'level': level,
            'part': task.part,
            'questionRef': (ref if not route.label else f'{ref} · {route.label}')
                           + (DEFERRED_REF if sitting.deferred else ''),
            'stem': ' — '.join([title, ' '.join(stem_parts)]) if stem_parts else title,
            'questionText': text,
            'paperPage': task.page,
            'paperFileid': fileid,
            'totalMarks': task.marks,
            'schemePage': scheme_slices[0].page,
            'topicId': topic_id,
            'conceptId': f'geography-{topic}-{slug(title, 40)}'
                         + (f'-{slug(task.sub, 12)}' if task.sub else '')
                         + (f'-{route.slug}' if route.slug else ''),
            'taskRequirements': ([f'Use the printed route: {route.label}.']
                                 if route.label else []),
            'guidanceKind': 'srp' if 'srp' in kinds else 'exact',
            'schemeGuidance': [line for c in criteria_out for line in c['guidance']],
            'criteria': criteria_out,
            'directions': directions,
            'atlasTopicIds': atlas,
            'reviewed': True,
        }
        if sources:
            card['sourceMaterial'] = sources[0]
        if len(sources) > 1:
            card['additionalSourceMaterials'] = sources[1:]
        if task.question_figure is not None:
            if task.question_figure.solution:
                raise AssertionError(f'{task.key}: a question figure is never a solution')
            card['questionFigure'] = figure_record(task.question_figure)
        if task.figure is not None:
            card['figure'] = figure_record(task.figure)
        if task.unpriced:
            card['unpricedMarks'] = task.unpriced
        if task.note:
            card['note'] = task.note
        cards.append(apply_audit_repair(card))
    return cards


SELECTION_PATTERN = re.compile(
    r'\banswer\s+\(i\)\s+or\s+\(ii\)|'
    r'\b(?:any\s+(?:one|two|three|four|ten|\d+)|'
    r'(?:one|two|three|four)\s+of\s+the\s+following|either|choose|'
    r'or\s+one|attempt\s+(?:any\s+)?\w+)\b', re.I)


def selection_scan(sitting: Sitting) -> list[list[Any]]:
    """Every raw selection directive on every page of both booklets (once,
    as part 1, when one booklet prints both parts)."""
    out = []
    seen: list[Document] = []
    for part, document in sitting.papers.items():
        if any(document is earlier for earlier in seen):
            continue
        seen.append(document)
        for page in range(1, len(document) + 1):
            for match in SELECTION_PATTERN.finditer(document.page_text(page)):
                out.append([part, page, match.group(0).lower()])
    return out
