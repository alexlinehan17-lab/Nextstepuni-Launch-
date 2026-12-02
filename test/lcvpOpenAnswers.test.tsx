import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/lcvp/common';
import { isPointCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

describe('LCVP published example pools accept bounded other valid responses', () => {
  it.each([
    ['lcvp-2010-cl-b2ii', 'ways', [1, 1, 1]],
    ['lcvp-2016-cl-c4d', 'period-1', [2, 1]],
  ] as const)('retains the source allocation and cap for %s', (id, rowId, steps) => {
    const card = CARDS.find(candidate => candidate.id === id)!;
    if (!isPointCard(card)) throw new Error('Expected source-priced LCVP point card');
    const row = card.rows.find(candidate => candidate.id === rowId)!;
    expect(row.openList).toBe(true);
    expect(row.group?.claimMax).toBe(steps.length);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Link Modules"
      onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const picks: number[] = [];
    for (let index = 0; index < steps.length; index++) {
      picks.push(-index - 1);
      fireEvent.click(screen.getByRole('button', { name: `Other valid answer ${index + 1}` }));
      expect(marksClaimed(card, {}, { [rowId]: picks })).toBe(steps.slice(0, index + 1).reduce((a, b) => a + b, 0));
    }
    expect(screen.getByRole('button', { name: row.group!.options[0] })).toBeDisabled();
    expect(marksClaimed(card, {}, { [rowId]: [...picks, -999, 0, 0] })).toBe(card.totalMarks);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: id, grade: 'got', marksClaimed: card.totalMarks, marksAvailable: card.totalMarks });
  });
});
