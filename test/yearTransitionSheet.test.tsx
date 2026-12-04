/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The year change (YearTransitionFlow) on the shared Sheet (area 15, 2 Dec 2026). It was a centred card with an
 * orange icon tile, a serif headline, an X at the top right and orange buttons with hard shadows. Its own choices are
 * its way out ("Not yet"), so there is no X as well. What each choice writes is unchanged: the same handler with the
 * same argument, once, and the sheet closes after it.
 */
import React from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { YearTransitionFlow } from '../components/YearTransitionFlow';

afterEach(() => cleanup());

const props = () => ({ onClose: vi.fn(), onConfirmBump: vi.fn().mockResolvedValue(undefined), onConfirmJCtoSenior: vi.fn().mockResolvedValue(undefined), onConfirmGraduate: vi.fn().mockResolvedValue(undefined) });

describe('the year change', () => {
  it('6th Year: Mark as graduated? with Not yet as the main button and no X', async () => {
    const p = props();
    render(<YearTransitionFlow isOpen currentYearGroup={'6th' as never} {...p} />);
    const sheet = screen.getByRole('dialog', { name: 'Mark as graduated?' });
    expect(sheet).toHaveClass('ui-sheet');
    expect(screen.queryByRole('button', { name: 'Close' })).toBeNull();
    expect(screen.getByRole('button', { name: 'Not yet' })).toHaveClass('ui-btn--main');
    expect(sheet.outerHTML).not.toMatch(/font-serif|shadow-\[|bg-accent/);
    fireEvent.click(screen.getByRole('button', { name: 'Not yet' }));
    expect(p.onClose).toHaveBeenCalledTimes(1);
    expect(p.onConfirmGraduate).not.toHaveBeenCalled();
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Yes, exams are done' })); });
    expect(p.onConfirmGraduate).toHaveBeenCalledTimes(1);
    expect(p.onClose).toHaveBeenCalledTimes(2);
  });

  it('a quiet bump confirms the next year once', async () => {
    const p = props();
    render(<YearTransitionFlow isOpen currentYearGroup={'5th' as never} {...p} />);
    expect(screen.getByRole('dialog', { name: /Moving up to/ })).toBeInTheDocument();
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /Yes, I'm in/ })); });
    expect(p.onConfirmBump).toHaveBeenCalledTimes(1);
    expect(p.onConfirmBump).toHaveBeenCalledWith('6th');
  });

  it('3rd Year picks Transition Year or 5th Year', async () => {
    const p = props();
    render(<YearTransitionFlow isOpen currentYearGroup={'3rd' as never} {...p} />);
    expect(screen.getByRole('dialog', { name: 'Starting Senior Cycle' })).toBeInTheDocument();
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /Straight to 5th Year/ })); });
    expect(p.onConfirmJCtoSenior).toHaveBeenCalledWith('5th');
  });

  it('Escape closes it', () => {
    const p = props();
    render(<YearTransitionFlow isOpen currentYearGroup={'6th' as never} {...p} />);
    fireEvent.keyDown(window, { key: 'Escape' });
    expect(p.onClose).toHaveBeenCalledTimes(1);
  });
});
