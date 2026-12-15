import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/arabic/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/arabic/ordinary';
import type { SecCard } from '../types/markBank';

const proof = JSON.parse(readFileSync(
  'scripts/markbank/serving-audit/arabic-2017-2021-20261214/source-boundary-proof.json', 'utf8',
)) as {
  changes: Record<string, { beforeSource: SecCard['sourceMaterial']; afterSource: SecCard['sourceMaterial'] }>;
  affectedSourceIds: string[];
};
const served = new Map([...HIGHER, ...ORDINARY].map(card => [card.id, card]));

describe('Arabic 2017–2021 release source readers', () => {
  it('serves the 59 visually reviewed original-PDF boundaries', () => {
    // 110 retained regions inspected on 14 December 2026. Blank end sheets
    // were rejected; shared passages, poems, tariffs and picture prompts kept.
    expect(Object.keys(proof.changes)).toHaveLength(59);
    for (const [id, change] of Object.entries(proof.changes)) {
      expect(change.beforeSource?.regions, id).toBeUndefined();
      expect(served.get(id)?.sourceMaterial, id).toEqual(change.afterSource);
    }
  });

  it('bounds every source attachment on this release’s new or repaired cards', () => {
    expect(proof.affectedSourceIds).toHaveLength(75);
    for (const id of proof.affectedSourceIds) {
      const source = served.get(id)?.sourceMaterial;
      expect(source, id).toBeDefined();
      expect(source?.regions?.length, id).toBeGreaterThan(0);
      for (const page of source?.pages ?? []) {
        expect(source?.regions?.some(region => !Array.isArray(region) && region.p === page), `${id} page ${page}`).toBe(true);
      }
    }
  });

  it('keeps composition pictures while excluding the printed blank end sheets', () => {
    for (const year of [2017, 2018]) {
      const source = served.get(`ara-${year}-ol-q15`)?.sourceMaterial;
      expect(source?.pages).toEqual([10, 11]);
      expect(source?.regions?.some(region => !Array.isArray(region) && region.p === 11)).toBe(true);
      expect(source?.regions?.some(region => !Array.isArray(region) && region.p === 12)).toBe(false);
    }
  });
});
