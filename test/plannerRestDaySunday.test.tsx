import React from 'react';
import { afterEach, expect, test, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import SpacedRepetitionTimetable from '@/components/SpacedRepetitionTimetable';
import type { StudentSubjectProfile } from '@/components/subjectData';

// The Planner on each day of one fixed week. It used to open on the week containing today on every day;
// a plan only places blocks from today on, so on a Sunday that is a rest day that week was empty ("No study
// blocks planned this week.", every subject at 0m) and test/plannerIntegration, which uses the real clock,
// failed every Sunday. Queries here are by role and text only, so the same file holds on any Planner layout.

vi.mock('@/contexts/AuthContext', () => ({ useAuth: () => ({ user: { curriculumLevel:'senior', yearGroup:'6th' } }) }));
vi.mock('@/contexts/ProgressContext', () => ({ useOptionalProgress: () => ({ rawProgressDoc:{} }) }));
vi.mock('@/contexts/InnovationDataContext', () => ({ useInnovationData: () => ({ topicMastery: { mastery:{} } }) }));
vi.mock('firebase/firestore', () => ({doc: vi.fn(), getDoc: vi.fn(async () => ({data: () => ({})}))}));
vi.mock('@/hooks/usePlanCues', () => ({ usePlanCues: () => ({ cues:{}, setCue:vi.fn() }) }));

const profile: StudentSubjectProfile = { subjects:[{subjectName:'Geography',level:'higher',currentGrade:'H4',targetGrade:'H2'},{subjectName:'Irish',level:'higher',currentGrade:'H4',targetGrade:'H2'}], examStartDate:'2027-06-09',restDays:['Sunday'],defaultBlockDuration:45,createdAt:'2026-09-01',updatedAt:'2026-09-01' };
const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const BLOCK = /(Geography|Irish) (Practice|Revision|New learning)/;
// The week's dates are the Planner's heading: "23 Nov — 29 Nov" or "23 Nov to 29 Nov".
const weekHeading = (from: string, to: string) => new RegExp(`^${from} (—|to) ${to}$`);
const at = (dayIndex: number) => vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 10, 23 + dayIndex, 12) });

afterEach(() => { cleanup(); vi.useRealTimers(); });

test('on every day of the week the Planner opens on a week with the student\'s blocks', () => {
  // Monday 23 to Sunday 29 November 2026; the student rests on Sundays. On that Sunday the week ahead is
  // the coming one (30 Nov to 6 Dec); every other day opens on the week containing today.
  DAYS.forEach((day, index) => {
    at(index);
    const { unmount } = render(<SpacedRepetitionTimetable profile={profile} uid={`planner-rest-day-${day}`} onOpenSettings={vi.fn()} />);
    const heading = day === 'Sunday' ? weekHeading('30 Nov', '6 Dec') : weekHeading('23 Nov', '29 Nov');
    expect(screen.getByRole('heading', { name: heading }), day).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: BLOCK }).length, day).toBeGreaterThan(0);
    expect(screen.queryByText('No study blocks planned this week.'), day).not.toBeInTheDocument();
    unmount();
    vi.useRealTimers();
  });
});

test('a student who studies on Sundays still opens on the week containing that Sunday', () => {
  at(6);
  render(<SpacedRepetitionTimetable profile={{ ...profile, restDays: ['Saturday'] }} uid="planner-studies-sunday" onOpenSettings={vi.fn()} />);
  expect(screen.getByRole('heading', { name: weekHeading('23 Nov', '29 Nov') })).toBeInTheDocument();
});
