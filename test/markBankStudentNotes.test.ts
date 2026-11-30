/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Notes written for whoever built a card never reach a student (audit S10, package P02).
 *
 * studentNote (components/MarkBank/studentNotes.ts) works one shape at a time. This file holds it to:
 *  (a) no string a student sees, after the function, still matches a hide / plain / relabel shape;
 *  (b) every "The scheme prints no answer here / for this part" line (approved by Alex, 23 Oct 2026)
 *      still shows, unchanged;
 *  (c) one real string per shape, copied from the cards, with what the student now reads, and the
 *      strings that must NOT change (exam and scheme words the detector's regexes would catch);
 *  (d) a line a card repeats on every row (the language rule, the Maths note) is shown once and
 *      never lost;
 *  (e) in the question (the stem) the function changes builder sentences only: the twelve Japanese
 *      2010/2013 stems and nothing else.
 * The session screen takes its card through studentCard, so these are the strings it draws.
 * Pure string checks over every deck; nothing is rendered.
 */

import { describe, test, expect } from 'vitest';
import { LEVELS, SUBJECTS, loadCards } from '@/components/MarkBank/deck';
import {
  LANGUAGE_RULE_SPAN, MATHS_LABEL_SPAN, NOTE_SHAPES, studentCard, studentNote,
} from '@/components/MarkBank/studentNotes';
import type { MarkRow, SecCard } from '@/types/markBank';

const EXAMPLES: Array<[string, string, string, string | null]> = [
  ["relabel", "he-2014-ol-sb-q2c rows[0].contextNote",
    "One meal in the SAME balanced day for a teenage girl, with the original calcium requirement. Complete original example: Breakfast Orange Juice Wheetabix and Milk Scrambled Egg on Toast Tea/Coffee/Milk/Water",
    "One meal in the SAME balanced day for a teenage girl, with the original calcium requirement. The scheme’s list: Breakfast Orange Juice Wheetabix and Milk Scrambled Egg on Toast Tea/Coffee/Milk/Water"],
  ["hide Irish complete printed question", "irish-2018-hl-p2-reading-b-q5 rubric.markingGuideNote",
    "Complete printed question. Score each published part separately using these SEC allocations.",
    "Score each part separately, using the marks the scheme gives it."],
  ["hide Irish complete printed question (keeps the scheme quote)", "irish-2020-ol-p2-reading-a-q1 rubric.markingGuideNote",
    "Complete printed question: (a) 5 + (b) 5, each scored separately at its SEC allocation. Scheme: “[Gaeilge lochtach: 0 - 5 a bhaint den iomlán a gnóthaíodh]” — one deduction from each passage total (50), never inside a single part.",
    "Scheme: “[Gaeilge lochtach: 0 - 5 a bhaint den iomlán a gnóthaíodh]” — one deduction from each passage total (50), never inside a single part."],
  ["hide published resolution", "geography-2010-hl-p1-q4 sourceMaterial.presentationNote",
    "The exact official examination photograph, preserved at its published resolution in a single-page reader document.",
    null],
  ["hide source page preserves", "acc-2025-ol-q1A(a) rubric.allocationNote",
    "The SEC scheme allocates 80 marks to this task. The source page preserves the printed partial-credit allocations.",
    "The SEC scheme allocates 80 marks to this task."],
  ["hide Preserve", "ru-2021-hl-c1-1-i rubric.markingGuideNote",
    "Assess distinct accepted details using the published two marks per correct detail. Preserve each complete slash alternative. Apply the printed general cross-question duplicate-credit instruction manually. Where the original prompt requires one advantage and one disadvantage, each named slot accepts only its own category; two advantages cannot fill both slots. Answer in English or Irish, as explicitly permitted by the two original paper columns. Irish is not a disallowed answer language.",
    "Assess distinct accepted details using the published two marks per correct detail. Apply the printed general cross-question duplicate-credit instruction manually. Where the original prompt requires one advantage and one disadvantage, each named slot accepts only its own category; two advantages cannot fill both slots. Answer in English or Irish, as explicitly permitted by the two original paper columns. Irish is not a disallowed answer language."],
  ["plain Source discrepancy", "fr-2017-ol-writing-b3b-route-123 rubric.practiceNotes[0]",
    "Source discrepancy: the paper prints rue Pasterolli, while the marking-scheme appendix prints rue Pastorelli. This task retains the address printed in the paper.",
    "The printed papers differ here: the paper prints rue Pasterolli, while the marking-scheme appendix prints rue Pastorelli."],
  ["hide invented", "he-2017-hl-sa-q6 rows[5].contextNote",
    "The original scheme names Clostridium Welchii and Campylobacter without description/habitat models. No model has been invented. Keep all headings about each SAME selected bacterium.",
    "The original scheme names Clostridium Welchii and Campylobacter without description/habitat models. Keep all headings about each SAME selected bacterium."],
  ["hide invented (stem)", "ja-2010-hl-2b-3 stem",
    "B. Answer the following questions in English:\nThe scheme’s section headings give A=5, B=10 and C=6, while its individual task tariffs give A=4, B=8 and C=9. Both sets total 29 with D=8. These cards retain the individual printed task tariffs; no missing mark is invented.",
    "B. Answer the following questions in English:\nThe scheme’s section headings give A=5, B=10 and C=6, while its individual task tariffs give A=4, B=8 and C=9. Both sets total 29 with D=8."],
  ["plain N marks for the complete question", "he-2010-hl-sa-q1 rows[0].contextNote",
    "The scheme prints 6 marks for the complete question, with no per-answer allocation or partial-credit ladder. Check the complete response; no separate answer marks have been inferred.",
    "The scheme gives 6 marks for the whole question and does not split them between answers. Check your complete response."],
  ["plain inferred (Russian two marks)", "ru-2019-hl-l1 rubric.markingGuideNote",
    "Two marks per complete requested detail are inferred from the paper’s 20-mark section totals and approved on 18 November 2026; two is not printed as a general per-detail award in this scheme. The printed one-mark and zero-mark instructions remain in force. Select distinct details up to the number requested.",
    "The scheme gives no marks for each detail; this card counts 2 marks for each. The printed one-mark and zero-mark instructions remain in force. Select distinct details up to the number requested."],
  ["plain inferred (Russian five marks)", "ru-2017-ol-l1-1 rubric.markingGuideNote",
    "Source conflict: the scheme says “Award two marks for each correct/relevant point.” It also prints 25 marks for each of four sections, with five requested details per section, and named three-mark answers. This card uses five marks per complete requested detail, inferred from the section totals and approved on 18 November 2026; five is not a printed per-detail award. The explicitly printed three-mark answers remain worth three. Select distinct details up to the number requested.",
    "Source conflict: the scheme says “Award two marks for each correct/relevant point.” It also prints 25 marks for each of four sections, with five requested details per section, and named three-mark answers. The scheme gives no marks for each detail; this card counts 5 marks for each. The explicitly printed three-mark answers remain worth three. Select distinct details up to the number requested."],
  ["hide inferred", "lcvp-2019-cl-a2 rows[0].contextNote",
    "Choose any 2 distinct responses across the complete original pool. Each response receives 1 or 0 marks; no unprinted partial step is inferred. ",
    "Choose any 2 distinct responses across the complete original pool. Each response receives 1 or 0 marks."],
  ["plain text cannot carry", "chem-2020-ol-q6-d-i rows[0].contextNote",
    "The scheme answers this part with a drawing or notation its text cannot carry; its own print is shown with the answer. The scheme adds: [H’s need not be shown explicitly]",
    "The scheme’s answer is the drawing shown with it. The scheme adds: [H’s need not be shown explicitly]"],
  ["plain text cannot carry (scheme words kept)", "tech-2015-ol-a7 rows[0].contextNote",
    "(Very good sketch - 8 marks Fair sketch - 4 marks) The scheme answers this part with a drawing its text cannot carry; its own print is shown with the answer.",
    "(Very good sketch - 8 marks Fair sketch - 4 marks) The scheme’s answer is the drawing shown with it."],
  ["plain heads", "de-2010-hl-t2-1-b rows[0].contextNote",
    "This question is printed in German and must be answered in German; the marking scheme halves the marks for an answer given in the language not specified. The scheme heads this answer “Gemeinsamkeit”.",
    "This question is printed in German and must be answered in German; the marking scheme halves the marks for an answer given in the language not specified. The scheme’s heading is “Gemeinsamkeit”."],
  ["plain heads (Business)", "bus-2022-hl-deferred-s1-q7i rubric.guidance[0]",
    "The scheme heads this part “(i) Explain the term free trade.” and prints the response beneath it as a definition of protectionism; it is shown as printed.",
    "Under “(i) Explain the term free trade.”, the scheme prints the response beneath it as a definition of protectionism; it is shown as printed."],
  ["plain criterion", "phys-2018-hl-q9-ii rows[0].contextNote",
    "The scheme prints this marking criterion rather than a worked answer.",
    "The scheme gives what earns the marks, not a worked answer."],
  ["plain each price whole", "irish-2012-ol-p2-prose-2b-a rubric.markingGuideNote",
    "One complete SEC response: 23 for the account and 2 for the title and the author, then the 0–4 Gaeilge deduction once. The scheme prints each price whole, with no points, scale or sample answers, so each is claimed whole. The optional text is open content chosen by the candidate.",
    "One complete SEC response: 23 for the account and 2 for the title and the author, then the 0–4 Gaeilge deduction once. The scheme gives each mark as one total, with no points, scale or sample answers, so each is marked as a whole. The optional text is open content chosen by the candidate."],
  ["plain no band (PE)", "pe-2022-hl-deferred-q9a rubric.criteria[0].guidance[0]",
    "Name the physical activity. The scheme prints no band for this part, only an example, in soccer a player will demonstrate integrity by shaking their opponent’s hand and obeying the rules of the game regardless of the performance or result.",
    "Name the physical activity. The scheme gives no bands for this part, only an example: in soccer a player will demonstrate integrity by shaking their opponent’s hand and obeying the rules of the game regardless of the performance or result."],
  ["hide own card", "bus-2022-hl-deferred-s1-q7ii rubric.guidance[0]",
    "The scheme restates this part as “Outline two protectionist measures that are used by government/trading blocs.”; the card follows the paper.",
    "The scheme restates this part as “Outline two protectionist measures that are used by government/trading blocs.”"],
  ["keep: inferred but not stated", "ru-2023-hl-c1-1-i rubric.taskRequirements[2]",
    "Where an element of an answer is inferred but not stated, do not award marks for that element.",
    "Where an element of an answer is inferred but not stated, do not award marks for that element."],
  ["keep: scheme bracket", "chem-2017-hl-q7-e rows[1].contextNote",
    "The scheme adds: [WOULD and EXPLAIN linked; order of answering parts unimportant; WOULD marks may be awarded if correct response to WOULD is inferred in correct EXPLAIN statement.]",
    "The scheme adds: [WOULD and EXPLAIN linked; order of answering parts unimportant; WOULD marks may be awarded if correct response to WOULD is inferred in correct EXPLAIN statement.]"],
  ["keep: exam words (Physics stem)", "phys-2024-hl-q12-b-viii stem",
    "The induction coil was invented by Dr Nicolas Callan in 1836.",
    "The induction coil was invented by Dr Nicolas Callan in 1836."],
  ["keep: exam words (History stem)", "hist-2023-ol-em-s3t3a-q1 stem",
    "On hearing that a telescope had been invented in Flanders, Galileo Galilei decided to make a better one for his own use, as he tells his brother-in-law in this edited extract from a letter (dated 29 August 1604). Read it and answer the questions which follow.\n\nIt is now nearly two months since the news of a spy-glass [telescope] by which very distant things could be made to look quite close. I made one that surpassed the original.\nWhen word of this reached Venice, I was ordered to demonstrate it before the entire Senate. Such was the senators’ amazement that, though old, several gentlemen have climbed the stairs of the highest campaniles [bell towers] to view ships at sea two hours earlier than they would have been visible before my telescope.\nFor the effect of this instrument is to represent an object that is, for example, fifty miles away, as large and as near as if it were only five.",
    "On hearing that a telescope had been invented in Flanders, Galileo Galilei decided to make a better one for his own use, as he tells his brother-in-law in this edited extract from a letter (dated 29 August 1604). Read it and answer the questions which follow.\n\nIt is now nearly two months since the news of a spy-glass [telescope] by which very distant things could be made to look quite close. I made one that surpassed the original.\nWhen word of this reached Venice, I was ordered to demonstrate it before the entire Senate. Such was the senators’ amazement that, though old, several gentlemen have climbed the stairs of the highest campaniles [bell towers] to view ships at sea two hours earlier than they would have been visible before my telescope.\nFor the effect of this instrument is to represent an object that is, for example, fifty miles away, as large and as near as if it were only five."],
  ["keep: advice to the student (Construction)", "cons-2015-hl-q8-a rows[0].contextNote",
    "Award the best NINE acceptable system details, each sketch 3 plus annotation 1, capped at 36. The source menu includes stove; radiator flow/return; radiators; zone valves and thermostats; header/expansion/storage tank and feeds; expansion pipe/vessel; primary flow/return; pump/valves; solar collector, flow/return and pump; twin-coil cylinder; control panel; expansion and temperature-reducing vessels. Preserve both heat sources, two independently controlled zones and six radiators. For the optional pump/valves criterion, any two applicable radiator/isolating/drain-off components satisfy that ONE detail; do not award an extra 4 marks per item. Notes on the source diagram identify zone thermostats T1/T2 although the drawn labels repeat T2; retain two independent controls.",
    "Award the best NINE acceptable system details, each sketch 3 plus annotation 1, capped at 36. The source menu includes stove; radiator flow/return; radiators; zone valves and thermostats; header/expansion/storage tank and feeds; expansion pipe/vessel; primary flow/return; pump/valves; solar collector, flow/return and pump; twin-coil cylinder; control panel; expansion and temperature-reducing vessels. Preserve both heat sources, two independently controlled zones and six radiators. For the optional pump/valves criterion, any two applicable radiator/isolating/drain-off components satisfy that ONE detail; do not award an extra 4 marks per item. Notes on the source diagram identify zone thermostats T1/T2 although the drawn labels repeat T2; retain two independent controls."],
  ["keep: advice to the student (Maths)", "maths-2024-hl-deferred-p2-q2-b figure.sourceNote",
    "The seven printed points are examples. Any two distinct points on (x − 9)² + (y + 2)² = 52, other than the given (3, −6), answer the question. Keep both points in one response.",
    "The seven printed points are examples. Any two distinct points on (x − 9)² + (y + 2)² = 52, other than the given (3, −6), answer the question. Keep both points in one response."],];

describe('studentNote: one real string per shape', () => {
  test.each(EXAMPLES)('%s (%s)', (_label, _where, before, after) => {
    expect(studentNote(before)).toBe(after);
  });

  test('every shape is in the table, and each named shape has an example', () => {
    const actions = new Set(NOTE_SHAPES.map(shape => shape.action));
    expect([...actions].sort()).toEqual(['hide', 'keep', 'once', 'plain', 'relabel']);
    // Idempotent: a note already shown to a student does not change again.
    for (const [, , , after] of EXAMPLES) if (after) expect(studentNote(after)).toBe(after);
  });
});

type Seen = { field: string; text: string };

/** Every note a student can read on the session screen, by field path, in a fixed order. */
function* routedFields(card: SecCard): Generator<Seen> {
  const c = card as unknown as Record<string, any>;
  const rubric = (c.rubric ?? {}) as Record<string, any>;
  if ('markingGuideNote' in rubric) yield { field: 'rubric.markingGuideNote', text: rubric.markingGuideNote ?? '' };
  if ('allocationNote' in rubric) yield { field: 'rubric.allocationNote', text: rubric.allocationNote ?? '' };
  for (const key of ['taskRequirements', 'practiceNotes', 'guidance']) {
    for (const [i, text] of (Array.isArray(rubric[key]) ? rubric[key] : []).entries()) if (typeof text === 'string') yield { field: `rubric.${key}[${i}]`, text };
  }
  for (const [ci, criterion] of (Array.isArray(rubric.criteria) ? rubric.criteria : []).entries()) {
    for (const [i, text] of (Array.isArray(criterion?.guidance) ? criterion.guidance : []).entries()) if (typeof text === 'string') yield { field: `rubric.criteria[${ci}].guidance[${i}]`, text };
  }
  if (typeof c.sourceMaterial?.presentationNote === 'string') yield { field: 'sourceMaterial.presentationNote', text: c.sourceMaterial.presentationNote };
  for (const [i, source] of (c.additionalSourceMaterials ?? []).entries()) if (typeof source?.presentationNote === 'string') yield { field: `additionalSourceMaterials[${i}].presentationNote`, text: source.presentationNote };
  if (c.mathematicsScale && 'markingNote' in c.mathematicsScale) yield { field: 'mathematicsScale.markingNote', text: c.mathematicsScale.markingNote ?? '' };
  if (c.figure && 'sourceNote' in c.figure) yield { field: 'figure.sourceNote', text: c.figure.sourceNote ?? '' };
  if (typeof c.questionBonus?.contextNote === 'string') yield { field: 'questionBonus.contextNote', text: c.questionBonus.contextNote };
  if (typeof c.stem === 'string') yield { field: 'stem', text: c.stem };
  for (const [i, row] of (Array.isArray(c.rows) ? c.rows : []).entries()) yield { field: `rows[${i}].contextNote`, text: row.contextNote ?? '' };
  for (const [v, variant] of (c.answerVariants ?? []).entries()) {
    for (const [i, row] of (variant.rows ?? []).entries()) yield { field: `answerVariants[${v}].rows[${i}].contextNote`, text: row.contextNote ?? '' };
  }
}

const rowSets = (card: SecCard): Array<readonly MarkRow[]> => {
  const c = card as unknown as { rows?: MarkRow[]; answerVariants?: Array<{ rows: MarkRow[] }> };
  return [c.rows, ...(c.answerVariants ?? []).map(variant => variant.rows)].filter((rows): rows is MarkRow[] => Array.isArray(rows));
};

const SHOWN_SHAPES = NOTE_SHAPES.filter(shape => shape.action === 'hide' || shape.action === 'plain' || shape.action === 'relabel');
const KEEP = NOTE_SHAPES.find(shape => shape.action === 'keep')!.find;
const KEEP_LINE = /The scheme prints no answer (?:here|for this part)[^.]*\./;
/** The only stems with a builder's sentence in them (Japanese 2010 HL Section 2, 2013 HL listening A). */
const STEMS_WITH_BUILDER_WORDS = [
  'ja-2010-hl-2a-1', 'ja-2010-hl-2a-2', 'ja-2010-hl-2b-1', 'ja-2010-hl-2b-2', 'ja-2010-hl-2b-3', 'ja-2010-hl-2b-4',
  'ja-2010-hl-2c-1', 'ja-2010-hl-2c-2', 'ja-2010-hl-2c-3', 'ja-2010-hl-2d-1', 'ja-2010-hl-2d-2', 'ja-2013-hl-la',
];

describe('the card as a student sees it (studentCard), over every deck', () => {
  test('nothing a student sees still reads as a builder note; the approved line, the question and the rows stay', async () => {
    const left: string[] = [];
    const keepBroken: string[] = [];
    const stemsChanged: string[] = [];
    const onceLost: string[] = [];
    const onceTwice: string[] = [];
    const listItemsDropped: string[] = [];
    let strings = 0, changed = 0, keep = 0, repeatedRowSets = 0, cardsSeen = 0;
    for (const subject of SUBJECTS) {
      for (const level of LEVELS) {
        const cards: SecCard[] = await loadCards(subject.id, level);
        for (const card of cards) {
          cardsSeen++;
          const shown = studentCard(card);
          expect(studentCard(card)).toBe(shown); // one object per card
          const before = [...routedFields(card)];
          const after = [...routedFields(shown)];
          if (before.length !== after.length) listItemsDropped.push(card.id);
          before.forEach((seen, i) => {
            if (!seen.text) return;
            const text = after[i]?.field === seen.field ? after[i].text : null;
            strings++;
            if (text !== seen.text) changed++;
            if (seen.field === 'stem' && text !== seen.text) stemsChanged.push(card.id);
            if (KEEP.test(seen.text)) {
              keep++;
              const line = seen.text.match(KEEP_LINE)?.[0];
              if (!line || !text?.includes(line)) keepBroken.push(`${card.id} ${seen.field}`);
            }
            if (!text) return;
            for (const shape of SHOWN_SHAPES) if (shape.find.test(text)) left.push(`${card.id} ${seen.field} [${shape.shape}]: ${text.slice(0, 160)}`);
          });
          const shownSets = rowSets(shown);
          rowSets(card).forEach((rows, s) => {
            expect(shownSets[s].map(row => [row.id, row.marks])).toEqual(rows.map(row => [row.id, row.marks]));
            const languageShownBelow = Boolean((card as { answerLanguageRule?: { sourceText?: string } }).answerLanguageRule?.sourceText);
            for (const span of [LANGUAGE_RULE_SPAN, MATHS_LABEL_SPAN]) {
              const was = rows.flatMap(row => row.contextNote?.match(span) ?? []);
              if (was.length > 1) repeatedRowSets++;
              const now = shownSets[s].flatMap(row => row.contextNote?.match(span) ?? []);
              for (const words of new Set(was)) {
                const times = now.filter(text => text === words).length;
                if (times === 0 && !(span === LANGUAGE_RULE_SPAN && languageShownBelow)) onceLost.push(`${card.id}: ${words.slice(0, 80)}`);
                if (times > 1) onceTwice.push(`${card.id}: ${words.slice(0, 80)}`);
              }
            }
          });
        }
      }
    }
    expect(listItemsDropped, 'no note list loses an item (requirement checks are kept by index)').toEqual([]);
    expect(left, `${left.length} strings still read as builder notes`).toEqual([]);
    expect(keepBroken, 'the approved "no answer" line must show unchanged').toEqual([]);
    expect(onceLost, 'a repeated line must still show once').toEqual([]);
    expect(onceTwice, 'a repeated line shows once').toEqual([]);
    expect(stemsChanged.sort()).toEqual([...STEMS_WITH_BUILDER_WORDS].sort());
    // Floors on the export of main 08ebc2413 (80,356 cards).
    expect(cardsSeen).toBeGreaterThan(75_000);
    expect(strings).toBeGreaterThan(250_000);
    expect(changed).toBeGreaterThan(4_000);
    expect(keep).toBeGreaterThan(1_300);
    expect(repeatedRowSets).toBeGreaterThan(0);
  }, 900_000);
});
