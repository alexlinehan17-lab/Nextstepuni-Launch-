import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { answerMapUrls, preferredAnswersUrl, resolveSibling } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, questionsInDisplayOrder, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import type { PaperAnswerMap } from '../types/paperTrail';

const file = 'LC098GLP000EV.pdf';
const subject = 'home-economics-s-and-s';
const read = (path: string): PaperAnswerMap => JSON.parse(readFileSync(path, 'utf8')) as PaperAnswerMap;
const packet = 'scripts/paper-trail/home-economics-serving';
const legacy = read(`${packet}/2012-ordinary-legacy.json`);
const source = read(`scripts/paper-trail/answers/2012/${file}.json`);
const full = read(`public/paper-answers/2012/${file}.json`);
const atlas = read(`public/paper-topic-answers/2012/${file}.json`);

describe('Home Economics 2012 Ordinary completed answers', () => {
  it('retains the original 18 link meanings and appends the two missing Section B questions', () => {
    expect(full.q.map(q => q.n)).toEqual(Array.from({ length: 20 }, (_, i) => String(i + 1)));
    for (const old of legacy.q) {
      const current = full.q.find(q => q.n === old.n)!;
      expect([current.label, current.pP]).toEqual([old.label, old.pP]);
    }
    expect(full.q.slice(15).map(q => [q.n, q.label, q.topicN])).toEqual([
      ['16', 'Section C · Q1', '18'], ['17', 'Section C · Q2', '19'], ['18', 'Section C · Q3', '20'],
      ['19', 'Section B · Q4', '16'], ['20', 'Section B · Q5', '17'],
    ]);
    expect(questionsInDisplayOrder(full.q).map(q => q.label)).toEqual(source.q.map(q => q.label));
  });

  it('uses the exact reviewed source crops and keeps all Atlas objects and identities unchanged', () => {
    expect(atlas).toEqual(source);
    for (const current of full.q) {
      const original = atlas.q.find(q => q.n === current.topicN)!;
      const { n: _n, topicN: _topicN, ...rest } = current;
      expect({ ...rest, n: original.n }).toEqual(original);
      expect(schemeRegionFor(current)).toEqual(schemeRegionFor(original));
      expect(paperRegionFor(full.q, current.n)).toEqual(paperRegionFor(atlas.q, original.n));
      expect(paperRegionFor(full.q, current.n)).not.toBeNull();
    }
    const pins = JSON.parse(readFileSync(`${packet}/source.json`, 'utf8')) as { legacySha256: string; reviewedMapSha256: string };
    const sha = (path: string) => createHash('sha256').update(readFileSync(path)).digest('hex');
    expect(sha(`${packet}/2012-ordinary-legacy.json`)).toBe(pins.legacySha256);
    expect(sha(`scripts/paper-trail/answers/2012/${file}.json`)).toBe(pins.reviewedMapSha256);
  });

  it('loads the appropriate answer map through both real reader routes', () => {
    const storage = 'https://storage.example/legacy-answers';
    expect(preferredAnswersUrl(subject, 2012, file, storage)).toBe(`/paper-answers/2012/${file}.json`);
    expect(preferredAnswersUrl(subject, 2012, file, storage, 'topic')).toBe(`/paper-topic-answers/2012/${file}.json`);
    const sibling = resolveSibling({ subjectId: subject, year: 2012, level: 'ordinary', lang: 'ev', fileid: file, paperKey: 'single', n: '16' });
    expect(sibling).not.toBeNull();
    expect(answerMapUrls(sibling!)[0]).toBe(`/paper-topic-answers/2012/${file}.json`);
    expect(preferredAnswersUrl(subject, 2011, file, storage)).toBe(storage);
  });
});
