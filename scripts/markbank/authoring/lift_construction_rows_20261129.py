"""Construction Studies: the scheme's own words for every answer row that summarised them ("Such as: ..."), 29 Nov 2026.

    python3 scripts/markbank/authoring/lift_construction_rows_20261129.py            # lift and check, print counts
    python3 scripts/markbank/authoring/lift_construction_rows_20261129.py --write    # and apply it, and write the review file
    python3 scripts/markbank/authoring/lift_construction_rows_20261129.py --check    # after --write: the cards hold the lift

Alex approved this fix on 29 November 2026 (it was listed in #435, section 3, "Wider"). Card standard 10a: an answer row is
the scheme's words. 754 Construction Studies answer rows (370 on part cards, mirrored on 384 rows of the complete-question
cards built from them) began "Such as" and were the app's summary of what the marking scheme prints for that part.

Which printed lines replace each summary was decided row by row, against the scheme page, and is recorded in
reviews/construction-rows-20261129-spec.json (one entry per part-card row: the scheme file, and each printed line by page,
height and the first words it prints). This script only cuts those lines out of the PDF in paper-trail-corpus/ and
asserts each is found exactly once; it types nothing. The selection rule, in the order it was applied:
  1. The scheme prints a heading that is the row's own subject ("House position" for the row "House position"; "Advantages"
     for "Advantage"): everything printed under it, up to the next heading or the list's closing direction.
  2. The summary names a heading ("Such as, the slump test: ..."), or the row is the part's single answer row (a "Notes"
     row): the heading(s) and everything printed under them.
  3. Otherwise (one of several numbered answers, "Advantage 1"): the printed points the summary was drawn from, in the
     scheme's order, and the list's closing direction ("Any other valid reason will be accepted.") where it prints one.
A row whose words after "Such as" are already the scheme's, point for point, is left as it is. A row whose answer the
scheme prints only in a drawing is left as it is and listed for a decision (nothing is typed in its place).

Format: one printed point a line. A bullet is "• " (a hollow sub-bullet "◦ ", a printed dash its own dash); a heading or
plain line is its own line; one row of a printed two-column table is set on one line with " — " between its cells. Glyph
repair, recorded per row: a digit set smaller than the line and raised or lowered from its baseline becomes a superscript
or subscript as printed (CO₂, m², and CO² where the scheme prints the 2 raised), and a ligature glyph a broken font map
reports becomes its letters. Nothing else in any card changes: ids, conceptIds, topicIds, marks, steps, parts, row ids
and row order, question text.

Construction Studies sittings are source-reviewed: their engine (construction_paper.py) refuses a card-corrections.json
entry, so each reviewed record and authored/construction-studies.json are corrected together, and every changed card is
hash-linked in its review ledger the way construction_rows.py does it (a card with a correction or revision record gains
its current hash under supersededSha256 and its correctedSha256 moves; a card without one gains a revisions entry).
"""
import hashlib
import json
import os
import re
import sys


# ------------------------------------------------------------------ reading the scheme page
import fitz  # noqa: E402


