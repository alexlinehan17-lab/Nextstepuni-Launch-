import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/physics-and-chemistry/ordinary';
import { claimableTotal, marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

const found = CARDS.find(card => card.id === 'pc-2012-ol-q4-b-3');
if (!found || !isPointCard(found)) throw new Error('Missing 2012 Ordinary Brownian-motion task');
const card = found;

// Scheme page 9: apparatus 2×3, method 3, observation 3. Either complete
// smoke-cell or pollen-grain demonstration earns 12; the methods are alternatives.
describe('2012 Ordinary Brownian-motion published awards', () => {
  it('starts unclaimed and retains the published twelve-mark cap', () => {
    expect(card.totalMarks).toBe(12);
    expect(claimableTotal(card)).toBe(12);
    expect(marksClaimed(card, {})).toBe(0);
  });

  it.each(['smoke', 'pollen'])('awards the shared observation within the %s method', route => {
    const rows = card.rows.filter(row => row.route === route);
    const apparatus = rows.find(row => row.kind === 'anyN');
    const observation = rows.find(row => row.verbatim === 'Observation: description of motion observed');
    const method = rows.find(row => row !== apparatus && row !== observation);
    if (!apparatus || !observation || !method) throw new Error(`Incomplete ${route} demonstration`);

    expect(marksClaimed(card, { [observation.id]: 'yes' })).toBe(3);
    expect(marksClaimed(card, {}, { [apparatus.id]: [0, 1] })).toBe(6);
    expect(marksClaimed(card, { [method.id]: 'yes' }, { [apparatus.id]: [0, 1] })).toBe(9);
    const full = selectAllClaims(card, route);
    expect(marksClaimed(card, full.claims, full.picks)).toBe(12);
  });

  it('does not add both alternative demonstrations from stale saved claims', () => {
    const smoke = selectAllClaims(card, 'smoke');
    const pollen = selectAllClaims(card, 'pollen');
    const claims = Object.fromEntries(card.rows.map(row => [row.id, 'yes' as const]));
    const picks = { ...smoke.picks };
    for (const [id, values] of Object.entries(pollen.picks)) {
      if (values.length) picks[id] = values;
    }
    expect(marksClaimed(card, claims, picks)).toBe(12);
  });
});

describe('Physics and Chemistry alternatives and partial awards', () => {
  const ordinary = (id: string) => {
    const result = CARDS.find(c => c.id === id);
    if (!result || !isPointCard(result)) throw new Error(id);
    return result;
  };

  it('keeps one correct blank worth five alongside the three-mark Coulomb formula', () => {
    const item = ordinary('pc-2022-ol-q1-l');
    expect(item.rows[0].permittedMarks).toEqual([0, 3, 5, 6]);
    for (const n of [0, 3, 5, 6]) expect(marksClaimed(item, { r1: n })).toBe(n);
    expect(marksClaimed(item, { r1: 4 })).toBe(0);
  });

  it('pairs each electrolysis answer with its printed letter and scores six once', () => {
    const item = ordinary('pc-2023-ol-q12-b');
    expect(item.rows[0].group?.options).toEqual([
      'B — cathode', 'C — anode', 'G — Na⁺', 'E — ions',
      'A — oxidation', 'F — reduction', 'D — Cl⁻',
    ]);
    expect(marksClaimed(item, {}, { r1: [0, 1, 2, 3, 4, 5] })).toBe(24);
  });

  it('shows the corresponding denominators on the two titration fractions', () => {
    const item = ordinary('pc-2015-ol-q10-e');
    expect(item.rows[0].verbatim).toBe('(V₁M₁)/n₁ = (V₂M₂)/n₂');
    expect(item.rows[1].verbatim).toBe('(18.6 × 0.15)/1 = (20 × M₂)/1');
  });

  it('keeps the separate deductions on the nine- and three-mark laws of reflection', () => {
    const item = ordinary('pc-2015-ol-q3');
    expect(item.rows.map(row => row.marks)).toEqual([9, 3]);
    expect(item.rows[0].contextNote).toContain('refraction instead of reflection (–3)');
    expect(item.rows[0].contextNote).not.toContain('refraction instead of reflection (–1)');
    expect(item.rows[1].contextNote).toContain('refraction instead of reflection (–1)');
    expect(marksClaimed(item, { r1: 6, r2: 2 })).toBe(8);
  });
});
