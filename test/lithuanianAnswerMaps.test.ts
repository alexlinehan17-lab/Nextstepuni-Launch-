/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The ten Lithuanian answer maps re-keyed to the PRINTED numbering (languages-q3 lane, 29 Nov 2026;
 * scripts/paper-trail/lithuanian_answer_specs.py through the shared lang_reading.py, unchanged).
 *
 * The Topic Atlas takes a row's crop from the paper's answer map by the row's number. These ten maps used to
 * number the reading sub-parts (2024/2025 Higher), stray regions inside the reading texts (2022 and 2024
 * Ordinary) or the three parts (2015-2017 Higher), so vaultResolve.ts makes the Atlas prefer the hosted anchors
 * for them (VAULT_PREFER_ANCHOR_PAPERS). Re-keyed, each map must open every Atlas row exactly where the Atlas
 * opens it today, so the Storage copies can be replaced and the override retired without moving a crop.
 */

import { readFileSync } from 'fs';
import path from 'path';
import { describe, it, expect } from 'vitest';
import { isAnswerMap } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import type { PaperAnswerMap } from '../types/paperTrail';

const ROOT = path.resolve(__dirname, '..');
const read = <T,>(file: string): T => JSON.parse(readFileSync(path.join(ROOT, file), 'utf8')) as T;

const PAPERS: [number, string][] = [
  [2015, 'LC550ALP000EV.pdf'], [2016, 'LC550ALP000EV.pdf'], [2017, 'LC550ALP000EV.pdf'],
  [2022, 'LC550GLP000EV.pdf'], [2022, 'LC550GLP000IV.pdf'],
  [2024, 'LC550ALP000EV.pdf'], [2024, 'LC550ALP000IV.pdf'], [2024, 'LC550GLP000EV.pdf'],
  [2025, 'LC550ALP000EV.pdf'], [2025, 'LC550ALP000IV.pdf'],
];

type AtlasPaper = { subjectId: string; year: number; fileid: string; q: { n: string }[] };
const atlas = read<AtlasPaper[]>('data/paperTrail/paperTopicTags.json');

describe('Lithuanian answer maps at the printed numbering', () => {
  for (const [year, fileid] of PAPERS) {
    it(`${year} ${fileid}: every Atlas row opens where the Atlas opens it today, with its scheme crop`, () => {
      const map = read<PaperAnswerMap>(`scripts/paper-trail/answers/${year}/${fileid}.json`);
      const anchors = read<PaperAnswerMap>(`public/paper-anchors/${year}/${fileid}.json`);
      const rows = atlas.find(p => p.subjectId === 'lithuanian' && p.year === year && p.fileid === fileid);
      expect(rows, 'the paper is in the Topic Atlas').toBeDefined();
      expect(isAnswerMap(map)).toBe(true);
      expect(map.paperFileid).toBe(fileid);
      expect(map.schemeFileid).toBe(fileid);
      // the map numbers exactly the Atlas rows, in print order, and nothing else
      expect(map.q.map(q => q.n)).toEqual(rows!.q.map(q => q.n));
      expect(map.q.map(q => q.n)).toEqual(anchors.q.map(q => q.n));
      for (const q of map.q) {
        const a = anchors.q.find(x => x.n === q.n)!;
        expect(q.label, `row ${q.n}`).toBe(a.label);
        expect([q.pP, q.pY[0], q.endP, q.endY], `row ${q.n} start and end`).toEqual([a.pP, a.pY[0], a.endP, a.endY]);
        const crop = paperRegionFor(map.q, q.n, map.maxCropPages ?? 4);
        expect(crop, `row ${q.n} paper crop`).not.toBeNull();
        expect(crop, `row ${q.n} paper crop`).toEqual(paperRegionFor(anchors.q, q.n, anchors.maxCropPages ?? 4));
        expect(q.mode).toBe('crop');
        expect(schemeRegionFor(q).length, `row ${q.n} scheme crop`).toBeGreaterThan(0);
      }
      // scheme crops start in print order (Questions 3-5 of a Higher paper share Section B's one grid)
      const starts = map.q.map(q => [q.region[0].p, q.region[0].r![1]] as const);
      for (let i = 1; i < starts.length; i++) {
        const [p0, y0] = starts[i - 1];
        const [p1, y1] = starts[i];
        expect(p1 > p0 || (p1 === p0 && y1 >= y0), `row ${map.q[i].n} scheme start`).toBe(true);
      }
    });
  }
});
