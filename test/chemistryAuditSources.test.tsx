import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/chemistry/ordinary';
import type { SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/chemistry-strong-base.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = CARDS.find(c => c.id === evidence.cardId) as SecQuestionCard;

describe('Chemistry 2024 strong-base definitions are alternative complete routes', () => {
  it('preserves the published task and two three-mark units in each definition', () => {
    expect(card.questionText).toBe(evidence.authoredBefore.questionText);
    expect(card.totalMarks).toBe(6);
    expect(card.tariffModel).toEqual({ kind: 'fixed' });
    expect(card.topicId).toBe(evidence.authoredBefore.topicId);
    expect(card.rows.map(r => [r.verbatim, r.marks, r.route])).toEqual([
      ['good tendency to', 3, 'a'], ['accept H⁺', 3, 'a'],
      ['fully dissociates (in water)', 3, 'b'], ['to produce OH⁻', 3, 'b'],
    ]);
  });

  it('awards each complete definition once and cannot combine incompatible halves or stale claims', () => {
    const [a, b, c, d] = card.rows.map(r => r.id);
    expect(marksClaimed(card, {})).toBe(0);
    for (const id of [a, b, c, d]) expect(marksClaimed(card, { [id]: 'yes' })).toBe(3);
    expect(marksClaimed(card, { [a]: 'yes', [b]: 'yes' })).toBe(6);
    expect(marksClaimed(card, { [c]: 'yes', [d]: 'yes' })).toBe(6);
    expect(marksClaimed(card, { [a]: 'yes', [d]: 'yes' })).toBe(3);
    expect(marksClaimed(card, { [b]: 'yes', [c]: 'yes' })).toBe(3);
    expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
    expect(marksClaimed(card, Object.fromEntries(card.rows.map(r => [r.id, 'yes'])))).toBe(6);
  });

  it('locks the competing definition and records only the selected six-mark route', () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Chemistry" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByText('ORIGINAL MARKING GUIDANCE')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /good tendency to/ }));
    expect(screen.getByRole('button', { name: /to produce OH⁻/ })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Select all in Route B' }));
    expect(screen.getByRole('button', { name: /accept H⁺/ })).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByRole('button', { name: /to produce OH⁻/ })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 6, marksAvailable: 6 });
  });

  it('opens only the own question and reveals only its exact scheme region', async () => {
    expect(card.sourceMaterial?.regions).toEqual([evidence.regions[0].region]);
    expect(card.additionalSourceMaterials?.[0].regions).toEqual([evidence.regions[1].region]);
    render(<SessionScreen cards={[card]} subjectLabel="Chemistry" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL SOURCE/ }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent(JSON.stringify([evidence.regions[0].region]));
    fireEvent.click(screen.getByRole('button', { name: 'Close source text' }));
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').some(el => el.textContent === JSON.stringify([evidence.regions[1].region]))).toBe(true));
  });
});
