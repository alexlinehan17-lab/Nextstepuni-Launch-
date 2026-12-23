import { describe, expect, test } from 'vitest';
import { buildSubjectShowcase } from '@/components/landing/subjectShowcaseSource';
import catalogue from '@/components/landing/subjectShowcase.json';
import sizes from '@/components/MarkBank/cards/sizes.json';
import { shownDeckSizes } from '@/components/MarkBank/juniorRelease';
import { COPY } from '@/components/landing/copy';

describe('published subject inventory', () => {
  test('matches the current shipped content and uses unique subject identities', () => {
    const current = buildSubjectShowcase();
    expect(catalogue).toEqual(current);
    expect(new Set(current.map(item => item.id)).size).toBe(current.length);
    expect(new Set(current.map(item => item.cycle))).toEqual(new Set(['lc', 'jc', 'lca']));
    // Decks students are not shown (an unreleased Junior Cycle subject) are not on the landing page.
    const totalCards = Object.values(shownDeckSizes(sizes)).flatMap(levels => Object.values(levels)).reduce((sum, value) => sum + value, 0);
    expect(current.reduce((sum, subject) => sum + subject.markBankCards, 0)).toBe(totalCards);
    expect(current.every(item => item.markBankCards || item.atlasQuestions || item.paperCount)).toBe(true);
  });

  test('the landing page states the past-paper totals this inventory holds', () => {
    // 7,130 papers in 102 subjects since Agricultural Economics (88 papers) and Technical Drawing (137) left the
    // app on 14 December 2026; the line had read 7,301 and 104 since the archive was extended in October.
    const papers = catalogue.reduce((sum, subject) => sum + subject.paperCount, 0);
    const subjects = catalogue.filter(subject => subject.paperCount > 0).length;
    const line = COPY.numbers.items.find(item => item.label === 'past papers')!;
    expect(line.value).toBe(papers.toLocaleString('en-IE'));
    expect(line.note.startsWith(`${subjects} subjects across the Leaving Cert, LCA and Junior Cycle`)).toBe(true);
  });
});
