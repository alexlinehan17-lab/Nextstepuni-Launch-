"""Geography: each card's own cut of its attached question page.

Part One short questions are numbered at the left margin ("3.  Types of Region"); Part Two questions are headed
"Question 2" and their parts "A." (2010-2017) or "2A." (2018 on). A question's block runs from its own marker to the
next one. A card for one printed sub-part, "(iii)", shows the shared head of the block (heading, picture, lead-in)
and its own sub-part, not the sibling sub-parts, which are other cards (CARD-STANDARD sections 5 and 11).
"""
import json, os, re, sys, collections, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import page_layout, corpus_path, page_count
from blocks import markers, matches, dominant_column, band_region, pictures_in, text_in, recall, content_lines

P1 = [('q', re.compile(r'^(\d{1,2})\.(?:\s|$)'))]
P2 = [('question', re.compile(r'^Question\s+(\d{1,2})\b', re.I)), ('part', re.compile(r'^(\d{0,2}[A-D])\.(?:\s|$)'))]
SUB = [('sub', re.compile(r'^\((x{0,1}(?:ix|iv|v?i{0,3}))\)(?:\s|$)'))]
REF = re.compile(r'Q(\d+)([A-D])?((?:\([ivx]+\))?)((?:\([a-h]\))?)')


@functools.lru_cache(maxsize=256)
def columns(path):
    """Where this paper hangs its question numbers: one column per kind of marker, read from every page."""
    xs = collections.defaultdict(list)
    for p in range(1, page_count(path) + 1):
        L = page_layout(path, p)
        for k in matches(L, P1 + P2, bold=True):
            xs[k['kind']].append(k['x0'])
    return {kind: dominant_column(v) for kind, v in xs.items()}


def level_one(L, part, path):
    cols = columns(path)
    out = []
    for kind, rx in (P1 if part == 1 else P2):
        if cols.get(kind) is not None:
            # A paper now and then sets one question a little in from its column (2019 OL Q1, 18 points in).
            out += markers(L, [(kind, rx)], between=(cols[kind] - 9, cols[kind] + 22), bold=True)
    return sorted(out, key=lambda k: k['y0'])


def find_block(L, part, qn, letter, path):
    """(own marker, y of the next level-one marker or None) on this page, or (None, reason)."""
    ms = level_one(L, part, path)
    if part == 1:
        mine = [k for k in ms if k['label'] == qn]
        if not mine:
            return None, 'no marker %s. (%s)' % (qn, ','.join(k['label'] for k in ms))
        me = mine[0]
        after = [k for k in ms if k['y0'] > me['y0'] + 2]
    else:
        qs = [k for k in ms if k['kind'] == 'question' and k['label'] == qn]
        parts = [k for k in ms if k['kind'] == 'part']
        if letter:
            lo = qs[0]['y0'] if qs else -1
            mine = [k for k in parts if k['label'] in (letter, qn + letter) and k['y0'] >= lo]
            if not mine:
                return None, 'no marker %s%s (%s)' % (qn, letter, ','.join(k['kind'][0] + k['label'] for k in ms))
            me = mine[0]
        else:
            if not qs:
                return None, 'no marker Question %s' % qn
            me = qs[0]
        after = [k for k in ms if k['y0'] > me['y0'] + 2 and (k['kind'] == 'question' or letter)]
    return me, (after[0]['y0'] if after else None)


def subparts(L, y0, y1, x):
    """Sub-part markers of the block whose own marker starts at x."""
    return [k for k in markers(L, SUB, between=(x - 3, x + 85)) if y0 - 1 <= k['y0'] < y1]


