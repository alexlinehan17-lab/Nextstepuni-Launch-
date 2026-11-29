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
        it_writing.Scheme(year, level).check(*o['check'], *[
            p.split(' — ')[-1] for r in o['rows'] for p in ([r['verbatim']] if r['kind'] != 'anyN' else [])],
            *[x for r in o['rows'] for x in (r.get('group') or {}).get('options', [])])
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
            irish = {w for x0, _y0, _x1, _y1, w, *_ in pg.get_text('words') if x0 < pg.rect.width * 0.47}
        assert all(w in irish for w in words), (cid, [w for w in words if w not in irish])
        card['questionText'] = '\n'.join(l for l in lines if l not in words)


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
    cards = [_settle_glyphs(c) for c in cards]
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
