import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { tariffReconciles } from '../types/markBank';
import proposed from '../scripts/markbank/authoring/reviews/classical-2023-ordinary-labels-20261203/cards.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

describe('2023 Ordinary Question 11(a) complete labelled alternatives', () => {
  it.each(proposed)('$id retains its complete original image, labels and twenty-mark route', expected => {
    const card = CARDS.find(c => c.id === expected.id);
    if (!card || card.kind !== 'diagram') throw new Error('Expected the existing diagram card schema');
    expect(card.questionText).toBe(expected.questionText);
    expect(card.stem).toBe(expected.stem);
    expect(card.rows).toEqual(expected.rows);
    expect(card.labelKey).toEqual(expected.labelKey);
    expect(card.figure.lettersVisible).toEqual(['1', '2', '3', '4']);
    expect(card.figure.src).toBe(`/exam-figures/classical-studies/${expected.figureKey}.png`);
    expect(card.labelKey.every(key => key.askedInThisQuestion)).toBe(true);
    expect(card.totalMarks).toBe(20);
    expect(tariffReconciles(card)).toBe(true);
    for (const [ids, total] of [[[], 0], [['label-1'], 5], [['label-2', 'label-4'], 10], [['label-1', 'label-2', 'label-3', 'label-4'], 20]] as const) {
      expect(marksClaimed(card, Object.fromEntries(ids.map(id => [id, 'yes' as const])))).toBe(total);
    }
  });

  it.each(proposed)('$id shows its figure before reveal and awards each of the four names once', expected => {
    const card = CARDS.find(c => c.id === expected.id);
    if (!card || card.kind !== 'diagram') throw new Error('Missing reviewed diagram');
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
      onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.getByAltText(card.figure.alt)).toBeInTheDocument();
    expect(screen.queryByText(card.rows[0].verbatim)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText(/Accept valid English term or description of element/)).toBeInTheDocument();
    for (const [index, row] of card.rows.entries()) {
      const button = screen.getByText(row.verbatim).closest('button');
      if (!button) throw new Error('Missing published answer claim');
      fireEvent.click(button);
      expect(button).toHaveAttribute('aria-pressed', 'true');
      expect(screen.getByText(`You claimed ${(index + 1) * 5} of 20 marks`, { exact: false })).toBeInTheDocument();
    }
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 20, marksAvailable: 20 });
  });
});
