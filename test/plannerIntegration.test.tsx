import React from 'react';
import { afterEach, expect, test, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen, within, waitFor } from '@testing-library/react';
import SpacedRepetitionTimetable from '@/components/SpacedRepetitionTimetable';
import { DEMO_STUDENT_UID } from '@/data/devStudent';
import type { StudentSubjectProfile } from '@/components/subjectData';
import { readStudyPlan } from '../services/studyPlanStore';
import { addDays, dateKey, mondayOf } from '../services/studyPlanEngine';

vi.mock('@/contexts/AuthContext', () => ({ useAuth: () => ({ user: { curriculumLevel:'senior', yearGroup:'6th' } }) }));
vi.mock('@/contexts/ProgressContext', () => ({ useOptionalProgress: () => ({ rawProgressDoc:{} }) }));
vi.mock('@/contexts/InnovationDataContext', () => ({ useInnovationData: () => ({ topicMastery: { mastery:{} } }) }));
vi.mock('firebase/firestore', () => ({doc: vi.fn(), getDoc: vi.fn(async () => ({data: () => ({})}))}));
vi.mock('@/hooks/usePlanCues', () => ({ usePlanCues: () => ({ cues:{}, setCue:vi.fn() }) }));
const profile: StudentSubjectProfile = { subjects:[{subjectName:'Geography',level:'higher',currentGrade:'H4',targetGrade:'H2'},{subjectName:'Irish',level:'higher',currentGrade:'H4',targetGrade:'H2'}], examStartDate:'2027-06-09',restDays:['Sunday'],defaultBlockDuration:45,createdAt:'2026-09-01',updatedAt:'2026-09-01' };
afterEach(cleanup);
test('the real planner profile and algorithm feed the ledger and Study Room handoff', () => {
  const onStudyNow = vi.fn();
  render(<SpacedRepetitionTimetable profile={profile} uid={DEMO_STUDENT_UID} onOpenSettings={vi.fn()} onStudyNow={onStudyNow} />);
  // Area 7a: the Planner on shared parts (pl7-); on a phone a tapped block's step rises in a sheet.
  const ledger = screen.getByText('The balance of your week').closest('.pl7-workload') as HTMLElement;
  expect(within(ledger).getByText('Geography')).toBeInTheDocument();
  expect(within(ledger).getByText('Irish')).toBeInTheDocument();
  for (const duration of ledger.querySelectorAll('.pl7-ledger-time')) expect(duration.textContent).not.toBe('0m');
  fireEvent.click(screen.getAllByRole('button', { name: /(Geography|Irish) (Practice|Revision|New learning)/ })[0]);
  expect(screen.getByRole('button', { name:'Study this block' })).toBeEnabled();
  fireEvent.click(screen.getByRole('button', { name:'Study this block' }));
  expect(onStudyNow).toHaveBeenCalledWith(expect.objectContaining({ subject:expect.stringMatching(/Geography|Irish/),durationMinutes:expect.any(Number),dateKey:expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/),blockId:expect.any(String) }));
});

test('a fresh profile uses the existing planner and settings without an availability questionnaire', () => {
  const onSettings = vi.fn();
  const { container } = render(<SpacedRepetitionTimetable profile={profile} uid="original-planner-cold-start" onOpenSettings={vi.fn()} onPlanSettingsChange={onSettings} />);
  expect(container.querySelector('.pl7-planner .pl7-days')).not.toBeNull();
  expect(screen.getByText('The balance of your week')).toBeInTheDocument();
  expect(screen.queryByText('Make room for your real week.')).not.toBeInTheDocument();
  expect(readStudyPlan('original-planner-cold-start')!.plan.tasks.length).toBeGreaterThan(0);
  fireEvent.click(screen.getByRole('button', { name: 'Plan settings' }));
  const dialog = screen.getByRole('dialog');
  expect(within(dialog).getByText('Make room for your week.')).toBeInTheDocument();
  fireEvent.change(within(dialog).getByLabelText('Minutes per block'), { target: { value: '90' } });
  fireEvent.click(within(dialog).getByRole('button', { name: 'Save' }));
  expect(onSettings).toHaveBeenCalledWith(['Sunday'], 90);
});

