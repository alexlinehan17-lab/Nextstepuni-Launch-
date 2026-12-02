import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { CARDS as AGRICULTURAL_SCIENCE } from '../components/MarkBank/cards/agricultural-science/higher';
import type { SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

// Synthetic criterion fixture exercising a sparse published-award contract.
const criterion: SecQuestionCard = {
  id: 'criterion-state-fixture', source: 'sec', kind: 'question', subjectId: 'classical-studies',
  year: 2026, level: 'higher', section: 'A', paperFileid: null, topicId: 'fixture', conceptId: 'fixture',
  specVersion: 'fixture', questionRef: 'Synthetic task', questionText: 'Synthetic response.', schemeCitation: 'Test fixture',
  totalMarks: 8, tariffModel: { kind: 'fixed' },
  rows: [{ id: 'response', kind: 'criterion', verbatim: 'Response quality', marks: 8, permittedMarks: [0, 4, 6, 8] }],
  qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-01' },
};

describe('self-assessment reflects only an explicit choice', () => {
  it('distinguishes an untouched criterion from an awarded zero and retains every sparse award', () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[criterion]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const group = screen.getByRole('group', { name: 'Marks for Response quality' });
    const buttons = within(group).getAllByRole('button');
    expect(buttons.map(button => button.textContent)).toEqual(['0', '4', '6', '8']);
    expect(buttons.every(button => button.getAttribute('aria-pressed') === 'false')).toBe(true);
    expect(screen.getByText('Choose your marks.')).toBeInTheDocument();
    expect(screen.getByText(/No marks selected yet/)).toBeInTheDocument();
    expect(screen.queryByText(/Tap every point/)).not.toBeInTheDocument();
    fireEvent.click(within(group).getByRole('button', { name: 'Award 0 marks for Response quality' }));
    expect(within(group).getByRole('button', { name: 'Award 0 marks for Response quality' })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(within(group).getByRole('button', { name: 'Award 6 marks for Response quality' }));
    expect(within(group).getByRole('button', { name: 'Award 0 marks for Response quality' })).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(screen.getByRole('button', { name: 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: criterion.id, grade: 'shaky', marksClaimed: 6, marksAvailable: 8 });
  });

  it('describes separate numeric parts and full credit without claiming any default mark', () => {
    const card: SecQuestionCard = { ...criterion, rows: [{ ...criterion.rows[0], parts: [
      { id: 'a', verbatim: 'First component', marks: 4, permittedMarks: [0, 2, 4] },
      { id: 'b', verbatim: 'Second component', marks: 4, permittedMarks: [0, 2, 4] },
    ] }] };
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText('8m available')).toBeInTheDocument();
    expect(screen.queryByText('0m of 8m')).not.toBeInTheDocument();
    expect(screen.getByText(/choose the marks for each part/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Select full marks' }));
    expect(screen.getByText('8m of 8m')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 8, marksAvailable: 8 });
  });

  it('names both controls on a mixed card while retaining point-only instructions', () => {
    const point = { id: 'point', kind: 'point' as const, verbatim: 'Named feature', marks: 2 };
    const mixed = { ...criterion, totalMarks: 10, rows: [point, ...criterion.rows] };
    const view = render(<SessionScreen cards={[mixed]} subjectLabel="Mark Bank" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText('Mark your answer.')).toBeInTheDocument();
    expect(screen.getByText(/Select the points.*choose marks for the remaining parts/)).toBeInTheDocument();
    expect(screen.getByText(/Nothing selected yet/)).toBeInTheDocument();
    view.unmount();
    render(<SessionScreen cards={[{ ...criterion, totalMarks: 2, rows: [point] }]} subjectLabel="Mark Bank" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText('Select the points you actually got.')).toBeInTheDocument();
    expect(screen.getByText(/Tap every point that appeared/)).toBeInTheDocument();
  });

  it('does not describe an unscored Agricultural Science pool as a first-correct award', () => {
    const cards = AGRICULTURAL_SCIENCE.filter(card => /agsci-2021-hl-q14c(?:i|ii)$/.test(card.id));
    expect(cards).toHaveLength(2);
    for (const card of cards) {
      const { unmount } = render(<SessionScreen cards={[card]} subjectLabel="Agricultural Science" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
      fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
      expect(screen.queryByText(/The examiner marks the first correct answers higher/)).not.toBeInTheDocument();
      unmount();
    }
  });
});
