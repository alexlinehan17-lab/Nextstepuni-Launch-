/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Italian answers priced in halves (it_rows.py): each half is its own row, and a
 * shorter answer the scheme prices is a step the student can place.
 */
import { describe, expect, test, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed } from '@/components/MarkBank/SessionScreen';
import { isPointCard, tariffReconciles, type SecCard, type SecQuestionCard } from '@/types/markBank';
import { CARDS as ITALIAN_HIGHER } from '@/components/MarkBank/cards/italian/higher';
import { CARDS as ITALIAN_ORDINARY } from '@/components/MarkBank/cards/italian/ordinary';

vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const byId = (id: string) => {
  const card = [...ITALIAN_HIGHER, ...ITALIAN_ORDINARY].find(candidate => candidate.id === id);
  if (!card || !isPointCard(card)) throw new Error(`no point card ${id}`);
  return card as SecQuestionCard;
};

test('matches each 2018 internet safety statement to its number once', () => {
  const rows = ['a', 'e'].flatMap(letter => byId(`it-2018-ol-b5-${letter}-match`).rows);
  expect(rows.map(row => row.verbatim.split(' — ')[1])).toEqual(['3', '1', '4', '2', '6', '8', '7', '5']);
  expect(rows.map(row => row.marks)).toEqual(Array(8).fill(2));
});

describe('an Italian answer priced in halves', () => {
  test('is two rows at the printed prices that still add up to the card', () => {
    const card = byId('it-2021-hl-b2b-1-a');
    expect(card.rows.map(row => [row.id, row.kind, row.verbatim, row.marks])).toEqual([
      ['r-1-1', 'point', 'Erano stati compagni', 1], ['r-1-2', 'point', 'di scuola', 4],
    ]);
    expect(tariffReconciles(card)).toBe(true);
    expect(marksClaimed(card, { 'r-1-2': 'yes' }, {})).toBe(4);
  });

  test('renders each half as its own claim', () => {
    const card = byId('it-2021-hl-b2b-1-a');
    render(<SessionScreen cards={[card as SecCard]} subjectLabel="Italian" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Erano stati compagni')).toBeInTheDocument();
    expect(screen.getByText('di scuola')).toBeInTheDocument();
  });

  test('a shorter answer the scheme prices is a step on the row, named in its note', () => {
    const card = byId('it-2022-ol-b1-3-b');
    const row = card.rows[0];
    expect([row.kind, row.verbatim, row.marks, row.permittedMarks]).toEqual(['criterion', 'Turin', 2, [0, 1, 2]]);
    expect(row.contextNote).toContain('“Italy” 1 mark');
    render(<SessionScreen cards={[card as SecCard]} subjectLabel="Italian" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const criterion = screen.getByRole('region', { name: 'Marking criterion 1' });
    fireEvent.click(within(criterion).getByRole('button', { name: 'Award 1 marks for Turin' }));
    expect(within(criterion).getByRole('button', { name: 'Award 1 marks for Turin' })).toHaveAttribute('aria-pressed', 'true');
    expect(within(criterion).getByText(/“Italy” 1 mark/)).toBeInTheDocument();
  });
});

describe('Italian grouped replies and shorter alternatives', () => {
  test('a shorter answer to the whole response scores once and cannot be added twice', () => {
    const card = byId('it-2023-hl-b2a-2-a');
    expect(card.rows).toHaveLength(1);
    expect(card.rows[0].permittedMarks).toEqual([0, 1, 2, 3, 5]);
    expect(card.rows[0].contextNote).toContain('“Operazione” 1 mark');
    expect(marksClaimed(card, { 'r-1-1': 1 }, {})).toBe(1);
    expect(marksClaimed(card, { 'r-1-1': 4 }, {})).toBe(0);
  });

  test('each age limit has its own partial credit', () => {
    const card = byId('it-2025-hl-lb3-4');
    expect(card.rows.map(r => r.permittedMarks)).toEqual([[0, 2, 3], [0, 2, 3]]);
    expect(card.rows[0].contextNote).toContain('Under/15 2m');
    expect(card.rows[1].contextNote).toBe('Over/60 2m');
    expect(marksClaimed(card, { 'r-1': 2, 'r-2': 3 }, {})).toBe(5);
  });

  test('the two activities and their reason share five marks', () => {
    const card = byId('it-2018-hl-a-2-a');
    expect(card.rows[0].group).toMatchObject({ claimMax: 2, perOption: 1 });
    expect(card.rows[0].group?.options).toHaveLength(4);
    expect(card.rows[1].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(tariffReconciles(card)).toBe(true);
  });

  test('the two names share one price and a detail about Venice cannot replace its people', () => {
    const names = byId('it-2020-hl-b2b-3-a');
    expect(names.rows[0].permittedMarks).toEqual([0, 3, 5]);
    const places = byId('it-2012-hl-lb3-4');
    expect(places.rows[0].group?.subsets?.[0]).toMatchObject({ claimMax: 2, options: [0, 1, 2, 3] });
    expect(places.rows[0].group?.perOptionSteps).toEqual([2, 2, 1]);
  });
});
