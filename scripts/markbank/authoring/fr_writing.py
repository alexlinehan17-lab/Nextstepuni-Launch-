#!/usr/bin/env python3
"""Reviewed French writing additions. Run from any cwd; no legacy card is edited.

The source manifest records year-specific prompts and pages compared with
the original papers and marking schemes.
The inventory remains explicitly partial until every archive paper is reviewed.
"""
from pathlib import Path
from itertools import combinations
from fr_printed import lift as lift_printed, doc_texts
import json
import re
import hashlib
import fitz
from fr_paper import FrPaper
from fr_selection import verify_paper
from fr_reviewed_tasks import write_tasks
from fr_pdf_words import fragmented_words
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'paper-trail'))
import french_deferred  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'components/MarkBank/cards/french/writing.json'
DATA = ROOT / 'examiner-reports/french'
# The deferred sittings (2022 and 2023): their own sources, selection review, card file and audit, so
# June's files and every card built from them are untouched by them.
DEFERRED_SOURCES = ROOT / 'scripts/markbank/authoring/french-writing-sources-deferred.json'
DEFERRED_SELECTION = ROOT / 'scripts/markbank/authoring/french-selection-review-deferred.json'
DEFERRED_OUT = ROOT / 'components/MarkBank/cards/french/deferred-writing.json'
DEFERRED_REVIEW = ROOT / 'scripts/markbank/authoring/french-writing-review-deferred.json'


def norm(text):
    return re.sub(r'[^\w]', '', text.lower().replace('‐', '-'))


def assert_on_page(text, doc, page):
    assert norm(text) in norm(doc[page - 1].get_text()), (page, text)


HYPHENS = str.maketrans({'\u2010': '-', '\u2011': '-'})


def compact(text):
    """Whitespace removed and hyphen glyphs unified; every other character kept."""
    return re.sub(r'\s+', '', text).translate(HYPHENS)


def assert_exact(text, doc, pages, left=None):
    """Lift, never write: the entry must be the page's own characters."""
    for page in pages:
        pg = doc[page - 1]
        clip = fitz.Rect(left, 0, pg.rect.width, pg.rect.height) if left else None
        if compact(text) in compact(pg.get_text(clip=clip)):
            return
    raise AssertionError(('not printed verbatim', pages, text))


def printed_line(doc, page, pattern, left=None):
    """The one line on that page matching `pattern`, as printed.

    Whitespace is collapsed and a superscript ordinal the text layer splits
    ("1 st Category") is rejoined; every other character is the page's own.
    """
    pg = doc[page - 1]
    clip = fitz.Rect(left, 0, pg.rect.width, pg.rect.height) if left else None
    text = re.sub(r'(\d) (st|nd|rd|th)\b', r'\1\2', ' '.join(pg.get_text(clip=clip).split()))
    found = {m.group(0) for m in re.finditer(pattern, text)}
    assert len(found) == 1, (page, pattern, found)
    return found.pop()


# The printed "any three" instruction of each five-point Ordinary task
# (2021 onwards). The diary prints its own (config 'diaryInstruction').
CHOOSE_THREE = {
    'B2A': r'In the message,? include three of the following (?:five )?points:',
    'B2B': r'Write a postcard in French to your friend,? .{1,60}? in which you include three of the following five points:',
    'B3B': r'In the letter,? include three of the following five points:',
}
ORDINALS = ['first', 'second', 'third']

# NextStepUni's own guidance. Shown only under the app-labelled practice notes,
# never in a field the panel attributes to the SEC.
PRACTICE_GRID = ('Use the published descriptors to place the response you wrote. You are marked on this task '
                 'alone, and where it asks you to choose points or questions, on the ones you chose.')


def tiled_text(page):
    """A tiled page's words rebuilt from glyph coordinates (2011 Higher pp.10, 12
    repeat boundary glyphs across clipping tiles, so the raw text layer reads
    "Tro p boire, c’e est le cauch hemar")."""
    return ' '.join(word[4] for word in fragmented_words(page))


def lift(descriptors, doc, page):
    """Each grid descriptor as that scheme page prints it.

    The shared lists only name the descriptors. The words are matched in order
    where a printed line begins (after any bullet glyph, dash or band range, but
    never after another word, so "Mistakes in register" cannot match inside
    "Few mistakes in register"), and the card keeps the page's own
    capitalisation and internal punctuation: 2017 Higher prints "idiomatic
    French", 2013 Ordinary prints "Most words misspelt".
    """
    text, starts = '', set()
    for line in doc[page - 1].get_text().splitlines():
        line = ' '.join(line.split())
        if not line:
            continue
        if text:
            text += ' '
        starts.add(len(text))
        text += line
    lifted = []
    for descriptor in descriptors:
        words = re.findall(r'\w+', descriptor)
        pattern = re.compile(r'(?<!\w)' + r'\W+'.join(map(re.escape, words)) + r'(?!\w)', re.I)
        found = set()
        for m in pattern.finditer(text):
            line_start = max(start for start in starts if start <= m.start())
            if not re.search(r'[^\W\d_]', text[line_start:m.start()]):
                found.add(m.group(0))
        assert len(found) == 1, (page, descriptor, found)
        lifted.append(found.pop())
    return lifted


