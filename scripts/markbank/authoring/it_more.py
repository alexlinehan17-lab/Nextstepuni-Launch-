#!/usr/bin/env python3
"""Card more Italian sittings WITHOUT regenerating the live ones.

    python3 scripts/markbank/authoring/it_more.py 2026 hl --write

it_all.py authored the 350 live cards of 2021-2025 and no longer reproduces
four of them byte for byte (it-2023-hl-b1-4-b, it-2024-hl-a-3-a,
it-2024-hl-b1-4-b, it-2024-hl-b2b-2-a lose their last printed option when
regenerated; the live cards are right). So the live file is APPEND-ONLY: this
script reads authored/italian.json, builds every card one sitting needs —
reading (it_all's builder), listening (it_listen), writing and essays
(it_writing) and the reading asks the generic grammar refuses (READING_LADDERS
below) — keeps every live card exactly as it is, appends the new ones, and
drops the sitting's old exclusions once nothing in it is left uncarded.
"""
import argparse
import json
import os
import re
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(DIR)))

import it_all                                                    # noqa: E402
import it_listen                                                 # noqa: E402
import it_writing                                                # noqa: E402
from it_paper import ItPaper                                     # noqa: E402
import it_paper as IP                                            # noqa: E402
from it_rows import split_priced                                 # noqa: E402
from it_scheme import ItScheme                                   # noqa: E402
import it_scheme                                                 # noqa: E402

AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'italian.json')
EXCLUSIONS = os.path.join(DIR, 'exclusions', 'italian.json')

# "Any three of 5 marks (0,1,3,5)*": the scheme's printed scale for a point
# worth five, "5- mark scale 0,3,5 0,1,3,5 0,3,5,7", on an ask that wants three
# answers. The scale IS the price of the first, second and third answer:
# 1, then 2 more, then 2 more. Read off the printed head, never divided.
READING_LADDERS = {
    (2025, 'hl', 'A', 3, 'b'): ('Any three of 5 marks (0,1,3,5)*', [0, 1, 3, 5]),
    (2026, 'hl', 'B1', 3, None): ('Three of: 7 marks (0,3,5,7) *', [0, 3, 5, 7]),
}


def ladder_card(P, S, year, level, section, item, letter, cards):
    head, scale = READING_LADDERS[(year, level, section, item, letter)]
    ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
    text, page = next((t, pg) for sec, it, le, t, pg in P.asks()
                      if (sec, it, le) == (section, item, letter))
    steps = [b - a for a, b in zip(scale, scale[1:])]
    assert sum(steps) == ask.total
    it_scheme.confirm_headings(ask.parts[0], text)
    ws = it_writing.Scheme(year, level)
    ws.check(head, *ask.parts[0].answers)
    language = it_all.answer_language(level, text)
    card = {
        'id': it_all.card_id(year, level, section, item, letter),
        'subjectId': 'italian', 'level': it_all.LEVEL_WORD[level], 'year': year,
        'section': it_all.CARD_SECTION[section[0]],
        'topicId': it_all.topic_for(level, section),
        'conceptId': it_all.concept_for(text),
        'questionRef': it_all.question_ref(year, level, section, item, letter),
        'questionText': text, 'tariffModel': {'kind': 'fixed'}, 'totalMarks': ask.total,
        'rows': [{'id': 'r-1', 'kind': 'anyN',
                  'verbatim': 'The answers the scheme accepts in full', 'marks': None,
                  'group': {'claimMax': len(steps), 'perOption': max(steps),
                            'perOptionSteps': steps,
                            'options': list(ask.parts[0].answers)},
                  'contextNote': (f'{it_all.language_note(language)} The scheme prints '
                                  f'"{head}": its scale gives {", ".join(map(str, scale))} '
                                  'marks for none, one, two and three answers.')}],
        'notes': (f'The scheme prints the tariff as {head!r}; the paper prints this ask on '
                  f'page {page} of the question booklet.'),
    }
    source = it_all.source_material(P, section, language, level, year)
    if source:
        card['sourceMaterial'] = source
    cards.append(card)


def question_total_card(P, S, year, level, section, item, letter, cards):
    """An ask whose scheme names how many answers it wants but prints no
    split of its total between them ("Any two of the following" over a bare
    "5 marks"): CARD-STANDARD section 5 - the printed total, self-assessed,
    with the scheme's answers as criteria and its lesser answers quoted."""
    ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
    text, page = next((t, pg) for sec, it, le, t, pg in P.asks()
                      if (sec, it, le) == (section, item, letter))
    part = ask.parts[0]
    it_scheme.confirm_headings(part, text)
    ws = it_writing.Scheme(year, level)
    ws.check(part.directive, *part.answers, *[t for t, _m in part.rungs])
    language = it_all.answer_language(level, text)
    # Under the headings the scheme prints, where it prints more than one
    # (2018 Higher A Q5: "Sportspeople", "Families").
    answers = ([a if h is None else f'{h} — {a}' for h, group in part.groups for a in group]
               if part.groups else list(part.answers))
    rows = [{'id': f'r-{k}', 'kind': 'criterion', 'verbatim': a, 'marks': None}
            for k, a in enumerate(answers, start=1)]
    lesser = '; '.join(f'{t} {m}m' for t, m in part.rungs)
    split = (f' and the split ({"+".join(map(str, part.split))}), which do not agree'
             if part.split and part.claim and len(part.split) != part.claim else '')
    rows[0]['contextNote'] = (f'{it_all.language_note(language)} The scheme prints '
                              f'"{part.directive}"{split} for {ask.total} marks and does not say what '
                              'one answer is worth: judge your answer against the total.'
                              + (f' It also accepts, for less: {lesser}.' if lesser else ''))
    card = {
        'id': it_all.card_id(year, level, section, item, letter),
        'subjectId': 'italian', 'level': it_all.LEVEL_WORD[level], 'year': year,
        'section': it_all.CARD_SECTION[section[0]],
        'topicId': it_all.topic_for(level, section),
        'conceptId': it_all.concept_for(text),
        'questionRef': it_all.question_ref(year, level, section, item, letter),
        'questionText': text, 'tariffModel': {'kind': 'questionTotal'}, 'totalMarks': ask.total,
        'rows': rows,
        'notes': (f'The scheme prints the tariff as {part.notation!r} under '
                  f'{part.directive!r}; the paper prints this ask on page {page}.'),
    }
    source = it_all.source_material(P, section, language, level, year)
    if source:
        card['sourceMaterial'] = source
    cards.append(card)


TOTAL_ONLY = ('the scheme asks for more answers than its printed tariff divides into',
              'the scheme prints a count and a split that disagree')

# Asks whose scheme prints its accepted answers as ONE line of alternatives
# cut by slashes, with the rate after them: 2023 Higher Section A Q4(b) "Two of
# 4 marks" over "Stimolando/catturando/monitorando/osservando/apportando (2
# marks each)". Each alternative is a cut of that line (checked present).
READING_OPTIONS = {
    # 2010 Higher B2B 1(a), a printed choice of three: "1 (a) (ii) 4 marks".
    (2010, 'hl', 'B2B', 1, 'a'): {
        'claimMax': 1, 'perOption': 4, 'options': ['(ii)'], 'check': ['1 (a) (ii) 4 marks'],
        'contextNote': 'The scheme prints “1 (a) (ii) 4 marks”: option (ii).'},
    # 2010 Higher A 1(b) "Two of: (2 +2) 4 marks" over nine words on one line.
    (2010, 'hl', 'A', 1, 'b'): {
        'claimMax': 2, 'perOption': 2,
        'options': ['dalla', 'sul', 'alla', 'nella', 'all’', 'sulla', 'dei', 'nell’', 'nel'],
        'check': ['(b) Two of: (2 +2) 4 marks dalla sul alla nella all’ sulla dei nell’ nel'],
        'contextNote': 'The scheme prints “Two of: (2 +2) 4 marks” over “dalla sul alla nella all’ sulla dei nell’ nel”.'},
    # 2010 Higher B1 Q4 "4 Three of" over four answers, the tariff "(3+3+3) 9
    # marks" printed beside the first.
    (2010, 'hl', 'B1', 4, None): {
        'claimMax': 3, 'perOption': 3,
        'options': ['Girano per il paese', 'apprezzano l’atmosfera', 'si siedono in un ristorante',
                    'ordinano del vino e specialità locali/ordinano quello che hanno ordinato gli altri'],
        'check': ['4 Three of Girano per il paese (3+3+3) 9 marks'],
        'contextNote': 'The scheme prints “4 Three of” over these four answers, “(3+3+3) 9 marks” beside the first.'},
    # 2011 Ordinary B5 (d) "What can students do through the “Libri gratis”
    # initiative?": "Two of 2 marks (1+1)" over one line of three verbs.
    (2011, 'ol', 'B5', None, 'd'): {
        'claimMax': 2, 'perOption': 1,
        'options': ['exchange', 'receive', 'give each other books'],
        'check': ['(d) Two of 2 marks (1+1) They can exchange, receive or give each other books'],
        'contextNote': ('The scheme prints “Two of 2 marks (1+1)” over “They can exchange, receive or give each '
                        'other books”.')},
    # 2011 Higher A 4(a) "trovate quattro parole o espressioni ... shopping on
    # line": "Four of (1x 4)) 4 marks" over nine answers, one to a line.
    (2011, 'hl', 'A', 4, 'a'): {
        'claimMax': 4, 'perOption': 1,
        'options': ['Acquistare/acquisto on line', 'Carrello della spesa', 'Transazione', 'Numero di prenotazione',
                    'Commercializzare in rete', 'Prenotare on line', 'Siti', 'Servizi acquistati',
                    'Pacchetto personalizzato'],
        'check': ['4. (a) Four of (1x 4)) 4 marks'],
        'contextNote': 'The scheme prints “Four of (1x 4)) 4 marks” over these nine answers.'},
    # 2017 Higher B1 3(b) "Any two of 6 marks (3+3)": four alternatives, each
    # printed on its own line ending in "/", which the reader welded into one.
    (2017, 'hl', 'B1', 3, 'b'): {
        'claimMax': 2, 'perOption': 3,
        'options': ['Non cercare sua madre', 'imparare a vivere da solo', 'non cercare la narratrice',
                    'comportarsi come vorrebbe sua madre'],
        'check': ['smettere cercando/ non la cercare/ non cercare più nemmeno me 2m partial answer'],
        'contextNote': ('The scheme also pays part marks for a shorter answer: “smettere cercando/ non la '
                        'cercare/ non cercare più nemmeno me” 2 marks (“2m partial answer”).')},
    # 2024 Higher B2B 1(b) "Any two of the following 6 marks": each answer is
    # printed in two halves at 3 marks each ("Sembrava un guitto (3m) truccato
    # per una parte da fantasma (3m)"), and any two halves earn the 6.
    (2024, 'hl', 'B2B', 1, 'b'): {
        'claimMax': 2, 'perOption': 3,
        'options': ['Sembrava un guitto', 'truccato per una parte da fantasma',
                    'Aveva una piega amara nella bocca', 'uno sguardo stanco e implorante',
                    '(Il ritratto di Roscio) (era) ingrandito a proporzioni naturali',
                    'lugubremente ritoccato e alluttato (nel vestito e cavatta)'],
        'check': ['guitto 1m', '(sembrava) fantasma 1m', 'truccato 1m'],
        'contextNote': ('The scheme prints each answer in two halves at 3 marks each. It also pays part '
                        'marks for a shorter answer: “guitto” 1 mark; “(sembrava) fantasma” 1 mark; '
                        '“truccato” 1 mark.')},
    # 2024 Ordinary A2 1(b): "One of 5 marks" over the stem "The carrozzine
    # per disabili are", which the reader welded to the first answer.
    (2024, 'ol', 'A2', 1, 'b'): {
        'claimMax': 1, 'perOption': 5,
        'options': ['(Specialised) beach wheelchairs,', 'Larger than (conventional) wheelchairs',
                    'Often very colourful wheelchairs', 'Wheelchairs that have very big (inflatable) wheels',
                    'Submersible wheelchairs', 'Wheelchairs that move freely/roll easily on the sand'],
        'check': ['The carrozzine per disabili are', 'They are wheelchairs 3 mark', 'They are big/colourful 2 marks'],
        'contextNote': ('The scheme also pays part marks for a shorter answer: “They are wheelchairs” 3 marks; '
                        '“They are big/colourful” 2 marks. Each answer completes the scheme’s “The carrozzine '
                        'per disabili are”.')},
    (2023, 'hl', 'A', 4, 'b'): {
        'claimMax': 2, 'perOption': 2,
        'options': ['Stimolando', 'catturando', 'monitorando', 'osservando', 'apportando'],
        'note': 'Two of 4 marks: Stimolando/catturando/monitorando/osservando/apportando (2 marks each)'},
    # 2013 Higher B1 2(b): eight words on one line, "(6 of any of these
    # required) (6 x 1) 6 marks": any six of the eight.
    (2013, 'hl', 'B1', 2, 'b'): {
        'claimMax': 6, 'perOption': 1,
        'options': ['lago', 'fare i tuffi', '(tornavo a) galla', 'Mister Tuffo', 'tuffavo', '(facevo il) bagno',
                    'vasca', 'sott’acqua'],
        'check': ['lago, fare i tuffi, (tornavo a) galla, Mister Tuffo, tuffavo, (facevo il) bagno, vasca, sott’acqua,',
                  '(6 of any of these required) (6 x 1) 6 marks'],
        'contextNote': ('The scheme prints “lago, fare i tuffi, (tornavo a) galla, Mister Tuffo, tuffavo, (facevo '
                        'il) bagno, vasca, sott’acqua,” and “(6 of any of these required) (6 x 1) 6 marks”.')},
    # 2014 Higher A 1(b) "Any two of:" prints its first answer's alternatives
    # over four lines with the tariff after the first ("Avere un collegamento a
    # Internet/ 6 marks (3+3)"): the option is that first line, and the note
    # quotes the four, so no answer counts twice.
    (2014, 'hl', 'A', 1, 'b'): {
        'claimMax': 2, 'perOption': 3,
        'options': ['Avere un collegamento a Internet',
                    'Perché pochi click sono sufficienti a cambiare la vita degli altri',
                    'Si invia la richiesta di adesione', 'Stiamo parlando di volontariato 2.0'],
        'check': ['Avere un collegamento a Internet/ 6 marks (3+3)', 'puoi trovare solo su internet e i social network/',
                  'Ci si connette al sito/', 'è sufficiente avere un computer'],
        'contextNote': ('The scheme prints “Any two of:” and the first answer with its alternatives over four '
                        'lines, its tariff after the first: “Avere un collegamento a Internet/ 6 marks (3+3)”, '
                        '“puoi trovare solo su internet e i social network/”, “Ci si connette al sito/”, “è '
                        'sufficiente avere un computer”.')},
    # 2012 Ordinary A1 Q6 "Give two reasons why he likes Cairns": "(i) Because
    # of its (huge) beaches and ocean 5 marks (2+2+1)" over "(ii) It is a
    # magical place": two answers and a split of three, so the printed 5
    # marks, self-assessed (as 2013 Ordinary LB2 Q3).
    (2012, 'ol', 'A1', 6, None): {
        'questionTotal': True,
        'options': ['(i) Because of its (huge) beaches and ocean', '(ii) It is a magical place'],
        'check': ['(i) Because of its (huge) beaches and ocean 5 marks (2+2+1)', '(ii) It is a magical place'],
        'contextNote': ('The scheme prints “(i) Because of its (huge) beaches and ocean 5 marks (2+2+1)” over '
                        '“(ii) It is a magical place” and does not say which answer earns which part: judge your '
                        'two answers against the 5 marks.')},
    # 2012 Higher A 1(a) "dite perché ... l'anno off è molto importante per i
    # giovani": "È un'opportunità per riflettere su cosa si vuole fare in
    # futuro/ (3+3) 6 marks" over its second wording, then three more reasons
    # at "3 marks" each: any two reasons, 3 marks each (OPTION_PARTS folds the
    # three priced lines back into the ask's 6 marks).
    (2012, 'hl', 'A', 1, 'a'): {
        'claimMax': 2, 'perOption': 3,
        'options': ['È un’opportunità per riflettere su cosa si vuole fare in futuro',
                    'È importante perché ti permette di riflettere e pensare ai tuoi progetti del futuro.',
                    'Dà l’opportunità di sviluppare la personalità e la cultura.',
                    'È un punto in più/ un’opportunità/un vantaggio/ una sosta di riflessione.',
                    'Il viaggio arricchisce il patrimonio umano e culturale'],
        'check': ['È un’opportunità per riflettere su cosa si vuole fare in futuro/ (3+3) 6 marks',
                  'Dà l’opportunità di sviluppare la personalità e la cultura. 3 marks',
                  'È un punto in più/ un’opportunità/un vantaggio/ una sosta di riflessione. 3 marks',
                  'Il viaggio arricchisce il patrimonio umano e culturale . 3 marks'],
        'contextNote': ('The scheme prints “È un’opportunità per riflettere su cosa si vuole fare in futuro/ (3+3) '
                        '6 marks” over “È importante perché ti permette di riflettere e pensare ai tuoi progetti '
                        'del futuro.” (the same reason, worded twice), and “3 marks” beside each of the three '
                        'reasons after it: two reasons, 3 marks each.')},
    # 2012 Higher A 2(b) "trovate due verbi al passato prossimo": "Two of (2+2)
    # 4 marks" over five verbs on one line, set apart by dashes.
    (2012, 'hl', 'A', 2, 'b'): {
        'claimMax': 2, 'perOption': 2,
        'options': ['è arrivato', 'mi sono detta', 'ha racimolato', 'ho deciso', 'ha cambiato'],
        'check': ['Two of (2+2) 4 marks', 'è arrivato - mi sono detta - ha racimolato - ho deciso - ha cambiato'],
        'contextNote': ('The scheme prints “Two of (2+2) 4 marks” over “è arrivato - mi sono detta - ha '
                        'racimolato - ho deciso - ha cambiato”, any two of the five.')},
    # 2012 Higher B2A 1(a) "Trovate nel testo tre descrizioni ...": "Three of
    # (3+3+3) 9 marks" over six descriptions, one to a line, each ending in a
    # comma the reader took for a wrap.
    (2012, 'hl', 'B2A', 1, 'a'): {
        'claimMax': 3, 'perOption': 3,
        'options': ['Vestiti di nero', 'Hanno scialli neri e spugnosi', 'La barba lunga',
                    'Hanno gli occhi arrossati', 'Gli occhi fissi e immobili', 'Vergogna.'],
        'check': ['Three of (3+3+3) 9 marks'],
        'contextNote': 'The scheme prints “Three of (3+3+3) 9 marks” over these six descriptions.'},
    # 2012 Higher B2B 1(a) "Trovate quattro parole che si riferiscono al tema
    # del viaggio": "Four of 4 marks" over "autobus- valigia- percorso-
    # stazione- capolinea- fermata", and no split: the printed total,
    # self-assessed (tariff clarification of 20 Nov), the words unpriced.
    (2012, 'hl', 'B2B', 1, 'a'): {
        'questionTotal': True,
        'options': ['autobus', 'valigia', 'percorso', 'stazione', 'capolinea', 'fermata'],
        'check': ['Four of 4 marks', 'autobus- valigia- percorso- stazione- capolinea- fermata'],
        'contextNote': ('The scheme prints “Four of 4 marks” over “autobus- valigia- percorso- stazione- '
                        'capolinea- fermata” and does not say what one word is worth: judge your answer against '
                        'the total.')},
    # 2013 Higher A 3(b) "Trovate nella terza sezione due preposizioni
    # articolate": "sulle – nella – alle – al (3+3) 6 marks", any two of the four.
    (2013, 'hl', 'A', 3, 'b'): {
        'claimMax': 2, 'perOption': 3,
        'options': ['sulle', 'nella', 'alle', 'al'],
        'check': ['sulle – nella – alle – al (3+3) 6 marks'],
        'contextNote': ('The scheme prints “sulle – nella – alle – al (3+3) 6 marks”: any two of the four, '
                        '3 marks each.')},
    # 2015 Higher B1 2(a) "trovate sei parole che si riferiscono alla casa":
    # "Six of 6 marks (1+1+1+1+1+1)" over seven words on one line, set apart
    # by dashes, any six of the seven.
    (2015, 'hl', 'B1', 2, 'a'): {
        'claimMax': 6, 'perOption': 1,
        'options': ['Piano (di sopra)', 'salotto', 'stanza', 'tappezzerie', 'tavolino', 'caminetto', 'mensola'],
        'check': ['Six of 6 marks (1+1+1+1+1+1)',
                  'Piano (di sopra) – salotto- stanza- tappezzerie- tavolino- caminetto- mensola'],
        'contextNote': ('The scheme prints “Six of 6 marks (1+1+1+1+1+1)” over “Piano (di sopra) – salotto- '
                        'stanza- tappezzerie- tavolino- caminetto- mensola”, any six of the seven.')},
    # 2016 Higher B2B 1(b) "Trovate quattro parole che si riferiscono al mondo
    # della natura": "4 marks (1+1+1+1)" over six words on one line, and a
    # seventh on the next that earns nothing.
    (2016, 'hl', 'B2B', 1, 'b'): {
        'claimMax': 4, 'perOption': 1,
        'options': ['Autunno', 'sole', 'raggio', 'foglie', 'alberi', 'rape'],
        'check': ['Autunno- sole- raggio- foglie- alberi- rape', 'All’aperto 0m'],
        'contextNote': ('The scheme prints “4 marks (1+1+1+1)” over “Autunno- sole- raggio- foglie- alberi- '
                        'rape”, any four of the six, and gives no marks for “All’aperto”.')},
}


