import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed } from '../components/MarkBank/SessionScreen';

const find = (key: string) => {
  const c = CARDS.find(card => card.id === `clas-2025-ol-${key}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${key}`);
  return c;
};

describe('Classical 2025 Ordinary complete own-task guidance', () => {
  it('assesses three open facts at four each without inventing model facts or importing the prior task', () => {
    const c = find('q1b');
    expect(tariffReconciles(c)).toBe(true);
    expect(c.questionText).toBe('Give three other facts about the god in Image A.');
    expect(c.stem).toContain('Earlier information categories: Greek Name, Roman Name, Symbol.');
    expect(c.stem).not.toContain('Complete the grid');
    expect(c.rows[0].verbatim).toBe('any valid facts about Zeus.');
    expect(c.rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 4], [0, 4], [0, 4]]);
    for (const a of [0, 4]) for (const b of [0, 4]) for (const d of [0, 4]) {
      expect(marksClaimed(c, { 'facts:fact-1': a, 'facts:fact-2': b, 'facts:fact-3': d })).toBe(a + b + d);
    }
    expect(marksClaimed(c, { 'facts:fact-1': 2, 'facts:fact-2': 5, 'facts:fact-4': 4, facts: 12 })).toBe(0);
  });

  it('shows the printed descriptions in place of the allocation column', () => {
    expect(find('q2c').rows[0].verbatim).toContain('10 marks: partial/full (specific)');
    expect(find('q7c').rows[0].verbatim).toContain('6 marks: very basic: general points');
    expect(find('q11a-explanation').rows[0].verbatim).toContain('10: basic/incomplete');
  });

  it.each([
    ['q1c', [0, 6, 10, 12]], ['q2b', [0, 6, 10, 12]], ['q2c', [0, 5, 10]],
    ['q7c', [0, 6, 10]], ['q10b', [0, 4, 8]], ['q11a-explanation', [0, 5, 10, 15]],
  ] as const)('%s offers only its own published whole-response awards', (key, steps) => {
    const c = find(key);
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows).toHaveLength(1);
    expect(c.rows[0].parts).toBeUndefined();
    expect(c.rows[0].permittedMarks).toEqual(steps);
    expect(marksClaimed(c, {})).toBe(0);
    for (let mark = -1; mark <= c.totalMarks + 1; mark += 0.5) {
      expect(marksClaimed(c, { response: mark })).toBe((steps as readonly number[]).includes(mark) ? mark : 0);
    }
    expect(c.rows[0].contextNote).toContain('0 marks given if an answer is not attempted or not valid according to marking scheme.');
  });

  it('keeps the complete required pictures and both tragedy alternatives, without adjacent asks', () => {
    for (const key of ['q1b', 'q1c', 'q2b', 'q2c']) {
      const c = find(key);
      expect(c.questionFigure?.includesPrompt).toBe(false);
      expect(c.sourceMaterial?.sourceFileid).toBe('LC008GLP004BV');
    }
    expect(find('q2b').questionFigure?.src).toBe(find('q2c').questionFigure?.src);
    expect(find('q2b').questionFigure?.alt).toContain('both complete temple photographs');
    const c = find('q10b');
    for (const text of ['Medea ☐', 'Philoctetes ☐', 'Now he has proved himself the most contemptible of men.', 'Say something to me.']) expect(c.stem).toContain(text);
    expect(c.stem).not.toMatch(/Horace|Give the name of the character|Name a theme or message/);
    expect(c.sourceMaterial?.regions).toEqual([{ p: 12, r: [0.09, 0.09, 0.91, 0.359] }, { p: 12, r: [0.09, 0.423, 0.91, 0.448] }]);
    expect(find('q7c').stem).toContain('not to complain if I do not tell all the famous actions of these men.');
  });

  it('separates five-mark lines from the fifteen-mark explanation, keeping the complete ten-line poem and both choices', () => {
    const lines = find('q11a-lines'), explanation = find('q11a-explanation');
    expect(lines.totalMarks + explanation.totalMarks).toBe(20);
    expect(lines.questionText).not.toContain('Explain your answer.');
    expect(explanation.questionText).toBe('Explain your answer.');
    expect(explanation.stem).not.toContain('Which lines in this extract');
    for (const c of [lines, explanation]) {
      expect(c.stem).toContain('Read the following extract from Horace’s Odes 3.29.');
      expect(c.stem).toContain('God foresees all future time and hides\nwhat is to come in mist and darkness.');
      expect(c.stem).toContain('can fill the sky with dark cloud.');
      expect(c.stem).not.toContain('Answer (a) and (b)');
      expect(c.sourceMaterial?.regions).toEqual([[0.09, 0.169, 0.91, 0.387]]);
      expect([c.questionText, c.stem].join(' ')).toContain('divine will and fate');
      expect([c.questionText, c.stem].join(' ')).toContain('human decision and responsibility');
    }
    expect(lines.rows[0].verbatim).toBe('any valid lines');
    for (let mark = -1; mark <= 6; mark += 0.5) expect(marksClaimed(lines, { lines: mark })).toBe(mark === 5 ? 5 : 0);
  });

  it('keeps all three philosophy choices and exact two-unit development plus quality', () => {
    const c = find('q11b');
    const question = c.questionText.replace(/\s+/g, ' ').trim();
    expect(question.match(/\bOR\b/g)).toHaveLength(2);
    expect(question).toContain('(i) What did you learn about the importance of ‘living well’');
    expect(question).toContain('(ii) In your opinion, what is the most important message of Plato’s Crito?');
    expect(question).toContain('(iii) Whose views on ‘living well’ do you relate to more');
    expect(c.questionText).not.toMatch(/Optional Planning Space|Which lines in this extract|Question 12/);
    expect(c.rows.map(r => [r.id, r.marks])).toEqual([['p1', 10], ['p2', 10], ['quality', 10]]);
    expect(c.rows[0].contextNote).toContain('10 marks for each unit of development');
    expect(c.rows[0].contextNote).not.toContain('(specific)');
    for (const a of [0, 4, 7, 10]) for (const b of [0, 4, 7, 10]) for (let quality = 0; quality <= 10; quality++) {
      expect(marksClaimed(c, { p1: a, p2: b, quality })).toBe(a + b + quality);
    }
    expect(marksClaimed(c, { p1: 6, p2: 9, quality: 11 })).toBe(0);
  });

  it.each(['q12', 'q13', 'q14', 'q15', 'q16'])('%s keeps all overall descriptors without counting the combined-total guide again', key => {
    const c = find(key);
    expect(tariffReconciles(c)).toBe(true);
    expect(c.rows.map(r => [r.id, r.marks])).toEqual([['development', 30], ['quality', 20]]);
    expect(c.rows.every(r => !r.parts)).toBe(true);
    expect(c.rows[0].contextNote).toContain('(15 + 15), (10+10+10), (8+8+7+7)');
    const guide = (c.rows[1].contextNote ?? '').replace(/\s+/g, ' ').trim();
    expect(guide).toContain('Guidance for the combined total: 50 marks across development and quality.');
    for (const text of ['41-50 Very Good/ Full', '31-40 Good/ Partial', '21-30 Basic', '1-20 Very Basic',
      'Most ideas and/or points are purposeful and relevant.', 'Some ideas and/or points are purposeful and relevant.',
      'Few ideas and/or points are purposeful and relevant.', 'Most or all ideas and/or points lack purpose and relevance.']) expect(guide).toContain(text);
    expect(guide.match(/Demonstrates /g)).toHaveLength(4);
    expect(guide).toContain('15-20 marks: Good Quality');
    expect(guide).toContain('1-14 marks: Low Quality');
    for (let development = 0; development <= 30; development++) for (let quality = 0; quality <= 20; quality++) {
      expect(marksClaimed(c, { development, quality, overall: 50 })).toBe(development + quality);
    }
    expect(marksClaimed(c, { development: 31, quality: 20.5, overall: 50 })).toBe(0);
    expect(c.questionText).not.toMatch(/Question 1[2-6]|Answer one of the five|Leaving Certificate/);
  });
});
