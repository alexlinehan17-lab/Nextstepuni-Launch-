import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { answerMapUrls, preferredAnswersUrl, resolveSibling } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, printedQuestionAnchors, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import type { PaperAnswerMap } from '../types/paperTrail';

const packet = 'scripts/paper-trail/portuguese-modern-serving';
const read = (path: string): PaperAnswerMap => JSON.parse(readFileSync(path, 'utf8')) as PaperAnswerMap;
const cases = [
  { year: 2023, file: 'LC018ALP000EV.pdf', level: 'higher', lang: 'ev', legacyCount: 8,
    paper: [[3, 4, 5, 6], [3, 7, 8, 9, 10, 11], [12, 13, 14], [12, 15, 16], [12, 17, 18]],
    scheme: [[2, 3, 4, 5, 6], [2, 3, 7, 8, 9], [2, 3, 10, 11], [2, 3, 10, 12], [2, 3, 10, 13]], listeningStart: 14 },
  { year: 2023, file: 'LC018ALP000IV.pdf', level: 'higher', lang: 'iv', legacyCount: 8,
    paper: [[3, 4, 5, 6], [3, 7, 8, 9, 10, 11], [12, 13, 14], [12, 15, 16], [12, 17, 18]],
    scheme: [[2, 3, 4, 5, 6], [2, 3, 7, 8, 9], [2, 3, 10, 11], [2, 3, 10, 12], [2, 3, 10, 13]], listeningStart: 14 },
  { year: 2023, file: 'LC018GLP000IV.pdf', level: 'ordinary', lang: 'iv', legacyCount: 6,
    paper: [[3, 4, 5], [3, 6, 7, 8], [3, 9, 10, 11], [12, 13, 14], [12, 15, 16]],
    scheme: [[2, 3, 4, 5], [2, 3, 6, 7], [2, 3, 8, 9], [2, 3, 10, 11], [2, 3, 10, 11, 12]], listeningStart: 13 },
  { year: 2025, file: 'LC018GLP000IV.pdf', level: 'ordinary', lang: 'iv', legacyCount: 5,
    paper: [[3, 4, 5], [3, 6, 7, 8], [3, 9, 10, 11], [12, 13, 14], [12, 15, 16]],
    scheme: [[2, 3, 4, 5, 6], [2, 3, 4, 7, 8], [2, 3, 4, 9, 10], [2, 3, 4, 11], [2, 3, 4, 11]], listeningStart: 12 },
] as const;

describe.each(cases)('Portuguese $year $file written answers', pin => {
  const { year, file } = pin;
  const full = read(`public/paper-answers/${year}/${file}.json`);
  const topic = read(`public/paper-topic-answers/${year}/${file}.json`);
  const legacy = read(`${packet}/${year}-${file}.legacy.json`);

  it('retains the shipped paragraph identity and exposes exactly five real printed questions', () => {
    expect(legacy.q).toHaveLength(pin.legacyCount);
    expect(full.q).toHaveLength(pin.legacyCount + 5);
    for (const old of legacy.q) {
      const current = full.q.find(q => q.n === old.n)!;
      expect([current.pP, current.pY, current.region]).toEqual([old.pP, old.pY, old.region]);
      expect(current.topicN).toBe(year === 2023 && pin.level === 'ordinary' && old.n === '6' ? '2' : '1');
      const parent = full.q.find(q => q.n === current.parentN)!;
      expect(paperRegionFor(full.q, current.n, full.maxCropPages)).toEqual(parent.paperRegion);
      expect(schemeRegionFor(current)).toEqual(parent.region);
    }
    expect(printedQuestionAnchors(full.q).map(q => q.topicN)).toEqual(['1', '2', '3', '4', '5']);
    expect(printedQuestionAnchors(topic.q).map(q => q.n)).toEqual(['1', '2', '3', '4', '5']);
  });

  it('shows complete reading/writing choices, shared instructions and only the written guidance', () => {
    expect(topic.q.map(q => q.paperRegion!.map(r => r.p))).toEqual(pin.paper);
    expect(topic.q.map(q => schemeRegionFor(q).map(r => r.p))).toEqual(pin.scheme);
    expect(topic.maxCropPages).toBe(8);
    for (const q of topic.q) {
      expect(paperRegionFor(topic.q, q.n, topic.maxCropPages)).toEqual(q.paperRegion);
      expect(schemeRegionFor(q).every(s => s.p < pin.listeningStart)).toBe(true);
      const stable = full.q.find(row => !row.parentN && row.topicN === q.n)!;
      const { topicN: _topicN, ...rest } = stable;
      expect({ ...rest, n: q.n }).toEqual(q);
    }
    const anchors = read(`public/paper-anchors/${year}/${file}.json`);
    expect(anchors.paperOnly).toBe(1);
    expect(anchors.schemeFileid).toBe('');
    expect(anchors.q.map(q => q.paperRegion)).toEqual(topic.q.map(q => q.paperRegion));
    expect(anchors.q.every(q => q.region.length === 0 && q.mode === 'pagejump' && q.conf === 0)).toBe(true);
  });

  it('serves reviewed maps through actual full-paper and topic resolvers', () => {
    const storage = 'https://storage.example/old';
    expect(preferredAnswersUrl('portuguese', year, file, storage)).toBe(`/paper-answers/${year}/${file}.json`);
    expect(preferredAnswersUrl('portuguese', year, file, storage, 'topic')).toBe(`/paper-topic-answers/${year}/${file}.json`);
    const sibling = resolveSibling({ subjectId: 'portuguese', year, level: pin.level, lang: pin.lang, fileid: file, paperKey: 'single', n: '3' });
    expect(sibling).not.toBeNull();
    expect(answerMapUrls(sibling!)[0]).toBe(`/paper-topic-answers/${year}/${file}.json`);
    expect(preferredAnswersUrl('portuguese', 2020, file, storage)).toBe(storage);
    expect(read(`scripts/paper-trail/answers/${year}/${file}.json`)).toEqual(full);
  });
});

it('retains the 2023 Ordinary language continuation without leaking the next task', () => {
  const map = read('public/paper-topic-answers/2023/LC018GLP000IV.pdf.json');
  expect(map.q[3].region.at(-1)).toEqual({ p: 11, r: [0, 0.08, 1, 0.58] });
  expect(map.q[4].region.find(s => s.p === 11)).toEqual({ p: 11, r: [0, 0.595, 1, 0.94] });
  expect(map.q[4].region.at(-1)).toEqual({ p: 12, r: [0, 0, 1, 1] });
  expect(map.q[4].region.find(s => s.p === 10)).toEqual({ p: 10, r: [0, 0.08, 1, 0.262] });
});

it('preserves Portuguese authored cards, generated decks and established topic tags byte-for-byte', () => {
  const receipt = JSON.parse(readFileSync(`${packet}/source.json`, 'utf8')) as { preservedFilesSha256: Record<string, string> };
  for (const [file, hash] of Object.entries(receipt.preservedFilesSha256)) {
    expect(createHash('sha256').update(readFileSync(file)).digest('hex')).toBe(hash);
  }
});
