import React from 'react';
import { beforeEach, expect, test, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import type { SecCard, SecQuestionCard } from '@/types/markBank';
import type * as Deck from '@/components/MarkBank/deck';

const mocks = vi.hoisted(() => ({ loadCards: vi.fn(async (): Promise<SecCard[]> => []), commitReview: vi.fn(), track: vi.fn(), journey: vi.fn() }));
vi.mock('@/contexts/ProgressContext', () => ({ useOptionalProgress: () => ({ sendJourneyEvent: mocks.journey }) }));
vi.mock('@/components/MarkBank/deck', async importOriginal => ({ ...(await importOriginal<typeof Deck>()), loadCards: mocks.loadCards }));
vi.mock('@/components/MarkBank/store', () => {
  const empty = () => ({ v: 1, cards: {}, updatedAt: 0 });
  return { readChoice: vi.fn(() => null), writeChoice: vi.fn(), readLocal: empty, writeLocal: vi.fn(),
    ensureDeck: empty, fetchDeck: vi.fn(async () => empty()), mergeDecks: empty, commitReview: mocks.commitReview.mockImplementation(empty) };
});
vi.mock('@/components/MarkBank/MarkBankLibrary', () => ({ default: ({ ready, onStart }: { ready: boolean; onStart: () => void }) =>
  <button disabled={!ready} onClick={() => onStart()}>Start test review</button> }));
vi.mock('@/utils/programmeAnalytics', () => ({ trackProgrammeEvent: mocks.track }));
vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
import MarkBank from '@/components/MarkBank/MarkBank';
import SessionScreen from '@/components/MarkBank/SessionScreen';
import { CARDS as LCVP_CARDS } from '@/components/MarkBank/cards/lcvp/common';
import { CARDS as HE_CARDS } from '@/components/MarkBank/cards/home-economics/higher';
import { REVIEWED_CARDS } from '@/components/MarkBank/cards/russian/reviewed';
import { CARDS as MGR_CARDS } from '@/components/MarkBank/cards/modern-greek/higher';
import noAwardFixture from './fixtures/markBankNoAward.json';

// Russian 2012 Higher C1 Q2(ii): one of Codex's confidence holds still to be converted (R3/R4).
// Home Economics and Japanese holds were converted on 19 Nov 2026 and score as question totals.
const original = REVIEWED_CARDS.find(card => card.id === 'ru-2012-hl-c1-2-ii')! as SecQuestionCard;
const bacteria = HE_CARDS.find(card => card.id === 'he-2019-hl-sb-q3b')! as SecQuestionCard;
beforeEach(() => { vi.clearAllMocks(); localStorage.clear(); mocks.loadCards.mockResolvedValue([original]); });
const start = async (subjectName = 'Russian', level = 'higher', answerVariant?: string) => {
  render(<MarkBank uid="student-a" studentSubjects={[{ subjectName, level }]} now={() => 1_700_000_000_000} />);
  const button = await screen.findByRole('button', { name: 'Start test review' });
  // The real shell waits for both the deck and local review state.
  await waitFor(() => expect(button).toBeEnabled());
  fireEvent.click(button);
  if (answerVariant) fireEvent.click(await screen.findByRole('button', { name: answerVariant }));
  fireEvent.click(await screen.findByRole('button', { name: 'Reveal the marking scheme' }));
};

test.each([false, true])('all eight HE bacteria routes are assessed against the printed 20-mark total in paper layout=%s', paperLayout => {
  const onGrade = vi.fn();
  render(<SessionScreen paperLayout={paperLayout} cards={[bacteria]} subjectLabel="Home Economics"
    onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  expect(bacteria.answerVariants).toHaveLength(8);
  expect(screen.getByRole('button', { name: 'Choose your answer route first' })).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: 'Salmonella' }));
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  for (const variant of bacteria.answerVariants!) {
    fireEvent.click(screen.getByRole('button', { name: variant.label }));
    expect(screen.getByRole('button', { name: variant.label })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText(/page 12 prints 2:1:0/)).toHaveTextContent('page 13 table headers print 2:0');
    expect(screen.getByText(/Give THREE conditions/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Award \d/ })).not.toBeInTheDocument();
    // The practice card cites the total beside the question ("20 marks"); the plain session keeps its chip.
    expect(screen.getByText(paperLayout ? '20 marks' : '20m')).toBeInTheDocument();
    expect(screen.queryByText('Confidence review')).not.toBeInTheDocument();
    expect(screen.getByText(/Assess your complete answer against the 20-mark total/)).toBeInTheDocument();
  }
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ cardId: bacteria.id, marksClaimed: 0, marksAvailable: 0 }));
});