def criterion(id, label, maximum, guidance, bands=None, allowed=None):
    return dict(id=id, label=label, maxMarks=maximum,
                permittedMarks=allowed or list(range(maximum + 1)), guidance=guidance,
                **({'bands': bands} if bands else {}))


def bands(ranges, guidance):
    return [dict(label=label, marks=list(range(lo, hi + 1)), guidance=notes)
            for label, (lo, hi), notes in zip(['Top', 'Middle', 'Bottom'], ranges, guidance)]


COMMUNICATION = [
    ['Stimulus material well exploited', 'High level of textual coherence', 'Clarity in argumentation',
     'Communicative intention fulfilled', 'Little or no irrelevant material', 'Few mistakes in register'],
    ['More or less competent treatment of stimulus material', 'Reasonable level of textual coherence',
     'Comprehensible for French monoglot', 'Communicative intention more or less respected',
     'Some irrelevant material', 'Not too many mistakes in register'],
    ['Mere transcription or very poor treatment of stimulus material', 'Lack of textual coherence',
     'French monoglot would have difficulty understanding', 'Communicative intention stultified',
     'A lot of irrelevant material', 'Mistakes in register'],
]
HL_LANGUAGE = [
    ['Idiomatic French', 'Rich vocabulary', 'Complex sentences well handled', 'Few mistakes in verbs, agreement or spelling'],
    ['Vocabulary adequate', 'Verbs generally correct', 'Rule of agreement generally respected', 'Not too many mistakes in spelling'],
    ['Problems with vocabulary', 'Most verbs incorrect', 'Basic rule of agreement not respected', 'Many mistakes in spelling'],
]
OL_LANGUAGE = [
    ['very good range of vocabulary', 'verb endings, agreements, tenses nearly always correct',
     'nearly all words spelt correctly', 'good sense of register'],
    ['reasonable to good range of vocabulary', 'verb endings, tenses, agreements correct more often than incorrect',
     'at least half the words spelt correctly', 'some sense of register'],
    ['very poor to poor use of vocabulary', 'most verb endings, tenses, agreements incorrect',
     'most words misspelt', 'no sense of register'],
]

# Each Ordinary Level message/postcard/diary/letter prints its own communication
# tariff as an underlined heading on its scheme page. Lift it verbatim, never a
# shared paraphrase: 2010–2021 print "Two points" on all four tasks; 2022–2026
# print "Two parts" for B2A/B2B and "Two points" for B3A/B3B. Entries are
# (scheme PDF page, exact printed line); every line was checked against the
# rendered scheme page (2015–2026 on 11 October 2026; 2014 and 2013 on 11 October
# 2026 from their own scheme pages 12–15, 2010–2012 from pages 11–14). A year
# without an entry fails.
POINTS_5 = 'Two points required for 5 marks (3 + 2)'
PARTS_5 = 'Two parts required for 5 marks (3 + 2)'
POINTS_4 = 'Two points required for 4 marks (2 + 2)'
OL_POINT_TARIFFS = {
    2010: {'B2A': (11, POINTS_5), 'B2B': (12, POINTS_5), 'B3A': (13, POINTS_5), 'B3B': (14, POINTS_4)},
    2011: {'B2A': (11, POINTS_5), 'B2B': (12, POINTS_5), 'B3A': (13, POINTS_5), 'B3B': (14, POINTS_4)},
    2012: {'B2A': (11, POINTS_5), 'B2B': (12, POINTS_5), 'B3A': (13, POINTS_5), 'B3B': (14, POINTS_4)},
    2013: {'B2A': (12, POINTS_5), 'B2B': (13, POINTS_5), 'B3A': (14, POINTS_5), 'B3B': (15, POINTS_4)},
    2014: {'B2A': (12, POINTS_5), 'B2B': (13, POINTS_5), 'B3A': (14, POINTS_5), 'B3B': (15, POINTS_4)},
    2015: {'B2A': (12, POINTS_5), 'B2B': (13, POINTS_5), 'B3A': (14, POINTS_5), 'B3B': (15, POINTS_4)},
    2016: {'B2A': (12, POINTS_5), 'B2B': (13, POINTS_5), 'B3A': (14, POINTS_5), 'B3B': (15, POINTS_4)},
    2017: {'B2A': (14, POINTS_5), 'B2B': (15, POINTS_5), 'B3A': (16, POINTS_5), 'B3B': (17, POINTS_4)},
    2018: {'B2A': (14, POINTS_5), 'B2B': (15, POINTS_5), 'B3A': (16, POINTS_5), 'B3B': (17, POINTS_4)},
    2019: {'B2A': (12, POINTS_5), 'B2B': (13, POINTS_5), 'B3A': (14, POINTS_5), 'B3B': (15, POINTS_4)},
    2020: {'B2A': (14, POINTS_5), 'B2B': (15, POINTS_5), 'B3A': (16, POINTS_5), 'B3B': (17, POINTS_4)},
    2021: {'B2A': (14, POINTS_5), 'B2B': (15, POINTS_5), 'B3A': (16, POINTS_5), 'B3B': (17, POINTS_4)},
    2022: {'B2A': (13, PARTS_5), 'B2B': (14, PARTS_5), 'B3A': (15, POINTS_5), 'B3B': (16, POINTS_4)},
    2023: {'B2A': (13, PARTS_5), 'B2B': (14, PARTS_5), 'B3A': (15, POINTS_5), 'B3B': (16, POINTS_4)},
    2024: {'B2A': (15, PARTS_5), 'B2B': (16, PARTS_5), 'B3A': (17, POINTS_5), 'B3B': (18, POINTS_4)},
    2025: {'B2A': (14, PARTS_5), 'B2B': (15, PARTS_5), 'B3A': (16, POINTS_5), 'B3B': (17, POINTS_4)},
    2026: {'B2A': (16, PARTS_5), 'B2B': (17, PARTS_5), 'B3A': (18, POINTS_5), 'B3B': (19, POINTS_4)},
}
# The deferred sittings' own scheme pages and lines, checked the same way (20 November 2026).
OL_POINT_TARIFFS_DEFERRED = {
    2022: {'B2A': (13, POINTS_5), 'B2B': (14, POINTS_5), 'B3A': (15, POINTS_5), 'B3B': (16, POINTS_4)},
    2023: {'B2A': (12, PARTS_5), 'B2B': (13, PARTS_5), 'B3A': (14, POINTS_5), 'B3B': (15, POINTS_4)},
}


