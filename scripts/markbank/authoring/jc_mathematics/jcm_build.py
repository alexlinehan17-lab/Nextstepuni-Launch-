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
from jcm_layout import Layout, render, settle, CLIP_X  # noqa: E402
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


def joined_suffix(sfxs):
    """'q8-a' + 'q8-b' + 'q8-c' -> 'q8-a-b-c'; 'q7-a-ii' + 'q7-b-i' -> 'q7-a-ii-b-i';
    'q7-a-i' + 'q7-a-ii' -> 'q7-a-i-ii' (a letter already named is not repeated)."""
    out = sfxs[0]
    for x in sfxs[1:]:
        rest = x.split('-')[1:]
        last = next((t for t in reversed(out.split('-')[1:]) if len(t) == 1 and t not in ('i', 'v')), None)
        if rest and rest[0] == last:
            rest = rest[1:]
        out += ''.join('-' + t for t in rest)
    return out


def group_suffix(group, paper):
    """A joined card's suffix. Letters joined whole are named by their letters ('q9-a-b' for (a), (b)(i) and (b)(ii),
    where joining 'q9-a-b' and 'q9-b-ii' by name would read 'q9-a-b-ii' and hide (b)(i)); else joined_suffix."""
    names = [suffix(ps, paper) for _, ps in group]
    if len(group) == 1:
        return names[0]
    parts = [pt for _, ps in group for pt in ps]
    q, letters = parts[0][0], sorted({a for _, a, _ in parts if a})
    whole = len(letters) > 1 and all(sorted(r for _, aa, r in parts if aa == a and r) == sorted(paper.romans_of(q, a))
                                     for a in letters)
    return suffix(parts, paper) if whole else joined_suffix(names)


