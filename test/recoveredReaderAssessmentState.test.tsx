import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { CARDS as HIGHER } from '../components/MarkBank/cards/construction-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/construction-studies/ordinary';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const ids = [
  'cons-2012-hl-q5-c', 'cons-2013-hl-q4-c', 'cons-2018-ol-q2-c',
  'cons-2011-hl-q3-b', 'cons-2011-hl-q3-complete',
  'cons-2012-hl-q5-complete', 'cons-2013-hl-q4-complete', 'cons-2018-ol-q2-complete',
];

// Integrates the criterion/parts state fix from audit commit 1a8cc940.
// Exercise the actual release cards: no default zero, explicit zero, full award.
describe('recovered Construction readers retain explicit assessment', () => {
  it.each(ids)('%s starts unselected and still awards the complete published total', id => {
    const card = [...HIGHER, ...ORDINARY].find(item => item.id === id)!;
    expect(card).toBeDefined();
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Construction Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.queryAllByText(/^0m of \d+m$/)).toHaveLength(0);
    const groups = screen.getAllByRole('group', { name: /^Marks for / });
    for (const group of groups) {
      expect(within(group).getAllByRole('button').every(button => button.getAttribute('aria-pressed') === 'false')).toBe(true);
    }
    const zero = within(groups[0]).getByRole('button', { name: /^Award 0 marks for / });
    fireEvent.click(zero);
    expect(zero).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: /^Select (?:full marks|all — I had them all)$/ }));
    expect(screen.queryAllByText(/^\d+m available$/)).toHaveLength(0);
    expect(zero).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: id, grade: 'got', marksClaimed: card.totalMarks, marksAvailable: card.totalMarks });
  });
});
