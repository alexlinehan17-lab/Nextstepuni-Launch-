#!/usr/bin/env python3
"""
Junior Cycle English: build the Mark Bank cards for a sitting from the paper and its scheme.

    python3 scripts/markbank/authoring/jc_english_cards.py 2026            # write
    python3 scripts/markbank/authoring/jc_english_cards.py 2026 --check    # rebuild in memory, compare
    python3 scripts/markbank/authoring/jc_english_cards.py 2026 --crops <dir>   # also cut every ask and source

Inputs: jc_english_paper.py (the census: one leaf per printed ask), jc_english_scheme.py (what the scheme prints
for each ask), jc_english_sittings.json (sources, pictures and the first-reading filing, all editorial).
Outputs:
  components/MarkBank/cards/jc-english/cards.json   every card of the sittings built so far (other years kept)
  scripts/atlas-model/filings/jc-english.json       card id -> [topic ids, how decided]
  scripts/paper-trail/topic-tags/tags/jc-english.json   the sitting's per-question topic tags (2026 added)
  <lane>/second-reading-input.json, <lane>/first-reading.tsv  (with --lane <dir>)

Card shapes (decided from the live types; see NOTES.md in the lane folder):
  tick-box part        question card, tariff fixed, the printed options as questionChoices, ONE row: the option
                       the scheme ticks, priced by "Award 2 marks for each correct answer" / "marks x 2".
  "Name of ..." part   question card, tariff fixed, one criterion row per "Name of X x N mark(s)" line.
  capped matching      question card, tariff fixed, one anyN row: the scheme's table of matches as options, claim
                       up to max / each of them ("Award each correct answer 2 marks up to a maximum of 10", 2022 HL Q7).
  impression / table   rubric card, system 'politics': one criterion per separately marked thing, its printed
                       bands (label, every mark the band prints), the expectation paragraphs as guidance; the
                       scheme's own answer sentences and indicative material in schemeGuidance, verbatim.
Gates (the build refuses, never repairs): every question word is the paper's text layer; every row, band,
range, descriptor and guidance line is the scheme's text layer; each question's asks add up to the marks the
paper prints for it; one card per census leaf.
"""
import hashlib
import json
import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jc_english_paper as P  # noqa: E402
import jc_english_scheme as S  # noqa: E402

ROOT = P.ROOT
SUBJECT = 'jc-english'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-english.json')  # build-deck.mjs input
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-english.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-english.json')
SITTINGS = os.path.join(HERE, 'jc_english_sittings.json')
LEVEL_WORD = {'higher': 'Higher', 'ordinary': 'Ordinary'}
SPEC = 'jc-english-specification'
REVIEWED_AT = '2026-12-15'
MANGLED = re.compile(r'[ƀ-ɏﬀ-ﬆ-�]')
SENTENCE = re.compile(r'(?<=[.’])\s+(?=[A-Z‘])')
DIRECTION = re.compile(r'^(Expect|Candidates|Reward|Mark|Award|Absence|Time and|Reference to|They |A basic)')


def flat(text):
    return re.sub(r'\s+', ' ', text).strip()


def doc_text(path):
    doc = P.open_pdf(path)
    pages = []
    for i in range(doc.page_count):
        pages.append(' '.join(l.text for l in P.page_lines(doc[i], i + 1)))
    return flat(' '.join(pages))


def join_lines(lines, verse=False):
    """The ask's printed lines as one string: a bullet starts a new line; a quotation keeps its line breaks."""
    out = ''
    for i, l in enumerate(lines):
        t = l.text
        after_list = i and lines[i - 1].text.startswith('•') and not t.startswith('•') and l.x0 < lines[i - 1].x0 - 10
        prev = lines[i - 1] if i else None
        if not out:
            out = t
        elif prev.y1 and (l.page != prev.page or l.y0 - prev.y1 > 40):
            # an answer box between two lines of the ask (2023 HL Q1 "Title of film:" between "Choose a film you
            # have studied." and "Choose two of the tips ..."; HL Q8's "Step 1: ..." opening the next page's box)
            out += '\n\n' + t
        elif prev.y1 and l.y0 - prev.y1 > 12 and out.endswith('.') and t[:1].islower():
            # a printed text to work on, set off by a blank line: no sentence of the ask starts lower-case
            # (2023 HL Q9 "tell me a story jane implored ..." under "... three lines of direct speech.")
            out += '\n\n' + t
        elif prev.page == l.page and (l.x0 - prev.x0 > 20 and prev.text.endswith((',', ':'))
                                      or prev.x0 - l.x0 > 20 and i > 1 and lines[i - 2].x0 < prev.x0 - 20):
            # a quotation set off by indentation, and the ask resuming at the margin under it (2022 OL Q4
            # "Deirdre Sullivan says," / "You can push yourself ..." / "Imagine you have had ...")
            out += '\n' + t
        elif prev.bold != l.bold or re.fullmatch(r'Dear [^,]{1,30},', prev.text):
            # a set text printed in bold inside the ask, and a letter's salutation on its own line (2022 OL Q14
            # "Dear Friend," / "Now that you have found this letter ..." / "Continue the letter.")
            out += '\n' + t
        elif t.startswith(('•', '- ')) or verse or out.endswith(('’', ':')) and t[:1].isupper() or after_list:
            # a list item; or the instruction printed at the margin under a bullet list (2025 HL Q9 "Write the text ...")
            out += '\n' + t
        else:
            out += ' ' + t
    return out


def concept(text, address):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'your', 'you', 'that', 'this', 'what', 'how', 'why',
            'which', 'is', 'are', 'for', 'with', 'on', 'from', 'by', 'be', 'as', 'have', 'has', 'do', 'does', 'it',
            'its', 'his', 'her', 'their', 'would', 'should', 'below', 'following', 'tick', 'box', 'one', 'only'}
    words = [w for w in re.findall(r"[a-z]+", text.lower().replace('’', "'")) if w not in stop and len(w) > 2]
    slug = '-'.join(words[:6])
    return f'jc-english-{slug}' if slug else f'jc-english-{address}'


def region(rect, w, h, pad=6):
    x0, y0, x1, y1 = rect
    return [round(max(0, x0 - pad) / w, 4), round(max(0, y0 - pad) / h, 4),
            round(min(w, x1 + pad) / w, 4), round(min(h, y1 + pad) / h, 4)]


ACK_HEADS = {'text': ('Texts', 'Text credits'), 'image': ('Images', 'Image credits')}


