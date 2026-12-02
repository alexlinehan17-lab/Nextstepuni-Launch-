import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed, partClaimId } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/construction-studies/higher';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/construction-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) =>
  <div data-testid="original-question-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const c = CARDS.find(c => c.id === id);
  if (!c || c.kind !== 'question') throw new Error(`Missing Construction card ${id}`);
  return c;
};
const show = (id: string) => render(<SessionScreen cards={[card(id)]} subjectLabel="Construction Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('Construction audit original-question readers', () => {
  it.each(evidence.cards)('$cardId shows the typed assessed task and preserves the complete original figure', item => {
    const c = card(item.cardId);
    show(c.id);
    // Numbered parts render as separate labels and paragraphs; compare every
    // printed word while allowing their layout to supply the spacing.
    expect(screen.getByTestId('mark-bank-question-text').textContent?.replace(/\s/g, '')).toBe(c.questionText.replace(/\s/g, ''));
    expect(screen.getByRole('img', { name: c.questionFigure!.alt })).toHaveAttribute('src', c.questionFigure!.src);
    expect(screen.queryByRole('img', { name: c.figure!.alt })).not.toBeInTheDocument();
  });

  it.each(evidence.cards)('$cardId opens the inspected complete question region instead of the cover', async item => {
    const c = card(item.cardId);
    show(c.id);
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`Read ${c.sourceMaterial!.label}`, 'i') }));
    const dialog = screen.getByRole('dialog');
    expect(await within(dialog).findByTestId('original-question-region')).toHaveTextContent(JSON.stringify(item.after.sourceMaterial.regions));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`/construction-studies/${c.year}/paper/LC029ALP000EV.pdf`))).toBe(true);
    expect(within(dialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
  });

  it.each(evidence.cards)('$cardId reveals the original scheme drawing in the answer area and permits enlargement', item => {
    const c = card(item.cardId);
    show(c.id);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const solution = screen.getByRole('img', { name: c.figure!.alt });
    expect(solution).toHaveAttribute('src', c.figure!.src);
    expect(screen.getByTestId('mark-bank-question-pane')).not.toContainElement(solution);
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge: Marking scheme' }));
    expect(within(screen.getByRole('dialog')).getByAltText(c.figure!.alt)).toHaveAttribute('src', c.figure!.src);
    fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Zoom in' }));
    expect(within(screen.getByRole('dialog')).getByRole('button', { name: /Zoomed to 150%/ })).toBeInTheDocument();
  });

  it.each(evidence.cards)('$cardId preserves every marking row and its full published award', item => {
    const c = card(item.cardId);
    // The coordinator's separate source-wording review may improve contextNote;
    // this repair must preserve every saved claim and published scoring rule.
    const gradingRows = (rows: typeof c.rows) => rows.map(({ contextNote: _note, ...row }) => row);
    expect(gradingRows(c.rows)).toEqual(gradingRows(item.before.rows as typeof c.rows));
    expect([c.questionRef, c.totalMarks, c.tariffModel]).toEqual([item.before.questionRef, item.before.totalMarks, item.before.tariffModel]);
    const claims: Record<string, number> = {};
    for (const row of c.rows) {
      if (row.parts?.length) for (const part of row.parts) claims[partClaimId(row.id, part.id)] = part.marks;
      else claims[row.id] = row.marks!;
    }
    expect(marksClaimed(c, claims)).toBe(c.totalMarks);
  });
});
