import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { paperRegionFor, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import { preferredAnswersUrl } from '../components/PaperTrail/vaultResolve';
import type { PaperAnswerMap } from '../types/paperTrail';

const readMap = (directory: string, year: number, fileid: string): PaperAnswerMap =>
  JSON.parse(readFileSync(path.resolve(__dirname, '..', directory, String(year), `${fileid}.json`), 'utf8'));

describe('Mandarin written Atlas sources', () => {
  it('uses printed Q5 and Q6 in the Atlas while preserving legacy full-paper identities', () => {
    const fileid = 'LC566GLP000EV.pdf';
    const storage = 'https://storage/legacy-map.json';
    expect(preferredAnswersUrl('mandarin-chinese', 2025, fileid, storage, 'paper')).toBe(storage);
    expect(preferredAnswersUrl('mandarin-chinese', 2025, fileid, storage, 'topic'))
      .toBe(`/paper-topic-answers/2025/${fileid}.json`);
    const legacy = readMap('scripts/paper-trail/answers', 2025, fileid);
    const topic = readMap('public/paper-topic-answers', 2025, fileid);
    expect(legacy.q.find(q => q.n === '5')?.label).toBe('Writing · Q6');
    expect(topic.q.slice(0, 4)).toEqual(legacy.q.slice(0, 4));
    expect(topic.q.map(q => q.n)).toEqual(['1', '2', '3', '4', '5', '6']);
    expect(topic.q.slice(4).map(q => q.label)).toEqual(['Writing · Q5', 'Writing · Q6']);
    expect(paperRegionFor(topic.q, '5')?.map(r => r.p)).toEqual([10, 11]);
    expect(paperRegionFor(topic.q, '6')?.map(r => r.p)).toEqual([12, 13]);
    expect(schemeRegionFor(topic.q[4]).map(r => r.p)).toEqual([5]);
    // The Q6 rubric is on page 6; pages 7 onwards belong to listening.
    expect(schemeRegionFor(topic.q[5]).map(r => r.p)).toEqual([6]);
  });

  it.each([2025, 2026])('retains both pages of Ordinary writing questions in %i', year => {
    const anchors = readMap('public/paper-anchors', year, 'LC566GLP000EV.pdf');
    expect(paperRegionFor(anchors.q, '5')?.map(r => r.p)).toEqual([10, 11]);
    expect(paperRegionFor(anchors.q, '6')?.map(r => r.p)).toEqual([12, 13]);
  });
});