test('Already studied logs the block in the log sheet, then marks it done; Undo un-marks it', async () => {
  // Midday, so the log's offered start (ending about now) is always today. Only the clock is faked.
  vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 10, 25, 12) });
  try {
    const onToggleCompletion = vi.fn();
    render(<SpacedRepetitionTimetable profile={profile} uid="original-planner-completion" onOpenSettings={vi.fn()} onToggleCompletion={onToggleCompletion} />);
    fireEvent.click(screen.getAllByRole('button', { name: /(Geography|Irish) (Practice|Revision|New learning)/ })[0]);
    fireEvent.click(screen.getByRole('button', { name: 'Already studied' }));
    // The sheet opens filled in from the block; nothing is marked until the log is written.
    const sheet = await screen.findByRole('dialog', { name: 'Log a session' });
    expect(onToggleCompletion).not.toHaveBeenCalled();
    fireEvent.click(within(sheet).getByRole('button', { name: /^Log \d+ minutes$/ }));
    fireEvent.click(within(sheet).getByRole('button', { name: 'Back to Planner' }));
    const [date, id, done] = onToggleCompletion.mock.calls[0];
    expect(done).toBe(true);
    expect(readStudyPlan('original-planner-completion')!.plan.tasks.find(task => task.id === id)).toMatchObject({date, status: 'completed'});
    await act(async () => { await new Promise(resolve => setTimeout(resolve, 400)); });
    fireEvent.click(await screen.findByRole('button', { name: 'Undo' }));
    expect(readStudyPlan('original-planner-completion')!.plan.tasks.find(task => task.id === id)?.status).toBe('planned');
    expect(onToggleCompletion).toHaveBeenLastCalledWith(date, id, false);
  } finally {
    vi.useRealTimers();
  }
});

test('existing week navigation can launch a task beyond the stored fortnight', async () => {
  const onStudyNow = vi.fn();
  render(<SpacedRepetitionTimetable profile={profile} uid="original-planner-future" onOpenSettings={vi.fn()} onStudyNow={onStudyNow} />);
  fireEvent.click(screen.getByRole('button', { name: 'Next timetable week' }));
  fireEvent.click(screen.getByRole('button', { name: 'Next timetable week' }));
  fireEvent.click(screen.getAllByRole('button', { name: /Irish Practice/ })[0]);
  await waitFor(() => expect(within(screen.getByRole('complementary', {name: 'Selected study block'})).getByText('Irish')).toBeInTheDocument());
  fireEvent.click(screen.getByRole('button', { name: 'Study this block' }));
  const launched = onStudyNow.mock.calls[0][0];
  expect(launched.dateKey >= addDays(mondayOf(dateKey(new Date())), 14)).toBe(true);
  expect(readStudyPlan('original-planner-future')!.plan.tasks.find(task => task.id === launched.blockId)).toMatchObject({date: launched.dateKey, locked: true});
});

test('on every day of the week the Planner opens on a week with the student\'s blocks', () => {
  // Monday 23 to Sunday 29 November 2026; the student rests on Sundays. A plan only places blocks from
  // today on, so on that Sunday the week ahead is the coming one (30 Nov to 6 Dec); every other day opens
  // on the week containing today.
  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  try {
    days.forEach((day, index) => {
      vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 10, 23 + index, 12) });
      const { container, unmount } = render(<SpacedRepetitionTimetable profile={profile} uid={`planner-on-${day}`} onOpenSettings={vi.fn()} />);
      expect(container.querySelector('.pl7-weekdates')?.textContent, day).toBe(day === 'Sunday' ? '30 Nov to 6 Dec' : '23 Nov to 29 Nov');
      expect(screen.getAllByRole('button', { name: /(Geography|Irish) (Practice|Revision|New learning)/ }).length, day).toBeGreaterThan(0);
      const ledger = [...container.querySelectorAll('.pl7-ledger-time')].map(time => time.textContent);
      expect(ledger.some(time => time !== '0m'), day).toBe(true);
      expect(screen.queryByText('No study blocks planned this week.'), day).not.toBeInTheDocument();
      unmount();
      vi.useRealTimers();
    });
  } finally {
    vi.useRealTimers();
  }
});
