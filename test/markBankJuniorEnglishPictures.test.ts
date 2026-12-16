/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle English: no picture a card shows is cut through its own print
 * (desk, 16 Dec 2026: 2022 Higher Q7's matching table lost its last row,
 * "Downshot", and the bottom line under it).
 *
 * The pixels are counted by scripts/markbank/authoring/jc_english_edges.py,
 * which renders each cut from the paper and writes the receipt read here. A
 * card that shows a cut the receipt has not measured fails, so a new year
 * cannot ship a picture nobody has checked.
 */
import { describe, expect, it } from 'vitest';
import { loadCards, type Level } from '../components/MarkBank/deck';
import receipt from '../scripts/markbank/authoring/jc_english_edges.json';

type Edge = { key: string; page: number; r: number[]; ink: Record<string, number>; lookedAt: string | null };
const measured = new Map<string, Edge>();
for (const e of receipt.regions as Edge[]) measured.set(`${e.key.split('-p')[0]}|${e.page}|${e.r.join(',')}`, e);

describe('Junior Cycle English card pictures end on white paper', () => {
  for (const level of ['higher', 'ordinary'] as Level[]) {
    it(`${level}: every cut is measured and none runs off its own print`, async () => {
      const cards = await loadCards('jc-english', level);
      const shown: string[] = [];
      const faults: string[] = [];
      for (const card of cards) {
        const [year, lv] = card.id.split('-').slice(2, 4);
        const sources = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].filter(Boolean);
        for (const src of sources) {
          for (const region of (src as { regions?: { p: number; r: number[] }[] }).regions ?? []) {
            const at = `${year}-${lv}|${region.p}|${region.r.join(',')}`;
            shown.push(at);
            const e = measured.get(at);
            if (!e) faults.push(`${card.id} p${region.p} not measured: run jc_english_edges.py`);
            else if (Object.values(e.ink).some(n => n > 0) && !e.lookedAt) faults.push(`${card.id} ${e.key} print at an edge ${JSON.stringify(e.ink)}`);
          }
        }
      }
      expect(shown.length).toBeGreaterThan(0);
      expect(faults).toEqual([]);
    });
  }
});
