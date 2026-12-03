import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (key: string) => {
  const c = CARDS.find(card => card.id === `clas-2026-ol-${key}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${key}`);
  return c;
};

describe('Classical 2026 Ordinary extended answers', () => {
  it('keeps the two statements with each separately priced character discussion', () => {
    for (const [key, steps] of [['q11ai', [0, 6, 10, 12]], ['q11aii', [0, 4, 8]]] as const) {
      const c = find(key);
      expect(tariffReconciles(c)).toBe(true);
      expect(c.stem).toContain('In Homer’s Odyssey, Odysseus is called ‘the man of twists and turns’.');
      expect(c.stem).toContain('In Virgil’s Aeneid, Aeneas is called ‘pious and dutiful’.');
      expect(c.stem?.startsWith('Read the statements below and answer the questions which follow.')).toBe(true);
      expect(c.stem).not.toMatch(/and \(b\)|on the following pages|\(a\)/);
      expect(c.rows[0].permittedMarks).toEqual(steps);
      for (let mark = -1; mark <= c.totalMarks + 1; mark++) {
        expect(marksClaimed(c, { response: mark })).toBe((steps as readonly number[]).includes(mark) ? mark : 0);
      }
    }
    expect(find('q11ai').questionText).toContain('Odyssey and/or the Aeneid.');
    expect(find('q11ai').questionText).not.toContain('more interesting');
    expect(find('q11aii').questionText).not.toContain('good descriptions');
    expect(find('q11aii').sourceMaterial?.regions).toEqual([[0.13, 0.661, 0.92, 0.695]]);
  });

  it('keeps all three common-guide choices and their full illustrative prompts on one card', () => {
    const c = find('q11b');
    expect(c.questionText.replace(/\s+/g, ' ').trim()).toMatch(/^\(b\) Answer one of these questions\./);
    expect(c.questionText.match(/\bOR\b/g)).toHaveLength(2);
    expect(c.questionText.match(/Examples of points may include:/g)).toHaveLength(3);
    expect(c.questionText).toContain('any two female characters in Homer’s Odyssey.');
    expect(c.questionText).toContain('Odysseus’ son Telemachus');
    expect(c.questionText).toContain('any two female characters in Virgil’s Aeneid.');
    expect(c.questionText).toContain('comparison etc.');
    expect(c.topicId).toBe('classical-studies-0-3');
    expect(c.additionalTopicIds).toEqual(['classical-studies-0-4']);
    expect(c.totalMarks).toBe(30);
    expect(c.sourceMaterial?.regions).toEqual([{ p: 16, r: [0.087363, 0.064133, 0.913948, 0.372922] }]);
    expect(c.questionText).not.toContain('Optional Planning Space');
  });

  it('prices two development units on0/4/7/10 with a separate complete quality guide', () => {
    const c = find('q11b');
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows.map(r => [r.id, r.marks])).toEqual([['p1', 10], ['p2', 10], ['quality', 10]]);
    expect(c.rows.slice(0, 2).map(row => row.permittedMarks)).toEqual([[0, 4, 7, 10], [0, 4, 7, 10]]);
    expect(c.rows.every(row => !row.parts)).toBe(true);
    for (const a of [0, 4, 7, 10]) for (const b of [0, 4, 7, 10]) for (let quality = 0; quality <= 10; quality++) {
      expect(marksClaimed(c, { p1: a, p2: b, quality })).toBe(a + b + quality);
    }
    expect(marksClaimed(c, { p1: 5, p2: 9, quality: 11 })).toBe(0);
    expect(marksClaimed(c, { development: 20, 'development:unit-3': 10 })).toBe(0);
    expect(c.rows[0].contextNote).toContain('Two units of development, 10 marks each');
    expect(c.rows[0].contextNote).toContain('4 marks for a very basic point (very general)');
    expect(c.rows[2].contextNote).toContain('8-10 marks: Good Quality');
    expect(c.rows[2].contextNote).toContain('1-7 marks: Low Quality');
    expect(c.rows[2].contextNote).toContain('relies mostly on narrative.');
  });

  it.each(['q12', 'q13', 'q14', 'q15', 'q16'])('%s preserves flexible development30 plus quality20', key => {
    const c = find(key);
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows.map(r => [r.id, r.marks])).toEqual([['development', 30], ['quality', 20]]);
    expect(c.rows.every(r => !r.parts)).toBe(true);
    expect(c.rows[0].contextNote).toContain('Indicative structure of units: (15 + 15), (10+10+10), (8+8+7+7)');
    expect(c.rows[0].contextNote).toContain('11-15 marks for a well-developed point');
    expect(c.rows[0].contextNote).toContain('8-10 marks for a developed point');
    expect(c.rows[0].contextNote).toContain('1-7 marks for a basic point');
    expect(c.rows[1].contextNote).toContain('15-20 marks: Good Quality');
    expect(c.rows[1].contextNote).toContain('1-14 marks: Low Quality');
    for (let development = 0; development <= 30; development++) for (let quality = 0; quality <= 20; quality++) {
      expect(marksClaimed(c, { development, quality })).toBe(development + quality);
    }
    for (const invalid of [-1, 0.5, 31]) expect(marksClaimed(c, { development: invalid })).toBe(0);
    for (const invalid of [-1, 0.5, 21]) expect(marksClaimed(c, { quality: invalid })).toBe(0);
    expect(marksClaimed(c, { development: 30, quality: 20, extra: 99 })).toBe(50);
  });

  it('keeps every qualified open choice and all source-priced alternatives separately filed', () => {
    expect(find('q12').questionText).toContain('one major military event');
    expect(find('q12').questionText).toContain('• course of the battle/siege');
    expect(find('q14').questionText).toContain('any two characters');
    expect(find('q15').questionText).toContain('at least one poem');
    expect(find('q16').questionText).toContain('Greek and/or Roman');
    expect(find('q16').questionText).toContain('any of the four Strands');
    expect(['q12', 'q13', 'q14', 'q15', 'q16'].map(key => find(key).topicId)).toEqual([
      'classical-studies-2-1', 'classical-studies-3-1', 'classical-studies-1-2', 'classical-studies-3-3', 'classical-studies-3-2',
    ]);
    const cards = CARDS.filter(c => c.year === 2026 && c.section === 'B');
    expect(cards).toHaveLength(8);
    expect(cards.reduce((n, c) => n + c.totalMarks, 0)).toBe(300);
    expect(['q11ai', 'q11aii', 'q11b'].reduce((n, key) => n + find(key).totalMarks, 0)).toBe(50);
    // In an exam the student answers Q11 plus ONE50-mark alternative.
    expect(50 + find('q12').totalMarks).toBe(100);
  });
});
