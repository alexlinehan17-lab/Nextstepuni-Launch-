#!/usr/bin/env python3
"""Specs for the ten Lithuanian answer maps that were numbered against another run than the Topic Atlas
(languages-q3 lane, 29 Nov 2026), re-keyed to the PRINTED numbering.

    python3 scripts/paper-trail/lithuanian_answer_specs.py            # write the specs, then build each map
                                                                       # with lang_reading.py (unchanged)
    python3 scripts/paper-trail/lithuanian_answer_specs.py --check    # rebuild specs and maps in memory; fail
                                                                       # if a committed file differs

Why. The Topic Atlas lists each paper by its printed questions and takes a row's crop from the paper's answer map
by the same number. Ten Lithuanian maps (built in June from agent specs that were never committed) number
something else:
  - 2024 and 2025 Higher (EV and IV): the 21 reading sub-parts, RC1 (a)-(j) and RC2 (a)-(k), and nothing for the
    written Questions 3-5;
  - 2022 Ordinary (EV and IV) and 2024 Ordinary EV: five regions labelled Q1-Q5 inside the reading texts, with
    scheme crops from the written-production pages;
  - 2015, 2016, 2017 Higher: the three parts (1 = I DALIS, 2 = II DALIS, 3-4 = III DALIS).
On 29 Nov the lane made the Atlas prefer hosted paper anchors for exactly these papers
(components/PaperTrail/vaultResolve.ts VAULT_PREFER_ANCHOR_PAPERS). These specs re-key the maps themselves:

  Paper side: every row starts where the hosted anchors start it (scripts/paper-trail/lithuanian_anchors.py, the
  paper's own printed headings: "Pirma užduotis" ... "Penkta užduotis"; I DALIS Q1-Q6, II DALIS, III DALIS),
  with the paper's own label. So each map opens each Atlas row exactly where the Atlas opens it today.
  Scheme side, from the scheme's own printed heads, end exclusive:
    Higher 2022-2026 layout  1 "Reading Comprehension 1 /" -> RC2 head; 2 RC2 head -> "SECTION B";
                             3, 4, 5 "SECTION B" -> "Listening Comprehension Test" (the scheme marks Questions
                             3-5 together: one introduction and one grid "Q. 3 and 4 / Q. 5");
    Ordinary                 1-3 Reading Comprehension 1-3 as above, 3 ending at "SECTION B";
                             4 "SECTION B" -> "Penkta užduotis"; 5 "Penkta užduotis" -> "Listening ...";
    IV schemes               the same heads in Irish: "Léamhthuiscint N /", "Roinn B" / "ROINN B",
                             "Triail Chluastuisceana";
    old Higher (2015-2017)   I Q1-Q6 at the scheme's numbered questions after "I DALIS", read in sequence (2017's
                             Q4 answer is itself a numbered list); Q6 ends at "PASTABA" (the criteria for II and
                             III); 7 "II DALIS" -> "III DALIS"; 8 "III DALIS" -> the end of the scheme.
  A crop that would end on the running header of the next page ends at the foot of the page before.
Positions are written into each spec as explicit fractions (lang_reading.py's paperY / schemeStartY / schemeEndY),
read here from the printed heads, never typed; every crop was looked at before commit.
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CORPUS = os.path.join(ROOT, 'paper-trail-corpus')
SPECS = os.path.join(HERE, 'lithuanian_specs')
ANSWERS = os.path.join(HERE, 'answers')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'markbank', 'authoring'))
import lithuanian_anchors  # noqa: E402
import lt_glyphs  # noqa: E402

PAPERS = [
    (2015, 'LC550ALP000EV.pdf'), (2016, 'LC550ALP000EV.pdf'), (2017, 'LC550ALP000EV.pdf'),
    (2022, 'LC550GLP000EV.pdf'), (2022, 'LC550GLP000IV.pdf'),
    (2024, 'LC550ALP000EV.pdf'), (2024, 'LC550ALP000IV.pdf'), (2024, 'LC550GLP000EV.pdf'),
    (2025, 'LC550ALP000EV.pdf'), (2025, 'LC550ALP000IV.pdf'),
]
OLD = {2015, 2016, 2017}
GLYPHS = lt_glyphs.load('lithuanian')

RC = re.compile(r'^(?:Reading Comprehension|Léamhthuiscint) ([1-3]) /')
SECTION_B = re.compile(r'^(?:SECTION B|Roinn B|ROINN B)\b')
PENKTA = re.compile(r'^Penkta užduotis')
LISTENING = re.compile(r'^(?:Listening Comprehension Test|Triail Chluastuisceana)\b')
PART = re.compile(r'^(I{1,3}) DALIS\b')
NUM = re.compile(r'^([1-6])\.(?:\s|$)')
PASTABA = re.compile(r'^PASTABA\b')


def lines(doc):
    """(page 1-based, top fraction, text) for every printed line, in reading order, glyph-repaired."""
    out = []
    for i, page in enumerate(doc):
        h = page.rect.height
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                text = ''.join(span['text'] for span in line['spans'])
                text = lt_glyphs.repair(unicodedata.normalize('NFC', text.replace('\xa0', ' ')).strip(), GLYPHS)
                if text:
                    out.append((i + 1, round(line['bbox'][1] / h, 4), text))
    out.sort(key=lambda t: (t[0], t[1]))
    return out


def first(ls, pattern, after=(0, 0.0)):
    for p, y, t in ls:
        if (p, y) > after and pattern.match(t):
            return (p, y)
    return None


def scheme_heads_new(year, fileid, ordinary):
    """Start and end (page, y) per printed question, from the scheme's own heads."""
    doc = fitz.open(os.path.join(CORPUS, 'markingschemes', str(year), fileid))
    ls = lines(doc)
    rc = {}
    for p, y, t in ls:
        m = RC.match(t)
        if m:
            rc.setdefault(int(m.group(1)), (p, y))
    n_rc = 3 if ordinary else 2
    if sorted(rc) != list(range(1, n_rc + 1)):
        raise SystemExit(f'{year} {fileid}: Reading Comprehension heads read as {rc}')
    sec_b = first(ls, SECTION_B, rc[n_rc])
    listen = first(ls, LISTENING, sec_b or (0, 0))
    if not sec_b or not listen:
        raise SystemExit(f'{year} {fileid}: SECTION B {sec_b} / Listening {listen}')
    spans = {k: (rc[k], rc[k + 1] if k < n_rc else sec_b) for k in range(1, n_rc + 1)}
    if ordinary:
        penkta = first(ls, PENKTA, sec_b)
        if not penkta or not penkta < listen:
            raise SystemExit(f'{year} {fileid}: "Penkta užduotis" read as {penkta}')
        spans[4] = (sec_b, penkta)
        spans[5] = (penkta, listen)
    else:
        for k in (3, 4, 5):
            spans[k] = (sec_b, listen)
    return ls, spans


