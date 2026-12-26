"""One column of a Business scheme's ruled table, read down the page.

A slice in business-expected-slices.json with "mode": "column" names the page region its responses are printed
in: y0-y1 and x0-x1 as fractions of the page. Only words whose middle lies inside are read, so the marks column's
notes ("Explain, / Example") never land inside a sentence. A bullet, or a line that opens in bold, starts a row;
the lines under it are its detail. Nothing is typed: every word is the page's own, in the page's own order.
"""
import re

BULLET = re.compile(r'^[•●▪■➢\uf0b7\uf0a7\uf0d8\uf076o]$')
MARK_DISC = re.compile(r'^[❶-❿\uf08c-\uf095]+$')   # U+F08C on: the same discs, in 2023's symbol font
TABLE_HEAD = re.compile(r'^(?:Question\s+)?Possible\s+Responses?(?:\s+Max\.?\s+Marks?)?$', re.I)
GLUED = re.compile(r'^([\w’\')]*[-–])(\S.*)$')
QUOTE = re.compile(r'^[“"‘\'….]')
JOINER = re.compile(r'^or:?$', re.I)


class Line(list):
    """One printed line: its (word, weight) pairs, with where it sits and how tall it is as fractions of the page."""
    def __init__(self, toks, y=0.0, h=0.0):
        super().__init__(toks)
        self.y, self.h = y, h


def _bold_boxes(page):
    out = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                if span['text'].strip() and (span['flags'] & 16 or 'Bold' in span['font']):
                    italic = bool(span['flags'] & 2 or 'Italic' in span['font'])
                    out.append((span['bbox'], italic))
    return out


def _apart(words):
    """'competitors.”Confident/Self': a heading set hard against the quotation before it is a word of its own."""
    for w in words:
        if glued := re.fullmatch(r'(.*[.!?]”)([A-Z].+)', w[4]):
            at = w[0] + (w[2] - w[0]) * len(glued[1]) / len(w[4])
            yield (w[0], w[1], at, w[3], glued[1], *w[5:])
            yield (at, w[1], w[2], w[3], glued[2], *w[5:])
        else:
            yield w


def lines(page, region, page_words):
    W, H = page.rect.width, page.rect.height
    y0, y1 = region['y']
    x0, x1 = region['x']
    bold = _bold_boxes(page)
    words = []
    for w in _apart(page_words(page)):
        mx, my = (w[0] + w[2]) / 2 / W, (w[1] + w[3]) / 2 / H
        if x0 <= mx <= x1 and y0 <= my <= y1 and w[4].strip():
            cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
            weight = next((('bi' if it else 'b') for b, it in bold if b[0] - 1 <= cx <= b[2] + 1 and b[1] <= cy <= b[3]), '')
            words.append((my, w[0] / W, w[4], weight, (w[3] - w[1]) / H))
    words.sort()
    rows = []
    for w in words:
        if rows and abs(w[0] - rows[-1][0][0]) < 0.45 * w[4]:
            rows[-1].append(w)
        else:
            rows.append([w])
    return [Line(((t, k) for _, _, t, k, _ in sorted(r, key=lambda w: w[1])), r[0][0], max(w[4] for w in r)) for r in rows]


