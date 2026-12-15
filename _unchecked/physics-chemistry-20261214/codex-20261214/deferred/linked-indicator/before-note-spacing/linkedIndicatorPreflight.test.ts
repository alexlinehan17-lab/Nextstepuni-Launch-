import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { claimableTotal, marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { isPointCard, type SecCard } from '../types/markBank';

// Authoring defaults this text-only row card to kind question during compilation.
const input = { ...JSON.parse(readFileSync('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/deferred/linked-indicator/linked-card.json', 'utf8')), kind: 'question' } as SecCard;
if (!isPointCard(input)) throw new Error('Missing canonical linked indicator point card');
const card = input;

// Expected awards come from the original2022deferred scheme page24:
// methyl orange3, phenolphthalein3, or the reversed pair3 in all.
describe('Alex-approved2022deferred linked indicator pair', () => {
  it('keeps both original asks and the6-mark total', () => {
    expect(card.id).toBe('pc-2022-hl-deferred-q10-b-i-ii');
    expect(card.questionText).toBe('Name a suitable indicator for the titration of\n(i) a strong acid and a weak base\n(ii) a weak acid and a strong base.');
    expect(card.totalMarks).toBe(6);
    expect(claimableTotal(card)).toBe(6);
    expect(card.rows.map(row => row.verbatim)).toEqual(['methyl orange', 'phenolphthalein', 'phenolphthalein / methyl orange']);
  });

  it('awards3 per correct indicator and3 for the reversed pair, never their sum', () => {
    const normal = card.rows.filter(row => row.route === 'Correct indicators');
    const reversed = card.rows.filter(row => row.route === 'Reversed pair');
    expect(normal).toHaveLength(2);
    expect(reversed).toHaveLength(1);
    expect(reversed[0].alone).toBe(true);
    // Explicit published outcomes also cover stale cross-route selections.
    const expected = [0, 3, 3, 6, 3, 3, 3, 6];
    for (let mask = 0; mask < 8; mask += 1) {
      const claims: Record<string, 'yes' | 'no'> = {};
      [normal[0], normal[1], reversed[0]].forEach((row, i) => { claims[row.id!] = mask & (1 << i) ? 'yes' : 'no'; });
      expect(marksClaimed(card, claims)).toBe(expected[mask]);
    }
  });

  it('keeps select-all route totals at6 or3 and clears the alternative', () => {
    for (const [route, expected] of [['Correct indicators', 6], ['Reversed pair', 3]] as const) {
      const chosen = selectAllClaims(card, route);
      expect(marksClaimed(card, chosen.claims, chosen.picks)).toBe(expected);
      for (const row of card.rows.filter(row => row.route !== route)) expect(chosen.claims[row.id!] === 'yes').toBe(false);
    }
  });
});
