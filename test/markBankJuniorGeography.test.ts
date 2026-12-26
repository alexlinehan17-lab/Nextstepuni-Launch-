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
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { isPointCard } from '../types/markBank';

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
  2025: { cards: 66, questions: [33, 45, 45, 48, 26, 30, 49, 44, 40] },
  2024: { cards: 70, questions: [40, 36, 53, 43, 58, 31, 29, 39, 31] },
  2023: { cards: 63, questions: [35, 52, 36, 26, 33, 32, 33, 31, 53, 29] },
  2022: { cards: 64, questions: [32, 49, 44, 38, 33, 32, 27, 49, 56] },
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
  // 2023's map is held in the archive as a picture, not a PDF (Ordnance Survey 1:50,000, Dungarvan).
  const MAP_FILE: Record<number, string> = { 2023: 'JC005CLP003EV.jpg' };
  it('every question resolves to the written paper, and each sheet to its own file', async () => {
    const { resolvePaperFileid, resolveCompanionFileid } = await import('../scripts/markbank/paperIndex.mjs');
    for (const [year, sitting] of Object.entries(SITTINGS)) {
      for (let q = 1; q <= sitting.questions.length; q += 1) {
        expect(resolvePaperFileid('jc-geography', Number(year), 'common', `Q${q}`)).toBe('JC005CLP000EV');
      }
      expect(resolveCompanionFileid('jc-geography', Number(year), 'common', 'Map')).toBe(MAP_FILE[Number(year)] ?? 'JC005CLP003EV');
      expect(resolveCompanionFileid('jc-geography', Number(year), 'common', 'Source Paper')).toBe('JC005CLPC00EV');
    }
  });

  // A part that measures on the map carries the ruler and the printed scale bar beside the cut of the map.
  for (const id of ['jc-geography-2026-cl-q2-c-iii', 'jc-geography-2025-cl-q9-b-iv']) {
    it(`the map measuring card ${id} carries the ruler, the scale bar and the legend`, () => {
      const card = authored.find(c => c.id === id)!;
      expect(card.sourceMaterial).toMatchObject({ sourceLabel: 'Map', measurementRequired: true });
      expect(sourcesOf(card).map(source => source.label)).toEqual(['OS MAP', 'SCALE', 'LEGEND']);
    });
  }

  // 2024 Q4(b)(i) measures on the Ordnance Survey extract printed in the paper itself (page 12), not on a sheet beside
  // it: the paper's own map carries the ruler too.
  it('the measuring card on the map printed in the paper carries the ruler, the scale bar and the legend', () => {
    const card = authored.find(c => c.id === 'jc-geography-2024-cl-q4-b-i')!;
    expect(card.sourceMaterial).toMatchObject({ label: 'OS MAP', measurementRequired: true });
    expect(card.sourceMaterial?.sourceLabel).toBeUndefined();
    expect(sourcesOf(card).map(source => source.label)).toEqual(['OS MAP', 'SCALE', 'LEGEND']);
  });

  // jc_geography_paper.py: 2024 Q3(b) prints its letter and its first roman as one bold piece, "(b) (i)". The reader
  // reads it as two labels, so part (b)(i) and part (b)(ii) are each a card of their own.
  it('a letter and its first roman printed as one piece are read as two labels', () => {
    const ids = authored.map(card => card.id);
    expect(ids).toEqual(expect.arrayContaining(['jc-geography-2024-cl-q3-b-i', 'jc-geography-2024-cl-q3-b-ii']));
    expect(ids).not.toContain('jc-geography-2024-cl-q3-b');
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
  // A card draws a picture sheet whole when it has no light picture of it, and 2023's map is a 9 MB picture 6987
  // pixels across with the copyright panel beside the extract: every card cut from it draws from the light picture
  // (1300 pixels across, cut to the map's frame) that scripts/markbank/pictures/build.py makes for Geography's
  // picture sheets.
  it('a card on the map printed as a picture draws it from a light picture', () => {
    const pictures = JSON.parse(readFileSync(resolve(ROOT, 'components/MarkBank/cards/pictures/jc-geography.json'), 'utf8')) as {
      previews: [string, number, number][]; cards: Record<string, [number, string[], Record<string, number>?][]>;
    };
    const onMap = authored.filter(card => card.year === 2023 && sourcesOf(card).some(source => source.sourceLabel === 'Map'));
    expect(onMap.length).toBe(5);
    for (const card of onMap) {
      const index = sourcesOf(card).findIndex(source => source.sourceLabel === 'Map');
      const entry = pictures.cards[card.id]?.find(([source]) => source === index);
      expect(entry?.[2], card.id).toEqual({ 1: expect.any(Number) });
      const [file, width] = pictures.previews[entry![2]![1]];
      expect(file, card.id).toBe('/exam-figures/markbank-sheets/jc-geography/2023-JC005CLP003EV-p1.webp');
      expect(width).toBe(1300);
    }
  });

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

  // Desk, 16 Dec 2026: a part with one box to tick shows its printed options as buttons (questionChoices, the card's
  // last lines), true/false included, whether the tick instruction is printed with the part or in the question's
  // introduction. The scheme's answer is one of them, or the option it names in other words (WORDED). A table of
  // several ticks keeps its rows. A tick whose scheme marks only the justification, either box (EITHER), has its
  // buttons and no answer among them.
  const WORDED: Record<string, string> = {
    'jc-geography-2025-cl-q7-b-iv': '3 mm – 6 mm',
    'jc-geography-2023-cl-q5-a-i': 'The left background', // the scheme prints "Left background"
    'jc-geography-2022-cl-q3-b-ii': '4.5 kilometres', // the scheme prints "4.5 km"
    'jc-geography-2022-cl-q5-b-i': 'Coniferous plantation', // the scheme prints "Coniferous"
    'jc-geography-2022-cl-q8-a-i': 'Eurasian plate', // the scheme prints "Eurasian"
  };
  // 2023 Q3(b)(iv): "Answer can reference population rise or population fall, or both" (the scheme's bands).
  const EITHER = new Set(['jc-geography-2023-cl-q3-b-iv']);
  it('a part with one box to tick shows its options as buttons', async () => {
    const built = (await loadCards('jc-geography', 'common')).filter(isPointCard);
    const ticks = built.filter(card => card.rows.length === 1 && /tick(?:ing)? \(✓\)/i.test(`${card.questionText}\n${card.stem ?? ''}`));
    expect(ticks.length).toBeGreaterThan(0);
    for (const card of ticks) {
      const choices = card.questionChoices ?? [];
      expect(choices.length, card.id).toBeGreaterThanOrEqual(2);
      expect(card.questionText.split('\n').slice(-choices.length), card.id).toEqual(choices);
      if (EITHER.has(card.id)) continue;
      expect(choices, card.id).toContain(WORDED[card.id] ?? card.rows[0].verbatim);
    }
  });

  // Desk, 16 Dec 2026: a unit the paper prints raised (km², m³) is lifted raised, never as "km2".
  it('a raised unit is printed raised', async () => {
    const built = await loadCards('jc-geography', 'common');
    // What the student reads; ids keep their plain-digit spelling so they stay pinned.
    const text = JSON.stringify(built, (key, value) => (/(?:^|[a-z])Id$|^id$/.test(key) ? undefined : value));
    expect(text).not.toMatch(/\b(?:km|cm|m)[23]\b/i);
    expect(text).toMatch(/km²/);
  });

  // Desk, 16 Dec 2026: a student cannot read "N3 + VP3". The scheme's key prints N2 / N3 as "Naming worth 2 / 3
  // marks" and a numbered tick as a "valid point", so each naming is its own row and the valid points are slots;
  // the shorthand stays in the note.
  it('a shorthand allocation is claimed in the key\'s own words', async () => {
    const built = (await loadCards('jc-geography', 'common')).filter(isPointCard);
    const rows = built.flatMap(card => card.rows.map(row => ({ card: card.id, row })));
    const shorthand = /\b(?:N|VP|Ev|Dg|DG|EX)\d\b/;
    for (const { card, row } of rows) {
      expect(row.verbatim, card).not.toMatch(shorthand);
      if (row.group?.responseSlotsOnly) expect(row.verbatim, card).toBe('Valid point');
    }
    const q1 = built.find(card => card.id === 'jc-geography-2025-cl-q1-b-iv');
    expect(q1?.rows.map(row => [row.verbatim, row.marks])).toEqual([['Naming', 3], ['Valid point', 2], ['Naming', 3], ['Valid point', 2]]);
    const q2 = built.find(card => card.id === 'jc-geography-2026-cl-q1-b-i');
    expect(q2?.rows.map(row => [row.verbatim, row.marks])).toEqual([['Naming', 2], ['Valid point', 4]]);
    expect(q2?.rows[0].contextNote).toMatch(/^One factor named with two valid points of explanation\nN2 \+ VP2 \+ VP2/);
  });

  it('every built card is the authored card, filed under Geography topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-geography', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-geography-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });
});
