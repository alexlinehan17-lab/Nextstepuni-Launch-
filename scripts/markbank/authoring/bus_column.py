"""One column of a Business scheme's ruled table, read down the page.

A slice in business-expected-slices.json with "mode": "column" names the page region its responses are printed
in: y0-y1 and x0-x1 as fractions of the page. Only words whose middle lies inside are read, so the marks column's
notes ("Explain, / Example") never land inside a sentence. A bullet, or a line that opens in bold, starts a row;
the lines under it are its detail. Nothing is typed: every word is the page's own, in the page's own order.
"""
import re

BULLET = re.compile(r'^[•●▪■➢\uf0b7\uf0a7\uf0d8\uf076o]$')
MARK_DISC = re.compile(r'^[❶-❿]+$')
QUOTE = re.compile(r'^[“"‘\'….]')
JOINER = re.compile(r'^or:?$', re.I)


def _bold_boxes(page):
    out = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                if span['text'].strip() and (span['flags'] & 16 or 'Bold' in span['font']):
                    italic = bool(span['flags'] & 2 or 'Italic' in span['font'])
                    out.append((span['bbox'], italic))
    return out


def lines(page, region, page_words):
    W, H = page.rect.width, page.rect.height
    y0, y1 = region['y']
    x0, x1 = region['x']
    bold = _bold_boxes(page)
    words = []
    for w in page_words(page):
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
    return [[(t, k) for _, _, t, k, _ in sorted(r, key=lambda w: w[1])] for r in rows]


def rows_of(printed, repaired):
    items = []
    quiet = False
    for row in printed:
        toks = [(repaired(t), k) for t, k in row if not MARK_DISC.match(repaired(t))]
        if not toks:
            continue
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
        head = lead > 0 and not QUOTE.match(text) and not JOINER.match(text)
        if bullet or quiet:
            quiet = False
            items.append({'text': [text], 'detail': [], 'kind': 'bullet'})
        elif head and items and items[-1]['kind'] == 'head' and not items[-1]['detail'] and lead == len(toks) \
                and not re.search(r'[:;.]$', items[-1]['text'][-1]):
            items[-1]['text'].append(text)   # a heading the column wrapped
        elif head:
            items.append({'text': [' '.join(t for t, _ in toks[:lead])], 'detail': [], 'kind': 'head'})
            if lead < len(toks):
                items[-1]['detail'].append(' '.join(t for t, _ in toks[lead:]))
        elif not items:
            items.append({'text': [text], 'detail': [], 'kind': 'text'})
        elif items[-1]['kind'] == 'head':
            items[-1]['detail'].append(text)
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


def read(doc, spec, page_words):
    from bus_expected import repaired
    groups = []
    for region in spec['regions']:   # a region is a response of its own, or runs on from the one before (a page break)
        got = lines(doc[region['page'] - 1], region, page_words)
        if region.get('continues') and groups:
            groups[-1] += got
        else:
            groups.append(got)
    items = [row for group in groups for row in rows_of(group, repaired)]
    items = [{**row, 'id': f'e{n}'} for n, row in enumerate(items, 1)]
    if not items:
        return None, 'the column holds no words'
    return {'page': spec['regions'][0]['page'], 'items': items, 'lifted': 'slice'}, None
