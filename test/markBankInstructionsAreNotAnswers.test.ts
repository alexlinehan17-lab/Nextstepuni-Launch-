/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * What a scheme tells the examiner is not an answer, and an answer is not the question said again. The cards mended on
 * 26 December 2026, by family: the words stay on the card, with the rules, and the list holds only what a student can claim.
 */
import { describe, expect, it } from 'vitest';
import { FRENCH_READING_CARDS } from '../components/MarkBank/cards/french/reading';
import { FRENCH_LISTENING_CARDS } from '../components/MarkBank/cards/french/listening';
import { frenchAllocationMarks, frenchRowScoreId } from '../components/MarkBank/frenchRubric';
import { CARDS as IRISH_ORDINARY } from '../components/MarkBank/cards/irish/ordinary';
import { CARDS as IRISH_HIGHER } from '../components/MarkBank/cards/irish/higher';
import { CARDS as POLITICS_HIGHER } from '../components/MarkBank/cards/politics-and-society/higher';
import { CARDS as ITALIAN_ORDINARY } from '../components/MarkBank/cards/italian/ordinary';
import { CARDS as JC_GERMAN } from '../components/MarkBank/cards/jc-german/common';
import business from '../components/MarkBank/cards/business/rubric-authored.json';
import deferredBusiness from '../components/MarkBank/cards/business/deferred-authored.json';
import accounting from '../components/MarkBank/cards/accounting/authored.json';
import accountingRows from '../components/MarkBank/cards/accounting/rows.json';

const NOTE = /^(?:Note:\s*)?Award \d+ marks? (?:or 0 marks?|if (?:answer )?is partially correct)|clearly identifie[sd]|^Candidates may not be rewarded/i;

describe('an instruction to the examiner is never an answer to claim', () => {
  const french = [...FRENCH_READING_CARDS, ...FRENCH_LISTENING_CARDS];

  it('keeps French examiner notes among the rules', () => {
    for (const card of french) for (const row of card.rubric.allocation?.rows ?? []) expect(row.text, card.id).not.toMatch(NOTE);
  });

  it('places each 2011 to 2019 Ordinary Q8 point at half or full marks, and still reaches the total', () => {
    const cards = FRENCH_READING_CARDS.filter(card => /^fr-201[1-9]-ol-reading-a[34]-q8/.test(card.id));
    expect(cards).toHaveLength(20);
    for (const card of cards) {
      const allocation = card.rubric.allocation!;
      expect(card.rubric.answerGuide!.join(' '), card.id).not.toMatch(/partially correct/);
      expect(allocation.directions.some(note => /partially correct/.test(note)), card.id).toBe(true);
      const answers = allocation.rows.filter(row => row.marks >= 0);
      const deductions = allocation.rows.filter(row => row.marks < 0);
      expect(answers.every(row => row.marks === 4 && row.steps?.join() === '2,4'), card.id).toBe(true);
      const claims = Object.fromEntries(answers.map(row => [frenchRowScoreId(row.id), 4]));
      expect(frenchAllocationMarks(card.totalMarks, allocation, claims), card.id).toBe(card.totalMarks);
      if (card.id === 'fr-2018-ol-reading-a3-q8' || card.id === 'fr-2018-ol-reading-a4-q8') {
        expect(deductions, card.id).toEqual([
          { id: 'deduction-1', text: 'Penalise incorrect gender to a maximum of -1 mark.', marks: -1 },
        ]);
        const penalty = { [frenchRowScoreId('deduction-1')]: 1 };
        expect(frenchAllocationMarks(card.totalMarks, allocation, { ...claims, ...penalty }), card.id).toBe(card.totalMarks - 1);
      } else {
        expect(deductions, card.id).toEqual([]);
      }
      expect(frenchAllocationMarks(card.totalMarks, allocation, { [frenchRowScoreId('r1')]: 2 }), card.id).toBe(2);
    }
  });

  it('keeps Business examiner notes under the heading or under the list', () => {
    const cards = [...business.cards, ...deferredBusiness.cards] as Array<{ id: string; rubric: { expected?: { presentation?: string; items: Array<{ text: string }> } } }>;
    for (const card of cards) for (const item of card.rubric.expected?.items ?? []) {
      expect(item.text.trim(), card.id).not.toMatch(/^(?:Example required(?: for full marks)?[.:]?|Note:?|Accept (?:all|two) .*|Any relevant example)$/i);
    }
  });
});

