import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { answerMapUrls, preferredAnswersUrl, resolveSibling } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, printedQuestionAnchors, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import type { PaperAnswerMap } from '../types/paperTrail';

const packet = 'scripts/paper-trail/portuguese-serving';
const read = (path: string): PaperAnswerMap => JSON.parse(readFileSync(path, 'utf8')) as PaperAnswerMap;

describe.each(['EV', 'IV'])('Portuguese 2022 Ordinary %s written answers', lang => {
  const file = `LC018GLP000${lang}.pdf`;
  const full = read(`public/paper-answers/2022/${file}.json`);
  const topic = read(`public/paper-topic-answers/2022/${file}.json`);
  const legacy = read(`${packet}/${file}.legacy.json`);

  it('preserves all old paragraph addresses while exposing exactly five printed questions', () => {
    expect(full.q.map(q => q.n)).toEqual(Array.from({ length: 11 }, (_, i) => String(i + 1)));
    for (const old of legacy.q) {
      const current = full.q.find(q => q.n === old.n)!;
      expect([current.pP, current.pY, current.region]).toEqual([old.pP, old.pY, old.region]);
      const parent = full.q.find(q => q.n === current.parentN)!;
      expect(current.topicN).toBe(Number(old.n) <= 5 ? '1' : '2');
      expect(paperRegionFor(full.q, current.n, full.maxCropPages)).toEqual(parent.paperRegion);
      expect(schemeRegionFor(current)).toEqual(parent.region);
    }
    expect(printedQuestionAnchors(full.q).map(q => q.topicN)).toEqual(['1', '2', '3', '4', '5']);
    expect(printedQuestionAnchors(topic.q).map(q => q.n)).toEqual(['1', '2', '3', '4', '5']);
  });

  it('keeps complete passages, all writing choices and only the appropriate written scheme', () => {
    expect(topic.q.map(q => q.paperRegion!.map(r => r.p))).toEqual([[3, 4, 5], [3, 6, 7], [8, 9, 10], [11, 12], [11, 13]]);
    expect(topic.q.map(q => schemeRegionFor(q).map(r => r.p))).toEqual([[2, 3, 4, 5, 6, 7], [2, 3, 4, 8, 9], [2, 3, 4, 10, 11, 12], [2, 3, 4, 13, 14], [2, 3, 4, 15, 16]]);
    for (const q of topic.q) {
      expect(paperRegionFor(topic.q, q.n, topic.maxCropPages)).toEqual(q.paperRegion);
      expect(schemeRegionFor(q).every(s => s.p < 17 && s.r?.length === 4)).toBe(true);
      const stable = full.q.find(row => !row.parentN && row.topicN === q.n)!;
      const { topicN: _topicN, ...rest } = stable;
      expect({ ...rest, n: q.n }).toEqual(q);
    }
    expect(topic.q[2].schemeNote).toContain('(g)–(j)');
    expect(topic.q[2].schemeNote).toContain('(e)–(h)');
    const anchors = read(`public/paper-anchors/2022/${file}.json`);
    expect(anchors.paperOnly).toBe(1);
    expect(anchors.schemeFileid).toBe('');
    expect(anchors.q.map(q => q.paperRegion)).toEqual(topic.q.map(q => q.paperRegion));
    expect(anchors.q.every(q => q.region.length === 0)).toBe(true);
    expect(anchors.q.every(q => q.mode === 'pagejump' && q.conf === 0)).toBe(true);
  });

  it('uses the correct map in both real reader routes without changing other papers', () => {
    const storage = 'https://storage.example/old';
    expect(preferredAnswersUrl('portuguese', 2022, file, storage)).toBe(`/paper-answers/2022/${file}.json`);
    expect(preferredAnswersUrl('portuguese', 2022, file, storage, 'topic')).toBe(`/paper-topic-answers/2022/${file}.json`);
    const sibling = resolveSibling({ subjectId: 'portuguese', year: 2022, level: 'ordinary', lang: lang.toLowerCase() as 'ev' | 'iv', fileid: file, paperKey: 'single', n: '3' });
    expect(sibling).not.toBeNull();
    expect(answerMapUrls(sibling!)[0]).toBe(`/paper-topic-answers/2022/${file}.json`);
    // 2023 Ordinary IV now has its own reviewed correction; use an untouched year.
    expect(preferredAnswersUrl('portuguese', 2020, file, storage)).toBe(storage);
    expect(read(`scripts/paper-trail/answers/2022/${file}.json`)).toEqual(full);
  });
});

it('retains the exact authored Portuguese cards, generated decks and established topic tags', () => {
  const receipt = JSON.parse(readFileSync(`${packet}/source.json`, 'utf8')) as { preservedFilesSha256: Record<string, string> };
  for (const [file, hash] of Object.entries(receipt.preservedFilesSha256)) {
    expect(createHash('sha256').update(readFileSync(file)).digest('hex')).toBe(hash);
  }
});