def options_card(P, S, year, level, section, item, letter, cards):
    o = READING_OPTIONS[(year, level, section, item, letter)]
    ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
    text, page = next((t, pg) for sec, it, le, t, pg in P.asks()
                      if (sec, it, le) == (section, item, letter))
    ws = it_writing.Scheme(year, level)
    ws.check(*o['options'], 'Stimolando/catturando/monitorando/osservando/apportando (2 marks each)'
             if (year, level) == (2023, 'hl') else o['options'][0], *o.get('check', []))
    assert o.get('questionTotal') or o['claimMax'] * o['perOption'] == ask.total
    language = it_all.answer_language(level, text)
    card = {
        'id': it_all.card_id(year, level, section, item, letter),
        'subjectId': 'italian', 'level': it_all.LEVEL_WORD[level], 'year': year,
        'section': it_all.CARD_SECTION[section[0]],
        'topicId': it_all.topic_for(level, section),
        'conceptId': it_all.concept_for(text),
        'questionRef': it_all.question_ref(year, level, section, item, letter),
        'questionText': text, 'tariffModel': {'kind': 'fixed'}, 'totalMarks': ask.total,
        'rows': [{'id': 'r-1', 'kind': 'anyN',
                  'verbatim': 'The answers the scheme accepts in full', 'marks': None,
                  'group': {'claimMax': o['claimMax'], 'perOption': o['perOption'],
                            'options': o['options']},
                  'contextNote': (f'{it_all.language_note(language)} ' + (
                      o['contextNote'] if 'contextNote' in o else f'The scheme prints "{o["note"]}".'))}]
        if not o.get('questionTotal') else
        # The printed total over answers the scheme does not price one by one.
        [dict({'id': f'r-{k}', 'kind': 'criterion', 'verbatim': opt, 'marks': None},
              **({'contextNote': f'{it_all.language_note(language)} {o["contextNote"]}'.strip()} if k == 1 else {}))
         for k, opt in enumerate(o['options'], start=1)],
        'notes': (f'The scheme prints the tariff as {ask.parts[0].notation!r}; the paper '
                  f'prints this ask on page {page}.'),
    }
    source = it_all.source_material(P, section, language, level, year)
    if source:
        card['sourceMaterial'] = source
    if o.get('questionTotal'):
        card['tariffModel'] = {'kind': 'questionTotal'}
    cards[:] = [c for c in cards if c['id'] != card['id']]      # replaces the generic reader's card
    cards.append(card)