def cut_for(card, source):
    """Returns (regions, info) or (None, reason). regions: [(page, [x0, y0, x1, y1])]."""
    m = re.match(r'PART (\d) · Q(\d+)([A-D])?$', source['label'])
    if not m:
        return None, 'label ' + source['label']
    part, qn, letter = int(m.group(1)), m.group(2), m.group(3)
    deferred = 'Deferred sitting' in card['questionRef']
    path = corpus_path(card['year'], source.get('sourceFileid') or card['paperFileid'], deferred=deferred)
    if not os.path.exists(path):
        return None, 'no file ' + os.path.basename(path)
    page = source['pages'][0]
    L = page_layout(path, page)
    me, nxt = find_block(L, part, qn, letter, path)
    if me is None:
        return None, nxt
    y0, y1 = me['y0'], (nxt - 1 if nxt else L['h'])
    ref = REF.search(card['questionRef'])
    roman = ref.group(3).strip('()') if ref and ref.group(3) else ''
    info = dict(path=path, mode='whole', own=me['text'][:60])
    whole = band_region(L, y0, y1)
    if not whole:
        return None, 'empty band'
    subs = subparts(L, y0, y1, me['x0'])
    # Does the block run on to the next page? Only when no level-one marker closes it on this page.
    cont = None
    if nxt is None and page < page_count(path):
        L2 = page_layout(path, page + 1)
        ms2 = level_one(L2, part, path)
        top = min((l['y0'] for l in content_lines(L2)), default=None)
        end2 = ms2[0]['y0'] - 1 if ms2 else L2['h']
        if top is not None and end2 > top + 8:
            cont = (L2, top - 2, end2)
    if not roman:
        regions = [(page, whole)]
        if cont and not subs:
            # A whole-question card whose print runs over the page: keep the run-on only if it holds the card's words.
            L2, a, b = cont
            r2 = band_region(L2, a, b)
            if r2 and recall(card['questionText'], text_in(L, whole)) < 0.85 and recall(card['questionText'], text_in(L, whole) + ' ' + text_in(L2, r2)) >= 0.85:
                regions.append((page + 1, r2)); info['mode'] = 'whole+next'
        return regions, info
    mine = [k for k in subs if k['label'] == roman]
    if mine:
        own = mine[0]
        later = [k for k in subs if k['y0'] > own['y0'] + 2]
        own_r = band_region(L, own['y0'], (later[0]['y0'] - 1) if later else y1)
        own_page, own_L = page, L
    elif cont:
        L2, a, b = cont
        subs2 = subparts(L2, a, b, me['x0'])
        mine2 = [k for k in subs2 if k['label'] == roman]
        if not mine2:
            info['mode'] = 'whole (own part not found)'
            return [(page, whole)], info
        own = mine2[0]
        later = [k for k in subs2 if k['y0'] > own['y0'] + 2]
        own_r = band_region(L2, own['y0'], (later[0]['y0'] - 1) if later else b)
        own_page, own_L = page + 1, L2
    else:
        info['mode'] = 'whole (own part not found)'
        return [(page, whole)], info
    if not subs:
        # every sub-part is over the page: this page is all shared head
        head = whole
    else:
        first = subs[0]
        head = band_region(L, y0, first['y0'] - 1) if first['y0'] > y0 + 4 else None
    regions = []
    if head:
        regions.append((page, head))
    if own_r:
        if regions and regions[-1][0] == own_page and abs(regions[-1][1][3] - own_r[1]) < 0.012:
            # the own part follows straight on from the head: one cut
            h = regions[-1][1]
            regions[-1] = (own_page, [min(h[0], own_r[0]), h[1], max(h[2], own_r[2]), own_r[3]])
        else:
            regions.append((own_page, own_r))
    info['mode'] = 'head+own' if head else 'own'
    return regions, info


def cuts_for_card(card, fault=None):
    """For build.py: [(source index, [(page, r)], info)] for this card's attached question page."""
    sm = card.get('sourceMaterial')
    if not sm or not sm['label'].startswith('PART') or len(sm['pages']) != 1 or sm.get('regions'):
        return []
    regions, info = cut_for(card, sm)
    if not regions:
        return []
    body, imgs, area = '', 0, 0
    for p, r in regions:
        Lp = page_layout(info['path'], p)
        body += ' ' + text_in(Lp, r)
        i, _, a = pictures_in(Lp, r)
        imgs += i; area += a
    info.update(ask=round(recall(card['questionText'], body), 2), stem=round(recall(card.get('stem') or '', body), 2), images=imgs, drawn_area=round(area))
    return [(0, regions, info)]


def main():
    decks = json.load(open(sys.argv[1]))
    out, why, modes = {}, collections.Counter(), collections.Counter()
    for d in decks:
        if d['subjectId'] != 'geography':
            continue
        for c in d['cards']:
            sm = c.get('sourceMaterial')
            if not sm or not sm['label'].startswith('PART'):
                continue
            regions, info = cut_for(c, sm)
            if not regions:
                why[re.sub(r'\d+', 'N', info)] += 1
                out[c['id']] = dict(fail=info)
                continue
            body, imgs, area = '', 0, 0
            for p, r in regions:
                Lp = page_layout(info['path'], p)
                body += ' ' + text_in(Lp, r)
                i, _, a = pictures_in(Lp, r)
                imgs += i; area += a
            modes[info['mode']] += 1
            out[c['id']] = dict(file=os.path.relpath(info['path']), regions=[[p] + r for p, r in regions], mode=info['mode'],
                                ask=round(recall(c['questionText'], body), 2), stem=round(recall(c.get('stem') or '', body), 2),
                                images=imgs, drawn_area=round(area), own=info['own'],
                                height=round(sum(r[3] - r[1] for _, r in regions), 3))
    json.dump(out, open(sys.argv[2], 'w'), indent=0)
    ok = [v for v in out.values() if 'regions' in v]
    print('cards', len(out), 'cut', len(ok), 'failed', len(out) - len(ok), dict(modes))
    for k, v in why.most_common(20):
        print('  ', v, k)
    print('ask recall < 0.6:', sum(1 for v in ok if v['ask'] < 0.6), '| stem recall < 0.6:', sum(1 for v in ok if v['stem'] < 0.6),
          '| no picture or drawing:', sum(1 for v in ok if not v['images'] and v['drawn_area'] < 4000),
          '| tall (> 0.9 page):', sum(1 for v in ok if v['height'] > 0.9), '| two pages:', sum(1 for v in ok if len({r[0] for r in v['regions']}) > 1))


if __name__ == '__main__':
    main()
