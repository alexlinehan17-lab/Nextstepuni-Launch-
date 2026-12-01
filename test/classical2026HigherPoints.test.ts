import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (part: string) => {
  const card = CARDS.find(c => c.id === `clas-2026-hl-q3${part}`);
  if (!card || !isPointCard(card) || card.kind !== 'question') throw new Error(`Missing Q3(${part})`);
  return card;
};

describe('Classical 2026 Higher Roman mythology tasks', () => {
  it('marks either named boy independently at the published one mark', () => {
    const card = find('a');
    expect(card.questionText).toBe('Name the two boys shown in Image C.');
    expect(card.rows.map(row => [row.verbatim, row.marks])).toEqual([['Romulus', 1], ['Remus', 1]]);
    expect(card.questionText).not.toContain('wikipedia');
    for (let mask = 0; mask < 4; mask++) {
      const claims = Object.fromEntries(card.rows.map((row, i) => [row.id, mask & (1 << i) ? 'yes' as const : 'no' as const]));
      expect(marksClaimed(card, claims)).toBe((mask & 1 ? 1 : 0) + (mask & 2 ? 1 : 0));
    }
  });

  it('keeps the whole matching task and associates each answer with its own description', () => {
    const card = find('b');
    expect(card.questionText).toBe('Write the Roman name of each god/ goddess next to their description in the table below.');
    expect(card.rows.map(row => [row.contextNote, row.verbatim, row.marks])).toEqual([
      ['The god who fathered the boys in Image C.', 'Mars', 1],
      ['Aeneas’ greatest divine enemy; she hates the Trojans.', 'Juno', 1],
      ['Aeneas’ mother.', 'Venus', 1],
      ['The Sybil of Cumae is this god’s priestess.', 'Apollo', 1],
    ]);
    for (let mask = 0; mask < 16; mask++) {
      const claims = Object.fromEntries(card.rows.map((row, i) => [row.id, mask & (1 << i) ? 'yes' as const : 'no' as const]));
      expect(marksClaimed(card, claims)).toBe(mask.toString(2).replaceAll('0', '').length);
    }
    expect(CARDS.filter(c => c.year === 2026 && c.questionRef.includes('Q3(b)'))).toHaveLength(1);
  });

  it('shows inspected print before reveal and keeps required Image C bounded', () => {
    for (const part of ['a', 'b']) {
      const card = find(part);
      expect(card.sourceMaterial?.sourceFileid).toBe('LC008ALP004BV');
      expect(card.sourceMaterial?.pages).toEqual([3]);
      expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.175, 0.915, 0.63]]);
      expect(card.stem).toBe('Image C shows a mosaic of a famous Roman myth.');
      expect(card.questionFigure?.includesPrompt).toBe(false);
      expect(card.questionFigure?.src).toMatch(/classical-studies-2026-hl-/);
      expect(tariffReconciles(card)).toBe(true);
    }
    expect(find('b').questionFigure?.src).toContain('matching-table');
    expect(find('a').questionFigure?.src).toContain('image-c');
    expect(find('b').questionFigure?.alt).toContain('four Roman Name cells are blank');
    expect(find('b').questionFigure?.alt).not.toMatch(/Mars|Juno|Venus|Apollo/);
  });
});
