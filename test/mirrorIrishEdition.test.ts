/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Irish edition of a Junior Cycle paper takes its topics from the English one, checked against the questions
 * its answer map lists.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { mirrorIrishEditions, questionsInAnswerMap } from '../scripts/paper-trail/topic-tags/mirror-irish-edition.mjs';

const paper = (year: number, lang: 'ev' | 'iv', ns: string[], topic = 'jc-x-0-1') => ({
  subjectId: 'jc-x', level: 'common', lang, year, paperKey: 'single',
  fileid: `JC999CLP000${lang.toUpperCase()}.pdf`, q: ns.map(n => ({ n, primary: topic })),
});

describe('mirror-irish-edition', () => {
  it('takes questions carded later (listening) when the Irish edition prints them', () => {
    const papers = [paper(2025, 'ev', ['1', '9']), paper(2025, 'iv', ['9'], 'jc-x-0-2')];
    const result = mirrorIrishEditions('jc-x', papers, () => ['1', '9']);
    expect(result.papers[1].q).toEqual(papers[0].q);
    expect([result.changed, result.added]).toEqual([1, 0]);
    expect(papers[1].q, 'the papers passed in are left alone').toHaveLength(1);
  });

  it('refuses a question the Irish edition does not print', () => {
    const papers = [paper(2025, 'ev', ['1', '9']), paper(2025, 'iv', ['9'])];
    expect(() => mirrorIrishEditions('jc-x', papers, () => ['9'])).toThrow('the Irish edition has no question 1');
    expect(() => mirrorIrishEditions('jc-x', papers, () => null)).toThrow('the Irish edition has no question 1');
    expect(() => mirrorIrishEditions('jc-x', papers.slice(0, 1), () => ['9'])).toThrow('the Irish edition has no question 1');
  });

  it('adds an Irish edition that has an answer map and no tags, and none where there is no map', () => {
    const papers = [paper(2026, 'ev', ['1']), paper(2025, 'ev', ['1']), paper(2025, 'iv', ['1'])];
    const added = mirrorIrishEditions('jc-x', papers, () => ['1']);
    expect(added.papers.map((p: { year: number; lang: string }) => `${p.year} ${p.lang}`)).toEqual(['2026 ev', '2025 ev', '2026 iv', '2025 iv']);
    expect(added.papers[2]).toEqual({ ...papers[0], lang: 'iv', fileid: 'JC999CLP000IV.pdf' });
    expect(mirrorIrishEditions('jc-x', papers, () => null).papers).toEqual(papers);
  });

  it('reads the real answer maps', () => {
    expect(questionsInAnswerMap({ year: 2023, fileid: 'JC010CLP000IV.pdf' })).toHaveLength(18);
    expect(questionsInAnswerMap({ year: 1999, fileid: 'JC010CLP000IV.pdf' })).toBeNull();
  });
});