def scheme_heads_old(year, fileid):
    doc = fitz.open(os.path.join(CORPUS, 'markingschemes', str(year), fileid))
    ls = lines(doc)
    part, heads, pastaba = None, {}, None
    for p, y, t in ls:
        m = PART.match(t)
        if m:
            part = m.group(1)
            heads.setdefault(part, (p, y))
            continue
        if PASTABA.match(t) and pastaba is None:
            pastaba = (p, y)
        q = NUM.match(t)
        if part == 'I' and pastaba is None and q and int(q.group(1)) == len([k for k in heads if k.isdigit()]) + 1:
            heads[q.group(1)] = (p, y)
    want = ['I', '1', '2', '3', '4', '5', '6', 'II', 'III']
    if sorted(heads, key=want.index) != want or not pastaba:
        raise SystemExit(f'{year} {fileid}: scheme heads read as {heads}, PASTABA {pastaba}')
    q6_end = min(pastaba, heads['II'])
    last = max((p, y) for p, y, t in ls if not re.fullmatch(r'\d{1,2}', t))
    end = (last[0], 1.0)
    spans = {k: (heads[str(k)], heads[str(k + 1)] if k < 6 else q6_end) for k in range(1, 7)}
    spans[7] = (heads['II'], heads['III'])
    spans[8] = (heads['III'], end)
    return ls, spans


