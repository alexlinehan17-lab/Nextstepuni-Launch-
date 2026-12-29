import { reviewedConstructionRows } from './helpers/printedRows';
import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/construction-studies/higher';
import review from '../scripts/markbank/authoring/reviews/construction-mixed-credit-20261202.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

describe('Construction 2013 Q4 sketch and annotation credit', () => {
  it.skipIf(!existsSync(review.source.path))('pins the independently inspected original scheme', () => {
    expect(createHash('sha256').update(readFileSync(review.source.path)).digest('hex')).toBe(review.source.sha256);
    expect(review.source.page).toBe(29);
    expect(review.source.exactText).toBe('9 × 4 marks (Sketch 3 Annotation 1)');
  });

  it.each(review.records)('$cardId permits a sketch, annotation and mixed partial totals without changing other fields', record => {
    const card = CARDS.find(card => card.id === record.cardId)!;
    if (card.kind !== 'question') throw new Error('Expected source-reviewed Construction question');
    const original = JSON.parse(readFileSync('scripts/markbank/authored/construction-studies.json', 'utf8'))
      .find((item: { id: string }) => item.id === card.id) as typeof card;
    expect(card.stem).toBe(original.stem);
    // The existing compiler collapses authored paragraph whitespace. Keep an
    // exact runtime string comparison after that documented serialization.
    expect(card.questionText).toBe(original.questionText.replace(/\s+/g, ' ').trim());
    const expectedRows = structuredClone(original.rows);
    const expectedRow = expectedRows.find(row => row.id === record.rowId)!;
    expect(expectedRow.permittedMarks).toEqual([0, 4, 8, 12, 16, 20, 24, 28, 32, 36]);
    expectedRow.permittedMarks = Array.from({ length: 37 }, (_, i) => i);
    expect(card.rows).toEqual(reviewedConstructionRows(card.id, expectedRows));
    expect(card.totalMarks).toBe(card.id.endsWith('-complete') ? 60 : 40);
    // Independent attainable examples: annotation alone, sketch alone, one full
    // item plus a sketch, eight full items plus a sketch, nine full items.
    for (const award of [1, 3, 7, 35, 36]) {
      expect(marksClaimed(card, { [record.rowId]: award })).toBe(award);
    }
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Construction Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: `Award 1 marks for ${expectedRow.verbatim}` }));
    expect(screen.getByText(/Your assessment is not finished/)).toBeInTheDocument();
    // Assess the remaining independent allocations explicitly. Leaving them
    // blank cannot turn this sketch/annotation award into a completed total.
    for (const row of card.rows.filter(row => row.id !== record.rowId)) {
      const labels = row.parts ? row.parts.map(part => `${part.verbatim} · ${row.verbatim}`) : [row.verbatim];
      for (const label of labels) fireEvent.click(screen.getByRole('button', { name: `Award 0 marks for ${label}` }));
    }
    const group = screen.getByRole('group', { name: `Marks for ${expectedRow.verbatim}` });
    for (const award of [1, 3, 7, 35, 36]) {
      const button = within(group).getByRole('button', { name: `Award ${award} marks for ${expectedRow.verbatim}` });
      fireEvent.click(button);
      expect(button).toHaveAttribute('aria-pressed', 'true');
      expect(screen.getByText(`You claimed ${award} of ${card.totalMarks} marks`, { exact: false })).toBeInTheDocument();
    }
    fireEvent.click(screen.getByRole('button', { name: /^Select (?:full marks|all — I had them all)$/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: card.totalMarks, marksAvailable: card.totalMarks });
  });
});
