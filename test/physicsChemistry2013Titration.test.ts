import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/physics-and-chemistry/higher';
import { claimableTotal, marksClaimed, partClaimId, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

const found = CARDS.find(card => card.id === 'pc-2013-hl-q9-e');
if (!found || !isPointCard(found)) throw new Error('Missing 2013 Higher titration task');
const card = found;
const volume = card.rows.find(row => row.route === 'volumes');
const calculation = card.rows.find(row => row.route === 'calculation');
if (!volume || !calculation?.parts) throw new Error('Missing published titration alternatives');

describe('2013 Higher titration published partial awards', () => {
  it('awards six for the correct acid without a deduction, as the scheme specifies', () => {
    expect(marksClaimed(card, { [volume.id]: 6 })).toBe(6);
    expect(marksClaimed(card, { [volume.id]: 9 })).toBe(9);
    expect(marksClaimed(card, { [volume.id]: 3 })).toBe(0);
  });

  it('retains the three calculation steps and the printed one-mark volume deduction', () => {
    const claims = Object.fromEntries(calculation.parts!.map(part => [partClaimId(calculation.id, part.id), 3]));
    expect(marksClaimed(card, claims)).toBe(9);
    claims[partClaimId(calculation.id, calculation.parts![2].id)] = 2;
    expect(marksClaimed(card, claims)).toBe(8);
  });

  it.each(['calculation', 'volumes'])('caps the complete %s method and concentration work at eighteen', route => {
    const full = selectAllClaims(card, route);
    expect(claimableTotal(card)).toBe(18);
    expect(marksClaimed(card, full.claims, full.picks)).toBe(18);
    full.claims[card.rows.at(-1)!.id] = 2;
    expect(marksClaimed(card, full.claims, full.picks)).toBe(17);
  });

  it('does not add the alternative methods together from stale saved claims', () => {
    const full = selectAllClaims(card, 'calculation');
    full.claims[volume.id] = 9;
    expect(marksClaimed(card, full.claims, full.picks)).toBe(18);
  });
});