def ack_for(paper_text_pages, key, kind='text'):
    """The acknowledgement the paper prints for a page key ("p.8") under its Texts (or Images) heading, without
    its web address. The papers print it three ways: "p.8, Name - https://..." (2026), "p.3 https://..." under
    "Text credits" (2025 HL) and "Text page 13, Name" / "Image on page 15 https://..." (2025 OL). A line that is
    only a web address gives that address, which the card leaves out."""
    under = False
    if key.startswith('by:') and '&' in key:
        # 2022 OL Section A prints messages by two authors, each credited on her own line
        each = [ack_for(paper_text_pages, 'by:' + x, kind) for x in key[3:].split('&')]
        return '; '.join(each) if all(x is not None for x in each) else None
    if key.startswith('by:'):
        # 2023 lists its texts by author with no page ("McGough, Roger. An Apology. Collected Poems. London: Penguin
        # Books, 2004"): the line that starts with the name, without the web address it ends on
        for i, line in enumerate(paper_text_pages):
            if line.strip() in ACK_HEADS['text'] + ACK_HEADS['image']:
                under = line.strip() in ACK_HEADS[kind]
            elif under and line.strip().startswith(key[3:]):
                text = line.strip()
                for nxt in paper_text_pages[i + 1:]:
                    if not text.endswith(';'):
                        break
                    # 2019 HL credits Question 3's six lines of verse in one entry over two printed lines, the
                    # first ending "The Rime of the Ancient Mariner;"
                    text += ' ' + nxt.strip()
                # 2019 HL "Popkin, Gabriel. New York Times; https://www.nobelprize.org/...": the address and its ";" go
                # 2017 OL "Interview with John Carney from www.theverge.com": the "from" goes with its address
                return re.sub(r'\s+', ' ', re.sub(r'(?:\s+from)?[:,;]?\s*(?:https?://|www\.)\S*$|:\s*[\w-]+(?:\.[\w-]+)+$', '', text))
        return None
    page = key.split('.', 1)[1].strip()
    for i, line in enumerate(paper_text_pages):
        if line.strip() in ACK_HEADS['text'] + ACK_HEADS['image']:
            under = line.strip() in ACK_HEADS[kind]
            continue
        if not under:
            continue
        m = re.match(r'^Images? on page ' + re.escape(page) + r':\s*(.+)$', line.strip())
        if m:
            # 2023: "Image on page 22: Man in Hole (adapted from): www.washingtonpost.com", "Images on page 24:
            # shutterstock.com; stayglam.com": what stands before the addresses, or nothing when only addresses
            # 2022 HL prints one address without its slashes ("https:rizandnorm.tumblr.com/..."); 2022 OL credits
            # "World Book Day Ltd, 6 Bell Yard, London WC2A 2JR; kanturkcu.ie": the names keep their own commas
            # 2019 ends each line on the date the address was read ("(18/1/19)") and marks an adapted picture
            # "(adapted)" before its address: neither names anyone
            bits = re.split(r'(\s*[;,]\s*)', re.sub(r'\s*\(\d{1,2}/\d{1,2}/\d{2}\)$', '', m.group(1).strip()))
            kept = ''
            for j in range(0, len(bits), 2):
                piece = re.sub(r':?\s*(?:https?:/*|www\.)\S*$', '', bits[j].strip())
                if piece == '(adapted)':
                    piece = ''
                if piece and not re.fullmatch(r'[\w-]+(\.[\w-]+)+(/\S*)?', piece):
                    kept += (bits[j - 1].strip() + ' ' if kept else '') + piece
            return kept
        m = re.match(r'^(?:[Pp]\.\s*|Text page\s+|Image on page\s+)' + re.escape(page) + r'(?!\d)(?:\s+and\s+\d+)?'
                     r'\s*[,.]?\s*(.+)$', line.strip())
        if m:
            return re.split(r'\s+-\s+https?://|,\s*https?://|\s+https?://', m.group(1))[0].strip().rstrip(',')
        m = re.match(r'^Page ' + re.escape(page) + r':\s*(.+)$', line.strip())
        if m:
            # 2024 prints "Page 15: Landy, Derek. ... Dublin, Little" and runs on to the next line ("Island Books, 2015.")
            text = m.group(1)
            for nxt in paper_text_pages[i + 1:]:
                if re.match(r'^(Page \d+:|Material may|Texts$|Images$)', nxt.strip()):
                    break
                text += ' ' + nxt.strip()
            # the web addresses go, as in every year; the names stay as printed ("Interview with Bear Grylls,
            # www.worldwide 2016, Laura Daniels, Editor"). A credit that is only addresses ("pinterest.com;
            # plan-interntional.org; tri247.com") names no one, and the card leaves it out.
            bits = re.split(r'(\s*[,;]\s*)', text.strip())
            kept = ''
            for j in range(0, len(bits), 2):
                piece = bits[j].strip()
                if not piece or re.match(r'^(https?://|www\.)', piece) or re.fullmatch(r'[\w-]+(\.[\w-]+)+(/\S*)?', piece):
                    continue
                kept += (bits[j - 1] if kept else '') + piece
            return kept
    if '&' in page:
        # one source on two pages ("p.3&4"), each page credited on its own line (2024 OL Text A and Text B)
        each = [ack_for(paper_text_pages, f'p.{x}', kind) for x in page.split('&')]
        if all(x is not None for x in each):
            return '; '.join(x for x in each if x)
    return None


def credit(ack):
    """The name an acknowledgement gives, or '' when it prints a web address only."""
    if ack and ack.endswith(('.\u201d', '!\u201d', '?\u201d')):
        return ack + ' '  # 2023 OL: Hoban, Russell. \u201cSummer Goes.\u201d; 2022 HL: Dr. Seuss. \u201cOh, the Places You\u2019ll Go!\u201d
    return '' if not ack or re.match(r'^(https?://|www\.)', ack) else ack.rstrip('.') + '. '


