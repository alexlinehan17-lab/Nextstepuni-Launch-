/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Points Passport's Mock Tracker with many mocks (Alex, 29 Nov 2026: "Yes" to the picture): fixed-width
 * columns in a strip that slides sideways and opens on the newest mocks and Now; a recorded mock's date
 * reads as the picture showed it ("2026-11-27"). The totals and the bars' heights are worked out as before.
 */
import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, test, vi } from 'vitest';
import PointsPassport from '@/components/PointsPassport';
import type { StudentSubjectProfile } from '@/components/subjectData';
import { DEMO_STUDENT_UID } from '@/data/devStudent';
import { askToRecordExam, recordExamAsked } from '@/utils/recordExamAsk';

const LABELS = ['Baseline papers', 'Autumn checkpoint', 'Term assessment', 'Winter papers', 'January checkpoint', 'Spring papers', 'Timed paper set', 'Weekly assessment', 'Latest practice mock'];
const mocks = LABELS.map((label, i) => ({
  id: `m${i}`, label, date: `2026-11-${String(10 + i * 2).padStart(2, '0')}`, totalPoints: 338 + i * 21,
  entries: [{ subjectName: 'English', grade: 'H3', level: 'higher' }],
})).reverse(); // newest first, as the store keeps them

vi.mock('@/components/Toast', () => ({ useToast: () => ({ showToast: vi.fn() }) }));
vi.mock('@/contexts/ProgressContext', () => ({ useOptionalProgress: () => null, useProgress: () => ({ rawProgressDoc: {}, updateDemoProgress: vi.fn() }) }));
vi.mock('@/contexts/InnovationDataContext', () => ({
  useInnovationData: () => ({
    mockResults: { isLoaded: true, mocks, addMockResult: vi.fn(), removeMockResult: vi.fn() },
    futureFinderPicks: [],
  }),
}));
afterEach(cleanup);

const profile = {
  subjects: [{ subjectName: 'English', level: 'higher', currentGrade: 'H3', targetGrade: 'H2' }],
  examStartDate: '2027-06-09', restDays: [], createdAt: '2026-08-23T00:00:00.000Z', updatedAt: '2026-08-23T00:00:00.000Z',
} as unknown as StudentSubjectProfile;

describe('Mock Tracker with many mocks', () => {
  test('nine mocks are ten fixed-width columns in a strip that slides, oldest to newest, then Now', async () => {
    render(<PointsPassport uid={DEMO_STUDENT_UID} profile={profile} />);
    fireEvent.click(screen.getByRole('button', { name: /Points Passport sections/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Mock Tracker' }));
    const strip = await screen.findByLabelText('Points trajectory', { selector: '.pp7-slide' });
    expect(strip).toHaveAttribute('tabindex', '0');
    const columns = strip.querySelectorAll('.pp7-col');
    expect(columns).toHaveLength(10);
    expect([...columns].map(c => c.querySelector('.pp7-col-label')?.textContent)).toEqual([...LABELS, 'Now']);
    expect(columns[0].querySelector('.t-readout')?.textContent).toBe('338');
    expect(columns[8].querySelector('.pp7-delta')?.textContent).toBe('+21');
  });

  test('a recorded mock\'s date is written as in the picture he said yes to ("2026-11-26")', async () => {
    render(<PointsPassport uid={DEMO_STUDENT_UID} profile={profile} />);
    fireEvent.click(screen.getByRole('button', { name: /Points Passport sections/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Mock Tracker' }));
    const recorded = await screen.findByRole('region', { name: 'Recorded mocks' });
    // The short form ("26 Nov") was Claude's change at the build and waits for his yes (MOCK_DATES_SHORT).
    expect(within(recorded).getByText('2026-11-26')).toBeInTheDocument();
    expect(within(recorded).queryByText('26 Nov')).toBeNull();
  });
});

// My Progress's "Add an exam result" (Alex, 2 Dec 2026: "That button does not currently bring studnts to a page
// also where thye can add their mock grades."). It opened Points Passport's first screen; now it opens the Mock
// Tracker with the form ready, every subject on the grade the student holds.
describe('Points Passport opened to record an exam', () => {
  test('it opens on the Mock Tracker with the form for the grades, and the ask is used once', async () => {
    askToRecordExam();
    const first = render(<PointsPassport uid={DEMO_STUDENT_UID} profile={profile} />);
    expect(screen.getByRole('button', { name: /Points Passport sections/ })).toHaveTextContent('Mock Tracker');
    expect(await screen.findByRole('heading', { name: 'Record exam results' })).toBeInTheDocument();
    expect(screen.getByRole('group', { name: 'Exam name' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Save mock' })).toBeInTheDocument();
    expect(document.getElementById('pp7-record-form')).not.toBeNull();
    expect(recordExamAsked()).toBe(false);
    first.unmount();
    // Opened the ordinary way afterwards, it starts where it always did.
    render(<PointsPassport uid={DEMO_STUDENT_UID} profile={profile} />);
    expect(screen.getByRole('button', { name: /Points Passport sections/ })).not.toHaveTextContent('Mock Tracker');
    expect(screen.queryByRole('heading', { name: 'Record exam results' })).toBeNull();
  });
});
