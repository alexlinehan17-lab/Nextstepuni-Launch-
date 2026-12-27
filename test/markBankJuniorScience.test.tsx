/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Science in Mark Bank (jc/terminals/science.md, 15 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks in sixteen questions: Section A is
 * Q1-Q10 at 15 marks each, Section B Q11-Q14 at 30 and Q15-Q16 at 45. The cards
 * are written by scripts/markbank/authoring/jc_science_cards.py, which refuses
 * any card whose words are not the paper's or whose rows are not the scheme's;
 * this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import SessionScreen, { textBeforeChoices } from '../components/MarkBank/SessionScreen';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { questionParts, type QuestionPart } from '../components/MarkBank/questionParts';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Source = { regions?: Region[]; documentKind?: 'paper' | 'scheme' };
type Authored = {
  id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[];
  stem?: string; questionText: string; questionChoices?: string[]; sourceMaterial?: Source;
  additionalSourceMaterials?: Source[]; figureKey?: string; questionFigureKey?: string;
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-science.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-science.json'), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-science-sittings/edges.json'), 'utf8'));

// The scheme's total for each question, as it prints them.
const SECTIONS = [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 30, 30, 30, 30, 45, 45];
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2026: { cards: 55, questions: SECTIONS },
  2025: { cards: 44, questions: [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 30, 60, 60, 60] },
  2024: { cards: 63, questions: [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 30, 30, 30, 30, 30, 30, 30] },
  2023: { cards: 60, questions: [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 30, 45, 45, 45, 45] },
  2022: { cards: 73, questions: [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 30, 30, 45, 45, 60] },
  2019: { cards: 74, questions: [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 30, 30, 30, 30, 45, 45] },
};

// Cards whose answer, or one part's answer, is only the scheme's drawing.
const DRAWN_ANSWERS = [
  'jc-science-2022-cl-q2-c',
  'jc-science-2023-cl-q13-d-i',
  'jc-science-2023-cl-q13-d-ii',
  'jc-science-2024-cl-q14-a-b-c-d',
  'jc-science-2024-cl-q9-d',
  'jc-science-2025-cl-q13-d',
  'jc-science-2025-cl-q2-a',
  'jc-science-2025-cl-q4-a',
  'jc-science-2026-cl-q10-a-b-c-d-e',
  'jc-science-2026-cl-q13-a-b-c-d',
];

