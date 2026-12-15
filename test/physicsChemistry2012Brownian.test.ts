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
