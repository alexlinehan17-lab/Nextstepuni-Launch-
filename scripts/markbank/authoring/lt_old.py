#!/usr/bin/env python3
"""The Lithuanian old examination (2010-2021 Higher): the asks the shared
generator refused, carded (languages-q3 lane, 21 Nov 2026). The live I DALIS
vocabulary cards are never regenerated; lt_q3_batch.py adds these beside them.

Shapes (the lead, 21 Nov, on the Portuguese old-exam precedent):
  I Q2-Q6   the scheme answers each with one model paragraph under the
            question the paper prices ("(5 taškai)"): one point row, the
            paragraph whole, at the paper's printed price (ruling (A)).
  II, III   the commentary and the essays, at the paper's printed part total
            ("II DALIS (30/100)", "III DALIS (40/100)"): the scheme's model or
            description shown, unpriced, as on Portuguese (10a); where the
            scheme prints the PASTABA percentages (2010-2019), a criterion row
            per printed line whole, at the percentage of the printed total
            (30/30/30/10 % of 30 = 9/9/9/3, of 40 = 12/12/12/4), the block's
            lead line on the first (10b, as Portuguese 2010/2011).

Every string is lifted: the question from the paper (lt_paper), the answers and
criteria from the scheme's own lines above the column-runs appendix, repaired
by the subject's crop-gated glyph table (lt_glyphs; 2011 and 2015). Marks are
the paper's printed prices; a percentage gives a mark only where it is whole.

    python3 scripts/markbank/authoring/lt_old.py 2010
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

import lt_all  # noqa: E402
import lt_glyphs  # noqa: E402
from lt_paper import LtPaper  # noqa: E402

SUBJECT = 'lithuanian'
SCHEMES = os.path.join(ROOT, 'examiner-reports', 'lithuanian', 'schemes')
PRICE = re.compile(r'\((\d+)\s*ta[sš]k\w*\)')
PART = re.compile(r'^(I{1,3}) DALIS\s*\((\d+)\s*/\s*(?:100|70)\)')
UNPRINTED_ANSWER = 'The scheme prints no answer for this part.'   # types/markBank.ts, Alex 28 Oct
CONNECTOR = re.compile(r'^(arba|or)$', re.I)    # printed between two topics (2020 III, 2021 II)
PCT = re.compile(r'(\d+)\s*%\s*$')
BULLET = re.compile(r'^([•\-–])\s*(?=\S)')        # "• Ji atrado …" (2021 Q4), "- „gyvas …" / "-„Daug …" (2011)
NUMBERED = re.compile(r'^(\d{1,2})(?:[.)]\s*|\s+)(?=\S)')   # "1. Romybė …" (2012), "1 gamta ‐ …" (2021 Q2)
SLASHED = ' / '                                  # "Skyrybos / Meilė / …" (2021 Q3)


def _list_answer(lines):
    """The scheme's answer to a Section I question when it prints a LIST:
    (lead, items), else None. A list is two or more lines opening with the
    same bullet, or items numbered 1, 2, 3 … in order, or one run of three or
    more short items the scheme separates with " / ". Each item is its printed
    lines whole, the marker left out; the lines before the first item are the
    lead (2010 Q5's paragraph, 2011 Q4's "Todėl, kad:")."""
    marks = []
    for k, l in enumerate(lines):
        b, n = BULLET.match(l), NUMBERED.match(l)
        if b:
            marks.append((k, 'b' + b.group(1), b.end()))
        elif n:
            marks.append((k, int(n.group(1)), n.end()))
    bullets = [m for m in marks if isinstance(m[1], str)]
    numbers = [m for m in marks if isinstance(m[1], int)]
    if len(bullets) >= 2 and len({m[1] for m in bullets}) == 1:
        items = bullets
    elif len(numbers) >= 2 and [m[1] for m in numbers] == list(range(1, len(numbers) + 1)):
        items = numbers
    else:
        parts = [_norm(x) for x in _norm(' '.join(lines)).split(SLASHED)]
        if len(parts) >= 3 and all(x and len(x.split()) <= 6 for x in parts):
            return '', parts
        return None
    starts = [k for k, _, _ in items]
    out = []
    for j, (k, _, cut) in enumerate(items):
        stop = starts[j + 1] if j + 1 < len(starts) else len(lines)
        out.append(_norm(' '.join([lines[k][cut:]] + lines[k + 1:stop])))
    return _norm(' '.join(lines[:starts[0]])), out


class Refused(Exception):
    pass


def _norm(t):
    return re.sub(r'\s+', ' ', str(t)).strip()


def _key(t):
    """Words only, for finding the paper's text in the scheme's reprint."""
    return re.sub(r'[^\w]+', ' ', _norm(t).lower()).strip()


class Scheme:
    """The scheme's own lines (above the appendix), repaired by the subject's
    glyph table, page furniture and extraction column blocks left out."""
    def __init__(self, year):
        with open(os.path.join(SCHEMES, f'{year}-hl.md'), encoding='utf-8') as fh:
            body = fh.read().split('<!-- markbank:column-runs -->')[0].split('\n')
        table = lt_glyphs.load(SUBJECT)
        self.lines, self.used, skip = [], {}, False
        for raw in body:
            if raw.startswith('## Page'):
                skip = False
                continue
            if raw.startswith('<!-- columns'):
                skip = True
                continue
            if skip or not raw.strip() or re.fullmatch(r'\s*\d{1,2}\s*', raw):
                continue
            fixed = lt_glyphs.repair(raw, table)
            for ch in set(raw):
                if ch in table and table[ch] != ch:
                    self.used[ch] = table[ch]
            self.lines.append(_norm(fixed))

    def find(self, pred, start=0, stop=None):
        for i in range(start, len(self.lines) if stop is None else stop):
            if pred(self.lines[i]):
                return i
        return None


def _heads(S, P, year):
    """Where each part and question starts in the scheme."""
    part = {m.group(1): (i, int(m.group(2))) for i, l in enumerate(S.lines) for m in [PART.match(l)] if m}
    pastaba = S.find(lambda l: l.startswith('PASTABA'))
    return part, pastaba


def _question_head(S, ask, start, stop, paper_path):
    """The scheme's reprint of a Section I question: its number, then its
    words (the paper's), then its price on the same or the next line."""
    # The scheme's reprint may differ by a word from the paper ("Kokios tyrimo"
    # for "Kokios yra tyrimo", 2013; "Kokius gebėjimus mes turėtume", 2017):
    # most of the paper's first six words among the reprint's first eight.
    words = _key(ask.full_text).split()[:6]
    for i in range(start, stop):
        l = S.lines[i]
        line_words = _key(l[len(str(ask.q)) + 1:]).split()[:8]
        if re.match(rf'^{ask.q}\.\s', l) and words and sum(w in line_words for w in words) >= 0.6 * len(words):
            for j in (i, i + 1, i + 2):
                if j < stop and PRICE.search(S.lines[j]):
                    return i, j, int(PRICE.search(S.lines[j]).group(1))
            # the reprint omits the price (2021 Q2): the paper prints it, and
            # every old-exam price is the paper's; the reprint must be whole
            # on its line, so the answer starts on the next
            paper = _paper_price(ask, paper_path)
            if paper is not None and re.search(r'[?.]\s*$', l):
                return i, i, paper
            raise Refused(f'I Q{ask.q}: reprint at line {i} prints no price')
    raise Refused(f'I Q{ask.q}: no reprint of the question in the scheme')


def _paper_price(ask, paper_path):
    """The price the paper prints after this question ("(5 taškai)")."""
    import fitz
    raw = _norm(fitz.open(paper_path)[ask.page - 1].get_text())
    words = _norm(ask.full_text)
    k = raw.find(words[:40])
    if k < 0:
        return None
    m = PRICE.search(raw, k + len(words[:40]))
    return int(m.group(1)) if m else None


def _criteria(S, pastaba, total):
    """The PASTABA block: its lead (to "dalykus:"), then four numbered
    criteria, each its printed lines whole, ending in its percentage."""
    lead_end = S.find(lambda l: l.endswith('dalykus:'), pastaba, pastaba + 4)
    if lead_end is None:
        raise Refused('PASTABA lead does not end in "dalykus:"')
    lead = _norm(' '.join(S.lines[pastaba:lead_end + 1]))
    crits, cur = [], []
    for l in S.lines[lead_end + 1:]:
        cur.append(l)
        m = PCT.search(l)
        if m:
            crits.append((_norm(' '.join(cur)), int(m.group(1))))
            cur = []
            if len(crits) == 4:
                break
    if len(crits) != 4 or sum(p for _, p in crits) != 100:
        raise Refused(f'PASTABA prints {[p for _, p in crits]}, not four criteria to 100 %')
    rows = []
    for k, (text, pct) in enumerate(crits):
        if (pct * total) % 100:
            raise Refused(f'{pct} % of {total} is not a whole mark')
        mark = pct * total // 100
        row = {'kind': 'criterion', 'verbatim': text, 'marks': mark, 'permittedMarks': list(range(mark + 1))}
        if k == 0:
            row['_lead'] = lead
        rows.append(row)
    return rows


def _skeleton(P, ask, key, year, question, total, rows, notes, tariff, section):
    language = lt_all.answer_language(SUBJECT, question)
    note = lt_all.language_note(SUBJECT, language, year)
    for i, r in enumerate(rows, 1):
        r['id'] = f'r-{i}'
        lead = r.pop('_lead', None)
        ctx = f'For “{lead}”' if lead else ''
        if i == 1:
            ctx = f'{ctx}: {note}' if ctx else note
        if ctx:
            r['contextNote'] = ctx
    qkey = key[1] if key[1] is not None else ''
    cid = (lt_all.card_id(SUBJECT, year, 'hl', key) if key[1] is not None
           else f'lt-{year}-hl-{key[0].lower()}')
    card = {
        'id': cid,
        'subjectId': SUBJECT,
        'level': 'higher',
        'year': year,
        'section': section,
        'topicId': lt_all.topic_for(SUBJECT, year, key[0], key[1]),
        'conceptId': lt_all.concept_for(question),
        'questionRef': lt_all.question_ref(year, 'hl', key),
        'questionText': question,
        'tariffModel': {'kind': tariff},
        'totalMarks': total,
        'rows': rows,
        'notes': notes,
    }
    source = lt_all.source_material(P, ask, language, 'hl', year, SUBJECT)
    if source:
        card['sourceMaterial'] = source
    return card


def old_cards(year, keys=None):
    P = LtPaper(year, 'hl', SUBJECT)
    S = Scheme(year)
    part, pastaba = _heads(S, P, year)
    asks = [a for a in P.all_asks() if a.section in ('I', 'II', 'III')]
    out, refused = [], []
    # Section I Q2-Q6 (the live cards are Q1, and 2011's Q2(a)/(b))
    i_asks = [a for a in asks if a.section == 'I' and a.q >= 2]
    ends = [i for i in (part.get('II', (None,))[0], part.get('III', (None,))[0], pastaba) if i is not None]
    stop_i = min(ends) if ends else len(S.lines)
    heads = []
    pos = part.get('I', (0,))[0]
    for a in i_asks:
        try:
            h, p, price = _question_head(S, a, pos, stop_i, P.path)
            heads.append((a, h, p, price))
            pos = p + 1
        except Refused as e:
            refused.append((a.key, str(e)))
    for n, (a, h, p, price) in enumerate(heads):
        nxt = heads[n + 1][1] if n + 1 < len(heads) else stop_i
        model = _norm(' '.join(S.lines[p + 1:nxt]))
        # the scheme may print the question's price again after its answer
        # (2016 Q5, Q6: "… atliktais darbais. (5 taškai)"): that is the mark,
        # not the answer, when it is the question's own printed price
        tail = PRICE.search(model)
        if tail and tail.end() == len(model) and int(tail.group(1)) == price:
            model = _norm(model[:tail.start()])
        if keys and a.key not in keys:
            continue
        if not model:
            refused.append((a.key, 'the scheme prints no answer under the question'))
            continue
        if PRICE.search(model):
            refused.append((a.key, f'a further price inside the answer: {model[:80]!r}'))
            continue
        listed = _list_answer(S.lines[p + 1:nxt])
        if listed:
            # the scheme prints a LIST under the question's printed total and no
            # mark for each item (2021 Q2-Q4 and the like): questionTotal, every
            # printed item a row without marks (coordinator, 29 Nov 2026: the
            # form of the lane's 20 Nov ruling for a total with no printed split)
            lead, items = listed
            last = PRICE.search(items[-1])
            if last and last.end() == len(items[-1]) and int(last.group(1)) == price:
                items[-1] = _norm(items[-1][:last.start()])
            rows = []
            if lead and not lead.endswith(':'):
                rows.append({'kind': 'point', 'verbatim': lead, 'marks': None})
            rows += [{'kind': 'point', 'verbatim': x, 'marks': None} for x in items]
            if lead.endswith(':'):
                rows[0]['_lead'] = lead
            card = _skeleton(P, a, a.key, year, _norm(a.full_text), price, rows,
                             f'The paper prints "({price} taškai)" for the question; the scheme answers it with a '
                             f'list of {len(items)} answers (scheme lines {h + 1}-{nxt}) and prints no mark for '
                             f'each, so the card is scored on the question\'s {price} marks as a whole (coordinator '
                             f'ruling 29 Nov 2026). The paper prints this ask on page {a.page}.',
                             'questionTotal', 'U1')
            card['rows'][0]['contextNote'] += (f' The paper prints {price} marks for the question '
                                               f'(“({price} taškai)”), and the scheme prints no mark for each answer.')
            out.append(card)
            continue
        rows = [{'kind': 'point', 'verbatim': model, 'marks': price}]
        out.append(_skeleton(P, a, a.key, year, _norm(a.full_text), price, rows,
                             f'The paper prints the tariff as "({price} taškai)"; the scheme answers it with one '
                             f'model paragraph (scheme lines {h + 1}-{nxt}), carded whole at that price '
                             f'(ruling (A), 21 Nov 2026). The paper prints this ask on page {a.page}.',
                             'fixed', 'U1'))
    # Parts II and III: the commentary and the essays, at the paper's part total
    crit = {}
    for sec in ('II', 'III'):
        if sec in part and pastaba is not None:
            try:
                crit[sec] = _criteria(S, pastaba, part[sec][1])
            except Refused as e:
                refused.append(((sec,), str(e)))
    paper_glyphs = {}
    questions = {}
    stems = {}
    for a in asks:
        if a.section == 'II' and sum(1 for b in asks if b.section == 'II') == 1:
            questions[a.key] = _part_question(P, a, paper_glyphs)
        if a.section == 'III' or (a.section == 'II' and sum(1 for b in asks if b.section == 'II') > 1):
            # the topic alone: the reader runs the part's closing description
            # ("Rišliai parašytas rašinys…", 2019) on after the last topic
            questions[a.key] = _norm(re.split(r'\s*Rišliai parašytas rašinys', a.full_text)[0])
            # the paper prints "arba" (or) on its own line between two topics
            # (2017 III, 2020 III): the reader runs it on after topic 1, and it
            # belongs to neither topic
            questions[a.key] = re.sub(r'\s+(?:arba|or)$', '', questions[a.key], flags=re.I)
            stems[a.key] = _part_instruction(P, a, paper_glyphs)
    for sec in ('II', 'III'):
        sec_asks = [a for a in asks if a.section == sec]
        if not sec_asks or (keys and not any(a.key in keys for a in sec_asks)):
            continue
        if sec not in part:
            refused.extend((a.key, f'the paper prints no total for {sec} DALIS') for a in sec_asks)
            continue
        head, total = part[sec]
        stops = [i for i in [part.get(s, (None,))[0] for s in ('I', 'II', 'III')] + [pastaba]
                 if i is not None and i > head]
        end = min(stops) if stops else len(S.lines)
        body = list(range(head + 1, end))
        # the reprint of the part's instructions and question(s): every line
        # whose words the paper prints in the part's own text
        paper_key = ' ' + ' '.join(_key(questions.get(a.key, a.full_text)) for a in sec_asks) + ' '
        paper_words = set(paper_key.split())
        topic_at = {}
        for i in body:
            m = re.match(r'^(\d)\.\s', S.lines[i])
            if m and any(a.q == int(m.group(1)) for a in sec_asks):
                topic_at[int(m.group(1))] = i
        def reprinted(i):
            k = _key(re.sub(r'^\d\.\s', '', S.lines[i]))
            return bool(k) and f' {k} ' in paper_key
        # the leading lines that reprint the part's question, allowing the
        # scheme's own small variants ("Remdamiesi tekstu ir savo nuomone
        # atsakykite", 2015, where the paper prints "Remdamiesi tekstu
        # atsakykite"): most of their words are the question's
        lead_reprint = set()
        for i in body:
            if i in topic_at.values():
                break
            words = _key(S.lines[i]).split()
            if words and (reprinted(i) or sum(w in paper_words for w in words) >= 0.6 * len(words)):
                lead_reprint.add(i)
            else:
                break
        # a reprinted line is the question's only where it continues the leading
        # reprint or a topic line (a topic wrapped onto the next line); the
        # question's own words inside the scheme's answer are the answer (2012 II
        # ends "… laiminga mokykla ir / laimingas žaibas.", the paper's words)
        reprint = set(lead_reprint) | set(topic_at.values())
        for t in topic_at.values():
            j = t + 1
            while j < end and j not in topic_at.values() and reprinted(j):
                reprint.add(j)
                j += 1
        answer_lines = [i for i in body if i not in reprint and not CONNECTOR.match(S.lines[i])]
        for a in sec_asks:
            if keys and a.key not in keys:
                continue
            if len(sec_asks) > 1 and len(topic_at) == len(sec_asks):
                # per-topic models where the scheme prints lines between the
                # topics; otherwise one description shared by every topic
                order = sorted(topic_at.items())
                mine = [q for q, _ in order].index(a.q)
                lo = order[mine][1]
                hi = order[mine + 1][1] if mine + 1 < len(order) else end
                own = [i for i in answer_lines if lo < i < hi]
                between = [i for i in answer_lines if order[0][1] < i < order[-1][1]]
                lines = own if between else [i for i in answer_lines if i > order[-1][1]]
            else:
                lines = answer_lines
            shown = _norm(' '.join(S.lines[i] for i in lines))
            # no model or description beyond the reprint (2019 III): the
            # criteria are its marking, as Portuguese 2011 Proposta 2
            rows = [{'kind': 'point', 'verbatim': shown, 'marks': None}] if shown else []
            if not shown and sec not in crit:
                # the scheme prints only the part's instruction and topics (2021
                # Part II): Alex's rule, every printed ask gets a card, its one
                # row the unprinted direction at the paper's printed total
                rows = [{'kind': 'criterion', 'verbatim': UNPRINTED_ANSWER, 'marks': total,
                         'permittedMarks': list(range(total + 1)), 'unprinted': True}]
                tariff, how = 'fixed', ('the scheme prints only the instruction and the topics for this part: no '
                                        'model, no description, no percentages, so the card\'s one row says so')
            elif sec in crit:
                rows += [dict(r) for r in crit[sec]]
                tariff, how = 'fixed', ('marked on the PASTABA percentages (10b): '
                                        + '/'.join(str(r['marks']) for r in crit[sec]))
            else:
                tariff, how = 'questionTotal', 'the scheme prints no percentages, so the model is shown (10a)'
            where = (f'the scheme shows its model or description (scheme lines {lines[0] + 1}-{lines[-1] + 1})'
                     if shown else 'the scheme prints no model or description beyond its reprint of the paper')
            total = part[sec][1]
            card = _skeleton(P, a, a.key, year, questions.get(a.key, _norm(a.full_text)), total, rows,
                             f'The paper prints "{sec} DALIS ({total}/100)"; {where}, {how}. The paper '
                             f'prints this ask on page {a.page}.', tariff, sec)
            if stems.get(a.key):
                card = {**{k: v for k, v in card.items() if k != 'tariffModel'}, 'stem': stems[a.key],
                        'tariffModel': card['tariffModel']}
                card = {k: card[k] for k in ['id', 'subjectId', 'level', 'year', 'section', 'topicId', 'conceptId',
                                             'questionRef', 'questionText', 'tariffModel', 'totalMarks', 'rows',
                                             'notes', 'stem', 'sourceMaterial'] if k in card}
            out.append(card)
    S.paper_used = paper_glyphs
    return out, refused, S


def _part_instruction(P, ask, used):
    """Part III's instruction as the paper prints it, between its head and
    its first topic ("Esė Pasirinkite vieną iš pasiūlytų temų ir parašykite
    esė (apytiksliai 300 žodžių)."), repaired by the glyph table."""
    import fitz
    raw = _norm(fitz.open(P.path)[ask.page - 1].get_text())
    m = re.search(rf'(?<!I){ask.section} DALIS \(\d+\s*/\s*\d+\)\s*(.*?)\s*1\.\s', raw)
    if not m:
        return ''
    table = lt_glyphs.load(SUBJECT)
    for ch in set(m.group(1)):
        if ch in table and table[ch] != ch:
            used[ch] = table[ch]
    return _norm(lt_glyphs.repair(m.group(1), table))


def _part_question(P, ask, used):
    """A single-ask part's question as the paper prints it: the page's text
    between "II DALIS (n/100)" and the next part, repaired by the glyph table.
    The paper reader can lose its first line (2015); the page cannot, and the
    reader's own text must stand inside it."""
    import fitz
    raw = _norm(fitz.open(P.path)[ask.page - 1].get_text())
    m = re.search(r'II DALIS \(\d+\s*/\s*\d+\)\s*(.*?)\s*(?:III DALIS|$)', raw)
    if not m:
        raise Refused('the page prints no II DALIS head')
    table = lt_glyphs.load(SUBJECT)
    for ch in set(m.group(1)):
        if ch in table and table[ch] != ch:
            used[ch] = table[ch]
    text = _norm(lt_glyphs.repair(m.group(1), table))
    if _key(ask.full_text) not in _key(text):
        raise Refused(f'the reader\'s text {ask.full_text[:60]!r} is not inside the page\'s {text[:60]!r}')
    return text


def main():
    year = int(sys.argv[1])
    cards, refused, S = old_cards(year)
    for c in cards:
        print(c['id'], c['tariffModel']['kind'], c['totalMarks'], '|', c['questionText'][:90])
        for r in c['rows']:
            print('     ', r['kind'], r.get('marks'), '|', r['verbatim'][:120], '…', r['verbatim'][-40:])
    print(f'== {len(cards)} cards; {len(refused)} refused; scheme glyphs used {S.used}; paper glyphs used {getattr(S, "paper_used", {})}')
    for x in refused:
        print('   REFUSED', x)


if __name__ == '__main__':
    main()