def rows_of(printed, repaired):
    items = []
    quiet = False
    steps = sorted(b.y - a.y for a, b in zip(printed, printed[1:]) if 0 < b.y - a.y < 0.04)
    step = steps[len(steps) // 3] if steps else 0
    marked = any(BULLET.match(row[0][0]) for row in printed)
    above = None
    for row in printed:
        gap = above is not None and step and row.y - above.y > 1.4 * step
        above = row
        toks = [(repaired(t), k) for t, k in row if not MARK_DISC.match(repaired(t))]
        if not toks:
            continue
        if TABLE_HEAD.match(' '.join(t for t, _ in toks)) or (row.y > 0.92 and re.fullmatch(r'\d{1,3}', ' '.join(t for t, _ in toks))):   # the table's head, the page number
            continue
        if re.match(r'^[•●▪■➢\uf0b7\uf0a7\uf0d8]\S', toks[0][0]):   # "•Each partner": the bullet set against its word
            toks = [(toks[0][0][0], ''), (toks[0][0][1:], toks[0][1])] + toks[1:]
        bullet = bool(BULLET.match(row[0][0]) or BULLET.match(toks[0][0]))
        if bullet:
            toks = toks[1:]
            if not toks:
                quiet = True
                continue
        text = ' '.join(t for t, _ in toks)
        lead = 0
        while lead < len(toks) and toks[lead][1] == 'b':
            lead += 1
        said = ' '.join(items[-1]['text'] + items[-1]['detail']) if items else ''
        quoting = said.count('“') > said.count('”') and '“' in said[-160:]   # inside a quotation the last line opened
        wraps = not gap and lead == len(toks) and items and items[-1]['kind'] == 'head' and not items[-1]['detail'] \
            and not re.search(r'[:;.]$', items[-1]['text'][-1])
        head = lead > 0 and not quoting and not QUOTE.match(text) and not JOINER.match(text) and not re.match(r'[a-z]', text)
        if bullet or quiet:
            quiet = False
            items.append({'text': [text], 'detail': [], 'kind': 'bullet'})
        elif wraps and (head or re.match(r'[a-z]', text)):
            items[-1]['text'].append(text)   # a heading the column wrapped
        elif head:
            # "Innovation-The improved communication": the dash closes the heading, the sentence starts after it
            if lead < len(toks) and (glued := GLUED.match(toks[lead][0])) and (re.match(r'[A-Z]', glued[2])):
                toks[lead:lead + 1] = [(glued[1], 'b'), (glued[2], '')]
                lead += 1
            # "Gives Direction-All staff are aware": the word after the dash was set against the heading's last
            elif 0 < lead < len(toks) and (glued := GLUED.match(toks[lead - 1][0])) and len(glued[1]) > 3 \
                    and re.match(r'[A-Z]', glued[2]) and re.match(r'[a-z]', toks[lead][0]):
                toks[lead - 1:lead] = [(glued[1], 'b'), (glued[2], '')]
            items.append({'text': [' '.join(t for t, _ in toks[:lead])], 'detail': [], 'kind': 'head'})
            if lead < len(toks):
                items[-1]['detail'].append(' '.join(t for t, _ in toks[lead:]))
        elif not items:
            items.append({'text': [text], 'detail': [], 'kind': 'text'})
        elif items[-1]['kind'] == 'head':
            items[-1]['detail'].append(text)
        elif gap and not marked and re.search(r'[.!?:;”"]$', items[-1]['text'][-1]):
            items.append({'text': [text], 'detail': [], 'kind': 'text'})   # a new paragraph
        else:
            items[-1]['text'].append(text)
    out = []
    for n, it in enumerate(items, 1):
        text, detail = ' '.join(it['text']), it['detail']
        if it['kind'] != 'head' and len(text) > 220:   # a long response: its first sentence, then the rest
            m = re.search(r'(?<=[a-z)]{2}[.:])\s(?=[A-Z“‘])', text)
            if m:
                text, detail = text[:m.start()], [text[m.end():]]
        row = {'id': f'e{n}', 'text': text}
        if detail:
            row['detail'] = detail
        out.append(row)
    return out


def chosen(doc, spec):
    """A circle-the-correct-option question: the scheme prints each statement with the right option in bold."""
    out = []
    for region in spec['regions']:
        page = doc[region['page'] - 1]
        W, H = page.rect.width, page.rect.height
        spans = sorted((round((s['bbox'][1] + s['bbox'][3]) / 2 / 6), s['bbox'][0], s['text'], bool(s['flags'] & 16 or 'Bold' in s['font']))
                       for b in page.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']
                       if region['y'][0] <= (s['bbox'][1] + s['bbox'][3]) / 2 / H <= region['y'][1]
                       and region['x'][0] <= s['bbox'][0] / W <= region['x'][1])
        for _, _, text, bold in spans:
            if m := re.match(r'^\s*\((i|ii|iii|iv|v|vi)\)', text):
                out.append([f'({m[1]})'])
            elif bold and out and text.strip(' /.'):
                out[-1].append(text.strip(' /.'))
    items = [{'id': f'e{n}', 'text': ' '.join(' '.join(row).split())} for n, row in enumerate(out, 1)]
    if not items or any(len(row) < 2 for row in out):
        return None, 'a statement with no option in bold'
    return {'page': spec['regions'][0]['page'], 'items': items, 'lifted': 'slice'}, None


def read(doc, spec, page_words):
    from bus_expected import repaired
    groups = []
    ticked = {}   # the row's group -> its other cells: the heading of the column its tick is printed in, or the cells beside it
    for region in spec['regions']:   # a region is a response of its own, or runs on from the one before (a page break)
        got = lines(doc[region['page'] - 1], region, page_words)
        if region.get('ticked'):
            ticked.setdefault(len(groups) - 1, []).append(' '.join(repaired(t) for line in got for t, _ in line))
            continue
        if region.get('head') and got:   # its first line is a heading the scheme sets in plain type
            got[0][:] = [(t, 'b') for t, _ in got[0]]
            for line in got[1:]:
                line[:] = [(t, '') for t, _ in line]
        first = next((l for l in got if not TABLE_HEAD.match(' '.join(t for t, _ in l))), None)
        runs_on = groups and groups[-1] and first and re.match(r'[a-z]', first[0][0]) and not BULLET.match(first[0][0]) \
            and not re.search(r'[.!?:]$', groups[-1][-1][-1][0])   # a page turned in the middle of a sentence
        if (region.get('continues') or runs_on) and groups:
            groups[-1] += got
        else:
            groups.append(got)
    items = []
    for n, group in enumerate(groups):
        rows = rows_of(group, repaired)
        if n in ticked:
            rows[-1]['detail'] = [*rows[-1].get('detail', []), *ticked[n]]
        items += rows
    items = [{**row, 'id': f'e{n}'} for n, row in enumerate(items, 1)]
    if not items:
        return None, 'the column holds no words'
    return {'page': spec['regions'][0]['page'], 'items': items, 'lifted': 'slice'}, None
