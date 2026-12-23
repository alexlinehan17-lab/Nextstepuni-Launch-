#!/usr/bin/env python3
"""Classical Studies, the ten-topic paper (2010 to 2020): one card for every printed part.

    python3 scripts/markbank/authoring/clt_all.py 2019 hl             # check one sitting, write nothing
    python3 scripts/markbank/authoring/clt_all.py 2019 hl 2019 ol --write
    python3 scripts/markbank/authoring/clt_all.py 2019 hl --show "Topic 8(i)" a

cl_all.py made the live 2021-2025 cards and is left exactly as it is: its output is pinned by the cards students
already have. This is the pipeline for the sittings before them, whose schemes cl_scheme.py cannot read.

What a card is made of
----------------------
* The question, its lead-in, its marks and its photograph come from the PAPER (cl_paper.ClPaper).
* The answer comes from the SCHEME as the page prints it (clt_scheme.CltScheme), word for word and in printed
  order. Nothing is typed and nothing is cut into sentences.

Which card
----------
The card follows the scheme's own way of awarding marks.

1. It prints an answer with its marks: "Exekias (5)", "This is a Kylix (5) and it was used as a drinking cup. (5)".
   The card is `fixed`: every printed answer is a row with the marks printed beside it, and the rows add up to
   the paper's marks for the part.
2. It gives marks to the candidate's developed points: "Three points. (10, 10, 10.) (30 marks)". A reviewed
   `publishedAllocations` entry keeps the complete original guidance in one criterion and exposes those printed
   allocations. Indicative examples never receive invented individual prices. Named criteria and choice questions
   need their own supported source contract; unresolved formats remain drafts and cannot be released as unscored
   substitutes for a printed split.
3. It gives only an unsplit whole-answer mark, such as "50 marks. Impression." The card is `questionTotal` with
   `answerPresentation: 'reference'`, retaining the complete original assessment guidance.

The form is read from the print: marks printed inside the answer, each after its own answer and
adding up to the part's marks, make rows. Where the split is printed but the answers are not delimited ("(5,5.) The
vase shape is an amphora which was used as a container for wine"), a person reads the part and writes the rows into
the sitting's ledger, each row an exact run of the scheme's own words; the build's provenance check then holds every
row to the scheme.

The ledger: scripts/markbank/authoring/clt_ledger/<year>-<level>.json
---------------------------------------------------------------------
    {"units": {"Topic 8(i) (a)": {"rows": [["The vase shape is an amphora", 5], ["container for wine", 5]]},
               "Topic 3(iv) (c)": {"unprinted": true, "why": "the scheme prints (a) and (b) only"},
               "Topic 1(iv)": {"reference": true, "why": "..."}},
     "context": {"Topic 1(iv)": "..."}}
`rows` are checked: every row an exact run of the scheme's print for that part, and the marks adding up to the
paper's. Nothing in a ledger can put words on a card that the scheme does not print.

A reviewed `wordingNote` discloses a source typo or different instructions. Its
`paperQuote` and `schemeQuote` must occur in this task's original sources and in
its `text`; a `why` is required. It changes no answer wording or award.

Never regenerates the authored file. `--write` replaces only the cards this pipeline made before (clt_ids.json) for
the sittings named, and never touches an id that was live before it.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

import pymupdf                                                   # noqa: E402
from cl_paper import ClPaper, paper_paths                         # noqa: E402
from clt_scheme import CltScheme                                  # noqa: E402
import clt_photos                                                 # noqa: E402
from cl_topics import legacy_topic                                # noqa: E402
from hist_topics import concept_for                               # noqa: E402

SUBJECT = 'classical-studies'
AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', f'{SUBJECT}.json')
LEDGERS = os.path.join(HERE, 'clt_ledger')
MINE = os.path.join(HERE, 'clt_ids.json')
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
LEVEL_TITLE = {'hl': 'Higher', 'ol': 'Ordinary'}
UNPRINTED_ANSWER = 'The scheme prints no answer for this part.'
MAX_REFERENCE_ROWS = 25

IMAGE_CUE = re.compile(r'\b(?:Images?|Photographs?)\s+([A-Z]\b(?:\s*(?:,|and|or)\s*[A-Z]\b)*)')
# A mark printed inside an answer, after the thing it pays for: "(5)", "(3 marks)".
INLINE_MARK = re.compile(r'\(\s*(\d{1,2})\s*(?:marks?)?\s*\)')
# The part's printed total at the foot of its answer: "(10 marks)", "(15)".
FOOT_TOTAL = re.compile(r'\s*\(\s*(\d{1,3})\s*marks?\s*\)\s*\.?\s*$', re.I)


# A topic's last question runs into the page's own furniture in the paper reader: a rule, "Turn Over", the next
# group's head. None of it is the question.
FURNITURE_TAIL = re.compile(r'\s*(?:_{5,}.*|Page \d+ of \d+.*|\bTurn [Oo]ver\b.*|\bGROUP [IV1-3]+: Topics.*)$', re.S)


def clean_question(text):
    text = FURNITURE_TAIL.sub('', (text or '').strip()).strip()
    return re.sub(r'(?<=[.?!])\s+Topic\s+\d{1,2}$', '', text).strip()


# ------------------------------------------------------------------ addresses
def card_id(year, level, key):
    m = re.match(r'Topic (\d{1,2})\((i{1,3}|iv|v)\)', str(key[0]))
    return f'clas-{year}-{level}-t{m.group(1)}{m.group(2)}{key[2] or ""}{key[3] or ""}'


def question_ref(year, level, key):
    """The paper's own address; mirrors key_label in paper_census.py (reconcile matches on this string)."""
    section, q, letter, roman = key
    ref = f'{year} {level.upper()} {section}'
    if q is None and letter is None and roman is None:
        return ref
    ref += ' Q' + ('' if q is None else str(q))
    if letter:
        ref += f'({letter})'
    if roman:
        ref += f'({roman})'
    return ref