# Cards whose rows the reader cannot settle, set here from the printed lines
# (each piece asserted in the scheme): the review of 20 Nov.
READING_ROWS = {
    # 2010 Ordinary prints "Two of" (or "Three of", "Four of") over its answers
    # one to a line, the tariff and split beside the LAST answer ("Light a fire
    # 12 marks (8+4)"), which the reader joins into one answer: one menu of the
    # printed lines, at the printed split.
    (2010, 'ol', 'A1', 6, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 8, 'options': ['Riding', 'Fencing', 'Wear armour', 'Archery', 'Light a fire'], 'perOptionSteps': [8, 4]},
                  'contextNote': 'The scheme prints “Two of” over these five answers, “12 marks (8+4)” beside the last.'}],
        'check': ['Two of Riding Fencing Wear armour Archery Light a fire 12 marks (8+4)']},
    (2010, 'ol', 'A1', 8, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 8, 'options': ['They shout', 'scream at him', 'take photos of him with their mobiles', 'they crowd around him', 'he would prefer that they talk to him', 'they treat him as an object', 'he is scared'], 'perOptionSteps': [8, 4]},
                  'contextNote': 'The scheme prints “Two of” over these seven answers, “12 marks (8+4)” beside the last. It also pays part marks for a shorter answer: “He prefers to talk to them” 2 marks.'}],
        'check': ['Two of They shout scream at him take photos of him with their mobiles they crowd around him he would prefer that they talk to him they treat him as an object he is scared 12 marks (8+4) (He prefers to talk to them 2 marks)']},
    (2010, 'ol', 'A2', 2, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 3, 'perOption': 7, 'options': ['Elderly people', 'Sick people', 'Children', 'Poor people', 'People who have been abandoned'], 'perOptionSteps': [7, 4, 4]},
                  'contextNote': 'The scheme prints “Three of:” over these five answers, “15 marks (7+4+4)” beside the last.'}],
        'check': ['Three of: Elderly people Sick people Children Poor people People who have been abandoned 15 marks (7+4+4)']},
    (2010, 'ol', 'A2', 5, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 3, 'options': ['social work', 'health', 'education']},
                  'contextNote': 'The scheme prints “Two of:” over “social work, health, education 6 marks (3+3)”.'}],
        'check': ['Two of: social work, health, education 6 marks (3+3)']},
    (2010, 'ol', 'A2', 6, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 3, 'options': ['Not enough time', 'Laziness', 'Lack of knowledge about voluntary work organizations'], 'perOptionSteps': [3, 2]},
                  'contextNote': 'The scheme prints “Two of” over these three answers, “5 marks (3+2)” beside the last.'}],
        'check': ['Two of Not enough time Laziness Lack of knowledge about voluntary work organizations 5 marks (3+2)']},
    (2010, 'ol', 'B1', None, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 2, 'options': ['Dynamic', 'Skilled', 'Between 18 and 35', 'Good appearance', 'Experience not necessary', 'Want to work part-time', 'Willing to work weekends']},
                  'contextNote': 'The scheme prints “Two of” over these seven answers, “4 marks (2+2)” beside the last.'}],
        'check': ['(b) Two of Dynamic Skilled Between 18 and 35 Good appearance Experience not necessary Want to work part-time Willing to work weekends 4 marks (2+2)']},
    (2010, 'ol', 'B1', None, 'c'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 3, 'perOption': 2, 'options': ['Managing a café-bar', 'For a young barista', 'Serving tables', 'Part-time Tuesday to Sunday', 'Preparing coffees', 'In the Pontida area', 'CV application by email']},
                  'contextNote': 'The scheme prints “Three of” over these seven answers, “6 marks (2+2+2)” beside the last.'}],
        'check': ['(c) Three of Managing a café-bar For a young barista Serving tables Part-time Tuesday to Sunday Preparing coffees In the Pontida area CV application by email 6 marks (2+2+2)']},
    (2010, 'ol', 'B3', None, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 3, 'perOption': 1, 'options': ['Spacious', 'Welcoming', 'Near Como', 'Surrounded with big green spaces', 'Bunk beds', 'Amenity areas', 'Swimming pool', 'Tennis courts', '750m inside the woods', 'Old']},
                  'contextNote': 'The scheme prints “Three of” over these ten answers, “3 marks (1+1+1)” beside the last.'}],
        'check': ['(a) Three of Spacious Welcoming Near Como Surrounded with big green spaces Bunk beds Amenity areas Swimming pool Tennis courts 750m inside the woods Old 3 marks (1+1+1)']},
    (2010, 'ol', 'B3', None, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 4, 'perOption': 1, 'options': ['Orienteering', 'Fossil / mushroom hunting', 'Farm visits', 'Local product tasting', 'Excursions', 'Running', 'Archery', 'Swimming', 'Tennis', 'A night in a tent']},
                  'contextNote': 'The scheme prints “Four of” over these ten answers, “4 marks (1+1+1+1)” beside the last.'}],
        'check': ['(b) Four of Orienteering Fossil / mushroom hunting Farm visits Local product tasting Excursions Running Archery Swimming Tennis A night in a tent 4 marks (1+1+1+1)']},
    (2010, 'ol', 'B3', None, 'd'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 2, 'options': ['Room and board', 'Information and educational material', 'Insurance']},
                  'contextNote': 'The scheme prints “Two of” over these three answers, “4 marks (2+2)” beside the last. It also pays part marks for a shorter answer: “Accommodation” 1 mark.'}],
        'check': ['(d) Two of Room and board Information and educational material Insurance 4 marks (2+2) (Accommodation 1 mark)']},
    (2010, 'ol', 'B3', None, 'e'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 1, 'options': ['To request a registration form', 'Check availability', 'To get information']},
                  'contextNote': 'The scheme prints “Two of:” over these three answers, “2 marks (1+1)” beside the last.'}],
        'check': ['(e) Two of: To request a registration form Check availability To get information 2 marks (1+1)']},
    (2010, 'ol', 'B5', None, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 3, 'perOption': 2, 'options': ['Three week course', 'For people aged 13-19', 'Done during holidays', 'Learn English (for two weeks)', 'Dance, drama and styling tips (in the third week)', 'Takes place in Brighton', 'For beginners and those with experience']},
                  'contextNote': 'The scheme prints “Three of” over these seven answers, “6 marks (2+2+2)” beside the last.'}],
        'check': ['(a) Three of Three week course For people aged 13-19 Done during holidays Learn English (for two weeks) Dance, drama and styling tips (in the third week) Takes place in Brighton For beginners and those with experience 6 marks (2+2+2)']},
    (2010, 'ol', 'B5', None, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 2, 'options': ['Professionals', 'Teaching experience with young people', 'Able to teach theory and practical classes']},
                  'contextNote': 'The scheme prints “Two of” over these three answers, “4 marks (2+2)” beside the last. It also pays part marks for a shorter answer: “Teaching experience” 1 mark.'}],
        'check': ['(b) Two of Professionals Teaching experience with young people Able to teach theory and practical classes 4 marks (2+2) Teaching experience (1 mark)']},
    # 2010 Ordinary B4 (d) "(i) What is the condition for entry ... (ii) How do
    # you apply ...?": "Two of:" over "(i) 30 years old or younger", "(ii) Send
    # them a C.V." and "By 15th July 2 marks (1+1)".
    (2010, 'ol', 'B4', None, 'd'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 1, 'verbatim': '(i) 30 years old or younger',
                  'contextNote': ('The scheme prints “Two of:” over “(i) 30 years old or younger”, “(ii) Send them a '
                                  'C.V.” and “By 15th July 2 marks (1+1)”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 1, 'verbatim': '(ii) Send them a C.V. By 15th July'}],
        'check': ['(d) Two of: (i) 30 years old or younger (ii) Send them a C.V. By 15th July 2 marks (1+1)']},
    # 2010 Ordinary B5 (c) "How long each lesson is / When lessons are held /
    # People in the class": one printed line each, "How long 4 hours 1 mark",
    # "When morning or afternoon 2 marks (1+1)", "People (Young people) from
    # all over Europe" over "/ Places are limited 1 mark".
    (2010, 'ol', 'B5', None, 'c'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 1, 'verbatim': 'How long — 4 hours',
                  'contextNote': ('The scheme prints “How long 4 hours 1 mark”, “When morning or afternoon 2 marks '
                                  '(1+1)” and “People (Young people) from all over Europe” over “/ Places are limited 1 '
                                  'mark”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'When — morning or afternoon'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 1,
                  'verbatim': 'People (Young people) from all over Europe / Places are limited'}],
        'check': ['How long 4 hours 1 mark When morning or afternoon 2 marks (1+1) People (Young people) from all over '
                  'Europe / Places are limited 1 mark']},
    # 2010 Higher B2A 3(a), a printed choice of three: "3. (a). Decisione 4 marks".
    (2010, 'hl', 'B2A', 3, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 4, 'verbatim': 'Decisione',
                  'contextNote': 'The scheme prints “3. (a). Decisione 4 marks”: option (iii), decisione.'}],
        'check': ['3. (a). Decisione 4 marks']},
    # 2010 Higher B2A Q5 "Looking at one of them [Antonio or Salvatore] ... Give
    # three points": "(7+7+6) 20 marks" beside "Antonio (Il Teschio)", then
    # each character's points from the passage and from the novel.
    (2010, 'hl', 'B2A', 5, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 3, 'perOption': 7, 'perOptionSteps': [7, 7, 6], 'options': [
                      'Antonio (Il Teschio) — He is the oldest of the group',
                      'Antonio (Il Teschio) — He is the leader of the group',
                      'Antonio (Il Teschio) — He is very agile',
                      'Antonio (Il Teschio) — He is big and strong, with a temper',
                      'Antonio (Il Teschio) — He demands obedience and gets angry when the others don’t agree to what he says.',
                      'Antonio (Il Teschio) — He is not very intelligent',
                      'Antonio (Il Teschio) — He is ruthless and cruel (example to be given)',
                      'Salvatore — He is Michele’s best friend.',
                      'Salvatore — He is a loner who often stays away from the “gang”.',
                      'Salvatore — He is quite clever but has no ambition of being the leader.',
                      'Salvatore — His father is powerful and wealthy',
                      'Salvatore — He betrays Michele by revealing his secret in spite of being his best friend (example to be given)']},
                  'contextNote': ('The scheme prints “Antonio (Il Teschio) (7+7+6) 20 marks” and, for each of '
                                  'Antonio and Salvatore, “Points from the passage” and “Points from the novel” (the '
                                  'last point of each). It also prints: “Marks should be given taking into '
                                  'consideration ‘in this passage’ and ‘in the rest of the novel’.”; “(At least one '
                                  'example from the novel is required.)”.')}],
        'check': ['Antonio (Il Teschio) (7+7+6) 20 marks', 'Marks should be given taking into consideration ‘in this '
                  'passage’ and ‘in the rest of the novel’. (At least one example from the novel is required.)']},
    # 2010 Higher B2B Q5 "Give three points": "5. (7+7+6) 20 marks" over points
    # from the passage and from the novel.
    (2010, 'hl', 'B2B', 5, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 3, 'perOption': 7, 'perOptionSteps': [7, 7, 6], 'options': [
                      'Points from the passage — The girl relates better to her father than her mother.',
                      'Points from the passage — This is seen in the way the girl is relaxed with him when they are in the restaurant.',
                      'Points from the passage — He is able to influence her.',
                      'Points from the passage — At times he seems to be a distant figure and she is a little in awe of him.',
                      'Points from the novel — The father appears somewhat weak in the eyes of the girl.',
                      'Points from the novel — She used to like when he took her to school.',
                      'Points from the novel — He falls short of the girl’s expectations as he does not have a strong character (unlike her mother).']},
                  'contextNote': ('The scheme prints “5. (7+7+6) 20 marks” over these points. It also prints: “Marks '
                                  'should be given taking into consideration ‘in this passage’ and ‘in the rest of the '
                                  'novel’.”; “(At least one example from the novel is required)”.')}],
        'check': ['5. (7+7+6) 20 marks', 'Marks should be given taking into consideration ‘in this passage’ and ‘in '
                  'the rest of the novel’. (At least one example from the novel is required)']},
    # 2010 Higher: answers printed in elements under one split, "(2+2)",
    # "(3+3)", "(4+4)", "(2+2+2+2)", the elements on lines of their own: one
    # row per printed element, at its term of the split.
    (2010, 'hl', 'A', 1, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'I giovani non stanno bene',
                  'contextNote': ('The scheme prints “I giovani non stanno bene (2+2+2+2) 8 marks” over “e non sanno '
                                  'la ragione.”, “Non riconoscono i loro sentimenti” and “e gli mancano i valori.”. '
                                  'It also prints: “(Breve riassunto della teoria di Galimberti 8 marks)”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'e non sanno la ragione.'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 2, 'verbatim': 'Non riconoscono i loro sentimenti'},
                 {'id': 'r-4', 'kind': 'point', 'marks': 2, 'verbatim': 'e gli mancano i valori.'}],
        'check': ['I giovani non stanno bene (2+2+2+2) 8 marks e non sanno la ragione. Non riconoscono i loro '
                  'sentimenti e gli mancano i valori. (Breve riassunto della teoria di Galimberti 8 marks)']},
    (2010, 'hl', 'A', 4, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'Che sono ignoranti',
                  'contextNote': 'The scheme prints “Che sono ignoranti (2+2) 4 marks” over “e dovrebbero verificare quello che dicono”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'e dovrebbero verificare quello che dicono'}],
        'check': ['Che sono ignoranti (2+2) 4 marks e dovrebbero verificare quello che dicono']},
    (2010, 'hl', 'A', 4, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'Sono rari gli ideali di un tempo/non esistono più gli ideali di un tempo.',
                  'contextNote': 'The scheme prints “Sono rari gli ideali di un tempo/non esistono più gli ideali di un tempo. 4 marks” over “Forse è un bene che non esistono più (2+2)”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'Forse è un bene che non esistono più'}],
        'check': ['Sono rari gli ideali di un tempo/non esistono più gli ideali di un tempo. 4 marks Forse è un bene che non esistono più (2+2)']},
    (2010, 'hl', 'B1', 1, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'Sono delusi/sono poco contenti',
                  'contextNote': 'The scheme prints “(a) Sono delusi/sono poco contenti (3 +3) 6 marks” over “pensano di aver scelto il posto sbagliato/” and “perché la città è grande, caotica e brutta, piena di traffico e rumorosa.”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'pensano di aver scelto il posto sbagliato/ perché la città è grande, caotica e brutta, piena di traffico e rumorosa.'}],
        'check': ['(a) Sono delusi/sono poco contenti (3 +3) 6 marks pensano di aver scelto il posto sbagliato/ perché la città è grande, caotica e brutta, piena di traffico e rumorosa.']},
    (2010, 'hl', 'B1', 1, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'Non vuole chiedere informazioni/comprare una cartina dell’isola',
                  'contextNote': 'The scheme prints “(b) Non vuole chiedere informazioni/comprare una cartina dell’isola 6 marks” over “Preferisce andare a caso (3 +3)”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'Preferisce andare a caso'}],
        'check': ['(b) Non vuole chiedere informazioni/comprare una cartina dell’isola 6 marks Preferisce andare a caso (3 +3)']},
    (2010, 'hl', 'B2A', 3, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'È seccato/arrabbiato',
                  'contextNote': ('The scheme prints “(b) È seccato/arrabbiato (2+2+2) 6 marks” over “perché ha paura '
                                  'di rimanere indietro/di arrivare ultimo/di perdere la gara” and “Vuole aiutare la '
                                  'sorella.”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2,
                  'verbatim': 'perché ha paura di rimanere indietro/di arrivare ultimo/di perdere la gara'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 2, 'verbatim': 'Vuole aiutare la sorella.'}],
        'check': ['(b) È seccato/arrabbiato (2+2+2) 6 marks perché ha paura di rimanere indietro/di arrivare '
                  'ultimo/di perdere la gara Vuole aiutare la sorella.']},
    (2010, 'hl', 'B2A', 4, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'Si arrabbia',
                  'contextNote': 'The scheme prints “4 (a) Si arrabbia (3+3) 6 marks” over “dà la colpa a Michele.”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'dà la colpa a Michele.'}],
        'check': ['4 (a) Si arrabbia (3+3) 6 marks dà la colpa a Michele.']},
    (2010, 'hl', 'B2B', 3, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 4, 'verbatim': 'Per parlare della religione',
                  'contextNote': 'The scheme prints “(b) Per parlare della religione ( 4+4) 8 marks” over “Per farle cambiare idea”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 4, 'verbatim': 'Per farle cambiare idea'}],
        'check': ['(b) Per parlare della religione ( 4+4) 8 marks Per farle cambiare idea']},
    (2010, 'hl', 'B2B', 4, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'È confusa/non sa cosa fare',
                  'contextNote': 'The scheme prints “4. È confusa/non sa cosa fare (3+3) 6 marks” over “Vuole restare sola/ si sente isolata”.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'Vuole restare sola/ si sente isolata'}],
        'check': ['4. È confusa/non sa cosa fare (3+3) 6 marks Vuole restare sola/ si sente isolata']},
    # 2011 Ordinary A1 Q4 "Reconstruct a typical day in Ios": seven times, each
    # priced on its own line (2, 3, 3, 3, 2, 2, 2: the three-mark lines "(2+1)"),
    # and "(Eat something 1 mark)" under the 5 pm line. One menu, each option at
    # its own printed price (a fixed card shows at most six rows); the shorter
    # answer is a partial of the 5 pm option, paid in its place, never beside it.
    (2011, 'ol', 'A1', 4, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 7, 'perOption': 3,
                            'options': ['4.pm. The day begins', '5 pm. Eat a sandwich and spend an hour at the beach',
                                        '6-9 pm Music starts and there is dancing (at Far Out)',
                                        '9 p.m. Hotel for shower and get ready to go out', '11 p.m. Dinner',
                                        '12 a.m. Disco pubs open', '8 a.m. Go back to the hotel', 'Eat something'],
                            'optionMarks': [2, 3, 3, 3, 2, 2, 2, 1],
                            'optionOf': [None, None, None, None, None, None, None, 1]},
                  'contextNote': ('The scheme prices each time on its own line, the 5 pm, 6-9 pm and 9 p.m. answers '
                                  'at “3 marks (2+1)”. It allows “Eat something” for 1 mark, in place of “5 pm. Eat a '
                                  'sandwich and spend an hour at the beach”, never beside it.')}],
        'check': ['4. 4.pm. The day begins 2 marks 5 pm. Eat a sandwich and spend an hour at the beach 3 marks (2+1) '
                  '(Eat something 1 mark) 6-9 pm Music starts and there is dancing (at Far Out) 3 marks (2+1) 9 p.m. '
                  'Hotel for shower and get ready to go out 3 marks (2+1) 11 p.m. Dinner 2 marks 12 a.m. Disco pubs '
                  'open 2 marks 8 a.m. Go back to the hotel 2 marks']},
    # 2011 Ordinary A1 Q2 "Why did Bianca and her friends decide to go to
    # Ios?": "It is a young people’s paradise 5 marks", "or", then "Two of"
    # over "You meet new people", "You stay out late", "It is paradise 5 marks
    # (3+2)": two printed routes to the 5 marks, so the printed total,
    # self-assessed, both quoted (CARD-STANDARD 5).
    (2011, 'ol', 'A1', 2, None): {
        'tariff': 'questionTotal',
        'rows': [{'id': 'r-1', 'kind': 'criterion', 'marks': None, 'verbatim': 'It is a young people’s paradise',
                  'contextNote': ('The scheme prints “It is a young people’s paradise 5 marks”, then “or”, then “Two '
                                  'of” over “You meet new people”, “You stay out late” and “It is paradise 5 marks '
                                  '(3+2)”: judge your answer against the 5 marks.')},
                 {'id': 'r-2', 'kind': 'criterion', 'marks': None, 'verbatim': 'You meet new people'},
                 {'id': 'r-3', 'kind': 'criterion', 'marks': None, 'verbatim': 'You stay out late'},
                 {'id': 'r-4', 'kind': 'criterion', 'marks': None, 'verbatim': 'It is paradise'}],
        'check': ['It is a young people’s paradise 5 marks or Two of You meet new people You stay out late It is '
                  'paradise 5 marks (3+2)']},
    # 2011 Ordinary A1 Q3 "Give full details about the age and nationality of
    # the tourists": "They are from Northern Europe, Australia, New Zealand 8
    # marks" over "and Italy (2+2+2+2)", and "They are aged between 16 and 20 3
    # marks": four places at 2 and the age at 3.
    (2011, 'ol', 'A1', 3, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'They are from Northern Europe',
                  'contextNote': ('The scheme prints “They are from Northern Europe, Australia, New Zealand 8 marks” '
                                  'over “and Italy (2+2+2+2)”, and “They are aged between 16 and 20 3 marks”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'Australia'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 2, 'verbatim': 'New Zealand'},
                 {'id': 'r-4', 'kind': 'point', 'marks': 2, 'verbatim': 'Italy'},
                 {'id': 'r-5', 'kind': 'point', 'marks': 3, 'verbatim': 'They are aged between 16 and 20'}],
        'check': ['They are from Northern Europe, Australia, New Zealand 8 marks and Italy (2+2+2+2) They are aged '
                  'between 16 and 20 3 marks']},
    # 2011 Higher B1 1(b) "Perché Sonia non può seguire la sua passione per la
    # musica lirica?": "Perché suo padre non glielo permette/non vuole/ (3+3) 6
    # marks" over "Glielo aveva proibito" and "Non era una professione per
    # ragazze di buona famiglia": two reasons, 3 marks each.
    (2011, 'hl', 'B1', 1, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'Perché suo padre non glielo permette/non vuole',
                  'contextNote': ('The scheme prints “Perché suo padre non glielo permette/non vuole/ (3+3) 6 marks” '
                                  'over “Glielo aveva proibito” and “Non era una professione per ragazze di buona '
                                  'famiglia”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3,
                  'verbatim': 'Non era una professione per ragazze di buona famiglia'}],
        'check': ['Perché suo padre non glielo permette/non vuole/ (3+3) 6 marks Glielo aveva proibito Non era una '
                  'professione per ragazze di buona famiglia']},
    # 2011 Higher B2B 4(a) "Qual è la convinzione dei francesi al processo?":
    # "Sono convinti che i giudici saranno indulgenti (3+2) 5 marks" over
    # "perché la zia è italiana": the two printed elements, 3 and 2.
    (2011, 'hl', 'B2B', 4, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3,
                  'verbatim': 'Sono convinti che i giudici saranno indulgenti',
                  'contextNote': ('The scheme prints “Sono convinti che i giudici saranno indulgenti (3+2) 5 marks” '
                                  'over “perché la zia è italiana”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'perché la zia è italiana'}],
        'check': ['Sono convinti che i giudici saranno indulgenti (3+2) 5 marks perché la zia è italiana']},
    # 2011 Higher B1 3(b) "Quali tratti della personalità di Sonia attraggono
    # Enrico?": "Two of (3+2) 5 marks" over "È passionale,estroversa e
    # teatrale", three traits on one line (the reader cut it at the comma only).
    (2011, 'hl', 'B1', 3, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 2, 'perOption': 3, 'perOptionSteps': [3, 2],
                            'options': ['È passionale', 'estroversa', 'teatrale']},
                  'contextNote': 'The scheme prints “Two of (3+2) 5 marks” over “È passionale,estroversa e teatrale”.'}],
        'check': ['(b) Two of (3+2) 5 marks È passionale,estroversa e teatrale']},
    # 2011 Higher B1 4(a) "Perché Sonia trova più facile accettare
    # l’imposizione del marito?": "Perché era innamorata (del marito) 4 marks"
    # over "Non sembrava così ostica/forzata come l’imposizione paterna" and
    # "(3 marks)": the full answer, and a shorter one at 3.
    (2011, 'hl', 'B1', 4, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 4, 'verbatim': 'Perché era innamorata (del marito)',
                  'contextNote': ('The scheme also pays part marks for a shorter answer: “Non sembrava così '
                                  'ostica/forzata come l’imposizione paterna” 3 marks.')}],
        'check': ['Perché era innamorata (del marito) 4 marks Non sembrava così ostica/forzata come l’imposizione '
                  'paterna (3 marks)']},
    # 2011 Higher A 2(b) "spiegate qual è la differenza tra Venezia e molte
    # altre città": "Molte altre città vogliono aumentare il turismo, (3+3) 6
    # marks" over "mentre Venezia deve limitarlo/" and the same answer worded
    # the other way: the two printed halves, 3 marks each.
    (2011, 'hl', 'A', 2, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3,
                  'verbatim': 'Molte altre città vogliono aumentare il turismo,',
                  'contextNote': ('The scheme prints “Molte altre città vogliono aumentare il turismo, (3+3) 6 marks” '
                                  'over “mentre Venezia deve limitarlo/” and “Venezia vuole limitare il numero di '
                                  'turisti, le altre città vogliono aumentarne il numero”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'mentre Venezia deve limitarlo'}],
        'check': ['Molte altre città vogliono aumentare il turismo, (3+3) 6 marks mentre Venezia deve limitarlo/ '
                  'Venezia vuole limitare il numero di turisti, le altre città vogliono aumentarne il numero']},
    # 2011 Higher A 4(b) "(i) due sostantivi maschili plurali (ii) due verbi
    # all'infinito": "Two of (1+1) 2 marks" over the nouns and again over the
    # verbs (ASK_TOTALS: 4 marks).
    (2011, 'hl', 'A', 4, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None,
                  'verbatim': '(i) due sostantivi maschili plurali — the answers the scheme accepts',
                  'group': {'claimMax': 2, 'perOption': 1,
                            'options': ['servizi', 'privati', 'alberghi', 'operatori', 'occhi', 'siti']},
                  'contextNote': ('The scheme prints “Two of (1+1) 2 marks” over “(i) servizi, (i) privati, '
                                  'alberghi, operatori, occhi, siti”, and again over “(ii) acquistare, accedere, '
                                  'commercializzare, aderire, arricchire, prenotare, inserirsi”.')},
                 {'id': 'r-2', 'kind': 'anyN', 'marks': None,
                  'verbatim': '(ii) due verbi all’infinito — the answers the scheme accepts',
                  'group': {'claimMax': 2, 'perOption': 1,
                            'options': ['acquistare', 'accedere', 'commercializzare', 'aderire', 'arricchire',
                                        'prenotare', 'inserirsi']}}],
        'check': ['Two of (1+1) 2 marks (i) servizi, (i) privati, alberghi, operatori, occhi, siti',
                  'Two of (1+1) 2 marks (ii) acquistare, accedere, commercializzare, aderire, arricchire, '
                  'prenotare, inserirsi']},
    # 2011 Higher B1 1(a) "Quali elementi indicano che Sonia è straniera?": "Il
    # suo aspetto fisico (un solo aspetto fisico 2 marks) (3+3) 6 marks" over
    # "Non parla bene l’italiano": two elements, 3 marks each, the shorter
    # answer printed mid-line (ASK_TOTALS: 6, not 2 + 6).
    (2011, 'hl', 'B1', 1, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'Il suo aspetto fisico',
                  'contextNote': ('The scheme also pays part marks for a shorter answer: “un solo aspetto fisico” '
                                  '2 marks. It prints “Il suo aspetto fisico (un solo aspetto fisico 2 marks) (3+3) '
                                  '6 marks” over “Non parla bene l’italiano”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'Non parla bene l’italiano'}],
        'check': ['Il suo aspetto fisico (un solo aspetto fisico 2 marks) (3+3) 6 marks Non parla bene l’italiano']},
    # 2011 Higher B2A 4(a) "Nicolosi è pregiudicato / Nicolosi non è
    # pregiudicato": "Nicolosi è pregiudicato: è fuggito o è stato ucciso (2+2)
    # 4 marks" and "Nicolosi non è pregiudicato: la sua scomparsa è 3 marks"
    # over "collegata all’uccisione di Colasberna".
    (2011, 'hl', 'B2A', 4, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'Nicolosi è pregiudicato: è fuggito',
                  'contextNote': ('The scheme prints “Nicolosi è pregiudicato: è fuggito o è stato ucciso (2+2) 4 '
                                  'marks” and “Nicolosi non è pregiudicato: la sua scomparsa è 3 marks” over '
                                  '“collegata all’uccisione di Colasberna”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'o è stato ucciso'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 3,
                  'verbatim': 'Nicolosi non è pregiudicato: la sua scomparsa è collegata all’uccisione di Colasberna'}],
        'check': ['Nicolosi è pregiudicato: è fuggito o è stato ucciso (2+2) 4 marks',
                  'Nicolosi non è pregiudicato: la sua scomparsa è 3 marks collegata all’uccisione di Colasberna']},
    # 2012 Higher A 4(b) "dite chi dovrebbe fare l'anno di pausa": "I ragazzi/ i
    # giovani che non lavorano/che sono disoccupati (3+3+3) 9 marks" over "che
    # abitano a casa con i genitori," and "i ragazzi che si sono laureati da
    # poco.": three printed elements, 3 marks each.
    (2012, 'hl', 'A', 4, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3,
                  'verbatim': 'I ragazzi/ i giovani che non lavorano/che sono disoccupati'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3, 'verbatim': 'che abitano a casa con i genitori'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 3, 'verbatim': 'i ragazzi che si sono laureati da poco.'}],
        'check': ['I ragazzi/ i giovani che non lavorano/che sono disoccupati (3+3+3) 9 marks']},
    # 2012 Higher A Q5 "the benefits ... (three points) and also give one detail
    # of how the year changed Riccardo's life": "5. 20 marks" over "Three of the
    # following (5+5+5) 15 marks" and "Benefits", then "Riccardo 5 marks" over
    # its full answer (5 marks) and four shorter ones.
    (2012, 'hl', 'A', 5, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'Benefits — the answers the scheme accepts',
                  'group': {'claimMax': 3, 'perOption': 5, 'options': [
                      'A way to enrich your life',
                      'A way to learn new cultures and an opportunity to learn languages',
                      'It looks good on a CV', 'An opportunity to reflect on life',
                      'An opportunity to make plans for the future', 'It opens up new prospects for a career',
                      'It makes you more mature/gives a greater sense of responsibility/makes you more independent',
                      'It changes young people’s perspectives on life.']},
                  'contextNote': ('The scheme prints “Three of the following (5+5+5) 15 marks” over these answers, '
                                  'under “Benefits”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 5,
                  'verbatim': 'Riccardo — He worked in a bank and now he works in Human Resources.',
                  'contextNote': ('The scheme prints this answer under “Riccardo 5 marks”. It also pays part marks '
                                  'for shorter answers: “It made him think about what he really wanted in life.” 3 '
                                  'marks; “He changed career.” 3 marks; “He works in Human Resources.” 1 mark; “He '
                                  'worked in a bank.” 1 mark.')}],
        'check': ['5. 20 marks', 'Three of the following (5+5+5) 15 marks', 'Riccardo 5 marks',
                  'He worked in a bank and now he works in Human Resources. 5 marks',
                  'It made him think about what he really wanted in life. 3 marks', 'He changed career. 3 marks',
                  'He works in Human Resources. 1 mark', 'He worked in a bank. 1 mark']},
    # 2012 Higher B1 3(a) "Com'era Jasper Gwyn considerato come scrittore?":
    # "Era molto noto/conosciuto (2+2+2) 6 marks" over "in Inghilterra" and
    # "anche all'estero.": three printed elements, 2 marks each.
    (2012, 'hl', 'B1', 3, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'Era molto noto/conosciuto'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'in Inghilterra'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 2, 'verbatim': 'anche all’estero.'}],
        'check': ['Era molto noto/conosciuto (2+2+2) 6 marks in Inghilterra anche all’estero.']},
    # 2013 Higher A 4(a) "Cosa dice il prof. Grillini e cosa hanno dimostrato i
    # risultati": "I ragazzi imparano di più/il livello di apprendimento è più
    # alto (3+2) 5 marks" over "e sono più coinvolti. (Any one answer 3 marks)"
    # and "Il tablet è più dinamico e interattivo. (2 marks)": any one of the
    # first line's answers for the 3, and the 2 for the second line.
    (2013, 'hl', 'A', 4, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 1, 'perOption': 3, 'options': [
                      'I ragazzi imparano di più', 'il livello di apprendimento è più alto', 'sono più coinvolti']},
                  'contextNote': ('The scheme prints “I ragazzi imparano di più/il livello di apprendimento è più '
                                  'alto (3+2) 5 marks” over “e sono più coinvolti. (Any one answer 3 marks)”.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'Il tablet è più dinamico e interattivo.',
                  'contextNote': 'The scheme prints “Il tablet è più dinamico e interattivo. (2 marks)”.'}],
        'check': ['I ragazzi imparano di più/il livello di apprendimento è più alto (3+2) 5 marks',
                  'e sono più coinvolti. (Any one answer 3 marks)', 'Il tablet è più dinamico e interattivo. (2 marks)']},
    # 2013 Higher B1 3(a) "Trovate le due frasi …": "Ho smesso di studiare
    # presto, (3+3) 6 marks" over "ho sempre avuto un brutto rapporto con la
    # scuola.": the two printed sentences, 3 marks each.
    (2013, 'hl', 'B1', 3, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 3, 'verbatim': 'Ho smesso di studiare presto'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 3,
                  'verbatim': 'ho sempre avuto un brutto rapporto con la scuola.'}],
        'check': ['Ho smesso di studiare presto, (3+3) 6 marks ho sempre avuto un brutto rapporto con la scuola.']},
    # 2013 Higher B2B 1(a) "Two of 6 marks" over three answers, then "or" and
    # a fourth: no split printed, so the printed total, self-assessed
    # (CARD-STANDARD section 5, tariff clarification of 20 Nov).
    (2013, 'hl', 'B2B', 1, 'a'): {
        'tariff': 'questionTotal',
        'rows': [{'id': 'r-1', 'kind': 'criterion', 'marks': None, 'verbatim': 'Il formaggio era fatto di plastica',
                  'contextNote': ('The scheme prints “Two of 6 marks” over the first three answers, then “or” over '
                                  '“Il cibo non è più genuino,sano o fresco.”, and does not say what one answer is '
                                  'worth: judge your answer against the total.')},
                 {'id': 'r-2', 'kind': 'criterion', 'marks': None, 'verbatim': 'il burro era fatto di candele'},
                 {'id': 'r-3', 'kind': 'criterion', 'marks': None, 'verbatim': 'il pesce era vecchio burro il pesce'},
                 {'id': 'r-4', 'kind': 'criterion', 'marks': None, 'verbatim': 'Il cibo non è più genuino,sano o fresco.'}],
        'check': ['1. (a) Two of 6 marks',
                  'il pesce era vecchio burro il pesce or Il cibo non è più genuino,sano o fresco.']},
    # 2014 Ordinary B1 2(b) "3 marks (2+1)" over "(i) 4 or 5 hours a day,", the
    # shorter answer "(Part time/4-5 hours 1 mark)", and "(ii) Working a seven
    # day rota with time off in lieu": two pieces, 2 and 1.
    (2014, 'ol', 'B1', 2, 'b'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': '(i) 4 or 5 hours a day',
                  'contextNote': 'The scheme also pays part marks for a shorter answer: “Part time/4-5 hours” 1 mark.'},
                 {'id': 'r-2', 'kind': 'point', 'marks': 1,
                  'verbatim': '(ii) Working a seven day rota with time off in lieu'}],
        'check': ['(b) 3 marks (2+1)', '(Part time/4-5 hours 1 mark)']},
    # 2014 Higher A Q5 "Four points are required 20 marks (5+5+5+5)" over "Any
    # of the following points should be taken into consideration." and six
    # points numbered "1)" to "6)", then "Partial answer 3 marks". The
    # instruction and the partial-answer line are quoted, not offered; the
    # list's numbers are its markers, as a bullet is.
    (2014, 'hl', 'A', 5, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None, 'verbatim': 'The answers the scheme accepts in full',
                  'group': {'claimMax': 4, 'perOption': 5, 'options': [
                      'It is totally based on the Internet',
                      'You don’t have to commit to one specific period of time/ you can do it whenever you are '
                      'off/ available/ free',
                      'You can check the projects on the calendar of activities on line',
                      'You pick the activity that suits you',
                      'You can do it by the hour',
                      'You don’t have to commit to a specific project']},
                  'contextNote': ('The scheme prints “Four points are required” and “Any of the following points '
                                  'should be taken into consideration.”, and, under its six points, “Partial '
                                  'answer 3 marks”.')}],
        'check': ['Four points are required 20 marks (5+5+5+5)',
                  'Any of the following points should be taken into consideration.', 'Partial answer 3 marks']},
    # 2015 Ordinary B4(a): the paper's table asks for the paragraph that
    # mentions each of five items, and the scheme answers "2, 3, 1, 7, 5 8
    # marks (2+2+2+1+1)", one number per item in the table's order. The items
    # are printed in the table (as text the PDF's text layer does not carry):
    # each row names its item in its note.
    (2015, 'ol', 'B4', None, 'a'): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': '2',
                  'contextNote': ('The scheme prints “2, 3, 1, 7, 5 8 marks (2+2+2+1+1)”: the paragraph for each '
                                  'item in the paper’s table, in its order, 2 marks each for the first three and 1 '
                                  'mark each for the last two. This row: Swimming suits.')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': '3', 'contextNote': 'Sunglasses.'},
                 {'id': 'r-3', 'kind': 'point', 'marks': 2, 'verbatim': '1', 'contextNote': 'Camera.'},
                 {'id': 'r-4', 'kind': 'point', 'marks': 1, 'verbatim': '7', 'contextNote': 'Sun cream.'},
                 {'id': 'r-5', 'kind': 'point', 'marks': 1, 'verbatim': '5', 'contextNote': 'Hat.'}],
        'check': ['2, 3, 1, 7, 5 8 marks (2+2+2+1+1)']},
    # 2015 Higher A Q5 "Any four of 20 marks (5+5+5+5)": the scheme prints its
    # points under two headings, "Librerie da spiaggia" and (after a page
    # break) "Libri in soccorso", and the paper heads two of its four answer
    # lines with each. The paper prints the headings on the answer lines, not
    # in the question, so the reader could not confirm them, and welded the
    # second onto the answer above it.
    (2015, 'hl', 'A', 5, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None,
                  'verbatim': 'Librerie da spiaggia — the answers the scheme accepts',
                  'group': {'claimMax': 2, 'perOption': 5, 'options': [
                      'This project was founded in 2013 in an experimental manner',
                      'It became more and more widespread, 20 at the beginning, 50 last year and they expect to '
                      'be 100 in 2015',
                      'The project started in Campania but will now be in Ravenna, Tuscany and Sicily in the area '
                      'of Siracusa',
                      'The project is run by volunteers and the “librerie” are self-managed',
                      'This project is expected to run for 10 years',
                      'This project will include book launches, meetings with the writers',
                      'The network of the librerie da spiaggia will be advertised on the Legambiente Blu Guide',
                      'Tourist won’t need to pack books in their case as they’ll be able to find books in the '
                      '“librerie da spiaggia”/ Tourists can borrow books anonymously and for free, they can read '
                      'those books while they are at the beach and they can bring them back when they are '
                      'leaving']},
                  'contextNote': ('The scheme prints these answers under the heading “Librerie da spiaggia”, and '
                                  'the paper heads two of its four answer lines with it. The scheme also pays '
                                  'part marks for a shorter answer: “The service is free of charge” 2 marks.')},
                 {'id': 'r-2', 'kind': 'anyN', 'marks': None,
                  'verbatim': 'Libri in soccorso — the answers the scheme accepts',
                  'group': {'claimMax': 2, 'perOption': 5, 'options': [
                      'Pupils of primary schools and middle school have donated books to the cardiology ward and '
                      'the paediatrics ward/hospital',
                      'At the moment there are 21 libri in soccorso but they are hoping that this project can get '
                      'bigger and bigger',
                      'This project makes the patients’ stay in the hospital more pleasant',
                      'With this project students regained confidence in the institutions']},
                  'contextNote': ('The scheme prints these answers under the heading “Libri in soccorso”, and the '
                                  'paper heads two of its four answer lines with it. The scheme also pays part '
                                  'marks for a shorter answer: “It’s a project Pasquale C cares a lot for” 3 '
                                  'marks; “Hospitals are getting involved” 3 marks.')}],
        'check': ['5. Any four of 20 marks (5+5+5+5)', 'Librerie da spiaggia', 'Libri in soccorso',
                  'The service is free of charge 2 marks', 'It’s a project Pasquale C cares a lot for 3marks',
                  'Hospitals are getting involved 3 marks']},
    # 2025 Ordinary A2 Q5 "5 marks (5x1) (Any five of eight elements)" over
    # one printed sentence: the scheme does not list the eight elements, so
    # the five marks are judged against the sentence.
    (2025, 'ol', 'A2', 5, None): {
        'tariff': 'questionTotal',
        'rows': [{'id': 'r-1', 'kind': 'criterion', 'marks': None,
                  'verbatim': ('To facilitate inclusive and accessible walking/in nature (events)so that the '
                               'disabled can walk and enjoy nature without (the necessity of) a guide'),
                  'contextNote': ('The scheme prints “5 marks (5x1)” and “(Any five of eight elements)”: '
                                  'one mark for each element of this answer you give, up to five. It does '
                                  'not list the eight elements: judge your answer against the 5 marks.')}],
        'check': ['5 marks (5x1)', '(Any five of eight elements)']},
    # 2019 Ordinary A2 Q4 "10 marks (5+5)": one answer for families, one for
    # shops ("The following answers can only be used for one category").
    (2019, 'ol', 'A2', 4, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'anyN', 'marks': None,
                  'verbatim': 'Families — the answers the scheme accepts',
                  'group': {'claimMax': 1, 'perOption': 5, 'options': [
                      'To save money [3] on their shopping [2]', 'To reduce their waste [2] charges [2]',
                      'To carry out their civic duty', '*To educate family members']},
                  'contextNote': ('The scheme prints these answers under “Families:”, and “*Educate can only '
                                  'be used once”. It also pays part marks for a shorter answer: “To help the '
                                  'environment” 3 marks; “To work with the community” 1 mark; “To make a '
                                  'difference” 1 mark; “Promotion” 1 mark; “Education” 1 mark. The scheme '
                                  'prints: “The following '
                                  'answers can only be used for one category”.')},
                 {'id': 'r-2', 'kind': 'anyN', 'marks': None,
                  'verbatim': 'Shops — the answers the scheme accepts',
                  'group': {'claimMax': 1, 'perOption': 5, 'options': [
                      'To increase their customers numbers / To be seen as being more environmentally friendly',
                      '*To educate the community']},
                  'contextNote': 'The scheme prints these answers under “Shops:”.'}],
        'check': ['Families: To save money', 'Shops: To increase', '*Educate can only be used once',
                  'The following answers can only be used for one category', '(To help the environment 3 marks)',
                  '(To work with the community 1 mark)', '(To make a difference 1 mark)', '(Promotion 1 mark)',
                  '(Education 1 mark)']},
    # 2016 Ordinary B1 Q4 prices each detail "2 marks (1+1)", and its one
    # shorter answer "(They are of a part-time nature 1 mark)* only if not
    # mentioned above" is offered once, on the first detail, so it counts once.
    (2016, 'ol', 'B1', 4, None): {
        'tariff': 'fixed',
        'rows': [{'id': 'r-1', 'kind': 'point', 'marks': 2, 'verbatim': 'You work four hours a day',
                  'contextNote': ('The scheme also pays part marks for a shorter answer: “They are of a '
                                  'part-time nature” 1 mark (“* only if not mentioned above”).')},
                 {'id': 'r-2', 'kind': 'point', 'marks': 2, 'verbatim': 'You work three days a week',
                  'contextNote': ('The shorter answer “They are of a part-time nature” counts once, on the '
                                  'first detail.')}],
        'check': ['(They are of a part-time nature 1 mark)* only if not mentioned above']},
}

