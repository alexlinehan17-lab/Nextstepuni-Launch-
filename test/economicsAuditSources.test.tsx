import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/economics/ordinary';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/economics-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) =>
  <div data-testid="original-question-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const c = CARDS.find(c => c.id === id);
  if (!c || c.kind !== 'question') throw new Error(`Missing Economics card ${id}`);
  return c;
};
const show = (id: string) => render(<SessionScreen cards={[card(id)]} subjectLabel="Economics" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('Economics audit source tasks', () => {
  it.each(evidence.cards)('$cardId opens only its inspected question region', async item => {
    const c = card(item.cardId);
    show(c.id);
    expect(c.sourceMaterial?.pages).toEqual(item.bindingAfter.pages);
    expect(c.sourceMaterial?.regions).toEqual(item.bindingAfter.regions);
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`Read ${c.sourceMaterial!.label}`, 'i') }));
    const dialog = screen.getByRole('dialog');
    expect(await within(dialog).findByTestId('original-question-region')).toHaveTextContent(JSON.stringify(item.bindingAfter.regions));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`/economics/${c.year}/paper/LC034GLP000EV.pdf`))).toBe(true);
    expect(within(dialog).getByRole('button', { name: 'Previous source page' })).toBeDisabled();
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
  });

  it('restores three semantic blanks and all five word-bank choices before reveal', () => {
    const c = card('econ-2018-ol-sa-q9');
    show(c.id);
    const prompt = screen.getByTestId('mark-bank-question-text');
    expect(prompt.textContent?.match(/_{3,}/g)).toHaveLength(3);
    expect(prompt).toHaveTextContent('Utility · Price · Quantity · Scarce resources · Opportunity Cost');
    expect(prompt).toHaveTextContent('their use has an __________. Such goods command a __________');
    expect(screen.queryByText(/The three terms in order/)).not.toBeInTheDocument();
    expect(marksClaimed(c, {}, { 'r-1': [2] })).toBe(9);
    expect(marksClaimed(c, {}, { 'r-1': [2, 0] })).toBe(13);
    expect(marksClaimed(c, {}, { 'r-1': [2, 0, 1] })).toBe(17);
  });

  it('separates both scenarios and all three required actions without dropping words', () => {
    const c = card('econ-2011-ol-sb-q2-b');
    expect(c.stem?.split('\n\n')).toHaveLength(3);
    expect(c.questionText.split('\n\n')).toHaveLength(4);
    show(c.id);
    expect(screen.getByTestId('mark-bank-question-text').textContent?.replace(/\s/g, '')).toBe(c.questionText.replace(/\s/g, ''));
    expect(screen.getByText(/an unexpected heavy rainfall occurs during the Oxegen Music Festival/)).toBeInTheDocument();
    expect(screen.getByText(/breakdown of the main supply truck delivering umbrellas/)).toBeInTheDocument();
  });

  it('allows only the published 0/2/4 explanation steps and retains saved full-row claims', () => {
    const c = card('econ-2011-ol-sb-q2-b');
    show(c.id);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    for (const row of c.rows.filter(row => row.id.endsWith('-why'))) {
      const group = screen.getByRole('group', { name: `Marks for ${row.verbatim}` });
      expect(within(group).getAllByRole('button').map(button => button.textContent)).toEqual(['0', '2', '4']);
      fireEvent.click(within(group).getByRole('button', { name: `Award 2 marks for ${row.verbatim}` }));
      expect(within(group).getByRole('button', { name: `Award 2 marks for ${row.verbatim}` })).toHaveAttribute('aria-pressed', 'true');
      expect(marksClaimed(c, { [row.id]: 2 })).toBe(2);
      expect(marksClaimed(c, { [row.id]: 'yes' })).toBe(4);
      for (const invalid of [1, 3, 5]) expect(marksClaimed(c, { [row.id]: invalid })).toBe(0);
    }
    fireEvent.click(screen.getByRole('button', { name: /Select all — I had them all/ }));
    for (const row of c.rows.filter(row => row.id.endsWith('-why'))) {
      expect(screen.getByRole('button', { name: `Award 4 marks for ${row.verbatim}` })).toHaveAttribute('aria-pressed', 'true');
    }
  });

  it.each(evidence.cards)('$cardId keeps its identity, total and full-award scoring', item => {
    const c = card(item.cardId);
    expect([c.questionRef, c.totalMarks, c.rows.map(row => row.id)]).toEqual([item.before.questionRef, item.before.totalMarks, item.before.rows.map(row => row.id)]);
    const { claims, picks } = selectAllClaims(c);
    expect(marksClaimed(c, claims, picks)).toBe(c.totalMarks);
  });
});