def unit_label(key):
    return key[0] + (f' ({key[2]})' if key[2] else '')


# -------------------------------------------------------------- photographs
_CREDITS = {}


def photo_credits(year, level):
    """{photograph letter: the credit sentence Paper X prints for it}."""
    if (year, level) in _CREDITS:
        return _CREDITS[(year, level)]
    out = {}
    path = os.path.join(ROOT, 'examiner-reports', SUBJECT, 'papers', f'{year}-{level}-004-paper.pdf')
    if os.path.exists(path):
        for page in pymupdf.open(path):
            text = re.sub(r'\s+', ' ', page.get_text().replace(' ', ' '))
            if not re.search(r'taken\s+from', text):
                continue
            starts = [m.start() for m in re.finditer(r'\bPhotographs?\s+[A-Z]\b', text)]
            for a, b in zip(starts, starts[1:] + [len(text)]):
                sentence = text[a:b].strip()
                m = re.match(r'(Photographs?\s+[A-Z]\b[^:]*?)(?:\s+(?:are|is)\s+taken\s+from|:)', sentence)
                if not m:
                    continue
                end = re.search(r'\.(?=\s|$)(?!\s*[A-Z]\.)(?=\s*$|\s+[A-Z][a-z]+\s)', sentence[m.end():])
                # The sentence ends at its own full stop: "..., Phaidon Press." (initials such as "G." are not ends).
                stop = re.search(r'(?:Press|Hudson|Author|Museum)\.?', sentence)
                credit = sentence[:stop.end()] if stop else sentence
                credit = credit.rstrip()
                if not credit.endswith('.'):
                    credit += '.'
                for letter in re.findall(r'\b([A-Z])\b', m.group(1)):
                    out.setdefault(letter, credit)
    _CREDITS[(year, level)] = out
    return out


_CUTS = {}


def picture_source(year, level, letters, fig_pages):
    """The card's own photograph(s): the letter and the picture it labels, cut on the booklet page."""
    if (year, level) not in _CUTS:
        _CUTS[(year, level)] = clt_photos.photographs(year, level)
    cuts = _CUTS[(year, level)]
    if not letters or any(L not in cuts for L in letters):
        return None
    pages = sorted({cuts[L][0] for L in letters})
    credits = []
    for L in letters:
        c = photo_credits(year, level).get(L)
        if c and c not in credits:
            credits.append(c)
    attribution = ' '.join(credits + [f'SEC Classical Studies {year} {LEVEL_TITLE[level]} Level Paper X — '
                                      '© State Examinations Commission.'])
    return {
        'kind': 'source-illustration',
        'label': ('PAPER X — ' + ', '.join(f'Photograph {L}' for L in letters))[:120],
        'title': 'Paper X — the printed images',
        'pages': pages,
        'sourceLabel': 'Picture/Illustration',
        'attribution': attribution,
        'presentationNote': 'The accompanying illustration booklet, exactly as it was printed for the examination.',
        'sourceFileid': clt_photos.FILEID[level],
        'regions': [{'p': cuts[L][0], 'r': cuts[L][1]} for L in letters],
    }


def image_letters(text):
    return sorted({L for run in IMAGE_CUE.findall(text) for L in re.findall(r'\b([A-Z])\b', run)})


# --------------------------------------------------------------- the answer
def unit_atoms(unit):
    """The unit's printed lines in order, each with the separator that stood before it."""
    atoms = []                 # (text, sep before, kind)
    for b, (kind, _) in enumerate(unit.blocks):
        for i, text in enumerate(unit.block_texts[b]):
            if i:
                sep = ' '
            elif not b:
                sep = ''
            else:
                bullet = re.match(r'^\s*(?:[••●▪−–-]\s+|o\s{2,})', text)
                prev_kind = unit.blocks[b - 1][0]
                sep = '\n' if (bullet and prev_kind == 'para' and kind == 'para') else '\n\n'
            atoms.append((text, sep, kind))
    return atoms


def join_atoms(atoms):
    out = ''
    for i, (text, sep, _kind) in enumerate(atoms):
        if i and sep == ' ' and re.search(r'[A-Za-z][\u2010\u2011-]$', out) and re.match(r'[A-Za-z]', text):
            sep = ''                    # "three-" at a line's end and "headed" on the next are one word
        out += (sep if i else '') + text
    return re.sub(r'[ \t]+', ' ', out).strip()


