import { describe, expect, it } from 'vitest';
import { CARDS as CURRENT_CARDS } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/ordinary';
import canonicalTrial from '../live-titration-scoring-cards.json';
const CARDS = CURRENT_CARDS.map(card => {
  const trial = canonicalTrial[card.id as keyof typeof canonicalTrial];
  return trial ? { ...card, rows: trial.rows } as typeof card : card;
});
import { claimableTotal, marksClaimed, selectAllClaims } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/SessionScreen';
import { isPointCard } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/types/markBank';

const cardFor = (suffix: string) => {
  const found = CARDS.find(card => card.id === `pc-2025-ol-q10-c-${suffix}`);
  if (!found || !isPointCard(found)) throw new Error(`Missing 2025 titration card ${suffix}`);
  return found;
};

// Preflight only: canonical in-memory rows on the actual existing card identity.
// Tests the real scorer; canonical deck compilation and actual release-app acceptance remain owed.
// Scheme page18 prices the worked calculation3+3+3, or formula alone4 ONLY
// if no other marks are awarded; salt separation is6 or a partial answer3.
describe('2025 Ordinary Physics and Chemistry titration awards', () => {
  it('offers the formula-only4 without adding it to any calculation credit', () => {
    const card = cardFor('iii');
    expect(card.totalMarks).toBe(9);
    expect(claimableTotal(card)).toBe(9);
    const calculation = card.rows.filter(row => row.route === 'worked calculation');
    const formula = card.rows.filter(row => row.route === 'formula only');
    expect(calculation).toHaveLength(3);
    expect(formula).toHaveLength(1);
    expect(calculation.map(row => row.id)).toEqual(['r1', 'r2', 'r3']);
    expect(formula[0].alone).toBe(true);
    const full = selectAllClaims(card, 'worked calculation');
    const alternative = selectAllClaims(card, 'formula only');
    expect(marksClaimed(card, full.claims, full.picks)).toBe(9);
    expect(marksClaimed(card, alternative.claims, alternative.picks)).toBe(4);
    for (let mask = 0; mask < 16; mask += 1) {
      const claims: Record<string, 'yes' | 'no'> = {};
      let normalCredit = 0;
      calculation.forEach((row, i) => {
        const selected = Boolean(mask & (1 << i));
        claims[row.id!] = selected ? 'yes' : 'no';
        if (selected) normalCredit += 3;
      });
      claims[formula[0].id!] = mask & 8 ? 'yes' : 'no';
      // Stale cross-route claims cannot add4, or replace earned3 with4.
      const expected = normalCredit > 0 ? normalCredit : mask & 8 ? 4 : 0;
      expect(marksClaimed(card, claims)).toBe(expected);
    }
  });

  it('makes the published partial3 selectable on the6-mark separation answer', () => {
    const card = cardFor('iv');
    expect(card.totalMarks).toBe(6);
    expect(claimableTotal(card)).toBe(6);
    expect(card.rows).toHaveLength(1);
    expect(card.rows[0].id).toBe('r1');
    expect(card.rows[0].permittedMarks).toEqual([0, 3, 6]);
    for (const award of [0, 3, 6]) {
      expect(marksClaimed(card, { r1: award })).toBe(award);
    }
    for (const invalid of [-1, 1, 2, 4, 5, 7]) {
      expect(marksClaimed(card, { r1: invalid })).toBe(0);
    }
  });
});
