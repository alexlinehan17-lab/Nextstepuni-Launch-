/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Home Economics in Mark Bank (jc/terminals/home.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 320 marks: ten Section A questions of 8 marks
 * and three Section B questions of 80. The cards are written by
 * scripts/markbank/authoring/jc_home_economics_cards.py, which refuses any
 * card whose words are not the paper's or whose rows are not the scheme's; this
 * pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { CURRICULUM } from '../curriculum';
import { ladderGroupMarks } from '../types/markBank';

const ROOT = resolve(__dirname, '..');
type AuthoredRow = { kind: string; verbatim: string; group?: { claimMax: number; perOptionSteps?: number[] }; marks: number; route?: string; alone?: boolean; permittedMarks?: number[]; parts?: { marks: number; permittedMarks?: number[] }[] };
type Region = { p: number; r: number[] };
type Authored = { id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[]; rows: AuthoredRow[]; stem?: string; sourceMaterial?: { regions?: Region[] }; additionalSourceMaterials?: { regions?: Region[] }[] };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-home-economics.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-home-economics.json'), 'utf8'));

// The scheme's total for each question, as it prints them.
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2022: { cards: 34, questions: [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 80, 80, 80] },
  2023: { cards: 30, questions: [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 80, 80, 80] },
  2024: { cards: 35, questions: [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 80, 80, 80] },
  2025: { cards: 32, questions: [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 80, 80, 80] },
  2026: { cards: 32, questions: [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 80, 80, 80] },
};

describe('Junior Cycle Home Economics deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-home-economics')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-home-economics'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 320 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(320);
    });
  }

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026): the
  // sentence that points at it is left out, and the other printed sentences are kept as printed.
  const SOURCE = '(?:account|cartoon|sources?|extracts?|photographs?|posters?|maps?|documents?|pictures?|images?|illustrations?|timeline|letters?|speech|diary|table|text|diagram|drawings?|paintings?|graphs?|comics?|charts?)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    expect(POINTS_AT.test('Read the following account and answer the questions which follow.')).toBe(true);
    expect(POINTS_AT.test('Look at the sources below and answer the questions.')).toBe(true);
    expect(POINTS_AT.test('The drawing below contrasts life in France with life in England.')).toBe(true);
    expect(POINTS_AT.test('The following two sources relate to the Easter Rising.')).toBe(true);
    const pointing = authored
      .filter(card => !card.sourceMaterial && card.stem)
      .filter(card => card.stem!.split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(card => card.id);
    expect(pointing).toEqual([]);
  });

  // Each point earns only the steps the scheme prints (home.md): a graded row and each of its points carry their
  // permitted marks, so a point the scheme marks 4:2:0 can never be given a 3.
  it('every graded point carries the marks the scheme permits, and they reach its full marks', () => {
    for (const card of authored) {
      for (const row of card.rows) {
        for (const part of row.parts ?? []) {
          expect(part.permittedMarks, card.id).toBeDefined();
          expect(Math.max(...part.permittedMarks!), card.id).toBe(part.marks);
        }
        if (row.permittedMarks) expect(Math.max(...row.permittedMarks), card.id).toBe(row.marks);
      }
    }
  });

  // "2 correctly identified statements @ 3 marks each, 1 @ 2 marks" (2023 Q9) pays any two right at 3 and the third at 2,
  // whichever it is (desk, 16 Dec 2026): one set with falling steps, never rows fixed at 3, 3 and 2, which would pay the
  // first and third right 5 instead of 6. No true-or-false card in any year fixes unequal marks to its lines.
  it('a true-or-false set pays its steps in falling order, whichever statements are right', () => {
    const q9 = authored.find(card => card.id === 'jc-home-economics-2023-cl-q9')!;
    expect(q9.rows.map(row => row.kind)).toEqual(['anyN']);
    const group = { ...q9.rows[0].group!, perOptionSteps: q9.rows[0].group!.perOptionSteps! };
    expect(group.perOptionSteps).toEqual([3, 3, 2]);
    expect(ladderGroupMarks(group, [0, 2])).toBe(6);
    expect(ladderGroupMarks(group, [2])).toBe(3);
    expect(ladderGroupMarks(group, [0, 1, 2])).toBe(8);
    for (const card of authored) {
      const lines = card.rows.filter(row => row.kind === 'point' && / — (True|False)$/.test(row.verbatim));
      expect(new Set(lines.map(row => row.marks)).size, card.id).toBeLessThanOrEqual(1);
    }
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026): a table, panel or drawing ends on white paper
  // with its last line whole. jc_home_economics_edges.py cuts every region out of the paper page and records what lies in
  // its outermost pixels; a region with print on an edge passes only as a photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-home-economics-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_home_economics_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  // 2023 Q8 is answered by writing four words into a drawing's boxes; the scheme answers with the filled drawing,
  // which the card shows only once the answer is revealed (jc_home_economics_cards.py answer_pictures).
  it("a scheme's answer picture is the file its manifest names, held back until the answer is shown", async () => {
    const built = await loadCards('jc-home-economics', 'common');
    const figures: Record<string, { src: string; md5: string; solution?: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'components/MarkBank/figures-jc-home-economics.json'), 'utf8'));
    const withFigure = built.filter(card => 'figure' in card && card.figure);
    expect(withFigure.map(card => card.id)).toEqual(['jc-home-economics-2023-cl-q8']);
    expect(Object.keys(figures)).toEqual(['jc-home-economics-2023-CL-scheme-q8']);
    for (const [key, figure] of Object.entries(figures)) {
      expect(figure.solution, key).toBe(true);
      const bytes = readFileSync(resolve(ROOT, 'public', figure.src.replace(/^\//, '')));
      expect(createHash('md5').update(bytes).digest('hex'), key).toBe(figure.md5);
    }
  });

  it('every built card is the authored card, filed under Home Economics topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-home-economics', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-home-economics-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });

  // The topics are the specification's 41 learning outcomes under its three strands (desk, 16 Dec 2026), and
  // every card files under one of them; the placeholder topics 2-0, 3-0 and 4-0 are gone and never reused.
  it('Home Economics topics are the 41 learning outcomes, and every card files under one', () => {
    const subject = CURRICULUM.find(entry => entry.id === 'jc-home-economics');
    const outcomes = (subject?.strands ?? []).map(strand => [strand.id, strand.subtopics.length]);
    expect(outcomes).toEqual([['jc-home-economics-2', 19], ['jc-home-economics-3', 13], ['jc-home-economics-4', 9]]);
    const ids = new Set((subject?.strands ?? []).flatMap(strand => strand.subtopics.map(topic => topic.id)));
    expect([...ids].some(id => /-\d-0$/.test(id))).toBe(false);
    for (const card of authored) for (const topic of [card.topicId, ...(card.additionalTopicIds ?? [])]) expect(ids.has(topic), `${card.id} ${topic}`).toBe(true);
  });
});
