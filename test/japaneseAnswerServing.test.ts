/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import { paperRegionFor, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import {
  answerMapUrls,
  isAnswerMap,
  mergePaperAnchorMetadata,
  resolveSibling,
} from '../components/PaperTrail/vaultResolve';
import type { PaperAnswerMap } from '../types/paperTrail';
import publication from '../scripts/markbank/serving-audit/japanese-answer-maps-20261202.json';

const root = resolve(__dirname, '..');
const readMap = (path: string): PaperAnswerMap => JSON.parse(readFileSync(resolve(root, path), 'utf8'));
const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'japanese');

describe('Japanese answer maps published on 2 December 2026', () => {
  it('pins all enabled source maps to the exact bytes verified at their normal public URLs', () => {
    expect(publication.passed).toBe(true);
    expect(publication.results).toHaveLength(101);
    expect(new Set(publication.results.map(row => row.path)).size).toBe(101);
    for (const row of publication.results) {
      expect(row.passed, row.path).toBe(true);
      expect(row.httpStatus, row.path).toBe(200);
      expect(row.contentType, row.path).toMatch(/^application\/json/);
      const bytes = readFileSync(resolve(root, row.local));
      expect(createHash('sha256').update(bytes).digest('hex'), row.path).toBe(row.sha256);
      expect(isAnswerMap(JSON.parse(bytes.toString())), row.path).toBe(true);
    }
  });

  it('offers the published scheme map for every tagged Japanese paper, retaining paper-only fallback', () => {
    expect(papers).toHaveLength(97);
    for (const paper of papers) {
      const sibling = resolveSibling({ ...paper, n: paper.q[0].n });
      expect(sibling, paper.fileid).not.toBeNull();
      expect(sibling!.schemeUrl, paper.fileid).not.toBeNull();
      expect(sibling!.preferAnchors, `${paper.year}/${paper.fileid}`).toBe(false);
      expect(answerMapUrls(sibling!)).toEqual([sibling!.answersUrl, sibling!.anchorsUrl]);
    }
  });

  it('preserves every existing question crop while supplying its own complete scheme regions', () => {
    let reviewed = 0;
    for (const paper of papers) {
      const answerMap = readMap(`scripts/paper-trail/answers/${paper.year}/${paper.fileid}.json`);
      const anchors = readMap(`public/paper-anchors/${paper.year}/${paper.fileid}.json`);
      expect(anchors.paperOnly).toBe(1);
      for (const tag of paper.q) {
        const label = `${paper.year}/${paper.fileid}/${tag.n}`;
        const answer = answerMap.q.find(q => q.n === tag.n);
        expect(answer, label).toBeDefined();
        expect(answer!.mode, label).toBe('crop');
        expect(schemeRegionFor(answer!), label).not.toHaveLength(0);
        const merged = mergePaperAnchorMetadata(answerMap, anchors, tag.n);
        expect(merged.paperOnly, label).not.toBe(1);
        const previousCrop = paperRegionFor(anchors.q, tag.n, anchors.maxCropPages);
        expect(previousCrop, label).not.toBeNull();
        expect(paperRegionFor(merged.q, tag.n, merged.maxCropPages), label).toEqual(previousCrop);
        expect(schemeRegionFor(merged.q.find(q => q.n === tag.n)!), label).toEqual(schemeRegionFor(answer!));
        reviewed++;
      }
    }
    expect(reviewed).toBe(1_374);
  });
});
