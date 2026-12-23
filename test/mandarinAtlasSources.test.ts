import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { paperRegionFor, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import { preferredAnswersUrl } from '../components/PaperTrail/vaultResolve';
import type { PaperAnswerMap } from '../types/paperTrail';

const readMap = (directory: string, year: number, fileid: string): PaperAnswerMap =>
  JSON.parse(readFileSync(path.resolve(__dirname, '..', directory, String(year), `${fileid}.json`), 'utf8'));

describe('Mandarin written Atlas sources', () => {
  it('retains the last 2023 Ordinary response grid and excludes the next task', () => {
    const anchors = readMap('public/paper-anchors', 2023, 'LC566GLP000EV.pdf');
    const last = paperRegionFor(anchors.q, '6')?.at(-1);
    expect(last?.p).toBe(13);
    expect(last?.r?.[3]).toBeGreaterThan(.833);
    expect(last?.r?.[3]).toBeLessThan(.85);
  });

  it.each([2022, 2023, 2024, 2025])('uses printed Q5 and Q6 in the %i Atlas while preserving legacy full-paper identities', year => {
    const fileid = 'LC566GLP000EV.pdf';
    const storage = 'https://storage/legacy-map.json';
    expect(preferredAnswersUrl('mandarin-chinese', year, fileid, storage, 'paper')).toBe(storage);
    expect(preferredAnswersUrl('mandarin-chinese', year, fileid, storage, 'topic'))
      .toBe(`/paper-topic-answers/${year}/${fileid}.json`);
    const legacy = readMap('scripts/paper-trail/answers', year, fileid);
    const topic = readMap('public/paper-topic-answers', year, fileid);
    expect(legacy.q.find(q => q.n === '5')?.label).toBe('Writing · Q6');
    expect(topic.q.slice(0, 4)).toEqual(legacy.q.slice(0, 4));
    expect(topic.q.map(q => q.n)).toEqual(['1', '2', '3', '4', '5', '6']);
    expect(topic.q.slice(4).map(q => q.label)).toEqual(['Writing · Q5', 'Writing · Q6']);
    expect(paperRegionFor(topic.q, '5')?.map(r => r.p)).toEqual(year === 2023 ? [11] : [10, 11]);
    expect(paperRegionFor(topic.q, '6')?.map(r => r.p)).toEqual([12, 13]);
    const schemePages = year === 2022 ? [[8], [9]] : year === 2023 ? [[8], [8, 9]] : year === 2024 ? [[6], [6, 7]] : [[5], [6]];
    expect(schemeRegionFor(topic.q[4]).map(r => r.p)).toEqual(schemePages[0]);
    expect(schemeRegionFor(topic.q[5]).map(r => r.p)).toEqual(schemePages[1]);
  });

  it.each([2022, 2023, 2024, 2025, 2026])('retains every page of Ordinary writing questions in %i', year => {
    const anchors = readMap('public/paper-anchors', year, 'LC566GLP000EV.pdf');
    expect(paperRegionFor(anchors.q, '5')?.map(r => r.p)).toEqual(year === 2023 ? [11] : [10, 11]);
    expect(paperRegionFor(anchors.q, '6')?.map(r => r.p)).toEqual([12, 13]);
  });
});
