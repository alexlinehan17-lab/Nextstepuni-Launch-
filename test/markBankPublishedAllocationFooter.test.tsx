/**
 * The "Not claimed yet" footer names what a student has not ticked. A row with
 * published allocations is one whole response marked as two to four printed
 * totals; the examples in its guidance carry no marks of their own, so the
 * footer must never name one as a missing item.
 *
 * Found by the Classical Studies lane on 3 Dec 2026 (clas-2011-hl-t2i): the
 * untouched and explicit-zero footer read "Not claimed yet · 50 marks · mother
 * of his child. His encounter with the Py…", because unclaimedName read the
 * guidance's one spaced hyphen ("Roxane - mother of his child") as a label.
 * A published-allocation row is now left out of the names, as an anyN row
 * already was; the numeric remainder and the complete guidance are unchanged.
 */
import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { showsRowMarks } from '../components/MarkBank/SessionScreen';
import { unclaimedName } from '../components/MarkBank/sessionText';
import { isNoticeRow, isPointCard, tariffReconciles, type MarkRow, type SecCard, type SecPointCard, type SecQuestionCard } from '../types/markBank';
import { isPublishedAllocationRow, publishedAllocationLabel } from '../utils/markBankPublishedAllocations.mjs';
import sourceFixtures2011 from './fixtures/classicalPublishedAllocations2011.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const decks = import.meta.glob('/components/MarkBank/cards/*/*.ts', { eager: true }) as Record<string, { CARDS?: readonly SecCard[] }>;
const corpus = Object.entries(decks).flatMap(([path, deck]) => (deck.CARDS ?? []).map(card => ({ path, card })));
const range = (max: number) => Array.from({ length: max + 1 }, (_, index) => index);
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
const footer = () => norm(screen.getByTestId('mark-bank-unclaimed-summary').textContent ?? '');
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));

// The reviewed 2011 Higher Topic 2(i) response, lifted from the SEC scheme by
// the Classical lane's source fixture (REVIEW/classical-2011-higher-next28-20261203).
const t2iGuidance = '50 marks 13, 13, 12, 12.\n\nThe answer should include Olympias as the main woman in his life: his relationship with her when young and how he sided with her in the row with Philip; his comment to Antipater that 10,000 of his letters would not be worth one of her tears; his complaint to her later in a letter about how she was charging too much for the nine months in her womb. Other possible inclusions Two or three of the following, would be Ada of Caria (his “adoptive” mother); the women of Darius’ family whom he treated with great courtesy and respect; Barsine, his mistress; Thais (Plutarch’s story of the burning of Persepolis); Darius’ daughter; Roxane - mother of his child. His encounter with the Pythia could be included also. Timocleia at Thebes; Alexander’s treatment of her and her children. For high marks, examiners will expect candidates to highlight the aspects of Alexander shown, and not just give a narrative of his dealings with the women.';
const t2iRow: MarkRow = { id: 'response', kind: 'criterion', marks: 50, verbatim: t2iGuidance,
  permittedMarks: range(50), publishedAllocations: true,
  contextNote: 'N.B Candidates may make valid points other than those listed in these notes',
  parts: [13, 13, 12, 12].map((marks, index) => ({ id: `allocation-${index + 1}`, verbatim: String(marks), marks, permittedMarks: range(marks) })) };
const t2i: SecQuestionCard = { id: 'clas-2011-hl-t2i', source: 'sec', kind: 'question',
  subjectId: 'classical-studies', year: 2011, level: 'higher', section: 'Topic 2(i)', paperFileid: 'LC008ALP000EV',
  topicId: 'fixture', conceptId: 'fixture', specVersion: 'reviewed-source-fixture', questionRef: '2011 HL Topic 2(i)',
  questionText: 'What do we learn about Alexander through his dealings with the women in his life? Refer to the prescribed texts in your answer.',
  schemeCitation: 'SEC 2011 Higher Classical Studies, Topic 2(i)', totalMarks: 50, tariffModel: { kind: 'fixed' }, rows: [t2iRow],
  qa: { gates: [], humanReviewedBy: 'source contract fixture', humanReviewedAt: '2026-12-03' } };

const fixtures2011 = sourceFixtures2011.map(source => ({ ...source, source: 'sec', kind: 'question',
  paperFileid: source.sourceMaterial.sourceFileid, specVersion: 'reviewed-source-fixture',
  schemeCitation: 'SEC 2011 Higher Classical Studies, Topic 1',
  qa: { gates: [], humanReviewedBy: 'source contract fixture', humanReviewedAt: '2026-12-03' },
})) as unknown as SecQuestionCard[];
const allocationRow = (card: SecCard) => isPointCard(card) ? card.rows.find(isPublishedAllocationRow) : undefined;
const liveAllocationCards = corpus.map(({ card }) => card).filter(card => allocationRow(card)) as SecPointCard[];
// Live cards first, so a card that is live is tested as it ships; a fixture
// only stands in for an id no deck publishes yet (t2i, until #521 lands).
const allocationCards = [...liveAllocationCards, t2i, ...fixtures2011]
  .filter((card, index, all) => all.findIndex(other => other.id === card.id) === index);

describe('a published allocation is never named as a missing item', () => {
  it('reproduces the finding: the t2i guidance would otherwise yield a source fragment', () => {
    expect(isPublishedAllocationRow(t2iRow)).toBe(true);
    expect(tariffReconciles(t2i)).toBe(true);
    expect(unclaimedName(t2iGuidance)).toMatch(/^mother of his child\. His encounter with the Py/);
  });

  // Every live card and every reviewed fixture id is covered once, whether or
  // not the fixture's card is live yet (Codex Classical finding 3b25d48a).
  it('covers every live published-allocation card and every reviewed fixture', () => {
    expect(liveAllocationCards.length).toBeGreaterThanOrEqual(5);
    const ids = allocationCards.map(card => card.id);
    expect(ids).toEqual(expect.arrayContaining(liveAllocationCards.map(card => card.id)));
    expect(ids).toEqual(expect.arrayContaining([t2i.id, ...fixtures2011.map(card => card.id)]));
    expect(new Set(ids).size).toBe(ids.length);
    for (const live of liveAllocationCards) expect(allocationCards.find(card => card.id === live.id)).toBe(live);
  });

  describe.each(allocationCards.map(card => ({ id: card.id, card })))('$id', ({ card }) => {
    const row = allocationRow(card)!, maxima = row.parts!.map(part => part.marks);
    const choose = (index: number, marks: number) => fireEvent.click(within(screen.getByRole('group', {
      name: new RegExp(`^Marks for ${publishedAllocationLabel(index)} ·`),
    })).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));
    const states: [string, number[]][] = [
      ['untouched', []],
      ['first allocation only', [maxima[0]]],
      ['explicit zero', maxima.map(() => 0)],
      ['partial', maxima.map(mark => Math.floor(mark / 2))],
      ['full', maxima],
    ];
    it.each(states)('%s: the footer is the numeric remainder alone, after the complete guidance', async (_state, values) => {
      const onGrade = vi.fn(), onFinish = vi.fn();
      render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()} />);
      reveal();
      const guidance = screen.getByText(row.verbatim, { exact: true, normalizer: value => value });
      const firstAllocation = screen.getByRole('group', { name: new RegExp(`^Marks for ${publishedAllocationLabel(0)} ·`) });
      expect(guidance.compareDocumentPosition(firstAllocation) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      values.forEach((value, index) => choose(index, value));
      const placed = values.reduce((sum, value) => sum + value, 0), left = card.totalMarks - placed;
      // The remainder counts down through the Tally animation.
      await waitFor(() => expect(footer()).toBe(left === 0 ? `All ${card.totalMarks} marks. Nothing left behind.` : `Not claimed yet · ${left} marks`));
      expect(footer()).not.toContain(unclaimedName(row.verbatim));
      fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
      const complete = values.length === maxima.length;
      const result = { cardId: card.id, grade: 'got', marksClaimed: complete ? placed : 0, marksAvailable: complete ? card.totalMarks : 0 };
      expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
    });
  });
});

/* Ordinary rows keep their names. The new exclusion is isPublishedAllocationRow,
   which only a 'criterion' row can satisfy, so no point or anyN row anywhere
   can lose its name; one rendered card per deck confirms the footer still
   names a point row and still leaves an anyN group out. */