# A note the reader cannot quote whole: (card id, the text it wrote, the
# printed text), each printed piece asserted in the scheme.
NOTE_FIXES = {
    # 2011 Ordinary B2 (c): two shorter answers printed in one bracket.
    'it-2011-ol-b2-c': (r'The scheme also pays part marks for a shorter answer: “Visit to Rovinj 1 mark , visit to '
                        r'Pirac” 1 mark\.',
                        'The scheme also pays part marks for shorter answers: “Visit to Rovinj” 1 mark; “visit to '
                        'Pirac” 1 mark (printed “(Visit to Rovinj 1 mark , visit to Pirac 1 mark)”).',
                        ['(Visit to Rovinj 1 mark , visit to Pirac 1 mark)']),
    # 2017 Higher B1 Q5: shorter answers priced for a 7-mark or a 6-mark point.
    'it-2017-hl-b1-5': (r'The scheme also pays part marks for a shorter answer: .*?(?= The scheme prints:)',
                        'The scheme prints for shorter answers: “He has not been very thorough in his search for '
                        'his missing mother 5m (*7m full answer) or 4m (*6m full answer)”; “His mother left him '
                        'without telling him where she was going 3m (*7m full answer) or 2m (*6m full answer)”; '
                        '“He speaks in a negative tone about her 3m (7m full answer) or 2m (*6m full ( answer)”.',
                        ['He has not been very thorough in his search for his missing mother 5m (*7m full answer) '
                         'or 4m (*6m full answer)', 'His mother left him without telling him where she was going 3m '
                         '(*7m full answer) or 2m (*6m full answer)', 'He speaks in a negative tone about her 3m (7m '
                         'full answer) or 2m (*6m full ( answer)']),
    # 2017 Ordinary B2 Q4: the condition runs on to the next printed line.
    'it-2017-ol-b2-4': (r'The scheme also prints: “\(The answers .*?”\.',
                        'The scheme also prints: “(The answers “For six months after purchase” or “In the next six '
                        'months” will only be acceptable as an answer in Question 4. if not used already as an '
                        'answer in Question 3)”.',
                        ['will only be acceptable as an answer in Question 4. if not used already as an answer in '
                         'Question 3)']),
}


