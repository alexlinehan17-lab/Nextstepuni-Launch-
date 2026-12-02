import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (key: string) => {
  const c = CARDS.find(card => card.id === `clas-2026-ol-${key}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${key}`);
  return c;
};

const awards: Record<string, number[]> = {
  q1c: [0, 4], q1d: [0, 6, 11, 14], q2a: [0, 5, 10], q2b: [0, 6, 10, 12], q2c: [0, 2, 4, 8],
  q3c: [0, 3, 7, 12, 15], q4a: [0, 5, 10], q4c: [0, 4, 8], q5c: [0, 1, 5, 10],
  q6b: [0, 6, 10, 12], q6c: [0, 4, 8], q7c: [0, 5, 10], q7d: [0, 1, 4, 8],
  q8a: [0, 2, 5, 10], q8b: [0, 4, 8], q9a: [0, 2, 6, 10, 12, 16], q9b: [0, 6, 11, 14],
  q10a: [0, 5, 10], q10b: [0, 1, 5, 10], q10c: [0, 2, 5, 10],
};

describe('Classical 2026 Ordinary complete guidance tasks', () => {
  it.each(Object.entries(awards))('%s permits exactly the original sparse ladder', (key, permitted) => {
    const c = find(key), row = c.rows[0];
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows).toHaveLength(1);
    expect(row.kind).toBe('criterion');
    expect(row.parts).toBeUndefined();
    expect(row.permittedMarks).toEqual(permitted);
    expect(c.totalMarks).toBe(permitted.at(-1));
    expect(row.contextNote).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
    for (let mark = -1; mark <= c.totalMarks + 1; mark++) {
      expect(marksClaimed(c, { response: mark })).toBe(permitted.includes(mark) ? mark : 0);
    }
    expect(marksClaimed(c, { response: 0.5 })).toBe(0);
    expect(marksClaimed(c, { response: c.totalMarks, extra: 99 })).toBe(c.totalMarks);
  });

  it('keeps the original blank goddess grid and separately prices its three fields', () => {
    const c = find('q3a');
    expect(c.questionFigure?.includesPrompt).toBe(true);
    expect(c.questionFigure?.alt).toContain('Name of Roman Goddess; Domain (goddess of...); Symbol. One blank answer row.');
    expect(c.questionFigure?.solution).toBeUndefined();
    expect(c.rows[0].parts?.map(p => [p.id, p.marks, p.permittedMarks])).toEqual([
      ['name', 2, [0, 2]], ['domain', 2, [0, 2]], ['symbol', 2, [0, 2]],
    ]);
    expect(c.sourceMaterial?.pages).toEqual([3]);
    expect(c.sourceMaterial?.regions).toEqual([[0.12, 0.11, 0.71, 0.515]]);
    for (let mask = 0; mask < 8; mask++) {
      const claims = Object.fromEntries(['name', 'domain', 'symbol'].map((key, i) => [`grid:${key}`, mask & (1 << i) ? 2 : 0]));
      expect(marksClaimed(c, claims)).toBe(mask.toString(2).replaceAll('0', '').length * 2);
    }
    expect(marksClaimed(c, { 'grid:name': 1, 'grid:domain': 3, 'grid:symbol': -2 })).toBe(0);
  });

  it('awards each valid chariot fact once, regardless of its response position', () => {
    const c = find('q8c');
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows[0].verbatim).toBe('3 marks for each valid fact.');
    expect(c.rows[0].parts).toHaveLength(4);
    for (let mask = 0; mask < 16; mask++) {
      const claims = Object.fromEntries([1, 2, 3, 4].map((n, i) => [`facts:fact-${n}`, mask & (1 << i) ? 3 : 0]));
      expect(marksClaimed(c, claims)).toBe(mask.toString(2).replaceAll('0', '').length * 3);
    }
    expect(marksClaimed(c, { 'facts:fact-1': 2, 'facts:fact-2': 4, 'facts:fact-3': -3 })).toBe(0);
    expect(marksClaimed(c, { 'facts:fact-4': 3, 'facts:fact-5': 3 })).toBe(3);
  });

  it('retains the complete two-page image comparison and both alternative sources', () => {
    const images = find('q9a');
    expect(images.sourceMaterial?.pages).toEqual([8, 9]);
    expect(images.sourceMaterial?.regions).toEqual([[0.16, 0.13, 0.78, 0.7], [0.09, 0.15, 0.89, 0.62]]);
    expect(images.questionText).toContain('both images');
    expect(find('q9b').questionText).toBe('Answer (i) or (ii).\n(i) How does Alexander treat Darius and the Persians after he conquers them?\n\nOR\n\n(ii) How does Caesar treat Vercingetorix and the Gauls after he conquers them?');
    const passage = find('q10a');
    expect(passage.stem).toContain('Extract A: Plutarch, Alexander the Great ☐');
    expect(passage.stem).toContain('until he was the only one for whom nothing remained.');
    expect(passage.stem).toContain('Extract B: Plutarch, Julius Caesar ☐');
    expect(passage.stem).toContain('no form of hard work from which he excused himself.');
    expect(passage.sourceMaterial?.regions).toEqual([[0.09, 0.09, 0.91, 0.35]]);
    expect(passage.stem).not.toContain('Do you find ancient sources');
  });

  it('keeps prior-part facts without adding their assessed instructions', () => {
    expect(find('q5c').stem).toContain('Crito makes when trying to convince Socrates to escape from prison.');
    expect(find('q5c').stem).toContain('Socrates will not let his friends take him out of prison.');
    expect(find('q5c').stem).not.toMatch(/Outline|Explain|two/);
    expect(find('q6c').stem).toContain('your favourite scene from Euripides’ Medea or Sophocles’ Philoctetes.');
    expect(find('q6c').stem).not.toContain('give an account');
    expect(find('q10b').questionText).toContain('Alexander and/or Caesar');
    expect(find('q10c').questionText).toContain('at least one example');
  });

  it('retains indicative material as guidance and reconciles every independently priced task', () => {
    expect(find('q7c').rows[0].contextNote).toContain('Indicative Material: engineering, architecture, seating capacity, events, significance of building to its society.');
    expect(find('q7c').rows[0].group).toBeUndefined();
    const additions = [...Object.keys(awards), 'q3a', 'q8c'].map(find);
    expect(additions).toHaveLength(22);
    expect(additions.reduce((n, c) => n + c.totalMarks, 0)).toBe(225);
    for (const c of additions) expect(tariffReconciles(c), c.id).toBe(true);
    const all = CARDS.filter(c => c.year === 2026 && c.section === 'A');
    expect(all).toHaveLength(29);
    expect(all.reduce((n, c) => n + c.totalMarks, 0)).toBe(280);
    expect(all.some(c => /q5[ab]$/.test(c.id))).toBe(false);
  });
});
