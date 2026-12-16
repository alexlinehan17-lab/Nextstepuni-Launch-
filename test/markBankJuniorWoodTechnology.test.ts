/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Wood Technology in Mark Bank (jc/terminals/wood.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 120 marks in four questions, every question answered. The cards are written by
 * scripts/markbank/authoring/jc_wood_technology_cards.py, which refuses any card whose words are not the paper's or
 * whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark, shows the
 * scheme's sketch before the reveal, or cuts a picture through its own print fails here.
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
const SUBJECT = 'jc-wood-technology';
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; questionChoices?: string[]; figureKey?: string; questionFigureKey?: string;
  labelKey?: { letter: string; meaning: string }[];
  sourceMaterial?: { regions?: Region[] }; additionalSourceMaterials?: { regions?: Region[] }[];
};
type Figure = { src: string; solution?: boolean; questionRef: string; year: number; alt?: string; lettersVisible?: string[] };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, `scripts/markbank/authored/${SUBJECT}.json`), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, `scripts/atlas-model/filings/${SUBJECT}.json`), 'utf8'));
const figures: Record<string, Figure> = JSON.parse(readFileSync(resolve(ROOT, `components/MarkBank/figures-${SUBJECT}.json`), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings/edges.json`), 'utf8'));

// The scheme's total for each question, as it prints them ("Question 1 Total 34 marks").
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2025: { cards: 35, questions: [31, 26, 27, 36] },
  2026: { cards: 36, questions: [34, 31, 33, 22] },
};

describe('Junior Cycle Wood Technology deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === SUBJECT)).toBe(true);
    expect(Object.keys(JUNIOR_DECKS[SUBJECT] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 120 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(120);
    });
  }

  // 2025 and 2026 have no joined parts: every later part leans only on printed pictures and lead-ins, which its card
  // carries.
  it('ids and citations name one printed part each', () => {
    for (const card of authored) {
      expect(card.id, card.id).toMatch(/^jc-wood-technology-\d{4}-cl-q[1-4](?:-[a-h])?(?:-[iv]+)?$/);
      expect(card.questionRef, card.id).toMatch(/^\d{4} CL Q[1-4](?:\([a-h]\))?(?:\([iv]+\))?$/);
    }
  });

  it('a printed choice is offered as printed', () => {
    const choices = Object.fromEntries(authored.filter(card => card.questionChoices).map(card => [card.id, card.questionChoices]));
    expect(choices).toEqual({
      'jc-wood-technology-2025-cl-q2-a': ['Waney edge', 'Broken edge'],
      'jc-wood-technology-2026-cl-q4-a': ['Intarsia', 'Laminating'],
    });
  });

  // 2025 Q2(a): the scheme ticks its answer inside its picture and prints no words for it, so the choices are the
  // paper's buttons and the answer is the scheme's ticked box, whose description names the ticked line.
  it('a choice the scheme ticks in a picture is answered by that picture', () => {
    const card = authored.find(c => c.id === 'jc-wood-technology-2025-cl-q2-a')!;
    expect(figures[card.figureKey!]?.alt).toMatch(/ticks Waney edge\./);
  });

  // The scheme prints its ticks only in a picture, so the table is the card's ask and the answer is the scheme's own
  // ticked table, after the reveal; the builder reads each tick and the picture's description names it.
  it('a tick table the scheme ticks in a picture is answered by that picture', () => {
    const said: Record<string, RegExp> = {
      'jc-wood-technology-2025-cl-q1-a-ii': /trees: True\..*softwood: True\..*growing: False\..*hardwoods: False\.$/,
      'jc-wood-technology-2026-cl-q1-a-i': /: Hardwoods\..*: Hardwoods\..*: Softwoods\.$/,
      'jc-wood-technology-2026-cl-q2-d-i': /plastic: False\..*reshaped: True\..*environment: True\.$/,
    };
    for (const [id, ticks] of Object.entries(said)) {
      const card = authored.find(c => c.id === id)!;
      expect(card.questionChoices, id).toBeUndefined();
      expect(figures[card.figureKey!]?.alt, id).toMatch(ticks);
    }
  });

  // The scheme's own sketch or table is the answer: it is drawn only after the reveal.
  it("the scheme's picture is the answer, shown only after the reveal", () => {
    const keyed = authored.filter(card => card.figureKey);
    expect(keyed).toHaveLength(21);
    for (const card of keyed) {
      const figure = figures[card.figureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBe(true);
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
  });

  // A part that names a lettered label shows the printed picture with its letters, before the reveal, and every
  // letter's meaning is the scheme's.
  it('a lettered picture is the paper\'s, with every letter it shows', () => {
    const lettered = authored.filter(card => card.questionFigureKey);
    expect(lettered.map(card => card.id.replace(`${SUBJECT}-`, '')).sort()).toEqual([
      '2025-cl-q1-b', '2025-cl-q1-d-ii', '2025-cl-q1-d-iii', '2025-cl-q2-a',
      '2026-cl-q1-b-i', '2026-cl-q1-b-ii', '2026-cl-q1-d-i', '2026-cl-q2-b-ii', '2026-cl-q4-d-iv',
    ]);
    for (const card of lettered) {
      const figure = figures[card.questionFigureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBeFalsy();
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(figure.lettersVisible, card.id).toEqual(card.labelKey!.map(label => label.letter));
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
    const used = [...authored.flatMap(card => [card.figureKey, card.questionFigureKey]).filter(Boolean)].sort();
    expect(Object.keys(figures).sort()).toEqual(used);
  });

  // No picture is cut through its own print (desk, 16 Dec 2026): a picture ends on white paper with its last line
  // whole and no neighbouring print in it. jc_wood_technology_edges.py cuts every region out of the paper page and
  // measures every picture, and records what lies in its outermost pixels.
  it('no picture is cut through its own print', () => {
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    for (const card of authored) {
      if (card.figureKey) shown.add(`answer ${card.figureKey}`);
      if (card.questionFigureKey) shown.add(`question ${card.questionFigureKey}`);
    }
    expect(shown.size).toBeGreaterThan(30);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_wood_technology_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Wood Technology strands in the Topic Atlas', async () => {
    const built = await loadCards(SUBJECT, 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-wood-technology-[1-3]-0$/.test(topic)), card.id).toBe(true);
      expect(filings.asks[card.id]?.[0], card.id).toEqual(topics);
    }
  });
});