def _reading_rows(year, level, reading):
    import re as _re
    for (y, lvl, section, item, letter), o in READING_ROWS.items():
        if (y, lvl) != (year, level):
            continue
        cid = it_all.card_id(year, level, section, item, letter)
        card = next(c for c in reading if c['id'] == cid)
        ws = it_writing.Scheme(year, level)
        ws.check(*o['check'], *[x.split(' — ')[-1] for r in o['rows'] for x in (r.get('group') or {}).get('options', [])])
        # A row may run across a tariff printed mid-answer, as the build traces
        # it (2011 Higher B2A 4(a) "... la sua scomparsa è 3 marks" over
        # "collegata all’uccisione di Colasberna").
        no_tariff = ' '.join(_re.sub(r'\s\d{1,2}\s*marks?\b', ' ', ws.flat).split())
        for r in o['rows']:
            if r['kind'] != 'anyN':
                p = it_writing.flat(r['verbatim'].split(' — ')[-1])
                assert p in ws.flat or p in no_tariff, f'{cid}: {p!r} is not in the scheme'
        rows = [dict(r) for r in o['rows']]
        language = it_all.answer_language(level, card['questionText'])
        rows[0]['contextNote'] = f"{it_all.language_note(language)} {rows[0].get('contextNote', '')}".strip()
        card['rows'], card['tariffModel'] = rows, {'kind': o['tariff']}


# A shorter answer printed with a condition on the line under it, which the
# reader joined into ONE OPTION, so it read as a full answer: the option goes,
# and the note quotes it with its condition, as the reader quotes a starred one.
OPTION_TO_NOTE = {
    # 2016 Ordinary B1 3(b): "(Flexible /enthusiastic/motivated 1 mark)" over
    # "but only if it is the only answer given out of four possibilities )".
    'it-2016-ol-b1-3-b': (
        '(Flexible /enthusiastic/motivated 1 mark) but only if it is the only answer given out of four '
        'possibilities )',
        '“Be available to go on business trips” 1 mark.',
        '“Be available to go on business trips” 1 mark; “Flexible /enthusiastic/motivated” 1 mark. The scheme '
        'adds to the shorter answer “Flexible /enthusiastic/motivated”: “but only if it is the only answer given '
        'out of four possibilities )”.',
        ['(Flexible /enthusiastic/motivated 1 mark)', 'but only if it is the only answer given out of four '
         'possibilities )']),
}


# An answer the scheme prints only inside the examiner's note under the ask,
# with the condition on it: the answer becomes an option and the note quotes
# the sentence as printed. 2017 Ordinary B2 Q3 prints "The answer “You must use
# the coupon during January/ February /March /April will only be acceptable as
# an" / "answer in Question 3 if not used as an answer in Question 4."
NOTE_TO_OPTION = {
    'it-2017-ol-b2-3': (
        'You must use the coupon during January/ February /March /April',
        'The scheme also prints: “The answer “You must use the coupon during January/ February /March /April '
        'will only be acceptable as an answer in Question 3 if not used as an answer in Question 4.”.',
        ['The answer “You must use the coupon during January/ February /March /April will only be acceptable as an',
         'answer in Question 3 if not used as an answer in Question 4.']),
}


# Answers that run across a split AND a tariff printed in the middle of them:
# 2010-2013 Higher set "(3+2) 5 marks" at the end of an answer's first line
# ("... per tre volte ha navigato (3+2) 5 marks" over "troppo al largo/naviga
# su Internet."). The build traces an answer across a printed tariff or across
# a printed split, never both, so the split stays where the SEC printed it, as
# live cards keep one (it-2022-hl-a-2-b "... positivo/ (3+2) è un vantaggio"),
# and only the tariff comes out. (card id, the words before it, the split.)
SPLIT_KEPT = [
    ('it-2012-hl-b1-2', 'una lunga lista di cinquantadue ', '(3+3)'),
    ('it-2012-hl-lb1-1', 'and helped organise a ', '(2+2)'),
    ('it-2013-hl-a-2-a', 'per gli studenti/i genitori/la famiglia/ ', '(4+1)'),
    ('it-2013-hl-a-4-b', 'per tre volte ha navigato ', '(3+2)'),
    ('it-2013-hl-b1-4-a', 'conoscenze, ma un maggior ', '(3+2)'),
    # 2013 Ordinary prints the tariff first, "(b) He gets together with people
    # from his own 4 marks (3+1)" over "country (Sri Lankans)": the same.
    ('it-2013-ol-a1-2-b', 'with people from his own ', '(3+1)'),
]


# Words of the Irish column the text layer set inside an English question,
# each on a line of its own (2012 Higher B2B Q5 "Basing your answers both on
# this passage and" / "gcaoi" / "the novel as a whole ..."): the lines are
# dropped, each asserted to be printed in the Irish column (left of the page's
# midline) of the question's page.
QUESTION_FIXES = {
    'it-2012-hl-b2b-5': ['gcaoi', 'don'],
}


def _question_fixes(P, cards, year, level):
    for cid, words in QUESTION_FIXES.items():
        if not cid.startswith(f'it-{year}-{level}-'):
            continue
        card = next(c for c in cards if c['id'] == cid)
        lines = card['questionText'].split('\n')
        assert all(lines.count(w) == 1 for w in words), (cid, words)
        page = next(pg for sec, it, le, _t, pg in P.asks()
                    if it_all.card_id(year, level, sec, it, le) == cid)
        with IP.pymupdf.open(P.path) as doc:
            pg = doc[page - 1]
            irish = {w for x0, _y0, _x1, _y1, w, *_ in IP.page_words(P.path, page - 1, pg)
                     if x0 < pg.rect.width * 0.47}
        assert all(w in irish for w in words), (cid, [w for w in words if w not in irish])
        card['questionText'] = '\n'.join(l for l in lines if l not in words)


# Fixes to a card the generic reader builds, 2010-2011 (each printed line
# asserted in the scheme or on the page):
# - 'group': the summary question's tariff the reader misread, as printed:
#   2011 Higher B2A Q5 "5. (8+4+4+4) 20 marks" (four points, the first worth
#   8: perOptionSteps), B2B Q5 "5. (5 x 4) 20 marks" under the paper's "Give
#   four points".
# - 'option_tail': an examiner's sentence the reader welded onto the last
#   option (2011 Higher A Q5 "No more than three points can be made from Why
#   or From Whom to make a total of four points"): out of the option, quoted.
# - 'english_column': a question whose Irish and English columns the row
#   reader welds (2011 Higher B1 Q5, B2B Q5): the English column's words, from
#   its own "5." to "(50 words approx.)", line by line as printed.
# - 'drop_lines': answer-line labels the paper prints under the question
#   ("(i)", "(iii)" beside the answer lines of 2011 Higher A 4(a)).
CARD_FIXES = {
    # 2010 Ordinary B2: the topics are set beside their Irish twins, which the
    # row reader welds; each is the English column's own words (x past the
    # page's middle), and the instruction is the paper's own.
    'it-2010-ol-b2-a-match': {'match_topics': {
        'a': 'Choosing fresh products', 'b': 'Using paper that can be recycled',
        'c': 'Choosing drinks on tap rather than drinks in cans', 'd': 'Buying family-sized packaging'},
        'question': ('Which of the above points refer to the following topics? Indicate your answer by writing the '
                     'correct number in the space provided.')},
    'it-2010-ol-b2-e-match': {'match_topics': {
        'e': 'Choosing green products', 'f': 'Drinking tap water',
        'g': 'Choosing products with the smallest amount of packaging', 'h': 'Bringing a bag with you when shopping'},
        'question': ('Which of the above points refer to the following topics? Indicate your answer by writing the '
                     'correct number in the space provided.')},
    'it-2010-hl-b1-5': {'drop_options': ['the following points']},
    'it-2010-hl-a-5': {'option_head': 'Four of the following'},
    'it-2010-hl-a-1-b': {'drop_lines': ['(i)']},
    'it-2010-hl-b1-2-a': {'stem': 'Trovate le parole ed espressioni nella seconda sezione che indicano che',
                          'note': ('The scheme prints “2. One of (a), (b) and (c) (2+1+1) 4 marks” over the '
                                   'answers to (a), (b) and (c), one line each.',
                                   ['2. One of (a), (b) and (c) (2+1+1) 4 marks'])},
    'it-2010-hl-b1-2-b': {'stem': 'Trovate le parole ed espressioni nella seconda sezione che indicano che',
                          'note': ('The scheme prints “2. One of (a), (b) and (c) (2+1+1) 4 marks” over the '
                                   'answers to (a), (b) and (c), one line each.',
                                   ['2. One of (a), (b) and (c) (2+1+1) 4 marks'])},
    'it-2010-hl-b1-2-c': {'stem': 'Trovate le parole ed espressioni nella seconda sezione che indicano che',
                          'note': ('The scheme prints “2. One of (a), (b) and (c) (2+1+1) 4 marks” over the '
                                   'answers to (a), (b) and (c), one line each.',
                                   ['2. One of (a), (b) and (c) (2+1+1) 4 marks'])},
    # 2011 Ordinary B3 (a): seven topics in the paper's table, each to be given
    # the number of the advice it refers to; the scheme prints "The numbers in
    # the table are in the following order: 7 marks (7x1)" over "4, 1, 3, 2, 8,
    # 6, 7". One menu of the seven pairs, a mark each (a fixed card shows at
    # most six rows), as the Ordinary sequence task is carded.
    'it-2011-ol-b3-a': {'table': {
        'check': 'The numbers in the table are in the following order: 7 marks (7x1) 4, 1, 3, 2, 8, 6, 7',
        'items': ['Clothing swap', 'Writing down your expenses', 'Saving coins', 'Setting shopping limits',
                  'Keeping receipts of items bought', 'Using libraries', 'Avoiding buying disposable goods'],
        'numbers': ['4', '1', '3', '2', '8', '6', '7'], 'perItem': 1}},
    'it-2011-hl-b1-5': {'english_column': True, 'drop_options': ['the following points'],
                        'group': {'claimMax': 3, 'perOption': 7, 'perOptionSteps': [7, 7, 6],
                                  'check': '5. Any three of the following points (7+7+6) 20 marks'}},
    'it-2011-hl-a-5': {'option_tail': ('No more than three points can be made from Why or From Whom to make a '
                                       'total of four points')},
    'it-2011-hl-a-4-a': {'drop_lines': ['(i)', '(iii)']},
    # the section hint printed right-aligned under the question, which the row reader drops
    'it-2011-hl-a-2-b': {'append_line': '(seconda sezione)'},
    'it-2011-hl-b2a-5': {'group': {'claimMax': 4, 'perOption': 8, 'perOptionSteps': [8, 4, 4, 4],
                                   'check': '5. (8+4+4+4) 20 marks'}},
    'it-2011-hl-b2b-5': {'english_column': True,
                         'group': {'claimMax': 4, 'perOption': 5, 'check': '5. (5 x 4) 20 marks'}},
}


def _english_q5(path, page):
    """The English column of a Q5 printed beside its Irish twin, line by line."""
    with IP.pymupdf.open(path) as doc:
        pg = doc[page - 1]
        words = IP.page_words(path, page - 1, pg)
        mark = [w for w in words if w[4] == '5.' and w[0] > pg.rect.width / 3]
        assert len(mark) == 1, (path, page, mark)
        x, y = mark[0][0] - 2, mark[0][1] - 2
        lines = {}
        for w in words:
            if w[0] >= x and w[1] >= y:
                lines.setdefault(round(w[3]), []).append(w)
    out = []
    for key in sorted(lines):
        text = ' '.join(w[4] for w in sorted(lines[key], key=lambda w: w[0]))
        out.append(re.sub(r'^5\.\s*', '', text))
        if text.endswith('approx.)'):
            return [l for l in out if l]
    raise AssertionError((path, page, 'no "approx.)" line'))


# 2010-2011 Ordinary print some reading pieces on the same page as their
# questions (2010 A2, B1, B2, B6; 2011 B5), so the paper reader finds no
# stimulus page for them: their cards open the question page, which prints the
# piece. Only these sittings; every later paper sets each piece on a page of
# its own.
SAME_PAGE_SOURCE = {(2010, 'ol'), (2011, 'ol')}


def _same_page_sources(P, cards, year, level):
    if (year, level) not in SAME_PAGE_SOURCE:
        return
    for c in cards:
        sec = c['id'].split('-')[3]
        token = sec.upper()
        if c.get('sourceMaterial') or not re.fullmatch(r'[AB]\d', token) or P.source_pages.get(token):
            continue
        pages = P.pages.get(token)
        assert pages, (c['id'], token)
        saved = P.source_pages.get(token)
        P.source_pages[token] = pages[:1]
        try:
            c['sourceMaterial'] = it_all.source_material(
                P, token, it_all.answer_language(level, c['questionText']), level, year)
        finally:
            P.source_pages[token] = saved


