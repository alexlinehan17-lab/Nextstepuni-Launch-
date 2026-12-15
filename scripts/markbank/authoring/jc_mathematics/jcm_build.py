#!/usr/bin/env python3
"""Card one Junior Cycle Mathematics sitting, end to end, from the paper and its scheme.

    python3 scripts/markbank/authoring/jc_mathematics/jcm_build.py 2026 hl [--check]   (from the repository root)

Writes (all generated; never hand-edit):
  scripts/markbank/authored/jc-mathematics.json            the sitting's cards (other sittings kept)
  public/exam-figures/jc-mathematics/markbank/*.png         question crops and worked-solution crops
  components/MarkBank/figures-jc-mathematics.json          their manifest (md5, alt, attribution)
  examiner-reports/jc-mathematics/schemes/<year>-<lv>.md    the scheme's text for the provenance gate
  scripts/markbank/authoring/jc_mathematics/review/<year>-<level>.json   census, units, filings, misprints
--check rebuilds in memory and fails if any committed output differs (reproducibility).

One card per marked unit (a row of the scheme = one scale over the part(s) it names), the
way Leaving Cert Mathematics is carded (scripts/markbank/authoring/maths/solution_lib.py):
the student self-marks on the unit's scale (MathematicsScalePanel), reads the SEC's worked
solution (a crop of the scheme row) and its marking notes, and sees the question as the
paper prints it (a crop: questionFigure). Every printed part is covered by exactly one unit;
the build refuses otherwise.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fitz  # noqa: E402
from jcm_paper import Paper, LEVEL_WORD  # noqa: E402
from jcm_scheme import Scheme  # noqa: E402
from jcm_layout import Layout, render, CLIP_X  # noqa: E402
from sittings import SITTINGS  # noqa: E402

SUBJECT = 'jc-mathematics'
AUTHORED = 'scripts/markbank/authored/jc-mathematics.json'
FIG_DIR = 'public/exam-figures/jc-mathematics/markbank'
MANIFEST = 'components/MarkBank/figures-jc-mathematics.json'
SCHEME_MD = 'examiner-reports/jc-mathematics/schemes/{year}-{lv}.md'
REVIEW = 'scripts/markbank/authoring/jc_mathematics/review/{year}-{level}.json'
CTX = 'Each point is labelled with the part of the printed scheme it comes from. The worked solution and the full marking notes are in the scheme crop and the SEC scheme pages.'
LEVEL_TITLE = {'hl': 'Higher Level', 'ol': 'Ordinary Level'}


def suffix(parts, paper):
    """Card id suffix: 'q1-a', 'q1-b' (every roman of (b)), 'q2-a-i-ii', 'q11-c-d', 'q13'."""
    q = parts[0][0]
    letters = []
    for _, a, r in parts:
        if a and a not in letters:
            letters.append(a)
    if not letters:
        return f'q{q}'
    if len(letters) == 1:
        a = letters[0]
        romans = [r for _, aa, r in parts if aa == a and r]
        if romans and romans != paper.romans_of(q, a):
            return f'q{q}-{a}-' + '-'.join(romans)
        return f'q{q}-{a}'
    return f'q{q}-' + '-'.join(letters)


def printed(parts):
    return [f'Q{q}' + (f'({a})' if a else '') + (f'({r})' if r else '') for q, a, r in parts]


def norm(rect, page):
    W, H = page.rect.width, page.rect.height
    return [round(max(0, rect.x0 / W), 4), round(max(0, rect.y0 / H), 4),
            round(min(1, rect.x1 / W), 4), round(min(1, rect.y1 / H), 4)]


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def scheme_markdown(year, lv, scheme):
    """Pure extraction: page text, the block order append-scheme-blocks.py writes, then the reader's
    glyph-repaired marking-notes lines (Cambria Math read by glyph id, cambria.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('asb', 'scripts/markbank/authoring/append-scheme-blocks.py')
    asb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(asb)
    with fitz.open(scheme.path) as doc:
        pages = [f'## Page {n + 1}\n\n{doc[n].get_text()}' for n in range(doc.page_count)]
    text = asb.fold('\n'.join(pages)).rstrip('\n')
    blocks = asb.fold(asb.block_text(scheme.path))
    repaired = '\n'.join(f'{u.scale_line}\n' + '\n'.join(t for _, t, _ in u.notes) for u in scheme.units)
    return (f'{text}\n\n{asb.MARK}\n\n{blocks}\n\n<!-- glyph-repaired marking notes: appended by '
            f'jc_mathematics/jcm_build.py -->\n\n{repaired}\n')


def build(year, lv, out_dir=FIG_DIR):
    decl = SITTINGS[(year, lv)]
    level = LEVEL_WORD[lv]
    P, S = Paper(year, lv), Scheme(year, lv)
    L = Layout(P, keep_boxes=decl.get('keep_boxes', ()))
    asks = P.asks()
    problems = list(S.problems)
    covered = []
    cards, figures, units_out = [], {}, []
    scheme_doc = fitz.open(S.path)
    pfile, sfile = os.path.basename(P.path), os.path.basename(S.path)
    LV = lv.upper()
    table = S.scale_table()
    os.makedirs(out_dir, exist_ok=True)
    for u in S.units:
        parts = S.parts_of(u, P)
        covered += parts
        sfx = suffix(parts, P)
        cid = f'{SUBJECT}-{year}-{lv}-{sfx}'
        topic = decl['topics'].get(sfx)
        if topic is None:
            problems.append(f'{cid}: no topic declared')
            continue
        pieces = L.pieces(parts)
        bands = L.unit_bands(parts)
        stem = ' '.join(x for x in (L.prose(segs) for role, _, segs in pieces if role != 'part') if x)
        bodies = [(lab, L.prose(segs)) for role, lab, segs in pieces if role == 'part']
        if len(bodies) == 1:
            qtext = bodies[0][1]
        else:
            qtext = ' '.join(f'{lab[lab.rfind("("):] if len({p[1] for p in parts}) == 1 else lab} {t}' for lab, t in bodies)
        if not qtext:
            qtext, stem = stem, ''
        # pages the question occupies; each must hold this question only
        pages = sorted({bd[0] for bd in bands})
        for p in pages:
            other = [mk for mk in P.markers if mk.page == p and mk.kind == 'Q' and mk.q != u.q]
            if other:
                problems.append(f'{cid}: page {p} also prints Question {other[0].q}')
        # crops
        qkey = f'{SUBJECT}-{year}-{LV}-ask-{sfx}'
        skey = f'{SUBJECT}-{year}-{LV}-scheme-{sfx}'
        qpng, spng = f'{out_dir}/{qkey}.png', f'{out_dir}/{skey}.png'
        render(P.doc, bands, qpng)
        _render_rows(scheme_doc, u.regions, spng)
        ref = f'{year} {LV} ' + ', '.join(printed(parts))
        attribution = f'SEC Junior Cycle Mathematics {year} {LEVEL_TITLE[lv]} — © State Examinations Commission'
        clean = [(b, t) for b, t, ok in u.notes if ok]
        notes_text = ' '.join(f'{b}: {t}' if b not in ('Note', 'Step') else t for b, t in clean)
        figures[qkey] = dict(src=f'/{FIG_DIR[len("public/"):]}/{qkey}.png', md5=md5(qpng),
                             alt=('The question as printed on the paper — ' + (stem + ' ' if stem else '') + qtext)[:600],
                             lettersVisible=[], labelMeanings=[], questionRef=ref, year=year, level=level,
                             attribution=attribution)
        figures[skey] = dict(src=f'/{FIG_DIR[len("public/"):]}/{skey}.png', md5=md5(spng),
                             alt=(f"The marking scheme's printed worked solution and marking notes for {ref}, typeset as the "
                                  f'State Examinations Commission set it. {u.scale_line}. ' + notes_text)[:600],
                             solution=True, lettersVisible=[], labelMeanings=[], questionRef=ref, year=year, level=level,
                             attribution=attribution)
        rows = []
        for i, (b, t) in enumerate(clean):
            verbatim = t if b in ('Note', 'Step') else f'{b} — {t}'
            rows.append(dict(id=f'{cid}-scheme-{i + 1}', kind='point', verbatim=verbatim, marks=None, contextNote=CTX))
        primary, extra, reason = topic
        ladder = u.ladder
        card = dict(
            id=cid, topicId=f'{SUBJECT}-{primary}', conceptId=sfx, level=level, year=year, subjectId=SUBJECT,
            section='A', questionRef=ref,
        )
        if extra:
            card['additionalTopicIds'] = [f'{SUBJECT}-{t}' for t in extra]
        if stem:
            card['stem'] = stem
        card.update(
            questionText=qtext, tariffModel={'kind': 'questionTotal'}, totalMarks=u.marks, rows=rows,
            notes=f'Read from the {year} {LEVEL_TITLE[lv]} paper and scheme by jc_mathematics/jcm_build.py; '
                  f'every crop opened and checked before release.',
            questionFigureKey=qkey, figureKey=skey,
            mathematicsScale=dict(
                code=u.code, marks=ladder, fullCreditMinusOne=True, schemeFileid=sfile, schemePages=u.pages,
                schemeRegions=[dict(p=p, r=norm(r, scheme_doc[p - 1])) for p, r in u.regions],
                generalNotesPages=decl['general_notes']),
            sourceMaterial=dict(
                kind='source-question', label='OFFICIAL QUESTION PAGES', title='Question, diagrams and working space',
                pages=pages, sourceFileid=pfile,
                attribution=f'SEC Junior Cycle Mathematics {year} {LEVEL_TITLE[lv]} examination paper — © State Examinations Commission.',
                presentationNote='Open the original question pages to inspect the notation, graphs, diagrams and any earlier parts '
                                 'needed for this task. Zoom in, then close the pages to return to your answer.'),
        )
        cards.append(card)
        units_out.append(dict(id=cid, printedParts=printed(parts), schemeLabel=u.label, scale=u.code, ladder=ladder,
                              tableLadder=table.get(u.code), schemePages=u.pages, sourcePages=pages,
                              bands=[[p, round(a, 1), round(b, 1)] + ([[round(x, 1) for x in xr]] if xr else []) for p, a, b, xr in bands],
                              topicId=card['topicId'], additionalTopicIds=card.get('additionalTopicIds', []),
                              reason=reason, notesQuoted=len(clean), notesInCropOnly=len(u.notes) - len(clean)))
    missing = [a for a in asks if a not in covered]
    twice = sorted({c for c in covered if covered.count(c) > 1})
    if missing or twice:
        problems.append(f'parts not covered exactly once: missing {missing}, twice {twice}')
    unused = set(decl['topics']) - {c['conceptId'] for c in cards}
    if unused:
        problems.append(f'topics declared for units the scheme does not print: {sorted(unused)}')
    if problems:
        raise SystemExit('REFUSED\n' + '\n'.join(problems))
    per_q = {}
    for q, a, r in asks:
        per_q[str(q)] = per_q.get(str(q), 0) + 1
    review = dict(
        schemaVersion=1, subjectId=SUBJECT, year=year, level=level, lang='ev', paperFileid=pfile, schemeFileid=sfile,
        paperSha256=hashlib.sha256(open(P.path, 'rb').read()).hexdigest(),
        schemeSha256=hashlib.sha256(open(S.path, 'rb').read()).hexdigest(),
        census=dict(asks=len(asks), perQuestion=per_q, method='Markers read from the text layer (jcm_paper.py) and '
                    'checked by eye against every printed page.'),
        scaleTable=table, units=units_out, misprints=decl.get('misprints', []),
        totals=dict(cards=len(cards), marks=sum(c['totalMarks'] for c in cards)),
    )
    return cards, figures, review, scheme_markdown(year, lv, S)


def _render_rows(doc, regions, out_png, zoom=2.0):
    pix = []
    for p, r in regions:
        clip = fitz.Rect(r.x0 - 1, r.y0 - 1, r.x1 + 1, r.y1 + 1)
        pix.append(doc[p - 1].get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False))
    width = max(px.width for px in pix)
    height = sum(px.height for px in pix)
    canvas = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, width, height), False)
    canvas.set_rect(canvas.irect, (255, 255, 255))
    y = 0
    for px in pix:
        px.set_origin(0, y)
        canvas.copy(px, px.irect)
        y += px.height
    canvas.save(out_png)