def build(year, crops_dir=None):
    sittings = json.load(open(SITTINGS))[str(year)]
    cards, leaves_out, refusals, question_tags = [], [], [], {}
    for level in ('higher', 'ordinary'):
        # 2022: reading the Higher scheme and then the Ordinary paper in one process stops Python with no
        # message (exit 133) unless MuPDF's store is emptied between them
        fitz.TOOLS.store_shrink(100)
        cfg = sittings[level]
        tok = P.LEVEL_TOKEN[level]
        doc, pages, sections, questions, sources = P.census(year, level)
        census = P.summary(year, level)
        scheme = S.read(year, level, census)
        paper_flat = doc_text(P.paper_path(year, level))
        scheme_flat = doc_text(P.paper_path(year, level, 'markingschemes'))
        ack_lines = [l.text for pg in pages for l in P.page_lines(doc[pg['no'] - 1], pg['no']) if pg['no'] >= doc.page_count - 2]
        src_regions = {s['section']: s for s in census['sources']}
        fileid = P.fileid(year, level)
        lw = LEVEL_WORD[level]

        def lifted(text, where, label):
            if MANGLED.search(text):
                refusals.append(f'{label}: mangled glyph in {text!r}')
            if flat(text) not in (paper_flat if where == 'paper' else scheme_flat):
                refusals.append(f'{label}: not found on the {where}: {text[:90]!r}')
            return text

        def own_page(pno):
            # every printed line and picture on the page, above its footer
            pg = pages[pno - 1]
            ys = [(l.y0, l.y1) for l in pg['lines'] if l.y0 < 760] + [(r.y0, r.y1) for r in pg['images']]
            return {'p': pno, 'y0': min(a for a, _ in ys), 'y1': max(b for _, b in ys), 'w': pg['w'], 'h': pg['h']}

        def source_material(sec, address):
            spec = cfg['sources'][sec]
            src = {'regions': [own_page(p) for p in spec['pages']]} if 'pages' in spec else src_regions.get(sec)
            if 'cuts' in spec:
                # 2022 HL Q7's poster fills page 16 under the question's own words, and its six film images and
                # table fill page 17: each cut is [page, top, foot], so no other question's words come with it
                # 2018 OL Q9's advertisement sits beside a rough-work box: a cut may also name its left and right
                src = {'regions': [{'p': p, 'y0': y0, 'y1': y1, 'w': pages[p - 1]['w'], 'h': pages[p - 1]['h'],
                                    'x': tuple(x) or (50, 545)} for p, y0, y1, *x in spec['cuts']]}
            if 'inQuestion' in spec and 'cuts' not in spec:
                # 2022 OL Q12 prints its poem ("Books") inside the question, under one line of instruction and
                # beside a picture: the poem and the picture are the source, cut from the question's own lines
                body = next(x for x in questions if x['n'] == spec['inQuestion'])['stemLines'][spec['after']:]
                pg = pages[body[0].page - 1]
                top, foot = body[0].y0, body[-1].y1
                foot = max([foot] + [r.y1 for r in pg['images'] if r.y0 < foot and r.y1 > top])
                src = {'regions': [{'p': body[0].page, 'y0': top - 4, 'y1': foot, 'w': pg['w'], 'h': pg['h']}]}
            lifted(spec['title'], 'paper', f'{address} source title')
            # 2019 OL Q14's sentence and table are the examination's own words, credited to no one: "ack": null
            ack = spec['ack'] and ack_for(ack_lines, spec['ack'], spec.get('ackKind', 'text'))  # 2023 OL credits its poster under Images only
            if ack is None and spec['ack'] is not None:
                refusals.append(f'{address}: no acknowledgement printed for {spec["ack"]}')
            regions = [{'p': r['p'], 'r': region((r.get('x', (50, 545))[0], r['y0'] + 4, r.get('x', (50, 545))[1], r['y1']),
                                                 r['w'], r['h'])} for r in src['regions']]  # 2 above: never the furniture line
            return {
                'kind': spec['kind'], 'label': spec['label'], 'title': spec['title'],
                # 2019 OL Q14 cuts its bold sentence and its table from one page: the page is listed once
                'pages': list(dict.fromkeys(r['p'] for r in src['regions'])), 'regions': regions,
                'attribution': f'{credit(ack)}As printed in the SEC Junior Cycle English {year} {lw} Level paper — © State Examinations Commission.',
                'presentationNote': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
            }

        by_ask = {(a['q'], a['label']): a for a in scheme['asks']}
        in_question = {spec['inQuestion']: spec['after'] for spec in cfg['sources'].values() if 'inQuestion' in spec}
        own_text = {}
        scheme_doc = P.open_pdf(P.paper_path(year, level, 'markingschemes'))
        marks_by_q = {}
        unpriced = {}
        for q in questions:
            letters = q['parts'] or [None]
            for part in letters:
                label = part['label'] if part else None
                address = f"q{q['n']}" + (f"-{label}" if label else '')
                cid = f'{SUBJECT}-{year}-{tok}-{address}'
                ref = f"{year} {tok.upper()} Q{q['n']}" + (f'({label})' if label else '')
                a = by_ask[(q['n'], label)]
                kind = S.kind(a)
                # --- the ask's words, from the paper
                if part:
                    first = part['text'][0] if part['text'] else ''
                    # a quotation keeps its line breaks, unless the ask runs on after it on the same printed line
                    # (2022 HL Q4(a) "‘it’s the greening ... gets to me.’ Do you think that this is a positive or a")
                    # (2017 HL Q5(c), (d) quote the play's lines after "the best explanation of the lines,")
                    verse = part.get('verse') or first.startswith('‘') and not re.search(r'’\s+[A-Z]', first)
                    text_lines = [P.Line(part['page'], (0, 0, 0, 0), t, False) for t in part['text']]
                    question_text = join_lines(text_lines, verse=verse)
                    lead = part.get('lead', 0)
                    if lead:
                        # printed under the part before's answer area, above this part's label (2025 OL Q12(b)):
                        # its own paragraph, then the part's own words
                        LEADS[f'{SUBJECT}-{year}-{tok}-{address}'] = (join_lines(text_lines[:lead]),
                                                                       join_lines(text_lines[lead:], verse=verse))
                        question_text = '\n'.join(LEADS[f'{SUBJECT}-{year}-{tok}-{address}'])
                    stem_lines = q['stemLines'][:in_question.get(q['n'])]  # the poem printed in it is the source
                    stem = join_lines(stem_lines) if stem_lines else None
                    rng = re.match(r'In the case of parts \(([a-h])\) to \(([a-h])\)', stem or '')
                    if rng and not rng.group(1) <= address.rsplit('-', 1)[-1] <= rng.group(2):
                        stem = None  # 2023 HL Q6: the tick instruction is for (a) to (c); (d) and (e) are not its
                    pieces = [question_text] + ([stem] if stem else [])
                    # not for a joined question: its card prints the instruction once above the parts, and an
                    # instruction that names parts ("Read parts (c), (d), (e) and (f) below", 2018 OL Q8, beside
                    # (b) "Author:") repeated in every part reads as six more part letters
                    if stem and q['n'] not in cfg.get('joined', []) and any(
                            len(' '.join(p_['text']).strip()) < 8 for p_ in q['parts']):
                        # The part prints one word under the question's instruction (2026 OL Q3(a) "Almost"): a
                        # word alone does not stand as a question, so the card carries the instruction above it,
                        # as the paper does, for every part of that question alike.
                        pieces = [stem, question_text]
                        question_text, stem = stem + '\n' + question_text, None
                else:
                    # 2019 HL Q3 and OL Q14 print a table in a question with no lettered parts: the table is the
                    # source, the lines above it the question
                    question_text = join_lines(q['stemLines'][:in_question.get(q['n'])])
                    stem = None
                    pieces = [question_text]
                for t in pieces:
                    for para in t.split('\n') if part and part.get('lead') else t.split('\n\n'):
                        lifted(para, 'paper', cid)
                own_text[address] = question_text
                base = {
                    'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': level,
                    'section': q['section'], 'questionRef': ref,
                    'topicId': None, 'conceptId': concept(question_text, address),
                    'questionText': question_text,
                }
                if stem:
                    base['stem'] = stem
                before = cfg.get('context', {}).get(address)
                if before:
                    # 2025 HL Q5 "Based on the same play, ..." builds on Question 4: the card prints Question 4
                    # above its own question, as the paper does two pages before; only Question 5 is marked here
                    heads = [f'Question {b[1:]}' for b in before] + [f"Question {q['n']}"]
                    for h in heads:
                        lifted(h, 'paper', f'{cid} context head')
                    base['questionText'] = '\n\n'.join(f'{h}\n{t}' for h, t in
                                                       zip(heads, [own_text[b] for b in before] + [question_text]))
                filing = cfg['filing'].get(address)
                if not filing:
                    refusals.append(f'{cid}: no filing')
                    continue
                base['topicId'] = filing[0]
                if seconds(filing):
                    base['additionalTopicIds'] = seconds(filing)
                for sec, asks in cfg['uses'].items():
                    if address in asks:
                        base['sourceMaterial'] = source_material(sec, cid)
                pic = cfg['pictures'].get(address)
                if pic and base.get('sourceMaterial'):
                    # 2025 HL Q9 writes a post to go with the printed photograph, about the podcast Section D
                    # prints: the photograph is the card's own, the interview stays one tap away beside it
                    base['additionalSourceMaterials'] = [base.pop('sourceMaterial')]
                if pic:
                    figs = (part or q).get('figures') or []
                    pg = pages[(part or q)['page'] - 1]
                    if not figs and part:
                        figs = header_pictures(q, pages)
                        pg = pages[q['page'] - 1]
                    lifted(re.split(r',\s*| and ', pic['title'])[0], 'paper', f'{cid} picture label')  # "Picture A, Picture B and Picture C": the first label
                    caption_top = min(f[1] for f in figs) - pic.get('above', 22)  # the printed "Poster A" labels sit just above; a picture with no label above it (2025 HL Q9, Q10) is cut to itself; HL Q9 prints its words 3pt above the picture, so its cut starts inside the margin
                    box = (50, caption_top, 545, max(f[3] for f in figs) + pic.get('below', 0))  # 2024 OL Q6 prints "Picture A" under its picture
                    base['sourceMaterial'] = {
                        'kind': 'source-illustration', 'label': pic['label'], 'title': pic['title'],
                        'pages': [pg['no']], 'regions': [{'p': pg['no'], 'r': region(box, pg['w'], pg['h'])}],
                        'attribution': f"{credit(ack_for(ack_lines, pic['ack']) or ack_for(ack_lines, pic['ack'], 'image'))}As printed in the SEC Junior Cycle English {year} {lw} Level paper — © State Examinations Commission.",
                        'presentationNote': 'The pictures this question asks about, as the examination printed them.',
                    }
                pages_used = a['pages']
                citation_tail = f'Junior Cycle English {year} {lw} Level — © State Examinations Commission.'
                qa = {'gates': ['paper-text-lift', 'scheme-text-lift', 'printed-tariff', 'wording-join'],
                      'humanReviewedBy': 'agent-verified', 'humanReviewedAt': REVIEWED_AT}
                if kind == 'tick':
                    each = a['awardEach']
                    if a.get('awardEachRow'):
                        # 2024 HL prints each part's 2 marks only in its Appendix 4 table ("1a 2")
                        lifted(a['awardEachRow'], 'scheme', f'{cid} appendix price')
                    if each is None:
                        # 2024 OL Q1, Q8: the scheme prints "(10 marks)" for the question and no mark for a part.
                        # The parts go on one card of the question's marks (join_ticks); no mark is made up.
                        if a.get('schemeQuestionMarks') != q['marks']:
                            refusals.append(f'{cid}: no mark for the part, and the scheme prints {a.get("schemeQuestionMarks")} for the question')
                        unpriced[q['n']] = q['marks']
                        TICK_LEADS[cid] = flat(' '.join(a.get('echo') or []))
                    opts = [o['text'] for o in (part or q).get('options', [])]  # 2019 OL Q6 has no lettered parts
                    for o in opts:
                        lifted(o, 'paper', f'{cid} option')
                    # the scheme sets its tick mid-way down a two-line option (2024 HL Q1(d), (e)): read past it
                    # 2017 HL Q5(c): the paper hyphenates "off\u2010guard" with U+2010, the scheme with "-"
                    if flat(a['tick'].replace('\u2010', '-')).lower() not in flat(scheme_flat.replace('\u2713', ' ')).lower():  # 2023 OL Q12(c): the scheme capitalises "Nineteen sixty-nine"
                        refusals.append(f'{cid} ticked option: not found on the scheme: {a["tick"][:90]!r}')
                    # The session screen shows printed options only on French cards, so the options also stand
                    # in the question's words, one to a line, as the paper prints them under the ask.
                    # 2018 HL Q7 prints both words in its sentence ("there / their") for the student to ring one: the
                    # card draws the two words as its options, like a tick box, and its note says the scheme circles
                    if (part or {}).get('circled'):
                        CIRCLED.add(cid)
                    if (part or {}).get('lettered'):
                        LETTERED.add(cid)  # 2017 HL Q5: the scheme sets the right option's letter in a box
                    base['questionText'] = base['questionText'] + '\n' + '\n'.join(opts)
                    card = dict(base, kind='question', questionChoices=opts, totalMarks=each,
                                tariffModel={'kind': 'fixed'},
                                rows=[{'id': f'{address}-1', 'kind': 'point', 'verbatim': a['tick'], 'marks': each}],
                                qa=dict(qa, gates=qa['gates'] + ['tick-read-from-page']))
                    if each is None:
                        card['schemePages'] = pages_used
                    total = each or 0
                elif kind == 'named':
                    rows = []
                    for i, r in enumerate(a['nameRows'], 1):
                        # a table row is lifted line by line: the scheme sets a one-line cell (2019 HL Q3's "Simile")
                        # level with the middle of a three-line cell beside it, so the cells never read as one run
                        for piece in r.get('cells') or [r['line']]:
                            lifted(piece, 'scheme', f'{cid} row')
                        row = {'id': f'{address}-{i}', 'kind': 'criterion', 'verbatim': r['verbatim'], 'marks': r['marks']}
                        if r['note']:
                            m = (re.fullmatch(r'\((\d+) marks? for each (.+)\)', r['note'])
                                 or re.fullmatch(r'\((\d+)(?: \+ \1)+\)', r['note']))  # 2023 OL Q1(a) "(1 + 1)" over "any two nouns"
                            if not m:
                                refusals.append(f'{cid}: unread row note {r["note"]!r}')
                            else:
                                row['permittedMarks'] = list(range(0, r['marks'] + 1, int(m.group(1))))
                                row['contextNote'] = r['note']
                        rows.append(row)
                    total = sum(r['marks'] for r in rows)
                    card = dict(base, kind='question', totalMarks=total, tariffModel={'kind': 'fixed'}, rows=rows, qa=qa)
                elif kind == 'band':
                    prose = [p for p in (a.get('questionProse') or []) + a['prose']] if a.get('inherited') else a['prose']
                    answer, guidance = [], []
                    for para in prose:
                        for piece in S.JOINED.get(para, [para]):
                            lifted(piece, 'scheme', f'{cid} guidance')
                        sentences = SENTENCE.split(para)
                        lead = []
                        while sentences and not DIRECTION.match(sentences[0]) and not guidance:
                            lead.append(sentences.pop(0))
                        if lead:
                            answer.append(' '.join(lead))
                        if sentences:
                            guidance.append(' '.join(sentences))
                    imp = a['impression']['text'] if a['impression'] else None
                    if imp:
                        lifted(imp, 'scheme', f'{cid} impression line')
                    bands = []
                    for b in a['bands'] or []:
                        for piece in S.JOINED.get(b['label'], [b['label']]):
                            lifted(piece, 'scheme', f'{cid} band')
                        lifted(b['printed'], 'scheme', f'{cid} band range')
                        desc = ' '.join(b.get('descriptor') or [])
                        for d in b.get('descriptor') or []:
                            # a grid cell wraps over several printed lines, and the flat text interleaves the
                            # band name and range between them: each printed line must be the scheme's
                            for piece in S.JOINED.get(d, [d]):
                                lifted(piece, 'scheme', f'{cid} descriptor')
                        band = {'label': b['label'], 'marks': b['marks'], 'guidance': desc}
                        bands.append(band)
                    if bands:
                        ex = max(m for b in bands for m in b['marks'])
                        permitted = sorted({m for b in bands for m in b['marks']})
                    else:
                        # "Mark by impression Ex 3 marks." and no grid (2025 OL Q6(b), HL Q2): any mark to Ex
                        ex = a['impression']['ex']
                        permitted = list(range(ex + 1))
                    gband = [{'label': b['label'], 'marks': b['marks'],
                              'guidance': list(b_desc)} for b, b_desc in
                             zip(bands, [x.get('descriptor') or [] for x in a['bands'] or []])]
                    lines = answer + guidance
                    if a['indicative']:
                        lifted(a.get('indicativeHead', ''), 'scheme', f'{cid} indicative head')
                        for line in a['indicative']:
                            lifted(line, 'scheme', f'{cid} indicative')
                        lines += [a['indicativeHead']] + a['indicative']
                    label_line = imp or 'Mark'
                    if re.fullmatch(r'\(\d+ marks?\)', label_line):
                        label_line = 'Mark'  # 2018 OL Q4(c) prints only "(3 marks)": no line to name the mark
                    label_line = re.sub(rf'\s*\({ex} marks?\)$', '', label_line)  # 2018 OL "Mark by impression Ex 10 (10 marks)": the price again
                    table = all(len(b['marks']) == 1 for b in bands)
                    own = ('The scheme marks this answer on the table it prints: pick the one row that fits your whole answer.'
                           if table else
                           'The scheme marks this answer by impression: place your whole answer in one band of the grid it '
                           'prints. Its indicative material is examples of what can earn credit, not a checklist.')
                    if not bands:
                        own = ('The scheme marks this answer by impression, out of the marks it prints, and prints no '
                               'grid of bands: give your whole answer one mark. Its indicative material is examples of '
                               'what can earn credit, not a checklist.')
                    criteria = [{'id': 'impression', 'label': label_line, 'maxMarks': ex, 'permittedMarks': permitted,
                                 'guidance': lines, **({'bands': gband} if bands else {})}]
                    if any(b.get('ladder') for b in a['bands'] or []):
                        # 2023 OL Q13(a): "Award 1 mark for standard response.  Award 2 marks for candidate who
                        # attempts something more eye-catching." 0, 1 and 2 are the whole ladder: the sentences
                        # head the guidance, as printed, and the answer takes one of them or nothing
                        criteria[0].pop('bands')
                        criteria[0]['permittedMarks'] = list(range(ex + 1))
                        criteria[0]['guidance'] = [b['label'] for b in a['bands']] + criteria[0]['guidance']
                        own = ('The scheme prints a mark for each kind of answer: give your answer the one that fits '
                               'it, or 0 if it fits neither.')
                    per = re.search(r'\bmarks per (\w+)\.?$', imp or '')
                    if per and not bands:
                        # "Mark by impression Ex 5 marks per term." (2025 HL Q2): the indicative material heads
                        # each term with its own line ("Tone"), so each term is a line marked on its own
                        groups, cur = [], None
                        for line in a['indicative']:
                            if not line.startswith('•'):
                                cur = [line, []]
                                groups.append(cur)
                            elif cur is not None:
                                cur[1].append(line)
                        criteria = [{'id': f'{per.group(1)}-{i}', 'label': head, 'maxMarks': ex,
                                     'permittedMarks': permitted,
                                     'guidance': ((answer + guidance + [imp]) if i == 1 else []) + [a['indicativeHead']] + body}
                                    for i, (head, body) in enumerate(groups, 1)]
                        own = (f'The scheme marks each {per.group(1)} by impression, out of {ex}, and prints no grid of '
                               f'bands: give each {per.group(1)} its own mark. Its indicative material is examples of '
                               'what can earn credit, not a checklist.')
                    app = re.search(r'See Appendix (\d+)', imp or '')
                    if app:
                        # "Mark by impression Ex 15 marks-See Appendix 3." (2025 HL Q7): mark on the grid as
                        # printed; the appendix then raises the mark that year, and its lines go after the guidance
                        extra_lines = appendix_lines(scheme_doc, int(app.group(1)))
                        for t in extra_lines:
                            for piece in re.split(r' — |(?<=:) ', t) if ' — ' in t else [t]:
                                # a table row is its head cell and row cell read together: each cell is printed
                                lifted(piece, 'scheme', f'{cid} appendix')
                        criteria[0]['guidance'] = criteria[0]['guidance'] + extra_lines
                        own += (f' For this question the scheme then applies its Appendix {app.group(1)}: its lines '
                                'are at the end of the guidance.')
                    if imp and re.match(r'^Mark each (\w+) by impression', imp):
                        # "Mark each scene by impression Ex 9 marks." over the paper's "Scene 1" and "Scene 2"
                        # answer spaces: one grid per scene, each placed on its own.
                        thing = re.match(r'^Mark each (\w+)', imp).group(1)
                        count = len({m.group(0) for m in re.finditer(rf'\b{thing.capitalize()} \d\b', paper_flat)})
                        criteria = [dict(criteria[0], id=f'{thing}-{i}', guidance=lines if i == 1 else [])
                                    for i in range(1, count + 1)]
                        own = (f'The scheme marks each {thing} by impression on the grid it prints: the first grid is your '
                               f'{thing} 1, the second your {thing} 2. Place each in one band.')
                    focus = cfg.get('foci', {}).get(address)
                    times = (a['impression'] or {}).get('times')
                    if times:
                        # 2024 OL Q11(c) "Mark by impression Ex 10 x 3" over the paper's "Image 1:" to "Image 3:"
                        # answer spaces: one grid per image, each placed on its own
                        thing = (focus or [None])[0]
                        if not thing:
                            refusals.append(f'{cid}: "x {times}" and no focus word for what is marked {times} times')
                        else:
                            for i in range(1, times + 1):
                                lifted(f'{thing.capitalize()} {i}', 'paper', f'{cid} answer space')
                            criteria = [dict(criteria[0], id=f'{thing}-{i}', guidance=lines if i == 1 else [])
                                        for i in range(1, times + 1)]
                            own = (f'The scheme marks each {thing} by impression on the grid it prints, {times} times: '
                                   f'the first grid is your {thing} 1, the next your {thing} 2, and so on. Place each in one band.')
                    tm = S.TIMES_MARK.fullmatch(imp or '')
                    if tm and not bands:
                        # 2017 HL Q7 "(5 × 1 marks)" over guidance on what counts ("Expect candidates to nominate five
                        # adjectives ..."): a mark for each the student gives that the guidance accepts
                        criteria[0]['label'] = 'Mark'
                        criteria[0]['guidance'] = [imp] + criteria[0]['guidance']
                        own = (f'The scheme prints {imp}: {tm.group(2)} mark for each answer that fits its guidance, '
                               f'up to {tm.group(1)}.')
                    tf = a.get('trueFalse')
                    if tf:
                        # 2017 OL Q10: each statement's T or F earns the mark the scheme prints for it ("(2 × 1 marks)"),
                        # and each "Explain your choice." is marked on the table, one row each
                        lifted(tf['priceLine'], 'scheme', f'{cid} price')
                        lifted(tf['explain'], 'paper', f'{cid} explain')
                        grid = criteria[0]
                        criteria = []
                        for i, row in enumerate(tf['rows'], 1):
                            lifted(row['statement'], 'paper', f'{cid} statement')
                            lifted(row['statement'], 'scheme', f'{cid} statement')
                            criteria.append({'id': f'statement-{i}', 'label': row['statement'], 'maxMarks': tf['each'],
                                             'permittedMarks': list(range(tf['each'] + 1)),
                                             'guidance': [row['answer'], tf['priceLine']] if i == 1 else [row['answer']]})
                            criteria.append(dict(grid, id=f'explain-{i}', label=tf['explain'],
                                                 guidance=grid['guidance'] + ([imp] if imp else []) if i == 1 else []))
                            # the paper prints each statement on its own line, its box beside it
                            base['questionText'] = re.sub(r'\s*' + re.escape(row['statement']), '\n\n' + row['statement'],
                                                          base['questionText'], count=1)
                        own = (f"The scheme gives {tf['each']} mark for each statement's T or F, the answer under it, and "
                               'marks each explanation by impression on the table it prints: place each explanation in '
                               'one row of its own.')
                    total = sum(c['maxMarks'] for c in criteria)
                    rubric_card = dict(base, kind='rubric', totalMarks=total,
                                       rubric={'system': 'french', 'taskRequirements': [], 'criteria': criteria,
                                               'markingGuideNote': '', 'practiceNotes': [own]},
                                       schemePages=pages_used)
                    if a['nameRows']:
                        # A priced name beside the grid ("Name of film x 2 marks"): its own point card, as the
                        # grid carries no answer rows. Both cards cite the question; the census leaf is one.
                        rows = []
                        for i, r in enumerate(a['nameRows'], 1):
                            lifted(r['line'], 'scheme', f'{cid} row')
                            rows.append({'id': f'{address}-1-{i}', 'kind': 'criterion', 'verbatim': r['verbatim'], 'marks': r['marks']})
                        first_focus, grid_focus = focus if focus else ('name', f'{thing}s')
                        named = dict(base, id=f'{cid}-1', questionRef=f'{ref} \u2014 {first_focus}', kind='question',
                                     totalMarks=sum(r['marks'] for r in rows), tariffModel={'kind': 'fixed'}, rows=rows,
                                     conceptId=base['conceptId'] + '-' + first_focus.replace(' ', '-'))
                        rubric_card = dict(rubric_card, id=f'{cid}-2', questionRef=f'{ref} \u2014 {grid_focus}',
                                           conceptId=base['conceptId'] + '-' + grid_focus.replace(' ', '-'))
                        extra = [named]
                        total += named['totalMarks']
                    else:
                        extra = []
                    card = rubric_card
                elif kind == 'free':
                    # 2017 OL Q16(a), (b): "No marks awarded for (a) and (b)": the student names what (c) is about.
                    # The part goes on (c)'s card (the sitting joins the question), with the scheme's line.
                    lifted(a['free'], 'scheme', f'{cid} no marks')
                    if q['n'] not in cfg.get('joined', []):
                        refusals.append(f'{cid}: a part with no marks, and its question is not joined')
                    FREE[cid] = a['free']
                    card = dict(base, kind='question', totalMarks=0, tariffModel={'kind': 'fixed'}, rows=[],
                                schemePages=pages_used, qa=qa)
                    total = 0
                elif kind == 'capped':
                    # 2022 HL Q7: "Award each correct answer 2 marks up to a maximum of 10 marks" over the scheme's
                    # table of six matches. A student claims each match they made, up to the five the marks pay.
                    c = a['capped']
                    lifted(c['line'], 'scheme', f'{cid} price')
                    opts = []
                    for name, number in c['rows']:
                        lifted(f'{name} {number}', 'scheme', f'{cid} match')
                        opts.append(f'{name} \u2014 {number}')
                    if c['max'] % c['each'] or c['max'] // c['each'] > len(opts):
                        refusals.append(f'{cid}: {c["max"]} is not a whole number of {c["each"]}-mark matches')
                    rows = [{'id': f'{address}-1', 'kind': 'anyN', 'verbatim': ' / '.join(opts), 'marks': None,
                             'group': {'claimMax': c['max'] // c['each'], 'perOption': c['each'], 'options': opts}}]
                    total = c['max']
                    card = dict(base, kind='question', totalMarks=total, tariffModel={'kind': 'fixed'}, rows=rows,
                                schemePages=pages_used, qa=qa)
                else:
                    refusals.append(f'{cid}: scheme block not read ({kind})')
                    continue
                if not a['echoMatches']:
                    card.setdefault('_echoDiff', ' / '.join(a['echo']))
                marks_by_q.setdefault(q['n'], 0)
                marks_by_q[q['n']] += total
                if kind == 'band' and extra:
                    cards.extend(extra)
                cards.append(card)
                for each_card in (extra if kind == 'band' else []) + [card]:
                    leaves_out.append({'card': each_card['id'], 'page': (part or q)['page'], 'level': level, 'q': q['n'],
                                       'label': label, 'filing': filing, 'question': question_text, 'stem': stem,
                                       'focus': each_card['questionRef'].split(' \u2014 ')[1] if ' \u2014 ' in each_card['questionRef'] else None,
                                       'choices': card.get('questionChoices'), 'source': base.get('sourceMaterial'),
                                       'crop': crop_box(part, q, pages)})
                question_tags.setdefault((level, q['n']), []).append(filing)
        for n, m in unpriced.items():
            lifted(f'Question {n}', 'scheme', f'{year} {level} Q{n} head')
            join_ticks(cards, leaves_out, n, year, tok, m)
            marks_by_q[n] = marks_by_q.get(n, 0) + m
        for n in cfg.get('joined', []):
            # Lane rule, 15 Dec 2026 (jc/JC-LANE.md, "Which parts go on one card"): a part that cannot be answered
            # without an earlier part goes on that part's card. Each part keeps its own marks and lines.
            join_parts(cards, leaves_out, n, year, tok, refusals, scheme_flat)
        # Answer spaces can request details that are absent from the prose.
        # An empty part key places the labels after the whole question.
        fields = {
            (2019, 10, 'a'): (14, ['Title of novel or play:', 'Name of character:']),
            (2019, 10, 'c'): (15, ['Title of novel or play:', 'Name of character:']),
            (2019, 13, 'a'): (20, ['Title of poem:', 'Name of poet:']),
            (2022, 8, 'a'): (13, ['Title of play or film:', 'Name of character:']),
            (2022, 10, ''): (17, ['Title of novel:', 'Author:']),
            (2022, 11, ''): (19, ['Title of novel or film or play:']),
            (2022, 13, 'a'): (21, ['Title of poem:', 'Name of poet:']),
            (2023, 4, 'a'): (7, ['Title of Poem:', 'Name of Poet:']),
            (2023, 8, ''): (14, ['The picture I have chosen is:']),
            (2023, 10, 'a'): (16, ['Name of novel:', 'Author:']),
            (2023, 10, 'c'): (17, ["Character's name:"]),
            (2023, 14, 'a'): (24, ['Title of film:', 'Director of film:']),
            (2024, 6, ''): (13, ['Chosen picture:', 'Title:', 'Article:']),
            (2024, 7, 'a'): (14, ['Title of novel:', 'Author:', 'Name of an important character in your chosen novel:']),
            (2024, 10, ''): (21, ['Chosen destination:']),
            (2025, 10, 'a'): (17, ['Play:', 'Playwright:']),
            (2026, 6, 'a'): (13, ['Name of novel or short story:', 'Name of author:']),
        }
        if level == 'ordinary':
            for (sitting, number, part), (page, labels) in fields.items():
                if year != sitting:
                    continue
                cid = f'jc-english-{year}-ol-q{number}'
                card = next(c for c in cards if c['id'] == cid)
                lines = [' '.join(line.split()) for line in doc[page - 1].get_text().splitlines()]
                for label in labels:
                    if label not in lines:
                        refusals.append(f'{cid}: missing answer field on p{page}: {label}')
                prompt = card['questionText'].splitlines()
                pos = len(prompt)
                if part:
                    pos = next(i + 1 for i, line in enumerate(prompt) if line.startswith(f'({part}) '))
                prompt[pos:pos] = labels
                card['questionText'] = '\n'.join(prompt)
        for q in questions:
            if marks_by_q.get(q['n']) != q['marks']:
                refusals.append(f'{year} {level} Q{q["n"]}: asks add to {marks_by_q.get(q["n"])}, paper prints {q["marks"]}')
        covered = {(l['q'], l['label']) for l in leaves_out if l['level'] == level}
        if covered != {(l['q'], l['label']) for l in census['leaves']}:
            refusals.append(f'{year} {level}: {len(covered)} asks carded of {len(census["leaves"])} printed')
    ids = [c['id'] for c in cards]
    if len(set(ids)) != len(ids):
        refusals.append('duplicate card ids')
    seen = {}
    for c in cards:
        if c['conceptId'] in seen:
            c['conceptId'] = f"{c['conceptId']}-{c['id'].rsplit('-', 2)[-2]}-{c['id'].rsplit('-', 1)[-1]}"
        seen[c['conceptId']] = c['id']
    return cards, leaves_out, refusals, question_tags


JOIN_NOTE = ('One card for the whole question: {later} {verb} about what you name in {named}. Mark each part on its own: '
             'the names in {named} earn their own marks, and {grids} {go} in one band of {its} own grid.')


def listed(items):
    """'(b) and (c)', '(b), (c) and (d)'."""
    return ', '.join(items[:-1]) + ' and ' + items[-1] if len(items) > 1 else ''.join(items)


FREE_NOTE = ('One card for the whole question: {later} {verb} about what you name in {free}. The scheme gives no marks '
             'for {free}: {grids} {go} in one band of {its} own grid.')

JOIN_GRIDS_NOTE = ('One card for the whole question: {later} {verb} on your answer to (a). Mark each part on its own: '
                   '{grids} {go} in one band of {its} own grid.')


WHOLE_NOTE = ('One card for the whole question, as the paper prints it. Mark each line on its own: the {first} earns '
              'its own marks, and the {rest} each go in one band of their own grid.')


def appendix_lines(doc, n):
    """The lines of the scheme's Appendix n, from its heading to the next appendix: each paragraph one line, and
    its table one line per printed row, cells side by side ("For candidates awarded — Award", "1 or 2 marks — 11
    marks"): the build traces a line with its punctuation removed, so a row's two cells must stay adjacent."""
    lines, on = [], False
    for i in range(doc.page_count):
        for l in P.page_lines(doc[i], i + 1):
            if re.match(r'^Appendix \d+\b', l.text):
                if on:
                    break
                on = bool(re.match(rf'^Appendix {n}\b', l.text))
            if on and not (l.y0 > 760 and P.FURNITURE.match(l.text)):
                lines.append(l)
        else:
            continue
        break
    rows = []
    for l in lines:
        if rows and rows[-1][0].page == l.page and abs(rows[-1][0].y0 - l.y0) < 3:
            rows[-1].append(l)
        else:
            rows.append([l])
    out, para, head, prev = [], [], None, None
    for r in rows:
        if len(r) == 2:
            if para:
                out.append(' '.join(para))
                para = []
            if head is None:
                head = (r[0].text, r[1].text)
                out.append(f"{head[0].rstrip(':')} \u2014 {head[1].rstrip(':')}")
            else:
                out.append(f'{r[0].text} \u2014 {r[1].text}')
            prev = r[-1]
            continue
        l = r[0]
        if para and (l.page != prev.page or l.y0 - prev.y1 > 8):
            out.append(' '.join(para))
            para = []
        para.append(l.text)
        prev = l
    if para:
        out.append(' '.join(para))
    return out


LEADS = {}  # card id -> (the lead-in printed above the part's label, the part's own words)
TICK_LEADS = {}  # unpriced tick part's card id -> the part as the scheme reprints it above its ticked option
CIRCLED = set()  # card ids of parts the student answers by ringing one of two printed words (2018 HL Q7)
LETTERED = set()  # card ids of parts the student answers with an option's letter in a box (2017 HL Q5, OL Q1)
FREE = {}  # card id of a part the scheme gives no marks -> its line ("No marks awarded for (a) and (b)", 2017 OL Q16)


def header_pictures(q, pages):
    """The pictures printed between a lettered question's header and its first letter (2024 HL Q3's Pictures A and
    B, OL Q5's poster): the census leaves them unplaced, and a sittings picture entry puts them on the parts. Stacked
    slices of one picture are joined; the rough-work panel is not a picture."""
    pg = pages[q['page'] - 1]
    first = q['parts'][0]
    limit = first['y0'] if first['page'] == q['page'] else 800
    rough = [l for l in pg['lines'] if l.text.lower().startswith('optional rough work')]
    pics = []
    for img in sorted(pg['images'], key=lambda r: r.y0):
        if img.y0 < q['y'] or img.y0 >= limit or any(img.contains(fitz.Rect(l.x0, l.y0, l.x1, l.y1)) for l in rough):
            continue
        if pics and abs(pics[-1].x0 - img.x0) < 2 and abs(pics[-1].x1 - img.x1) < 2 and abs(pics[-1].y1 - img.y0) < 2:
            pics[-1] = pics[-1] | img
        else:
            pics.append(fitz.Rect(img))
    return [[p.x0, p.y0, p.x1, p.y1] for p in pics]


TICK_NOTE = ('One card for the whole question: the scheme prints {marks} marks for Question {n} and no mark for each '
             'part. Check your answers against the {how} answers, then give the question one mark out of {marks}.')


def join_ticks(cards, leaves_out, n, year, tok, marks):
    """Put the tick-box parts of question n (this level) on one card of the question's printed marks, when the
    scheme prints no mark for a part (2024 OL Q1, Q8: "(10 marks)" for the question only). The parts keep their
    order, their printed options and their ticked answers; two marks a part would be a number of our own."""
    prefix = f'{SUBJECT}-{year}-{tok}-q{n}-'
    parts = [c for c in cards if c['id'].startswith(prefix)]
    labels = [c['id'][len(prefix):] for c in parts]
    first = parts[0]
    circled = any(c['id'] in CIRCLED for c in parts)
    topics = list(dict.fromkeys([c['topicId'] for c in parts] + [t for c in parts for t in c.get('additionalTopicIds', [])]))
    joined = {k: v for k, v in first.items() if k not in ('rows', 'tariffModel', 'questionChoices', 'additionalTopicIds')}
    joined.update({
        'id': prefix[:-1],
        'questionRef': f"{year} {tok.upper()} Q{n}({labels[0]})\u2013({labels[-1]})",
        'questionText': '\n'.join(f"({l}) {c['questionText']}" for l, c in zip(labels, parts)),
        'partChoices': [{'part': l, 'options': c['questionChoices']} for l, c in zip(labels, parts)],
        'kind': 'rubric', 'totalMarks': marks,
        'rubric': {'system': 'french', 'taskRequirements': [], 'markingGuideNote': '',
                   'criteria': [{'id': 'question', 'label': f'Question {n}', 'maxMarks': marks,
                                 'permittedMarks': list(range(marks + 1)),
                                 # each part as the scheme reprints it, then the option it ticks: both scheme lines
                                 'guidance': [x for l, c in zip(labels, parts) for x in
                                              ([f"({l}) {TICK_LEADS[c['id']]}"] if TICK_LEADS.get(c['id']) else [])
                                              + [c['rows'][0]['verbatim']]]}],
                   # 2018 HL Q7's scheme rings its answers ("circle the one homophone that is correct")
                   'practiceNotes': [TICK_NOTE.format(marks=marks, n=n, how='circled' if circled else 'lettered' if any(
                       c['id'] in LETTERED for c in parts) else 'ticked')]},
        'schemePages': sorted({p for c in parts for p in c.get('schemePages', [])}), 'topicId': topics[0],
        'qa': dict(first['qa'], gates=first['qa']['gates'] + ['parts-joined']),
    })
    if topics[1:]:
        joined['additionalTopicIds'] = topics[1:]
    at = cards.index(first)
    cards[:] = [c for c in cards if c not in parts]
    cards.insert(at, joined)
    for leaf in leaves_out:
        if leaf['card'] in {c['id'] for c in parts}:
            leaf['card'] = joined['id']


def join_parts(cards, leaves_out, n, year, tok, refusals, scheme_flat):
    """Put every part of printed question n (this level) on one card: the parts that name the student's own text
    in (a) and the parts that then write about it. Named rows become mark lines of the grid card; each graded part
    keeps its own grid. The card cites the run of parts ("2026 OL Q6(a)–(c)"), which reconcile reads as each."""
    prefix = f'{SUBJECT}-{year}-{tok}-q{n}-'
    parts = [c for c in cards if c['id'].startswith(prefix)]
    if len(parts) < 2:
        refusals.append(f'{prefix}*: fewer than two parts to join')
        return
    # a part carded as its names and its grid (2022 OL Q13(a) "— name", "— theme": q13-a-1, q13-a-2) keeps its
    # printed letter on the joined card
    labels = [re.sub(r'-\d+$', '', c['id'][len(prefix):]) for c in parts]
    stems = {c.get('stem') for c in parts}
    if len(stems) != 1:
        refusals.append(f'{prefix}*: the parts print different instructions')
        return
    # An unlettered question carded as named asks ("2026 OL Q2 — name", "— scenes"): each card already prints
    # the whole question, so the joined card prints it once and each line opens with nothing added.
    foci = [c['questionRef'].split(' — ', 1)[1] if ' — ' in c['questionRef'] else None for c in parts]
    whole = all(foci)
    if whole and len({c['questionText'] for c in parts}) != 1:
        refusals.append(f'{prefix}*: the named asks print different question text')
        return
    if whole:
        labels = foci
    criteria, pages, notes, gates, own_notes, shown = [], [], [], [], {}, set()
    for label, c in zip(labels, parts):
        gates += [g for g in c.get('qa', {}).get('gates', []) if g not in gates]
        # Each part's lines open with the part as the scheme reprints it ("(b) Describe what is interesting ..."),
        # so the student sees which part a line or grid marks; the labels stay the scheme's own lines. A part the
        # scheme does not reprint (2025 OL Q6(a), Q12(a): only "Name of poem", "Name of poet") opens with its rows.
        heading = [] if whole else [f"({label}) {LEADS.get(c['id'], (None, c['questionText']))[1]}"]
        if heading and flat(heading[0]).rstrip('.?') not in scheme_flat:
            # the scheme reprints the part in words of its own (2024 HL Q4(a) "Using a novel or a play ..."): its line
            reprint = flat(c.get('_echoDiff', '').replace(' / ', ' '))
            heading = [f'({label}) {reprint}'] if reprint and flat(f'({label}) {reprint}') in scheme_flat else []
        if label in shown:
            heading = []
        shown.add(label)
        if c['kind'] == 'question':
            for i, r in enumerate(c['rows'], 1):
                criteria.append({'id': f"{label.replace(' ', '-')}-{i}", 'label': r['verbatim'], 'maxMarks': r['marks'],
                                 'permittedMarks': r.get('permittedMarks') or list(range(r['marks'] + 1)),
                                 'guidance': (heading if i == 1 else []) + ([r['contextNote']] if r.get('contextNote') else [])})
        else:
            for k in c['rubric']['criteria']:
                criteria.append(dict(k, id=f"{label.replace(' ', '-')}-{k['id']}", guidance=heading + k['guidance']))
            own_notes[label] = c['rubric']['practiceNotes']
            notes += [x for x in c['rubric']['practiceNotes'] if x not in notes]
            pages += [x for x in c.get('schemePages', []) if x not in pages]
    if len({tuple(v) for v in own_notes.values()}) > 1:
        # the graded parts are marked differently (2025 OL Q6: (b) has no grid, (c) has one): each note names its parts
        notes = [listed([f'({l})' for l, v in own_notes.items() if x in v]) + ': ' + x for x in notes]
    graded = [l for l, c in zip(labels, parts) if c['kind'] == 'rubric' and any(k.get('bands') for k in c['rubric']['criteria'])]
    ungraded = [(l, c['totalMarks']) for l, c in zip(labels, parts) if c['kind'] == 'rubric' and l not in graded]
    named = [labels[0]]
    for l, c in list(zip(labels, parts))[1:]:
        # 2017 OL Q3, 2018 OL Q4: (b) names something too ("Name an important character ...", "Name of poet:"), and
        # earns its own mark like (a); 2025 OL Q12(b) "Heading" names nothing
        if l in named or c['kind'] != 'question' or not re.match(r'Name\b|.*:$', c['questionText'].strip()):
            break
        named.append(l)
    named = named if len(named) > 1 and labels.count(named[-1]) == 1 else named[:1]
    later = listed([f'({l})' for l in dict.fromkeys(labels) if l not in named])
    note = JOIN_NOTE.format(later=later, named=listed([f'({l})' for l in named]),
                            verb='ask' if len([l for l in dict.fromkeys(labels) if l not in named]) > 1 else 'asks',
                            grids=listed([f'({l})' for l in graded]),
                            go='goes' if len(graded) == 1 else 'each go', its='its' if len(graded) == 1 else 'their')
    if parts[0]['kind'] != 'question':
        # (a) names nothing on a line of its own (2024 HL Q4, Q8): every part is a grid, and the later ones build on it
        note = JOIN_GRIDS_NOTE.format(later=later, verb='build' if len(set(labels)) > 2 else 'builds',
                                      grids=listed([f'({l})' for l in graded]),
                                      go='goes' if len(graded) == 1 else 'each go', its='its' if len(graded) == 1 else 'their')
    if ungraded:
        # a part the scheme marks by impression with no grid (2025 OL Q6(b), "Ex 3 marks")
        note = note.replace(', and ', ', ' + ', '.join(f'({l}) gets one mark out of {m}' for l, m in ungraded) + ', and ', 1)
    if whole:
        note = WHOLE_NOTE.format(first=labels[0], rest=listed(labels[1:]))
        if ' and ' in labels[0]:
            # two name lines named together (2022 OL Q10 "Title of novel", "Author")
            note = note.replace(f'the {labels[0]} earns its own marks', f'the {labels[0]} earn their own marks')
        if sum(len(c['rubric']['criteria']) for c in parts if c['kind'] == 'rubric') == 1:
            # one grid for the rest (2024 OL Q6 "the article"; 2022 OL Q10 "the images", marked together)
            note = note.replace(' each go in one band of their own grid', ' go together in one band of one grid'
                                if labels[-1].endswith('s') else ' goes in one band of its own grid')
    free = [l for l, c in zip(labels, parts) if c['id'] in FREE]
    if free:
        # 2017 OL Q16: (a) and (b) name the person (c) is about, and the scheme gives them no marks
        priced_labels = [l for l in dict.fromkeys(labels) if l not in free]
        note = FREE_NOTE.format(later=listed([f'({l})' for l in priced_labels]),
                                verb='ask' if len(priced_labels) > 1 else 'asks', free=listed([f'({l})' for l in free]),
                                grids=listed([f'({l})' for l in graded]),
                                go='goes' if len(graded) == 1 else 'each go', its='its' if len(graded) == 1 else 'their')
        notes = [FREE[c['id']] for c in parts if c['id'] in FREE][:1] + notes
    topics = [c['topicId'] for c in parts] + [t for c in parts for t in c.get('additionalTopicIds', [])]
    topics = list(dict.fromkeys(topics))
    first = parts[0]
    joined = {k: v for k, v in first.items() if k not in ('rows', 'tariffModel', 'questionChoices', 'additionalTopicIds')}
    joined.update({
        'id': prefix[:-1],
        'questionRef': f"{year} {tok.upper()} Q{n}" if whole else f"{year} {tok.upper()} Q{n}({labels[0]})\u2013({labels[-1]})",
        'questionText': first['questionText'] if whole else '\n'.join(
            (LEADS[c['id']][0] + '\n' if c['id'] in LEADS else '') + f"({l}) {LEADS.get(c['id'], (None, c['questionText']))[1]}"
            for k, (l, c) in enumerate(zip(labels, parts)) if l not in labels[:k]),
        'kind': 'rubric', 'totalMarks': sum(c['totalMarks'] for c in parts),
        'rubric': {'system': 'french', 'taskRequirements': [], 'criteria': criteria, 'markingGuideNote': '',
                   'practiceNotes': [note] + notes},
        'schemePages': sorted(pages), 'topicId': topics[0],
        'qa': dict(first.get('qa', {}), gates=gates + ['parts-joined']),
    })
    if topics[1:]:
        joined['additionalTopicIds'] = topics[1:]
    at = cards.index(first)
    cards[:] = [c for c in cards if c not in parts]
    cards.insert(at, joined)
    for leaf in leaves_out:
        if leaf['card'] in {c['id'] for c in parts}:
            leaf['card'] = joined['id']


def crop_box(part, q, pages):
    """The ask's own printed region: its label (or header) to its last line, options and pictures; never the
    answer area below it, never the next ask."""
    if part:
        pg = pages[part['page'] - 1]
        y0, y1 = part['y0'], part['y1']
        for f in part.get('figures') or []:
            y1 = max(y1, f[3])
    else:
        pg = pages[q['page'] - 1]
        y0, y1 = q['y'], q['y1']
        for f in q.get('figures') or []:
            y1 = max(y1, f[3])
    return {'p': pg['no'], 'box': [50, round(y0 - 6, 1), 545, round(y1 + 6, 1)], 'w': pg['w'], 'h': pg['h']}


def write_crops(year, leaves, cards, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    docs = {}
    paths = {}
    for leaf in leaves:
        level = leaf['level']
        doc = docs.setdefault(level, P.open_pdf(P.paper_path(year, level)))
        c = leaf['crop']
        pix = doc[c['p'] - 1].get_pixmap(dpi=110, clip=fitz.Rect(*c['box']))
        # a joined card keeps every part's crop: the first as the card, the rest numbered after it
        k = len(paths.get(leaf['card'], []))
        path = os.path.join(out_dir, f"{leaf['card']}{'-' + str(k + 1) if k else ''}.png")
        pix.save(path)
        paths.setdefault(leaf['card'], []).append(path)
        leaf['cropPath'] = path
    # every source and picture region, once
    done = set()
    for card in cards:
        src = card.get('sourceMaterial')
        if not src:
            continue
        key = (card['level'], src['title'])
        if key in done:
            continue
        done.add(key)
        doc = docs[card['level']]
        for r in src['regions']:
            page = doc[r['p'] - 1]
            w, h = page.rect.width, page.rect.height
            x0, y0, x1, y1 = r['r']
            pix = page.get_pixmap(dpi=80, clip=fitz.Rect(x0 * w, y0 * h, x1 * w, y1 * h))
            slug = re.sub(r'[^a-z0-9]+', '-', src['title'].lower()).strip('-')[:30]
            pix.save(os.path.join(out_dir, f"source-{year}-{P.LEVEL_TOKEN[card['level']]}-{slug}-p{r['p']}.png"))
    return paths


def seconds(filing):
    """A filing's second topics: one id, or a list where two apply (2023 HL Q7: a talk, a set form, on the
    studied play or a novel), or none."""
    return [] if not filing[1] else filing[1] if isinstance(filing[1], list) else [filing[1]]


def update_tags(year, question_tags):
    tags = json.load(open(TAGS))
    tags = [t for t in tags if t['year'] != year]
    for level in ('higher', 'ordinary'):
        qs = sorted({n for (lv, n) in question_tags if lv == level})
        entry = {'subjectId': SUBJECT, 'level': level, 'lang': 'ev', 'year': year,
                 'fileid': f'{P.fileid(year, level)}.pdf', 'paperKey': 'single', 'q': []}
        for n in qs:
            counts = {}
            for f in question_tags[(level, n)]:
                for t in [f[0]] + seconds(f):
                    counts[t] = counts.get(t, 0) + (2 if t == f[0] else 1)
            ranked = sorted(counts, key=lambda t: (-counts[t], t))
            item = {'n': str(n), 'primary': ranked[0]}
            if len(ranked) > 1:
                item['secondary'] = ranked[1]
            entry['q'].append(item)
        tags.append(entry)
    tags.sort(key=lambda t: (-t['year'], t['level']))
    return tags


def update_filings(cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        topics = []
        src = open(os.path.join(ROOT, 'curriculum.ts')).read()
        topics = sorted(set(re.findall(r'"id": "(jc-english-\d+-\d+)"', src)), key=lambda t: [int(x) for x in t.split('-')[2:]])
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-english outline (Junior Cycle English: no exam-topic headings yet)',
               'groups': [{'id': f'{SUBJECT}-{lv}', 'level': lv, 'label': f'{LEVEL_WORD[lv]} Level', 'topics': topics}
                          for lv in ('higher', 'ordinary')],
               'asks': {}}
    # File exactly the cards the deck build kept (build-deck.mjs output): a card the build dropped is not an ask
    # the Atlas can show, and filing it breaks build-ask-topics. Run this script again after build-deck.
    built = set()
    for lv in ('higher', 'ordinary'):
        path = os.path.join(ROOT, f'components/MarkBank/cards/jc-english/{lv}.ts')
        if os.path.exists(path):
            built |= set(re.findall(r'\bid: "([^"]+)"', open(path).read()))
    years = {c['year'] for c in cards}
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) not in years}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']] + c.get('additionalTopicIds', []), 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    check = '--check' in sys.argv
    crops = sys.argv[sys.argv.index('--crops') + 1] if '--crops' in sys.argv else None
    lane = sys.argv[sys.argv.index('--lane') + 1] if '--lane' in sys.argv else None
    cards, leaves, refusals, qtags = build(year)
    diffs = [(c['id'], c.pop('_echoDiff')) for c in cards if '_echoDiff' in c]
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    keep = [c for c in old if c['year'] != year]
    deck = sorted(keep + cards, key=lambda c: (-c['year'], c['level'], [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', c['id'])]))
    outputs = {DECK: dump(deck), FILINGS: dump(update_filings(cards)), TAGS: dump(update_tags(year, qtags))}
    print(f'{year}: {len(cards)} cards ({sum(c["level"] == "higher" for c in cards)} HL, '
          f'{sum(c["level"] == "ordinary" for c in cards)} OL); refusals {len(refusals)}; scheme reprint differs on {len(diffs)}')
    for r in refusals:
        print('  REFUSED', r)
    for cid, echo in diffs:
        print('  reprint differs', cid, echo[:100])
    if refusals:
        sys.exit(1)
    if check:
        stale = [p for p, text in outputs.items() if not os.path.exists(p) or open(p).read() != text]
        print('  stale:', [os.path.relpath(p, ROOT) for p in stale] or 'none')
        sys.exit(1 if stale else 0)
    for p, text in outputs.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(text)
    if crops:
        write_crops(year, leaves, cards, crops)
    if lane:
        packet = [{'card': l['card'], 'level': l['level'], 'question': l['question'], 'stem': l['stem'], 'focus': l['focus'],
                   'choices': l['choices'], 'crop': l.get('cropPath'),
                   'source': l['source'] and {'title': l['source']['title'], 'pages': l['source']['pages']}}
                  for l in leaves]
        topics = update_filings(cards)['groups'][0]['topics']
        open(os.path.join(lane, 'second-reading-input.json'), 'w').write(dump({
            'about': 'Blind packet for the second reader: each Junior Cycle English 2026 ask with its question text and '
                     'the crop of its printed page. No filing is included. File each ask under ONE topic id for what '
                     'that part asks (two only when its own answer needs both), with a reason of 12 words or fewer.',
            'topics': topics, 'asks': packet}))
        with open(os.path.join(lane, 'first-reading.tsv'), 'w') as fh:
            for l in leaves:
                f = l['filing']
                fh.write(f"{l['card']}\t{','.join([f[0]] + seconds(f))}\t{f[2]}\n")


if __name__ == '__main__':
    main()
