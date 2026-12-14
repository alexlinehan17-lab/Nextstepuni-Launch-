/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Points Passport, What if?: a tapped grade stays tapped. The debounced save rewrites the progress
 * record, which hands the simulator a new profile object with the same grades; that used to
 * re-initialise every subject and throw the tapped grade away about 1.5 s later. A profile whose
 * grades really changed still starts What if? again from the new grades, as before.
 */
import React from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, test, vi } from 'vitest';
import CAOPointsSimulator from '@/components/CAOPointsSimulator';
import type { Grade, StudentSubjectProfile } from '@/components/subjectData';
import { computeBestSixBreakdown } from '@/components/pointsScenarioStore';
import { DEMO_STUDENT_UID } from '@/data/devStudent';

const updateDemoProgress = vi.fn();
vi.mock('@/components/Toast', () => ({ useToast: () => ({ showToast: vi.fn() }) }));
vi.mock('@/contexts/ProgressContext', () => ({ useOptionalProgress: () => null, useProgress: () => ({ rawProgressDoc: {}, updateDemoProgress }) }));
vi.mock('@/contexts/InnovationDataContext', () => ({
  useInnovationData: () => ({
    mockResults: { isLoaded: true, mocks: [], addMockResult: vi.fn(), removeMockResult: vi.fn() },
    futureFinderPicks: [],
  }),
}));
afterEach(() => { cleanup(); vi.useRealTimers(); updateDemoProgress.mockClear(); });

const makeProfile = (biology: 'H5' | 'H4' = 'H5'): StudentSubjectProfile => ({
  subjects: [
    { subjectName: 'Mathematics', level: 'higher', currentGrade: 'H4', targetGrade: 'H2' },
    { subjectName: 'English', level: 'higher', currentGrade: 'H3', targetGrade: 'H2' },
    { subjectName: 'Irish', level: 'higher', currentGrade: 'H4', targetGrade: 'H3' },
    { subjectName: 'Geography', level: 'higher', currentGrade: 'H3', targetGrade: 'H2' },
    { subjectName: 'Accounting', level: 'higher', currentGrade: 'H3', targetGrade: 'H2' },
    { subjectName: 'French', level: 'ordinary', currentGrade: 'O2', targetGrade: 'O1' },
    { subjectName: 'Biology', level: 'higher', currentGrade: biology, targetGrade: 'H4' },
  ],
  examStartDate: '2027-06-09', restDays: [], createdAt: '2026-08-23T00:00:00.000Z', updatedAt: '2026-08-23T00:00:00.000Z',
} as StudentSubjectProfile);

const totalWith = (profile: StudentSubjectProfile, biology: Grade) => computeBestSixBreakdown(profile.subjects.map(s => ({
  subjectName: s.subjectName, grade: s.subjectName === 'Biology' ? biology : s.currentGrade!, level: s.level,
}))).total;
const pinned = () => document.querySelector('.pp7-wi .pp7-total')?.textContent;

describe('What if?: a tapped grade stays tapped', () => {
  test('the same grades coming back after the save keep the tapped grade and the total', () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
    const first = makeProfile();
    const { rerender } = render(<CAOPointsSimulator profile={first} uid={DEMO_STUDENT_UID} onOpenSettings={() => {}} passport initialTab="what-if" />);
    fireEvent.click(screen.getByRole('radio', { name: 'Biology H1' }));
    expect(pinned()).toBe(`${totalWith(first, 'H1')} / 625`);

    // The debounced save runs, and the progress record hands back a new object with the same grades.
    act(() => { vi.advanceTimersByTime(1500); });
    expect(updateDemoProgress).toHaveBeenCalled();
    rerender(<CAOPointsSimulator profile={structuredClone(first)} uid={DEMO_STUDENT_UID} onOpenSettings={() => {}} passport initialTab="what-if" />);

    expect(screen.getByRole('radio', { name: 'Biology H1' })).toHaveAttribute('aria-checked', 'true');
    expect(pinned()).toBe(`${totalWith(first, 'H1')} / 625`);
  });

  test('a profile whose grades changed still starts What if? from the new grades', () => {
    const { rerender } = render(<CAOPointsSimulator profile={makeProfile('H5')} uid={DEMO_STUDENT_UID} onOpenSettings={() => {}} passport initialTab="what-if" />);
    fireEvent.click(screen.getByRole('radio', { name: 'Biology H1' }));
    const changed = makeProfile('H4');
    rerender(<CAOPointsSimulator profile={changed} uid={DEMO_STUDENT_UID} onOpenSettings={() => {}} passport initialTab="what-if" />);
    expect(screen.getByRole('radio', { name: 'Biology H4' })).toHaveAttribute('aria-checked', 'true');
    expect(pinned()).toBe(`${totalWith(changed, 'H4')} / 625`);
  });
});
