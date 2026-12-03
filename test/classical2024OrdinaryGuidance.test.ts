import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { libraryCardsForTopic } from '../components/MarkBank/libraryGroups';
import regions from '../scripts/markbank/authoring/reviews/classical-2024-ordinary-guidance-20261202/regions.json';

const find = (key: string) => {
  const c = CARDS.find(card => card.id === `clas-2024-ol-${key}`);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing ${key}`);
  return c;
};
const range = (n: number) => Array.from({ length: n + 1 }, (_, i) => i);

describe('Classical 2024 Ordinary published task boundaries and awards', () => {
  it('does not present the examiner annotation legend as a current score or task guidance', () => {
    const keys = ['q1a', 'q1b', 'q2a', 'q3a', 'q4a', 'q5a', 'q5b', 'q7c-i', 'q7c-ii', 'q7c-iii', 'q7c-iv', 'q7c-v', 'q8a', 'q9a', 'q9b', 'q9c', 'q9d', 'q11a', 'q11b', 'q12', 'q14', 'q15', 'q16'];
    for (const key of keys) {
      const card = find(key);
      expect(JSON.stringify(card.rows)).not.toContain('Zero marks awarded.');
      expect(marksClaimed(card, {})).toBe(0);
      expect(marksClaimed(card, selectAllClaims(card).claims)).toBe(card.totalMarks);
    }
  });

  it('scores only the five blank cells, never the supplied Mercury answer', () => {
    const c = find('q1a'), parts = c.rows[0].parts!;
    expect(parts.map(p => p.id)).toEqual(['a-greek', 'a-symbol', 'b-greek', 'b-roman', 'b-symbol']);
    for (let mask = 0; mask < 32; mask++) {
      const claims = Object.fromEntries(parts.map((p, i) => [`response:${p.id}`, ((mask >> i) & 1) * 2]));
      expect(marksClaimed(c, claims)).toBe(Object.values(claims).reduce((a, b) => a + b, 0));
    }
    expect(marksClaimed(c, { 'response:a-roman': 2, response: 10 })).toBe(0);
    expect(c.questionFigure?.includesPrompt).toBe(true);
    const print = regions.find(r => r.key === 'q1a-question-grid')!.region;
    const intro = regions.find(r => r.key === 'q1-intro')!.region;
    expect(print[1]).toBeLessThanOrEqual(intro[1]); expect(print[3]).toBeGreaterThanOrEqual(intro[3]);
    expect(c.sourceMaterial?.sourceFileid).toBe('LC008GLP0004BV');
    expect(JSON.stringify(c.rows)).not.toMatch(/Mercury|Hermes|Athena|Minerva/);
  });

  it('permits independent feature names and descriptions at exactly1+4 each', () => {
    const c = find('q2a');
    expect(c.rows[0].parts?.map(p => [p.id, p.marks, p.permittedMarks])).toEqual([
      ['feature-1', 1, [0, 1]], ['description-1', 4, range(4)], ['feature-2', 1, [0, 1]], ['description-2', 4, range(4)],
    ]);
    for (const a of [0, 1]) for (const b of range(4)) for (const d of [0, 1]) for (const e of range(4)) {
      expect(marksClaimed(c, { 'response:feature-1': a, 'response:description-1': b, 'response:feature-2': d, 'response:description-2': e })).toBe(a + b + d + e);
    }
    expect(c.questionText).toContain('You may support your answer with a diagram.');
    expect(c.sourceMaterial?.pages).toEqual([4]);
    expect(c.sourceMaterial?.regions).toEqual([{ p: 4, r: [0.09, 0.091, 0.91, 0.875] }]);
    expect(c.questionFigure?.src).toContain('image-c.png');
  });

  it.each([
    ['q1b', 10, range(10)], ['q3a', 4, range(4)], ['q5a', 10, range(10)], ['q5b', 5, [0, 2, 5]],
    ['q9a', 8, range(8)], ['q9b', 15, range(15)], ['q9c', 4, [0, 4]],
  ] as const)('%s keeps its published whole-response scale', (key, maximum, allowed) => {
    const c = find(key); expect(c.rows).toHaveLength(1); expect(c.rows[0].parts).toBeUndefined();
    expect(c.rows[0].permittedMarks).toEqual(allowed); expect(c.totalMarks).toBe(maximum);
    for (let n = -1; n <= maximum + 1; n += 0.5) {
      expect(marksClaimed(c, { response: n })).toBe((allowed as readonly number[]).includes(n) ? n : 0);
    }
  });

  it('keeps five Dido tasks separate, each with its own complete original choices', () => {
    const questions = ['Where does Dido live?', 'Who is Dido?', 'Which goddess supports Dido?', 'Who is Dido’s sister?', 'How does Dido die?'];
    for (const [index, roman] of ['i', 'ii', 'iii', 'iv', 'v'].entries()) {
      const c = find(`q7c-${roman}`);
      expect(c.questionText.startsWith(questions[index])).toBe(true); expect(c.questionText.match(/☐/g)).toHaveLength(3);
      for (const other of questions.filter(q => q !== questions[index])) expect(c.questionText).not.toContain(other);
      expect(c.stem).toBeUndefined(); expect(c.totalMarks).toBe(2); expect(c.rows[0].permittedMarks).toEqual([0, 2]);
      expect(c.rows[0].unprinted).toBe(true); expect(c.rows[0].verbatim).toBe('The scheme prints no answer for this part.');
      expect(c.rows[0].contextNote).toContain('10 marks, 2 marks each.');
      expect(c.questionFigure?.includesPrompt).toBe(true);
      const own = regions.find(r => r.key === `q7c-${roman}-question`)!;
      expect(c.sourceMaterial?.regions).toEqual([{ p: 11, r: own.region }]);
      expect(JSON.stringify(c.rows)).not.toMatch(/Carthage|queen|Juno|Anna|suicide/);
    }
  });

  it('retains the complete necessary passages and neutral dependent-task context', () => {
    expect(find('q8a').stem?.split('\n')).toHaveLength(4);
    expect(find('q8a').stem).toMatch(/seize the day, trusting as little as possible in the next day\.$/);
    expect(find('q9a').stem).toContain('For it is not Histories that I am writing, but Lives;');
    expect(find('q9a').stem).toMatch(/than battles when thousands fall\.$/);
    expect(find('q9b').stem).toBeUndefined();
    expect(find('q9c').stem).toBe('Event from part (b): a non-military event in the life of Julius Caesar or Alexander the Great.');
    expect(find('q9c').stem).not.toContain('Give a brief account');
    expect(find('q9d').stem).toBeUndefined();
    expect(find('q9d').questionFigure?.includesPrompt).toBe(true);
    expect(find('q9d').rows[0].parts).toHaveLength(3);
  });

  it('keeps the complete two-building choice as one20mark task with four5mark slots', () => {
    const c = find('q11a'); expect(c.totalMarks).toBe(20);
    expect(c.questionText).toContain('Choose Image Y or Image Z.'); expect(c.questionText).toContain('(ii) Name any four architectural elements in Image Z.');
    expect(c.sourceMaterial?.pages).toEqual([16, 17]);
    expect(c.sourceMaterial?.regions).toEqual([{ p: 16, r: [0.09, 0.189, 0.91, 0.815] }, { p: 17, r: [0.09, 0.066, 0.91, 0.825] }]);
    expect(c.rows[0].parts?.map(p => [p.marks, p.permittedMarks])).toEqual(Array(4).fill([5, [0, 5]]));
    expect(c.rows[0].verbatim).toContain('arch, arcade, velarium, arena, emperor’s box');
    expect(c.rows[0].verbatim).toContain('spina, obelisk, carceres, turning post');
    expect(CARDS.some(x => /^clas-2024-ol-q11a-/.test(x.id))).toBe(false);
  });

  it('uses the2024 continuous development bands for the one three-option30mark task', () => {
    const c = find('q11b'); expect(c.questionText.match(/\bOR\b/g)).toHaveLength(2);
    expect(c.rows[0].parts?.map(p => p.permittedMarks)).toEqual([range(10), range(10)]);
    expect(c.rows[0].contextNote).toContain('8-10 marks for a developed point');
    expect(c.rows[0].contextNote).toContain('5-7 marks for a basic point');
    expect(c.rows[0].contextNote).toContain('1-4 marks for a very basic point');
    for (const a of range(10)) for (const b of range(10)) for (const q of range(10)) {
      expect(marksClaimed(c, { 'development:unit-1': a, 'development:unit-2': b, quality: q })).toBe(a + b + q);
    }
  });

  it.each(['q12', 'q14', 'q15', 'q16'])('%s keeps flexible30+20 and the complete unscored overall50guide', key => {
    const c = find(key); expect(c.rows).toHaveLength(2);
    expect(c.rows.map(r => [r.id, r.marks, r.permittedMarks])).toEqual([['development', 30, range(30)], ['quality', 20, range(20)]]);
    expect(c.rows[0].parts).toBeUndefined();
    expect(c.rows[0].contextNote).toContain('(15 + 15), (10+10+10), (8+8+7+7)');
    const guide = c.rows[1].contextNote!;
    for (const band of ['41-50', '31-40', '21-30', '1-20']) expect(guide).toContain(`${band} marks:`);
    expect(guide).toContain('Guidance for the combined total: 50 marks across development and quality.');
    expect(guide).toContain('Most or all ideas and/or points lack purpose and relevance.');
    expect(guide).not.toContain('Subdivided questions');
    for (const d of range(30)) for (const q of range(20)) expect(marksClaimed(c, { development: d, quality: q })).toBe(d + q);
  });

  it('files military tactics and philosophy correctly and retains the any-Strand myth choice', () => {
    expect(find('q12').topicId).toBe('classical-studies-2-1'); expect(find('q15').topicId).toBe('classical-studies-3-3');
    const myth = find('q16'); expect(myth.questionText).toMatch(/any Strand\(s\) on your course\.$/);
    for (const topic of [myth.topicId, ...(myth.additionalTopicIds ?? [])]) {
      expect(libraryCardsForTopic(topic, [myth]).map(c => c.id)).toEqual([myth.id]);
    }
    // Later source-reviewed batches can fill held tasks; this suite verifies
    // its original task set, while those additions have their own source checks.
  });

  it('reconciles all23 new tasks and rejects malformed numeric claims', () => {
    const keys = ['q1a', 'q1b', 'q2a', 'q3a', 'q4a', 'q5a', 'q5b', 'q7c-i', 'q7c-ii', 'q7c-iii', 'q7c-iv', 'q7c-v', 'q8a', 'q9a', 'q9b', 'q9c', 'q9d', 'q11a', 'q11b', 'q12', 'q14', 'q15', 'q16'];
    expect(keys.reduce((n, k) => n + find(k).totalMarks, 0)).toBe(351);
    for (const key of keys) {
      const c = find(key); expect(tariffReconciles(c)).toBe(true);
      expect(marksClaimed(c, {})).toBe(0); expect(marksClaimed(c, selectAllClaims(c).claims)).toBe(c.totalMarks);
      for (const row of c.rows) for (const bad of [-1, 0.5, 100, NaN, Infinity]) {
        const claims = row.parts ? Object.fromEntries(row.parts.map(p => [`${row.id}:${p.id}`, bad])) : { [row.id]: bad };
        expect(marksClaimed(c, claims)).toBe(0);
      }
    }
  });
});