def main():
    year, lv = int(sys.argv[1]), sys.argv[2]
    check = '--check' in sys.argv
    import tempfile
    cards, figures, review, md = build(year, lv, out_dir=tempfile.mkdtemp() if check else FIG_DIR)
    level = LEVEL_WORD[lv]
    authored = json.load(open(AUTHORED)) if os.path.exists(AUTHORED) else []
    prefix = f'{SUBJECT}-{year}-{lv}-'
    kept = [c for c in authored if not c['id'].startswith(prefix)]
    new_authored = kept + cards
    order = {'higher': 0, 'ordinary': 1}
    new_authored.sort(key=lambda c: (-c['year'], order[c['level']]))
    manifest = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    manifest = {k: v for k, v in manifest.items() if not k.startswith(f'{SUBJECT}-{year}-{lv.upper()}-')}
    manifest.update(figures)
    manifest = dict(sorted(manifest.items()))
    outputs = {
        AUTHORED: json.dumps(new_authored, ensure_ascii=False, indent=1) + '\n',
        MANIFEST: json.dumps(manifest, ensure_ascii=False, indent=1) + '\n',
        SCHEME_MD.format(year=year, lv=lv): md,
        REVIEW.format(year=year, level=level): json.dumps(review, ensure_ascii=False, indent=1) + '\n',
    }
    if check:
        bad = [p for p, text in outputs.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != text]
        if bad:
            raise SystemExit(f'differs from the committed output: {bad}')
        print('reproduced', len(cards), 'cards byte for byte')
        return
    for p, text in outputs.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(text)
    print(f'{year} {lv.upper()}: {review["census"]["asks"]} printed parts, {len(cards)} cards, '
          f'{review["totals"]["marks"]} marks, {len(figures)} pictures')


if __name__ == '__main__':
    main()