def unit_label(sfx):
    """'q8-b' -> 'Q8(b)', 'q7-a-ii' -> 'Q7(a)(ii)'."""
    q, *rest = sfx.split('-')
    return 'Q' + q[1:] + ''.join(f'({x})' for x in rest)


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
    L = Layout(P, keep_boxes=decl.get('keep_boxes', ()), drop_lines=decl.get('drop_lines', ()),
               contexts=decl.get('contexts', ()), carry_figures=decl.get('carry_figures', ()),
               keep_areas=decl.get('keep_areas', ()))
    asks = P.asks()
    problems = list(S.problems)
    covered = []
    cards, figures, units_out = [], {}, []
    scheme_doc = fitz.open(S.path)
    pfile, sfile = os.path.basename(P.path), os.path.basename(S.path)
    LV = lv.upper()
    table = S.scale_table()
    os.makedirs(out_dir, exist_ok=True)
    units = [(u, S.parts_of(u, P)) for u in S.units]
    by_sfx = {suffix(parts, P): (u, parts) for u, parts in units}
    joins = [j['units'] for j in decl.get('joins', [])]
    join_why = {tuple(j['units']): j['why'] for j in decl.get('joins', [])}
    joined_of = {s: j for j in joins for s in j}
    for j in joins:
        if any(s not in by_sfx for s in j):
            problems.append(f'join {j}: the scheme prints no unit {[s for s in j if s not in by_sfx]}')
    groups = []
    for u, parts in units:
        covered += parts
        s = suffix(parts, P)
        if s not in joined_of:
            groups.append([(u, parts)])
        elif joined_of[s][0] == s and all(x in by_sfx for x in joined_of[s]):
            groups.append([by_sfx[x] for x in joined_of[s]])
    for group in groups:
        u = group[0][0]
        parts = [pt for _, ps in group for pt in ps]
        sfx = group_suffix(group, P)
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
        separate_lines = cid == 'jc-mathematics-2026-hl-q7-a-ii-b-i'
        if separate_lines:
            # Keep the second part outside the list and the two equations on separate lines.
            qtext = qtext.replace(' (b)(i) #', '\n(b)(i) #').replace(
                ' 3x + y = 18 x + 2y = 11', '\n3x + y = 18\nx + 2y = 11')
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
        render(P.doc, bands, qpng, wide=decl.get('wide_pages', ()))
        regions = [r for gu, _ in group for r in gu.regions]
        _render_rows(scheme_doc, regions, spng)
        ref = f'{year} {LV} ' + ', '.join(printed(parts))
        attribution = f'SEC Junior Cycle Mathematics {year} {LEVEL_TITLE[lv]} — © State Examinations Commission'
        cleans = [[(b, t) for b, t, ok in gu.notes if ok] for gu, _ in group]
        clean = [bt for c in cleans for bt in c]
        notes_text = ' '.join(f'{b}: {t}' if b not in ('Note', 'Step') else t for b, t in clean)
        figures[qkey] = dict(src=f'/{FIG_DIR[len("public/"):]}/{qkey}.png', md5=md5(qpng),
                             alt=('The question as printed on the paper — ' + (stem + ' ' if stem else '') + qtext)[:600],
                             lettersVisible=[], labelMeanings=[], questionRef=ref, year=year, level=level,
                             attribution=attribution)
        figures[skey] = dict(src=f'/{FIG_DIR[len("public/"):]}/{skey}.png', md5=md5(spng),
                             alt=(f"The marking scheme's printed worked solution and marking notes for {ref}, typeset as the "
                                  f'State Examinations Commission set it. ' + ''.join(f'{gu.scale_line}. ' for gu, _ in group) + notes_text)[:600],
                             solution=True, lettersVisible=[], labelMeanings=[], questionRef=ref, year=year, level=level,
                             attribution=attribution)
        rows = []
        for (gu, ps), c in zip(group, cleans):
            ctx = CTX if len(group) == 1 else f'From the scheme for {unit_label(suffix(ps, P))}. ' + CTX
            for b, t in c:
                verbatim = t if b in ('Note', 'Step') else f'{b} — {t}'
                rows.append(dict(id=f'{cid}-scheme-{len(rows) + 1}', kind='point', verbatim=verbatim, marks=None, contextNote=ctx))
        if not rows and len(group) == 1:
            # A unit whose scheme prints no marking notes, only its model solution and a right-or-wrong
            # scale (HL 2023 Q6(a): "x + 3", Scale 5A (0, 5)): the printed answer is the one point to claim.
            sol = ' '.join(t.strip() for t in group[0][0].solution if t.strip())
            if not sol:
                raise SystemExit(f'REFUSED\n{cid}: no marking notes and no model solution to quote')
            rows.append(dict(id=f'{cid}-scheme-1', kind='point', verbatim=f'Model Solution — {sol}', marks=None,
                             contextNote=CTX))
        primary, extra, reason = topic
        ladder = u.ladder
        scheme_pages = list(dict.fromkeys(pg for gu, _ in group for pg in gu.pages))
        if len(group) == 1:
            scale = dict(code=u.code, marks=ladder, fullCreditMinusOne=True)
        else:
            # Joined parts (JC-LANE.md, "Which parts go on one card"): each part keeps its own printed
            # scale and the Full Credit -1 its own scale allows; nothing is added or split.
            scale = dict(components=[dict(id=suffix(ps, P), label=unit_label(suffix(ps, P)), code=gu.code, marks=gu.ladder,
                                          fullCreditMinusOne=True) for gu, ps in group], fullCreditMinusOne=False)
        card = dict(
            id=cid, topicId=f'{SUBJECT}-{primary}', conceptId=sfx, level=level, year=year, subjectId=SUBJECT,
            section='A', questionRef=ref,
        )
        if extra:
            card['additionalTopicIds'] = [f'{SUBJECT}-{t}' for t in extra]
        if stem:
            card['stem'] = stem
        card.update(
            questionText=qtext, tariffModel={'kind': 'questionTotal'}, totalMarks=sum(gu.marks for gu, _ in group), rows=rows,
            notes=f'Read from the {year} {LEVEL_TITLE[lv]} paper and scheme by jc_mathematics/jcm_build.py; '
                  f'every crop opened and checked before release.',
            questionFigureKey=qkey, figureKey=skey,
            mathematicsScale=dict(
                **scale, schemeFileid=sfile, schemePages=scheme_pages,
                schemeRegions=[dict(p=p, r=norm(r, scheme_doc[p - 1])) for p, r in regions],
                generalNotesPages=decl['general_notes']),
            sourceMaterial=dict(
                kind='source-question', label='OFFICIAL QUESTION PAGES', title='Question, diagrams and working space',
                pages=pages, sourceFileid=pfile,
                attribution=f'SEC Junior Cycle Mathematics {year} {LEVEL_TITLE[lv]} examination paper — © State Examinations Commission.',
                presentationNote='Open the original question pages to inspect the notation, graphs, diagrams and any earlier parts '
                                 'needed for this task. Zoom in, then close the pages to return to your answer.'),
        )
        if separate_lines:
            card['preserveQuestionLines'] = True
        cards.append(card)
        codes = [gu.code for gu, _ in group]
        units_out.append(dict(id=cid, printedParts=printed(parts), schemeLabel=' + '.join(gu.label for gu, _ in group),
                              scale=' + '.join(codes), marks=card['totalMarks'],
                              ladder=ladder if len(group) == 1 else [gu.ladder for gu, _ in group],
                              tableLadder=table.get(u.code) if len(group) == 1 else [table.get(c) for c in codes],
                              schemePages=scheme_pages, sourcePages=pages,
                              bands=[[p, round(a, 1), round(b, 1)] + ([[round(x, 1) for x in xr]] if xr else []) for p, a, b, xr in bands],
                              topicId=card['topicId'], additionalTopicIds=card.get('additionalTopicIds', []),
                              reason=reason, notesQuoted=len(clean), notesInCropOnly=sum(len(gu.notes) for gu, _ in group) - len(clean),
                              **({'joined': [suffix(ps, P) for _, ps in group], 'joinedBecause': join_why[tuple(suffix(ps, P) for _, ps in group)]} if len(group) > 1 else {})))
    missing = [a for a in asks if a not in covered]
    twice = sorted({c for c in covered if covered.count(c) > 1})
    if missing or twice:
        problems.append(f'parts not covered exactly once: missing {missing}, twice {twice}')
    unused = set(decl['topics']) - {c['conceptId'] for c in cards}
    if unused:
        problems.append(f'topics declared for units the scheme does not print: {sorted(unused)}')
    # A character the text layer cannot name (U+FFFD) and the derived glyph table cannot either is refused,
    # unless the sitting pins the card in 'unnamed_glyphs' with the reason (the font carries no name for it).
    pinned = set(decl.get('unnamed_glyphs', {}))
    for c in cards:
        sfx = c['id'][len(f'{SUBJECT}-{year}-{lv}-'):]
        has = '\ufffd' in json.dumps(c, ensure_ascii=False)
        if has and sfx not in pinned:
            problems.append(f'{sfx}: an unnamed glyph (U+FFFD) in the card text; pin it in unnamed_glyphs or derive it')
        if sfx in pinned and not has:
            problems.append(f'{sfx}: pinned in unnamed_glyphs but its text is clean; unpin it')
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


