import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { answerMapUrls, hostedAnswersUrl, hostedTopicAnswersUrl, isAnswerMap, mergePaperAnchorMetadata, preferredAnswersUrl, resolveSibling } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import type { PaperAnswerMap } from '../types/paperTrail';

const root = path.resolve(__dirname, '..');
const bytes = (p: string) => readFileSync(path.join(root, p));
const read = <T,>(p: string): T => JSON.parse(bytes(p).toString()) as T;
const sha = (b: Buffer) => createHash('sha256').update(b).digest('hex');
const packet = 'scripts/paper-trail/lithuanian_serving';
const papers = [2024, 2025].flatMap(year => ['EV', 'IV'].map(lang => ({ year, fileid: `LC550ALP000${lang}.pdf` })));
const preflight = read<{ results: { year: number; fileid: string; kind: string; http: number; mime: string; sha256: string; localBytesEqual: boolean }[] }>(`${packet}/publication-preflight.json`);

describe('Lithuanian finished answers without losing shipped reading parts', () => {
  for (const { year, fileid } of papers) {
    const tag = `${year} ${fileid}`;
    const original = read<PaperAnswerMap>(`${packet}/legacy/${year}-${fileid}.json`);
    const full = read<PaperAnswerMap>(`public${hostedAnswersUrl(year, fileid)}`);
    const atlas = read<PaperAnswerMap>(`public${hostedTopicAnswersUrl(year, fileid)}`);
    const anchors = read<PaperAnswerMap>(`public/paper-anchors/${year}/${fileid}.json`);

    it(`${tag}: retains all 21 IDs, labels and exact answer regions, then adds the three finished writing tasks`, () => {
      expect(isAnswerMap(full)).toBe(true);
      expect(full.q.map(q => q.n)).toEqual(Array.from({ length: 24 }, (_, i) => String(i + 1)));
      const receipt = preflight.results.find(r => r.year === year && r.fileid === fileid && r.kind === 'answers')!;
      expect(sha(bytes(`${packet}/legacy/${year}-${fileid}.json`))).toBe(receipt.sha256);
      for (const [i, old] of original.q.entries()) {
        const q = full.q[i];
        const { topicN, endP, endY, ...rest } = q;
        expect(topicN).toBe(i < 10 ? '1' : '2');
        if (year === 2025 && fileid.endsWith('IV.pdf')) {
          expect(old.pY[0]).toBe(0);
          expect(q.pY[0]).toBeGreaterThan(0);
          expect({ ...rest, pY: old.pY }).toEqual(old);
        } else {
          expect(rest).toEqual(old);
          expect(paperRegionFor(full.q, q.n)).toEqual(paperRegionFor(original.q, old.n));
        }
        expect(schemeRegionFor(q)).toEqual(schemeRegionFor(old));
        expect(paperRegionFor(full.q, q.n)).not.toBeNull();
        if (i === 20) expect([endP, endY]).toEqual([old.pP, old.pY[1]]);
        else expect([endP, endY]).toEqual([undefined, undefined]);
      }
      for (const [i, q] of full.q.slice(21).entries()) {
        const { topicN, ...rest } = q;
        const source = atlas.q[i + 2];
        expect(topicN).toBe(source.n);
        expect({ ...rest, n: source.n }).toEqual(source);
        expect(paperRegionFor(full.q, q.n, full.maxCropPages)).toEqual(paperRegionFor(atlas.q, source.n, atlas.maxCropPages));
      }
    });

    it(`${tag}: restores all five Atlas reveals with the same complete paper crops`, () => {
      const source = read<PaperAnswerMap>(`scripts/paper-trail/answers/${year}/${fileid}.json`);
      if (year === 2024) expect(atlas).toEqual(source);
      else {
        // No old prompt, answer or ID changes: only the two source passages
        // explicitly required by writing option 3(c) are added to its crop.
        const { maxCropPages, ...rest } = atlas;
        const { paperRegion, ...question } = atlas.q[2];
        expect(maxCropPages).toBe(9);
        expect({ ...rest, q: atlas.q.map((q, i) => i === 2 ? question : q) }).toEqual(source);
        expect(paperRegion?.slice(0, 2)).toEqual([{ p: 4, r: [0, 0, 1, 1] }, { p: 7, r: [0, 0, 1, 1] }]);
        expect(paperRegion?.slice(2)).toEqual(paperRegionFor(source.q, '3', 4));
      }
      expect(atlas.q.map(q => q.n)).toEqual(anchors.q.map(q => q.n));
      for (const q of atlas.q) {
        const merged = mergePaperAnchorMetadata(atlas, anchors, q.n);
        const actual = paperRegionFor(merged.q, q.n, merged.maxCropPages);
        expect(year === 2025 && q.n === '3' ? actual?.slice(2) : actual).toEqual(paperRegionFor(anchors.q, q.n, 4));
        expect(actual).not.toBeNull();
        expect(q.mode).toBe('crop');
        expect(schemeRegionFor(q).length).toBeGreaterThan(0);
      }
      const sibling = resolveSibling({ subjectId: 'lithuanian', year, level: 'higher', lang: fileid.endsWith('IV.pdf') ? 'iv' : 'ev', fileid, n: '3', paperKey: 'single' })!;
      expect(sibling.preferAnchors).toBe(false);
      expect(sibling.answersUrl).toBe(hostedTopicAnswersUrl(year, fileid));
      expect(answerMapUrls(sibling)).toEqual([sibling.answersUrl, sibling.anchorsUrl]);
      // The focused full-paper reader must use the same numbering as the Atlas
      // row. General full-paper Answers keeps the 24 stable part/task links.
      expect(preferredAnswersUrl('lithuanian', year, fileid, 'storage', 'topic')).toBe(sibling.answersUrl);
      expect(preferredAnswersUrl('lithuanian', year, fileid, 'storage')).toBe(hostedAnswersUrl(year, fileid));
    });
  }

  it('uses the six already-published, byte-exact maps instead of paper-only anchors', () => {
    const published = preflight.results.filter(r => r.kind === 'answers' && r.localBytesEqual);
    expect(published).toHaveLength(6);
    for (const r of published) {
      expect(r.http).toBe(200);
      expect(r.mime).toContain('json');
      expect(sha(bytes(`scripts/paper-trail/answers/${r.year}/${r.fileid}.json`))).toBe(r.sha256);
      const sibling = resolveSibling({ subjectId: 'lithuanian', year: r.year, fileid: r.fileid, level: r.fileid.includes('ALP') ? 'higher' : 'ordinary', lang: r.fileid.endsWith('IV.pdf') ? 'iv' : 'ev', n: '3', paperKey: 'single' })!;
      expect(sibling.preferAnchors).toBe(false);
      expect(sibling.answersUrl).toContain('firebasestorage.googleapis.com');
      expect(answerMapUrls(sibling)[0]).toBe(sibling.answersUrl);
    }
  });

  it('does not change routing for a different year or subject', () => {
    expect(preferredAnswersUrl('lithuanian', 2023, 'LC550ALP000EV.pdf', 'storage', 'topic')).toBe('storage');
    expect(preferredAnswersUrl('japanese', 2024, 'LC058ALP000EV.pdf', 'storage', 'topic')).toBe('storage');
  });
});
