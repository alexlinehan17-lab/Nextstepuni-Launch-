/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
/* The marks a marking grid's printed bands must cover (scripts/markbank/gridBands.mjs, used by build-deck.mjs's grid
 * gate). Every grid subject: 0 to the maximum once. Junior Cycle Irish only: from the lowest printed band to the
 * maximum once, because its scheme prints grids that start above 0 (2026 Higher Q6: 50 down to 5). */
import { describe, expect, it } from 'vitest';
import { CARDS as IRISH_HIGHER } from '../components/MarkBank/cards/jc-irish/higher';
import { BANDS_FROM_LOWEST, bandsCoverFault } from '../scripts/markbank/gridBands.mjs';
import { BANDS_FROM_LOWEST_SUBJECTS, tariffReconciles, type SecCard } from '../types/markBank';

const range = (from: number, to: number) => Array.from({ length: to - from + 1 }, (_, i) => from + i);
// 2026 Higher Q6 (blag, 50), as the scheme prints it on p15.
const blag = [{ label: 'Ard', marks: range(44, 50) }, { label: 'Meán', marks: range(25, 43) }, { label: 'Íseal', marks: range(5, 24) }];

describe('marking-grid bands', () => {
  it('passes a Junior Cycle Irish grid whose printed bands run from 5 to 50 with no gap', () => {
    expect(bandsCoverFault('jc-irish', blag, 50)).toBe('');
  });

  it('fails a Junior Cycle Irish grid with a gap between two bands', () => {
    const gap = [{ label: 'Ard', marks: range(44, 50) }, { label: 'Meán', marks: range(26, 43) }, { label: 'Íseal', marks: range(5, 24) }];
    expect(bandsCoverFault('jc-irish', gap, 50)).toBe('bands do not cover 5 to 50 once');
  });

  it('fails a Junior Cycle Irish grid whose bands overlap or stop short of the maximum', () => {
    const overlap = [{ label: 'Ard', marks: range(43, 50) }, ...blag.slice(1)];
    expect(bandsCoverFault('jc-irish', overlap, 50)).toBe('bands do not cover 5 to 50 once');
    expect(bandsCoverFault('jc-irish', blag.slice(1), 50)).toBe('bands do not cover 5 to 50 once');
  });

  it('holds every other grid subject to 0 to the maximum, as before', () => {
    expect([...BANDS_FROM_LOWEST]).toEqual(['jc-irish', 'jc-irish-t1']);
    expect(bandsCoverFault('spanish', blag, 50)).toBe('bands do not cover 0 to 50 once');
    expect(bandsCoverFault('jc-english', blag, 50)).toBe('bands do not cover 0 to 50 once');
    expect(bandsCoverFault('spanish', [...blag, { label: 'Lag', marks: range(0, 4) }], 50)).toBe('');
  });

  it("holds the app's tariff check (types/markBank.ts) to the same rule", () => {
    expect([...BANDS_FROM_LOWEST_SUBJECTS]).toEqual([...BANDS_FROM_LOWEST]);
    const q6 = IRISH_HIGHER.find(card => card.id === 'jc-irish-2026-hl-q6') as SecCard;
    expect(tariffReconciles(q6)).toBe(true);
    type Grid = { rubric: { criteria: Array<{ bands?: Array<{ marks: number[] }> }> } };
    const withBands = (marks: number[][], subjectId = q6.subjectId) => {
      const copy = structuredClone(q6) as SecCard & Grid;
      copy.rubric.criteria[0].bands = copy.rubric.criteria[0].bands!.map((band, i) => ({ ...band, marks: marks[i] }));
      return { ...copy, subjectId } as SecCard;
    };
    expect(tariffReconciles(withBands([range(44, 50), range(26, 43), range(5, 24)]))).toBe(false);
    expect(tariffReconciles(withBands([range(43, 50), range(25, 43), range(5, 24)]))).toBe(false);
    expect(tariffReconciles(withBands([range(44, 50), range(25, 43), range(5, 24)], 'spanish'))).toBe(false);
    expect(tariffReconciles(withBands([range(44, 50), range(25, 43), range(0, 24)], 'spanish'))).toBe(true);
  });
});
