import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard, tariffReconciles } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (part: string) => {
  const found = CARDS.find(c => c.id === `clas-2010-ol-${part}`);
  if (!found || !isPointCard(found)) throw new Error(`Missing card ${part}`);
  return found;
};
const parts = ['t10iib', 't10iiia', 't10iiib', 't10iiid', 't10iva'];

describe('2010 Ordinary Roman tasks retain their own question and published awards', () => {
  it.each([['t10iib', 5], ['t10iiia', 5], ['t10iiib', 10]] as const)('%s remains one published point worth %s', (part, marks) => {
    const c = card(part);
    expect(c.rows).toHaveLength(1);
    expect(marksClaimed(c, {})).toBe(0);
    expect(marksClaimed(c, { answer: 'yes' })).toBe(marks);
    expect(c.rows[0].kind).toBe('point');
    expect(c.sourceMaterial!.regions).toHaveLength(2);
    expect(c.additionalSourceMaterials!.at(-1)!.regions).toHaveLength(2);
  });

  it('keeps the battle alternatives at only zero, eight or ten marks', () => {
    const c = card('t10iva');
    expect(c.rows[0].permittedMarks).toEqual([0, 8, 10]);
    expect(c.rows[0].contextNote).toBe('10 marks. Battle of Issus. Gaugamela 8 marks.');
    for (const value of [0, 8, 10]) expect(marksClaimed(c, { response: value })).toBe(value);
    for (const value of [-1, 1, 5, 7, 9, 11, 18]) expect(marksClaimed(c, { response: value })).toBe(0);
  });

  it('awards two distinct entertainment points five each, including valid other answers', () => {
    const c = card('t10iiid');
    expect(c.rows[0].openList).toBe(true);
    expect(c.rows[0].group!.options).toEqual(['Gladiatorial', 'animal fights.']);
    const pool = [0, 1, -1, -2];
    for (let mask = 0; mask < 16; mask++) {
      const selected = pool.filter((_, i) => mask & (1 << i));
      const expected = Math.min(selected.length, 2) * 5;
      expect(marksClaimed(c, {}, { entertainment: selected })).toBe(expected);
      expect(marksClaimed(c, {}, { entertainment: [...selected].reverse() })).toBe(expected);
    }
    expect(marksClaimed(c, {}, { entertainment: [0, 0, 0] })).toBe(5);
    expect(marksClaimed(c, {}, { entertainment: [999] })).toBe(0);
    expect(marksClaimed(c, {}, { entertainment: [0, -1, 999] })).toBe(10);
  });

  it('shows the complete shared-noun phrase above both selectors and keeps it through selection', async () => {
    const c = card('t10iiid'), onGrade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const fullPhrase = '10 marks. (5,5) Gladiatorial and animal fights.';
    await waitFor(() => expect(screen.getByText(fullPhrase, { exact: true })).toBeVisible());
    const gladiatorial = screen.getByRole('button', { name: 'Gladiatorial' });
    const animal = screen.getByRole('button', { name: 'animal fights.' });
    const other = screen.getByRole('button', { name: 'Other valid answer 1' });
    fireEvent.click(gladiatorial);
    expect(gladiatorial).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(other);
    expect(other).toHaveAttribute('aria-pressed', 'true');
    expect(animal).toBeDisabled();
    expect(screen.getByText(fullPhrase, { exact: true })).toBeVisible();
    fireEvent.click(gladiatorial);
    expect(animal).toBeEnabled();
    expect(onGrade).not.toHaveBeenCalled();
  });

  it.each(parts)('%s hides its own scheme until reveal and opens only the bound original regions', async part => {
    const c = card(part), source = c.additionalSourceMaterials!.at(-1)!;
    expect(tariffReconciles(c)).toBe(true);
    expect(source.documentKind).toBe('scheme');
    expect(source.pages).toEqual([18, 3]);
    expect(source.sourceFileid).toBe('LC008GLP000EV');
    expect(c.additionalSourceMaterials![0].attribution).toContain('M. Wheeler, Thames & Hudson.');
    const onGrade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(source.pages.map(page => JSON.stringify(source.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
    expect(onGrade).not.toHaveBeenCalled();
  });
});
