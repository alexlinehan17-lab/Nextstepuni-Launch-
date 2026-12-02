import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = () => {
  const c = CARDS.find(card => card.id === 'clas-2026-hl-q11a');
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error('Missing Q11(a)');
  return c;
};

describe('Classical 2026 Higher Odyssey extended response', () => {
  it('assesses the whole discussion on all five original bands, with explicit zero', () => {
    const c = find();
    expect(tariffReconciles(c)).toBe(true);
    expect(c.totalMarks).toBe(40);
    expect(c.rows).toHaveLength(1);
    expect(c.rows[0].kind).toBe('criterion');
    expect(c.rows[0].parts).toBeUndefined();
    expect(c.rows[0].permittedMarks).toEqual(Array.from({ length: 41 }, (_, i) => i));
    for (let mark = -1; mark <= 41; mark++) {
      expect(marksClaimed(c, { discussion: mark })).toBe(mark >= 0 && mark <= 40 ? mark : 0);
    }
    expect(marksClaimed(c, { discussion: 20.5 })).toBe(0);
    expect(marksClaimed(c, { discussion: 40, extra: 40 })).toBe(40);
    const note = c.rows[0].contextNote ?? '';
    for (const band of ['36-40 Excellent / Comprehensive', '31-35 Very Good / Full',
      '21-30 Good / Partial', '11-20 Basic', '1-10 Very Basic']) expect(note).toContain(band);
    expect(note).toContain('All ideas and/or points are purposeful and relevant.');
    expect(note).toContain('Most or all aspects of the question are not addressed, and there is no structure.');
    expect(note).toContain('Most or all ideas/ points lack purpose and relevance.');
    expect(note).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
    expect(note).not.toContain('Development of Material');
  });

  it('keeps the complete quotation and only the separately priced question', () => {
    const c = find();
    expect(c.questionText).toBe('Discuss how certain characters in the Odyssey ‘suffer because of their own recklessness’.');
    expect(c.stem).toBe('‘How surprising that men blame the gods, and say their troubles come from us, though they, through their own recklessness, find suffering beyond what is fated.’\n\n- Zeus, the Odyssey');
    expect(c.sourceMaterial?.pages).toEqual([17]);
    expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.162, 0.91, 0.267]]);
    expect(c.topicId).toBe('classical-studies-0-3');
    expect(c.questionRef).toBe('2026 HL Q11(a)');
    expect(c.questionText).not.toMatch(/Evaluate|120 marks|Leaving Certificate/);
    expect(c.rows[0].verbatim).toBe('A discussion of the statement, supported by specific, accurate, and relevant examples of characters in the Odyssey.');
  });
});
