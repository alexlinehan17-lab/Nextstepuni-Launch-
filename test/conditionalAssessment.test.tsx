import React from 'react';
import { cleanup, fireEvent, render, screen, within, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, numericPlacementComplete, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { tariffReconciles, type SecQuestionCard } from '../types/markBank';
import { changeConditionalRequirement, conditionalMarksFault, conditionalRequirementId } from '../utils/markBankConditionalMarks.mjs';
import proposals from './fixtures/classicalConditionalAssessment2023.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);

const base = CARDS.find(card => card.kind === 'question' && card.year === 2023)!;
// Exact independently reviewed source proposals; only conditional metadata is added.
const cards = proposals.map(proposal => ({ ...base, ...proposal, kind: 'question' })) as unknown as SecQuestionCard[];
const conditional = cards.filter(card => card.conditionalMarks);
const both = { [conditionalRequirementId('part-a')]: 'yes', [conditionalRequirementId('part-b')]: 'yes' } as const;
const award = (criterion: number, marks: number) => fireEvent.click(within(screen.getByRole('region', {
  name: `Marking criterion ${criterion}`,
})).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));
const setup = (card: SecQuestionCard, embedded = false, study = false) => {
  const onGrade = vi.fn(), onAssessment = vi.fn(), onFinish = vi.fn();
  render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
    onFinish={onFinish} onExit={vi.fn()} embedded={embedded ? { onAssessment } : undefined}
    studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
  if (!embedded) fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  return { onGrade, onAssessment, onFinish };
};

describe('source-published limits for subdivided extended responses', () => {
  it.each(conditional)('$id retains one 50-mark task and the exact own requirements', card => {
    expect(tariffReconciles(card)).toBe(true);
    expect(card.totalMarks).toBe(50);
    expect(card.rows.map(row => row.marks)).toEqual([30, 20]);
    const [a, b] = card.questionText.split('\n\n(a) ')[1].split('\n\n(b) ');
    expect(card.conditionalMarks!.requirements.map(item => item.label)).toEqual([
      `My answer addresses part (a): ${a}`, `My answer addresses part (b): ${b}`,
    ]);
    expect(card.conditionalMarks!.sourceText).toContain('not counted twice');
    expect(card.rows[0].contextNote).toContain('(15 + 15), (10+10+10), (8+8+7+7)');
  });

  it.each(conditional)('$id requires explicit placement, never automatic credit or several lower units', card => {
    for (const claims of [{}, { [conditionalRequirementId('part-a')]: 'yes' as const }]) {
      expect(numericPlacementComplete(card, claims)).toBe(false);
      expect(numericPlacementComplete(card, { ...claims, development: 0, quality: 0 })).toBe(true);
      expect(marksClaimed(card, { ...claims, development: 0, quality: 0 })).toBe(0);
      expect(numericPlacementComplete(card, { ...claims, development: 15, quality: 10 })).toBe(true);
      expect(marksClaimed(card, { ...claims, development: 15, quality: 10 })).toBe(25);
      expect(numericPlacementComplete(card, { ...claims, development: 16, quality: 11 })).toBe(false);
      // Stale unrestricted totals are rejected; never silently clamped to 15/10.
      expect(marksClaimed(card, { ...claims, development: 30, quality: 20 })).toBe(0);
      const all = selectAllClaims(card);
      expect(numericPlacementComplete(card, { ...claims, ...all.claims })).toBe(false);
      expect(marksClaimed(card, { ...claims, ...all.claims })).toBe(0);
    }
    expect(numericPlacementComplete(card, { ...both, development: 30, quality: 20 })).toBe(true);
    expect(marksClaimed(card, { ...both, development: 30, quality: 20 })).toBe(50);
    expect(marksClaimed(card, { ...both, development: 22, quality: 17 })).toBe(39);
  });

  it.each(conditional)('$id invalidates both awards whenever either requirement changes', card => {
    for (const id of ['part-a', 'part-b']) {
      const original = { ...both, development: 30, quality: 20, unrelated: 1 };
      const reduced = changeConditionalRequirement(card, original, id, false);
      expect(reduced).not.toHaveProperty('development');
      expect(reduced).not.toHaveProperty('quality');
      expect(reduced.unrelated).toBe(1);
      expect(original.development).toBe(30);
      expect(numericPlacementComplete(card, reduced)).toBe(false);
      const restored = changeConditionalRequirement(card, { ...reduced, development: 15, quality: 10 }, id, true);
      expect(restored).not.toHaveProperty('development');
      expect(restored).not.toHaveProperty('quality');
      expect(changeConditionalRequirement(card, original, id, true)).toBe(original);
    }
  });

  it('keeps Q11(b) at its own 10+20 allocation, outside the two-part condition', () => {
    const card = cards[0];
    expect(card.conditionalMarks).toBeUndefined();
    expect(tariffReconciles(card)).toBe(true);
    expect(marksClaimed(card, { development: 10, quality: 20 })).toBe(30);
    expect(numericPlacementComplete(card, { development: 30, quality: 20 })).toBe(false);
    expect(card.rows[1].contextNote).toContain('use the 30-mark allocation printed specifically for Question 11(b)');
  });
});

