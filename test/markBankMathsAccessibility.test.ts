/** @license SPDX-License-Identifier: Apache-2.0 */
import { describe, expect, it } from 'vitest';
import reviewedCells from '../scripts/markbank/authored/maths-solution-cells.json';
import captions from '../scripts/markbank/authored/maths-solution-figures-catalogue.json';
import { CARDS as HIGHER } from '../components/MarkBank/cards/maths/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/maths/ordinary';

const ALL = [...HIGHER, ...ORDINARY];
const byId = new Map(ALL.map(card => [card.id, card]));

describe('Maths question presentation', () => {
  it('keeps printed workings, descriptions and page references on the reviewed question', () => {
    const indexed = new Map(captions.map(item => [item.file, item]));
    const work = reviewedCells.flatMap(source => source.tasks);
    expect(new Set(work.map(t => t.id)).size).toBe(209);
    expect(new Set(work.map(t => t.file)).size).toBe(work.length);
    for (const { id, file, cells } of work) {
      const card = byId.get(id);
      if (!card || !('mathematicsScale' in card) || !card.mathematicsScale || !card.figure) throw new Error(id);
      expect(card.figure.src, id).toBe('/exam-figures/maths/markbank/' + file);
      expect(card.figure.solution, id).toBe(true);
      expect(card.figure.alt, id).toBe(indexed.get(file)?.description);
      for (const [page] of cells) expect(card.mathematicsScale.schemePages, id).toContain(page);
    }
    const graph = byId.get('maths-2022-ol-p1-q7-a-i');
    if (!graph || !('mathematicsScale' in graph)) throw new Error('Missing heart-rate graph');
    expect(graph.mathematicsScale?.schemePages).toEqual([19, 20]);
    expect(indexed.get('maths-2021-OL-paper-p008-i0.png')?.description).toContain('€50·40');
    expect(indexed.get('maths-2021-OL-paper-p008-i1.png')?.description).toContain('€560');
  });

  it('keeps the complete worked description through the last alternative and out of the page footer', () => {
    const indexed = new Map(captions.map(item => [item.file, item.description]));
    const solution = (id: string) => {
      const card = byId.get(id);
      if (!card || !('mathematicsScale' in card) || !card.mathematicsScale || !card.figure) throw new Error(id);
      const { alt, src } = card.figure;
      expect(alt, id).toBe(indexed.get(src.split('/').at(-1)!));
      return alt;
    };
    expect(solution('maths-2021-hl-p1-q1-a')).toMatch(/Im: −2i = 2ki ∴ k = −1$/);
    expect(solution('maths-2021-hl-p1-q7-b-i')).toContain('θ = 0·45 (180/π)°');
    expect(solution('maths-2021-hl-p2-q2-i')).toContain('|AD| = √(8² + 6²) = 10');
    expect(solution('maths-2023-hl-p1-q1-b')).toMatch(/k = j\/\(ℎ−1\)$/);
    expect(solution('maths-2022-hl-p2-q5-b')).toContain('z = (x bar−μ)/(σ/√n)');
    expect(solution('maths-2025-hl-p2-q10-b')).toContain('x bar ± 1.96 s/√n');
    expect(solution('maths-2024-hl-p2-q9-b')).toMatch(/x = 13$/);
  });

  it('never ships the old hard-cut question-crop description', () => {
    const figures = ALL.flatMap(card =>
      'questionFigure' in card && card.questionFigure
        ? [[card, card.questionFigure] as const]
        : []);
    expect(figures.length).toBeGreaterThan(800);
    // The old hard cut is 259 characters (the prefix and 220 characters, ending "…"). A printed prompt that is
    // itself that long is whole when it ends with the card's question text, and build-deck leaves it alone
    // (2011 Higher P2 Q5(c)(i), 2013 Ordinary P1 Q8(c)(ii)).
    expect(figures.filter(([card, figure]) => figure.alt.length === 259
      && (figure.alt.endsWith('…') || !figure.alt.endsWith(card.questionText)))
      .map(([card]) => card.id)).toEqual([]);

    const repairedLegacy = figures.filter(([, figure]) =>
      figure.alt.includes('Full card prompt:'));
    expect(repairedLegacy.length).toBeGreaterThan(400);
    for (const [card, figure] of repairedLegacy) {
      expect(figure.alt, card.id).toContain(card.questionText);
    }
  });

  it('keeps the five visually verified 2025 prompts complete', () => {
    const checks = [
      ['maths-2025-hl-p1-q10-e-i', 'H(n + 1) = H(n) + 2n + 3'],
      ['maths-2025-hl-p2-q8-a-i', '|OB| = 3√2 m'],
      ['maths-2025-hl-p2-q8-a-ii', 'total area of the four triangular faces'],
      ['maths-2025-hl-p2-q8-a-iii', 'Construct the rest of the scaled diagram'],
      ['maths-2025-hl-p2-q10-e', 'largest value that the expected value could be'],
    ] as const;
    for (const [id, wording] of checks) {
      const card = byId.get(id);
      const questionFigure = card && 'questionFigure' in card
        ? card.questionFigure
        : undefined;
      expect(card?.questionText, id).toContain(wording);
      expect(questionFigure?.alt, id).toContain('The question as printed on the paper');
      expect(questionFigure?.src, id).toContain('/maths/markbank/');
    }
  });
});
