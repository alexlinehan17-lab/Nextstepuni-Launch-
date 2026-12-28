import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const card = (part: string) => {
  const found = CARDS.find(c => c.id === `clas-2026-ol-${part}`);
  if (!found || !isPointCard(found)) throw new Error(`Missing point card: ${part}`);
  return found;
};

describe('Classical Studies 2026 Ordinary priced additions', () => {
  it('keeps the complete true/false question and binds all three four-mark verdicts', () => {
    const c = card('q4b');
    expect(c.questionText).toContain('(i) A stele is a carved piece of stone used to identify a grave.');
    expect(c.questionText).toContain('(ii) Male relatives were responsible for preparing the corpse for burial.');
    expect(c.questionText).toContain('(iii) A lekythos is a type of vase used in funerary rites.');
    expect(c.questionText).toContain('ticking (✓)');
    expect(c.rows.map(r => [r.verbatim, r.marks])).toEqual([
      ['(i) True', 4], ['(ii) False', 4], ['(iii) True', 4],
    ]);
    expect(marksClaimed(c, { 'r-i': 'yes', 'r-iii': 'yes' })).toBe(8);
    expect(marksClaimed(c, { 'r-i': 'yes', 'r-ii': 'yes', 'r-iii': 'yes' })).toBe(12);
    for (let mask = 0; mask < 8; mask++) {
      const claims = Object.fromEntries(c.rows.map((row, i) => [row.id, mask & (1 << i) ? 'yes' as const : 'no' as const]));
      expect(marksClaimed(c, claims)).toBe(mask.toString(2).replaceAll('0', '').length * 4);
    }
  });

  it('uses the complete inspected blank grid as the question before reveal', () => {
    const c = card('q4b');
    if (c.kind !== 'question') throw new Error('The three verdicts remain one question');
    expect(c.questionFigure?.includesPrompt).toBe(true);
    expect(c.questionFigure?.src).toBe('/exam-figures/classical-studies/classical-studies-2026-ol-q4b-true-false.png');
    expect(c.questionFigure?.alt).toContain('six blank answer boxes');
    expect(c.questionFigure?.alt).toContain('ticking (✓)');
    expect(c.questionFigure?.alt).not.toContain('(ii) False');
    expect(c.questionFigure?.solution).toBeUndefined();
    expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.415, 0.91, 0.53]]);
  });

  it('scores distinct theatre features on the exact cumulative4+3+3 ladder', () => {
    const c = card('q6a');
    const row = c.rows[0];
    expect(row.kind).toBe('criterion');
    expect(row.group).toBeUndefined();
    expect(row.permittedMarks).toEqual([0, 4, 7, 10]);
    expect(row.contextNote).toBe('(4+3+3 marks, in any order)');
    expect(row.verbatim).toBe('e.g.: tiered seats, theatron, stage, skene, etc.');
    for (const mark of [0, 4, 7, 10]) expect(marksClaimed(c, { 'distinct-features': mark })).toBe(mark);
    for (const mark of [-1, 1, 2, 3, 5, 6, 8, 9, 11]) expect(marksClaimed(c, { 'distinct-features': mark })).toBe(0);
    expect(marksClaimed(c, { 'r-1': 'yes' }, { 'r-1': [0, 1, 2] })).toBe(0);
  });

  it('shows example answers once while retaining each published allocation rule', () => {
    expect(card('q1a').rows[0].contextNote).toBeUndefined();
    expect(card('q4b').rows.every(row => !row.contextNote)).toBe(true);
    for (const part of ['q1b', 'q3b', 'q7a', 'q7b']) {
      const row = card(part).rows[0];
      expect(row.contextNote).not.toContain('e.g.:');
      expect(row.contextNote).toMatch(/marks/);
      expect(row.group!.options.every(option => !row.contextNote!.includes(option))).toBe(true);
    }
  });

  it('retains the scheme’s non-exhaustive examples and their distinct limits', () => {
    for (const [part, count, marks] of [
      ['q1b', 2, 4], ['q3b', 3, 3], ['q7a', 1, 4], ['q7b', 2, 4],
    ] as const) {
      const row = card(part).rows[0];
      expect(row.openList).toBe(true);
      expect(row.verbatim.startsWith(row.group!.options[0])).toBe(true);
      expect(row.group?.claimMax).toBe(count);
      expect(row.group?.perOption).toBe(marks);
    }
    // This metadata check does not claim that the current menu UI supports
    // unlisted responses. The shared renderer's open-list gap remains a release dependency.
  });

  it('uses the inspected Paper X pages, including both buildings in the comparison', () => {
    for (const [part, page] of [['q1a', 1], ['q1b', 1], ['q3b', 3], ['q6a', 5], ['q7a', 6], ['q7b', 6]] as const) {
      expect(card(part).sourceMaterial?.sourceFileid).toBe('LC008GLP004BV');
      expect(card(part).sourceMaterial?.pages).toEqual([page]);
    }
    expect(card('q7b').stem).toContain('Image K shows a photograph of the Aviva Stadium in Dublin.');
    expect(card('q4b').sourceMaterial?.sourceFileid).toBe('LC008GLP000EV');
    expect(card('q4b').sourceMaterial?.pages).toEqual([6]);
  });

  it('reconciles all seven printed totals', () => {
    const additions = ['q1a', 'q1b', 'q3b', 'q4b', 'q6a', 'q7a', 'q7b'].map(card);
    expect(additions).toHaveLength(7);
    expect(additions.reduce((n, c) => n + c.totalMarks, 0)).toBe(55);
    for (const c of additions) expect(tariffReconciles(c), c.id).toBe(true);
  });

  it('keeps neighbouring parts and their images outside each card boundary', () => {
    for (const c of ['q1a', 'q1b', 'q3b', 'q4b', 'q6a', 'q7a', 'q7b'].map(card)) {
      expect(c.sourceMaterial?.regions).toHaveLength(1);
    }
    // Source page 5's upper panel belongs to Q5 (Crito); Q6 needs only I below.
    expect(card('q6a').sourceMaterial!.regions![0][1]).toBeGreaterThan(0.47);
    // Q3(b) asks about D alone; the lower Image E belongs to other parts.
    expect(card('q3b').stem).toBeUndefined();
    expect(card('q3b').sourceMaterial!.regions![0][3]).toBeLessThan(0.54);
    // Only the comparison needs K. Never strip it from the comparison itself.
    expect(card('q7a').stem).toBe('Image J shows a reconstruction of the Colosseum in Rome.');
    expect(card('q7a').sourceMaterial!.regions![0][3]).toBeLessThan(0.53);
    expect(card('q7b').sourceMaterial!.regions![0][3]).toBeGreaterThan(0.89);
    // The full true/false grid sits between the unrelated (a) and (c) prompts.
    const table = card('q4b').sourceMaterial!.regions![0];
    expect(table[1]).toBeGreaterThan(0.41);
    expect(table[3]).toBeLessThan(0.54);
    expect(card('q4b').questionText).not.toMatch(/grief of the mourners|most interesting/);
  });
});
