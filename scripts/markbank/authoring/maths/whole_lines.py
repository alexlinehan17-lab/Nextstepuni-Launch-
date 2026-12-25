"""A quoted credit note, carried to the end of the note the scheme prints.

A review script names a credit note by its opening words. Where the scheme prints the note over several lines
("Work of merit, for example, attempts to / find the slope") the quote used to stop with the first. whole_line() finds
the quote on its scheme page by word position and adds the note's remaining words, in the page's order: the rest of
its own line, then each line under it at the same indent, until the next bullet, credit heading, OR or gap. Every word
is the page's own. A quote that cannot be found, or is found in two places that go on differently, is left as it is.
"""
import re, unicodedata

STOP = re.compile(r'^(?:\d{1,2}\.(?:\s|$)|-\s?[A-Z\d]|reason:|justification:|step \d|(?:low|mid|middle|high|full|no|zero)\b.{0,12}(?:partial|credit)|partial credit|credit|scale\b|or$|and$|note\b|notes\b|\*|method\b|solution\b|\d{1,2}[A-D]\b|\(?[a-e]\)|\(?(?:i|ii|iii|iv|v|vi)\)|question\b|q\d)', re.I)
BULLET = re.compile(r'^[•●▪■➢◦∙·\uf0b7\uf0a7\uf0d8\uf02d]+$|^[-–—−*]$')


def norm(text):
    text = unicodedata.normalize('NFKC', text).lower()
    return re.sub(r'[^0-9a-zα-ω=+<>√π]', '', text)


def page_rows(page):
    """The page's words as printed lines: runs on one baseline with no gap wide enough to be a column."""
    words = sorted((w for w in page.get_text('words') if w[4].strip()), key=lambda w: (round((w[1] + w[3]) / 2), w[0]))
    lines = []
    for w in words:
        mid = (w[1] + w[3]) / 2
        for line in reversed(lines[-14:]):
            if abs(line['mid'] - mid) < 4.5 and 0 <= w[0] - line['x1'] + 2 < 16 and (not BULLET.match(line['words'][-1][4])):
                line['words'].append(w)
                line['x1'] = w[2]
                line['y1'] = max(line['y1'], w[3])
                break
        else:
            lines.append({'mid': mid, 'x0': w[0], 'x1': w[2], 'y0': w[1], 'y1': w[3], 'words': [w]})
    return lines


def _find(lines, quote):
    want = norm(quote)
    hits = []
    for n, line in enumerate(lines):
        texts = [norm(w[4]) for w in line['words']]
        for start in range(len(texts)):
            got = ''
            for end in range(start, len(texts)):
                got += texts[end]
                if got == want:
                    if not (end + 1 < len(texts) and texts[end + 1] == ''):
                        hits.append((n, start, end))
                    else:
                        hits.append((n, start, end + 1))
                    break
                if not want.startswith(got):
                    break
    return hits


def _rest(lines, n, end):
    line = lines[n]
    out = [w[4] for w in line['words'][end + 1:]]
    current = line
    while True:
        height = current['y1'] - current['y0']
        under = [l for l in lines if 0.5 * height < l['mid'] - current['mid'] < 1.75 * height
                 and abs(l['x0'] - line['x0']) < 5]
        if not under:
            break
        nxt = min(under, key=lambda l: l['mid'])
        text = ' '.join(w[4] for w in nxt['words'])
        beside = [l for l in lines if abs(l['mid'] - nxt['mid']) < 5 and 0 < line['x0'] - l['x0'] < 30 and BULLET.match(l['words'][0][4])]
        if beside or STOP.match(text) or BULLET.match(nxt['words'][0][4]):
            break
        out += [w[4] for w in nxt['words']]
        current = nxt
    return out


def whole_line(doc, pages, quote):
    """The quote carried to its note's end. A symbol the page sets off the baseline can be missed by word position, so
    the result must run letter for letter in the page's own text; if it does not, the quote is returned unchanged."""
    flat = lambda text: re.sub(r'\s+', '', unicodedata.normalize('NFKC', text))
    endings = {}
    for p in pages:
        lines = page_rows(doc[p - 1])
        for n, start, end in _find(lines, quote):
            rest = _rest(lines, n, end)
            endings[norm(' '.join(rest))] = rest
    if len(endings) != 1:
        return quote
    rest = next(iter(endings.values()))
    whole = ' '.join([quote, *rest]) if rest else quote
    return whole if any(flat(whole) in flat(doc[p - 1].get_text()) for p in pages) else quote
