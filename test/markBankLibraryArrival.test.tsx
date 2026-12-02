import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeAll, expect, it, vi } from 'vitest';
import MarkBankLibrary from '../components/MarkBank/MarkBankLibrary';
import { loadCards } from '../components/MarkBank/deck';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import type { SecCard } from '../types/markBank';

afterEach(cleanup);
let cards: SecCard[];
beforeAll(async () => {
  await loadAtlasModel('japanese');
  cards = (await loadCards('japanese', 'higher')).filter(card => !card.audioMaterial);
});

it('opens a populated topic when questions arrive, while preserving later student choices', () => {
  const props = {
    subjectId: 'japanese', level: 'higher' as const,
    state: { v: 1 as const, cards: {}, updatedAt: 0 }, now: () => Date.UTC(2026, 10, 30),
    chooseSubject: vi.fn(), chooseLevel: vi.fn(), canSelectSubject: () => true,
    onStart: vi.fn(), busy: false, error: false, onRetry: vi.fn(), online: true,
  };
  const { rerender } = render(<MarkBankLibrary {...props} cards={[]} ready={false} loading />);
  rerender(<MarkBankLibrary {...props} cards={cards} ready loading={false} />);
  expect(screen.queryByText('No questions are available for this topic in the current corpus.')).not.toBeInTheDocument();
  expect(document.querySelectorAll('.mb-sample').length).toBeGreaterThan(0);
  const topicList = document.querySelector('.mb-topic-list');
  if (!topicList) throw new Error('Japanese topic list is missing');
  fireEvent.click(within(topicList as HTMLElement).getByRole('button', { name: /ORAL Exam/ }));
  expect(screen.getByText('No questions are available for this topic in the current corpus.')).toBeVisible();
  rerender(<MarkBankLibrary {...props} cards={[...cards]} ready loading={false} />);
  expect(screen.getByText('No questions are available for this topic in the current corpus.')).toBeVisible();
});
