import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/lcvp/common';
import { isQuizCard, quizPool } from '../components/study/quiz/studyQuizPlan';
import { isRubricCard } from '../types/markBank';

const sources = [
  { suffix: 'c3d', marks: 9, knownGuidance: /4 @ 2m \(0\/2\)/ },
] as const;

function sourceCard(suffix: string) {
  const card = CARDS.find(candidate => candidate.id === `lcvp-2016-cl-${suffix}`);
  if (!card || isRubricCard(card) || card.tariffModel.kind !== 'questionTotal') {
    throw new Error(`Missing confidence-only source card ${suffix}`);
  }
  return card;
}

afterEach(cleanup);

// This reproduces the remaining shared R3 fault; passing does not mean it is repaired.
describe('LCVP 2016 remaining shared confidence-only fault', () => {
  it('retains the printed evaluation total but still excludes it from numeric quizzes', () => {
    const cards = sources.map(({ suffix }) => sourceCard(suffix));
    expect(cards.map(card => card.totalMarks)).toEqual([9]);
    expect(cards.every(card => !isQuizCard(card))).toBe(true);
    expect(quizPool(cards, cards.flatMap(card => [card.topicId, ...(card.additionalTopicIds ?? [])]))).toEqual([]);
  });

  it.each(sources.flatMap(source => [false, true].map(paperLayout => ({ ...source, paperLayout }))))(
    'keeps source guidance without a numeric grade for $suffix in paper layout=$paperLayout',
    async ({ suffix, marks, knownGuidance, paperLayout }) => {
      const card = sourceCard(suffix);
      const onGrade = vi.fn();
      render(<SessionScreen paperLayout={paperLayout} cards={[card]} subjectLabel="LCVP Link Modules"
        onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
      expect(screen.getAllByText(/^Confidence review/).length).toBeGreaterThan(0);
      expect(screen.queryByText(new RegExp(`^${marks}m$`))).not.toBeInTheDocument();
      expect(screen.queryByText(new RegExp(`^${marks} marks · Question`))).not.toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
      await waitFor(() => expect(screen.getAllByText(knownGuidance)[0]).toBeVisible());
      expect(screen.getByText(/Review your complete answer against the source guidance/)).toBeVisible();
      expect(screen.queryByRole('button', { name: /^Claim \d+ marks/ })).not.toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
      expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({
        cardId: card.id, grade: 'got', marksClaimed: 0, marksAvailable: 0,
      }));
    },
  );
});

describe('LCVP 2016 approved stakeholder split', () => {
  it.each([
    { suffix: 'b2a', marks: 2, paperLayout: false },
    { suffix: 'b2a', marks: 2, paperLayout: true },
    { suffix: 'b2aii', marks: 4, paperLayout: false },
    { suffix: 'b2aii', marks: 4, paperLayout: true },
  ])('records the printed $marks marks for $suffix in paper layout=$paperLayout', async ({ suffix, marks, paperLayout }) => {
    const card = CARDS.find(c => c.id === `lcvp-2016-cl-${suffix}`)!;
    expect(card.totalMarks).toBe(marks);
    expect(isQuizCard(card)).toBe(true);
    const onGrade = vi.fn();
    render(<SessionScreen paperLayout={paperLayout} cards={[card]} subjectLabel="LCVP Link Modules"
      onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByText(/^Confidence review/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    await waitFor(() => expect(screen.getAllByText(/If not linked; mark both and disallow the lower mark/)[0]).toBeVisible());
    fireEvent.click(screen.getByRole('button', { name: suffix === 'b2aii' ? 'Select full marks' : 'Select all — I had them all' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({
      cardId: card.id, grade: 'got', marksClaimed: marks, marksAvailable: marks,
    }));
  });
});
