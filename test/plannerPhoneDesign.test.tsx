/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The planner's week beside its next small step is a laptop layout. An iPad (a phone-design device,
 * hooks/useMobileAppDesign.ts) is 768 wide or more beside the side menu, yet draws the phone's week with the
 * step in its sheet: the side-by-side week was crushed into an iPad's column (simulator, 3 Dec 2026).
 */
import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import PlannerWorkbench from '@/components/launchpad/PlannerWorkbench';
import { DAYS_OF_WEEK, type WeeklyTimetable } from '@/components/subjectData';

const timetable: WeeklyTimetable = DAYS_OF_WEEK.map((day, index) => ({ day, blocks: index === 0 ? [{ subjectName: 'Irish', sessionType: 'revision', durationMinutes: 45 }] : [] }));
const props = () => ({ uid: 'student-a', timetable, subjects: ['Irish'], weekStart: new Date(2026, 8, 28), weekOffset: 0, onWeekChange: vi.fn(), restDays: ['Sunday'], duration: 45, onSettings: vi.fn(), onPlanSettingsChange: vi.fn(), isComplete: () => false, isSkipped: () => false, onComplete: vi.fn(), onSkip: vi.fn(), onStudy: vi.fn(), schoolEvents: [], hints: {}, cues: {}, onCueSave: vi.fn(), explanation: <p>The real allocation.</p> });
/** A window 768 wide or more, as an iPad held upright is. */
const wideWindow = (query: string) => ({ matches: /min-width:\s*768px/.test(query), media: query, onchange: null, addEventListener: () => {}, removeEventListener: () => {}, addListener: () => {}, removeListener: () => {}, dispatchEvent: () => false });

beforeEach(() => {
  localStorage.clear();
  vi.spyOn(window, 'matchMedia').mockImplementation(wideWindow as unknown as typeof window.matchMedia);
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

test('a laptop 768 wide or more sets the step beside the week', () => {
  render(<PlannerWorkbench {...props()} />);
  fireEvent.click(screen.getByRole('button', { name: /Irish Revision/ }));
  expect(screen.getByRole('complementary', { name: 'Selected study block' })).toBeInTheDocument();
  expect(screen.queryByRole('dialog')).toBeNull();
});

test('an iPad at the same width draws the phone week: the step rises in its sheet', () => {
  vi.spyOn(navigator, 'userAgent', 'get').mockReturnValue('Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X)');
  render(<PlannerWorkbench {...props()} />);
  expect(screen.queryByRole('complementary', { name: 'Selected study block' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: /Irish Revision/ }));
  expect(screen.getByRole('dialog')).toBeInTheDocument();
});