def body_text(unit):
    """The answer's regular type as one run, for reading printed marks out of."""
    return ' '.join(unit.paragraphs)


def inline_rows(unit, total):
    """[(answer, marks)] where the scheme prints a mark after each answer and the marks make the part's total."""
    text = body_text(unit)
    if not text:
        # The answer set in bold behind its marks: "5 marks. Karyatid."
        m = re.match(r'^\s*(\d{1,3})\s*marks?\.?\s+(.{2,90})$', unit.guide_text)
        if m and int(m.group(1)) == total and not re.search(r'\d|\bImpression\b|\bpoints?\b', m.group(2)):
            return [(m.group(2).strip().rstrip('.'), total)]
        return None
    text = FOOT_TOTAL.sub('', text).strip()
    marks = [(m.start(), m.end(), int(m.group(1))) for m in INLINE_MARK.finditer(text)]
    if not marks:
        return None
    if text[marks[-1][1]:].strip(' .;,'):
        return None                      # words after the last mark: the marks do not delimit the answers
    rows, at = [], 0
    for start, end, n in marks:
        piece = text[at:start].strip().strip(';,').strip()
        piece = re.sub(r'^[.;,:]\s*', '', piece).strip()
        if not re.search(r'[A-Za-z0-9]', piece) or n <= 0:
            return None
        rows.append((piece, n))
        at = end
    if sum(n for _, n in rows) != total:
        return None
    if len(rows) == 1 and len(rows[0][0].split()) > 30:
        return None                      # one mark for a whole discussion is the part's total, not an answer's price
    return rows


KEY_ITEM = re.compile(r'^[A-Za-z]{1,2}\s*[\u2013\u2010\u2011=-]\s*\S')


def key_rows(unit, total):
    """A printed key, one mark for each letter: "a-pediment; b-triglyph; c-architrave." under "(5, 5, 5.)"."""
    if len(unit.paragraphs) != 1 or not unit.alloc or len(unit.alloc) < 2 or sum(unit.alloc) != total:
        return None
    text = FOOT_TOTAL.sub('', unit.paragraphs[0]).strip().rstrip('.')
    for sep in (';', ','):
        items = [x.strip() for x in text.split(sep) if x.strip()]
        if len(items) == len(unit.alloc) and all(KEY_ITEM.match(x) and len(x.split()) <= 9 for x in items):
            return list(zip(items, unit.alloc))
    return None


HEDGE = re.compile(r'\b(?:may|might|could|etc|e\.g|any|candidates?|should|valid|possible|possibly|includ\w+|perhaps'
                   r'|opinion|either)\b', re.I)


def short_answer(unit, total):
    """One printed answer with the part's whole mark: "Both temples are built in the Doric Order." (10.)"""
    if len(unit.paragraphs) != 1 or (unit.alloc and len(unit.alloc) > 1) or unit.impression:
        return None
    if re.search(r'\b(?:Engagement|Impression|developed|discussion|explanation|account|description)\b',
                 unit.guide_text, re.I):
        return None
    text = FOOT_TOTAL.sub('', unit.paragraphs[0]).strip()
    text = re.sub(r'\s*\(\s*\d{1,3}\s*\)\s*\.?\s*$', '', text).strip()
    if INLINE_MARK.search(text) or not text or len(text.split()) > 30 or HEDGE.search(text):
        return None
    return [(text, total)]


