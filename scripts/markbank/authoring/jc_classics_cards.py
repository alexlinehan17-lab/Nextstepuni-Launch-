#!/usr/bin/env python3
"""Junior Cycle Classics: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_classics_cards.py 2026 [--check]

The paper has four sections of 180 marks: every candidate answers Section A and
one of Sections B, C (Latin) and D (Ancient Greek), so the cover prints 360.
Every section is carded: the cards of each section add up to its 180, and
Section A with any one other section to the printed 360. A card holds only its
own question: its stem starts at the question's own lead-in, and nothing printed
between a section's heading and its first question enters it (desk, 23 Dec). The
one exception is Section C's abbreviations line (m., f., n., pl.), which follows
the lead-in on a card whose pictures show a glossary that uses them.

The sitting file (jc-classics-sittings/<year>.json) says how each printed part
is carded: which parts share a card and why, which sources go with it, the
scheme's rows for it and where it is filed in the Topic Atlas. Nothing in it
is trusted: every line of a card's question is looked for in the paper's own
text, every row, option and note in the scheme's, and the marks must add up
per question to the scheme's totals, per section to 180 and to the paper's
printed total. A card that fails any of these is refused and nothing is
written. Greek is compared letter for letter, breathings and accents included.

Writes scripts/markbank/authored/jc-classics.json (the sitting's cards replaced),
the Topic Atlas filings for the cards the deck build kept, and the sitting's
entry in the Paper Trail topic tags. Run it again after build-deck.mjs so the
filings follow the built deck.

A part is named by its letter and numeral ("a-i"); a question with no printed
part has neither (""). A table the scheme answers with ticks (2026 Q7: Greek or
Trojan) is checked against the ticks the scheme prints, read off the scheme's
page by position, never typed; a table it answers in words ("(i) true") or by
numbers ("3, 6, 5, 2, 4.") against those words, in the paper's order.
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitz  # noqa: E402
import jc_classics_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = P.SUBJECT
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-classics.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-classics.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-classics.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-classics/common.ts')
SITTINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jc-classics-sittings')
PAGE_W, PAGE_H = 595.28, 841.89
SEP = ' — '
SECTION_MARKS = 180
ATTRIBUTION = 'As printed in the SEC Junior Cycle Classics {year} Common Level paper — © State Examinations Commission.'
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
    'source-table': 'The table this question asks you to complete, as the examination printed it, with its example.',
}
# The line of a card's question that asks (its concept is named from it, not from the scene-setting line before it).
ASKS = re.compile(r'(\([a-z]+\) )?(State|Describe|Discuss|Explain|Name|Outline|Suggest|Identify|Give|Complete|Write|'
                  r'Match|Translate|List|Choose|Transliterate|For each|What|Which|How|Why|Do|In your opinion|Briefly)\b')
TICK = '\uf0fc'    # the scheme font's tick, a private-use letter


# Letters the two alphabets print alike. The papers' text layers type a few words with one of them from the wrong
# alphabet: "Ηow" opens with a Greek capital eta (2024 Q28(a)(iii)), "ἐλαβoν" has a Latin o (2022 Q29), and
# "ἐγκυμoν", "Αsklepios" (2025) and "σεαuτον" (2026) sit in passages shown as pictures. In print they read right.
LATIN_FOR = dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧου', 'ABEZHIKMNOPTYXou'))
GREEK_FOR = {latin: greek for greek, latin in LATIN_FOR.items()}
GREEK_LETTER = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff]')
LATIN_LETTER = re.compile(r'[A-Za-z]')


def mixes_alphabets(word):
    return bool(GREEK_LETTER.search(word) and LATIN_LETTER.search(word))


def one_alphabet(text):
    """Each word that mixes the two alphabets, its look-alike letters put in the alphabet of its other letters
    ("Ηow" -> "How", "ἐλαβoν" -> "ἐλαβον"); a word whose other letters do not decide is left as it is."""
    def mend(m):
        word = m.group()
        if not mixes_alphabets(word):
            return word
        greek = sum(1 for c in word if GREEK_LETTER.match(c) and c not in LATIN_FOR)
        latin = sum(1 for c in word if LATIN_LETTER.match(c) and c not in GREEK_FOR)
        if greek == latin:
            return word
        swap = GREEK_FOR if greek > latin else LATIN_FOR
        return ''.join(swap.get(c, c) for c in word)
    return re.sub(r'\w+', mend, unicodedata.normalize('NFC', text))


def strings(value):
    """Every string in a card, its rows and its sources, one by one."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def norm(text):
    """Letters and figures only, in one form on both sides: Latin, Greek (U+0370-03FF and U+1F00-1FFF, the letters
    with breathings and accents) and a tick. A word typed in two alphabets is read in one (one_alphabet)."""
    text = one_alphabet(unicodedata.normalize('NFC', text.replace(TICK, '✓'))).lower()
    return re.sub(r'[^a-z0-9Ā-ſͰ-Ͽἀ-῾✓]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-classics-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[2:]])


def paper_forms(year):
    """The paper's text in reading order, three times: as printed, and the left-hand column alone (a table's example
    answer or a part's answer box sits between the lines of its statement), and the options column alone."""
    lines = P.lines(year)
    full = ''.join(norm(t) for (_, _, _, _, t) in lines)
    left = ''.join(norm(t) for (_, x, _, _, t) in lines if x < 400)
    # A picture's own words beside a part's options fall between their lines (2024 Q15(c), its speech bubble at x 393).
    options = ''.join(norm(t) for (_, x, _, _, t) in lines if x < 330)
    return [full, left, options]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    # The heading every scheme page repeats, and its page number, fall inside a question's lines.
    md = re.sub(r'^(Junior Cycle Classics Examination|\d{4} Marking Scheme|\d{1,2})\s*$', '', md, flags=re.M)
    # 2023 prints its bands in two columns, a range over the word "marks" ("8-10" / "marks") beside the band's lines,
    # so the reader sets "marks" at the head of the band's second line. The cell put back together ("8-10 marks Full
    # summary ...", "15 – 20 marks Opinion ...") is a second form; "marks" moves only when it opens the line after a
    # line opened by a range.
    cells = re.sub(r'^(\d+\s*[-–]\s*\d+|\d+) (.*)\n(?:\s*\n)*marks(?: |$)', r'\1 marks \2\n', md, flags=re.M)
    return [norm(md), norm(cells)]


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def slug(text, words=6):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were',
            'one', 'two', 'three', 'four', 'six', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'how', 'with',
            'according', 'give', 'name', 'explain', 'describe', 'use', 'following', 'its', 'his', 'her', 'do', 'think',
            'marks', 'mark', 'each', 'any', 'write', 'down', 'complete', 'table', 'below', 'these', 'shown'}
    kept = [w for w in re.findall(r'[a-z0-9]+', text.lower().replace('’', '')) if w not in stop]
    return '-'.join(kept[:words])


