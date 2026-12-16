/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Geography in Mark Bank (jc/terminals/geography.md, 15 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks in ten questions, with two sheets printed beside it: the Ordnance
 * Survey map extract and its legend (the "Source Paper", which carries the scale bar). The cards are written by
 * scripts/markbank/authoring/jc_geography_cards.py, which refuses any card whose words are not the paper's or whose
 * rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here, and the
 * shared lines the subject added (deck.ts, paperIndex.mjs, build-deck.mjs) keep doing their one job.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Source = { kind: string; label: string; sourceLabel?: string; regions?: Region[]; measurementRequired?: boolean };
type Authored = {
  id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[];
  questionText: string; sourceMaterial?: Source; additionalSourceMaterials?: Source[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-geography.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-geography.json'), 'utf8'));
const sourcesOf = (card: Authored) => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
  .filter((source): source is Source => Boolean(source));

// The scheme's total for each question, as it prints them (the paper prints none of its own).
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2026: { cards: 79, questions: [35, 38, 39, 47, 42, 32, 42, 26, 28, 31] },
};

describe('Junior Cycle Geography deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-geography')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-geography'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 360 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(360);
    });
  }

  // paperIndex.mjs: the map and its legend are sheets beside the paper, not booklets holding questions, so every
  // question resolves to the one written paper, and each sheet resolves by its own label.
  it('every question resolves to the written paper, and each sheet to its own file', async () => {
    const { resolvePaperFileid, resolveCompanionFileid } = await import('../scripts/markbank/paperIndex.mjs');
    for (let q = 1; q <= 10; q += 1) expect(resolvePaperFileid('jc-geography', 2026, 'common', `Q${q}`)).toBe('JC005CLP000EV');
    expect(resolveCompanionFileid('jc-geography', 2026, 'common', 'Map')).toBe('JC005CLP003EV');
    expect(resolveCompanionFileid('jc-geography', 2026, 'common', 'Source Paper')).toBe('JC005CLPC00EV');
  });

  // A part that measures on the map carries the ruler and the printed scale bar beside the cut of the map.
  it('the map distance card measures, with the scale bar and the legend one tap away', () => {
    const card = authored.find(c => c.id === 'jc-geography-2026-cl-q2-c-iii')!;
    expect(card.sourceMaterial).toMatchObject({ sourceLabel: 'Map', measurementRequired: true });
    expect(sourcesOf(card).map(source => source.label)).toEqual(['OS MAP', 'SCALE', 'LEGEND']);
  });

  // build-deck.mjs: a Geography part that letters a place on the map or photograph the card prints whole is built
  // (the letter is on the picture), where a lettered part with no picture is still dropped for every subject.
  it('a part that letters a place on the printed map is built with that map', async () => {
    const built = await loadCards('jc-geography', 'common');
    const card = built.find(c => c.id === 'jc-geography-2026-cl-q7-b-iv');
    expect(card?.questionText).toMatch(/rectangle labelled X/);
    expect(card?.sourceMaterial?.kind).toBe('source-illustration');
    expect(card?.sourceMaterial?.regions?.length).toBeGreaterThan(0);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026): a chart, table or panel ends on white paper
  // with its last line whole. jc_geography_edges.py cuts every region out of the page it comes from (the paper, the
  // map or the legend) and records what lies in its outermost pixels; a region with print on an edge passes only as
  // a photograph or map cut that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-geography-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => sourcesOf(card)
      .flatMap(source => (source.regions ?? [])
        .map(region => `${card.year} ${source.sourceLabel ?? 'Paper'} p${region.p} ${region.r.map(v => v.toFixed(4)).join(',')}`))));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_geography_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Geography topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-geography', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-geography-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expect(filings.asks[card.id]?.[0], card.id).toEqual(topics);
    }
  });
});
