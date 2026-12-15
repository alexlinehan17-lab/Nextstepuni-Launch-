import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { CARDS as ORDINARY } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/ordinary';
import { CARDS as HIGHER } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/higher';
import { claimableTotal, marksClaimed, selectAllClaims } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/SessionScreen';
import { isPointCard } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/types/markBank';

const directory = '/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/live-fixes/';
const plan = JSON.parse(readFileSync(directory + 'live-precaution-awards-plan.json', 'utf8'));
const trials = JSON.parse(readFileSync(directory + 'live-precaution-awards-cards.json', 'utf8'));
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
describe('Physics and Chemistry source-priced precaution partial award', () => {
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

});
