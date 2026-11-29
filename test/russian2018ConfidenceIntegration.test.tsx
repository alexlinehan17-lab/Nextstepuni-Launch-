import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { REVIEWED_CARDS } from '../components/MarkBank/cards/russian/reviewed';
import { isQuizCard, quizPool } from '../components/study/quiz/studyQuizPlan';
import { isRubricCard, UNPRINTED_ANSWER } from '../types/markBank';

function sourceCard() {
  const card = REVIEWED_CARDS.find(candidate => candidate.id === 'ru-2018-hl-se');
  if (!card || !isRubricCard(card)) throw new Error('Missing approved source card');
  return card;
}

afterEach(cleanup);

// Alex approved the whole-question writing rubric on 19 November. Both printed
// ranges remain visible; the old confidence-only expectations are superseded.
describe('Russian 2018 approved source-scoring integration', () => {
  it('includes the approved thirty-mark essay in study quizzes', () => {
    const card = sourceCard();
    expect(card.totalMarks).toBe(30);
    expect(card.rubric.system).toBe('language-writing');
    expect(isQuizCard(card)).toBe(true);
    expect(quizPool([card], [card.topicId])).toEqual([card]);
  });

  it.each([false, true])('retains both printed source ranges and the approved maximum in paper layout=%s', async paperLayout => {
    const card = sourceCard();
    const onGrade = vi.fn();
    render(<SessionScreen paperLayout={paperLayout} cards={[card]} subjectLabel="Russian"
      onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);

    expect(screen.queryByText(/^Confidence review/)).not.toBeInTheDocument();
    // The approved maximum, as either look writes it: "30m" (the classic card) or "30 marks" (the paper card).
    expect(screen.getByText(/^30 ?m(?:arks)?$/)).toBeVisible();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    await waitFor(() => expect(screen.getByText(UNPRINTED_ANSWER, { exact: false })).toBeVisible());
    expect(screen.getAllByText(/between 9 and 14 \(9-11; 12-14; 15-16\)/)[0]).toBeVisible();
    await waitFor(() => expect(screen.getAllByText(/lower A 15-16 lower E 12-14/)[0]).toBeVisible());
    expect(screen.getByText('Communication/content (C)')).toBeVisible();
    expect(screen.getByText('Language/expression (E)')).toBeVisible();
    expect(screen.queryByText(/^Confidence review/)).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({
      cardId: card.id, grade: 'got', marksClaimed: 0, marksAvailable: 30,
    }));
  });
});