# ------------------------------------------------------------------ sitting
class Sitting:
    def __init__(self, year, level):
        self.year, self.level = year, level
        path = os.path.join(LEDGERS, f'{year}-{level}.json')
        self.ledger = json.load(open(path)) if os.path.exists(path) else {}
        self.P = ClPaper(year, level)
        self.S = CltScheme(year, level, relabel=self.ledger.get('relabel'), opens=self.ledger.get('opens'))
        self.fig_pages = self.P.figure_pages()
        self.flags = []
        self.shapes = collections.Counter()

    def flag(self, kind, label, text=''):
        self.flags.append((kind, label, text))

    def cards(self):
        asks = list(self.P.asks())
        by_question = collections.OrderedDict()
        for ask in asks:
            by_question.setdefault(ask.key[0], []).append(ask)
        drafts = []
        for ask in asks:
            drafts.append(self._draft(ask, by_question[ask.key[0]]))
        self._trace(drafts)
        out = []
        for d in drafts:
            card = self._finish(d)
            if card:
                out.append(card)
        # Two different parts of one sitting never share an identity: where the words alone coincide ("What might
        # this sculpture have been used for?" asked of two photographs), the question's lead-in tells them apart.
        seen = collections.Counter(c['conceptId'] for c in out)
        for c in out:
            if seen[c['conceptId']] > 1:
                first_line = (c.get('stem') or '').split('\n\n')[0]
                wider = concept_for(f'{first_line} {c["questionText"]}') if first_line else c['conceptId']
                tag = re.sub(r'^clas-\d{4}-[ho]l-', '', c['id'])
                c['conceptId'] = wider if wider != c['conceptId'] else f'{c["conceptId"]}-{tag}'
        again = collections.Counter(c['conceptId'] for c in out)
        for c in out:
            if again[c['conceptId']] > 1:
                c['conceptId'] = f'{c["conceptId"]}-' + re.sub(r'^clas-\d{4}-[ho]l-', '', c['id'])
        used = set(self.ledger.get('units', {}))
        known = {unit_label(a.key) for a in asks}
        for label in sorted(used - known):
            self.flag('ledger-orphan', label, 'the ledger names a part the paper does not print')
        from clt_contracts import apply_reviewed_contracts
        return apply_reviewed_contracts(out, self.year, self.level)

    # -- one part, before the provenance check
    def _draft(self, ask, siblings):
        year, level = self.year, self.level
        label = unit_label(ask.key)
        unit = self.S.units.get(ask.key)
        entry = self.ledger.get('units', {}).get(label, {})
        total = ask.marks or (unit.marks if unit else None)
        d = dict(ask=ask, unit=unit, label=label, entry=entry, total=total, siblings=siblings, shape=None,
                 rows=None, atoms=None, differs=False, groupContext=None)
        scheme_total = unit.marks if unit else None
        reviewed = entry.get('schemeTotal')
        if reviewed:
            source, marks = reviewed.get('source', ''), reviewed.get('marks')
            if (unit is None or not source or not entry.get('why') or type(marks) is not int or marks <= 0
                    or [int(n) for n in re.findall(r'\d+', source)] != [marks]
                    or not any(source in line.text for line, _ in unit.lines)):
                self.flag('ledger-total', label, 'the reviewed total must cite its exact printed marks line')
                return d
            scheme_total = marks
            total = ask.marks or marks
            d['total'] = total
        components = entry.get('schemeTotalComponents')
        if components is not None:
            # Some questions print each named component's total but no separate
            # sum. Bind distinct original source passages to the paper's total;
            # never treat the first component as the whole question's award.
            printed = re.sub(r'\s+', ' ', ' '.join(t for _, t in unit.blocks)) if unit else ''
            valid = (unit is not None and entry.get('why') and ask.marks
                     and not reviewed and isinstance(components, list) and 2 <= len(components) <= 6)
            spans, prices = [], []
            if valid:
                for component in components:
                    source = re.sub(r'\s+', ' ', component.get('source', '')).strip()
                    marks = component.get('marks')
                    if (not source or type(marks) is not int or marks <= 0
                            or printed.count(source) != 1
                            or not re.search(rf'(?:\(\s*{marks}\s*(?:marks?)?\s*\)|\b{marks}\s+marks?)[.;]?$', source, re.I)):
                        valid = False
                        break
                    start = printed.index(source)
                    spans.append((start, start + len(source)))
                    prices.append(marks)
                spans.sort()
                valid = (valid and sum(prices) == ask.marks
                         and all(a[1] <= b[0] for a, b in zip(spans, spans[1:])))
            if not valid:
                self.flag('ledger-total', label, 'named totals need distinct printed passages whose awards sum to the paper total')
                return d
            scheme_total = sum(prices)
        group = self.ledger.get('paperTotalAllocations', {}).get(ask.key[0])
        if group:
            parts, sources = group.get('parts', {}), group.get('schemeMarkLines', {})
            group_total = group.get('total')
            valid = (unit is not None and group.get('why') and type(group_total) is int
                     and set(parts) == {s.key[2] for s in siblings} == set(sources)
                     and all(type(n) is int and n > 0 for n in parts.values())
                     and sum(parts.values()) == group_total
                     and [s.marks for s in siblings if s.marks is not None] == [group_total])
            if valid:
                for sibling in siblings:
                    printed = sources[sibling.key[2]]
                    sibling_unit = self.S.units.get(sibling.key)
                    if (sibling_unit is None or not printed
                            or [int(n) for n in re.findall(r'\d+', printed)] != [parts[sibling.key[2]]]
                            or printed not in sibling_unit.guide_text):
                        valid = False
                        break
            if not valid:
                self.flag('ledger-total', label, 'shared paper marks need every printed part and its own scheme award')
                return d
            total = scheme_total = parts[ask.key[2]]
            d['total'] = total
            letters = ', '.join(f'({s.key[2]})' for s in siblings)
            d['groupContext'] = (f'The paper gives {group_total} marks across parts {letters}. '
                                 f'The marking scheme allocates {total} marks to this part.')
        combined = entry.get('schemeCombinedTotal')
        if combined:
            names, source = combined.get('parts', []), combined.get('source', '')
            selected = [s for s in siblings if s.key[2] in names]
            if (unit is None or not source or source not in unit.guide_text or not entry.get('why')
                    or ask.key[2] not in names or len(names) < 2
                    or len(set(names)) != len(names) or len(selected) != len(names)
                    or any(s.marks is None for s in selected)
                    or sum(s.marks for s in selected) != combined.get('marks')
                    or scheme_total != combined.get('marks') or 'combined' not in source.lower()):
                self.flag('ledger-total', label, 'a combined scheme total must match the named paper parts')
                return d
            scheme_total = ask.marks
            letters = ', '.join(f'({s.key[2]})' for s in selected)
            d['groupContext'] = (f'The scheme’s total of {combined["marks"]} marks covers parts {letters} together. '
                                 f'The paper gives {total} marks to this part.')
        d['schemeTotal'] = scheme_total
        if not total:
            self.flag('no-marks', label, 'neither the paper nor the scheme prints marks for this part')
            return d
        differs = bool(unit is not None and scheme_total and scheme_total != total)
        if differs and total == 2 * scheme_total and re.search(r'\btwo\b', f'{ask.stem} {ask.text}', re.I):
            differs = False            # "Write a note on two of the following": each note has the scheme's mark
        d['differs'] = differs
        if differs and not entry.get('marksDiffer'):
            self.flag('marks-differ', label, f'paper {total}, scheme {scheme_total}: {unit.guide_text[:120]}')
        if entry.get('unprinted'):
            d['shape'] = 'unprinted'
            return d
        if unit is None or not unit.blocks:
            self.flag('no-answer', label, 'the reader finds nothing for this part in the scheme')
            return d
        if entry.get('publishedAllocations'):
            steps = entry['publishedAllocations']
            if (not isinstance(steps, list) or not 2 <= len(steps) <= 5
                    or any(type(n) is not int or n <= 0 for n in steps)
                    or sum(steps) != total or steps != unit.alloc or differs
                    or any(entry.get(k) for k in ('rows', 'anyN', 'ordered', 'sourceConflict'))):
                self.flag('ledger-sum', label, 'published allocations must match the complete printed response')
                return d
            d['shape'] = 'published'
            d['atoms'] = self._atoms(unit, entry, label)
            return d
        if entry.get('anyN'):
            g = entry['anyN']
            options = [str(o) for o in g['options']]
            fixed = [(str(t), int(n)) for t, n in g.get('fixedRows', [])]
            steps = g.get('perOptionSteps')
            if steps is not None and (not isinstance(steps, list) or not steps or len(steps) != int(g['claimMax'])
                    or any(type(n) is not int or n <= 0 for n in steps)
                    or steps != sorted(steps, reverse=True) or int(g['perOption']) != steps[0]):
                self.flag('ledger-sum', label, 'an unequal award needs one descending positive step per claimed answer')
                return d
            worth = sum(steps) if steps is not None else int(g['claimMax']) * int(g['perOption'])
            prices, parents = g.get('optionMarks'), g.get('optionOf')
            if prices is not None:
                if (not isinstance(prices, list) or len(prices) != len(options)
                        or any(type(n) is not int or n <= 0 for n in prices)
                        or max(prices) != int(g['perOption'])):
                    self.flag('ledger-sum', label, 'partial answers need one positive printed price per option')
                    return d
                if parents is not None and (not isinstance(parents, list) or len(parents) != len(options)
                        or any(parent is not None and (type(parent) is not int or not 0 <= parent < len(options)
                               or parent == i or parents[parent] is not None or prices[parent] < prices[i])
                               for i, parent in enumerate(parents))):
                    self.flag('ledger-sum', label, 'a partial answer must point to its own full-credit answer')
                    return d
                full = sorted((n for i, n in enumerate(prices) if parents is None or parents[i] is None), reverse=True)
                if int(g['claimMax']) > len(full):
                    self.flag('ledger-sum', label, 'a partial answer cannot count as another independent answer')
                    return d
                worth = sum(min(n, steps[i]) if steps is not None else n
                            for i, n in enumerate(full[:int(g['claimMax'])]))
            elif parents is not None:
                self.flag('ledger-sum', label, 'partial-answer links require printed option prices')
                return d
            # The shared builder's long-menu ceiling is 25. Preserve a longer
            # printed answer list instead of silently cutting it to eight.
            if (worth + sum(n for _, n in fixed) != total or any(n <= 0 for _, n in fixed)
                    or not 0 < int(g['claimMax']) <= len(options) <= 25):
                self.flag('ledger-sum', label, f'any {g["claimMax"]} at {g["perOption"]} of {len(options)} options '
                                               f'does not make the paper\'s {total}')
                return d
            d['shape'], d['rows'] = 'anyN', fixed + [(o, None) for o in options]
            return d
        if entry.get('ordered'):
            g = entry['ordered']
            steps = [int(x) for x in re.findall(r'\d+', g['notation'])]
            if sum(steps) != total or len(steps) != len(g['rows']) or not 2 <= len(steps) <= 8:
                self.flag('ledger-sum', label, f'ordered split {g["notation"]!r} over {len(g["rows"])} answers '
                                               f'does not make the paper\'s {total}')
                return d
            d['shape'], d['rows'] = 'ordered', [(str(t), None) for t in g['rows']]
            return d
        if entry.get('rows'):
            rows = [(str(t), int(n)) for t, n in entry['rows']]
            if sum(n for _, n in rows) != total:
                self.flag('ledger-sum', label, f'ledger rows make {sum(n for _, n in rows)}, the paper prints {total}')
                return d
            d['shape'], d['rows'] = 'fixed', rows
            return d
        if not entry.get('reference') and scheme_total == total:
            rows = inline_rows(unit, total) or key_rows(unit, total) or short_answer(unit, total)
            if rows and len(rows) <= 6:
                d['shape'], d['rows'] = 'fixed', rows
                return d
        d['shape'] = 'reference'
        d['atoms'] = self._atoms(unit, entry, label)
        return d

    def _atoms(self, unit, entry, label):
        atoms = unit_atoms(unit)
        lead = entry.get('stripLead')
        if lead:
            # A label the scheme prints by mistake at the head of an entry ("(i)" under an undivided question).
            text = atoms[0][0]
            if text.startswith(lead):
                atoms[0] = (text[len(lead):].lstrip(),) + atoms[0][1:]
            else:
                self.flag('ledger-orphan', label, f'stripLead {lead!r} is not how the entry begins')
        return atoms

    # -- the build's provenance rule, applied to every row before it is written
    def _trace(self, drafts):
        units = []
        for d in drafts:
            if d['shape'] in ('fixed', 'anyN', 'ordered'):
                units.append([t for t, _ in d['rows']])
            elif d['shape'] in ('reference', 'published'):
                units.append([t for t, _, _ in d['atoms']])
            else:
                units.append([])
        res = subprocess.run(['node', os.path.join(HERE, 'clt_provcheck.mjs'), SUBJECT],
                             input=json.dumps([{'year': self.year, 'level': self.level, 'units': units}]),
                             capture_output=True, text=True, cwd=ROOT)
        if res.returncode:
            raise SystemExit(res.stderr)
        for d, runs in zip(drafts, json.loads(res.stdout)[0]):
            d['runs'] = runs

    def _finish(self, d):
        ask, unit, label, total = d['ask'], d['unit'], d['label'], d['total']
        year, level = self.year, self.level
        if d['shape'] is None:
            return None
        context = d['groupContext']
        if d['shape'] == 'unprinted':
            rows = [{'id': 'r-1', 'kind': 'criterion', 'verbatim': UNPRINTED_ANSWER, 'marks': total,
                     'unprinted': True}]
            tariff, presentation = {'kind': 'fixed'}, None
        elif d['shape'] == 'published':
            atoms, runs = d['atoms'], d['runs']
            if runs != [[0, len(atoms)]]:
                self.flag('ledger-untraced', label, 'the complete allocation guidance must trace as one source passage')
                return None
            text = join_atoms(atoms)
            steps = d['entry']['publishedAllocations']
            # Keep the original complete response and closing allocation line.
            # The integer choices assess the response, never the examples in it.
            rows = [{'id': 'guidance', 'kind': 'criterion', 'verbatim': text,
                     'marks': total, 'permittedMarks': list(range(total + 1)),
                     'publishedAllocations': True,
                     'parts': [{'id': f'allocation-{i}', 'verbatim': str(n), 'marks': n,
                                'permittedMarks': list(range(n + 1))}
                               for i, n in enumerate(steps, start=1)]}]
            tariff, presentation = {'kind': 'fixed'}, None
        elif d['shape'] == 'ordered':
            bad = [d['rows'][r[0]][0] for r in d['runs'] if len(r) == 3]
            if bad:
                self.flag('ledger-untraced', label, f'not in the scheme as printed: {bad[0][:80]!r}')
                return None
            rows = [{'id': f'r-{i}', 'kind': 'point', 'verbatim': t, 'marks': None}
                    for i, (t, _) in enumerate(d['rows'], start=1)]
            tariff, presentation = {'kind': 'orderedSplit', 'notation': d['entry']['ordered']['notation']}, None
        elif d['shape'] == 'anyN':
            bad = [d['rows'][r[0]][0] for r in d['runs'] if len(r) == 3]
            if bad:
                self.flag('ledger-untraced', label, f'not in the scheme as printed: {bad[0][:80]!r}')
                return None
            g = d['entry']['anyN']
            count = len(g.get('fixedRows', []))
            rows = [{'id': f'r-{i}', 'kind': 'point', 'verbatim': t, 'marks': n}
                    for i, (t, n) in enumerate(d['rows'][:count], start=1)]
            options = [t for t, _ in d['rows'][count:]]
            group = {'claimMax': int(g['claimMax']), 'perOption': int(g['perOption']), 'options': options}
            if g.get('perOptionSteps'):
                group['perOptionSteps'] = list(g['perOptionSteps'])
            for key in ('optionMarks', 'optionOf'):
                if key in g:
                    group[key] = list(g[key])
            rows.append({'id': f'r-{count + 1}', 'kind': 'anyN', 'verbatim': '; '.join(options), 'marks': None,
                         'group': group})
            if g.get('openList'):
                rows[-1]['openList'] = True
            tariff, presentation = {'kind': 'fixed'}, None
        elif d['shape'] == 'fixed':
            if d['entry'].get('rows'):
                # A ledger row is the scheme's own words or it is nothing.
                bad = [d['rows'][r[0]][0] for r in d['runs'] if len(r) == 3]
                if bad:
                    self.flag('ledger-untraced', label, f'not in the scheme as printed: {bad[0][:80]!r}')
                    return None
            elif any(len(r) == 3 for r in d['runs']):
                # The reader's own cut did not trace: show the whole entry instead of a row the build would refuse.
                d['shape'], d['atoms'] = 'reference', self._atoms(unit, d['entry'], label)
                self._trace([d])
                return self._finish(d)
            rows = [{'id': f'r-{i}', 'kind': 'point', 'verbatim': t, 'marks': n}
                    for i, (t, n) in enumerate(d['rows'], start=1)]
            tariff, presentation = {'kind': 'fixed'}, None
        else:
            atoms, runs = d['atoms'], d['runs']
            lost = [atoms[r[0]][0] for r in runs if len(r) == 3]
            if lost:
                self.flag('untraced-line', label, f'{len(lost)} line(s) the build will not find, e.g. {lost[0][:90]!r}')
                runs = [r for r in runs if len(r) == 2]
                if not runs:
                    return None
            if len(runs) > MAX_REFERENCE_ROWS:
                self.flag('too-many-rows', label, f'{len(runs)} separate runs')
                return None
            rows = []
            for i, (a, b) in enumerate(runs, start=1):
                rows.append({'id': 'guidance' if len(runs) == 1 else f'guidance-{i}', 'kind': 'point',
                             'verbatim': join_atoms(atoms[a:b]), 'marks': None})
            tariff, presentation = {'kind': 'questionTotal'}, 'reference'
        self.shapes[d['shape']] += 1
        if d['differs'] and d['entry'].get('marksDiffer'):
            # CARD-STANDARD 10f: where the paper and its scheme disagree, the card says what each prints.
            context = f'The paper prints {total} marks for this part; the marking scheme prints {d["schemeTotal"]}.'
        if d['entry'].get('sourceConflict'):
            if d['shape'] != 'reference' or not d['entry']['sourceConflict'].startswith('Unscored practice:'):
                self.flag('ledger-conflict', label, 'a source conflict needs the established unscored reference treatment')
                return None
            context = d['entry']['sourceConflict']
        if d['entry'].get('schemeContext'):
            shared = d['entry']['schemeContext']
            origin = next((u for key, u in self.S.units.items()
                           if unit_label(key) == shared.get('from', label) and key[0] == ask.key[0]), None)
            text = shared.get('text', '')
            printed = ' '.join(t for _, t in origin.blocks) if origin else ''
            if (not text or not d['entry'].get('why')
                    or re.sub(r'\s+', ' ', text) not in re.sub(r'\s+', ' ', printed)):
                self.flag('context-untraced', label, 'answer context must quote this question’s original scheme guidance')
                return None
            context = '\n\n'.join(x for x in (context, text) if x)
        if d['entry'].get('wordingNote'):
            note = d['entry']['wordingNote']
            paper_quote, scheme_quote, text = (note.get(key, '') for key in ('paperQuote', 'schemeQuote', 'text'))
            normalized = lambda value: re.sub(r'\s+', ' ', value).strip()
            printed_question = normalized(f'{clean_question(ask.stem)} {clean_question(ask.text)}')
            printed_scheme = normalized(' '.join(t for _, t in unit.blocks)) if unit else ''
            if (not all(isinstance(value, str) and value for value in (paper_quote, scheme_quote, text))
                    or not d['entry'].get('why')
                    or normalized(paper_quote) not in printed_question
                    or normalized(scheme_quote) not in printed_scheme
                    or paper_quote not in text or scheme_quote not in text):
                self.flag('context-untraced', label, 'a wording note must quote this task’s paper and scheme')
                return None
            context = '\n\n'.join(x for x in (context, text) if x)
        if context:
            rows[0]['contextNote'] = context
        nb = self.S.nb
        if nb and presentation == 'reference':
            rows.append({'id': 'other-valid-points', 'kind': 'point', 'verbatim': nb, 'marks': None})

        topic = int(re.match(r'Topic (\d{1,2})', str(ask.key[0])).group(1))
        earlier = [s for s in d['siblings'] if s.key[2] and ask.key[2] and s.key[2] < ask.key[2]]
        lead = clean_question(ask.stem)
        # A previous question is context only when this part needs it. Each sitting's
        # review names those dependencies; never append every earlier part by default.
        if 'stemLead' in d['entry']:
            selected = d['entry']['stemLead']
            if selected and selected not in lead:
                self.flag('context-untraced', label, 'the selected lead is not printed in the shared introduction')
                return None
            lead = selected
        context_parts = d['entry'].get('contextParts', [])
        if set(context_parts) - {s.key[2] for s in earlier}:
            self.flag('context-missing', label, 'a context part is not an earlier part of this question')
            return None
        stem_bits = [lead] if lead else []
        stem_bits += [f'({s.key[2]}) {clean_question(s.text)}' for s in earlier if s.key[2] in context_parts]
        text = clean_question(ask.text)
        card = {
            'id': card_id(year, level, ask.key),
            'subjectId': SUBJECT,
            'level': LEVEL_WORD[level],
            'year': year,
            'section': str(ask.key[0]),
            'topicId': legacy_topic(topic),
            'conceptId': concept_for(text),
            'questionRef': question_ref(year, level, ask.key),
            'questionText': text,
            'tariffModel': tariff,
            'totalMarks': total,
        }
        if presentation:
            card['answerPresentation'] = presentation
        card['rows'] = rows
        notes = [f'clt_all.py: {d["shape"]}.']
        if unit is not None and unit.guide_text:
            notes.append(f'The scheme prints {unit.guide_text[:300]!r} for this part.')
        if d['differs']:
            notes.append(f'The paper prints {total} marks and the scheme {d["schemeTotal"]}; the card carries the paper\'s.')
        if d['entry'].get('why'):
            notes.append(f'Ledger: {d["entry"]["why"]}')
        card['notes'] = ' '.join(notes)[:900]
        if stem_bits:
            card['stem'] = '\n\n'.join(stem_bits)
        letters = image_letters(text) or image_letters(lead)
        if not letters:
            for s in reversed(earlier):
                letters = image_letters(s.text)
                if letters:
                    break
        if 'photoLetters' in d['entry']:
            chosen = d['entry']['photoLetters']
            available = set(image_letters(text) + image_letters(clean_question(ask.stem)))
            for s in earlier:
                available.update(image_letters(s.text))
            if (not isinstance(chosen, list) or any(not isinstance(x, str) for x in chosen)
                    or len(chosen) != len(set(chosen)) or set(chosen) - available
                    or not d['entry'].get('why')):
                self.flag('picture-untraced', label, 'the reviewed photograph subset must be named by the paper')
                return None
            letters = chosen
        if letters:
            source = picture_source(year, level, letters, self.fig_pages)
            if source:
                card['sourceMaterial'] = source
            else:
                self.flag('no-picture', label, f'Photograph {", ".join(letters)} is not found in Paper X')
        card['coversAsks'] = 1
        return card


