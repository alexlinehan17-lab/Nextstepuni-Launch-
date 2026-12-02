import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { REVIEWED_CARDS } from '../components/MarkBank/cards/applied-maths/reviewed';
import { appliedMathematicsMarks } from '../components/MarkBank/AppliedMathematicsRubricPanel';
import { appliedPaperSources } from '../scripts/markbank/appliedPaperRegions.mjs';
import type { AppliedMathematicsRubric, SecRubricCard } from '../types/markBank';
import review from '../scripts/markbank/authoring/reviews/applied-boundaries-20261201/review.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
type AppliedCard = SecRubricCard & { rubric: AppliedMathematicsRubric };
const byId = (id: string) => {
  const card = REVIEWED_CARDS.find(c => c.id === id);
  if (!card || card.kind !== 'rubric' || card.rubric.system !== 'applied-mathematics') throw new Error(`Missing reviewed task: ${id}`);
  return card as AppliedCard;
};

describe('Applied Maths own-question release boundaries', () => {
  it.each(review.records)('$cardId shows its exact inspected panels with the same published awards', async record => {
    const card = byId(record.cardId);
    expect(card.sourceMaterial?.pages).toEqual([record.page]);
    expect(card.sourceMaterial?.regions).toEqual(record.paperRegions);
    expect(record.accepted.some(task => task.questionText === card.questionText && task.stem === card.stem)).toBe(true);
    expect(card.rubric.allocations.map(item => item.credit)).toEqual(record.accepted[0].allocations.map(item => item.credit));
    if ('solutionBoundary' in record) {
      expect(card.rubric.solution.pages).toEqual([record.solutionBoundary.page]);
      expect(card.rubric.solution.regions).toEqual([record.solutionBoundary.region]);
    }
    if ('allocationReview' in record) {
      expect(card.rubric.allocations).toEqual(record.allocationReview.after);
      expect(record.allocationReview.after.map(item => item.credit)).toEqual(record.allocationReview.before.map(item => item.credit));
    }
    const maximums = Object.fromEntries(card.rubric.allocations.map(item => [`applied:${item.id}:credit`, Math.max(...item.credit)]));
    expect(appliedMathematicsMarks(card, maximums)).toBe(card.totalMarks);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Applied Mathematics" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Read Q.*question and context/ }));
    const dialog = screen.getByRole('dialog');
    expect(await within(dialog).findByTestId('original-region')).toHaveTextContent(JSON.stringify(record.paperRegions));
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
    expect(onGrade).not.toHaveBeenCalled();
  });

  it('keeps already bounded controls and their original full tasks', () => {
    for (const id of review.controls) {
      expect(byId(id).sourceMaterial?.regions).toEqual([[0.05, 0.06, 0.97, 0.915]]);
    }
  });

  it('preserves every required panel for the whole-question source map, without widening the card', () => {
    const record = review.records.find(item => item.cardId === 'am-2019-ol-2-i')!;
    const panels = appliedPaperSources({ paperPages: [record.page], paperRegions: record.paperRegions }, record.cardId);
    expect(panels).toHaveLength(3);
    expect(panels.map(item => item.region)).toEqual(record.paperRegions.map(item => item.r));
    expect(panels.every(item => item.region.every(Number.isFinite))).toBe(true);
    expect(() => appliedPaperSources({ paperPages: [2, 3], paperRegions: record.paperRegions }, 'missing-page')).toThrow('invalid inspected source-binding regions');
    expect(appliedPaperSources({ paperPages: [2, 3], paperRegions: [[0.1, 0.2, 0.9, 0.8]] }, 'legacy')).toEqual([
      { page: 2, region: [0.1, 0.2, 0.9, 0.8] }, { page: 3, region: [0.05, 0.065, 0.96, 0.92] },
    ]);
  });
});
