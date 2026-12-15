import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { CARDS as ORDINARY } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/ordinary';
import { CARDS as HIGHER } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/higher';
import { claimableTotal, marksClaimed, selectAllClaims } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/SessionScreen';
import { isPointCard } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/types/markBank';

const directory = '/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/live-fixes/';
const plan = JSON.parse(readFileSync(directory + 'live-alternative-awards-plan.json', 'utf8'));
const trials = JSON.parse(readFileSync(directory + 'live-alternative-awards-cards.json', 'utf8'));
const existing = [...ORDINARY, ...HIGHER];
const cardFor = (id: string) => {
  const current = existing.find(card => card.id === id);
  if (!current || !isPointCard(current)) throw new Error('Missing real card ' + id);
  expect(trials[id].id).toBe(current.id);
  expect(trials[id].totalMarks).toBe(current.totalMarks);
  return { ...current, rows: trials[id].rows } as typeof current;
};

// Preflight only: source-reviewed canonical rows over real existing identities.
// Final compiled-deck generation and actual control views remain owed.
describe('Physics and Chemistry source-priced alternative awards', () => {
  for (const [id, source] of Object.entries(plan.cards) as [string, { alternativeRoute?: string; alternativeAward?: number; newRow?: string; alone?: boolean }][]) {
    if (!source.alternativeRoute) continue;
    it(id + ' selects each complete route without combining its alternatives', () => {
      const card = cardFor(id);
      expect(claimableTotal(card)).toBe(card.totalMarks);
      const routes = [...new Set(card.rows.map(row => row.route))];
      expect(routes.every(Boolean)).toBe(true);
      for (const route of routes) {
        const selected = selectAllClaims(card, route);
        expect(marksClaimed(card, selected.claims, selected.picks)).toBe(
          route === source.alternativeRoute ? source.alternativeAward : card.totalMarks);
      }
      const row = card.rows.find(row => row.id === source.newRow)!;
      expect(row.permittedMarks).toEqual([0, source.alternativeAward]);
      expect(Boolean(row.alone)).toBe(Boolean(source.alone));
      expect(marksClaimed(card, { [row.id!]: 0 })).toBe(0);
      for (let invalid = -1; invalid <= card.totalMarks + 1; invalid += 0.5) {
        if (invalid !== 0 && invalid !== source.alternativeAward) {
          expect(marksClaimed(card, { [row.id!]: invalid })).toBe(0);
        }
      }
      // Old claims from another route must not add its award to a complete answer.
      const normal = routes.find(route => route !== source.alternativeRoute)!;
      const selected = selectAllClaims(card, normal);
      expect(marksClaimed(card, { ...selected.claims, [row.id!]: source.alternativeAward! }, selected.picks)).toBe(card.totalMarks);
    });
  }

  for (const id of ['pc-2026-hl-q9-c-iii', 'pc-2026-ol-q10-c-iii']) {
    it(id + ' gives formula-only credit only when no calculation row earns credit', () => {
      const card = cardFor(id);
      const normal = card.rows.filter(row => row.route === 'worked calculation');
      const partial = card.rows.find(row => row.route === 'formula only')!;
      expect(normal).toHaveLength(3);
      for (let mask = 0; mask < 16; mask += 1) {
        const claims: Record<string, 'yes' | 'no'> = {};
        let earned = 0;
        normal.forEach((row, i) => {
          claims[row.id!] = mask & (1 << i) ? 'yes' : 'no';
          if (mask & (1 << i)) earned += row.marks!;
        });
        claims[partial.id!] = mask & 8 ? 'yes' : 'no';
        expect(marksClaimed(card, claims)).toBe(earned || (mask & 8 ? partial.marks : 0));
      }
    });
  }

  it('only deducts one mark from label C when reflected replaces refracted', () => {
    const card = cardFor('pc-2026-ol-q3-a-ii');
    expect(card.totalMarks).toBe(9);
    expect(card.rows.map(row => row.id)).toEqual(['r1', 'r2', 'r3']);
    expect(card.rows[2].permittedMarks).toEqual([0, 2, 3]);
    for (let mask = 0; mask < 4; mask += 1) {
      for (const c of [0, 2, 3]) {
        const claims = { r1: mask & 1 ? 'yes' as const : 'no' as const,
          r2: mask & 2 ? 'yes' as const : 'no' as const, r3: c };
        expect(marksClaimed(card, claims)).toBe((mask & 1 ? 3 : 0) + (mask & 2 ? 3 : 0) + c);
      }
    }
    for (const invalid of [-1, 1, 1.5, 2.5, 4]) {
      expect(marksClaimed(card, { r1: 'yes', r2: 'yes', r3: invalid })).toBe(6);
    }
  });
});