def end_at(ls, end):
    """Where the next head is the first printed line of its page (a page number aside), the crop ends at the foot
    of the page before rather than on that page's empty top."""
    p, y = end
    above = [t for q, z, t in ls if q == p and z < y and not re.fullmatch(r'\d{1,2}', t)]
    if not above and p > 1 and y < 1.0:
        return p - 1, 1.0
    return p, y


def spec(year, fileid):
    ordinary = 'GLP' in fileid
    paper = (lithuanian_anchors.old_anchors if year in OLD else lithuanian_anchors.anchors)(year, fileid)
    ls, spans = scheme_heads_old(year, fileid) if year in OLD else scheme_heads_new(year, fileid, ordinary)
    rows = paper['q']
    if [int(r['n']) for r in rows] != sorted(spans):
        raise SystemExit(f'{year} {fileid}: paper rows {[r["n"] for r in rows]} against scheme {sorted(spans)}')
    questions = []
    for r in rows:
        (sp, sy), end = spans[int(r['n'])]
        ep, ey = end_at(ls, end)
        if (ep, ey) <= (sp, sy):
            raise SystemExit(f'{year} {fileid} row {r["n"]}: scheme crop ends before it starts')
        questions.append({'label': r['label'], 'paperPage': r['pP'], 'paperY': r['pY'][0],
                          'schemeStartPage': sp, 'schemeStartY': sy, 'schemeEndPage': ep, 'schemeEndY': ey})
    return {'year': year, 'paperFileid': fileid, 'schemeFileid': fileid, 'questions': questions}


def spec_path(year, fileid):
    return os.path.join(SPECS, f'{year}_{fileid}.json')


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def build(spec_file, out_root, year, fileid):
    """lang_reading.py (unchanged) builds the map; the last printed question then takes the hosted anchors' crop
    end (endP / endY: its last printed line, so the paper crop stops before the lined writing pages), written back
    in lang_reading.py's own form."""
    env = dict(os.environ, PT_LANG_OUT=out_root)
    run = subprocess.run([sys.executable, os.path.join(HERE, 'lang_reading.py'), spec_file],
                         capture_output=True, text=True, env=env)
    if run.returncode or '!!' in run.stdout:
        raise SystemExit(f'{spec_file}: lang_reading.py\n{run.stdout}{run.stderr}')
    out = os.path.join(out_root, str(year), fileid + '.json')
    sidecar = json.load(open(out, encoding='utf-8'))
    paper = (lithuanian_anchors.old_anchors if year in OLD else lithuanian_anchors.anchors)(year, fileid)
    ends = {r['n']: (r['endP'], r['endY']) for r in paper['q'] if 'endP' in r}
    for q in sidecar['q']:
        if q['n'] in ends:
            q['endP'], q['endY'] = ends[q['n']]
    json.dump(sidecar, open(out, 'w'), ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return run.stdout


def main():
    check = '--check' in sys.argv
    import tempfile
    tmp = tempfile.mkdtemp(prefix='lt-answer-specs-')
    bad = []
    for year, fileid in PAPERS:
        s = spec(year, fileid)
        path = spec_path(year, fileid)
        if check:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != dump(s):
                bad.append(path)
            sf = os.path.join(tmp, os.path.basename(path))
            open(sf, 'w', encoding='utf-8').write(dump(s))
            build(sf, tmp, year, fileid)
            built = open(os.path.join(tmp, str(year), fileid + '.json'), encoding='utf-8').read()
            committed = os.path.join(ANSWERS, str(year), fileid + '.json')
            if open(committed, encoding='utf-8').read() != built:
                bad.append(committed)
        else:
            os.makedirs(SPECS, exist_ok=True)
            open(path, 'w', encoding='utf-8').write(dump(s))
            print(build(path, ANSWERS, year, fileid).rstrip())
    if check:
        if bad:
            raise SystemExit('differs from its generator: ' + ', '.join(bad))
        print(f'{len(PAPERS)} specs and maps match their generator')


if __name__ == '__main__':
    main()
