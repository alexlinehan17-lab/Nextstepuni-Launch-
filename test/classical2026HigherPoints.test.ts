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
      expect((card.questionFigure ?? card.figure)?.src).toMatch(/classical-studies-2026-hl-/);
      expect(tariffReconciles(card)).toBe(true);
    }
    expect(find('b').questionFigure).toEqual(find('a').questionFigure);
    expect(find('b').figure?.solution).toBeUndefined();
    expect(find('b').figure?.src).toContain('matching-table');
    expect(find('a').questionFigure?.src).toContain('image-c');
    expect(find('a').questionFigure?.includesPrompt).toBe(false);
    expect(find('b').figure?.alt).toContain('four Roman Name cells are blank');
    expect(find('b').figure?.alt).not.toMatch(/Mars|Juno|Venus|Apollo/);
  });
});

describe('Classical 2026 Higher separately marked identification responses', () => {
  it.each([
    ['q2a-feature', 'State the name of the architectural feature in Image B', 'Caryatid', 2],
    ['q2a-temple', 'State the name of the temple it comes from.', 'Erechtheion', 2],
    ['q4a-speaker', 'Who is the speaker of this passage', 'Achilles', 1],
    ['q4a-addressee', 'who is being addressed?', 'Odysseus', 1],
  ] as const)('scores only %s at its separate published allocation', (suffix, question, answer, marks) => {
    const card = CARDS.find(c => c.id === `clas-2026-hl-${suffix}`);
    if (!card || !isPointCard(card)) throw new Error(`Missing ${suffix}`);
    expect(card.questionText).toBe(question);
    expect(card.rows.map(r => [r.verbatim, r.marks])).toEqual([[answer, marks]]);
    expect(card.totalMarks).toBe(marks);
    expect(marksClaimed(card, { 'r-1': 'no' })).toBe(0);
    expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(marks);
    expect(tariffReconciles(card)).toBe(true);
    expect(card.questionText).not.toContain(' and ');
  });

  it('keeps the complete required passage without its neighbouring theme question or other answer', () => {
    const cards = CARDS.filter(c => c.id.startsWith('clas-2026-hl-q4a-'));
    expect(cards).toHaveLength(2);
    for (const card of cards) {
      expect(card.stem).toMatch(/^Read the passage below from Book 11 of the Odyssey\.\n\n‘Don’t say a word,/);
      expect(card.stem).toContain('does he still rule among the Myrmidons');
      expect(card.stem).toMatch(/supersede him would soon have me to deal with.’$/);
      expect(card.stem).not.toMatch(/Identify one theme|Speaker:|Addressee:|Achilles|Odysseus/);
      expect(card.sourceMaterial?.sourceFileid).toBe('LC008ALP000EV');
      expect(card.sourceMaterial?.pages).toEqual([6]);
      expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.09, 0.91, 0.305]]);
    }
    expect(cards[0].stem).toBe(cards[1].stem);
  });

  it('keeps both views of Image B with each architectural identification response', () => {
    const cards = CARDS.filter(c => c.id.startsWith('clas-2026-hl-q2a-'));
    expect(cards).toHaveLength(2);
    for (const card of cards) {
      if (card.kind !== 'question') throw new Error('Image B identification must remain a question card');
      expect(card.stem).toBe('Image B shows the front and back of an architectural feature from a Greek temple.');
      expect(card.sourceMaterial?.pages).toEqual([2]);
      expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.115, 0.89, 0.825]]);
      expect(card.questionFigure?.src).toContain('p02-image-b');
      expect(card.questionFigure?.alt).not.toMatch(/Caryatid|Erechtheion/);
      expect(card.questionFigure?.includesPrompt).toBe(false);
    }
  });
});
