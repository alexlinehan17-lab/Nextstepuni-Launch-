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
import { expectSavedTopics } from './helpers/authoredTopics';
import { cleanup } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { splitPartChoices } from '../components/MarkBank/partChoices';
import { stemKeepsPrintedBreaks } from '../components/MarkBank/stemText';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Source = { regions?: Region[]; documentKind?: 'paper' | 'scheme' };
type Row = { kind: string; marks: number | null; verbatim?: string; contextNote?: string; parts?: { marks: number; verbatim?: string }[] };
type Authored = {
  id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[];
  stem?: string; questionText: string; sourceMaterial?: Source; additionalSourceMaterials?: Source[];
  figureKey?: string; questionFigureKey?: string; tariffModel: { kind: string }; rows: Row[];
  partChoices?: { part: string; options: string[] }[];
};
/** A built card, as these tests read it: every Business Studies card is a list of rows. */
type Built = Omit<Authored, 'rows'> & { rows: (Row & { verbatim: string })[] };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-business-studies.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-business-studies.json'), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean; rowEnd?: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-business-studies-sittings/edges.json'), 'utf8'));

// The scheme's total for each question, as it prints them.
const SECTIONS = [...Array(15).fill(6), 60, 60, 60];
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2026: { cards: 35, questions: SECTIONS },
  2025: { cards: 40, questions: SECTIONS },
  2024: { cards: 35, questions: SECTIONS },
  2023: { cards: 36, questions: SECTIONS },
  2022: { cards: 39, questions: SECTIONS },
  2019: { cards: 36, questions: SECTIONS },
};
// The papers are not in the repository (.gitignore): the census is read only where they are on disk.
const hasPyMuPDF = (() => { try { execFileSync('python3', ['-c', 'import fitz'], { stdio: 'ignore' }); return true; } catch { return false; } })();
const canReadPapers = hasPyMuPDF && existsSync(resolve(ROOT, 'examiner-reports/jc-business-studies/papers/2024-cl-paper.pdf'));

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

  // Tick tables are buttons (desk, 16 Dec 2026): each printed row is its own words and the table's column heads to
  // tick, rows named 1, 2, 3 because the paper prints no letters; the instruction is the stem, kept as printed.
  it('every tick table gives each row its own buttons, and loses no printed row', () => {
    const tables = authored.filter(card => card.partChoices);
    for (const card of tables) {
      const split = splitPartChoices(card.questionText, card.partChoices!);
      expect(split.flatMap(row => [row.text, ...row.options]).filter(Boolean).join('\n'), card.id).toBe(card.questionText);
      expect(card.partChoices!.map(row => row.part), card.id).toEqual(card.partChoices!.map((_, i) => String(i + 1)));
      // A row the scheme answers by a column names that column among its options.
      for (const row of card.rows) {
        const answer = String(row.verbatim).split(' — ')[1];
        if (answer) expect(card.partChoices!.some(choice => choice.options.includes(answer)), `${card.id} ${answer}`).toBe(true);
      }
    }
    expect(tables.map(card => card.id).filter(id => id.includes('-2026-')).sort()).toEqual(['jc-business-studies-2026-cl-q16-c-i',
      'jc-business-studies-2026-cl-q18-c-ii', 'jc-business-studies-2026-cl-q3', 'jc-business-studies-2026-cl-q7']);
    expect(tables.map(card => card.id).filter(id => id.includes('-2025-')).sort()).toEqual(['jc-business-studies-2025-cl-q1',
      'jc-business-studies-2025-cl-q18-b-i', 'jc-business-studies-2025-cl-q6', 'jc-business-studies-2025-cl-q9']);
    expect(tables.map(card => card.id).filter(id => id.includes('-2024-')).sort()).toEqual(['jc-business-studies-2024-cl-q1',
      'jc-business-studies-2024-cl-q8']);
    expect(tables.map(card => card.id).filter(id => id.includes('-2022-')).sort()).toEqual(['jc-business-studies-2022-cl-q10',
      'jc-business-studies-2022-cl-q14', 'jc-business-studies-2022-cl-q16-a-ii', 'jc-business-studies-2022-cl-q16-c-iii',
      'jc-business-studies-2022-cl-q16-c-iv', 'jc-business-studies-2022-cl-q18-a-i', 'jc-business-studies-2022-cl-q18-b-i']);
    expect(tables.map(card => card.id).filter(id => id.includes('-2019-')).sort()).toEqual(['jc-business-studies-2019-cl-q15',
      'jc-business-studies-2019-cl-q16-a-iv', 'jc-business-studies-2019-cl-q18-a-i', 'jc-business-studies-2019-cl-q18-c-i',
      'jc-business-studies-2019-cl-q2-i-ii-iii', 'jc-business-studies-2019-cl-q7']);
    // A heading printed one word over the other ("Visible" over "Export") is still one of the row's columns.
    const trade = authored.find(c => c.id === 'jc-business-studies-2025-cl-q18-b-i')!;
    expect(trade.rows.map(row => String(row.verbatim).split(' — ')[1])).toEqual(['Visible Export', 'Invisible Import', 'Visible Import']);
  });

  // The 2025 scheme prints its marks bare inside an answer line ("VAT (23%) 5,175 2m O.F.", "Answer: €1m 364 1m
  // O.F."), and its cash book on a page turned sideways: the build reads both, so no 2025 card is lost to them.
  it('keeps the 2025 cards whose scheme lines carry bare marks, and the sideways cash book', async () => {
    const ids = new Set((await loadCards('jc-business-studies', 'common')).map(card => card.id));
    for (const id of ['jc-business-studies-2025-cl-q5', 'jc-business-studies-2025-cl-q13', 'jc-business-studies-2025-cl-q17-a-i']) {
      expect(ids.has(id), id).toBe(true);
    }
    const book = authored.find(c => c.id === 'jc-business-studies-2025-cl-q17-a-i')!;
    // the sideways page is cropped as it is seen: 842 points wide, so the region's right edge is a fraction of that
    expect(book.sourceMaterial?.regions?.[0]).toMatchObject({ p: 13 });
    expect(book.sourceMaterial!.regions![0].r[2]).toBeLessThan(1);
  });

  it('turns the 2024 cash book, printed sideways on an upright page, a quarter clockwise on the card', () => {
    const book = authored.find(c => c.id === 'jc-business-studies-2024-cl-q17-a')!;
    const regions = [book.sourceMaterial, ...(book.additionalSourceMaterials ?? [])].flatMap(source => source?.regions ?? []);
    // the transactions (p16) read upright; the blank cash book (p17) and the scheme's (p18) are turned
    expect(regions.map(region => [region.p, (region as { rotate?: number }).rotate ?? 0])).toEqual([[16, 0], [17, 90], [18, 90]]);
  });

  it('joins 2024 Q18(b)(ii) to the budget it reads its October net cash from, and cites both parts apart', () => {
    const card = authored.find(c => c.id === 'jc-business-studies-2024-cl-q18-a-b-ii')! as Authored & { questionRef: string };
    expect(card.questionRef).toBe('2024 CL Q18(a), (b)(ii)');
    expect(card.questionText).toContain('What effect would the monthly loan repayment have on her net cash figure in October?');
    expect(card.rows.at(-1)?.verbatim).toMatch(/surplus of €15 to a deficit of €141\.45/);
  });

  it.skipIf(!canReadPapers)('the 2024 census reads all three numbered blanks of Question 6, (i) printed after a figure', () => {
    const out = execFileSync('python3', ['-c', `
import json, sys
sys.path.insert(0, 'scripts/markbank/authoring')
from paper_census import census_merged
parts, texts, files = census_merged('jc-business-studies', 2024, 'cl')
print(json.dumps(sorted(k[2] for k in parts if k[0] == 6)))
`], { cwd: ROOT, encoding: 'utf8' });
    expect(JSON.parse(out)).toEqual(['i', 'ii', 'iii']);
  });

  it('keeps the paper\'s line breaks in an introduction, and names the columns of a three-figure balance sheet row', () => {
    expect(stemKeepsPrintedBreaks('jc-business-studies')).toBe(true);
    const accounts = authored.find(c => c.id === 'jc-business-studies-2026-cl-q17-b-i-b-ii')!;
    expect(accounts.stem?.split('\n').slice(-3)).toEqual(['Stock 31/12/2025 € 23,500', 'Depreciation: Buildings € 5,200', 'Motor Vehicles 20%']);
    // A balance sheet's fixed assets print three figures a line: the form's column heads say which is which.
    const fixed = authored.flatMap(card => card.rows.filter(row => /^Fixed Assets/.test(String(row.verbatim))).map(row => [card.id, row] as const));
    expect(fixed.length).toBeGreaterThan(0);
    for (const [id, row] of fixed) expect(row.contextNote, id).toBe('Cost Depr. N.B.V.');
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
    const cut = Object.entries(edges).filter(([, v]) => Object.keys(v.edges).length && !v.fills && !v.rowEnd).map(([k]) => k);
    expect(cut).toEqual([]);
  });

  it('every built card is the authored card, filed under Business Studies topics in the Topic Atlas', async () => {
    const built = (await loadCards('jc-business-studies', 'common')) as unknown as Built[];
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-business-studies-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });

  it('a heading the scheme answers under reads as one row with its answer, heading first (the desk, 16 Dec)', async () => {
    // A note is for remarks to the examiner only: no row is a bare heading ("Third Party:") with its answer as a note.
    // The one heading that keeps a note is a form's, whose note names the columns its figures go in, not an answer.
    const columnHeads = (row: { verbatim?: unknown; contextNote?: string }) =>
      String(row.verbatim) === 'Fixed Assets:' && row.contextNote === 'Cost Depr. N.B.V.';
    for (const card of authored) {
      for (const row of card.rows as (Row & { contextNote?: string })[]) {
        const bareHeading = Boolean(row.contextNote && /:$/.test(String(row.verbatim).trim())) && !columnHeads(row);
        expect(bareHeading, `${card.id}: ${row.verbatim}`).toBe(false);
      }
    }
    const rows = (id: string) => authored.find(card => card.id === id)!.rows.map(row => String(row.verbatim));
    expect(rows('jc-business-studies-2026-cl-q4')[0].split('\n').slice(0, 2))
      .toEqual(['Third Party:', 'Covers injury and damage to the other motor vehicle and passengers in the other car and insured car involved in an accident.']);
    expect(rows('jc-business-studies-2025-cl-q7').map(v => v.split('\n')[0])).toEqual(['Right:', 'Responsibility:']);
    // The scheme wraps this answer around its heading; the build still traces it, so the card is not dropped.
    const built = (await loadCards('jc-business-studies', 'common')) as unknown as Built[];
    expect(built.find(card => card.id === 'jc-business-studies-2025-cl-q16-a-ii')?.rows.map(row => row.verbatim)).toEqual([
      'A want for a dependent/reliant person: Sweets, toys, holidays',
      'Source of income for a retired person: Pension, interest on saving, rental income',
    ]);
    // An answer is the row's own, under its working, as printed, though the scheme prints the question's
    // "State whether..." between them (the desk, 16 Dec): the build traces it line by line, so the card is kept.
    const budget = built.find(card => card.id === 'jc-business-studies-2026-cl-q16-c-ii-c-iii')?.rows[0];
    expect(budget?.verbatim).toBe('6,500 – 7,750 = -1,250\nAnswer: - €1,250 million\nDeficit');
    expect(budget?.contextNote).toBeUndefined();
  });

  // 2023 (batch 4): three ways the scheme prints an answer that jc_business_cards.py now reads, each Business-only.
  it('2023: a credit note\'s figures beside their labels, a two-line tick column head, form labels the scheme wraps', async () => {
    const built = (await loadCards('jc-business-studies', 'common')) as unknown as Built[];
    const card = (id: string) => built.find(c => c.id === id)!;
    // Q3: the scheme drops the label "Total (including VAT)" and slips "23%" down a line; each figure is read
    // beside the paper's own label at the same height (beside_answer), so the card keeps the paper's labels.
    expect(card('jc-business-studies-2023-cl-q3').rows.map(row => [row.verbatim, row.marks])).toEqual([
      ['Trade discount @ 10% — 200', 2], ['Subtotal — 1,800 O.F', 1], ['VAT @ 23% — 414 O.F', 2], ['Total (including VAT) — 2,214 O.F', 1]]);
    // Q18(b)(iv): each column head is printed on two lines ("Increased supply of" / "Apple iPhone 14").
    expect(card('jc-business-studies-2023-cl-q18-b-iv').rows.map(row => String(row.verbatim).split(' — ')[1])).toEqual([
      'Increased supply of Apple iPhone 14', 'Decreased supply of Apple iPhone 14', 'Decreased supply of Apple iPhone 14']);
    // Q17(a)-(b): a label wrapped over two lines with its figures beside the first (found_wrapped); 18 + 24 marks.
    const accounts = card('jc-business-studies-2023-cl-q17-a-b');
    const parts = accounts.rows.flatMap(row => row.parts ?? []);
    expect(parts.map(part => part.marks).reduce((a, b) => a + b, 0)).toBe(42);
    expect(parts.map(part => part.verbatim)).toContain('P&L balance 31/12/22 / Closing reserves/retained profit/earnings 48,360 OF');
    expect(parts.map(part => part.verbatim)).toContain('Share Capital €1 Ordinary Shares 600,000 340,000');
  });

  // 2022 (batch 5): two ways the scheme prints an answer that jc_business_cards.py now reads, each Business-only.
  it('2022: a letter written under its heading, and column heads printed side by side on one line', async () => {
    const built = (await loadCards('jc-business-studies', 'common')) as unknown as Built[];
    const answers = (id: string) => built.find(c => c.id === id)!.rows.map(row => String(row.verbatim).split(' — ')[1]);
    // Q10 and Q18(a)(i): the scheme writes each letter in the box under a heading, so its text runs the headings and
    // then the letters; under_answer pairs them by where they sit on the page.
    expect(answers('jc-business-studies-2022-cl-q10')).toEqual(['A', 'C', 'B']);
    expect(answers('jc-business-studies-2022-cl-q18-a-i')).toEqual(['C', 'A', 'B']);
    // Q16(a)(ii): "Shop Steward Labour Court Trade Union" is one printed line; each head is found as a run of its words.
    expect(answers('jc-business-studies-2022-cl-q16-a-ii')).toEqual(['Trade Union', 'Shop Steward', 'Labour Court']);
    // Q17(a)-(b): every line of both completed forms claimed by itself, 17 + 24 marks.
    const accounts = authored.find(c => c.id === 'jc-business-studies-2022-cl-q17-a-b')!;
    expect(accounts.rows.flatMap(row => row.parts ?? []).reduce((sum, part) => sum + part.marks, 0)).toBe(41);
  });

  // 2019 (batch 6): two more ways the scheme prints an answer that jc_business_cards.py now reads, each Business-only.
  it('2019: answers printed as a bare numbered list, and two-line column heads printed as two blocks', async () => {
    const built = (await loadCards('jc-business-studies', 'common')) as unknown as Built[];
    const answers = (id: string) => built.find(c => c.id === id)!.rows.map(row => String(row.verbatim).split(' — ')[1]);
    // Q15: the scheme prints only "(i) Need (ii) Want (iii) Need"; numbered_answers pairs them with the paper's rows
    // in printed order, and paper_order checks the card keeps that order.
    expect(answers('jc-business-studies-2019-cl-q15')).toEqual(['Need', 'Want', 'Need']);
    // Q16(a)(iv): "Decreased demand for" over "books in New Chapter" is printed as two blocks; read as one head.
    expect(answers('jc-business-studies-2019-cl-q16-a-iv')).toEqual(['Increased demand for books in New Chapter',
      'Decreased demand for books in New Chapter', 'Decreased demand for books in New Chapter',
      'Decreased demand for books in New Chapter']);
    // Q17(a)(i)-(iii): one card, since (ii) reads the balance (i) works out and (iii) posts (i)'s totals; the cash
    // book's 16 figures and the ledgers' names and figures each claimed by itself, 34 marks of the card's 40.
    const accounts = authored.find(c => c.id === 'jc-business-studies-2019-cl-q17-a-i-a-ii-a-iii')!;
    expect(accounts.rows.flatMap(row => row.parts ?? []).reduce((sum, part) => sum + part.marks, 0)).toBe(34);
    expect(accounts.totalMarks).toBe(40);
  });

  it('a card whose answer is the scheme\'s own print carries it, with a note marked as ours', async () => {
    const built = (await loadCards('jc-business-studies', 'common')) as unknown as Built[];
    for (const id of ['jc-business-studies-2026-cl-q7', 'jc-business-studies-2026-cl-q16-b-iii-b-iv']) {
      const card = built.find(c => c.id === id)!;
      expect((card as { figure?: { solution?: boolean } }).figure?.solution, id).toBe(true);
    }
    // The built deck carries the notes (Science's build-deck change, taken 16 Dec), as authored.
    const notes = (id: string) => (built.find(c => c.id === id) as { practiceNotes?: string[] } | undefined)?.practiceNotes;
    for (const card of authored) expect(notes(card.id), card.id).toEqual((card as { practiceNotes?: string[] }).practiceNotes);
    expect(notes('jc-business-studies-2026-cl-q7')).toEqual(["The scheme's answer is the ticked table shown under the question."]);
    expect(notes('jc-business-studies-2026-cl-q16-b-iii-b-iv')?.[0]).toBe("(b)(iii): the scheme's answer is the graph shown under the question.");
  });
});
