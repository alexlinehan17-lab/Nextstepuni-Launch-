import { readFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/lcvp/common';
import { topicForVaultFocus } from '../components/PaperTrail/vaultDeepLink';
import { askInTopic, askRecord, asksForQuestion, atlasLinkForCard, loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { LCVP_DEFERRED_ADDED_IDS } from './fixtures/lcvpDeferredReviewed';

interface Binding {
  sourceAskId: string;
  cardId: string;
  conceptId: string;
  marks: number;
  questionRef: string;
  questionText: string;
  paperPhysicalPages: number[];
  schemePhysicalPages: number[];
}
interface Census { count: number; offeredMarks: number; rows: Array<{ sourceAskId: string; marks: number }> }
const years = [...new Set(LCVP_DEFERRED_ADDED_IDS.map(id => Number(id.split('-')[1])))];
const counted: Record<number, number> = { 2022: 48, 2023: 52 };
const sectionOffsets: Record<string, number> = { A: 0, B: 8, C: 11 };
const read = <T,>(year: number, file: string): T => JSON.parse(readFileSync(
  `${__dirname}/../scripts/markbank/authoring/reviews/lcvp-batch3-20261130/${year}-deferred/${file}`, 'utf8'));

beforeAll(() => loadAtlasModel('lcvp'));

describe.each(years)('LCVP %i deferred: separately read source asks', year => {
  const bindings = read<Binding[]>(year, 'bindings.json');
  const census = read<Census>(year, 'source-census.json');
  const filings = read<Record<string, [string[], string]>>(year, 'filings.json');

  it('has every paper-counted task once, with its own identity and printed marks', () => {
    const cards = CARDS.filter(isPointCard).filter(card => card.year === year && card.id.includes('-deferred-'));
    expect(census.count).toBe(counted[year]);
    expect(cards).toHaveLength(census.count);
    expect(bindings.map(b => b.sourceAskId).sort()).toEqual(census.rows.map(r => r.sourceAskId).sort());
    expect(cards.map(c => c.id).sort()).toEqual(bindings.map(b => b.cardId).sort());
    expect(new Set(bindings.map(b => b.cardId)).size).toBe(census.count);
    expect(cards.reduce((sum, c) => sum + c.totalMarks, 0)).toBe(census.offeredMarks);
    expect(census.offeredMarks).toBe(year === 2022 ? 230 : 235);
    if (year === 2022 || year === 2023) {
      const pair = year === 2022 ? 'b3i' : 'c6b';
      const [first, second] = ['', '-2'].map(suffix =>
        cards.find(c => c.id === `lcvp-${year}-cl-deferred-${pair}${suffix}`)!.rows[0].printedAnswer);
      const [left, right] = year === 2022
        ? ['You can shop at any time.', 'Dealing with returns is more complex']
        : ['Skills – Planning', 'Qualities - Risk taker'];
      expect(first).toContain(left);
      expect(first).not.toContain(right);
      expect(second).toContain(right);
      expect(second).not.toContain(left);
    }
    if (year === 2023) {
      const row = cards.find(c => c.id === 'lcvp-2023-cl-deferred-b3iii')!.rows[0];
      expect(row.printedAnswer).toMatch(/^Advantages\n1\. Workers are happier/);
      expect(row.printedAnswer).toContain('\nDisadvantages\n1. Extra cost');
      expect(row.contextNote).not.toMatch(/Advantages$/);
    }
    for (const b of bindings) {
      const card = cards.find(c => c.id === b.cardId)!;
      expect(card.conceptId, b.cardId).toBe(b.conceptId);
      expect(card.questionRef, b.cardId).toBe(b.questionRef);
      expect(card.questionText, b.cardId).toBe(b.questionText);
      expect(card.totalMarks, b.cardId).toBe(b.marks);
      expect(card.totalMarks, b.cardId).toBe(census.rows.find(r => r.sourceAskId === b.sourceAskId)!.marks);
      expect(card.paperFileid, b.cardId).toBe('LC462CLP000EV-deferred');
      expect(tariffReconciles(card), b.cardId).toBe(true);
      const pages = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].flatMap(m => m?.pages ?? []);
      expect(b.paperPhysicalPages.some(page => pages.includes(page)), b.cardId).toBe(true);
    }
  });

  it('joins each card to its own booklet question and back under its current and saved headings', () => {
    for (const b of bindings) {
      const link = atlasLinkForCard(b.cardId);
      expect(link, b.cardId).not.toBeNull();
      const params = new URL(link!.href, 'https://example.test').searchParams;
      expect(params.get('subject'), b.cardId).toBe('link-modules');
      const ask = askRecord(b.cardId)!;
      const previous = filings[b.cardId][0];
      expect(previous.length, b.cardId).toBeGreaterThan(0);
      for (const id of previous) {
        const resolved = topicForVaultFocus('link-modules', id, ask);
        // Old links identify a printed question, which may contain several independently filed parts.
        const parts = asksForQuestion('link-modules', ask.year, ask.level, ask.fileid, ask.n);
        expect(parts.some(part => askInTopic(part, resolved)), b.cardId).toBe(true);
      }
      expect(ask.topics[0].id, b.cardId).toBe(link!.heading.id);
      expect(params.get('topic'), b.cardId).toBe(link!.heading.id);
      const match = /Section ([ABC]) Q(\d+)/.exec(b.questionRef)!;
      const n = String((sectionOffsets[match[1]] ?? -100) + Number(match[2]));
      expect(params.get('q'), b.cardId).toBe(n);
      expect(asksForQuestion('link-modules', year, 'common', 'LC462CLP000EV-deferred.pdf', n)
        .some(part => part.cardId === b.cardId && part.topics.some(t => t.id === link!.heading.id)), b.cardId).toBe(true);
    }
  });
});
