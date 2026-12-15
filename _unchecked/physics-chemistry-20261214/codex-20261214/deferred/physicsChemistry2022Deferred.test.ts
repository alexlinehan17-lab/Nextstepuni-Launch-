import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/physics-and-chemistry/higher';
import { claimableTotal, marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

const cardFor = (suffix: string) => {
  const found = CARDS.find(card => card.id === `pc-2022-hl-deferred-${suffix}`);
  if (!found || !isPointCard(found)) throw new Error(`Missing deferred point card ${suffix}`);
  return found;
};

// Copy into test/ only with the deferred release. The expectations below are
// published awards from scheme pages5,9,18,28, not values calculated from rows.
describe('2022 deferred Physics and Chemistry published awards', () => {
  it('keeps the180-degree prism route at9 and the90-degree alternative at3', () => {
    const card = cardFor('q3-vii');
    expect(card.totalMarks).toBe(9);
    expect(claimableTotal(card)).toBe(9);
    const main = card.rows.filter(row => row.route === '180-degree path');
    const alternative = card.rows.filter(row => row.route === '90-degree partial');
    expect(main).toHaveLength(3);
    expect(alternative).toHaveLength(1);
    expect(alternative[0].alone).toBe(true);
    const full = selectAllClaims(card, '180-degree path');
    const partial = selectAllClaims(card, '90-degree partial');
    expect(marksClaimed(card, full.claims, full.picks)).toBe(9);
    expect(marksClaimed(card, partial.claims, partial.picks)).toBe(3);
    // Every combination also covers stale claims from switching answer routes.
    for (let mask = 0; mask < 16; mask += 1) {
      const claims: Record<string, 'yes' | 'no'> = {};
      let normalCount = 0;
      main.forEach((row, i) => {
        const selected = Boolean(mask & (1 << i));
        claims[row.id!] = selected ? 'yes' : 'no';
        if (selected) normalCount += 1;
      });
      claims[alternative[0].id!] = mask & 8 ? 'yes' : 'no';
      expect(marksClaimed(card, claims)).toBe(Math.max(normalCount * 3, mask & 8 ? 3 : 0));
    }
  });

  it('prices any three compound answers at6 each, then four at1 each', () => {
    const card = cardFor('q12-b');
    expect(card.totalMarks).toBe(22);
    expect(claimableTotal(card)).toBe(22);
    expect(card.rows).toHaveLength(1);
    const row = card.rows[0];
    expect(row.kind).toBe('anyN');
    expect(row.group?.options).toHaveLength(7);
    const awards = [0, 6, 12, 18, 19, 20, 21, 22];
    for (let mask = 0; mask < 128; mask += 1) {
      const selected = Array.from({ length: 7 }, (_, index) => index)
        .filter(index => mask & (1 << index));
      expect(marksClaimed(card, {}, { [row.id!]: selected })).toBe(awards[selected.length]);
    }
    expect(marksClaimed(card, {}, { [row.id!]: [6, 6, 99, -99] })).toBe(6);
  });

  it('offers only the published0,3,5,6 awards for the watt definition', () => {
    const card = cardFor('q1-c');
    expect(card.totalMarks).toBe(6);
    const row = card.rows[0];
    expect(row.permittedMarks).toEqual([0, 3, 5, 6]);
    for (const award of [0, 3, 5, 6]) expect(marksClaimed(card, { [row.id!]: award })).toBe(award);
    for (const invalid of [-1, 1, 2, 4, 7]) expect(marksClaimed(card, { [row.id!]: invalid })).toBe(0);
  });

  it('retains the first-correct5, second-correct1 isotope definition tariff', () => {
    const card = cardFor('q7-a');
    expect(card.totalMarks).toBe(6);
    const row = card.rows[0];
    expect(row.permittedMarks).toEqual([0, 5, 6]);
    for (const award of [0, 5, 6]) expect(marksClaimed(card, { [row.id!]: award })).toBe(award);
    expect(marksClaimed(card, { [row.id!]: 3 })).toBe(0);
  });

  it('retains published charge deductions for the conjugate acid/base pair', () => {
    const card = cardFor('q7-j');
    expect(card.totalMarks).toBe(6);
    const row = card.rows[0];
    expect(row.permittedMarks).toEqual([0, 4, 5, 6]);
    for (const award of [0, 4, 5, 6]) expect(marksClaimed(card, { [row.id!]: award })).toBe(award);
    expect(marksClaimed(card, { [row.id!]: 3 })).toBe(0);
  });
});