def boxes(src):
    """A source's cuts as (page, box): one, or one a page for a source printed across two pages (2026 Q5)."""
    return [(src['p'], src['box'])] if 'box' in src else [(p, b) for p, b in src['boxes']]


def region(p, box):
    x0, y0, x1, y1 = box
    return {'p': p, 'r': [round(x0 / PAGE_W, 3), round(y0 / PAGE_H, 3), round(x1 / PAGE_W, 3), round(y1 / PAGE_H, 3)]}


def source_material(year, src):
    regions = [region(p, b) for p, b in boxes(src)]
    kind = 'source-text' if src['kind'] == 'source-table' else src['kind']
    out = {'kind': kind, 'label': src['label'], 'title': src['title'], 'pages': sorted({r['p'] for r in regions}),
           'regions': regions, 'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src['kind']]}
    if src.get('inline'):
        # Drawn on the card under the question: a table or list the part's words send the student to ("from List A or
        # List B"), which the picture rules would otherwise leave behind a button.
        out = {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}
    return out


# A glossary's gender and number marks ("-ae f.", "n. pl."): a mark after a space, comma or bracket, so "p.m." is not one.
ABBREVIATION = re.compile(r'(?:^|(?<=[\s,(]))(m|f|n|pl)\.(?=[\s,;)]|$)', re.M)


def uses_abbreviations(year, srcs):
    """True when a card's pictures show a glossary that uses Section C's printed abbreviations."""
    with fitz.open(P.paper_path(year)) as doc:
        return any(ABBREVIATION.search(doc[p - 1].get_text('text', clip=fitz.Rect(*b)))
                   for src in srcs for p, b in boxes(src))


def abbreviation_lines(rubric):
    """Section C's abbreviations line as printed, from its introduction on; the asterisk that ties it to the section
    heading (which the card does not carry) is left off. A paper that prints none (2022) gives none."""
    start = next((i for i, line in enumerate(rubric) if 'abbreviations' in line), len(rubric))
    return [re.sub(r'^\* ', '', line) for line in rubric[start:]]


def make_row(spec, ids):
    kind = spec['kind']
    base = slug(spec['verbatim'].split(SEP)[0], 4) or kind
    rid, n = base, 2
    while rid in ids:
        rid, n = f'{base}-{n}', n + 1
    ids.add(rid)
    row = {'id': rid, 'kind': kind, 'verbatim': spec['verbatim']}
    if kind == 'anyN':
        g = dict(spec['group'])
        steps = g.get('perOptionSteps')
        # As build-deck counts a group: priced options pay their best claimMax (2026 Q28(g), 2 + 4 of 2, 4, 1).
        row['marks'] = (sum(steps) if steps else sum(sorted(g['optionMarks'], reverse=True)[:g['claimMax']])
                        if g.get('optionMarks') else g['claimMax'] * g['perOption'])
        if spec.get('openList'):
            row['openList'] = True
        row['group'] = g
    else:
        row['marks'] = spec['marks']
    if spec.get('contextNote'):
        row['contextNote'] = '\n'.join(spec['contextNote'])
    # `steps`: the marks the scheme names for the part ("9 marks: ... 6 marks: ... 3 marks: ..." gives 0, 3, 6, 9).
    steps = spec.get('steps')
    if spec.get('slide'):
        # One list of steps for every point, or one list a point where the scheme marks them apart ("4+2+2").
        if steps and isinstance(steps[0], list):
            assert len(steps) == len(spec['slide']), spec['verbatim']
            each = [list(s) for s in steps]
        else:
            each = [steps if steps else list(range(m + 1)) for m in spec['slide']]
        sums = {0}
        for marks in each:
            sums = {s + m for s in sums for m in marks}
        row['permittedMarks'] = sorted(sums)
        if len(spec['slide']) > 1:
            label = spec['partLabel']
            row['parts'] = [{'id': f'{label.lower()}-{i}', 'verbatim': f'{label} {i}', 'marks': m,
                             'permittedMarks': list(marks)} for i, (m, marks) in enumerate(zip(spec['slide'], each), start=1)]
    elif steps:
        row['permittedMarks'] = list(steps)
    if spec.get('alone'):
        row['alone'] = True
    if row.get('permittedMarks') and max(row['permittedMarks']) != row['marks']:
        raise AssertionError(f"{spec['verbatim']}: its steps reach {max(row['permittedMarks'])}, not {row['marks']}")
    return row


def part_key(lf):
    return '-'.join(x for x in (lf['label'], lf['roman']) if x)


def paren(p):
    """ "a-i" -> "(a)(i)", "" -> "" """
    return ''.join(f'({x})' for x in p.split('-') if x)


def card_id(year, q, parts):
    if not parts or parts == ['']:
        return f'{SUBJECT}-{year}-cl-q{q}'
    if len(parts) > 1 and all('-' in p for p in parts) and len({p.split('-')[0] for p in parts}) == 1:
        # Numerals of one letter joined: q2-a-i-v.
        return f'{SUBJECT}-{year}-cl-q{q}-{parts[0]}-{parts[-1].split("-")[1]}'
    return f'{SUBJECT}-{year}-cl-q{q}-' + '-'.join(parts)


def card_ref(year, q, parts):
    if not parts or parts == ['']:
        return f'{year} CL Q{q}'
    if len(parts) == 1:
        return f'{year} CL Q{q}{paren(parts[0])}'
    last = parts[-1].split('-')[-1] if parts[-1].split('-')[0] == parts[0].split('-')[0] and '-' in parts[-1] else parts[-1]
    return f'{year} CL Q{q}{paren(parts[0])}–({last})'


def scheme_ticks(year, page, names):
    """The scheme's tick table: each tick's line and the column (one of `names`) it stands under."""
    doc = fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl-scheme.pdf'))
    spans = [s for b in doc[page - 1].get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']]
    heads = {s['text'].strip(): (s['bbox'][0] + s['bbox'][2]) / 2 for s in spans if s['text'].strip() in names}
    ticks = [((s['bbox'][0] + s['bbox'][2]) / 2, (s['bbox'][1] + s['bbox'][3]) / 2) for s in spans
             if TICK in s['text'] or '✓' in s['text']]
    rows = [(norm(s['text']), (s['bbox'][1] + s['bbox'][3]) / 2) for s in spans]
    return heads, ticks, rows


def check_rows(cid, spec, rows_out, pforms, sforms, refusals):
    ids = set()
    for r in spec['rows']:
        row = make_row(r, ids)
        claims = [r['verbatim']] if r['kind'] != 'anyN' or not r['group']['options'] else list(r['group']['options'])
        if SEP in r['verbatim'] and r['kind'] in ('point', 'criterion'):
            # A row named by the paper's own words (a statement, a picture's number, a character): the name is the
            # paper's, the answer the scheme's (a table's answer is checked below, against the scheme's table).
            head, answer = r['verbatim'].rsplit(SEP, 1)
            claims = [answer] if r['kind'] == 'criterion' else []
            if not found(head, pforms):
                refusals.append(f'{cid}: not in the paper: {head[:80]}')
        if r['kind'] == 'anyN':
            # A menu of the paper's statements, each with the scheme's answer ("statement — True"), where the scheme
            # pays the first right answer more than the rest (2026 Q16: 2, then 1 each): the statement is the paper's,
            # the answer is checked against the scheme's table in check_table.
            for o in [o for o in claims if SEP in o]:
                claims.remove(o)
                if not found(o.rsplit(SEP, 1)[0], pforms):
                    refusals.append(f'{cid}: not in the paper: {o[:80]}')
        if r.get('paperWords'):
            # A part the scheme gives marks for but prints no answer words to (2025 Q26(i): "(i) 6 marks: (2+2+2)"):
            # the row is named by the paper's own ask ("Write the case, gender and number"), the marks by the scheme.
            claims = [c for c in claims if c != r['verbatim']]
            if not found(r['verbatim'], pforms):
                refusals.append(f'{cid}: not in the paper: {r["verbatim"][:80]}')
        claims += r.get('contextNote', [])
        for c in claims:
            if not found(c, sforms):
                refusals.append(f'{cid}: not in the scheme: {c[:90]}')
        rows_out.append(row)


def check_table(year, cid, spec, sforms, refusals):
    """A table's answers (rows "statement — answer") against the scheme's: its ticks, or its words in order."""
    given = [r['verbatim'].rsplit(SEP, 1) for r in spec['rows'] if r['kind'] == 'point' and SEP in r['verbatim']]
    given += [o.rsplit(SEP, 1) for r in spec['rows'] if r['kind'] == 'anyN' for o in r['group']['options'] if SEP in o]
    if spec.get('matching') or spec.get('ticks'):
        # A table answer the scheme marks in steps ("1 mark for correct stem + 2 marks for correct ending", 2026 Q18)
        # is a criterion row, since only a criterion takes steps: its answer is still the table's.
        given += [r['verbatim'].rsplit(SEP, 1) for r in spec['rows'] if r['kind'] == 'criterion' and SEP in r['verbatim']]
    if not given:
        return
    if spec.get('ticks'):
        heads, ticks, srows = scheme_ticks(year, spec['ticks']['page'], spec['ticks']['columns'])
        # A tick belongs to the row it sits nearest: the scheme sets some a few points below their row's words
        # (2026 Q7(a) "Ajax" at y 251, its tick at 257), so a fixed tolerance either misses them or takes a neighbour's.
        at = {}
        for statement, _ in given:
            ys = [y for t, y in srows if t == norm(statement)]
            if len(ys) == 1:
                at[statement] = ys[0]
        for statement, answer in given:
            said = None
            if statement in at:
                mine = [(x, y) for x, y in ticks if abs(y - at[statement]) <= 10
                        and min(at, key=lambda k: abs(at[k] - y)) == statement]
                if len(mine) == 1:
                    said = min(heads, key=lambda h: abs(heads[h] - mine[0][0]))
            if said != answer:
                refusals.append(f'{cid}: scheme ticks {said} for "{statement[:50]}", card says {answer}')
        return
    match = spec.get('matching')
    if not match:
        refusals.append(f'{cid}: table answers have no scheme line to check them against')
        return
    if match == 'pairs':
        # The scheme prints each row of the table with its answer beside it ("Hector's father 2", 2025 Q12(a)):
        # each row's words and its answer must stand together in the scheme.
        for statement, answer in given:
            if not found(f'{statement} {answer}', sforms):
                refusals.append(f'{cid}: the scheme does not pair "{statement[:50]}" with {answer}')
        return
    lines = match if isinstance(match, list) else [match]
    for line in lines:
        if not found(line, sforms):
            refusals.append(f'{cid}: not in the scheme: {line[:80]}')
    if isinstance(match, list):
        # One scheme line an answer: "(i) true", "(a) ducebant".
        printed = [re.sub(r'^\([a-z]+\)\s*', '', t).strip() for t in match]
    else:
        # The scheme's answers in the paper's printed order, parted by commas: "3, 6, 5, 2, 4." or "E, A, D, C";
        # a table's row of answers has no commas, only spaces ("3. 2. 1.", 2025 Q7(a)).
        printed = [t.strip(' .') for t in (match.split(',') if ',' in match else match.split()) if t.strip(' .')]
    answers = [a for _, a in given]
    if isinstance(match, list) and len(match) == len(given) and all(
            norm(line) == norm(f'{a} {s}') for line, (s, a) in zip(match, given)):
        # A letter written beside each definition, the scheme printing letter and definition together
        # ("(c) a commemorative structure with an arched passage way", 2024 Q12): row "definition — (c)".
        return
    if [norm(t) for t in printed] != [norm(a) for a in answers]:
        refusals.append(f'{cid}: answers {answers} are not the scheme\'s {printed}')


def build(year):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    summ = P.summary(year)
    leaf = {(int(lf['q']), part_key(lf)): lf for lf in summ['leaves']}
    sections = {qq['n']: qq['section'] for qq in summ['questions']}
    pforms, sforms = paper_forms(year), scheme_forms(year)
    known = set(topics())
    cards, refusals, seen = [], [], []
    per_q = {}
    for spec in sit['cards']:
        q, parts = spec['q'], spec['parts']
        qs = sit['questions'][str(q)]
        cid, ref = card_id(year, q, parts), card_ref(year, q, parts)
        for p in parts or ['']:
            if (q, p) not in leaf:
                refusals.append(f'{cid}: Q{q}{paren(p)} is not a printed part')
            seen.append((q, p))
        if 'text' in spec:
            qtext = '\n'.join(spec['text'])
        elif len(parts) <= 1:
            qtext = leaf[(q, parts[0] if parts else '')]['text']
        else:
            qtext = '\n'.join(f'({p.split("-")[-1]}) ' + leaf[(q, p)]['text'] for p in parts)
        qtext = one_alphabet(qtext)
        # A card's introduction: its question's own opening lines, unless the card says otherwise (an opening that
        # points at a picture the card does not show). The section's rubric is not the question's and stays off.
        section = sections[q]
        stem = list(spec['intro'] if 'intro' in spec else qs.get('intro', []))
        if section == 'C' and uses_abbreviations(year, [qs['sources'][s] for s in spec['sources']]):
            stem += abbreviation_lines(sit['rubric']['C'])
        for line in qtext.split('\n') + stem:
            words = re.sub(r'^\([a-z]+\) ', '', line).split(SEP)[0]
            if not found(words, pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        rows = []
        check_rows(cid, spec, rows, pforms, sforms, refusals)
        check_table(year, cid, spec, sforms, refusals)
        total = sum(r['marks'] for r in rows if not r.get('alone'))
        if spec.get('or'):
            # The printed alternative to the card before it ("Answer part (i) or part (ii)", 2024 Q6(b)): carded,
            # since every printed part gets a card, but counted once in its question's marks, and worth the same.
            if not cards or cards[-1]['section'] != f'Q{q}' or cards[-1]['totalMarks'] != total:
                refusals.append(f'{cid}: an alternative must follow its partner in Q{q} and carry the same marks')
        else:
            per_q[q] = per_q.get(q, 0) + total
        for t in [spec['topic']] + spec.get('also', []):
            if t not in known:
                refusals.append(f'{cid}: unknown topic {t}')
        first = parts[0] if parts else ''
        ask = leaf[(q, first)]['text'] if (q, first) in leaf else qtext
        asking = next((l for l in qtext.split('\n') if ASKS.match(l)), ask)
        card = {
            'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
            'topicId': spec['topic'], 'conceptId': f'{SUBJECT}-' + (spec.get('concept') or slug(re.sub(r'^\([a-z]+\) ', '', asking))),
            'questionText': qtext,
        }
        if stem:
            card['stem'] = '\n'.join(stem)
        if spec.get('practiceNotes'):
            # NextStepUni's own words, shown under their own label, never as the paper's: what a part's words lean on
            # that the card does not print (2022 Q16: the features listed in Q15, the buildings the section shows).
            card['practiceNotes'] = spec['practiceNotes']
        srcs = [source_material(year, qs['sources'][s]) for s in spec['sources']]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('also'):
            card['additionalTopicIds'] = spec['also']
        gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
        if len(parts) > 1:
            gates += ['wording-join', 'parts-joined']
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': sit['reviewedAt']}
        mixed = sorted({w for text in strings(card) for w in re.findall(r'\w+', unicodedata.normalize('NFC', text))
                        if mixes_alphabets(w)})
        if mixed:
            refusals.append(f'{cid}: a word typed in two alphabets: {", ".join(mixed)}')
        cards.append(card)
    listed = {int(q) for q in sit['questions']}
    missing = sorted(k for k in set(leaf) - set(seen) if k[0] in listed)
    twice = sorted({k for k in seen if seen.count(k) > 1})
    if missing:
        refusals.append(f'printed parts with no card: {missing}')
    if twice:
        refusals.append(f'parts carded twice: {twice}')
    for q, qs in sit['questions'].items():
        if per_q.get(int(q)) != qs['schemeTotal']:
            refusals.append(f'Q{q}: cards total {per_q.get(int(q))}, scheme {qs["schemeTotal"]}')
    by_section = {}
    for q, total in per_q.items():
        by_section[sections[q]] = by_section.get(sections[q], 0) + total
    todo = sorted({s for s in sections.values()} - {sections[q] for q in listed})
    for s, total in sorted(by_section.items()):
        # A section is carded whole or not at all (its questions missing from the sitting file leave it short).
        if total != SECTION_MARKS:
            refusals.append(f'Section {s}: cards total {total}, the paper prints {SECTION_MARKS}')
    printed = P.cover_total(year)
    if not todo:
        for s in sorted(by_section):
            if s != 'A' and by_section['A'] + by_section[s] != printed:
                refusals.append(f'Section A + Section {s}: {by_section["A"] + by_section[s]}, the paper prints {printed}')
    return sit, cards, refusals, by_section, todo


def update_tags(year, cards):
    tags = [t for t in json.load(open(TAGS)) if not (t['year'] == year and t['lang'] == 'ev')]
    entry = {'subjectId': SUBJECT, 'level': 'common', 'lang': 'ev', 'year': year,
             'fileid': f'{P.fileid(year)}.pdf', 'paperKey': 'single', 'q': []}
    for q in sorted({int(c['section'][1:]) for c in cards}):
        counts = {}
        for c in cards:
            if c['section'] == f'Q{q}':
                for t in [c['topicId']] + c.get('additionalTopicIds', []):
                    counts[t] = counts.get(t, 0) + (2 if t == c['topicId'] else 1) * c['totalMarks']
        ranked = sorted(counts, key=lambda t: (-counts[t], [int(x) for x in t.split('-')[2:]]))
        item = {'n': str(q), 'primary': ranked[0]}
        if len(ranked) > 1:
            item['secondary'] = ranked[1]
        entry['q'].append(item)
    tags.append(entry)
    tags.sort(key=lambda t: (t['year'], t['lang']))
    return tags


def update_filings(year, cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-classics outline (Junior Cycle Classics: the learning outcomes of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    for group in fil['groups']:
        group['topics'] = topics()
    # File exactly the cards the deck build kept: a card the build dropped is not an ask the Atlas can show.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) != year}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']] + c.get('additionalTopicIds', []), 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    sit, cards, refusals, by_section, todo = build(year)
    for r in refusals:
        print('REFUSED', r)
    marks = ', '.join(f'{s} {t}' for s, t in sorted(by_section.items()))
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks ({marks}), {len(refusals)} refusals'
          + (f'; sections still to card: {", ".join(todo)}' if todo else ''))
    if refusals or '--check' in sys.argv:
        sys.exit(1 if refusals else 0)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    deck = sorted([c for c in old if c['year'] != year] + cards, key=lambda c: (-c['year'], c['id']))
    filings, tags = update_filings(year, cards), update_tags(year, cards)
    for path, obj in [(DECK, deck), (FILINGS, filings), (TAGS, tags)]:
        with open(path, 'w') as f:
            f.write(dump(obj) if path != TAGS else dump(obj).rstrip('\n'))
    print('wrote', os.path.relpath(DECK, ROOT), os.path.relpath(FILINGS, ROOT), os.path.relpath(TAGS, ROOT))


if __name__ == '__main__':
    main()
