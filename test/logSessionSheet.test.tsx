/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Already studied? Log it": the sheet names what is missing, logs, offers
 * Undo, and writes the session (with its points) once, when it closes.
 */
import React from 'react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';

const award = vi.fn(async () => true);
const hold = vi.fn();
const undo = vi.fn();
const addStudySession = vi.fn();
const reloadProgress = vi.fn();
let sessions: unknown[] = [];

vi.mock('@/contexts/AuthContext', () => ({ useAuth: () => ({ user: { uid: 'student-1' } }) }));
vi.mock('@/contexts/ProgressContext', () => ({
  useOptionalProgress: () => ({ studySessions: sessions, addStudySession, reloadProgress, updateDemoProgress: vi.fn() }),
}));
vi.mock('@/services/awardLoggedSession', () => ({
  awardLoggedSession: (...args: unknown[]) => award(...(args as [])),
  holdLoggedSession: (...args: unknown[]) => hold(...args),
  undoLoggedSession: (...args: unknown[]) => undo(...args),
}));

import LogSessionSheet from '@/components/study/LogSessionSheet';

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 11, 4, 20, 15) });
  sessions = [];
  award.mockClear(); hold.mockClear(); undo.mockClear(); addStudySession.mockClear();
});
afterEach(() => { vi.useRealTimers(); cleanup(); });

const main = () => screen.getAllByRole('button').find(button => button.classList.contains('ui-btn--main'))!;

test('the main button names the missing step, then logs, and Undo takes it back before anything is written', async () => {
  const onClose = vi.fn();
  render(<LogSessionSheet open onClose={onClose} from="study" subjects={['Spanish', 'Irish']} />);
  expect(screen.getByRole('dialog', { name: 'Log a session' })).toBeInTheDocument();
  expect(main()).toHaveTextContent('Choose your subject');
  expect(screen.getByText('Still to choose: your subject, how long and how you worked.')).toBeInTheDocument();

  fireEvent.click(screen.getByRole('button', { name: 'Choose a subject' }));
  fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Spanish' }));
  expect(main()).toHaveTextContent('Choose how long');
  fireEvent.click(screen.getByRole('button', { name: '25 min' }));
  expect(main()).toHaveTextContent('Choose how you worked');
  fireEvent.click(screen.getByRole('radio', { name: /Practice/ }));
  expect(main()).toHaveTextContent('Log 25 minutes');
  expect(screen.getByText('+10 JP')).toBeInTheDocument();
  expect(screen.getByText('Spanish · 25 min · today from 19:50 · +10 JP')).toBeInTheDocument();

  fireEvent.click(main());
  expect(screen.getByText('Session logged.')).toBeInTheDocument();
  expect(hold).toHaveBeenCalledTimes(1);
  expect(award).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
  expect(undo).toHaveBeenCalledWith('student-1', expect.stringMatching(/^ss_log_/));
  expect(main()).toHaveTextContent('Log 25 minutes');

  fireEvent.click(main());
  fireEvent.click(screen.getByRole('button', { name: 'Back to the study room' }));
  expect(onClose).toHaveBeenCalled();
  expect(award).toHaveBeenCalledTimes(1);
  const [uid, written] = award.mock.calls[0] as unknown as [string, { record: Record<string, unknown>; points: number }];
  expect(uid).toBe('student-1');
  expect(written.points).toBe(10);
  expect(written.record).toMatchObject({ subject: 'Spanish', sessionType: 'practice', actualSeconds: 1500, source: 'logged', date: '2026-12-04', startTime: '19:50' });
  expect(addStudySession).toHaveBeenCalledTimes(1);
});

test('a start that overlaps a timed session says so and the button asks to change it', async () => {
  const startedAt = new Date(2026, 11, 4, 19, 40).getTime();
  sessions = [{ id: 'ss_1', date: '2026-12-04', subject: 'Mathematics', sessionType: 'revision', plannedMinutes: 15, actualSeconds: 900,
    startedAt, completedAt: startedAt + 900_000, pointsEarned: 10, hadReflection: false }];
  render(<LogSessionSheet open onClose={vi.fn()} from="plan" subjects={['Spanish']}
    prefill={{ subject: 'Spanish', sessionType: 'practice', minutes: 25, dateKey: '2026-12-04' }} />);
  expect(screen.getByText('That overlaps your timed Mathematics session (19:40 to 19:55). Choose a start outside it.')).toBeInTheDocument();
  expect(main()).toHaveTextContent('Change the start time');
  fireEvent.change(screen.getByLabelText('Started at'), { target: { value: '18:00' } });
  expect(main()).toHaveTextContent('Log 25 minutes');
});

test('a length over two hours is refused in a sentence, and an hour and a half earns the first hour', async () => {
  render(<LogSessionSheet open onClose={vi.fn()} from="progress" subjects={['Spanish']} prefill={{ subject: 'Spanish', sessionType: 'revision' }} />);
  const other = screen.getByLabelText('Other length in minutes');
  fireEvent.change(other, { target: { value: '150' } });
  expect(screen.getByText('Up to 120 minutes in one log. Log a longer stretch as two sessions.')).toBeInTheDocument();
  expect(main()).toHaveTextContent('Choose how long');
  fireEvent.change(other, { target: { value: '90' } });
  fireEvent.click(screen.getByRole('button', { name: /Yesterday|Today/ }));
  fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Yesterday' }));
  expect(screen.getByText('+30 JP')).toBeInTheDocument();
  expect(screen.getByText(/Only the first 60 minutes of a log earn points/)).toBeInTheDocument();
  await act(async () => { fireEvent.click(main()); });
  expect(screen.getByText('90 minutes of Spanish is on your record, marked as logged.')).toBeInTheDocument();
});

test('logs already near the day\'s 60 JP earn only what is left', () => {
  const at = (hour: number) => new Date(2026, 11, 3, hour).getTime();
  sessions = [
    { id: 'a', date: '2026-12-03', subject: 'Irish', sessionType: 'practice', plannedMinutes: 60, actualSeconds: 3600, startedAt: at(9), completedAt: at(10), pointsEarned: 30, hadReflection: false, source: 'logged' },
    { id: 'b', date: '2026-12-03', subject: 'Irish', sessionType: 'practice', plannedMinutes: 40, actualSeconds: 2400, startedAt: at(11), completedAt: at(11) + 2400_000, pointsEarned: 20, hadReflection: false, source: 'logged' },
  ];
  render(<LogSessionSheet open onClose={vi.fn()} from="study" subjects={['Spanish']}
    prefill={{ subject: 'Spanish', sessionType: 'practice', minutes: 45, dateKey: '2026-12-03' }} />);
  expect(screen.getByText('+10 JP')).toBeInTheDocument();
  expect(screen.getByText('Logs earn up to 60 JP a day, and yesterday has 10 left.')).toBeInTheDocument();
});
