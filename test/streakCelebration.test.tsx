/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The streak celebration (area 15, 2 Dec 2026). It had been missed by the rebuild and still wore the old look (an
 * orange stripe, a tinted pill with a flame, a serif headline, orange flame tiles, an orange button). It moves onto
 * the shared Sheet as the milestone celebration Alex approved on 29 Nov 2026 is built. It had no test of its own; this
 * one pins what it does today (its words, its number, this week's kept days, "Keep going" dismisses it, the dimmed
 * page dismisses it, nothing shows while it is closed) and the look it now has.
 */
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import StreakCelebration from '../components/StreakCelebration';
import { LoadingCrewProvider } from '../contexts/LoadingCrewContext';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const WEEK = [true, true, true, false, false, false, false];
const open = (props: Partial<React.ComponentProps<typeof StreakCelebration>> = {}) => {
  const onDismiss = vi.fn();
  render(<StreakCelebration streakCount={3} isOpen onDismiss={onDismiss} weekDays={WEEK} {...props} />);
  return onDismiss;
};

describe('the streak celebration', () => {
  it('says what it said, on the shared sheet with its handle and no header', () => {
    open();
    const sheet = screen.getByRole('dialog', { name: '3-day streak' });
    expect(sheet.classList.contains('ui-sheet')).toBe(true);
    expect(sheet.querySelector('.ui-sheet-grab')).not.toBeNull();
    expect(sheet.querySelector('.ui-sheet-head')).toBeNull();
    expect(screen.getByText('Streak milestone')).toHaveClass('t-label');
    expect(screen.getByRole('heading', { level: 2 })).toHaveTextContent('3 days, one line of effort.');
    expect(screen.getByText("Three days in. You're building something.")).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Keep going' })).toHaveClass('ui-btn--main');
  });

  it('keeps its own line for a count it has no message for', () => {
    open({ streakCount: 4 });
    expect(screen.getByText('4 days. Keep the momentum going.')).toBeInTheDocument();
  });

  it('marks this week\'s kept days as done (a green disc with a tick), the rest as rings, Monday to Sunday', () => {
    open({ weekDays: [true, false, true, false, false, false, true] });
    const days = [...document.querySelectorAll('.streak-cele-day')];
    expect(days.map(day => day.textContent)).toEqual(['M', 'T', 'W', 'T', 'F', 'S', 'S']);
    expect(days.map(day => day.hasAttribute('data-kept'))).toEqual([true, false, true, false, false, false, true]);
    expect(days.filter(day => day.querySelector('.streak-cele-mark svg')).length).toBe(3);
  });

  it('is the student\'s own Star Crew character, bare, chosen from their avatar', () => {
    open({ avatar: 'star-crew:maker' });
    const img = document.querySelector('.streak-cele-crew img') as HTMLImageElement | null;
    expect(img?.getAttribute('src') ?? '').toContain('07-maker');
  });

  it('takes the character from the loading screen\'s choice when no avatar is passed', () => {
    render(<LoadingCrewProvider avatar="star-crew:maker" transitionKey="t"><StreakCelebration streakCount={7} isOpen onDismiss={vi.fn()} weekDays={WEEK} /></LoadingCrewProvider>);
    const img = document.querySelector('.streak-cele-crew img') as HTMLImageElement | null;
    expect(img?.getAttribute('src') ?? '').toContain('07-maker');
  });

  it('is dismissed by Keep going, by the dimmed page and by Escape', () => {
    const onDismiss = open();
    fireEvent.click(screen.getByRole('button', { name: 'Keep going' }));
    expect(onDismiss).toHaveBeenCalledTimes(1);
    fireEvent.click(document.querySelector('.ui-scrim')!);
    expect(onDismiss).toHaveBeenCalledTimes(2);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onDismiss).toHaveBeenCalledTimes(3);
  });

  it('shows nothing while it is closed', () => {
    open({ isOpen: false });
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(screen.queryByText('Keep going')).toBeNull();
  });

  it('wears none of the old look: no orange fill, no serif, no flame, no pill', () => {
    open();
    const sheet = screen.getByRole('dialog', { name: '3-day streak' });
    const html = sheet.outerHTML;
    expect(html).not.toMatch(/bg-accent|font-serif|lucide-flame|shadow-\[|#FFF0E7|#A53E0C/i);
  });
});
