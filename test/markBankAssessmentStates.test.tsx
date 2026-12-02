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
    fireEvent.click(within(group).getByRole('button', { name: 'Award 0 marks for Response quality' }));
    expect(within(group).getByRole('button', { name: 'Award 0 marks for Response quality' })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(within(group).getByRole('button', { name: 'Award 6 marks for Response quality' }));
    expect(within(group).getByRole('button', { name: 'Award 0 marks for Response quality' })).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(screen.getByRole('button', { name: 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: criterion.id, grade: 'shaky', marksClaimed: 6, marksAvailable: 8 });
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