describe('Junior Cycle Science deck', () => {
  it('is a Junior Cycle subject with one Common Level deck, read whole by the paper census', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-science')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-science'] ?? {})).toEqual(['common']);
    expect(readFileSync(resolve(ROOT, 'scripts/markbank/authoring/paper_census.py'), 'utf8'))
      .toContain("'jc-science': {'mode': 'merged'},");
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

  // A card's introduction never sends the student to a picture the card does not show (desk, 15 Dec 2026).
  const POINTS_AT = /\b(?:the )?(?:diagrams?|graphs?|tables?|pictures?|photographs?|images?|drawings?)\b(?: below| above| shows?\b)/i;
  it('a card with no picture has no sentence in its introduction that points at one', () => {
    expect(POINTS_AT.test('The diagram shows the arrangement of equipment used by two students.')).toBe(true);
    expect(POINTS_AT.test('The volume of the sphere was 50 cm³.')).toBe(false);
    const pointing = authored
      .filter(card => !card.sourceMaterial && !card.questionFigureKey && card.stem)
      .filter(card => card.stem!.split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(card => card.id);
    expect(pointing).toEqual([]);
  });

  // No picture may be cut through its own print (desk, 15 Dec 2026): jc_science_edges.py measures every region and
  // figure the deck draws and writes the receipt this reads. A photograph that fills its crop is marked as looked at.
  it('every picture the deck draws was measured, and none has print on its edge', () => {
    // A region of the marking scheme is measured on the scheme's own page, keyed with " scheme".
    const key = (year: number, { p, r }: Region, scheme: boolean) =>
      `${year} p${p} ${r.map(v => v.toFixed(3)).join(',')}${scheme ? ' scheme' : ''}`;
    for (const card of authored) {
      const sources = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])];
      for (const source of sources) for (const region of source?.regions ?? []) {
        const k = key(card.year, region, source?.documentKind === 'scheme');
        expect(edges[k], `${card.id} ${k}`).toBeDefined();
      }
      for (const figure of [card.figureKey, card.questionFigureKey]) if (figure) expect(edges[figure], figure).toBeDefined();
    }
    const cut = Object.entries(edges).filter(([, v]) => Object.keys(v.edges).length && !v.fills).map(([k]) => k);
    expect(cut).toEqual([]);
  });

  it('every built card is the authored card, filed under Science topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-science', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-science-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });

  it('draws a tick-box question as its printed lines, then the options as choices', async () => {
    const built = await loadCards('jc-science', 'common');
    const card = built.find(c => c.id === 'jc-science-2026-cl-q3-a')!;
    const options = (card as { questionChoices?: string[] }).questionChoices!;
    expect(options).toEqual(['Chemical', 'Potential', 'Sound']);
    expect(textBeforeChoices(card.questionText, options))
      .toBe('Which form of energy is stored in an extended spring? Put a tick (✓) in the correct box.');
    render(<SessionScreen cards={[card]} subjectLabel="Science" onGrade={vi.fn()} onExit={vi.fn()} onFinish={vi.fn()} />);
    const choices = screen.getByRole('group', { name: 'Select one answer' });
    expect(within(choices).getAllByRole('radio')).toHaveLength(3);
    // Each option is printed once, as a choice, never run on from the question.
    for (const option of options) expect(screen.getAllByText(option)).toHaveLength(1);
  });

  it('hangs in the gutter only the labels that open a line, never a part named in a sentence', async () => {
    // 2026 Q13 printed "Answer questions (c) and (d) by putting a tick" between (b) and (c): read as labels, the
    // screen showed a part "(c) and". Such an instruction sits in the stem, as Q10's "Answer questions (a) — (e)".
    const flat = (parts: QuestionPart[]): string[] => parts.flatMap(part => [part.label, ...flat(part.children)]);
    for (const card of await loadCards('jc-science', 'common')) {
      const text = (card as { questionText?: string }).questionText ?? '';
      const opening = text.split('\n').flatMap(line => line.match(/^(?:\((?:[ivx]+|[a-h])\) +)+/)?.[0].trim().split(/ +/) ?? []);
      expect(flat(questionParts(text) ?? []), card.id).toEqual(opening);
    }
  });

  it('an answer row that reads only its part has a note, marked as ours, saying the drawing is the answer', async () => {
    const built = await loadCards('jc-science', 'common');
    const bare = /^\((?:[a-z]|[ivx]+)\)$/;
    const drawnCards: string[] = [];
    for (const card of built) {
      if (!('rows' in card)) continue;
      const labels = card.rows.flatMap(row => row.kind === 'anyN' && row.group ? row.group.options : [row.verbatim])
        .filter(text => bare.test(text.trim()));
      const drawn = ((card as { practiceNotes?: string[] }).practiceNotes ?? [])
        .filter(note => note.endsWith(": the scheme's answer is the drawing shown under the question."));
      for (const label of labels) expect(drawn.map(note => note.slice(0, note.indexOf(':'))), card.id).toContain(label.trim());
      // A note that points at the drawing has the scheme's drawing to show.
      if (drawn.length) expect((card as { figure?: { solution?: boolean } }).figure?.solution, card.id).toBe(true);
      if (drawn.length) drawnCards.push(card.id);
    }
    expect(drawnCards.sort()).toEqual(DRAWN_ANSWERS);
    const q10 = built.find(c => c.id === 'jc-science-2026-cl-q10-a-b-c-d-e')!;
    render(<SessionScreen cards={[q10]} subjectLabel="Science" onGrade={vi.fn()} onExit={vi.fn()} onFinish={vi.fn()} />);
    // (c)'s choices are drawings: four parts to tick, not five.
    expect(screen.getAllByRole('group', { name: /^Part \([a-e]\): select one answer$/ })).toHaveLength(4);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const notes = screen.getByRole('region', { name: 'NextStepUni practice notes' });
    expect(notes).toHaveTextContent('Not part of the SEC marking scheme.');
    expect(notes).toHaveTextContent("(c): the scheme's answer is the drawing shown under the question.");
  });
});

it('keeps the two solar chains separate and the single Q7(c) instruction worth two responses', async () => {
  const built = await loadCards('jc-science', 'common');
  const tilt = built.find(c => c.id === 'jc-science-2025-cl-q14-d');
  const life = built.find(c => c.id === 'jc-science-2025-cl-q7-a-b-c');
  if (tilt?.kind !== 'question' || life?.kind !== 'question') throw new Error('Missing 2025 tasks');
  expect(tilt.rows.map(r => [r.route, r.marks])).toEqual([
    ['towards', 2], ['towards', 2], ['towards', 2], ['away', 2], ['away', 2], ['away', 2],
  ]);
  expect(tilt.rows[2].verbatim).toMatch(/^higher/);
  expect(tilt.rows[5].verbatim).toMatch(/^lower/);
  const [row] = life.rows;
  expect(row.verbatim.match(/Two valid ways described/g)).toHaveLength(1);
  expect(row.group).toMatchObject({ claimMax: 5, perOptionSteps: [4, 4, 4, 2, 1], responseSlotsOnly: true });
});
