import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import SessionScreen, { marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/agricultural-science/higher';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/agricultural-science-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) =>
  <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const c = CARDS.find(c => c.id === id);
  if (!c || c.kind !== 'question') throw new Error(`Missing Agricultural Science card ${id}`);
  return c;
};
const show = (id: string) => render(<SessionScreen cards={[card(id)]} subjectLabel="Agricultural Science" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('Agricultural Science inspected sources and published marks', () => {
  it.each(evidence.cards)('$cardId preserves its identity, wording and total', item => {
    const c = card(item.cardId), before = item.authoredBefore;
    expect([c.id, c.conceptId, c.questionRef, c.totalMarks, c.questionText]).toEqual([
      before.id, before.conceptId, before.questionRef, before.totalMarks, before.questionText,
    ]);
    expect(c.sourceMaterial?.pages).toEqual(item.bindingAfter.pages);
    expect(c.sourceMaterial?.regions).toEqual(item.bindingAfter.regions);
    const { claims, picks } = selectAllClaims(c);
    expect(marksClaimed(c, claims, picks)).toBe(c.tariffModel.kind === 'orderedSplit' ? 0 : c.totalMarks);
  });

  it.each(evidence.cards)('$cardId opens only its own inspected pages and regions', async item => {
    const c = card(item.cardId);
    show(c.id);
    const inline = c.sourceMaterial?.displayInline;
    fireEvent.click(screen.getByRole('button', { name: inline ? 'Enlarge printed pages' : /Read OFFICIAL SOURCE/i }));
    const dialog = screen.getByRole('dialog');
    const displayed = await within(dialog).findAllByTestId('original-region');
    expect(displayed).toHaveLength(item.bindingAfter.pages.length);
    item.bindingAfter.pages.forEach((page, index) => expect(displayed[index]).toHaveTextContent(JSON.stringify(item.bindingAfter.regions.filter(r => r.p === page))));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`/agricultural-science/${c.year}/paper/LC024ALP000EV.pdf`))).toBe(true);
    expect(within(dialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    const next = within(dialog).getByRole('button', { name: 'Next source page' });
    if (item.bindingAfter.pages.length === 1) expect(next).toBeDisabled();
    else {
      fireEvent.click(next);
      expect(next).toBeDisabled();
    }
  });

  it.each(evidence.cards.filter(c => c.cardId.startsWith('agsci-2021-hl-q14c')))('$cardId shows the complete report before the answer', async item => {
    const c = card(item.cardId);
    show(c.id);
    expect(c.stem).toBeUndefined();
    const regions = await screen.findAllByTestId('original-region');
    expect(regions).toHaveLength(2);
    expect(regions[0]).toHaveTextContent(JSON.stringify(item.bindingAfter.regions[0]));
    expect(screen.queryByText('ORIGINAL MARKING GUIDANCE')).not.toBeInTheDocument();
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent(c.questionText);
  });

  it('awards 5 for either breed and 6 for both; rejects duplicate and retired claims', () => {
    const c = card('agsci-2025-hl-q1a');
    expect(c.figure).toBeUndefined();
    expect(c.questionFigure).toBeUndefined();
    expect(c.additionalSourceMaterials?.[0].title).toBe('Cattle breeds — published 5+1 award');
    const row = c.rows[0];
    expect(row.group?.options).toEqual(['A: Aberdeen Angus', 'B: Hereford']);
    expect(row.group?.perOptionSteps).toEqual([5, 1]);
    for (const picks of [[0], [1], [1, 1], [0, -1, 9]]) expect(marksClaimed(c, {}, { [row.id]: picks })).toBe(5);
    for (const picks of [[0, 1], [1, 0], [1, 0, 1]]) expect(marksClaimed(c, {}, { [row.id]: picks })).toBe(6);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
    show(c.id);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const a = screen.getByRole('button', { name: 'A: Aberdeen Angus' });
    const b = screen.getByRole('button', { name: 'B: Hereford' });
    fireEvent.click(b);
    expect(b).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText(/You claimed 5 of 6 marks/)).toBeInTheDocument();
    fireEvent.click(a);
    expect(screen.getByText(/You claimed 6 of 6 marks/)).toBeInTheDocument();
    fireEvent.click(b);
    expect(screen.getByText(/You claimed 5 of 6 marks/)).toBeInTheDocument();
  });

  it('retains the two exact Q8(b) panels and both published scoring routes', () => {
    const c = card('agsci-2021-hl-q8b');
    const reviewed = evidence.cards.find(item => item.cardId === c.id)!;
    expect(c.stem).toBeUndefined();
    expect(c.sourceMaterial?.kind).toBe('source-question');
    expect(c.sourceMaterial?.displayInline).toBe(true);
    expect(c.sourceMaterial?.regions).toEqual(reviewed.bindingAfter.regions);
    expect(c.sourceMaterial?.regions).toHaveLength(2);
    expect(marksClaimed(c, { 'r-1': 'yes' })).toBe(2);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(4);
    expect(marksClaimed(c, { 'final-answer': 'yes' })).toBe(4);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-2': 'yes', 'final-answer': 'yes' })).toBe(4);
  });

  it('requires a position and one matching reason for either grazing route', () => {
    const c = card('agsci-2026-hl-q16av');
    expect(c.answerVariants?.map(variant => variant.id)).toEqual(['no', 'yes']);
    for (const variant of c.answerVariants!) {
      const active = { ...c, rows: variant.rows };
      expect(marksClaimed(active, {}, { reason: [0, 1] })).toBe(3);
      expect(marksClaimed(active, { 'r-1': 'yes' })).toBe(3);
      expect(marksClaimed(active, { 'r-1': 'yes' }, { reason: [0] })).toBe(6);
    }
  });

  it('reveals one full health-plan guide and only the published 3(2) count', async () => {
    const c = card('agsci-2021-hl-q14civ'), row = c.rows[0];
    expect(c.rows).toHaveLength(1);
    expect(row.permittedMarks).toEqual([0, 2, 4, 6]);
    for (const marks of [0, 2, 4, 6]) expect(marksClaimed(c, { [row.id]: marks })).toBe(marks);
    for (const marks of [-1, 1, 3, 5, 7]) expect(marksClaimed(c, { [row.id]: marks })).toBe(0);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-2': 'yes', 'r-3': 'yes' })).toBe(0);
    show(c.id);
    expect(await screen.findAllByTestId('original-region')).toHaveLength(2);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    await waitFor(() => expect(screen.getAllByTestId('original-region')).toHaveLength(3));
    expect(screen.getAllByRole('region', { name: 'Health-plan recommendations and conditions — original print' })).toHaveLength(1);
    const group = screen.getByRole('group', { name: `Marks for ${row.verbatim}` });
    expect(within(group).getAllByRole('button').map(b => b.textContent)).toEqual(['0', '2', '4', '6']);
    fireEvent.click(within(group).getByRole('button', { name: `Award 4 marks for ${row.verbatim}` }));
    expect(screen.getByText(/You claimed 4 of 6 marks/)).toBeInTheDocument();
    expect(row.contextNote).toContain('require reference to the liver fluke life cycle');
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('/agricultural-science/2021/scheme/LC024ALP000EV.pdf'))).toBe(true);
  });
});