describe('ordinary point rows and anyN groups are named as before, in every deck', () => {
  it('every published-allocation row in the bank is a whole-response criterion', () => {
    const rows = corpus.flatMap(({ card }) => isPointCard(card) ? card.rows.filter(isPublishedAllocationRow) : []);
    expect(rows.length).toBeGreaterThanOrEqual(5);
    expect(rows.every(row => row.kind === 'criterion' && row.publishedAllocations === true)).toBe(true);
    for (const { card } of corpus) {
      if (!isPointCard(card)) continue;
      for (const row of card.rows) if (row.kind === 'point' || row.kind === 'anyN') expect(isPublishedAllocationRow(row)).toBe(false);
    }
  });

  const renderable = (card: SecCard): card is SecPointCard => isPointCard(card) && showsRowMarks(card)
    && !card.audioMaterial && !card.videoMaterial && !card.answerVariants?.length
    && card.answerPresentation !== 'reference' && !card.rows.some(isPublishedAllocationRow)
    && !card.sourceMaterial?.recordingUnpublished && !card.additionalSourceMaterials?.some(source => source.recordingUnpublished);
  const plainPoint = (row: MarkRow, rows: readonly MarkRow[]) => row.kind === 'point' && !row.route && !row.parts
    && typeof row.marks === 'number' && row.marks > 0 && !isNoticeRow(row, rows);
  const byDeck = <T,>(pick: (card: SecCard) => T | undefined) => Object.keys(decks).flatMap(path => {
    for (const { path: own, card } of corpus) {
      if (own !== path) continue;
      const found = pick(card);
      if (found) return [{ deck: path.replace('/components/MarkBank/cards/', ''), ...found }];
    }
    return [];
  });
  const pointSamples = byDeck(card => renderable(card) && plainPoint(card.rows[0], card.rows) ? { card } : undefined);
  const anyNSamples = byDeck(card => {
    if (!renderable(card)) return undefined;
    const group = card.rows.find(row => row.kind === 'anyN');
    if (!group || !plainPoint(card.rows[0], card.rows)) return undefined;
    const groupName = unclaimedName(group.verbatim);
    // A group whose summary also reads as another row's name proves nothing.
    if (card.rows.some(row => row !== group && unclaimedName(row.verbatim) === groupName)) return undefined;
    return { card, groupName };
  });

  it('samples many decks, not only Classical Studies', () => {
    expect(pointSamples.length).toBeGreaterThanOrEqual(40);
    expect(anyNSamples.length).toBeGreaterThanOrEqual(5);
    expect(new Set(pointSamples.map(({ card }) => card.subjectId)).size).toBeGreaterThanOrEqual(20);
  });

  // "Not claimed yet · 6 marks · name · name": the names follow the first "mark(s) · ".
  const names = () => footer().replace(/^Not claimed yet · \d+ marks? · /, '');
  it.each(pointSamples)('$deck $card.id names its first point row', ({ card }) => {
    render(<SessionScreen cards={[card]} subjectLabel="Subject" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    expect(footer()).toMatch(/^Not claimed yet · \d+ marks? · /);
    expect(names().startsWith(unclaimedName(card.rows[0].verbatim))).toBe(true);
  });

  it.each(anyNSamples)('$deck $card.id names its point row and leaves its anyN group out', ({ card, groupName }) => {
    render(<SessionScreen cards={[card]} subjectLabel="Subject" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    expect(footer()).toMatch(/^Not claimed yet · \d+ marks? · /);
    expect(names().startsWith(unclaimedName(card.rows[0].verbatim))).toBe(true);
    expect(names().split(' · ')).not.toContain(groupName);
  });
});