BULLETS = {'', '•', '', '', '', '', '▪', '◦', '', '', '', '➢', ''}
LIGATURES = {'Ɵ': 'ti', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl', 'Ʃ': 'tt', 'ƫ': 'tt', 'ƞ': 'tf', 'ơ': 'tí'}
SUB = {d: chr(0x2080 + i) for i, d in enumerate('0123456789')}
SUP = dict(zip('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))


def ws(s):
    return re.sub(r'\s+', ' ', s.replace('\xa0', ' ').replace('\uf020', ' ')).strip()


def line_record(line):
    """(text, repairs, bullet, x_text, bold, italic, size) for one text-layer line."""
    spans = [s for s in line['spans'] if s['text'] != '']
    body = max((s['size'] for s in spans if s['text'].strip()), default=0)
    # The body text's baseline: a smaller digit drawn below it is a subscript, above it a superscript.
    base = max((s['origin'][1] for s in spans if s['text'].strip() and s['size'] >= body - 0.1), default=0)
    out, repairs, bullet, x_text = '', [], None, None
    bold = italic = None
    for s in spans:
        t = s['text']
        if not t.strip():
            out += t
            continue
        lead = t.lstrip()
        lone = len(lead) == 1 or lead[1:2].isspace()  # "o", "-" and dashes are markers only when set apart
        if out.strip() == '' and bullet is None and (lead[:1] in BULLETS or (lead[:1] in MARKERS and lone)):
            bullet = lead[0]
            t = lead[1:]
            if not t.strip():
                out += ' '
                continue
        if s['size'] < body * 0.8 and re.fullmatch(r'\s*\d+\s*', t) and abs(s['origin'][1] - base) > 0.3:
            digits = t.strip()
            sub = s['origin'][1] > base
            t2 = ''.join((SUB if sub else SUP)[c] for c in digits)
            repairs.append(f'{digits}->{t2}')
            out = out.rstrip() + t2 + (' ' if t.endswith(' ') else '')
            continue
        if x_text is None:
            x_text = s['bbox'][0] + (len(t) - len(t.lstrip())) * 0  # first visible span's x
        if bold is None:
            bold, italic = 'Bold' in s['font'] or (s['flags'] & 16) != 0, 'Italic' in s['font'] or (s['flags'] & 2) != 0
        out += t
    for g, letters in LIGATURES.items():
        if g in out:
            repairs.append(f'{g}->{letters}')
            out = out.replace(g, letters)
    return ws(out), repairs, bullet, x_text, bool(bold), bool(italic), body


MARKERS = BULLETS | {'‐', '-', '–', 'o', '§'}


def page_lines(pdf, page):
    """The page's text lines in the text layer's own order: (page, y0, x0, text, repairs, bullet, bold, italic, size).

    A list marker the text layer files at the END of the line above (2010 HL: "Fire Resistance ‐" where the page
    prints "‐" in front of the next line) is moved to the line it sits on: a marker glyph whose middle lies below
    its own line's text by more than half a body height starts the line printed at its height."""
    pg = pdf[page - 1]
    raw = []
    for b in pg.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for line in b['lines']:
            spans = []
            for s in line['spans']:
                spans.append(dict(s, text=''.join(ch['c'] for ch in s['chars'])))
            raw.append(dict(line, spans=spans))
    strays = []
    for line in raw:
        sp = [s for s in line['spans'] if s['text'].strip()]
        if not sp:
            continue
        body = max(s['size'] for s in sp)
        mids = [(ch['bbox'][1] + ch['bbox'][3]) / 2 for s in sp for ch in s['chars'] if ch['c'].isalnum() and s['size'] >= body - 0.5]
        if not mids:
            continue
        mid = sorted(mids)[len(mids) // 2]
        last = sp[-1]
        tail = last['text'].rstrip()
        if tail and tail[-1] in MARKERS and len(tail) >= 1:
            ch = [c for c in last['chars'] if c['c'].strip()][-1]
            cm = (ch['bbox'][1] + ch['bbox'][3]) / 2
            if cm - mid > body * 0.5:
                last['text'] = tail[:-1]
                last['chars'] = [c for c in last['chars'] if c is not ch]
                strays.append((cm, ch['bbox'][0], ch['c']))
    out = []
    for line in raw:
        text, repairs, bullet, x_text, bold, italic, size = line_record(line)
        if not text and not bullet:
            continue
        rec = dict(page=page, y0=line['bbox'][1], y1=line['bbox'][3], x0=line['bbox'][0], x_text=x_text,
                   x1=line['bbox'][2], text=text, repairs=repairs, bullet=bullet, bold=bold, italic=italic, size=size)
        for st in list(strays):
            cm, sx, c = st
            if rec['y0'] <= cm <= rec['y1'] and sx < rec['x0'] and not rec['bullet']:
                rec['bullet'], rec['x0'] = c, sx
                strays.remove(st)
        out.append(rec)
    return out


def merge_bullet_lines(lines):
    """A bullet glyph printed as its own line (2026 OL: the glyph at x 99, its words at x 117 on the same baseline) joins
    the words beside it."""
    out = []
    for ln in lines:
        if out and out[-1]['bullet'] and not out[-1]['text'] and not ln['bullet'] and abs(ln['y0'] - out[-1]['y0']) < 6 \
                and ln['x0'] > out[-1]['x0']:
            out[-1] = dict(ln, bullet=out[-1]['bullet'], x0=out[-1]['x0'])
            continue
        out.append(ln)
    return out


FURNITURE = re.compile(r'^(?:Leaving Certificate.*|Scrúdú .*|Staidéar Foirgníochta.*|Construction Studies,? (?:Higher|Ordinary) Level.*|-? ?\d+ ?-?|\[?\d+\]?|_+|Page \d+.*)$')


def near(prev, ln):
    """The next printed line under prev: its top within a line or so of prev's bottom, or one line step below prev's last line
    (some text layers give each line a box taller than its step, so the boxes overlap)."""
    return -3 <= ln['y0'] - prev['y1'] < 9 or 0 < ln['y0'] - prev.get('ylast', prev['y0']) <= max(18, 1.6 * ln['size'])


def same_baseline(lines):
    """A line the text layer splits in two at a subscript ("Reduced CO2" ... " emissions", filed lines apart) is one line:
    a later line on the same baseline that starts where this one ends joins it."""
    out = []
    for ln in lines:
        host = [o for o in out if o['page'] == ln['page'] and abs(o['y0'] - ln['y0']) < 1.5 and 0 <= ln['x0'] - o['x1'] < 15
                and not ln['bullet'] and re.match(r'[a-z]', ln['text'])]
        if host:
            h = host[-1]
            h['text'] = ws(h['text'] + ' ' + ln['text'])
            h['repairs'] += ln['repairs']
            h['x1'] = ln['x1']
            continue
        out.append(ln)
    return out


def items(pdf, pages):
    """Printed items over pages: a bullet with the lines that continue it, or a single heading/text line."""
    lines = []
    for p in pages:
        lines += [ln for ln in same_baseline(merge_bullet_lines(page_lines(pdf, p))) if not FURNITURE.match(ln['text'])]
    out = []
    for ln in lines:
        prev = out[-1] if out else None
        cont = (prev is not None and prev['kind'] in ('bullet', 'numbered') and not ln['bullet'] and ln['page'] == prev['page']
                and ln['x0'] > prev['x0'] + 4 and near(prev, ln) and (ln['bold'] == prev['bold'] or not ln['bold'])
                and not ln['italic'])
        # A wrapped line of a heading or a plain line: same indent, the next baseline, and it carries on in lower case.
        wrap = (prev is not None and prev['kind'] in ('heading', 'text', 'direction') and not ln['bullet'] and ln['page'] == prev['page']
                and abs(ln['x0'] - prev['x0']) < 4 and near(prev, ln) and ln['bold'] == prev['bold']
                and ln['italic'] == prev['italic'] and re.match(r'[a-z(]', ln['text']))
        # A bullet whose wrapped line is printed flush with the bullet itself (2017 HL p19: "... below frost line," /
        # "so there is no movement ..."): it carries on in lower case after a line that did not end a sentence.
        flush = (prev is not None and prev['kind'] in ('bullet', 'numbered') and not ln['bullet'] and ln['page'] == prev['page']
                 and near(prev, ln) and ln['bold'] == prev['bold'] and not ln['italic']
                 and re.match(r'[a-z]', ln['text']) and not prev['text'].rstrip().endswith('.'))
        if cont or wrap or flush:
            # A word broken at a hyphen at the end of the line ("multi-" / "apartment") is printed whole, and a full stop
            # that wrapped onto a line of its own (2012 HL Q3(b) "Reduction of CO₂ emissions" / ".") closes its line.
            glue = '' if re.search(r'[A-Za-z]-$', prev['text']) or re.match(r'[.,;:]', ln['text']) else ' '
            prev['text'] = ws(prev['text'] + glue + ln['text'])
            prev['repairs'] += ln['repairs']
            prev['y1'] = max(prev['y1'], ln['y1'])
            prev['ylast'] = ln['y0']
            continue
        kind = 'bullet' if ln['bullet'] else ('heading' if ln['bold'] else ('direction' if ln['italic'] else 'text'))
        if kind == 'text' and re.match(r'\d{1,2}\.\s+\S', ln['text']):  # a numbered point, "1. A breather membrane ..."
            kind = 'numbered'
        out.append(dict(ln, kind=kind))
    return out


# ------------------------------------------------------------------ the lift
AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
AUTHORED = os.path.join(ROOT, 'scripts/markbank/authored')
SPEC = os.path.join(AUTH, 'reviews/construction-rows-20261129-spec.json')
REVIEW = os.path.join(AUTH, 'reviews/construction-rows-20261129.json')
CORPUS = os.path.join(ROOT, 'paper-trail-corpus')
REASON = ('29 Nov 2026: answer rows that began "Such as" carried the app\'s summary of the scheme; each now carries the '
          'scheme\'s own printed lines for that part, one point a line (lift_construction_rows_20261129.py; '
          'reviews/construction-rows-20261129.json). Ids, marks, steps and parts unchanged.')
# Characters the build refuses (build-deck.mjs LIGATURE_CODEPOINTS) and the Symbol font's private use area.
REFUSED = re.compile(r'[ƞƟơƩƫﬀ-ﬆ-]')
_PDF, _ITEMS = {}, {}


def card_hash(card):
    return hashlib.sha256(json.dumps(card, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def scheme_pages(task):
    """The scheme pages the reviewed task checks for its question (after the scheme's two cover pages)."""
    return [x['page'] for x in task['sourceChecks'] if '/markingschemes/' in x['file'] or '/deferredmarkingschemes/' in x['file']][2:]


def sitting_items(rel, pages):
    """Every printed item on the question's scheme pages, in the text layer's order. The mark table is the scheme's second
    half: a page where it begins ("PERFORMANCE CRITERIA", upper case, part way down) keeps what is printed above that
    heading, and a page of the table itself ("Sub-total") is left out."""
    key = (rel, tuple(pages))
    if key not in _ITEMS:
        if rel not in _PDF:
            _PDF[rel] = fitz.open(os.path.join(CORPUS, rel))
        doc = _PDF[rel]
        content, cut = [], {}
        for p in pages:
            head = [b[1] for b in doc[p - 1].get_text('blocks') if 'PERFORMANCE CRITERIA' in b[4]]
            if head:
                content.append(p)
                cut[p] = min(head)
            elif not re.search(r'Sub[\s-]?total', doc[p - 1].get_text(), re.I):
                content.append(p)
        _ITEMS[key] = [it for it in items(doc, content) if it['y0'] < cut.get(it['page'], 1e9)]
    return _ITEMS[key]


def render(it):
    if it['kind'] == 'bullet':
        return f"{({'‐': '‐', '-': '-', '–': '–', 'o': '◦'}).get(it['bullet'], '•')} {it['text']}"
    return it['text']


def resolve(entry, task):
    """The printed lines an entry names, each found exactly once: [(text, page, repairs)]."""
    its = sitting_items(entry['scheme'], scheme_pages(task))
    out = []
    for take in entry['take']:
        cells = []
        for page, y, prefix in zip(take[0::3], take[1::3], take[2::3]):
            hits = [it for it in its if it['page'] == page and abs(it['y0'] - y) < 2 and it['text'].startswith(prefix)]
            assert len(hits) == 1, (entry['card'], entry['row'], page, y, prefix, len(hits))
            cells.append(hits[0])
        # One row of a printed two-column table: its cells on one line, " — " between them.
        text = ' — '.join(c['text'] for c in cells) if len(cells) > 1 else render(cells[0])
        out.append((text, cells[0]['page'], [r for c in cells for r in c['repairs']]))
    return out


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def reviewed_paths():
    return sorted(os.path.join(AUTHORED, n) for n in os.listdir(AUTHORED) if re.fullmatch(r'construction-studies-\d{4}-[a-z-]+-reviewed\.json', n))


def mirrors(cards, cid, rid):
    """[(card, row)] of every complete-question card that carries row rid of cid, through any depth of task groups."""
    out, todo = [], [(cid, rid)]
    while todo:
        src, srow = todo.pop()
        for card in cards.values():
            for g in card.get('taskGroups', []):
                if g['sourceCardId'] != src:
                    continue
                kid = cards[src]
                at = [r['id'] for r in kid['rows']].index(srow)
                mirror = [r for r in card['rows'] if r['id'] == g['rowIds'][at]]
                assert len(mirror) == 1, (card['id'], g['rowIds'][at])
                out.append((card, mirror[0]))
                todo.append((card['id'], mirror[0]['id']))
    return out


def record(review, cid, before, after):
    """The ledger entry that links the card's hashes, extended when one exists (construction_rows.record)."""
    for fix in review.get('corrections', []) + review.get('revisions', []):
        if fix['cardId'] == cid:
            assert fix['correctedSha256'] == before, (cid, 'ledger does not hold the current hash')
            fix.setdefault('supersededSha256', []).append(before)
            fix['correctedSha256'] = after
            fix['reason'] = fix['reason'].rstrip() + ' ' + REASON
            return
    review.setdefault('revisions', []).append({'cardId': cid, 'priorSha256': before, 'correctedSha256': after, 'reason': REASON})


def main():
    write, check = '--write' in sys.argv, '--check' in sys.argv
    spec = load(SPEC)
    entries = {(e['card'], e['row']): e for e in spec['rows']}
    assert len(entries) == len(spec['rows'])
    authored = load(os.path.join(AUTHORED, 'construction-studies.json'))
    by_id = {c['id']: c for c in authored}
    found, changed_cards, report, left = set(), [], [], []
    for path in reviewed_paths():
        review = load(path)
        tasks = {t['card']['id']: t for t in review['tasks']}
        cards = {cid: t['card'] for cid, t in tasks.items()}
        before = {cid: card_hash(c) for cid, c in cards.items()}
        for cid, card in cards.items():
            assert by_id[cid] == card, (cid, 'authored and reviewed cards differ')
        for (cid, rid), e in entries.items():
            if cid not in cards:
                continue
            found.add((cid, rid))
            card, task = cards[cid], tasks[cid]
            assert 'taskGroups' not in card, cid
            row = [r for r in card['rows'] if r['id'] == rid]
            assert len(row) == 1, (cid, rid)
            row = row[0]
            twins = mirrors(cards, cid, rid)
            if e['action'] != 'lift':
                assert row['contextNote'] == e['before'], (cid, rid, 'not the row reviewed')
                left.append(dict(cardId=cid, rowId=rid, year=card['year'], level=card['level'], questionRef=card['questionRef'],
                                 decision=e['action'], why=e['why'], words=row['contextNote'], scheme=e['scheme'],
                                 alsoOn=[[c['id'], r['id']] for c, r in twins]))
                continue
            lines = resolve(e, task)
            after = '\n'.join(text for text, _, _ in lines)
            assert after.strip() and not REFUSED.search(after) and 'Such as' not in after[:8], (cid, rid, after)
            repairs = sorted({r for _, _, rs in lines for r in rs})
            if check:
                assert row['contextNote'] == after, (cid, rid, 'card does not hold the lift')
                assert all(r['contextNote'] == after for _, r in twins), (cid, rid, 'a complete-question card differs')
                continue
            assert row['contextNote'] == e['before'] and e['before'].startswith('Such as'), (cid, rid, 'not the row reviewed')
            assert all(r['contextNote'] == e['before'] for _, r in twins), (cid, rid, 'a complete-question row differs')
            for target in [row] + [r for _, r in twins]:
                target['contextNote'] = after
            report.append(dict(cardId=cid, rowId=rid, year=card['year'], level=card['level'],
                               sitting='deferred' if '-deferred-' in cid else 'june', questionRef=card['questionRef'],
                               rowLabel=row['verbatim'], marks=row['marks'], before=e['before'], after=after,
                               schemeFile=e['scheme'], schemePages=sorted({p for _, p, _ in lines}),
                               glyphRepaired=bool(repairs), repairs=repairs, alsoOn=[[c['id'], r['id']] for c, r in twins]))
        if check:
            continue
        for cid, card in cards.items():
            now = card_hash(card)
            if now != before[cid]:
                record(review, cid, before[cid], now)
                by_id[cid] = card
                changed_cards.append(cid)
        if write:
            save(path, review)
    assert found == set(entries), sorted(set(entries) - found)
    if check:
        print(f'checked: {sum(1 for e in entries.values() if e["action"] == "lift")} rows hold the lift')
        return
    if write:
        save(os.path.join(AUTHORED, 'construction-studies.json'), [by_id[c['id']] for c in authored])
        mirrored = sum(len(r['alsoOn']) for r in report)
        save(REVIEW, dict(
            date='2026-11-29',
            approval='Alex approved this fix on 29 November 2026 (it was listed in #435, section 3, "Wider").',
            rule=spec['rule'], script='scripts/markbank/authoring/lift_construction_rows_20261129.py',
            spec='scripts/markbank/authoring/reviews/construction-rows-20261129-spec.json',
            readings='scripts/markbank/authoring/reviews/construction-rows-20261129-readings.json',
            counts=dict(rowsChanged=len(report), rowsChangedWithMirrors=len(report) + mirrored, cardsChanged=len(changed_cards),
                        glyphRepaired=sum(1 for r in report if r['glyphRepaired']), leftAlone=len(left)),
            rows=report, leftAlone=left))
    print(json.dumps(dict(rows=len(report), mirrored=sum(len(r['alsoOn']) for r in report), cards=len(changed_cards),
                          glyphRepaired=sum(1 for r in report if r['glyphRepaired']), left=len(left))))


if __name__ == '__main__':
    main()
