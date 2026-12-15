/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
/* Junior Cycle Irish (T2): the Irish lane's deck, built from
 * scripts/markbank/authoring/jc_irish_sittings.json by jc_irish_cards.py and
 * build-deck. The listening questions (Roinn A, Questions 1 to 3) have no card
 * until their recordings are hosted; every other printed part has one. */
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/jc-irish/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/jc-irish/ordinary';
import PICTURES from '../components/MarkBank/cards/pictures/jc-irish.json';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';

type Card = (typeof HIGHER)[number] & Record<string, unknown>;
type Criterion = { id: string; maxMarks: number; permittedMarks: number[]; bands?: { label: string; marks: number[] }[] };
const all = [...HIGHER, ...ORDINARY] as Card[];
const sitting = (cards: Card[], year: number) => cards.filter(card => card.year === year);
const question = (card: Card) => Number(/Q(\d+)/.exec(String(card.questionRef))![1]);

describe('Junior Cycle Irish 2026', () => {
  it('cards every Roinn B part at both levels and no listening part yet', () => {
    expect(sitting(HIGHER as Card[], 2026)).toHaveLength(18);
    expect(sitting(ORDINARY as Card[], 2026)).toHaveLength(24);
    for (const card of sitting(all, 2026)) {
      expect(card.section, card.id).toBe('B');
      expect(question(card), card.id).toBeGreaterThanOrEqual(4);
    }
  });

  it('opens each card on its own Irish-version paper', () => {
    for (const card of sitting(HIGHER as Card[], 2026)) expect(card.paperFileid, card.id).toBe('JC001ALP000IV');
    for (const card of sitting(ORDINARY as Card[], 2026)) expect(card.paperFileid, card.id).toBe('JC001GLP000IV');
  });

  it('adds up, question by question, to the marks the paper prints for Roinn B', () => {
    const byQuestion = (cards: Card[]) => cards.reduce<Record<number, number>>((sum, card) => {
      sum[question(card)] = (sum[question(card)] ?? 0) + Number(card.totalMarks);
      return sum;
    }, {});
    expect(byQuestion(sitting(HIGHER as Card[], 2026))).toEqual({ 4: 65, 5: 40, 6: 50, 7: 10, 8: 25, 9: 10, 10: 25 });
    expect(byQuestion(sitting(ORDINARY as Card[], 2026))).toEqual({ 4: 20, 5: 20, 6: 30, 7: 80, 8: 25, 9: 35 });
  });

  it('keeps Higher Q5(a) and (b) on one card, each with its own marks', () => {
    const joined = all.find(card => card.id === 'jc-irish-2026-hl-q5-ab')!;
    expect(joined.questionRef).toBe('2026 HL Q5(a)–(b)');
    const criteria = (joined.rubric as { criteria: Criterion[] }).criteria;
    expect(criteria.map(c => [c.id, c.maxMarks])).toEqual([['teideal', 1], ['udar', 1], ['a', 10], ['b-tuairim', 2], ['b-forbairt', 6]]);
    expect(all.some(card => /^jc-irish-2026-hl-q5-[ab]$/.test(card.id))).toBe(false);
  });

  it('marks every grid in whole marks from 0 to its maximum, the criteria adding to the card', () => {
    const lowest: Record<string, number> = {};
    for (const card of all.filter(c => c.rubric)) {
      const criteria = (card.rubric as { criteria: Criterion[] }).criteria;
      expect(criteria.reduce((sum, c) => sum + c.maxMarks, 0), card.id).toBe(card.totalMarks);
      for (const c of criteria) {
        expect(c.permittedMarks, `${card.id} ${c.id}`).toEqual(Array.from({ length: c.maxMarks + 1 }, (_, i) => i));
        if (!c.bands) continue;
        // The printed bands cover every mark once from their lowest printed mark to the maximum; marks below the
        // lowest band stay placeable (permittedMarks) and no band is made up for them.
        const covered = c.bands.flatMap(b => b.marks).sort((x, y) => x - y);
        expect(covered, `${card.id} ${c.id}`).toEqual(c.permittedMarks.slice(covered[0]));
        if (covered[0] > 0) lowest[`${card.id} ${c.id}`] = covered[0];
      }
    }
    // The four 2026 Higher grids whose lowest printed band starts above 0 are drawn as bands (desk, 15 Dec 2026).
    expect(lowest).toEqual({
      'jc-irish-2026-hl-q5-ab b-forbairt': 1,
      'jc-irish-2026-hl-q6 blag': 5,
      'jc-irish-2026-hl-q9-b cuis': 1,
      'jc-irish-2026-hl-q10-b miniu': 2,
    });
    const forbairt = (all.find(c => c.id === 'jc-irish-2026-hl-q5-ab')!.rubric as { criteria: Criterion[] }).criteria
      .find(c => c.id === 'b-forbairt')!;
    expect(forbairt.bands!.map(b => [b.label, b.marks])).toEqual([
      ['Forbairt mhaith ar an mothúchán', [5, 6]], ['Forbairt réasúnta ar an mothúchán', [3, 4]], ['Forbairt lag ar an mothúchán', [1, 2]]]);
    expect(rubricLanguage('jc-irish')).toBe('Irish');
  });

  it('lifts the gap-fill answers and the tick-box options exactly as printed, fadas and all', () => {
    const gaps = all.find(card => card.id === 'jc-irish-2026-hl-q7-a')!;
    expect((gaps.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['Cuirfidh', 'go', 'insíonn', 'dúinn', 'bháisteach']);
    expect(all.find(card => card.id === 'jc-irish-2026-ol-q6-a')!.questionChoices)
      .toEqual(['19 Meitheamh 2026', '20 Meitheamh 2026', '21 Meitheamh 2026']);
    expect(all.find(card => card.id === 'jc-irish-2026-ol-q7-a')!.questionChoices).toEqual(['1992', '1997', '1996']);
  });

  it('draws on the card the pictures a question asks about', () => {
    expect(Object.keys(PICTURES.cards).sort())
      .toEqual(['jc-irish-2026-hl-q6', 'jc-irish-2026-ol-q8-a', 'jc-irish-2026-ol-q8-b', 'jc-irish-2026-ol-q9']);
  });

  it('files every card under a Junior Cycle Irish topic', () => {
    for (const card of all) expect(card.topicId, card.id).toMatch(/^jc-irish-\d-\d$/);
  });
});
