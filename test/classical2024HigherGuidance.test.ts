import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import regions from '../scripts/markbank/authoring/reviews/classical-2024-higher-guidance-20261202/regions.json';

const find = (part: string) => {
  const card = CARDS.find(c => c.id === `clas-2024-hl-${part}`);
  if (!card || !isPointCard(card) || card.kind !== 'question') throw new Error(`Missing ${part}`);
  return card;
};

describe('Classical 2024 Higher source-bound assessment', () => {
  it.each([
    ['q1b', 10, [0, 4, 7, 10]], ['q9b', 12, Array.from({ length: 13 }, (_, i) => i)],
  ] as const)('%s offers only its own published whole-response awards', (part, maximum, permitted) => {
    const card = find(part); expect(tariffReconciles(card)).toBe(true);
    expect(card.totalMarks).toBe(maximum); expect(card.rows).toHaveLength(1);
    expect(card.rows[0].permittedMarks).toEqual(permitted);
    expect(card.rows[0].parts).toBeUndefined(); expect(card.rows[0].group).toBeUndefined();
    expect(marksClaimed(card, {})).toBe(0);
    for (let mark = -1; mark <= maximum + 1; mark += 0.5) {
      expect(marksClaimed(card, { response: mark })).toBe((permitted as readonly number[]).includes(mark) ? mark : 0);
    }
    expect(marksClaimed(card, selectAllClaims(card).claims)).toBe(maximum);
    expect(card.rows[0].contextNote).not.toContain('0 marks given if an answer is not attempted');
  });

  it('assesses six independently priced table cells, with no fabricated model answer or dependency', () => {
    const card = find('q7a'); expect(tariffReconciles(card)).toBe(true); expect(card.totalMarks).toBe(6);
    expect(card.rows).toHaveLength(1); expect(card.rows[0].parts).toHaveLength(6);
    const ids = ['name-1', 'feature-1', 'name-2', 'feature-2', 'name-3', 'feature-3'];
    expect(card.rows[0].parts?.map(p => [p.id, p.marks, p.permittedMarks])).toEqual(ids.map(id => [id, 1, [0, 1]]));
    for (let mask = 0; mask < 64; mask++) {
      const claims = Object.fromEntries(ids.map((id, i) => [`grid:${id}`, (mask >> i) & 1]));
      expect(marksClaimed(card, claims)).toBe(Object.values(claims).reduce((a, b) => a + b, 0));
    }
    for (const bad of [-1, 0.5, 1.5, 2, NaN, Infinity]) {
      expect(marksClaimed(card, Object.fromEntries(ids.map(id => [`grid:${id}`, bad])))).toBe(0);
    }
    expect(marksClaimed(card, { grid: 6, 'grid:name-4': 1 })).toBe(0);
    expect(marksClaimed(card, {})).toBe(0);
    expect(marksClaimed(card, selectAllClaims(card).claims)).toBe(6);
    expect(card.rows[0].verbatim).toBe('1 mark for Greek name of each goddess, 1 mark for each valid detail');
    expect(card.questionText).toContain('three deities');
    expect(JSON.stringify(card.rows)).not.toMatch(/Aphrodite|Hera|Athena|Hermes|Mercury/);
    expect(card.questionFigure?.includesPrompt).toBe(true);
    expect(card.questionFigure?.src).toContain('q7a-question-grid.png');
    // Printed prompts replace the typed stem in the approved renderer.
    // The shipped crop must therefore contain the complete required introduction.
    const printed = regions.find(r => r.key === 'q7a-question-grid')!.region;
    const introduction = regions.find(r => r.key === 'q7-intro')!.region;
    expect(printed[0]).toBeLessThanOrEqual(introduction[0]);
    expect(printed[1]).toBeLessThanOrEqual(introduction[1]);
    expect(printed[2]).toBeGreaterThanOrEqual(introduction[2]);
    expect(printed[3]).toBeGreaterThanOrEqual(introduction[3]);
    expect(card.sourceMaterial?.sourceFileid).toBe('LC008ALP004BV');
    expect(card.sourceMaterial?.pages).toEqual([5]);
    expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.135, 0.91, 0.763]]);
  });

  it('retains the ten referred terms and complete army images without the adjacent matching task', () => {
    const card = find('q1b');
    expect(card.questionText).toBe('Briefly explain how one term from part (a) contributed to the success of its army.');
    expect(card.stem).toContain('Macedonian Army: sarissa, phalanx, wedge, companion cavalry, skirmishers.');
    expect(card.stem).toContain('Roman Army: legion, standard, gladius, palisade, auxiliary.');
    expect(card.stem).not.toMatch(/Match|Complete the table|Write the correct/);
    expect(card.questionFigure?.includesPrompt).toBe(false);
    expect(card.questionFigure?.src).toContain('guidance-images-a-b.png');
    expect(card.sourceMaterial?.regions).toEqual([[0.12, 0.424, 0.775, 0.912]]);
    expect(card.rows[0].contextNote).toContain('4 marks – basic; only describes term, lacking engagement with contribution');
  });

  it('keeps the complete Aeneid passage and only Q9(b), with one twelve-mark evaluation', () => {
    const card = find('q9b');
    expect(card.questionText).toBe('Evaluate the effect of the language used in this extract, referring to two examples.');
    expect(card.stem).toContain('Book 6 of Virgil’s Aeneid.');
    expect(card.stem).toContain('Here all the crowd streams, hurrying to the shores, women and men,');
    expect(card.stem).toContain('when the cold of the year drives them abroad and despatches them to sunnier countries.');
    expect(card.stem).toMatch(/stretching out their hands in longing for the far shore\.$/);
    expect(card.sourceMaterial?.pages).toEqual([11]);
    expect(card.sourceMaterial?.regions).toEqual([{ p: 11, r: [0.09, 0.091, 0.91, 0.248] }, { p: 11, r: [0.09, 0.327, 0.91, 0.347] }]);
    expect(card.rows[0].contextNote).toContain('5-7: incomplete - good knowledge, refers to at least one example, lacking analysis');
    expect(card.rows[0].contextNote).toContain('1-4: basic - at least one accurate point');
    expect(card.rows[0].parts).toBeUndefined();
  });
});
