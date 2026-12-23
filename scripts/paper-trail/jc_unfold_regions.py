#!/usr/bin/env python3
"""Repair Junior Cycle answer maps whose crop was written as a page run that folds back on one page.

A chip stored as [p5 0.14-1.00] + [p5 0.00-0.50] shows the rest of page 5 and then page 5 again, so the
student sees the next questions' answers. The answer is the single band p5 0.14-0.50. A trailing strip that
holds no answer (the next page's running head or the next question's heading) is dropped with it.

  python3 jc_unfold_regions.py <corpus markingschemes dir> <year>/<fileid>.pdf [...]
"""
import json, os, re, sys
import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, '..', '..', 'public', 'paper-answers')
HEAD = re.compile(r'(?i)^(\d+|jc \w+ \d{4}( marking scheme)?|marking scheme|marks?|section [abc].*|(q|question )\s*\d+.*|\d+ marks)$')


def lines(page, y0, y1):
    """Text lines whose middle sits inside the band (fractions of the page height)."""
    h = page.rect.height
    out = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            mid = (line['bbox'][1] + line['bbox'][3]) / 2 / h
            text = ' '.join(''.join(s['text'] for s in line['spans']).split())
            if text and y0 <= mid < y1:
                out.append((mid, text))
    return out


def repair(doc, questions):
    changed = []
    for i, q in enumerate(questions):
        region = q['region']
        before = json.dumps(region)
        merged = []
        for r in region:
            if merged and merged[-1]['p'] == r['p']:
                merged[-1]['r'][3] = r['r'][3]
            else:
                merged.append({**r, 'r': list(r['r'])})
        nxt = questions[i + 1]['region'][0] if i + 1 < len(questions) else None
        last = merged[-1]
        # The next chip starts a hair above its own heading: stop where that heading's line begins.
        if nxt and last['p'] == nxt['p'] and last['r'][3] > nxt['r'][1]:
            heading = [m for m, t in lines(doc[last['p'] - 1], nxt['r'][1], 1) if re.match(r'(?i)^(q|question )\s*\d+', t)]
            if heading:
                last['r'][3] = round(min(last['r'][3], heading[0] - 0.012), 4)
        if len(merged) > 1 and last['r'][1] == 0 and all(HEAD.match(t) for _, t in lines(doc[last['p'] - 1], 0, last['r'][3])):
            merged.pop()
        if json.dumps(merged) != before:
            q['region'] = merged
            changed.append((q['n'], before, json.dumps(merged)))
    return changed


if __name__ == '__main__':
    corpus, *files = sys.argv[1:]
    for item in files:
        year, name = item.split('/')
        src = os.path.join(HERE, 'answers', year, name + '.json')
        raw = open(src, encoding='utf-8').read()
        data = json.loads(raw)
        doc = fitz.open(os.path.join(corpus, year, data.get('schemeFileid') or data['paperFileid']))
        changed = repair(doc, data['q'])
        compact = json.dumps(json.loads(raw), ensure_ascii=False, separators=(',', ':')) == raw.strip()
        out = json.dumps(data, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(data, ensure_ascii=False)
        out += '\n' if raw.endswith('\n') else ''
        for path in (src, os.path.join(PUBLIC, year, name + '.json')):
            open(path, 'w', encoding='utf-8').write(out)
        print(item, 'changed', len(changed), [c[0] for c in changed])
