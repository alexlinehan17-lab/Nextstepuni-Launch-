/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Area 7a: the direction, points and planning tools in the agreed look keep their behaviour.
 * Planner: tapping a block opens its next small step where you are.
 */
import React from 'react';
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';
import PlannerWorkbench, { plannerEntries } from '@/components/launchpad/PlannerWorkbench';
import FutureFinderPaper, { FUTURE_FINDER_ADVANCE_MS } from '@/components/FutureFinderPaper';
import { computeAnalysis } from '@/components/futureFinderAnalysis';
import type { FutureFinderRevampedState } from '@/hooks/useFutureFinderRevamped';
import type { StudentSubjectProfile } from '@/components/subjectData';
import { DAYS_OF_WEEK, type WeeklyTimetable } from '@/components/subjectData';

const ff = vi.hoisted(() => ({ persist: vi.fn() }));
vi.mock('@/hooks/useFutureFinderRevamped', () => ({ useFutureFinderRevamped: () => ({ saved: null, isLoaded: true, persist: ff.persist, reset: vi.fn() }) }));
const originalMatchMedia = window.matchMedia;
afterEach(() => { cleanup(); window.matchMedia = originalMatchMedia; });
beforeEach(() => localStorage.clear());

describe('Planner & Study', () => {
  const timetable: WeeklyTimetable = DAYS_OF_WEEK.map((day, index) => ({ day, blocks: index === 2 ? [{ subjectName: 'Geography', sessionType: 'practice', durationMinutes: 45 }, { subjectName: 'Mathematics', sessionType: 'practice', durationMinutes: 45 }] : [] }));
  const weekStart = new Date(2026, 10, 23);
  const props = () => ({ uid: 'student-a', timetable, subjects: ['Geography', 'Mathematics'], weekStart, weekOffset: 0, onWeekChange: vi.fn(), restDays: ['Sunday'], duration: 45, onSettings: vi.fn(), onPlanSettingsChange: vi.fn(), isComplete: () => false, isSkipped: () => false, onComplete: vi.fn(), onSkip: vi.fn(), onStudy: vi.fn(), schoolEvents: [], hints: {}, cues: {}, onCueSave: vi.fn(), explanation: <p>Why.</p> });

  test('on a phone, tapping a block opens its next small step over the week, and Study this block starts that block', async () => {
    const original = window.matchMedia;
    window.matchMedia = ((query: string) => ({ matches: false, media: query, addEventListener: () => {}, removeEventListener: () => {} })) as unknown as typeof window.matchMedia;
    try {
      const handlers = props(); const user = userEvent.setup();
      render(<PlannerWorkbench {...handlers} />);
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
      expect(screen.getByRole('heading', { level: 1, name: 'A little room for what’s next.' })).toBeInTheDocument();
      await user.click(screen.getByRole('button', { name: /Mathematics Practice/ }));
      const sheet = screen.getByRole('dialog', { name: 'Wednesday · Your next small step' });
      const step = within(sheet).getByRole('complementary', { name: 'Selected study block' });
      expect(within(step).getByRole('heading', { name: 'Mathematics' })).toBeInTheDocument();
      expect(within(step).getByText('Choose one question to work through')).toBeInTheDocument();
      await user.click(within(sheet).getByRole('button', { name: 'Study this block' }));
      expect(handlers.onStudy).toHaveBeenCalledWith(plannerEntries(timetable, weekStart)[1]);
    } finally { window.matchMedia = original; }
  });

  test('on a laptop the chosen block is marked in ink and its step sits beside the week, with the ⌘↵ shortcut', async () => {
    window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: () => {}, removeEventListener: () => {} })) as unknown as typeof window.matchMedia;
    const handlers = props(); const user = userEvent.setup();
    render(<PlannerWorkbench {...handlers} />);
    const maths = screen.getByRole('button', { name: /Mathematics Practice/ });
    await user.click(maths);
    expect(maths).toHaveAttribute('aria-pressed', 'true');
    expect(await within(screen.getByRole('complementary', { name: 'Selected study block' })).findByRole('heading', { name: 'Mathematics' })).toBeInTheDocument();
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', metaKey: true }));
    expect(handlers.onStudy).toHaveBeenCalledWith(plannerEntries(timetable, weekStart)[1]);
  });
});

describe('Future Finder', () => {
  const profile: StudentSubjectProfile = { subjects: [{ subjectName: 'Mathematics', level: 'higher', targetGrade: 'H1' }], examStartDate: '2027-06-09', restDays: [], createdAt: '', updatedAt: '' } as StudentSubjectProfile;
  test('an answer is marked and the next question follows by itself; no Continue; scoring is as before', () => {
    // Alex, 7 Dec 2026: "You shouldn't need to click continue every time there is a answer selected".
    vi.useFakeTimers();
    try {
      Element.prototype.scrollIntoView = vi.fn();
      ff.persist.mockClear();
      render(<FutureFinderPaper uid="student-a" profile={profile} />);
      fireEvent.click(screen.getByRole('radio', { name: 'Quick discovery' }));
      fireEvent.click(screen.getByRole('button', { name: 'Let’s explore' }));
      expect(screen.getByText('1 of 30')).toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /Continue/ })).not.toBeInTheDocument();
      const wait = () => act(() => { vi.advanceTimersByTime(FUTURE_FINDER_ADVANCE_MS); });
      // Keys 1-5 answer: the choice is marked at once and stays long enough to see, then the next question.
      fireEvent.keyDown(document.querySelector('.ff7-question-area')!, { key: '4' });
      expect(screen.getByRole('radio', { name: 'Like' })).toHaveAttribute('aria-checked', 'true');
      act(() => { vi.advanceTimersByTime(FUTURE_FINDER_ADVANCE_MS - 50); });
      expect(screen.getByText('1 of 30')).toBeInTheDocument();
      act(() => { vi.advanceTimersByTime(50); });
      expect(screen.getByText('2 of 30')).toBeInTheDocument();
      // Arrow keys only move the mark: a keyboard can look through the answers without moving on.
      const radios = () => within(document.querySelector('.ff7-answers') as HTMLElement).getAllByRole('radio');
      fireEvent.keyDown(radios()[0], { key: 'ArrowDown' });
      expect(radios()[1]).toHaveAttribute('aria-checked', 'true');
      wait();
      expect(screen.getByText('2 of 30')).toBeInTheDocument();
      // Changing the answer before it moves on: one move, not two (no question is skipped).
      fireEvent.click(radios()[2]);
      fireEvent.click(radios()[4]);
      wait();
      expect(screen.getByText('3 of 30')).toBeInTheDocument();
      for (let i = 3; i <= 42; i += 1) {
        fireEvent.click(radios()[1]);
        wait();
      }
      const saved = ff.persist.mock.calls.at(-1)?.[0] as FutureFinderRevampedState;
      expect(ff.persist).toHaveBeenCalledOnce();
      expect(Object.keys(saved.responses)).toHaveLength(30);
      expect(Object.keys(saved.valueResponses)).toHaveLength(12);
      expect(saved.responses).toMatchObject({ [Object.keys(saved.responses)[1]]: 5 });
      expect(saved.topMatches).toEqual(computeAnalysis(saved.responses, saved.valueResponses, 125, ['Mathematics']).shown.slice(0, 10).map(item => item.course.code));
      expect(screen.getByRole('heading', { name: /A few directions/ })).toBeInTheDocument();
    } finally {
      vi.useRealTimers();
    }
  });
});