def _card_fixes(P, cards, year, level):
    ws = None
    for cid, o in CARD_FIXES.items():
        if not cid.startswith(f'it-{year}-{level}-'):
            continue
        ws = ws or it_writing.Scheme(year, level)
        card = next(c for c in cards if c['id'] == cid)
        row = card['rows'][0]
        if 'group' in o:
            g = dict(o['group'])
            ws.check(g.pop('check'))
            row['group'].update(g)
            steps = g.get('perOptionSteps') or [g['perOption']] * g['claimMax']
            assert sum(steps) == card['totalMarks'], (cid, steps, card['totalMarks'])
        if 'note' in o:
            text, pieces = o['note']
            ws.check(*pieces)
            old = re.sub(r' ?The scheme prints these answers under the heading “[^”]*”\.', '', row.get('contextNote', ''))
            row['contextNote'] = f"{old} {text}".strip()
        if 'stem' in o:
            # the lead the paper prints over the lettered asks ("2. Trovate le
            # parole ed espressioni nella seconda sezione che indicano che",
            # 2010 Higher B1), asserted on the ask's page
            page = next(pg for sec, it, le, _t, pg in P.asks()
                        if it_all.card_id(year, level, sec, it, le) == cid)
            with IP.pymupdf.open(P.path) as doc:
                assert o['stem'] in ' '.join(doc[page - 1].get_text().split()), (cid, o['stem'])
            card['stem'] = o['stem']
        if 'option_head' in o:
            # the directive printed before the first answer on its line ("Four
            # of the following There are young people ...", 2010 Higher A Q5)
            head = o['option_head']
            ws.check(head)
            first = row['group']['options'][0]
            assert first.startswith(head + ' '), (cid, first)
            row['group']['options'][0] = first[len(head) + 1:]
            row['contextNote'] = f"{row.get('contextNote', '')} The scheme prints “{head}”.".strip()
        if 'drop_options' in o:
            # words of the question's head line the reader took for an option
            # ("5. Any three of the following points"), each asserted printed
            for opt in o['drop_options']:
                ws.check(opt)
                assert opt in row['group']['options'], (cid, opt)
                row['group']['options'].remove(opt)
        if 'option_tail' in o:
            tail = o['option_tail']
            ws.check(tail)
            hits = [k for k, opt in enumerate(row['group']['options']) if opt.endswith(' ' + tail)]
            assert len(hits) == 1, (cid, row['group']['options'])
            opt = row['group']['options'][hits[0]]
            row['group']['options'][hits[0]] = opt[:-len(tail)].rstrip()
            row['contextNote'] = f"{row.get('contextNote', '')} The scheme also prints: “{tail}”.".strip()
        if o.get('english_column'):
            page = next(pg for sec, it, le, _t, pg in P.asks()
                        if it_all.card_id(year, level, sec, it, le) == cid)
            card['questionText'] = '\n'.join(_english_q5(P.path, page))
        if 'table' in o:
            # One row per topic, "<the paper's topic> — <the scheme's number>"
            # (the build checks what follows the dash), in two cards of at most
            # four where the topics pass the six-row cap: the second card is
            # "<id>-2" on the same ask (CARD-STANDARD 5: each item has its own mark).
            t = o['table']
            ws.check(t['check'])
            assert t['check'].endswith(', '.join(t['numbers'])), cid
            lines = card['questionText'].split('\n')
            assert all(lines.count(item) == 1 for item in t['items']), (cid, lines)
            assert len(t['items']) * t['perItem'] == card['totalMarks'], cid
            lang = row.get('contextNote', '').split(' The scheme prints these answers under')[0]
            pairs = list(zip(t['items'], t['numbers']))
            half = (len(pairs) + 1) // 2 if len(pairs) > 6 else len(pairs)
            chunks = [pairs[k:k + half] for k in range(0, len(pairs), half)]
            base = dict(card)
            for k, chunk in enumerate(chunks):
                c2 = card if k == 0 else dict(base, id=f'{cid}-{k + 1}', conceptId=f"{base['conceptId']}-{k + 1}")
                c2['tariffModel'] = {'kind': 'fixed'}
                if len(chunks) > 1:
                    # each half its own citation, as the build keeps one card a
                    # reference; reconcile reads both as the ask (annotation dash)
                    first = sum(len(x) for x in chunks[:k]) + 1
                    c2['questionRef'] = f"{base['questionRef']} — topics {first}–{first + len(chunk) - 1}"
                c2['totalMarks'] = t['perItem'] * len(chunk)
                c2['rows'] = [{'id': f'r-{n}', 'kind': 'point', 'verbatim': f'{i} — {num}', 'marks': t['perItem']}
                              for n, (i, num) in enumerate(chunk, start=1)]
                c2['rows'][0]['contextNote'] = (
                    f'{lang} Each topic is matched to the number of the printed advice it refers to, on the page '
                    f'this card opens. The examination prints {len(pairs)} topics; this card takes {len(chunk)} of '
                    f'them. The scheme prints “{t["check"]}”.').strip()
                if k:
                    cards.append(c2)
        if 'match_topics' in o:
            sec = cid.split('-')[3].upper()
            page = P.pages.get(sec, [None])[0]
            with IP.pymupdf.open(P.path) as doc:
                pg = doc[page - 1]
                words = IP.page_words(P.path, page - 1, pg)
                right = ' '.join(w[4] for w in sorted(words, key=lambda w: (round(w[3]), w[0]))
                                 if w[0] > pg.rect.width * 0.55 and not re.fullmatch(r'\([a-h]\)|_+', w[4]))
                whole = ' '.join(pg.get_text().split())
            for row in card['rows']:
                m = re.match(r'^\(([a-h])\) .* — (\S+)$', row['verbatim'])
                topic = o['match_topics'][m.group(1)]
                assert topic in right, (cid, topic)
                row['verbatim'] = f'({m.group(1)}) {topic} — {m.group(2)}'
            if o.get('question'):
                assert o['question'] in whole, (cid, o['question'])
                card['questionText'] = o['question']
        if 'append_line' in o:
            page = next(pg for sec, it, le, _t, pg in P.asks()
                        if it_all.card_id(year, level, sec, it, le) == cid)
            with IP.pymupdf.open(P.path) as doc:
                text = ' '.join(doc[page - 1].get_text().split())
            last = card['questionText'].split('\n')[-1]
            assert f"{last} {o['append_line']}" in text and o['append_line'] not in card['questionText'], (cid, last)
            card['questionText'] = f"{card['questionText']}\n{o['append_line']}"
        if 'drop_lines' in o:
            lines = card['questionText'].split('\n')
            assert all(lines.count(w) == 1 for w in o['drop_lines']), (cid, lines)
            card['questionText'] = '\n'.join(l for l in lines if l not in o['drop_lines'])


# Coordinator ruling 2 (29 Nov 2026): a note the scheme prints for a whole
# question, which the reader never carried onto the card, is quoted on every
# card of that question as scheme guidance after the reveal (CARD-STANDARD
# 10f: the first row's contextNote), in the scheme's own words, adding no mark.
# Found by a sweep of every Italian sitting 2010-2026 (each scheme line of the
# listening and reading sections checked against its sitting's cards); each
# note asserted printed. Section-wide preambles ("Evidence is needed that
# candidates have understood the text ...") are not question notes and are not
# carried here. {card id: [printed note, ...]}
_REFER_NOVEL = 'The candidate must refer both to the passage and to the novel as a whole.'
_REFER_TEXT = 'The candidate must refer both to the passage and to the text as a whole.'
_B_SCALE = ('its key reads “B-scale / C- scale (four categories)”: “response of no substantial merit (no credit)”, '
            '“response with some merit (low partial credit)”, “almost correct response (high partial credit)”, '
            '“correct response (full credit)”; and “An asterisk * indicates elements required.”')
_B_SCALE_PIECES = ['B-scale / C- scale (four categories)', 'response of no substantial merit (no credit)',
                   'response with some merit (low partial credit)', 'almost correct response (high partial credit)',
                   'correct response (full credit)', 'An asterisk * indicates elements required.']
_EN_2025 = ['If whole point / whole question answered in Italian: mark according to the Marking Scheme, then deduct 50% '
            'of marks gained.']
_EN_2026 = ['If whole point/whole question answered in Italian: Mark according to the Marking Scheme, then deduct 50% of '
            'marks gained.']
SCHEME_NOTES = {
    'it-2012-hl-b2a-5': ['The candidate must refer both to the passage and the novel as a whole.'],
    'it-2012-hl-b2b-5': ['The candidate must refer both to the passage and the novel as a whole.'],
    'it-2013-hl-b2a-5': [_REFER_NOVEL],
    'it-2013-hl-b2b-5': ['The candidate must refer both to the passage and to the book as a whole and reference must be '
                         'made to at least one other story.'],
    'it-2014-hl-b2a-5': [_REFER_NOVEL],
    'it-2014-hl-b2b-5': [_REFER_TEXT],
    'it-2015-hl-b2a-5': [_REFER_NOVEL],
    'it-2015-hl-b2b-5': [_REFER_TEXT],
    'it-2016-hl-b2a-5': [_REFER_NOVEL],
    'it-2016-hl-b2b-5': ['The candidate must refer both to the passage and to the text as a whole'],
    'it-2017-hl-b2a-5': [_REFER_NOVEL],
    'it-2017-hl-b2b-5': ['Candidates must refer both to the passage and to the text as a whole'],
    'it-2021-ol-b1-1-a': ['The answer ‘She provides (online) books and resources’ can only be awarded marks once, either in '
                          'part (a) or part (b).'],
    'it-2021-ol-b1-1-b': ['The answer ‘She provides (online) books and resources’ can only be awarded marks once, either in '
                          'part (a) or part (b).'],
    'it-2021-ol-b2-3': ['The answer ‘It is a good experience’/ ‘It has many positive features’ can only be awarded a mark '
                        'if it is the only answer given.'],
    'it-2021-ol-b3-1-a': ['The answer ‘They have a group of good teachers’ can only be awarded a mark if it is the only '
                          'answer given referring their teachers)'],
    'it-2024-ol-a1-1': ['All candidates awarded the 3+3+3 as per the marking scheme due to a spelling error in the name in '
                        'the text.'],
    'it-2024-ol-a2-1-a': ['These last two lesser answers will be awarded marks if they are the only answers given'],
    'it-2024-ol-b3-2-a': ['This lesser answer will be awarded marks only if it is the only answer given'],
    'it-2025-hl-a-1-c': [('(c) 5 marks (0,1,3,5)*', _B_SCALE)],
    'it-2025-hl-a-4': [('4. 5 marks (0,1,3,5)*', _B_SCALE)],
    'it-2025-hl-a-5': [('3 points (0,1,3,5)*', _B_SCALE), 'In question Q5 responses must be written in English.'] + _EN_2025,
    'it-2025-hl-b1-5': [('4 points (0,1,3,5)*', _B_SCALE),
                        'In question B1 Q5, B2 A Q5 and B2 B Q5, responses must be written in English.'] + _EN_2025,
    'it-2025-hl-b2a-1-b': [('(b) 7 marks (0,3,5,7)*', _B_SCALE)],
    'it-2025-hl-b2a-5': [('4 points (0,1,3,5)*', _B_SCALE),
                         'In question B1 Q5, B2 A Q5 and B2 B Q5, responses must be written in English.'] + _EN_2025,
    'it-2025-hl-b2b-5': [('4 points (0,1,3,5)*', _B_SCALE),
                         'In question B1 Q5, B2 A Q5 and B2 B Q5, responses must be written in English.'] + _EN_2025,
    'it-2026-hl-a-1': [('1. One of : 5 marks (0,1,3,5) *', _B_SCALE)],
    'it-2026-hl-a-2-a': [('2. (a) 5 marks (0,1,3,5) *', _B_SCALE)],
    'it-2026-hl-a-5': [('4 points (0,1,3,5) *', _B_SCALE), 'In question Q5 responses must be written in English.'] + _EN_2026,
    'it-2026-hl-b1-5': ['In question B1 Q5, B2.A Q5.and B2 B Q5. responses must be written in English.'] + _EN_2026,
    'it-2026-hl-b2a-5': ['In question B1 Q5, B2.A Q5.and B2 B Q5. responses must be written in English.'] + _EN_2026,
    'it-2026-hl-b2b-5': ['In question B1 Q5, B2.A Q5.and B2 B Q5. responses must be written in English.'] + _EN_2026,
}
# Printed answers the reader took for notes (the line opens "Candidate must ..."):
# each restored to the card's menu in printed order, after the option it follows.
MISSED_OPTIONS = {
    'it-2014-ol-b1-1': [('Candidate can be male or female', 'Candidate must be aged between 18 and 40 years old'),
                        ('It is a fixed term contract until 31/12/15',
                         'Candidate must be available to work on feast days, bank holidays and weekends')],
    'it-2019-ol-b1-1-a': [('Must be available to work weekends', 'The candidate must have good social skills'),
                          ('The candidate must have good social skills', 'The candidate must be able to work in a team')],
}


def scheme_note_text(entry):
    if isinstance(entry, tuple):
        line, key = entry
        return f'The scheme prints “{line}”; {key}'
    return f'The scheme also prints: “{entry}”.'


def apply_scheme_notes(card, ws):
    """Ruling 2 on one card (in place); ws is the sitting's it_writing.Scheme. Returns True if it changed."""
    changed = False
    for entry in SCHEME_NOTES.get(card['id'], []):
        printed = entry[0] if isinstance(entry, tuple) else entry
        ws.check(printed)
        if isinstance(entry, tuple):
            ws.check(*_B_SCALE_PIECES)
        text = scheme_note_text(entry)
        row = card['rows'][0]
        if text not in (row.get('contextNote') or ''):
            row['contextNote'] = f"{row.get('contextNote', '')} {text}".strip()
            changed = True
    for after, option in MISSED_OPTIONS.get(card['id'], []):
        ws.check(option)
        opts = card['rows'][0]['group']['options']
        if option not in opts:
            opts.insert(opts.index(after) + 1, option)
            changed = True
    return changed


# Asks of several priced parts whose shorter answers belong to different
# parts: each part's shorter answers go on that part's own row (where they
# become its printed steps), never all on the first. 2012 Ordinary A2 Q3
# prints "(173 million 1 mark)" under Citizens and "(3,000 2 marks)" under
# Events; B2 (c) prints "(Book a course/ Go for eight weeks1 mark)" under (i).
LESSER_ON_OWN_ROW = {'it-2012-ol-a2-3', 'it-2012-ol-b2-c'}


def _lesser_on_own_row(S, reading, year, level):
    for card in reading:
        if card['id'] not in LESSER_ON_OWN_ROW:
            continue
        ask = next(a for a in S.asks
                   if it_all.card_id(year, level, a.section, a.item, a.letter) == card['id'])
        assert len(ask.parts) == len(card['rows']), card['id']
        language = it_all.answer_language(level, card['questionText'])
        for k, (row, part) in enumerate(zip(card['rows'], ask.parts)):
            note = it_all.ladder_note(part.rungs, language) if part.rungs else ''
            if k:
                note = note.replace(it_all.language_note(language), '').strip()
            elif not part.rungs:
                note = it_all.language_note(language)
            if note:
                row['contextNote'] = note
            else:
                row.pop('contextNote', None)


def _split_kept(cards, year, level):
    import re as _re
    ws = None
    for cid, before, split in SPLIT_KEPT:
        if not cid.startswith(f'it-{year}-{level}-'):
            continue
        ws = ws or it_writing.Scheme(year, level)
        # Printed as "<words> (3+2) 5 marks" (2010-2013 Higher) or "<words> 4
        # marks (3+1)" (2013 Ordinary): the words, then the split or the
        # tariff and the split.
        printed = _re.compile(_re.escape(it_writing.flat(before)) + r'\s+(?:\d{1,2}\s*marks?\s+)?'
                              + _re.escape(split))
        assert printed.search(ws.flat), f'{cid}: {before!r} {split!r} is not printed so'
        card = next(c for c in cards if c['id'] == cid)
        hits = [r for r in card['rows'] if before in (r.get('verbatim') or '')]
        assert len(hits) == 1 and hits[0]['verbatim'].count(before) == 1, cid
        hits[0]['verbatim'] = hits[0]['verbatim'].replace(before, f'{before}{split} ')


# A publicity piece whose second part is a matching task nested under "(b)",
# with no question number above either part (2013 Ordinary Section B2, "I
# cibi della salute"): the scheme prices "(a) (Dark) chocolate 1 mark", "Eggs
# 1 mark", "Pasta 1 mark", "Spinach 1 mark" for the paper's four prompts, then
# "(b) 8 16 Marks (8 x 2)" over seven numbers on lines of their own, one per
# item (a)-(h) in the paper's order; the page's folio follows them. (a) is one
# card, its four prompts each a row; (b) is carded like every Ordinary matching
# task, two cards of four items (MAX_ROWS), cited "Q(b), items (a)-(d)" so the
# citation reaches the eight (b) items and not the (a) above them.
NESTED_MATCHING = {
    (2013, 'ol', 'B2'): {
        'a': [('To have good skin:', '(Dark) chocolate'), ('To have good hair:', 'Eggs'),
              ('To be in good form:', 'Pasta'), ('To have healthy eyes:', 'Spinach')],
        'a_marks': 1,
        'b_head': '(b) 8 16 Marks (8 x 2)',
        'b_lines': ['1', '5', '4', '6', '3', '7', '2'],
        'b_marks': 2,
    },
}


