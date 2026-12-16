/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Business Studies in Mark Bank (jc/terminals/business.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 270 marks in eighteen questions: Section A is
 * Q1-Q15 at 6 marks each ("All questions carry equal marks"), Section B Q16-Q18
 * at 60. The cards are written by scripts/markbank/authoring/jc_business_cards.py,
 * which refuses any card whose words are not the paper's or whose rows are not the
 * scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { cleanup } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Source = { regions?: Region[]; documentKind?: 'paper' | 'scheme' };
type Row = { kind: string; marks: number | null; verbatim?: string; parts?: { marks: number }[] };
type Authored = {
  id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[];
  stem?: string; questionText: string; sourceMaterial?: Source; additionalSourceMaterials?: Source[];
  figureKey?: string; questionFigureKey?: string; tariffModel: { kind: string }; rows: Row[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-business-studies.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-business-studies.json'), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-business-studies-sittings/edges.json'), 'utf8'));

// The scheme's total for each question, as it prints them.
const SECTIONS = [...Array(15).fill(6), 60, 60, 60];
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2026: { cards: 35, questions: SECTIONS },
};

describe('Junior Cycle Business Studies deck', () => {
  it('is a Junior Cycle subject with one Common Level deck, read whole by the paper census', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-business-studies')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-business-studies'] ?? {})).toEqual(['common']);
    expect(readFileSync(resolve(ROOT, 'scripts/markbank/authoring/paper_census.py'), 'utf8'))
      .toContain("'jc-business-studies': {'mode': 'merged'},");
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 270 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(270);
    });
  }

  // Where the scheme prints only a total, the card keeps the total and never divides it among its rows.
  it('a card the scheme gives only a total has unpriced rows; every other card adds up to its marks', () => {
    for (const card of authored) {
      if (card.tariffModel.kind === 'questionTotal') {
        expect(card.rows.every(row => row.marks === null), card.id).toBe(true);
      } else {
        expect(card.rows.reduce((sum, row) => sum + (row.marks ?? 0), 0), card.id).toBe(card.totalMarks);
      }
    }
  });

  // A form's lines are claimed one by one, in the form's order, at the scheme's marks for each.
  it('the final accounts card claims each line of the scheme\'s completed forms, 42 marks in all', () => {
    const card = authored.find(c => c.id === 'jc-business-studies-2026-cl-q17-b-i-b-ii')!;
    const parts = card.rows.flatMap(row => row.parts ?? []);
    expect(parts).toHaveLength(32);
    expect(parts.reduce((sum, part) => sum + part.marks, 0)).toBe(42);
    expect(card.rows.map(row => row.verbatim)).toEqual(['Income Statement of Donnelly Ltd for the year ended 31/12/2025',
      'Less Appropriations:', 'Fixed Assets:', 'Current Assets:',
      'Current Liabilities/ Creditors amounts falling due within 1 year:', 'Financed by:']);
  });

  // A card's introduction never sends the student to a picture the card does not show (desk, 15 Dec 2026).
  const POINTS_AT = /\b(?:the )?(?:diagrams?|graphs?|tables?|charts?|pictures?|photographs?|images?|drawings?|infographic)\b(?: below| above| shows?\b)/i;
  it('a card with no picture has no sentence in its introduction that points at one', () => {
    const pointing = authored
      .filter(card => !card.sourceMaterial && !card.questionFigureKey)
      .filter(card => `${card.stem ?? ''}\n${card.questionText}`.split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(card => card.id);
    expect(pointing).toEqual([]);
  });

  // No picture may be cut through its own print (desk, 15 Dec 2026): jc_business_edges.py measures every region and
  // figure the deck draws and writes the receipt this reads.
  it('every picture the deck draws was measured, and none has print on its edge', () => {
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

  it('every built card is the authored card, filed under Business Studies topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-business-studies', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-business-studies-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expect(filings.asks[card.id]?.[0], card.id).toEqual(topics);
    }
  });

  it('a card whose answer is the scheme\'s own print carries it, with a note marked as ours', async () => {
    const built = await loadCards('jc-business-studies', 'common');
    for (const id of ['jc-business-studies-2026-cl-q7', 'jc-business-studies-2026-cl-q16-b-iii-b-iv']) {
      const card = built.find(c => c.id === id)!;
      expect((card as { figure?: { solution?: boolean } }).figure?.solution, id).toBe(true);
    }
    // The notes are authored; the deck shows them once build-deck carries a question card's practice notes (asked
    // of the desk 16 Dec: the change is Science's, not yet on this branch).
    const notes = (id: string) => (authored.find(c => c.id === id) as { practiceNotes?: string[] } | undefined)?.practiceNotes;
    expect(notes('jc-business-studies-2026-cl-q7')).toEqual(["The scheme's answer is the ticked table shown under the question."]);
    expect(notes('jc-business-studies-2026-cl-q16-b-iii-b-iv')?.[0]).toBe("(b)(iii): the scheme's answer is the graph shown under the question.");
  });
});
