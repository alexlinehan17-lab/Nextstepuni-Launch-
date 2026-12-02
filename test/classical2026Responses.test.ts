import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (part: string) => {
  const c = CARDS.find(c => c.id === `clas-2026-hl-${part}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${part}`);
  return c;
};
const range = (n: number) => Array.from({ length: n + 1 }, (_, i) => i);

describe('Classical 2026 Higher source-bounded responses', () => {
  it.each([
    ['q3c', 14, range(14)], ['q4b', 18, range(18)], ['q5a', 12, range(12)],
    ['q5b', 8, [0, 4, 6, 8]], ['q6a', 8, [0, 4, 6, 8]], ['q6b', 2, [0, 2]],
    ['q6c', 10, range(10)], ['q9a', 12, range(12)], ['q9b', 8, [0, 4, 6, 8]],
    ['q10a', 12, range(12)],
  ] as const)('scores %s only at the published awards', (part, maximum, permitted) => {
    const c = find(part);
    expect(tariffReconciles(c)).toBe(true);
    expect(c.totalMarks).toBe(maximum);
    expect(c.rows).toHaveLength(1);
    expect(c.rows[0].kind).toBe('criterion');
    expect(c.rows[0].permittedMarks).toEqual(permitted);
    for (let mark = -1; mark <= maximum + 1; mark++) {
      expect(marksClaimed(c, { 'r-1': mark })).toBe((permitted as readonly number[]).includes(mark) ? mark : 0);
    }
    expect(marksClaimed(c, {})).toBe(0);
    expect(marksClaimed(c, { 'r-1': 1.5 })).toBe(0);
    expect(c.rows[0].contextNote).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
    expect(c.rows[0].group).toBeUndefined();
  });

  it('keeps Crito as one two-argument task with independent 0/2/4 awards', () => {
    const c = find('q10b');
    expect(c.questionText).toBe('Outline two of Crito’s counter-arguments.');
    expect(c.rows[0].verbatim).toBe('4 marks each argument, clearly outlined.');
    expect(c.rows[0].parts?.map(p => [p.marks, p.permittedMarks])).toEqual([[4, [0, 2, 4]], [4, [0, 2, 4]]]);
    expect(c.rows[0].contextNote).toContain('4 marks: detailed information\n2 marks: generic information.');
    expect(tariffReconciles(c)).toBe(true);
    for (const a of [-1, 0, 1, 2, 3, 4, 5]) for (const b of [-1, 0, 1, 2, 3, 4, 5]) {
      expect(marksClaimed(c, { 'arguments:argument-1': a, 'arguments:argument-2': b }))
        .toBe(([0, 2, 4].includes(a) ? a : 0) + ([0, 2, 4].includes(b) ? b : 0));
    }
    expect(marksClaimed(c, { 'arguments:argument-1': 4, 'arguments:argument-2': 4 })).toBe(8);
  });

  it('retains the complete passages and excludes neighbouring asks and answer labels', () => {
    const odyssey = find('q4b');
    expect(odyssey.questionText).toBe('Identify one theme in this passage and discuss its importance to the Odyssey.');
    expect(odyssey.stem).toBe(find('q4a-speaker').stem);
    expect(odyssey.stem).not.toMatch(/Speaker:|Addressee:|Who is the speaker/);
    expect(odyssey.stem).toContain('supersede him would soon have me to deal with.’');
    expect(find('q9a').questionText).toBe('Examine what we can learn from this epitaph about the importance of Roman funerary practices and how Romans commemorated the dead.');
    expect(find('q9a').stem).toContain('A good friend buried me here because of his piety.');
    for (const part of ['q10a', 'q10b']) {
      const c = find(part);
      expect(c.stem).toMatch(/^Read the following extract from Plato’s Crito and answer the questions that follow\.\n\nNow, before/);
      expect(c.stem).toMatch(/something more terrible than death\.$/);
      expect(c.stem).not.toContain('Based on your understanding');
      expect(c.stem).not.toContain('Outline two');
      expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.09, 0.91, 0.215]]);
    }
  });

  it('keeps the complete same-topic scene choice on one card', () => {
    const c = find('q5a');
    expect(c.questionText).toBe('Based on your study of Medea or Philoctetes, explain the significance of one of these scenes.');
    expect(c.stem).toContain('Image D is a scene from Euripides’ Medea. Image E is a scene from Sophocles’ Philoctetes.');
    expect(c.questionFigure?.includesPrompt).toBe(false);
    expect(c.sourceMaterial?.pages).toEqual([4]);
    expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.115, 0.91, 0.86]]);
    expect(c.sourceMaterial?.sourceFileid).toBe('LC008ALP004BV');
    expect(c.rows[0].contextNote).toContain('1-4 marks: very basic account of the scene, lacking analysis');
  });

  it('shows the map only for the task that needs it and keeps naming examples open', () => {
    expect(find('q6a').sourceMaterial?.regions).toEqual([[0.09, 0.13, 0.91, 0.74]]);
    expect(find('q6a').stem).toBe('Image F is a map showing locations of ancient Greek theatres near the Aegean Sea.');
    expect(find('q6a').rows[0].contextNote).toContain('8 marks: well-developed point with reference to detail from the map.');
    expect(find('q6b').rows[0].verbatim).toBe('any ancient Greek theatre, e.g. Theatre of Dionysus, Epidauros.');
    expect(find('q6b').rows[0].group).toBeUndefined();
    expect(find('q6c').rows[0].verbatim).toBe('design and choosing a site must be included for full marks.');
    for (const part of ['q3c', 'q5b', 'q6b', 'q6c', 'q9b']) {
      const c = find(part);
      expect(c.stem).toBeUndefined();
      expect(c.questionFigure).toBeUndefined();
      expect(c.sourceMaterial?.kind).toBe('source-question');
      expect(c.sourceMaterial?.sourceFileid).toBe('LC008ALP000EV');
      expect(c.questionText).not.toMatch(/Leaving Certificate|\([abc]\)|Image [C-F]/);
    }
  });
});
