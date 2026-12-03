import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/agricultural-science/higher';
import review from '../scripts/markbank/authoring/reviews/agricultural-science-q1a-boundary-20261201/review.json';
import currentReview from '../scripts/markbank/audit-20261130/agricultural-science-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const c = CARDS.find(card => card.id === review.cardId);
if (!c || c.kind !== 'question') throw new Error('Missing reviewed breed question');
const approved = currentReview.cards.find(card => card.cardId === review.cardId)!;

describe('Q1(a) release boundary and shared 5+1 tariff', () => {
  it('uses the inspected original question once, inline and in its source reader', async () => {
    expect(c.questionText).toBe('Identify both cattle breeds in A and B.');
    expect(c.totalMarks).toBe(6);
    expect(c.figure).toBeUndefined();
    expect(c.questionFigure).toBeUndefined();
    expect(c.sourceMaterial?.kind).toBe('source-illustration');
    expect(c.sourceMaterial?.displayInline).toBe(true);
    // Keep the historical original-image identity check; the approved successor
    // renders the original PDF crop directly rather than duplicating that image.
    expect(createHash('sha256').update(readFileSync(resolve('public', review.figureAfter.src.slice(1)))).digest('hex')).toBe(review.imageSha256);
    expect(c.sourceMaterial?.pages).toEqual([3]);
    expect(c.sourceMaterial?.regions).toEqual(approved.bindingAfter.regions);
    render(<SessionScreen cards={[c]} subjectLabel="Agricultural Science" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(await screen.findAllByTestId('original-region')).toHaveLength(1);
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge printed pages' }));
    const dialog = screen.getByRole('dialog');
    expect(await within(dialog).findByTestId('original-region')).toHaveTextContent(JSON.stringify(approved.bindingAfter.regions));
    expect(within(dialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
  });
  it.each([[0], [1], [1, 1], [0, -1, 99]].map(picks => ({ picks })))('awards the first 5 marks only once for $picks', ({ picks }) => {
    expect(marksClaimed(c, {}, { 'breeds-5-plus-1': picks })).toBe(5);
  });
  it('awards 6 for both answers and does not reinterpret saved static row claims', () => {
    expect(marksClaimed(c, {}, { 'breeds-5-plus-1': [1, 0] })).toBe(6);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
  });
  it('records 5 actual marks when only breed B is selected', () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Agricultural Science" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'B: Hereford' }));
    expect(screen.getByText(/You claimed 5 of 6 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith({ cardId: review.cardId, grade: 'got', marksClaimed: 5, marksAvailable: 6 });
  });
});
