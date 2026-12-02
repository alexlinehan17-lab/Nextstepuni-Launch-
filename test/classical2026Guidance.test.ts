import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (part: string) => {
  const c = CARDS.find(c => c.id === `clas-2026-hl-${part}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${part}`);
  return c;
};

describe('Classical 2026 Higher complete-response guidance', () => {
  it.each([
    ['q1a', 8, [0, 4, 6, 8]], ['q1b', 12, Array.from({ length: 13 }, (_, i) => i)],
    ['q2b', 10, [0, 4, 8, 10]], ['q2c', 6, [0, 2, 4, 6]],
  ] as const)('uses only the published awards for %s', (part, maximum, awards) => {
    const c = find(part);
    expect(c.rows).toHaveLength(1);
    expect(c.rows[0].kind).toBe('criterion');
    expect(c.rows[0].permittedMarks).toEqual(awards);
    expect(c.totalMarks).toBe(maximum);
    expect(tariffReconciles(c)).toBe(true);
    for (let mark = -1; mark <= maximum + 1; mark++) {
      expect(marksClaimed(c, { 'r-1': mark })).toBe((awards as readonly number[]).includes(mark) ? mark : 0);
    }
    expect(marksClaimed(c, {})).toBe(0);
    expect(c.rows[0].contextNote).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
    expect(c.rows[0].group).toBeUndefined();
    expect(c.rows[0].openList).toBeUndefined();
  });

  it('keeps every printed positive band without inventing compulsory example ticks', () => {
    expect(find('q1a').rows[0].contextNote).toContain('8 marks: full, detailed.\n6 marks: partial, lacking detail.\n4 marks: very basic, generic, no detail');
    expect(find('q1b').rows[0].contextNote).toContain('11-12 marks: full, very good and detailed discussion of all three aspects.');
    expect(find('q1b').rows[0].contextNote).toContain('1-4 marks: very basic, lacking detail with reference to at least one aspect.');
    expect(find('q2b').rows[0].contextNote).toContain('4 marks: partial, generic answer.');
    expect(find('q2c').rows[0].contextNote).toContain('2 marks: generic answer.');
  });

  it('keeps only each own question and its required complete image', () => {
    expect(find('q1a').questionText).toBe('Outline the significance of the Temple of Vesta to ancient Roman society.');
    expect(find('q1b').questionText).toBe('Discuss the role, duties and expectations of the Vestal Virgins.');
    expect(find('q2b').questionText).toBe('Give a detailed description of Image B. Include key terms in your answer.');
    expect(find('q2c').questionText).toBe('How did this architectural feature contribute to the design of its temple?');
    for (const part of ['q1a', 'q1b', 'q2b', 'q2c']) {
      const c = find(part);
      expect(c.questionText).not.toMatch(/Leaving Certificate|\([abc]\)|Feature:|Temple:/);
      expect(c.questionFigure?.includesPrompt).toBe(false);
      expect(c.sourceMaterial?.sourceFileid).toBe('LC008ALP004BV');
      expect(c.sourceMaterial?.regions).toEqual([part.startsWith('q1') ? [0.09, 0.425, 0.91, 0.885] : [0.09, 0.115, 0.89, 0.825]]);
      expect(c.sourceMaterial?.pages).toEqual([part.startsWith('q1') ? 1 : 2]);
    }
  });
});