describe('an answer starts where the question does', () => {
  const irish = (id: string) => [...IRISH_ORDINARY, ...IRISH_HIGHER].find(card => card.id === id) as unknown as
    { rubric: { criteria: Array<{ allocation?: { directions: string[]; parts: Array<{ samples?: string[]; rows: Array<{ text: string }> }> } }> } };

  it('shows the Irish answers the scheme prints where the row only says the question again', () => {
    expect(irish('irish-2026-ol-p2-poetry-3a-b-i-a').rubric.criteria[0].allocation!.parts[0].samples).toEqual(['An tEarrach…']);
    expect(irish('irish-2019-ol-p2-prose-2a-a-iii').rubric.criteria[0].allocation!.parts[0].samples).toHaveLength(4);
    expect(irish('irish-2024-ol-p2-prose-2a-a-i').rubric.criteria[0].allocation!.parts[0].samples?.[0]).toBe('Bhí an bhean chéile ag iarraidh ar Sheán an páipéar a chur síos');
    // A note to the examiner after the list is never one of the answers.
    const mended = [...IRISH_ORDINARY, ...IRISH_HIGHER].flatMap(card => (card as unknown as ReturnType<typeof irish>).rubric.criteria ?? []).flatMap(item => item.allocation?.parts ?? []).flatMap(part => part.samples ?? []);
    expect(mended.filter(text => /Nóta:|Treoir:/.test(text))).toEqual([]);
  });

  it('keeps the rule for a two-list Irish answer out of the list, and each answer under its own heading', () => {
    const { parts, directions } = irish('irish-2024-hl-p2-reading-a-q5-a').rubric.criteria[0].allocation!;
    expect(parts[0].rows.map(row => row.text.split(':')[0])).toEqual(['Seirbhísí iompair farraige', 'Seirbhísí iompair farraige', 'Seirbhísí iompair aeir', 'Seirbhísí iompair aeir']);
    expect(directions.some(note => note.startsWith('Glac le gealltanas amháin'))).toBe(true);
  });

  it('reads the last bullet of 2022 Politics Q2(d) as a rule', () => {
    const card = POLITICS_HIGHER.find(item => item.id === 'politics-2022-hl-q2-d') as unknown as { rubric: { allocation: { examples: string[]; directions: string[] } } };
    expect(card.rubric.allocation.examples).toHaveLength(3);
    expect(card.rubric.allocation.directions).toContain('Explanation includes an actual example plus description.');
  });

  it('gives the 2021 gross profit percentage before its reasons', () => {
    const row = (accountingRows.cards as Record<string, { rows: Array<{ text: string; marks: number }> }>)['acc-2022-hl-q5(c)'].rows[0];
    expect(row.text).toMatch(/^\(c\)\(i\) The gross profit percentage is 28\.21/);
    expect(row.marks).toBe(10);
  });

  it('shows a drawn answer as the scheme drew it, never its axis labels as a line to claim', () => {
    const rows = accountingRows.cards as Record<string, unknown>;
    expect(rows['acc-2023-hl-deferred-q8(a)(ii)']).toBeUndefined();
    expect(rows['acc-2014-hl-q8(a)(ii)']).toBeUndefined();
    const graph = accounting.cards.find(card => card.id === 'acc-2023-hl-deferred-q8(a)(ii)')!;
    expect(graph.schemeRegions[0]).toEqual({ p: 15, r: [0, 0.08, 1, 0.5] });
  });

  it('numbers every answer of a Business true or false table', () => {
    const expected = (id: string) => (business.cards as Array<{ id: string; rubric: { expected?: { items: Array<{ text: string }> } } }>)
      .find(card => card.id === id)!.rubric.expected!.items.map(item => item.text);
    expect(expected('bus-2011-hl-s1-q8')).toEqual(['1. True', '2. False', '3. True', '4. True', '5. False']);
    expect(expected('bus-2018-hl-s1-q9')).toEqual(['1. False', '2. False', '3. False', '4. True', '5. True']);
    expect(expected('bus-2024-hl-s1-q7')).toEqual(['1 True', '2 False', '3 False', '4 False', '5 True']);
  });
});

describe('a match question shows what is to be matched before the answers', () => {
  type Source = { displayInline?: boolean; pages: number[]; regions?: Array<{ p: number; r: number[] }> };
  const sources = (card: unknown) => {
    const { sourceMaterial, additionalSourceMaterials } = card as { sourceMaterial: Source; additionalSourceMaterials?: Source[] };
    return [sourceMaterial, ...(additionalSourceMaterials ?? [])];
  };

  it('draws the printed topics on the Italian Ordinary cards that send the student to the page before', () => {
    // 2010 prints its points and its topics on the one page its cards open.
    const cards = ITALIAN_ORDINARY.filter(card => /^it-20\d\d-ol-b\d(?:-b)?-[ae]-match$/.test(card.id) && card.year !== 2010);
    expect(cards).toHaveLength(20);
    for (const card of cards) {
      const [points, topics] = sources(card);
      expect(topics?.displayInline, card.id).toBe(true);
      expect(topics.pages, card.id).toEqual([points.pages[0] + 1]);
    }
  });

  it('keeps the phrases under the pictures on the German cards', () => {
    const foot = (id: string) => sources(JC_GERMAN.find(card => card.id === id)!)[0].regions![0].r[3];
    expect(foot('jc-german-2024-cl-q13')).toBeGreaterThan(0.75);
    expect(foot('jc-german-2024-cl-q18')).toBeGreaterThan(0.83);
    expect(foot('jc-german-2022-cl-q15')).toBeGreaterThan(0.76);
  });
});
