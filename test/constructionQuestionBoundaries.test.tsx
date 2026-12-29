import { reviewedConstructionRows } from './helpers/printedRows';
import partialCreditReview from '../scripts/markbank/authoring/reviews/construction-mixed-credit-20261202.json';
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as HIGHER } from '../components/MarkBank/cards/construction-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/construction-studies/ordinary';
import review from '../scripts/markbank/authoring/reviews/construction-boundaries-20261201/review.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const cards = [...HIGHER, ...ORDINARY];
const byId = (id: string) => {
  const card = cards.find(c => c.id === id);
  if (!card || card.kind !== 'question') throw new Error(`Missing reviewed question: ${id}`);
  return card;
};
const fileHash = (src: string) => createHash('sha256').update(readFileSync(resolve('public', src.slice(1)))).digest('hex');

describe('Construction own-question release boundaries', () => {
  it.each(review.readerOnlyRecords)('$cardId opens on its whole question and retains only relevant general instructions', async record => {
    const card = byId(record.cardId);
    const raw = record.rawAccepted[0];
    const expectedRows = structuredClone(raw.rows);
    const partialCredit = partialCreditReview.records.find(item => item.cardId === card.id);
    if (partialCredit) {
      const row = expectedRows.find(row => row.id === partialCredit.rowId)!;
      expect(row.permittedMarks).toEqual(partialCredit.beforePermittedMarks);
      row.permittedMarks = partialCredit.afterPermittedMarks;
    }
    expect(card.rows).toEqual(reviewedConstructionRows(card.id, expectedRows));
    expect(card.taskGroups).toEqual(raw.taskGroups);
    expect(card.totalMarks).toBe(raw.totalMarks);
    expect(card.questionFigure?.candId).toBe(record.figureKey);
    expect(fileHash(record.retainedQuestionFigure.src)).toBe(record.imageSha256);
    expect(card.sourceMaterial?.pages).toEqual(record.bindingAfter.pages);
    expect(card.sourceMaterial?.regions).toEqual(record.bindingAfter.regions);
    expect(card.sourceMaterial?.sourceFileid).toBe(record.bindingAfter.sourceFileid);
    expect(card.sourceMaterial?.presentationNote).not.toMatch(/0\.704|183\.13/);
    render(<SessionScreen cards={[card]} subjectLabel="Construction Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL QUESTION PAGE/i }));
    const dialog = screen.getByRole('dialog');
    expect(await within(dialog).findByTestId('original-region')).toHaveTextContent(JSON.stringify(record.bindingAfter.regions));
    expect(within(dialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
    expect(record.bindingAfter.pages[0]).not.toBe(1);
    fireEvent.click(within(dialog).getByRole('button', { name: /Close/i }));
    fireEvent.click(screen.getByRole('button', { name: /Read DRAWING INSTRUCTIONS/i }));
    const instructions = record.correctionAfter.set.additionalSourceMaterials[0];
    expect(card.additionalSourceMaterials).toEqual([instructions]);
    expect(instructions.pages).toEqual([1]);
    const instructionsDialog = screen.getByRole('dialog');
    expect(await within(instructionsDialog).findByTestId('original-region')).toHaveTextContent(JSON.stringify(instructions.regions));
    expect(within(instructionsDialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    expect(within(instructionsDialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
  });

  it.each(review.records)('$cardId opens only its inspected question/context regions', async record => {
    const card = byId(record.cardId);
    expect(card.questionFigure?.candId).toBe(record.figureKey);
    expect(card.questionFigure?.includesPrompt).toBe(true);
    expect(fileHash(record.figureAfter.src)).toBe(record.imageSha256);
    expect(card.sourceMaterial?.pages).toEqual(record.bindingAfter.pages);
    expect(card.sourceMaterial?.regions).toEqual(record.bindingAfter.regions);
    expect(card.figure?.candId).toBe(record.retainedSolution.key);
    expect(fileHash(record.retainedSolution.figure.src)).toBe(record.retainedSolution.sha256);
    render(<SessionScreen cards={[card]} subjectLabel="Construction Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL QUESTION PAGE/i }));
    const dialog = screen.getByRole('dialog');
    expect(await within(dialog).findByTestId('original-region')).toHaveTextContent(JSON.stringify(record.bindingAfter.regions));
    expect(within(dialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
  });

  it('does not replace the three reader-restored answer rows', () => {
    const raw = JSON.parse(readFileSync(resolve('scripts/markbank/authored/construction-studies.json'), 'utf8')) as Array<{ id: string; rows: Array<{ id: string; contextNote?: string }> }>;
    for (const record of review.records.filter(r => !r.cardId.startsWith('cons-2011-hl-q3-'))) {
      expect(record.correctionAfter.set).not.toHaveProperty('rows');
      const current = raw.find(c => c.id === record.cardId)!;
      const restored = reviewedConstructionRows(record.cardId, current.rows);
      const answerText = (r: { id: string; printedAnswer?: string; contextNote?: string }) =>
        [r.id, r.printedAnswer, r.contextNote];
      expect(byId(record.cardId).rows.map(answerText)).toEqual(restored.map(answerText));
    }
  });

  it('keeps the self-contained Passive House task without the unrelated 1970s floor stem', () => {
    expect(byId('cons-2012-hl-q5-c').stem).toBeUndefined();
    expect(byId('cons-2012-hl-q5-c').questionText).toContain('prevent the penetration of radon gas');
  });

  it('retains the two published 10-mark reasons and the complete part(b) guide without part(a) excerpts', () => {
    const card = byId('cons-2011-hl-q3-b');
    expect(card.totalMarks).toBe(20);
    expect(card.rows.map(r => [r.id, r.verbatim, r.marks, r.contextNote])).toEqual([
      ['envelope-reasons', 'Reason - external envelope', 10, undefined],
      ['layout-reasons', 'Reason - layout', 10, undefined],
    ]);
    expect(card.rows.every(r => JSON.stringify(r.permittedMarks) === JSON.stringify([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))).toBe(true);
    expect(marksClaimed(card, { 'envelope-reasons': 7, 'layout-reasons': 5 })).toBe(12);
    expect(marksClaimed(card, { 'envelope-reasons': 10, 'layout-reasons': 10 })).toBe(20);
  });

  it('keeps the complete-question mirror at 40+20 with both original guides and unchanged design criteria', () => {
    const card = byId('cons-2011-hl-q3-complete');
    const record = review.records.find(r => r.cardId === card.id)!;
    const raw = record.rawAccepted.at(-1)!;
    expect(card.totalMarks).toBe(60);
    expect(card.taskGroups?.map(group => group.marks)).toEqual([40, 20]);
    expect(card.rows.filter(row => row.id.startsWith('a-'))).toEqual(raw.rows.filter(row => row.id.startsWith('a-')));
    expect(card.rows.filter(row => row.id.startsWith('b-')).map(row => [row.id, row.marks, row.contextNote])).toEqual([
      ['b-envelope-reasons', 10, undefined], ['b-layout-reasons', 10, undefined],
    ]);
    expect(card.figure?.candId).toBe('construction-studies-2011-HL-q3-complete-guide-20261201');
    expect(record.solutionPanels?.map(panel => panel.page)).toEqual([8, 9, 10, 11]);
    expect(marksClaimed(card, { 'a-envelope:note': 10, 'a-envelope:sketch': 10,
      'a-layout:note': 10, 'a-layout:sketch': 10, 'b-envelope-reasons': 10, 'b-layout-reasons': 10 })).toBe(60);
  });
});