def printed_tariff(year, parent, scheme_ol, scheme_page, maximum, sitting=None):
    """Return the verified tariff line, asserting it is the page's only one."""
    tariffs = OL_POINT_TARIFFS_DEFERRED if sitting else OL_POINT_TARIFFS
    assert year in tariffs, f'No verified OL communication tariff wording for {year}'
    assert parent in tariffs[year], f'No verified OL communication tariff wording for {year} {parent}'
    page, line = tariffs[year][parent]
    assert page == scheme_page, (year, parent, page, scheme_page)
    assert line.endswith(f'for {maximum} marks ({maximum - 2} + 2)'), (year, parent, line, maximum)
    printed = [re.sub(r'\s+', ' ', text).strip() for text in scheme_ol[page - 1].get_text().splitlines()]
    assert [text for text in printed if re.search(r'required for \d+ marks', text)] == [line], (year, parent, page)
    return line


def communication_notes(config, scheme_ol, page):
    """A year's printed communication N.B. (2010–2014 print one on each OL
    writing page), asserted verbatim on that page. A page that prints the
    note while the year's source entry omits it fails rather than drops it."""
    printed = ' '.join(scheme_ol[page - 1].get_text().split())
    # A page can print its own form of the note (2010 p11 prints "NB.").
    note = config.get('olCommunicationNoteByPage', {}).get(str(page), config.get('olCommunicationNote'))
    if note is None:
        assert 'Correct tense required' not in printed, (config['year'], page)
        return []
    assert note in printed, (config['year'], page, note)
    return [note]


def language(maximum, descriptors):
    ranges = {8: [(6, 8), (3, 5), (0, 2)], 12: [(9, 12), (5, 8), (0, 4)],
              15: [(11, 15), (6, 10), (0, 5)]}[maximum]
    return criterion('language', 'Language', maximum, [], bands(ranges, descriptors))


