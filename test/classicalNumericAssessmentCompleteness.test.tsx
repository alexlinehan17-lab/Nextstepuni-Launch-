import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);

describe('complete generated Classical assessment callbacks', () => {
  it.each([
    { key: 'untouched', awards: [] as number[], got: 0, available: 0 },
    { key: 'only-first-component', awards: [1], got: 0, available: 0 },
    { key: 'both-deliberate-zero', awards: [0, 0], got: 0, available: 6 },
    { key: 'both-assessed-partial', awards: [1, 2], got: 3, available: 6 },
  ].flatMap(c => [false, true].map(study => ({ ...c, study }))))('$key study=$study does not invent unassessed marks', ({ awards, got, available, study }) => {
    const card = CARDS.find(c => c.id === 'clas-2023-hl-q10b')!;
    const onGrade = vi.fn();
    const onFinish = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
      onFinish={onFinish} onExit={vi.fn()}
      studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const groups = screen.getAllByRole('group', { name: /^Marks for / });
    expect(groups).toHaveLength(2);
    for (const [index, mark] of awards.entries()) {
      fireEvent.click(within(groups[index]).getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) }));
    }
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
    const grade = study ? available === 0 ? 'shaky' : got === 0 ? 'missed' : 'shaky' : 'got';
    const result = { cardId: card.id, grade, marksClaimed: got, marksAvailable: available };
    expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
    expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
  });
});