def _margin(page, r):
    """The 1pt kept round a row takes its ruled border whole, unless the row above prints a line
    whose foot reaches into that point (2022 HL scheme p16: Q9(b)'s last bullet sits on the rule
    over Q9(c)); then the crop starts at the rule, so no sliver of the neighbour shows."""
    top = bottom = 1
    for x0, y0, x1, y1, *_ in page.get_text('words'):
        if x1 <= r.x0 or x0 >= r.x1:
            continue
        mid = (y0 + y1) / 2     # a word is the neighbour's when most of it lies past the rule (Cambria Math's
        if mid < r.y0 and y1 > r.y0 - 1:            # tall boxes reach over a row's own rules)
            top = 0
        if mid > r.y1 and y0 < r.y1 + 1:
            bottom = 0
    return top, bottom


def _column_rules(page):
    """The page x-ranges of the table's vertical rules, stroke width included."""
    out = []
    for d in page.get_drawings():
        half = (d.get('width') or 0) / 2
        for it in d['items']:
            if it[0] == 'l' and abs(it[1].x - it[2].x) < 0.6 and abs(it[1].y - it[2].y) > 15:
                out.append((min(it[1].x, it[2].x) - half, max(it[1].x, it[2].x) + half))
            elif it[0] == 're' and it[1].width < 2 and it[1].height > 15:
                out.append((it[1].x0 - half, it[1].x1 + half))
    return out


def _render_rows(doc, regions, out_png, zoom=2.0):
    pix = []
    for p, r in regions:
        top, bottom = _margin(doc[p - 1], r)
        clip = fitz.Rect(r.x0 - 1, r.y0 - top, r.x1 + 1, r.y1 + bottom)
        clip = settle(doc[p - 1], clip, zoom, stubs=_column_rules(doc[p - 1]))     # its rules whole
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