def _nested_matching(P, S, year, level, cards, refused):
    import re as _re
    for (y, lvl, token), o in NESTED_MATCHING.items():
        if (y, lvl) != (year, level):
            continue
        pp = [a for a in P.asks() if a[0] == token]
        ws = it_writing.Scheme(year, level)
        ws.check(*[f'{ans} {o["a_marks"]} mark' for _q, ans in o['a']], o['b_head'])
        raw = open(ws.path, encoding='utf-8').read().split('\n')
        at = raw.index(o['b_head'])
        assert raw[at + 1:at + 1 + len(o['b_lines'])] == o['b_lines'], f'{year} {level} {token}: (b) answers'
        answers = [o['b_head'].split()[1]] + o['b_lines']
        a_text, page = next((t, pg) for sec, _it, le, t, pg in pp if le == 'a')
        for prompt, _ans in o['a']:
            assert prompt in a_text, prompt
        items = [(le[1], t) for _sec, _it, le, t, _pg in pp if isinstance(le, tuple)]
        assert len(items) == len(answers) == 8 and sorted(map(int, answers)) == list(range(1, 9))
        assert int(o['b_head'].split()[2]) == o['b_marks'] * len(items)
        stem_all = P.matching_stem(token)
        b_stem = _re.search(r'\(b\)\s+(.*?)\s+\(a\)\s', stem_all).group(1)
        language = it_all.answer_language(level, a_text)
        source = it_all.source_material(P, token, language, level, year)
        a_card = {
            'id': it_all.card_id(year, level, token, None, 'a'),
            'subjectId': 'italian', 'level': it_all.LEVEL_WORD[level], 'year': year,
            'section': it_all.CARD_SECTION[token[0]],
            'topicId': it_all.topic_for(level, token),
            'conceptId': it_all.concept_for(a_text),
            'questionRef': it_all.question_ref(year, level, token, None, 'a'),
            'questionText': a_text, 'tariffModel': {'kind': 'fixed'},
            'totalMarks': o['a_marks'] * len(o['a']),
            'rows': [{'id': f'r-{k}', 'kind': 'point', 'verbatim': f'{q} — {ans}', 'marks': o['a_marks']}
                     for k, (q, ans) in enumerate(o['a'], start=1)],
            'notes': (f'The scheme prices each of the four prompts {o["a_marks"]} mark; the paper prints this '
                      f'ask on page {page}.'),
        }
        a_card['rows'][0]['contextNote'] = (f'{it_all.language_note(language)} Each row is one of the '
                                            'paper\'s four prompts, with the food the scheme gives for it.').strip()
        if source:
            a_card['sourceMaterial'] = source
        out = [a_card]
        for start in (0, 4):
            chunk = list(zip(items[start:start + 4], answers[start:start + 4]))
            rows = [{'id': f'r-{n}', 'kind': 'point', 'verbatim': f'({le}) {" ".join(t.split())} — {ans}',
                     'marks': o['b_marks']} for n, ((le, t), ans) in enumerate(chunk, start=1)]
            rows[0]['contextNote'] = (
                'Each sentence is matched to the number of the printed advice it refers to, on the page this '
                f'card opens. The examination prints {len(items)} sentences; this card takes {len(chunk)} of '
                f'them. ' + it_all.language_note(language)).strip()
            first, last = chunk[0][0][0], chunk[-1][0][0]
            card = {
                'id': it_all.card_id(year, level, token, None, 'b', f'{first}-match'),
                'subjectId': 'italian', 'level': it_all.LEVEL_WORD[level], 'year': year,
                'section': it_all.CARD_SECTION[token[0]],
                'topicId': it_all.topic_for(level, token, matching=True),
                'conceptId': 'match-printed-points-to-topics',
                'questionRef': f'{it_all.question_ref(year, level, token, None, "b")}, items ({first})–({last})',
                'questionText': b_stem, 'tariffModel': {'kind': 'fixed'},
                'totalMarks': o['b_marks'] * len(rows), 'rows': rows,
                'notes': (f'The scheme prints “{o["b_head"]}” over the other seven numbers; the paper prints '
                          f'the advice on page {P.source_pages.get(token)}.'),
            }
            if source:
                card['sourceMaterial'] = source
            out.append(card)
        cards[:] = [c for c in cards if c['id'] not in {x['id'] for x in out}] + out
        refs = {it_all.question_ref(year, level, sec, it, le) for sec, it, le, _t, _p in pp}
        refused[:] = [r for r in refused if r['ref'] not in refs and not r['ref'].startswith(
            f'{year} {level.upper()} Section {token} Q((')]


def _note_fixes(cards, year, level):
    import re as _re
    for (y, lvl, _section, _item, _letter), o in REMAINDER_ASKS.items():
        card = next((c for c in cards if c['id'] == o['card']), None) if (y, lvl) == (year, level) else None
        if card is None:
            continue
        card['rows'][0]['contextNote'] = (card['rows'][0].get('contextNote', '') + ' ' + o['note']).strip()
    for cid, (option, sentence, pieces) in NOTE_TO_OPTION.items():
        card = next((c for c in cards if c['id'] == cid), None)
        if card is None:
            continue
        it_writing.Scheme(year, level).check(*pieces)
        options = card['rows'][0]['group']['options']
        assert option not in options, (cid, options)
        options.append(option)
        card['rows'][0]['contextNote'] = (card['rows'][0].get('contextNote', '') + ' ' + sentence).strip()
    for cid, (option, old, new, pieces) in OPTION_TO_NOTE.items():
        card = next((c for c in cards if c['id'] == cid), None)
        if card is None:
            continue
        it_writing.Scheme(year, level).check(*pieces)
        options = card['rows'][0]['group']['options']
        assert option in options, (cid, options)
        options.remove(option)
        note = card['rows'][0].get('contextNote', '')
        assert note.count(old) == 1, (cid, note)
        card['rows'][0]['contextNote'] = note.replace(old, new)
    for cid, (pattern, printed, pieces) in NOTE_FIXES.items():
        card = next((c for c in cards if c['id'] == cid), None)
        if card is None:
            continue
        it_writing.Scheme(year, level).check(*pieces)
        note = card['rows'][0].get('contextNote', '')
        fixed, n = _re.subn(pattern, printed, note, count=1)
        assert n == 1, (cid, note)
        card['rows'][0]['contextNote'] = fixed


# A full answer the scheme reader joined to the lesser answer printed under it
# (the full answer's line ends without a stop, so it read as wrapped): the two
# printed lines, the joined string asserted exactly, so the split fires on
# nothing else. 2018 Higher B2A 3(b) "(b) 4 marks" prints the full answer and
# then two lesser answers at 3m and 2m, with no "≈" row between.
UNWELD = {
    (2018, 'hl', 'B2A', 3, 'b'): ('Di ricordare ai giovani/ai figli le paure che i loro non hanno',
                                  'Di ricordarci le paure che i giovani/figli non hanno'),
}


def _unweld(S, year, level):
    for (y, lvl, section, item, letter), (full, lesser) in UNWELD.items():
        if (y, lvl) != (year, level):
            continue
        ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
        part = ask.parts[0]
        welded = f'{full} {lesser}'
        assert not part.answers and part.rungs and part.rungs[0][0] == welded, (y, section, item, part.rungs)
        it_writing.Scheme(year, level).check(full, lesser)
        part.answers = [full]
        part.rungs = [(lesser, part.rungs[0][1])] + part.rungs[1:]


# A second priced component the reader takes for a lesser answer because it
# is worth less than the first: 2018 Ordinary B Question 4 ask 3 prices "2nd
# prize A gift-card (1m) to download (1m) music (1m) 3 marks" and "3rd prize A
# book (1m) written your favourite / Writer/ of your choice (1m) 2 marks", and
# the question's printed 10 marks need both. The component's line, its
# marks, and the reader's state are all asserted, and the section's own
# arithmetic is re-run.
SPLIT_PARTS = {
    (2018, 'ol', 'B4', 3, None): ('3rd prize A book (1m) written your favourite Writer/ of your choice (1m)', 2),
    # 2015 Ordinary A2 1(b) "Where and when did the “greeters” movement
    # start?": "New York 2 marks" over "1992 1 mark".
    (2015, 'ol', 'A2', 1, 'b'): ('1992', 1),
    # 2012 Ordinary A2 Q3 "How many of each ... Citizens / Events / Countries":
    # "Countries: 120 1 mark", under "Events: Over 3,000 3 marks".
    (2012, 'ol', 'A2', 3, None): ('Countries: 120', 1),
}

# An ask whose printed parts the reader cannot cut, set here part by part,
# each answer and mark asserted in the scheme: 2012 Ordinary B2 (c) "(1) What
# is the special offer ...? (2) What two things must one do ...? (i) (ii)",
# priced "(c) (1) A free flight 1 mark" / "(2)" / "(i) Book an eight-week
# course 2 marks" / "(Book a course/ Go for eight weeks1 mark)" / "(ii) Leave
# immediately 1 mark". (answer, marks, [(shorter answer, marks)]).
ASK_PARTS = {
    (2012, 'ol', 'B2', None, 'c'): [
        ('(1) A free flight', 1, []),
        ('(i) Book an eight-week course', 2, [('Book a course/ Go for eight weeks', 1)]),
        ('(ii) Leave immediately', 1, [])],
}


def _ask_parts(S, year, level):
    import copy
    for (y, lvl, section, item, letter), parts in ASK_PARTS.items():
        if (y, lvl) != (year, level):
            continue
        ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
        ws = it_writing.Scheme(year, level)
        out = []
        for text, marks, rungs in parts:
            ws.check(f'{text} {marks} mark', *[f'{r}{m} mark' if f'{r}{m} mark' in ws.flat else f'{r} {m} mark'
                                              for r, m in rungs])
            q = copy.copy(ask.parts[0])
            q.total, q.split, q.claim, q.directive = marks, None, None, None
            q.stated, q.answers, q.rungs, q.notation = text, [text], list(rungs), f'{marks} marks'
            q.rung_after = [text] * len(rungs)
            q.seq = q.lead = q.groups = None
            out.append(q)
        ask.parts, ask.total = out, sum(m for _t, m, _r in parts)
        asks = [a for a in S.asks if a.section == section]
        if sum(a.total for a in asks) == S.section_totals.get(section):
            for a in asks:
                if a.fault and a.fault.startswith(f'section {section} prices its items'):
                    a.fault = None


def _split_parts(S, year, level):
    import copy
    for (y, lvl, section, item, letter), (text, marks) in SPLIT_PARTS.items():
        if (y, lvl) != (year, level):
            continue
        ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
        it_writing.Scheme(year, level).check(f'{text} {marks} mark')
        if len(ask.parts) == 1:
            p = ask.parts[0]
            assert len(p.rungs) == 1 and p.rungs[0][1] == marks \
                and text.startswith(p.rungs[0][0]), (section, item, p.rungs)
            at = 0
            p.rungs = []
        else:
            # The line read as a shorter answer of the ask's LAST priced part:
            # 2012 Ordinary A2 Q3 "Events: Over 3,000 3 marks" over "(3,000 2
            # marks)" and "Countries: 120 1 mark", the third answer.
            at = next(k for k, p in enumerate(ask.parts)
                      if any(r[1] == marks and text.startswith(r[0]) for r in p.rungs))
            p = ask.parts[at]
            j = next(k for k, r in enumerate(p.rungs) if r[1] == marks and text.startswith(r[0]))
            p.rungs = p.rungs[:j] + p.rungs[j + 1:]
            if p.rung_after and j < len(p.rung_after):
                p.rung_after = p.rung_after[:j] + p.rung_after[j + 1:]
        q = copy.copy(p)
        q.total, q.split, q.claim, q.directive = marks, None, None, None
        q.stated, q.answers, q.rungs, q.notation = text, [text], [], f'{marks} marks'
        q.seq = q.lead = q.groups = None     # its one answer is the line above, nothing held aside
        q.rung_after = None
        ask.parts = ask.parts[:at + 1] + [q] + ask.parts[at + 1:]
        ask.total = sum(x.total for x in ask.parts)
        asks = [a for a in S.asks if a.section == section]
        if sum(a.total for a in asks) == S.section_totals.get(section):
            for a in asks:
                if a.fault and a.fault.startswith(f'section {section} prices its items'):
                    a.fault = None


# Lines the reader read as extra priced components of an ask that are its
# OPTIONS, each worth one term of the head's split: 2012 Higher A 1(a) prints
# "(3+3) 6 marks" and then three reasons at "3 marks" each, and Section A's
# printed 60 holds only the 6. The three are folded back into the ask (its
# total the head's), and READING_OPTIONS cards it.
OPTION_PARTS = {(2012, 'hl', 'A', 1, 'a')}


def _option_parts(S, year, level):
    for (y, lvl, section, item, letter) in OPTION_PARTS:
        if (y, lvl) != (year, level):
            continue
        ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
        head, rest = ask.parts[0], ask.parts[1:]
        assert rest and head.split and all(p.total in head.split and p.split is None for p in rest), \
            (section, item, [p.total for p in ask.parts])
        head.answers = list(head.answers) + [a for p in rest for a in p.answers]
        ask.parts, ask.total = [head], head.total
        asks = [a for a in S.asks if a.section == section]
        if sum(a.total for a in asks) == S.section_totals.get(section):
            for a in asks:
                if a.fault and a.fault.startswith(f'section {section} prices its items'):
                    a.fault = None


# An ask the scheme prints with no tariff of its own, in a section whose other
# asks print theirs: it takes the section's printed total less theirs
# (CARD-STANDARD 10i, clarification 20 Nov). 2015 Higher A 3(a) prints "3 (a)"
# alone, then "I bambini ... dei libri 3 marks" over "È un progetto che
# prevede ... cardiologia 2 marks" (its 5 marks, 60 less the 55 the other asks
# print, in two pieces), then three more lines at 2 marks each. The scheme does
# not say which piece those three stand for, so they are quoted, not offered.
REMAINDER_ASKS = {
    (2015, 'hl', 'A', 3, 'a'): {
        'card': 'it-2015-hl-a-3-a',
        'note': ('The scheme prints no tariff for 3(a): its 5 marks are what Section A prints (60) less what '
                 'its other questions print (55). The scheme also prints, each at 2 marks: “Un progetto al '
                 'quale Pasquale Colella è molto legato 2 marks”; “Un progetto che coinvolge gli ospedali 2 '
                 'marks”; “Hanno donato dei libri/I ragazzi - le persone hanno donato i libri 2marks”.'),
        'check': ['Un progetto al quale Pasquale Colella è molto legato 2 marks',
                  'Un progetto che coinvolge gli ospedali 2 marks',
                  'Hanno donato dei libri/I ragazzi - le persone hanno donato i libri 2marks']},
}


def _remainder_asks(S, year, level):
    import copy
    for (y, lvl, section, item, letter), o in REMAINDER_ASKS.items():
        if (y, lvl) != (year, level):
            continue
        ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
        p = ask.parts[0]
        others = sum(a.total for a in S.asks if a.section == section and a is not ask)
        remainder = S.section_totals[section] - others
        text, marks = p.rungs[0]
        assert len(ask.parts) == 1 and p.total + marks == remainder, (section, item, p.total, p.rungs, remainder)
        it_writing.Scheme(year, level).check(*o['check'])
        q = copy.copy(p)
        q.total, q.split, q.claim, q.directive = marks, None, None, None
        q.stated, q.answers, q.rungs, q.notation = text, [text], [], f'{marks} marks'
        q.seq = q.lead = q.groups = None
        q.notes = []
        p.rungs, p.rung_after = [], []
        ask.parts = [p, q]
        ask.total = remainder
        asks = [a for a in S.asks if a.section == section]
        assert sum(a.total for a in asks) == S.section_totals.get(section), section
        for a in asks:
            if a.fault and a.fault.startswith(f'section {section} prices its items'):
                a.fault = None


# An ask the scheme prices in several printed lines of which the reader keeps
# only the first: 2011 Higher A 4(b) "(i) due sostantivi maschili plurali (ii)
# due verbi all'infinito" prints "Two of (1+1) 2 marks" over the nouns and
# again over the verbs, 4 marks, and Section A's printed 60 needs both. The
# ask's total is the sum of the printed lines (each asserted); READING_ROWS
# sets its rows. (total, [printed lines])
ASK_TOTALS = {
    # 2011 Ordinary A1 Q2 prints "It is a young people’s paradise 5 marks", "or",
    # then "Two of" over three answers and "5 marks (3+2)": one 5-mark ask the
    # reader counted twice. Q3 prints "8 marks" over the nationalities and "3
    # marks" for the age: 11, of which the reader kept the 8.
    (2011, 'ol', 'A1', 2, None): (5, ['It is a young people’s paradise 5 marks or Two of You meet new people You '
                                      'stay out late It is paradise 5 marks (3+2)']),
    (2011, 'ol', 'A1', 3, None): (11, ['They are from Northern Europe, Australia, New Zealand 8 marks and Italy '
                                       '(2+2+2+2) They are aged between 16 and 20 3 marks']),
    (2011, 'hl', 'B1', 1, 'a'): (6, ['Il suo aspetto fisico (un solo aspetto fisico 2 marks) (3+3) 6 marks']),
    (2011, 'hl', 'A', 4, 'b'): (4, ['(b) Two of (1+1) 2 marks (i) servizi, (i) privati, alberghi, operatori, '
                                    'occhi, siti Two of (1+1) 2 marks (ii) acquistare, accedere, '
                                    'commercializzare, aderire, arricchire, prenotare, inserirsi']),
}


def _ask_totals(S, year, level):
    sections = set()
    for (y, lvl, section, item, letter), (total, check) in ASK_TOTALS.items():
        if (y, lvl) != (year, level):
            continue
        it_writing.Scheme(year, level).check(*check)
        ask = next(a for a in S.asks if (a.section, a.item, a.letter) == (section, item, letter))
        ask.total = total
        sections.add(section)
    for section in sections:
        asks = [a for a in S.asks if a.section == section]
        assert sum(a.total for a in asks) == S.section_totals.get(section), (section, [a.total for a in asks])
        for a in asks:
            if a.fault and a.fault.startswith(f'section {section} prices its items'):
                a.fault = None


# One scheme ask that prices several printed asks of the paper together, in
# the paper's order: 2010 Higher B1 Q2 prints (a), (b) and (c), and the scheme
# "2. One of (a), (b) and (c) (2+1+1) 4 marks" over one line of alternatives
# for each: one answer to each part, 2, 1 and 1 in that order. (head line,
# [(letter, marks, the part's printed line without its label)])
SPLIT_ASKS = {
    (2010, 'hl', 'B1', 2, 'a'): ('2. One of (a), (b) and (c) (2+1+1) 4 marks', [
        ('a', 2, 'lontani da qualunque abitato/ deserto/ privo di vita/campagna brulla'),
        ('b', 1, 'campagna brulla/ battuta dal sole'),
        ('c', 1, 'in vista del mare/ golfo/ porticciolo/ barche da pesca')]),
}