test('the converted HE source-conflict task closes like every other question-total card', async () => {
  // No longer a confidence hold: the close screen counts it as main counts a question total.
  mocks.loadCards.mockResolvedValue([bacteria]);
  await start('Home Economics', 'higher', 'Another valid food-poisoning bacterium');
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(await screen.findByText(/questions? reviewed/)).toBeInTheDocument();
  expect(screen.queryByText('Your review is complete.')).not.toBeInTheDocument();
  expect(screen.queryByText(/no calculated marks/)).not.toBeInTheDocument();
  expect(mocks.commitReview).toHaveBeenCalledTimes(1);
});

test('an unpriced source review is retained without zero-score analytics or a perfect-score summary', async () => {
  await start();
  expect(screen.getByText(/Marks are not calculated for this task/)).toBeInTheDocument();
  expect(screen.getByText('Confidence review')).toBeInTheDocument();
  expect(screen.queryByText(`${original.totalMarks}m`)).not.toBeInTheDocument();
  expect(screen.queryByText(/mark-based suggestion/)).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(await screen.findByText('Your review is complete.')).toBeInTheDocument();
  expect(screen.getByText('1 answer review had no calculated marks.')).toBeInTheDocument();
  expect(screen.queryByText('Every mark banked.')).not.toBeInTheDocument();
  expect(screen.queryByText('Marks banked')).not.toBeInTheDocument();
  expect(mocks.commitReview).toHaveBeenCalledTimes(1);
  expect(mocks.track).not.toHaveBeenCalled();
});

// Modern Greek 2014 Higher Section 1 Q3: the paper gives 30 marks for ΟΜΑΔΑ 1η as a whole (CARD-STANDARD 10i).
const sectionTotal = MGR_CARDS.find(card => card.id === 'mgr-2014-hl-1-3')!;

test('a section-total card closes as a review, never as 0 marks available', async () => {
  expect(sectionTotal.totalMarks).toBe(0);
  mocks.loadCards.mockResolvedValue([sectionTotal]);
  await start('Modern Greek');
  expect(screen.getByText('ΟΜΑΔΑ 1η: 30m in all')).toBeInTheDocument();
  expect(screen.queryByText(/^0 ?m(arks)?\b/)).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(await screen.findByText('Your review is complete.')).toBeInTheDocument();
  expect(screen.getByText('1 answer review had no calculated marks.')).toBeInTheDocument();
  expect(screen.queryByText('Every mark banked.')).not.toBeInTheDocument();
  expect(screen.queryByText('Available')).not.toBeInTheDocument();
  expect(mocks.commitReview).toHaveBeenCalledTimes(1);
  expect(mocks.track).not.toHaveBeenCalled();
});

test.each(['Got it', 'Shaky', 'Missed it'])('an explicit no-award remains practisable without accuracy or Journey marks: %s', async grade => {
  mocks.loadCards.mockResolvedValue([noAwardFixture.card as SecQuestionCard]);
  await start('Arabic');
  expect(screen.getByText('No marks awarded')).toBeInTheDocument();
  expect(screen.getByText(noAwardFixture.card.rows[0].verbatim)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: grade }));
  if (grade === 'Missed it') {
    // The existing retry remains available even though this task is unscored.
    expect(mocks.commitReview).toHaveBeenCalledTimes(1);
    expect(mocks.track).not.toHaveBeenCalled();
    expect(mocks.journey).not.toHaveBeenCalled();
    fireEvent.click(await screen.findByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  }
  expect(await screen.findByText('Your review is complete.')).toBeInTheDocument();
  expect(screen.getByText(grade === 'Missed it'
    ? '2 answer reviews had no calculated marks.' : '1 answer review had no calculated marks.')).toBeInTheDocument();
  expect(screen.queryByText('Every mark banked.')).not.toBeInTheDocument();
  expect(screen.queryByText('Marks banked')).not.toBeInTheDocument();
  expect(mocks.commitReview).toHaveBeenCalledTimes(grade === 'Missed it' ? 2 : 1);
  expect(mocks.track).not.toHaveBeenCalled();
  expect(mocks.journey).not.toHaveBeenCalled();
});