def build_year(config):
    YEAR = config['year']
    sitting = config.get('sitting')
    selection = json.loads(DEFERRED_SELECTION.read_text()) if sitting else None
    # A deferred sitting's files are named by it ("2022-hl-deferred-000-paper.pdf"); see fr_paper.FrPaper.
    fl = (lambda level: f'{level}-deferred') if sitting else (lambda level: level)
    for level in ['hl', 'ol']:
        verify_paper(DATA / f'papers/{YEAR}-{fl(level)}-000-paper.pdf', selection)
    ol_language = [list(notes) for notes in OL_LANGUAGE]
    if config['languageBottom'] is None:
        # The 2021 scheme has only three bottom-band descriptors. Do not
        # import the additional vocabulary criterion from a later year.
        ol_language[2] = ol_language[2][1:]
    else:
        ol_language[2][0] = config['languageBottom']
    index_text = (ROOT / 'paperTrailData.ts').read_text()
    block = index_text.split('  "french": [', 1)[1].split('\n  ],', 1)[0]
    entries = [json.loads(line.strip().rstrip(',')) for line in block.splitlines() if line.strip()]
    # Reviewed window only: June sittings from 2010.
    entries = [entry for entry in entries if entry.get('sitting') == sitting and entry['year'] >= 2010]
    tags = json.loads((ROOT / 'scripts/paper-trail/topic-tags/tags/french.json').read_text())
    runtime = json.loads((ROOT / 'data/examTopics/french-runtime.json').read_text())
    cards, mappings, audit = [], [], []

    def add(level, n, parent, prompt, page, scheme_page, criteria, requirements=None, passage=None, practice=None):
        entry = next(e for e in entries if e['year'] == YEAR and e['level'] == level and e['lang'] == 'ev')
        item = next(p for p in entry['papers'] if p['label'] == ('Deferred · Exam Paper' if sitting else 'Exam Paper'))
        if 'levels' in config and {'higher': 'hl', 'ordinary': 'ol'}[level] not in config['levels']:
            # (Deferred sources.) A level not yet carded: its task is read and checked here, and its card
            # dropped at the end of build_year; its paper has no topic tags yet.
            paper = {'q': [{'n': parent, 'primary': ''}]}
        else:
            paper = next(p for p in tags if p['year'] == YEAR and p['level'] == level and p['fileid'] == item['doc']['f'])
        tag = next(q for q in paper['q'] if q['n'] == parent)
        if sitting and not tag['primary']:
            topic_ids = []
        elif sitting:
            topic_ids = french_deferred.runtime_topic_ids(YEAR, 'hl' if level == 'higher' else 'ol', 's', parent)
        else:
            topic_indexes = next(m[5] for m in runtime['questionMappings']
                                 if m[:5] == [level[0], 'e', YEAR - 2000, 's', parent])
            topic_ids = [runtime['topics'][i][0] for i in topic_indexes]
        cid = f'fr-{YEAR}-{"hl" if level == "higher" else "ol"}-{"deferred-" if sitting else ""}writing-{n.lower()}'
        printed = re.fullmatch(r'B(\d+)([A-C]?)', parent)
        reference = 'Q' + printed[1] + (f'({printed[2].lower()})' if printed[2] else '')
        if '-route-' in n:
            reference += ' · points ' + ', '.join(n.split('-')[-1])
        if '-field-' in n:
            reference += ' · field ' + n.split('-')[-1]
        source = dict(kind='source-text', label=f'Section B · {parent}', title='Printed writing task',
                      pages=[page], attribution=f'SEC French {YEAR} {level.title()} Level{" deferred examination" if sitting else ""} — © State Examinations Commission.',
                      presentationNote='Open the original task, including its illustrations and layout, then return to your answer.')
        card = dict(id=cid, subjectId='french', level=level, source='sec', kind='rubric', year=YEAR,
                    paperFileid=item['doc']['f'].removesuffix('.pdf'), section='B',
                    questionRef=f'{YEAR} {"HL" if level == "higher" else "OL"} Section B {reference}' + (' — Deferred sitting' if sitting else ''),
                    questionText=prompt, totalMarks=sum(c['maxMarks'] for c in criteria),
                    topicId=tag['primary'], conceptId=f'french-writing-{tag["primary"]}',
                    sourceMaterial=source, specVersion='lc-french-syllabus',
                    schemeCitation=f'SEC French {YEAR} {level.title()} Level marking scheme{", deferred examination" if sitting else ""}, p.{scheme_page} — © State Examinations Commission.',
                    schemeRegion=dict(schemeFileid=item['scheme']['f'], p=scheme_page, r=[0, 0, 1, 1]),
                    qa=dict(gates=['paper-prompt', 'published-french-grid', 'finite-route-expansion', 'visual-paper-scheme-review'],
                            humanReviewedBy='agent-verified', humanReviewedAt='2026-11-20' if sitting else '2026-10-07'),
                    rubric=dict(system='french', taskRequirements=requirements or [], criteria=criteria,
                                markingGuideNote='', practiceNotes=[*(practice or []), PRACTICE_GRID]))
        if level == 'higher' and config.get('hlSchemePageOffset'):
            printed_page = scheme_page + config['hlSchemePageOffset']
            card['schemeCitation'] = card['schemeCitation'].replace(f'p.{scheme_page}', f'p.{printed_page} (PDF page {scheme_page})')
        if passage:
            card['additionalSourceMaterials'] = [{**source, 'label': 'Section A passage', 'title': 'Reading passage referenced by this task', 'pages': passage}]
        task_notes = config.get('taskSourceNotes', {}).get(level, {})
        source_note = task_notes.get(n, task_notes.get(parent))
        if source_note:
            # A source discrepancy is our disclosure, not SEC text.
            card['rubric']['practiceNotes'].insert(0, source_note)
        cards.append(card)
        mappings.append(dict(cardId=cid, subjectId='french', level=level, year=YEAR, sitting=sitting or 'main',
                             paperKey='single', lang='ev', fileid=item['doc']['f'], n=n, parent=parent,
                             topicIds=topic_ids,
                             topicId=tag['primary'], pages=sorted(set([page] + (passage or []))),
                             label=f'Section B · {reference}'))

    paper = FrPaper(YEAR, 'hl', sitting=sitting)
    hl_doc = fitz.open(paper.path)
    scheme_hl = fitz.open(DATA / f'schemes/{YEAR}-{fl("hl")}.pdf')
    for notes in COMMUNICATION + HL_LANGUAGE:
        for note in notes:
            assert_on_page(note, scheme_hl, config['hlGridPage'])
    hl_communication = [lift(notes, scheme_hl, config['hlGridPage']) for notes in COMMUNICATION]
    hl_language = [lift(notes, scheme_hl, config['hlGridPage']) for notes in HL_LANGUAGE]
    for q, letter, prompt, page in paper.section_b_asks():
        parent = f'B{q}{(letter or "").upper()}'
        task_grid = config.get('hlTaskGrids', {}).get(parent, {})
        maximum = task_grid.get('criteriaMax', config['hlCriteriaMax'][0 if q == 1 else 1])
        ranges = {30: [(20, 30), (12, 19), (0, 11)],
                  20: [(13, 20), (8, 12), (0, 7)],
                  15: [(11, 15), (6, 10), (0, 5)],
                  12: [(9, 12), (5, 8), (0, 4)]}[maximum]
        override = config.get('hlPromptParagraphs', {}).get(parent)
        tiled = page in config.get('hlTiledPages', [])
        if tiled:
            # Never trust the raw layer of a tiled page: every paragraph must
            # be verified against the glyph-coordinate reconstruction.
            assert override, (YEAR, parent, 'a tiled page needs verified paragraphs')
            rebuilt = compact(tiled_text(hl_doc[page - 1]))
            for paragraph in override:
                assert compact(paragraph) in rebuilt, (YEAR, parent, paragraph)
            prompt = '\n\n'.join(override)
        elif override:
            for paragraph in override:
                assert_on_page(paragraph, hl_doc, page)
            prompt = '\n\n'.join(override)
        else:
            assert_on_page(prompt, hl_doc, page)
        prompt = prompt.replace('\uf0b7', '\n•')
        if YEAR <= 2021:
            prompt = prompt.replace(' •', '\n•')
        prompt = re.sub(r' (?=- Est)', '\n', prompt) if q == 3 else prompt
        if q == 3 and YEAR == 2026:
            prompt = prompt.replace(' - Comment', '\n- Comment').replace(' - Avez', '\n- Avez')
        word_count = 90 if q == 1 else 75
        # The paper's own word-count line: a task printed in English (2013,
        # 2016, 2018, 2020 Q2(b)) ends "(about 75 words)", not the French line.
        count_line = config.get('hlWordCountLines', {}).get(parent, f'({word_count} mots environ)')
        if tiled:
            assert compact(count_line) in rebuilt, (YEAR, parent, count_line)
        else:
            assert_exact(count_line, hl_doc, [page])
        prompt += '\n' + count_line
        criteria = [criterion('communication', 'Communication', maximum, [], bands(ranges, hl_communication)),
                    criterion('language', 'Language', maximum, [], bands(ranges, hl_language))]
        if task_grid.get('formatMarks'):
            assert_on_page('Formule', scheme_hl, config['hlGridPage'] - 1)
            criteria.insert(0, criterion('format', 'Formule · letter format', task_grid['formatMarks'],
                task_grid['formatGuidance']))
        if parent in config.get('hlNoLayoutTasks', []) or (
                'hlNoLayoutTasks' not in config and q == config['hlNoLayoutQuestion']):
            note = config.get('hlNoLayoutNote', f'Q. {q} – no particular layout required')
            assert_on_page(note, scheme_hl, config['hlGridPage'] - 1)
            assert_exact(note, scheme_hl, [config['hlGridPage'] - 1])
            criteria[0]['guidance'] = [note]
        if q == 1:
            # 2010 Q1(a) says "Dans le texte de la Question 1 (Section I)".
            ref = re.search(r'Section\s*(?:A|I),\s*Q[.,]?\s*([12])|Question\s*([12])\s*\(Section\s*I\)', prompt, re.I)
            assert ref and int(ref[1] or ref[2]) == config['hlPassageRefs'][parent], (YEAR, parent, prompt)
        add('higher', parent, parent, prompt, page, config['hlGridPage'], criteria, [],
            practice=['Write your answer in French.'],
            passage=paper.rc_pages[config['hlPassageRefs'][parent]] if q == 1 else None)
        if task_grid.get('formatMarks'):
            offset = config.get('hlSchemePageOffset', 0)
            pages = [config['hlGridPage'] - 1, config['hlGridPage']]
            cards[-1]['schemeCitation'] = (f'SEC French {YEAR} Higher Level marking scheme{", deferred examination" if sitting else ""}, '
                f'pp.{pages[0] + offset}–{pages[1] + offset} (PDF pages {pages[0]}–{pages[1]}) '
                '— © State Examinations Commission.')
        if parent in config['illustrationTasks']:
            cards[-1]['sourceMaterial'].update(
                kind='source-illustration', label='Writing illustration',
                title='Original writing prompt and illustration',
                presentationNote='Open the illustration before answering the prompt.')

    doc = fitz.open(DATA / f'papers/{YEAR}-{fl("ol")}-000-paper.pdf')
    scheme_ol = fitz.open(DATA / f'schemes/{YEAR}-{fl("ol")}.pdf')
    format_page = config['formatSchemePage']
    format_pages = config.get('formatSchemePages', [format_page])
    format_notes = config['formatNotes']
    for note in format_notes['top'] + format_notes['close'] + format_notes['deductions']:
        assert any(norm(note) in norm(scheme_ol[p - 1].get_text()) for p in format_pages), note
        assert_exact(note, scheme_ol, format_pages)
    for notes in ol_language:
        for note in notes:
            assert_on_page(note, scheme_ol, config['olLanguagePage'])
    ol_language_names = ol_language
    ol_language = [lift(notes, scheme_ol, config['olLanguagePage']) for notes in ol_language_names]
    # The paper's own Section II instruction, printed above Option A every year.
    section_page = FrPaper(YEAR, 'ol', sitting=sitting).section_b_page + 1
    in_french = printed_line(doc, section_page, r'Rédigez vos réponses en français\.')
    form_stem = config['form_stem']
    assert_on_page(form_stem, doc, config['formPage'])
    assert_exact(form_stem, doc, [config['formPage']])
    fields = config['fields']
    answers = config['answers']
    for number, (field, answer) in enumerate(zip(fields, answers), 1):
        assert_on_page(field, doc, config['formPage'])
        assert_on_page(answer, scheme_ol, config['formSchemePage'])
        assert_exact(field, doc, [config['formPage']])
        assert_exact(answer, scheme_ol, [config['formSchemePage']])
        add('ordinary', f'B1B-field-{number}', 'B1B', f'{form_stem}\n\n{number}. {field} :', config['formPage'], config['formSchemePage'],
            [criterion('answer', field, 2, [answer], allowed=config.get('fieldAllowed', {}).get(str(number), [0, 2]))])
    form_questions = config['form_questions']
    assert len(fields) == len(answers) == 5 and len(form_questions) == 4
    for prompt in form_questions:
        assert_on_page(prompt, doc, config['formPage'])
        assert_exact(prompt, doc, [config['formPage']])
    # 2012 prints the form's tense N.B. at the top of the following scheme page.
    form_notes = communication_notes(config, scheme_ol, config.get('formNotePage', config['formSchemePage']))
    # A scheme may price one form sentence with its own condition (2012 Q7:
    # "Two or more sports required here for full marks"); lift it verbatim.
    form_question_notes = config.get('formQuestionNotes', {})
    form_scheme_text = ' '.join(scheme_ol[config['formSchemePage'] - 1].get_text().split())
    for number, note in form_question_notes.items():
        assert number in {'6', '7', '8', '9'} and note in form_scheme_text, (YEAR, number, note)
    form_choose = config.get('formChoose', 3)
    assert form_choose in [3, 4]
    form_instruction = config.get('formInstruction', 'Pour 6, 7, 8 et 9 : choisissez trois questions et répondez par des phrases complètes.')
    assert_on_page(form_instruction, doc, config['formPage'])
    assert_exact(form_instruction, doc, [config['formPage']])
    form_categories = [printed_line(scheme_ol, config['formSchemePage'], r'1st Category[^.]*?message not clear\.'),
                       printed_line(scheme_ol, config['formSchemePage'], r'2nd Category[^.]*?message clear\.')]
    printed_questions = [f'{i+6}. {form_questions[i]}' for i in range(4)]
    if form_choose == 4:
        criteria = [criterion(f'communication-{i+6}', f'Communication · question {i+6}', 3,
                              [form_questions[i], *form_categories,
                               *([form_question_notes[str(i + 6)]] if str(i + 6) in form_question_notes else []),
                               *form_notes]) for i in range(4)]
        practice = []
    else:
        # The student chooses which three of the four printed questions to
        # answer: one card shows all four, and each Communication mark is for
        # one question the student chose. Each lists every printed question.
        labelled = [question + (f' — {form_question_notes[str(i + 6)]}' if str(i + 6) in form_question_notes else '')
                    for i, question in enumerate(printed_questions)]
        criteria = [criterion(f'communication-{ordinal}', f'Communication · {ordinal} question you chose', 4,
                              [*labelled, *form_categories, *form_notes]) for ordinal in ORDINALS]
        practice = ['Choose any three of the four printed questions. Each Communication mark is for one question you chose; '
                    'one question cannot earn two of them.']
    lang = language(8, ol_language)
    lang['requiresAttempt'] = True
    criteria.append(lang)
    add('ordinary', 'B1B-route-6789', 'B1B', form_stem + '\n\n' + '\n'.join(printed_questions), config['formPage'], config['formSchemePage'], criteria,
        [form_instruction], practice=practice)

    pools = config['pools']
    assert {pool[0] for pool in pools} == {'B2A', 'B2B', 'B3A', 'B3B'}
    for parent, page, scheme_page, stem, points, answers in pools:
        task_language = ol_language
        language_override = config.get('olTaskLanguageOmit', {}).get(parent)
        if language_override:
            omitted = language_override['descriptors']
            source_text = norm(scheme_ol[language_override['page'] - 1].get_text())
            for descriptor in omitted:
                assert norm(descriptor) not in source_text, (YEAR, parent, descriptor)
            task_names = [[note for note in notes if note not in omitted] for notes in ol_language_names]
            for notes in task_names:
                for note in notes:
                    assert_on_page(note, scheme_ol, language_override['page'])
            task_language = [lift(notes, scheme_ol, language_override['page']) for notes in task_names]
        # Check the English column separately: text extraction of the whole
        # bilingual page interleaves Irish and English in some SEC editions.
        clip_text = doc[page-1].get_text(clip=fitz.Rect(290, 0, doc[page-1].rect.width, doc[page-1].rect.height))
        assert norm(stem) in norm(clip_text), (parent, stem)
        assert len(points) in [3, 5]
        if len(points) == 5:
            assert 'three' in clip_text.lower()
        assert_exact(stem, doc, [page], 290)
        for point, answer in zip(points, answers):
            assert point.strip() and answer.strip(), (YEAR, parent)
            assert norm(point) in norm(clip_text), (parent, point)
            assert_on_page(answer, scheme_ol, scheme_page)
            assert_exact(point, doc, [page], 290)
            assert_exact(answer, scheme_ol, [scheme_page])
        if parent == 'B3A':
            # Each year's own diary instruction, e.g. "Note the following in your
            # diary:" (2012–2016) or "Note three of the following five points in
            # French in your diary:" (2021–2026).
            diary_instruction = config['diaryInstruction']
            assert_exact(diary_instruction, doc, [page], 290)
        choose = None
        if len(points) == 5:
            choose = diary_instruction if parent == 'B3A' else printed_line(doc, page, CHOOSE_THREE[parent], left=290)
            assert 'three of the following' in choose, (YEAR, parent, choose)
        # Each point as the paper prints it, with the paper's own list marker
        # ("-", "‐", "−" or "–"); the marked locator prefers the list line
        # over a stem that repeats the same words (2013 Q2(b)).
        printed_points = [lift_printed(doc_texts(DATA / f'papers/{YEAR}-{fl("ol")}-000-paper.pdf', [page]), f'- {point}', marks='', what=f'{YEAR} {parent}')
                          for point in points]
        for point, line in zip(points, printed_points):
            assert line.endswith(point) and re.match(r'^[-‐–−] ', line), (YEAR, parent, line)
        for chosen in [tuple(range(len(points)))] if choose else combinations(range(len(points)), 3):
            suffix = ''.join(str(i+1) for i in chosen)
            maximum = 4 if parent == 'B3B' else 5
            tariff = printed_tariff(YEAR, parent, scheme_ol, scheme_page, maximum, sitting)
            notes = communication_notes(config, scheme_ol, scheme_page)
            categories = [printed_line(scheme_ol, scheme_page, r'1st Category[^.]*?message not clear\.'),
                          printed_line(scheme_ol, scheme_page, r'2nd Category[^.]*?message clear\.')]
            if choose:
                # The student chooses which three printed points to include: each
                # Communication mark is for one point they chose, and each lists
                # the scheme's wording for every printed point.
                labelled = [f'{points[i]} — {answers[i]}' for i in range(5)]
                criteria = [criterion(f'communication-{ordinal}', f'Communication · {ordinal} point you chose', maximum,
                                      [*labelled, tariff, *notes, *categories]) for ordinal in ORDINALS]
            else:
                criteria = [criterion(f'communication-{i+1}', f'Communication · point {i+1}', maximum,
                                      [answers[i], tariff, *notes, *categories]) for i in chosen]
            if parent == 'B3B':
                criteria = [criterion('format-top', 'Format · top of page', 3,
                                      [printed_line(scheme_ol, scheme_page, r'Top of page\s*\S\s*3 marks \(France not necessary in address\)')]
                                      + format_notes['top'] + format_notes['deductions']),
                            criterion('format-close', 'Format · closing formula', 3,
                                      format_notes['close'] + format_notes['deductions'])] + criteria
            lang = language(12 if parent == 'B3B' else 15, task_language)
            if parent == 'B3B':
                lang['requiresAttempt'] = True
            criteria.append(lang)
            context = stem + (' ' + diary_instruction if parent == 'B3A' else '')
            if choose and parent == 'B2B':
                # The postcard's printed sentence continues with its instruction.
                head = stem[:stem.index('Write a postcard')]
                assert stem[len(head):] in choose, (YEAR, stem, choose)
                context = head + choose
            elif choose and parent != 'B3A':
                context += ' ' + choose
            context += '\n\n' + '\n'.join(printed_points[i] for i in chosen)
            if parent == 'B3B':
                context += '\n\n' + config['letterIdentity']
                assert norm(config['letterIdentity']) in norm(clip_text)
                assert_exact(config['letterIdentity'], doc, [page], 290)
            layout = [] if parent == 'B3B' else [printed_line(scheme_ol, scheme_page, r'(?:Ignore layout|No marks for layout)\.')]
            add('ordinary', parent if choose else f'{parent}-route-{suffix}', parent, context, page, scheme_page, criteria,
                [in_french, *([choose] if choose else []), *layout],
                practice=(['Choose any three of the five printed points. Each Communication mark is for one point you chose; '
                           'one point cannot earn two of them.'] if choose else [])
                + (['Use the formal letter layout and the supplied addresses.'] if parent == 'B3B' else []))
            if parent == 'B3B':
                cards[-1]['schemeCitation'] = cards[-1]['schemeCitation'].replace(
                    f'p.{scheme_page}', 'pp.' + ', '.join(map(str, [scheme_page, *format_pages])))
        audit.append(dict(year=YEAR, level='ordinary', question=parent, choose=3, poolSize=len(points),
                          cards=1, paperPage=page, schemePage=scheme_page))

    audit.append(dict(year=YEAR, level='ordinary', question='B1B', choose=form_choose, poolSize=4, cards=1,
                      separatelyMarkedFields=5, paperPage=config['formPage'], schemePage=config['formSchemePage']))
    audit.append(dict(year=YEAR, level='higher', question='B', routes=len(paper.section_b_asks()), paperPages=sorted({ask[3] for ask in paper.section_b_asks()}), schemePages=[config['hlGridPage'] - 1, config['hlGridPage']],
                      notes=config.get('hlSelectionNote', f'Q1a/b/c are alternatives. Q{config["hlNoLayoutQuestion"]} email bullets are all required. Q1c real/imaginary is open creative scope, not a finite response pool.')))
    for level in ['hl', 'ol']:
        for kind, suffix in [('papers', '-000-paper'), ('schemes', '')]:
            file = DATA / kind / f'{YEAR}-{fl(level)}{suffix}.pdf'
            audit.append(dict(source=str(file.relative_to(ROOT)), sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    if 'levels' in config:
        # (Deferred sources.) Both levels are still read and checked; only the listed levels' cards ship.
        keep = {{'hl': 'higher', 'ol': 'ordinary'}[level] for level in config['levels']}
        cards = [card for card in cards if card['level'] in keep]
        mappings = [row for row in mappings if row['level'] in keep]
        audit = [row for row in audit if row.get('level', 'higher' if '-hl' in row.get('source', '') else 'ordinary') in keep]
    return cards, mappings, audit


def build(sitting=None):
    configs = json.loads((DEFERRED_SOURCES if sitting else ROOT / 'scripts/markbank/authoring/french-writing-sources.json').read_text())
    cards, mappings, audit = [], [], []
    for config in configs:
        assert config.get('sitting') == sitting, config['year']
        new_cards, new_mappings, new_audit = build_year(config)
        cards.extend(new_cards)
        mappings.extend(new_mappings)
        audit.extend(new_audit)
    if not sitting:
        from fr_audit_20261130 import apply
        apply(cards, 'writing')
    (DEFERRED_OUT if sitting else OUT).write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
    write_tasks('writing', mappings, sitting=sitting or 'main')
    (DEFERRED_REVIEW if sitting else ROOT / 'scripts/markbank/authoring/french-writing-review.json').write_text(json.dumps(dict(
        status='deferred-sittings-review' if sitting else 'partial-corpus-review',
        reviewedAt='2026-11-20' if sitting else '2026-10-07', cards=len(cards), review=audit,
        examSelectionPolicy='Choosing two separately marked examination questions does not create one combined practice card. Each task is independently practicable at its own tariff.'
    ), ensure_ascii=False, indent=2) + '\n')
    print(f'Wrote {len(cards)} reviewed French writing cards and exact Atlas identities.')


if __name__ == '__main__':
    build('deferred' if '--deferred' in sys.argv[1:] else None)
