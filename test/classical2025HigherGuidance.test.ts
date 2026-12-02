import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';
const find = (part: string) => {
  const c = CARDS.find(c => c.id === `clas-2025-hl-${part}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${part}`);
  return c;
};
describe('Classical 2025 Higher own-response guidance', () => {
  it.each([
    ['q2c', 14, Array.from({ length: 15 }, (_, i) => i)], ['q3b', 6, [0, 2, 4, 6]],
    ['q5a', 10, Array.from({ length: 11 }, (_, i) => i)], ['q5b', 10, [0, 4, 8, 10]],
    ['q8b', 10, [0, 4, 8, 10]], ['q9b', 10, [0, 4, 8, 10]],
  ] as const)('awards only the source-supported whole response for %s', (part, maximum, awards) => {
    const c = find(part); expect(c.rows).toHaveLength(1);
    expect(c.rows[0].kind).toBe('criterion'); expect(c.rows[0].permittedMarks).toEqual(awards);
    expect(c.totalMarks).toBe(maximum); expect(tariffReconciles(c)).toBe(true);
    for (let mark = -1; mark <= maximum + 1; mark += 0.5) {
      expect(marksClaimed(c, { response: mark })).toBe((awards as readonly number[]).includes(mark) ? mark : 0);
    }
    expect(marksClaimed(c, {})).toBe(0);
    expect(c.rows[0].parts).toBeUndefined(); expect(c.rows[0].group).toBeUndefined();
    expect(c.rows[0].contextNote).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
    expect(c.questionText).not.toMatch(/Leaving Certificate|Question \d|\([abc]\)|20 marks/);
  });
  it('retains the referred techniques without importing the earlier matching question', () => {
    const c = find('q2c'); expect(c.stem).toContain('1. epithet 2. simile 3. ecphrasis 4. in medias res');
    expect(c.stem).not.toMatch(/Complete the table|Give the name/);
    expect(c.questionFigure?.src).toContain('guidance-image-b.png');
    expect(c.rows[0].contextNote).toContain('12-14 marks – full; well-developed with evidence.');
    expect(c.rows[0].contextNote).toContain('1-5 marks – basic; one valid point');
  });
  it('keeps the complete shared Aeneid quote without importing speaker identification', () => {
    const c = find('q3b'); expect(c.stem).toContain('Since this trouble gnaws at my heart');
    expect(c.stem).toContain('Alba Longa… From this glorious source');
    expect(c.stem).toMatch(/empire with Ocean…$/); expect(c.stem).not.toMatch(/Speaker:|Addressee:|Who is the speaker/);
    expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.326, 0.91, 0.345]]);
  });
  it('preserves both entertainment images and the scheme’s conditions for both venues', () => {
    for (const key of ['q5a', 'q5b']) expect(find(key).questionFigure?.src).toContain('guidance-images-c-d.png');
    expect(find('q5a').rows[0].contextNote).toContain('addresses both forms of entertainment.');
    expect(find('q5b').rows[0].contextNote).toContain('reference to both (not nec. in equal amount).');
    expect(find('q5b').rows[0].contextNote).toContain('reference to at least one');
  });
  it('keeps both complete literary extracts and only the reliability question', () => {
    const c = find('q8b'); expect(c.stem).toContain('Extract A: Arrian, Alexander the Great ☐');
    expect(c.stem).toContain('sacrifice next day to whatever gods had shown the signs and the way to undo the knot.');
    expect(c.stem).toContain('Extract B: Plutarch, Julius Caesar ☐');
    expect(c.stem).toMatch(/got most of them into his power\.$/);
    expect(c.stem).not.toContain('What two characteristics');
    expect(c.sourceMaterial?.pages).toEqual([10, 11]);
    expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.091, 0.92, 0.629], [0.09, 0.314, 0.92, 0.352]]);
    expect(c.rows[0].contextNote).toContain('and another text (not necessarily equal weighting)');
  });
  it('keeps the own funerary explanation without importing the gift-list or confused-role cap', () => {
    const c = find('q9b'); expect(c.topicId).toBe('classical-studies-3-2');
    expect(c.questionFigure?.src).toContain('guidance-image-g.png');
    expect(c.rows[0].verbatim).toContain('Role of women can be implicit.');
    expect(c.questionText).not.toMatch(/Name four|specific roles/);
    expect(c.rows[0].contextNote).not.toContain('max 3');
  });
});