describe('conditional assessment controls and callbacks', () => {
  it.each(conditional)('$id makes lower limits explicit and never saves stale awards after a changed requirement', async card => {
    const { onAssessment } = setup(card, true);
    const section = screen.getByRole('region', { name: 'Conditions for the published marks' });
    const checks = within(section).getAllByRole('checkbox');
    const full = screen.getByRole('button', { name: 'Select full marks' });
    expect(checks).toHaveLength(2);
    expect(full).toBeDisabled();
    await waitFor(() => expect(within(section).getByText(/assess only one unit of development/)).toBeVisible());
    expect(within(section).getByText(/not counted twice/)).toBeVisible();
    expect(screen.queryByRole('button', { name: /^Award 16 marks for Development/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Award 11 marks for Overall/ })).not.toBeInTheDocument();
    award(1, 15); award(2, 10);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 25, marksAvailable: 50, assessmentPending: false }));
    fireEvent.click(checks[0]);
    expect(full).toBeDisabled();
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true, touched: true }));
    fireEvent.click(checks[1]);
    expect(full).toBeEnabled();
    expect(screen.getByRole('button', { name: /^Award 30 marks for Development/ })).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(full);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 50, marksAvailable: 50, assessmentPending: false }));
    fireEvent.click(checks[0]);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true }));
    expect(screen.getByRole('button', { name: /^Award 15 marks for Development/ })).toHaveAttribute('aria-pressed', 'false');
    award(1, 0); award(2, 0);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ grade: 'missed', marksClaimed: 0, marksAvailable: 50, assessmentPending: false }));
  });

  it.each([false, true])('normal/Study study=%s records a deliberately assessed single-unit answer against the whole 50', study => {
    const card = conditional[0], { onGrade } = setup(card, false, study);
    award(1, 8); award(2, 5);
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Shaky' }));
    // The result also carries when the card was shown and answered (Journey Points' think time).
    expect(onGrade).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({ cardId: card.id, grade: 'shaky', marksClaimed: 13, marksAvailable: 50 }));
  });

  it('a completed answer needs reassessment when a part is unconfirmed before manual commit', () => {
    const card = conditional[0], { onGrade } = setup(card);
    const checks = within(screen.getByRole('region', { name: 'Conditions for the published marks' })).getAllByRole('checkbox');
    checks.forEach(check => fireEvent.click(check));
    fireEvent.click(screen.getByRole('button', { name: 'Select full marks' }));
    fireEvent.click(checks[1]);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    // The result also carries when the card was shown and answered (Journey Points' think time).
    expect(onGrade).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({ cardId: card.id, grade: 'got', marksClaimed: 0, marksAvailable: 0 }));
  });
});

describe('conditional schema rejects ambiguous or incompatible scoring', () => {
  it.each([
    ['missing requirement label', (card: SecQuestionCard) => { card.conditionalMarks!.requirements[0].label = ''; }],
    ['duplicate requirement', (card: SecQuestionCard) => { card.conditionalMarks!.requirements[1].id = 'part-a'; }],
    ['missing original condition', (card: SecQuestionCard) => { card.conditionalMarks!.sourceText = ''; }],
    ['unpublished lower limit', (card: SecQuestionCard) => { card.conditionalMarks!.rows[0].maximumWithoutAll = 15.5; }],
    ['unrestricted lower limit', (card: SecQuestionCard) => { card.conditionalMarks!.rows[0].maximumWithoutAll = 30; }],
    ['missing affected row', (card: SecQuestionCard) => { card.conditionalMarks!.rows[0].rowId = 'absent'; }],
    ['missing single-unit guidance', (card: SecQuestionCard) => { card.conditionalMarks!.rows[0].guidanceWithoutAll = ''; }],
    ['route shortcut', (card: SecQuestionCard) => { card.rows[0].route = 'alternative'; }],
    ['whole-response manual score', (card: SecQuestionCard) => { card.answerPresentation = 'reference'; }],
    ['question-total tariff', (card: SecQuestionCard) => { card.tariffModel = { kind: 'questionTotal' }; }],
  ] as const)('rejects %s at the compiler/runtime boundary', (_, mutate) => {
    const card = structuredClone(conditional[0]); mutate(card);
    expect(conditionalMarksFault(card)).not.toBeNull();
    expect(tariffReconciles(card)).toBe(false);
  });
});
