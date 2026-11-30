import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { REVIEWED_CARDS } from '../components/MarkBank/cards/applied-maths/reviewed';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: { p: number; r: number[] }[] }) =>
  <div data-testid="original-source-crop">{JSON.stringify(region)}</div> }));
afterEach(cleanup);

function show(id: string) {
  const card = REVIEWED_CARDS.find(candidate => candidate.id === id);
  if (!card || card.kind !== 'rubric') throw new Error(`Missing rubric card ${id}`);
  vi.mocked(vaultPdf).mockClear();
  render(<SessionScreen cards={[card]} subjectLabel="Applied Maths" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
  return card;
}

describe('Original Applied Maths audit examples', () => {
  it('opens the complete building-height setup before revealing any solution', async () => {
    show('am-2021-hl-1-a-i');
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent('Find the value of h.');
    fireEvent.click(screen.getByRole('button', { name: /Read Q1\(a\)\(i\) · question and context/ }));
    expect(await screen.findByTestId('original-source-crop')).toHaveTextContent('[{"p":2,"r":[0.05,0.061,0.96,0.35]}]');
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('2021/paper/LC020ALP000EV.pdf'))).toBe(true);
    expect(screen.queryByRole('button', { name: /Set Published step 1 to 5 marks/ })).toBeNull();
  });

  it('opens and enlarges the short impulse explanation while retaining the published five-mark award', async () => {
    show('am-2024-ol-7-vi');
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByRole('button', { name: 'Set Published step 1 to 5 marks' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Read Q7\(vi\)Official worked solution/ }));
    const reader = screen.getByRole('dialog');
    expect(await within(reader).findByTestId('original-source-crop')).toHaveTextContent('[{"p":12,"r":[0.05,0.515,0.96,0.575]}]');
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('2024/scheme/LC020GLP000EV.pdf'))).toBe(true);
    fireEvent.click(within(reader).getByRole('button', { name: 'Zoom in' }));
    expect(within(reader).getByText('125%')).toBeInTheDocument();
  });

  it('preserves both vector arrows and the two-page original displacement solution', async () => {
    const card = show('am-2019-ol-3-iii');
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent('i⃗ and j⃗');
    if (card.rubric.system !== 'applied-mathematics') throw new Error('Wrong rubric');
    expect(card.rubric.solution.pages).toEqual([6, 7]);
    expect(card.rubric.allocations.map(item => item.credit)).toEqual([[0, 2, 5], [0, 2, 5]]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /Read Q3\(iii\)Official worked solution/ }));
    const reader = screen.getByRole('dialog');
    expect((await within(reader).findAllByTestId('original-source-crop')).map(node => node.textContent)).toEqual([
      '[{"p":6,"r":[0.05,0.7,0.96,0.751]}]', '[{"p":7,"r":[0.05,0.078,0.96,0.13]}]',
    ]);
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('2019/scheme/LC020GLP000EV.pdf'))).toBe(true);
  });
});