# An Ordinary matching task the reader cannot read because its items are
# printed "(a) -- 3" in a sitting that letters Section B's asks with no number
# (it_scheme.LETTERS_WITHOUT_NUMBER): 2010 Ordinary B2 "ECCO UNA SERIE DI
# CONSIGLI PRATICI 16 marks (8x2)". The eight answers as printed, carded by the
# shared matching path (two cards of four). (printed lines, marks an item, numbers)
MATCH_ASKS = {
    (2010, 'ol', 'B2'): ('ECCO UNA SERIE DI CONSIGLI PRATICI 16 marks (8x2) (a) -- 3 (b) -- 7 (c) -- 2 (d) -- 6 '
                         '(e) -- 8 (f) -- 1 (g) -- 5 (h) -- 4', 2, ['3', '7', '2', '6', '8', '1', '5', '4']),
}


def _match_asks(S, year, level):
    from it_scheme import Ask, Part
    for (y, lvl, token), (printed, per, numbers) in MATCH_ASKS.items():
        if (y, lvl) != (year, level):
            continue
        it_writing.Scheme(year, level).check(printed)
        assert not any(a.section == token for a in S.asks), token
        assert len(numbers) * per == S.section_totals[token], token
        for letter, n in zip('abcdefgh', numbers):
            part = Part(total=per, split=None, claim=None, directive=None, stated=n, label=None,
                        answers=[n], rungs=[], notation='matching')
            S.asks.append(Ask(unit='B', section=token, item=None, letter=letter, parts=[part], total=per,
                              notes=[], line=None, fault=None, notation='matching'))


def _split_asks(S, year, level):
    import copy
    for (y, lvl, section, item, letter), (head, parts) in SPLIT_ASKS.items():
        if (y, lvl) != (year, level):
            continue
        it_writing.Scheme(year, level).check(head, *[f'({l}) {t}' for l, _m, t in parts])
        k = next(i for i, a in enumerate(S.asks) if (a.section, a.item, a.letter) == (section, item, letter))
        ask = S.asks[k]
        assert ask.total == sum(m for _l, m, _t in parts), (section, item, ask.total)
        new = []
        for l, m, t in parts:
            a2, q = copy.copy(ask), copy.copy(ask.parts[0])
            q.total, q.split, q.claim, q.directive = m, None, None, None
            q.stated, q.answers, q.rungs, q.notation = t, [t], [], f'{m} marks'
            q.rung_after = None
            q.seq = q.lead = q.groups = None
            q.notes = []
            a2.letter, a2.parts, a2.total = l, [q], m
            new.append(a2)
        S.asks[k:k + 1] = new


# The card each SEC misprint repaired in it_scheme.MISPRINTS touches: the card
# says what the scheme printed and how it is read, in its first row's note.
# (2022 Ordinary B2 Q1 is a live card on main and is never regenerated: Phase 4.)
MISPRINT_CARDS = {
    'it-2026-hl-lb3-7': '7. Any two of: 4 (2+2) marks',
    'it-2018-ol-a1-2': '2 Any two of: 4 marks (2+2)',
    'it-2017-ol-lb3-4': '4. Two required 4 mharc (3+1)',
    'it-2017-ol-lb3-7': '7. Two required 6 (4+2)',
}


def _misprint_notes(cards, year, level):
    from it_scheme import MISPRINTS
    fixes = dict(MISPRINTS.get((year, level), ()))
    for c in cards:
        old = MISPRINT_CARDS.get(c['id'])
        if old is None:
            continue
        assert old in fixes, (c['id'], old)
        note = (f'The scheme prints this line as "{old}", an SEC misprint; it is read as '
                f'"{fixes[old]}", which the printed total of its section confirms.')
        row = c['rows'][0]
        row['contextNote'] = f"{row['contextNote']} {note}" if row.get('contextNote') else note
    for cid, old in MISPRINT_CARDS.items():
        if cid.startswith(f'it-{year}-{level}-'):
            assert any(c['id'] == cid for c in cards), f'{cid}: no such card to carry its misprint note'


# Reading asks whose scheme prices an answer in printed pieces the reader
# cannot cut: 2018 Higher A 1(b) prints its first two pieces on the line that
# carries the tariff ("Fare delle aree giochi/ campi da gioco (1m) in tutti i
# quartieri (1m) 5 marks"), which the reader takes for a heading; A 3(a) prints
# five pieces at (1) under "(1+1+1+1+1)" and the reader takes the first,
# "Perché il bel clima (1m)", for a shorter answer. The pieces as printed, each
# checked against the scheme with split brackets ("(1+1+1+2)") ignored, as the
# build's provenance form ignores them; the scheme's shorter answers quoted.
READING_POINTS = {
    # 2010 Ordinary: two printed pieces under "(1+1)" or "(2+2)".
    (2010, 'ol', 'A1', 2, None): {'points': [('Very badly', 1), ('changed school three times', 1)], 'lesser': []},
    (2010, 'ol', 'A1', 3, None): {'points': [('When he took part in a (school) show', 1),
                                             ('in front of a thousand people', 1)], 'lesser': []},
    (2010, 'ol', 'A1', 4, None): {'points': [('They teach a lot of theory', 1), ('but it is not enough', 1)],
                                  'lesser': []},
    (2010, 'ol', 'B1', None, 'a'): {'points': [('Making sandwiches', 2), ('and serving customers', 2)],
                                    'lesser': [('Preparing food', 1)]},
    (2010, 'ol', 'B5', None, 'd'): {'points': [('There is a final performance', 1),
                                               ('where people show what they have learned', 1)], 'lesser': []},
    (2010, 'ol', 'B5', None, 'e'): {'points': [('Full board', 1), ('with a family', 1)], 'lesser': []},
    # 2010 Higher B2A Q2 "Che ha potere e che è molto ricco. (4+4) 8 marks".
    (2010, 'hl', 'B2A', 2, None): {'points': [('Che ha potere', 4), ('che è molto ricco.', 4)], 'lesser': []},
    # 2011 Higher A 3(b) "Quali altri metodi sono usati per regolare il numero
    # di turisti?": "Tassa di ingresso e numero chiuso (2+2) 4 marks", two methods.
    (2011, 'hl', 'A', 3, 'b'): {'points': [('Tassa di ingresso', 2), ('numero chiuso', 2)], 'lesser': []},
    # 2017 Ordinary A2 4(a) prints its answer on the head line and the next,
    # "The (percentage) increase (1) in cyclists (2) 5 marks" / "since 2011
    # (2) (until today)": three priced pieces.
    (2017, 'ol', 'A2', 4, 'a'): {
        'points': [('The (percentage) increase', 1), ('in cyclists', 2), ('since 2011', 2)],
        'lesser': [('2011', 1)],
        'note': 'The scheme prints the last piece as “since 2011 (2) (until today)”.'},
    # 2016 Ordinary B3 Q1 prints its answer on the head line and the next,
    # "30% off on all books (in the collection), 3 marks (1+1+1)" / "until
    # the 13th of November": three elements at one mark each.
    (2016, 'ol', 'B3', 1, None): {
        'points': [('30% off', 1), ('on all books (in the collection),', 1), ('until the 13th of November', 1)],
        'lesser': []},
    (2018, 'hl', 'A', 1, 'b'): {
        'points': [('Fare delle aree giochi/ campi da gioco', 1), ('in tutti i quartieri', 1),
                   ('soprattutto nelle periferie/ nelle zone', 1),
                   ('in cui la qualità delle infrastrutture è scadente/ per migliorarle urbanisticamente/ '
                    'per farle diventare luoghi dove socializzare', 2)],
        'lesser': []},
    (2018, 'hl', 'A', 3, 'a'): {
        'points': [('Perché il bel clima', 1), ('Permette di fare sport/fare esercizio/allenarsi', 1),
                   ('all’aperto/all’aria aperta/ en plein air', 1), ('tutto l’anno', 1),
                   ('senza spendere soldi', 1)],
        'lesser': [('Il tutto a costo zero', 1)]},
    # "(b) 5 marks" over "Potrebbero usare il bonus per recarsi a teatro (2) e
    # assistere ai balletti (1)" and "Perché i biglietti sono cari (2)": three
    # priced pieces (2+1+2); "Perché è caro 2m" its shorter answer.
    # "1. (a) 8 marks" over "Chi I diciottenni /chi ha compiuto 18 anni (2) nel
    # 2016 (2) (2+2+2+2)" and "Come funziona registrarsi entro il 31 gennaio 2017
    # (2) e utilizzarlo entro la fine del 2017 (2)": four pieces at 2 under the
    # scheme's own labels, written "<label> — <point>" (the build traces the point).
    (2017, 'hl', 'A', 1, 'a'): {
        'points': [('Chi — I diciottenni /chi ha compiuto 18 anni', 2), ('Chi — nel 2016', 2),
                   ('Come funziona — registrarsi entro il 31 gennaio 2017', 2),
                   ('Come funziona — e utilizzarlo entro la fine del', 2)],
        'lesser': [],
        # The last piece ends on a line of its own, "2017 (2)", which the
        # build's comparable text drops as a marks-only line: the row is the
        # traceable cut and the printed ending is quoted here.
        'note': 'The scheme prints the last piece as “e utilizzarlo entro la fine del” over “2017 (2)”.'},
    # 2016 Higher: "6 marks (3+3)" over "Infuriato – nervoso" and "6 marks
    # (2+2+2)" over "Liti, pianti, debiti" are two and three answers on one
    # line; B1 3(a) prints its second shorter answer with the mark mid-line,
    # "Gli insegnanti erano infastiditi 1m (più che dalle sue introversioni, …)".
    (2016, 'hl', 'B2A', 4, 'b'): {'points': [('Infuriato', 3), ('nervoso', 3)], 'lesser': []},
    (2016, 'hl', 'B2B', 2, 'a'): {'points': [('Liti', 2), ('pianti', 2), ('debiti', 2)], 'lesser': []},
    (2016, 'hl', 'B1', 3, 'a'): {
        'points': [('Perché gli insegnanti dicevano che era un bambino difficile', 5)],
        'lesser': [('Perché saltava la scuola', 2), ('Gli insegnanti erano infastiditi', 1)],
        'note': ('The scheme prints the second shorter answer as “Gli insegnanti erano infastiditi 1m (più '
                 'che dalle sue introversioni, dalla sua incapacità di comprenderle)”.')},
    (2017, 'hl', 'A', 4, 'b'): {
        'points': [('Potrebbero usare il bonus per recarsi a teatro', 2), ('e assistere ai balletti', 1),
                   ('Perché i biglietti sono cari', 2)],
        'lesser': [('Perché è caro', 2)]},
}


def _reading_points(year, level, reading):
    import re as _re
    ws = it_writing.Scheme(year, level)
    flat_no_split = _re.sub(r'\(\s*\d+(?:\s*\+\s*\d+)+\s*\)', ' ', ws.flat)
    flat_no_split = ' '.join(flat_no_split.split())
    for (y, lvl, section, item, letter), o in READING_POINTS.items():
        if (y, lvl) != (year, level):
            continue
        cid = it_all.card_id(year, level, section, item, letter)
        card = next(c for c in reading if c['id'] == cid)
        for text, _m in o['points'] + o['lesser']:
            point = text.split(' — ')[-1]
            assert it_writing.flat(point) in flat_no_split, f'{cid}: {point!r} is not in the scheme'
        assert sum(m for _t, m in o['points']) == card['totalMarks'], cid
        language = it_all.answer_language(level, card['questionText'])
        # One answer is a row of its own (its shorter answers become printed
        # steps); several are the pieces of one answer.
        rows = [{'id': f'r-1-{k}' if len(o['points']) > 1 else 'r-1', 'kind': 'point', 'verbatim': t, 'marks': m}
                for k, (t, m) in enumerate(o['points'], start=1)]
        rows[0]['contextNote'] = it_all.ladder_note(o['lesser'], language) + (
            f" {o['note']}" if o.get('note') else '')
        card['rows'] = rows
        card['tariffModel'] = {'kind': 'fixed'}


# Symbol-font glyphs the Italian schemes print as private-use code points
# (0xF000 + the font's own code), each settled by cropping the glyph from the
# page: Wingdings 0xE8 is the heavy right arrow in 2017 Higher's scheme p. 16
# ("he betrays him ➔ Secret+driving lesson"), the only Italian scheme that
# prints it (every occurrence checked to be Wingdings).
SETTLED_GLYPHS = {'\uf0e8': '➔'}


def _settle_glyphs(value):
    if isinstance(value, str):
        return ''.join(SETTLED_GLYPHS.get(ch, ch) for ch in value)
    if isinstance(value, list):
        return [_settle_glyphs(v) for v in value]
    if isinstance(value, dict):
        return {k: _settle_glyphs(v) for k, v in value.items()}
    return value


def sitting(year, level):
    P = ItPaper(year, level)
    S = ItScheme(year, level)
    _unweld(S, year, level)
    _split_parts(S, year, level)
    _ask_parts(S, year, level)
    _option_parts(S, year, level)
    _remainder_asks(S, year, level)
    _ask_totals(S, year, level)
    _split_asks(S, year, level)
    _match_asks(S, year, level)
    cards, refused = [], []

    def refuse(reason, ref, evidence=''):
        refused.append({'ref': ref, 'reason': reason, 'evidence': evidence})

    reading = []
    it_all._reading(P, S, year, level, reading, refuse)
    _reading_points(year, level, reading)
    _reading_rows(year, level, reading)
    for key in READING_LADDERS:
        if key[:2] == (year, level):
            ladder_card(P, S, year, level, *key[2:], reading)
            ref = it_all.question_ref(year, level, key[2], key[3], key[4])
            refused[:] = [r for r in refused if r['ref'] != ref]
    for key in READING_OPTIONS:
        if key[:2] == (year, level):
            options_card(P, S, year, level, *key[2:], reading)
            ref = it_all.question_ref(year, level, key[2], key[3], key[4])
            refused[:] = [r for r in refused if r['ref'] != ref]
    _nested_matching(P, S, year, level, reading, refused)
    for r in [r for r in refused if r['reason'].startswith(TOTAL_ONLY)]:
        key = next((sec, it, le) for sec, it, le, _t, _p in P.asks()
                   if it_all.question_ref(year, level, sec, it, le) == r['ref'])
        question_total_card(P, S, year, level, *key, reading)
        refused.remove(r)
    _lesser_on_own_row(S, reading, year, level)
    cards += [split_priced(c) for c in reading]
    cards += it_listen.cards(year, level, refuse, it_all._row_for, it_all.concept_for)
    cards += it_writing.higher(year) if level == 'hl' else it_writing.ordinary(year)
    _misprint_notes(cards, year, level)
    _note_fixes(cards, year, level)
    _split_kept(cards, year, level)
    _question_fixes(P, cards, year, level)
    _card_fixes(P, cards, year, level)
    _same_page_sources(P, cards, year, level)
    if any(c['id'] in SCHEME_NOTES or c['id'] in MISSED_OPTIONS for c in cards):
        ws = it_writing.Scheme(year, level)
        for c in cards:
            apply_scheme_notes(c, ws)
    cards = [_settle_glyphs(c) for c in cards]
    from it_awards import apply_awards
    for card in cards:
        apply_awards(card)
    return cards, refused


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--refresh', action='append', default=[],
                    help='rebuild this card in place; only a card this lane added, never one live on main')
    args = ap.parse_args()
    live = json.load(open(AUTHORED, encoding='utf-8'))
    ids = {c['id'] for c in live}
    cards, refused = sitting(args.year, args.level)
    if args.refresh:
        import subprocess
        on_main = {c['id'] for c in json.loads(subprocess.run(
            ['git', 'show', 'origin/main:scripts/markbank/authored/italian.json'],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout)}
        built = {c['id']: c for c in cards}
        for rid in args.refresh:
            assert rid not in on_main, f'{rid} is live on main: live cards are never regenerated'
            assert rid in ids and rid in built, f'{rid}: not in the deck and this sitting both'
            live = [built[rid] if c['id'] == rid else c for c in live]
            print('refreshed', rid)
    new = [c for c in cards if c['id'] not in ids]
    kept = len(cards) - len(new)
    print(f'{args.year} {args.level.upper()}: {len(cards)} cards built, {kept} already live '
          f'(kept as they are), {len(new)} new; {len(refused)} refused')
    for r in refused:
        print('  REFUSED', r['ref'], '|', r['reason'])
    if refused or not args.write:
        return 1 if refused else 0
    with open(AUTHORED, 'w', encoding='utf-8') as fh:
        json.dump(live + new, fh, ensure_ascii=False, indent=1)
    excl = json.load(open(EXCLUSIONS, encoding='utf-8'))
    prefix = f'{args.year} {args.level.upper()} '
    left = [e for e in excl if not e['ref'].startswith(prefix)]
    with open(EXCLUSIONS, 'w', encoding='utf-8') as fh:
        json.dump(left, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print(f'wrote {len(live) + len(new)} cards; exclusions {len(excl)} -> {len(left)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