# -------------------------------------------------------------------- write
def write(cards, sittings):
    authored = json.load(open(AUTHORED))
    mine = set(json.load(open(MINE))) if os.path.exists(MINE) else set()
    prefixes = tuple(f'clas-{y}-{l}-' for y, l in sittings)
    kept = [c for c in authored if not (c['id'] in mine and c['id'].startswith(prefixes))]
    mine = {i for i in mine if not i.startswith(prefixes)}
    live = {c['id'] for c in kept}
    live_refs = {c['questionRef'] for c in kept}
    added, skipped = [], []
    for card in cards:
        if card['id'] in live or card['questionRef'] in live_refs:
            skipped.append(card['id'])
            continue
        added.append(card)
        mine.add(card['id'])
    with open(AUTHORED, 'w') as fh:
        json.dump(kept + added, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    with open(MINE, 'w') as fh:
        json.dump(sorted(mine), fh, indent=0)
        fh.write('\n')
    return len(added), skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sittings', nargs='+', help='year level pairs: 2019 hl 2019 ol')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--show', nargs='+', help='print one question\'s cards: "Topic 8(i)" [a]')
    ap.add_argument('--json', help='also write the cards to this file')
    args = ap.parse_args()
    pairs = [(int(args.sittings[i]), args.sittings[i + 1]) for i in range(0, len(args.sittings), 2)]
    every, bad = [], 0
    unreviewed_context = []
    for year, level in pairs:
        sit = Sitting(year, level)
        if not sit.ledger.get('questionContextReviewed'):
            unreviewed_context.append(f'{year} {level}')
        cards = sit.cards()
        asks = list(sit.P.asks())
        every += cards
        print(f'{year} {level}: {len(cards)} cards of {len(asks)} printed parts; {dict(sit.shapes)}; '
              f'{sum(1 for c in cards if c.get("sourceMaterial"))} with a photograph')
        for p in sit.S.problems:
            print(f'   READER  {p}')
        for kind, label, text in sit.flags:
            print(f'   {kind.upper():14} {label:18} {text}')
        bad += bool(len(cards) != len(asks) or sit.flags or sit.S.problems)
        if args.show:
            for c in cards:
                if c['section'] == args.show[0] and (len(args.show) < 2 or c['id'].endswith(args.show[1])):
                    print(json.dumps(c, ensure_ascii=False, indent=1))
    if args.json:
        json.dump(every, open(args.json, 'w'), ensure_ascii=False, indent=1)
    if args.write:
        if bad:
            raise SystemExit('not written: a sitting has missing cards or unresolved source/ledger flags')
        if unreviewed_context:
            raise SystemExit('not written: question context needs review for ' + ', '.join(unreviewed_context))
        added, skipped = write(every, pairs)
        print(f'written: {added} cards; {len(skipped)} left alone because the part already has a live card')
    return 0


if __name__ == '__main__':
    sys.exit(main())