test('a reference-only answer with printed marks also records a review, not zero accuracy or Journey marks', async () => {
  const { noAward: _rule, ...source } = noAwardFixture.card;
  const reference = { ...source, id: 'synthetic-reference-only', totalMarks: 20 } as SecQuestionCard;
  mocks.loadCards.mockResolvedValue([reference]);
  await start('Arabic');
  expect(screen.getByText('20 marks')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(await screen.findByText('Your review is complete.')).toBeInTheDocument();
  expect(screen.getByText('1 answer review had no calculated marks.')).toBeInTheDocument();
  expect(mocks.commitReview).toHaveBeenCalledTimes(1);
  expect(mocks.track).not.toHaveBeenCalled();
  expect(mocks.journey).not.toHaveBeenCalled();
});

test.each([false, true])('a priced answer still reports its assessed accuracy when claimed=%s', async claimed => {
  const priced: SecQuestionCard = { ...original, id: 'synthetic-priced-card', questionText: 'Synthetic priced response',
    audioMaterial: undefined, questionFigure: undefined, tariffModel: { kind: 'fixed' }, totalMarks: 4,
    rows: [{ id: 'answer', kind: 'point', verbatim: 'Synthetic complete answer', marks: 4 }] };
  mocks.loadCards.mockResolvedValue([priced]);
  await start();
  expect(screen.getAllByText('4 marks')[0]).toBeInTheDocument();
  expect(screen.queryByText('Confidence review')).not.toBeInTheDocument();
  if (claimed) fireEvent.click(screen.getByRole('button', { name: /Synthetic complete answer/ }));
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(await screen.findByText(claimed ? 'Every mark banked.' : 'Good work. Keep building.')).toBeInTheDocument();
  expect(screen.getByText('Marks banked')).toBeInTheDocument();
  expect(mocks.track).toHaveBeenCalledWith('practice_attempt_completed', expect.objectContaining({ accuracyBand: claimed ? 'full' : 'none' }));
});

test('mixed sessions retain both reviews while reporting only the priced answer in numeric totals', async () => {
  const priced: SecQuestionCard = { ...original, id: 'synthetic-priced-card', questionText: 'Synthetic priced response',
    audioMaterial: undefined, questionFigure: undefined, tariffModel: { kind: 'fixed' }, totalMarks: 4,
    rows: [{ id: 'answer', kind: 'point', verbatim: 'Synthetic complete answer', marks: 4 }] };
  mocks.loadCards.mockResolvedValue([original, priced]);
  await start();
  for (let index = 0; index < 2; index++) {
    const answer = screen.queryByRole('button', { name: /Synthetic complete answer/ });
    if (answer) fireEvent.click(answer);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    if (index === 0) fireEvent.click(await screen.findByRole('button', { name: 'Reveal the marking scheme' }));
  }
  expect(await screen.findByText('Every mark banked.')).toBeInTheDocument();
  expect(screen.getByText('1 answer review had no calculated marks and is excluded from these totals.')).toBeInTheDocument();
  expect(screen.getByText(/2 questions reviewed/)).toBeInTheDocument();
  expect(mocks.commitReview).toHaveBeenCalledTimes(2);
  expect(mocks.track).toHaveBeenCalledTimes(1);
  expect(mocks.track).toHaveBeenCalledWith('practice_attempt_completed', expect.objectContaining({ accuracyBand: 'full' }));
});

test.each([false, true])('conflicting source totals remain visible without an assessed maximum in paper layout=%s', paperLayout => {
  const card = LCVP_CARDS.find(candidate => candidate.id === 'lcvp-2026-cl-c5d')!;
  const onGrade = vi.fn();
  render(<SessionScreen paperLayout={paperLayout} cards={[card]} subjectLabel="LCVP"
    onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  // Said once beside the question, in both layouts (the practice card has no second heading line).
  expect(screen.getAllByText(/Confidence review/)).toHaveLength(1);
  expect(screen.queryByText('8m')).not.toBeInTheDocument();
  expect(screen.queryByText(/^8 marks · Question/)).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  expect(screen.getByText(/Type of Training 2@2m \(1\+1\)/)).toHaveTextContent('6, not 8');
  expect(screen.queryByText(/Assess your complete answer against the 8-mark total/)).not.toBeInTheDocument();
  expect(screen.getByText(/Marks are not calculated for this task/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({
    cardId: card.id, marksClaimed: 0, marksAvailable: 0,
  }));
});
