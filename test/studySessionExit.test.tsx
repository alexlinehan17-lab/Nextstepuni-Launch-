/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, test, vi } from 'vitest';
import StudySessionView from '@/components/study/StudySessionView';
import { createDemoStudentSession, createDemoStudentProfile } from '@/data/devStudent';
import { resolveCurriculumSpecification } from '@/curriculumRegistry';
import { studyTopicSelection } from '@/services/studyTopicHistory';
import { queueTopicStudy, peekTopicStudy, clearTopicStudy } from '@/utils/topicLaunch';
import type { StudyTopicSelection } from '@/types/studyTopics';

const mocks = vi.hoisted(() => ({
  endSession: vi.fn(),
  cancelSession: vi.fn(),
  startSession: vi.fn(),
  phase: 'active' as 'idle' | 'active' | 'paused' | 'complete',
  resumeSession: vi.fn(),
  saveSession: vi.fn().mockResolvedValue(true),
  resetSession: vi.fn(),
  canRecordSession: true,
  mobile: false,
  elapsedSeconds: 60,
  topicSelection: undefined as StudyTopicSelection | undefined,
}));

vi.mock('@/hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => mocks.mobile }));
vi.mock('@/hooks/useStudyTransitionSound', () => ({ useStudyTransitionSound: () => ({ play: vi.fn(), prepare: vi.fn(), muted: false }) }));

vi.mock('@/hooks/useStudySession', () => ({
  MIN_STUDY_SESSION_MINUTES: 5,
  useStudySession: () => ({
    phase: mocks.phase,
    subject: 'Mathematics',
    sessionType: 'revision',
    plannedMinutes: 25,
    elapsedSeconds: mocks.elapsedSeconds,
    topicSelection: mocks.topicSelection,
    totalDuration: 1500,
    currentPrompt: null,
    promptShownAt: 0,
    todaySessions: [],
    basePointsEarned: 0,
    canRecordSession: mocks.canRecordSession,
    pauseSession: vi.fn(),
    resumeSession: mocks.resumeSession,
    saveSession: mocks.saveSession,
    resetSession: mocks.resetSession,
    startSession: mocks.startSession,
    endSession: mocks.endSession,
    cancelSession: mocks.cancelSession,
    completePrompt: vi.fn(),
    dismissPrompt: vi.fn(),
    getTrackedStrategies: () => [],
    todayTotalMinutes: 0,
  }),
}));

vi.mock('@/contexts/ProgressContext', () => ({
  useOptionalProgress: () => null,
  useProgress: () => ({ rawProgressDoc: {}, updateDemoProgress: vi.fn() }),
}));

const renderActiveSession = () => render(
  <StudySessionView
    user={createDemoStudentSession()}
    studentProfile={null}
    userProgress={{}}
    allCourses={[]}
    pointsReload={vi.fn()}
    streak={{ currentStreak: 0, longestStreak: 0, lastActiveDate: '' }}
    onBack={vi.fn()}
  />,
);

describe.each([false, true])('study-session exit choices (mobile: %s)', mobile => {
  beforeEach(() => {
    mocks.mobile = mobile;
    mocks.endSession.mockReset();
    mocks.cancelSession.mockReset();
    mocks.startSession.mockReset();
    mocks.resumeSession.mockReset();
    mocks.saveSession.mockClear();
    mocks.resetSession.mockReset();
    localStorage.clear();
    mocks.phase = 'active';
    mocks.canRecordSession = true;
    mocks.elapsedSeconds = 60;
    mocks.topicSelection = undefined;
    clearTopicStudy(createDemoStudentSession().uid);
  });

  test('a paused session shows the break and resumes through the existing timer action', () => {
    mocks.phase = 'paused';
    renderActiveSession();
    expect(screen.getByRole('heading', { name: 'Even stars take a moment.' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Back to study' }));
    expect(mocks.resumeSession).toHaveBeenCalledOnce();
    expect(mocks.saveSession).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Finish for now' }));
    expect(screen.getByRole('dialog', { name: 'Finish for now?' })).toBeInTheDocument();
  });

  test('the receipt saves quick debrief metadata through the existing session handler', async () => {
    mocks.phase = 'complete';
    renderActiveSession();
    fireEvent.click(screen.getByRole('button', { name: 'Skip this step' }));
    expect(screen.getByRole('article', { name: 'Your study receipt' })).toHaveTextContent('Mathematics');
    fireEvent.click(screen.getByRole('radio', { name: 'Good' }));
    fireEvent.click(screen.getByRole('button', { name: 'Save session' }));
    await waitFor(() => expect(mocks.saveSession).toHaveBeenCalledWith(10, [], {
      confidenceAfter: 4, confidenceLabel: 'good', reflectionMode: 'quick',
    }, undefined));
    expect(mocks.resetSession).toHaveBeenCalledOnce();
  });

  test('ending early enters the completion and debrief flow', () => {
    renderActiveSession();

    fireEvent.click(screen.getByRole('button', { name: 'Leave study session' }));
    fireEvent.click(screen.getByRole('button', { name: /^End and keep 1 min/ }));

    expect(mocks.endSession).toHaveBeenCalledTimes(1);
    expect(mocks.cancelSession).not.toHaveBeenCalled();
  });

  test('discarding remains a separate unsaved action', () => {
    renderActiveSession();

    fireEvent.click(screen.getByRole('button', { name: 'Leave study session' }));
    fireEvent.click(screen.getByRole('button', { name: 'Discard without saving' }));

    expect(mocks.cancelSession).toHaveBeenCalledTimes(1);
    expect(mocks.endSession).not.toHaveBeenCalled();
  });

  test('does not offer a recordable early end before five minutes', () => {
    mocks.canRecordSession = false;
    renderActiveSession();

    fireEvent.click(screen.getByRole('button', { name: 'Leave study session' }));

    expect(screen.getByText(/Study for at least 5 minutes/i)).toBeInTheDocument();
    // Not a silent disabled button (agreed design): it is marked unavailable,
    // says why, and pressing it still ends nothing.
    const endEarly = screen.getByRole('button', { name: 'End early after 5 min' });
    expect(endEarly).toHaveAttribute('aria-disabled', 'true');
    fireEvent.click(endEarly);
    expect(mocks.endSession).not.toHaveBeenCalled();
    expect(screen.getByRole('button', { name: 'Discard without saving' })).toBeEnabled();
  });

  test('labels and enforces the five-minute custom duration floor', () => {
    mocks.phase = 'idle';
    renderActiveSession();

    const duration = screen.getByRole('spinbutton', { name: 'Custom study duration in minutes' });
    expect(duration).toHaveAttribute('min', '5');
    fireEvent.change(duration, { target: { value: '1' } });
    expect(duration).toHaveValue(1);
    expect(duration).toHaveAttribute('aria-invalid', 'true');
    expect(screen.getByText('Minimum 5 minutes')).toBeInTheDocument();
    fireEvent.change(duration, { target: { value: '5' } });
    expect(duration).toHaveValue(5);
    expect(duration).toHaveAttribute('aria-invalid', 'false');
  });
});

describe.each([false, true])('study setup selections (mobile: %s)', mobile => {
  beforeEach(() => {
    mocks.mobile = mobile;
    mocks.phase = 'idle';
    mocks.startSession.mockReset();
    mocks.resumeSession.mockReset();
    mocks.saveSession.mockClear();
    mocks.resetSession.mockReset();
    mocks.elapsedSeconds = 60;
    mocks.topicSelection = undefined;
    clearTopicStudy(createDemoStudentSession().uid);
    localStorage.clear();
  });

  const plannedBlock = { subject: 'Mathematics', sessionType: 'revision' as const, durationMinutes: 45, dateKey: '2026-09-12', blockId: 'sample-block' };
  const setup = (block: { timetableBlock?: typeof plannedBlock; todayBlocks?: typeof plannedBlock[] }) => render(
    <StudySessionView
      user={createDemoStudentSession()}
      studentProfile={null}
      userProgress={{}}
      allCourses={[]}
      pointsReload={vi.fn()}
      streak={{ currentStreak: 0, longestStreak: 0, lastActiveDate: '' }}
      onBack={vi.fn()}
      dismissedGuides={{ 'points-explainer': 'seen' }}
      {...block}
    />,
  );
  // Start session never goes dead (agreed design): until everything is chosen
  // it names what is missing and starts nothing. On a phone it is not there
  // at all until something is chosen (the tab bar holds the bottom).
  const startWaits = () => {
    const start = screen.queryByRole('button', { name: 'Start session' });
    if (start) { expect(start).toHaveAttribute('data-missing'); fireEvent.click(start); }
    expect(mocks.startSession).not.toHaveBeenCalled();
    return start ? 'waiting' : 'absent';
  };

  test('with nothing chosen Start session waits, and the plan\'s rows are no longer on the set-up', () => {
    setup({ todayBlocks: [plannedBlock] });
    const colourSwitch = screen.getByRole('switch', { name: 'I want my timer to have more colour!' });
    const subjectsHeading = screen.getByRole('heading', { name: 'What are you studying?' });
    expect(colourSwitch.compareDocumentPosition(subjectsHeading) & Node.DOCUMENT_POSITION_PRECEDING).toBeTruthy();
    fireEvent.click(colourSwitch);
    expect(colourSwitch).toHaveAttribute('aria-checked', 'true');
    expect(startWaits()).toBe(mobile ? 'absent' : 'waiting');
    // Alex, 24 Nov 2026: "everything below the your session box can go. We need to keep the quiz button."
    // "On your plan today" went with it (2 Dec 2026), so no row here sets up a planned block.
    expect(screen.queryByText('On your plan today')).toBeNull();
    expect(screen.queryByRole('button', { name: 'Set up Mathematics, 45 minutes' })).toBeNull();
  });

  test('prefills a timetable block and starts with the edited type and duration', () => {
    // A planned block now arrives already chosen, from the plan's row on Home or in the Planner.
    setup({ timetableBlock: plannedBlock });
    expect(screen.getByRole('radio', { name: '45 min' })).toHaveAttribute('aria-checked', 'true');
    fireEvent.click(screen.getByRole('radio', { name: 'Practice Work through questions' }));
    fireEvent.change(screen.getByRole('spinbutton', { name: 'Custom study duration in minutes' }), { target: { value: '3' } });
    expect(startWaits()).toBe('waiting');
    fireEvent.change(screen.getByRole('spinbutton', { name: 'Custom study duration in minutes' }), { target: { value: '35' } });
    fireEvent.click(screen.getByRole('button', { name: 'Start session' }));
    expect(mocks.startSession).toHaveBeenCalledWith('Mathematics', 'practice', 35, expect.objectContaining({ subjectId: 'mathematics', topicIds: [] }), { openEnded: false });
  });

  test('keeps a topic launch through StrictMode and clears it when the subject changes', () => {
    const user = createDemoStudentSession();
    const profile = createDemoStudentProfile();
    const spec = resolveCurriculumSpecification('Accounting', Number(profile.examStartDate!.slice(0, 4)))!;
    const topic = spec.groups[0].topics[0];
    const selection = studyTopicSelection('Accounting', [topic.id], profile.examStartDate, 'higher')!;
    queueTopicStudy(user.uid, selection);
    render(<React.StrictMode><StudySessionView user={user} studentProfile={profile} userProgress={{}} allCourses={[]} pointsReload={vi.fn()} streak={{ currentStreak: 0, longestStreak: 0, lastActiveDate: '' }} onBack={vi.fn()} dismissedGuides={{ 'points-explainer': 'seen' }} timetableBlock={{ subject: 'Mathematics', sessionType: 'practice', durationMinutes: 45, dateKey: '2026-10-03', blockId: 'old-block' }} /></React.StrictMode>);
    expect(screen.getByRole('button', { name: 'Study Accounting' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('button', { name: `Remove ${topic.title}` })).toBeInTheDocument();
    expect(peekTopicStudy(user.uid)).toBeUndefined();
    fireEvent.click(screen.getByRole('radio', { name: 'Revision Recall what you know' }));
    fireEvent.change(screen.getByRole('spinbutton', { name: 'Custom study duration in minutes' }), { target: { value: '30' } });
    fireEvent.click(screen.getByRole('button', { name: 'Start session' }));
    expect(mocks.startSession).toHaveBeenCalledWith('Accounting', 'revision', 30, selection, { openEnded: false });
    fireEvent.click(screen.getByRole('button', { name: 'Study Mathematics' }));
    expect(screen.queryByRole('button', { name: `Remove ${topic.title}` })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Start session' }));
    expect(mocks.startSession).toHaveBeenLastCalledWith('Mathematics', 'revision', 30, expect.objectContaining({ subjectId: 'mathematics', topicIds: [] }), { openEnded: false });
  });

  test('does not mark a stale Planner block complete when a topic session is saved', async () => {
    const user = createDemoStudentSession();
    const profile = createDemoStudentProfile();
    const selection = studyTopicSelection('Mathematics', [], profile.examStartDate, 'higher')!;
    queueTopicStudy(user.uid, selection);
    mocks.phase = 'complete';
    mocks.elapsedSeconds = 1500;
    mocks.topicSelection = selection;
    const onTimetableBlockComplete = vi.fn();
    render(<StudySessionView user={user} studentProfile={profile} userProgress={{}} allCourses={[]} pointsReload={vi.fn()} streak={{ currentStreak: 0, longestStreak: 0, lastActiveDate: '' }} onBack={vi.fn()} timetableBlock={{ subject: 'Mathematics', sessionType: 'revision', durationMinutes: 25, dateKey: '2026-10-03', blockId: 'old-block' }} onTimetableBlockComplete={onTimetableBlockComplete} />);
    fireEvent.click(screen.getByRole('button', { name: 'Skip this step' }));
    fireEvent.click(screen.getByRole('button', { name: 'Save without a debrief' }));
    await waitFor(() => expect(mocks.saveSession).toHaveBeenCalled());
    expect(onTimetableBlockComplete).not.toHaveBeenCalled();
  });
});
