import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { REVIEWED_CARDS } from '../components/MarkBank/cards/applied-maths/reviewed';
import type { AppliedMathematicsRubric, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const ids = [
  'am-2011-ol-2-i', 'am-2012-ol-2-i', 'am-2013-ol-2-i', 'am-2014-ol-2-i',
  'am-2015-ol-2-i-a', 'am-2015-ol-2-i-b', 'am-2015-ol-2-ii', 'am-2015-ol-2-iii', 'am-2015-ol-2-iv',
  'am-2016-ol-2-i', 'am-2017-ol-2-i', 'am-2018-ol-2-i', 'am-2019-ol-2-i',
  'am-2021-ol-2-a-i', 'am-2022-ol-2', 'am-2023-hl-1-a-i', 'am-2023-ol-1-a-i',
  'am-2024-hl-1-a', 'am-2024-ol-1-i', 'am-2025-hl-1-a-i', 'am-2025-ol-1-a',
];

describe('recovered Applied readers require explicit credit', () => {
  it.each(ids)('%s distinguishes untouched, zero, full credit and deductions', id => {
    const card = REVIEWED_CARDS.find(item => item.id === id) as SecRubricCard & { rubric: AppliedMathematicsRubric };
    expect(card).toBeDefined();
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Applied Maths" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const panel = screen.getByText('No credit selected yet.').closest('.mb-applied-scheme')! as HTMLElement;
    expect(within(panel).getByText('No credit selected yet.')).toBeInTheDocument();
    expect(within(panel).queryByText(/^Your mark:/)).not.toBeInTheDocument();
    expect(panel.querySelectorAll('.mb-applied-credit button[aria-pressed="true"]')).toHaveLength(0);
    for (const input of within(panel).getAllByRole('spinbutton')) expect(input).toBeDisabled();

    const first = card.rubric.allocations[0];
    const zero = within(panel).getByRole('button', { name: `Set ${first.label} to 0 marks` });
    fireEvent.click(zero);
    expect(zero).toHaveAttribute('aria-pressed', 'true');
    expect(within(panel).getByText(`Your mark: 0 / ${card.totalMarks}`)).toBeInTheDocument();
    const errors = within(panel).getByRole('spinbutton', { name: `${first.label} errors` });
    const slips = within(panel).getByRole('spinbutton', { name: `${first.label} slips` });
    expect(errors).toBeEnabled();
    expect(slips).toBeEnabled();

    for (const item of card.rubric.allocations) {
      fireEvent.click(within(panel).getByRole('button', { name: `Set ${item.label} to ${Math.max(...item.credit)} marks` }));
    }
    expect(within(panel).getByText(`Your mark: ${card.totalMarks} / ${card.totalMarks}`)).toBeInTheDocument();
    expect(zero).toHaveAttribute('aria-pressed', 'false');
    const maximum = Math.max(...first.credit);
    fireEvent.change(errors, { target: { value: '1' } });
    fireEvent.change(slips, { target: { value: '1' } });
    expect(within(panel).getByText(`Your mark: ${card.totalMarks - Math.min(maximum, 4)} / ${card.totalMarks}`)).toBeInTheDocument();
    fireEvent.change(errors, { target: { value: String(maximum) } });
    expect(within(panel).getByText(`Your mark: ${card.totalMarks - maximum} / ${card.totalMarks}`)).toBeInTheDocument();
    fireEvent.change(errors, { target: { value: '0' } });
    fireEvent.change(slips, { target: { value: '0' } });
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: id, grade: 'got', marksClaimed: card.totalMarks, marksAvailable: card.totalMarks });
  });
});
