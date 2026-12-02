import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/arabic/ordinary';
import type { SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/arabic-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);

describe('Arabic grammar retains distinguishing print and only its own task', () => {
  it('distinguishes the three printed vowel endings and restores the answer vowel', () => {
    const card = CARDS.find(c => c.id === 'ara-2021-ol-q10-d') as SecQuestionCard;
    const before = evidence.cards[0].authoredBefore;
    expect(card.questionText).toBe(before.questionText.replace('(فنجانَ - فنجان- فنجان)', '(فنجانَ - فنجانِ - فنجانُ)'));
    expect(card.rows.map(row => [row.id, row.verbatim, row.marks])).toEqual([['r-1', 'فنجانَ', 3]]);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Arabic" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.getByTestId('mark-bank-question-text')).toHaveAttribute('dir', 'auto');
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent('(فنجانَ - فنجانِ - فنجانُ)');
    expect(screen.queryByRole('button', { name: /فنجانَ.*3/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /فنجانَ/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 3, marksAvailable: 3 });
  });

  it('retains the original underlined word as question print before reveal', () => {
    const card = CARDS.find(c => c.id === 'ara-2023-ol-q12-b') as SecQuestionCard;
    const before = evidence.cards[1].authoredBefore;
    expect(card.questionText).toBe(before.questionText);
    expect(card.questionFigure?.src).toBe('/exam-figures/arabic/ara-2023-ol-q12-b-line.png');
    expect(card.questionFigure?.includesPrompt).toBe(false);
    expect(card.rows.map(row => [row.id, row.verbatim, row.marks])).toEqual(before.rows.map(row => [row.id, row.verbatim, row.marks]));
    render(<SessionScreen cards={[card]} subjectLabel="Arabic" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.getByRole('img', { name: card.questionFigure!.alt })).toBeVisible();
    expect(screen.queryByText('خبزاً: خبر صار منصوب')).not.toBeInTheDocument();
  });

  it.each(evidence.cards)('$cardId opens only its common instruction and own part, then its three-mark answer', async item => {
    const card = CARDS.find(c => c.id === item.cardId) as SecQuestionCard;
    expect(card.totalMarks).toBe(3);
    expect(card.tariffModel).toEqual({ kind: 'fixed' });
    expect(card.sourceMaterial?.regions).toEqual(item.regions.slice(0, 2).map(region => region.region));
    expect(card.additionalSourceMaterials?.[0].regions).toEqual([item.regions[2].region]);
    expect(marksClaimed(card, {})).toBe(0);
    expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(3);
    render(<SessionScreen cards={[card]} subjectLabel="Arabic" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL SOURCE/ }));
    await waitFor(() => expect(screen.getByTestId('original-region').textContent).toBe(JSON.stringify(card.sourceMaterial!.regions)));
    fireEvent.click(screen.getByRole('button', { name: 'Close source text' }));
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getByTestId('original-region').textContent).toBe(JSON.stringify(card.additionalSourceMaterials![0].regions)));
  });
});
