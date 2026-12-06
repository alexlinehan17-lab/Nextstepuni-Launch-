/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

// Build 18 (6 Dec 2026): taps were slow in the app. Every scored action
// re-rendered every screen twice, once for this tab's prediction and once for
// the server's copy of the same state, because the provider's value was a new
// object on each render. These pin the fix: the value is stable, a session
// start re-renders nothing, a scored action re-renders once, and the server's
// reply re-renders only when it shows something new.

import React from 'react';
import { act, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';
import type * as Firestore from 'firebase/firestore';
import type * as ProgressRepository from '@/services/progressRepository';
import type * as StudySessionStore from '@/services/studySessionStore';
import {
  addDays,
  applyJourneyEvent,
  irishDay,
  normaliseJourneyEvent,
  type JourneyEventInput,
  type JourneyState,
} from '../functions/src/journeyRules';

const UID = 'student-renders-1';

const fixtures = vi.hoisted(() => ({
  user: { uid: 'student-renders-1', name: 'Test Student', avatar: 'Charlie', role: 'student' },
  loadedData: {
    userProgress: {},
    northStar: null,
    studentProfile: null,
    needsOnboarding: false,
    unlockedAvatarSeeds: [],
    unlockedThemes: [],
    unlockedCardStyles: [],
    dismissedGuides: {},
    timetableCompletions: {},
    rawProgressDoc: { pointsData: { totalEarned: 100, totalSpent: 0, journeyEarned: 0, journeySpent: 0 } },
  },
  listeners: {} as Record<string, (snapshot: { exists: () => boolean; data: () => unknown }) => void>,
  writeJourneyEvent: vi.fn(() => Promise.resolve()),
}));

vi.mock('@/contexts/AuthContext', () => ({
  useAuth: () => ({
    user: fixtures.user,
    isLoadingAuth: false,
    loadedData: fixtures.loadedData,
    loadedDataUid: fixtures.user.uid,
    loadedDataStatus: 'loaded',
  }),
}));
vi.mock('firebase/firestore', async original => ({
  ...(await original<typeof Firestore>()),
  doc: (_db: unknown, ...path: string[]) => ({ path: path.join('/') }),
  onSnapshot: (ref: { path: string }, next: (snapshot: { exists: () => boolean; data: () => unknown }) => void) => {
    fixtures.listeners[ref.path] = next;
    return () => { delete fixtures.listeners[ref.path]; };
  },
}));
vi.mock('@/firebase', () => ({ db: {} }));
vi.mock('@/services/journeyEvents', () => ({ writeJourneyEvent: fixtures.writeJourneyEvent }));
vi.mock('@/services/progressRepository', async original => ({
  ...(await original<typeof ProgressRepository>()),
  getStudySessions: vi.fn(async () => []),
  getProgressDocument: vi.fn(async () => null),
}));
vi.mock('@/services/studySessionStore', async original => ({
  ...(await original<typeof StudySessionStore>()),
  flushPendingStudySessions: vi.fn(async () => 0),
  withPendingStudySessions: (_uid: string, records: unknown[]) => records,
}));
vi.mock('@/utils/logError', () => ({ logError: vi.fn() }));

import { ProgressProvider, useProgress } from '@/contexts/ProgressContext';

const NOW = Date.parse('2026-12-09T12:00:00Z');
const STATE_PATH = `progress/${UID}/journey/state`;

let ctx: ReturnType<typeof useProgress> | null = null;
let renders = 0;
const Probe: React.FC = () => {
  const progress = useProgress();
  ctx = progress;
  renders += 1;
  return <span data-testid="probe">{`${progress.pointsData.balance}|${progress.journeyView?.current ?? '-'}`}</span>;
};
// Memoised, so it re-renders only when the context value changes.
const MemoProbe = React.memo(Probe);

/** What the server's trigger does with the same event, a little later. */
function serverApply(state: JourneyState | null, event: JourneyEventInput, at: number): JourneyState {
  return applyJourneyEvent({
    nowMs: at,
    state,
    paid: {},
    progress: { restDays: undefined, timetableStreak: undefined, earned: 100, spent: 0 },
    event: normaliseJourneyEvent(event),
  }).state;
}

/** The server's state arriving through onSnapshot, as a fresh object. */
function emit(state: JourneyState | null) {
  act(() => {
    fixtures.listeners[STATE_PATH]({
      exists: () => state !== null,
      data: () => (state ? JSON.parse(JSON.stringify(state)) : undefined),
    });
  });
}

describe('ProgressContext re-renders (build 18)', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(NOW);
    localStorage.clear();
    ctx = null;
    renders = 0;
    fixtures.writeJourneyEvent.mockClear();
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  test('a provider render with nothing new does not re-render readers', async () => {
    const { rerender } = render(<ProgressProvider><MemoProbe /></ProgressProvider>);
    await waitFor(() => expect(fixtures.listeners[STATE_PATH]).toBeTypeOf('function'));
    await waitFor(() => expect(screen.getByTestId('probe').textContent).toBe('100|-'));
    const before = renders;

    rerender(<ProgressProvider><MemoProbe /></ProgressProvider>);

    expect(renders).toBe(before);
  });

  test('the server echoing a predicted state re-renders nothing; new points re-render once', async () => {
    render(<ProgressProvider><MemoProbe /></ProgressProvider>);
    await waitFor(() => expect(fixtures.listeners[STATE_PATH]).toBeTypeOf('function'));
    const s0 = serverApply(null, { kind: 'start', ref: '', data: {} }, NOW - 10_000);
    emit(s0);
    await waitFor(() => expect(screen.getByTestId('probe').textContent).toBe('100|0'));
    const base = renders;

    // Starting a session shows nothing new: no re-render at the tap.
    act(() => { ctx!.sendJourneyEvent('session-start', 'ss_1'); });
    expect(fixtures.writeJourneyEvent).toHaveBeenCalledWith(UID, 'session-start', 'ss_1', {});
    expect(renders).toBe(base);

    // The server's copy differs only in its own receipt times.
    const s1 = serverApply(s0, { kind: 'session-start', ref: 'ss_1', data: {} }, NOW + 800);
    expect(s1.ss.ss_1.st).toBe(NOW + 800);
    emit(s1);
    expect(renders).toBe(base);

    // A graded card pays: one re-render with the predicted points.
    const card = { marks: 6, shownAt: NOW - 60_000, revealedAt: NOW - 30_000, due: true, fresh: false };
    act(() => { ctx!.sendJourneyEvent('card', 'c1', card); });
    const s2 = serverApply(s1, { kind: 'card', ref: 'c1', data: card }, NOW + 900);
    expect(s2.jt).toBeGreaterThan(0);
    expect(renders).toBe(base + 1);
    expect(screen.getByTestId('probe').textContent).toMatch(new RegExp(`^${100 + s2.jt}\\|`));

    // The server agrees: nothing more.
    emit(s2);
    expect(renders).toBe(base + 1);

    // Points earned on another device: the server's state shows something new.
    const yesterday = addDays(irishDay(NOW), -1);
    const s3 = serverApply(s2, {
      kind: 'logged',
      ref: 'log_1',
      data: { studiedOn: yesterday, startAt: NOW - 26 * 3_600_000, minutes: 30 },
    }, NOW + 2_000);
    expect(s3.jt).toBeGreaterThan(s2.jt);
    emit(s3);
    expect(renders).toBe(base + 2);
    expect(screen.getByTestId('probe').textContent).toMatch(new RegExp(`^${100 + s3.jt}\\|`));
  });
});
