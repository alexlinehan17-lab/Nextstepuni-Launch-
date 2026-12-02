import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (part: string) => {
  const c = CARDS.find(c => c.id === `clas-2026-hl-${part}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${part}`);
  return c;
};

describe('Classical 2026 Higher remaining Section A tasks', () => {
  it('keeps all six people as one choice with exactly two ten-mark responses', () => {
    const c = find('q7');
    expect(c.questionText).toBe('Briefly discuss the influence that any two of the following had on the life of Alexander or Caesar.\n• Hephaestion; Olympias; Cleitus the Black.\n• Mark Antony; Brutus; Cleopatra.');
    expect(c.totalMarks).toBe(20);
    expect(c.rows).toHaveLength(1);
    expect(c.rows[0].parts?.map(p => p.marks)).toEqual([10, 10]);
    expect(tariffReconciles(c)).toBe(true);
    expect(CARDS.filter(c => c.id.startsWith('clas-2026-hl-q7'))).toHaveLength(1);
    for (let a = -1; a <= 11; a++) for (let b = -1; b <= 11; b++) {
      expect(marksClaimed(c, { 'responses:person-1': a, 'responses:person-2': b }))
        .toBe((a >= 0 && a <= 10 ? a : 0) + (b >= 0 && b <= 10 ? b : 0));
    }
    expect(marksClaimed(c, { 'responses:person-1': 10, 'responses:person-2': 10, 'responses:person-3': 10 })).toBe(20);
    expect(marksClaimed(c, { 'responses:person-1': 1.5 })).toBe(0);
    expect(c.stem).toBeUndefined();
    expect(c.questionFigure).toBeUndefined();
    expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.14, 0.91, 0.2]]);
  });

  it.each([
    ['q8a', 7, [0, 2, 4, 7]], ['q8b', 1, [0, 1]],
    ['q8c', 12, Array.from({ length: 13 }, (_, i) => i)],
  ] as const)('uses only published awards for %s', (part, maximum, permitted) => {
    const c = find(part);
    expect(c.totalMarks).toBe(maximum);
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows[0].permittedMarks).toEqual(permitted);
    for (let mark = -1; mark <= maximum + 1; mark++) {
      expect(marksClaimed(c, { 'r-1': mark })).toBe((permitted as readonly number[]).includes(mark) ? mark : 0);
    }
    expect(marksClaimed(c, { 'r-1': 1.5 })).toBe(0);
    expect(c.rows[0].contextNote).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
  });

  it('retains the complete two-extract choice without importing neighbouring asks', () => {
    const a = find('q8a'), b = find('q8b'), c = find('q8c');
    expect(a.stem).toContain('Tick (✓) the box of your chosen extract.');
    expect(a.stem).toContain('Extract A: Alexander the Great by Plutarch ☐\n\nFor when');
    expect(a.stem).toContain('where he might win honour.\n\nExtract B: Julius Caesar by Plutarch ☐');
    expect(a.stem).toMatch(/the empire\.$/);
    expect(c.stem).toBe(a.stem + '\n\nContext from part (b):\nanother ancient author from your study of Alexander or Caesar.');
    expect(b.stem).toBe('Extract A: Alexander the Great by Plutarch\n\nExtract B: Julius Caesar by Plutarch');
    expect(b.rows[0].verbatim).toBe('any valid primary source.');
    for (const card of [a, b, c]) {
      expect(card.stem).not.toContain('What does this extract');
      expect(card.stem).not.toContain('Name another');
      expect(card.stem).not.toContain('How does this ancient author');
      expect(card.questionText).not.toMatch(/Leaving Certificate|\([abc]\)/);
    }
    expect(b.sourceMaterial?.pages).toEqual([11]);
    expect(b.sourceMaterial?.regions).toEqual([[0.09, 0.065, 0.91, 0.088]]);
    expect(a.sourceMaterial?.regions).toEqual([[0.09, 0.09, 0.91, 0.523]]);
    expect(c.sourceMaterial).toEqual(a.sourceMaterial);
  });
});
