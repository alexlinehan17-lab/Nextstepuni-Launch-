import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { CARDS as ORDINARY } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/ordinary';
import { CARDS as HIGHER } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/cards/physics-and-chemistry/higher';
import { claimableTotal, marksClaimed, selectAllClaims } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/components/MarkBank/SessionScreen';
import { isPointCard } from '/Users/alexlinehan/nsu-design-work/physics-chemistry/types/markBank';

const directory = '/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/live-fixes/';
const plan = JSON.parse(readFileSync(directory + 'live-scalar-awards-plan.json', 'utf8'));
const trials = JSON.parse(readFileSync(directory + 'live-scalar-awards-cards.json', 'utf8'));
const existing = [...ORDINARY, ...HIGHER];

// Published source awards drive expected values independently of the scorer.
// Canonical trial rows are overlaid on real existing identities for this preflight.
// Final compiled-deck validation and actual app-control inspection remain owed.
describe('Source-approved Physics and Chemistry scalar awards', () => {
  for (const [id, source] of Object.entries(plan.cards) as [string, { row: string; permittedMarks: number[] }][]) {
    it(id + ' accepts every published award and rejects unpriced values', () => {
      const current = existing.find(card => card.id === id);
      if (!current || !isPointCard(current)) throw new Error('Missing real card ' + id);
      const trial = trials[id];
      expect(trial.id).toBe(current.id);
      expect(trial.totalMarks).toBe(current.totalMarks);
      const card = { ...current, rows: trial.rows };
      expect(card.rows).toHaveLength(1);
      expect(card.rows[0].id).toBe(source.row);
      expect(card.rows[0].permittedMarks).toEqual(source.permittedMarks);
      expect(claimableTotal(card)).toBe(current.totalMarks);
      expect(marksClaimed(card, {})).toBe(0);
      for (const award of source.permittedMarks) {
        expect(marksClaimed(card, { [source.row]: award })).toBe(award);
      }
      for (let award = -1; award <= current.totalMarks + 1; award += 0.5) {
        if (!source.permittedMarks.includes(award)) {
          expect(marksClaimed(card, { [source.row]: award })).toBe(0);
        }
      }
      const all = selectAllClaims(card);
      expect(marksClaimed(card, all.claims, all.picks)).toBe(current.totalMarks);
      // Stale/unknown row identifiers cannot contribute additional marks.
      expect(marksClaimed(card, { [source.row]: 0, 'not-a-row': current.totalMarks })).toBe(0);
    });
  }
});
