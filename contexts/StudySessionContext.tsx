/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The running study session lives above the views, so a student can minimise
 * the timer and keep it counting while they use Mark Bank, Paper Trail or the
 * Topic Atlas. There is exactly one useStudySession per signed-in student: the
 * study room and the mini timer both read this provider. Reload safety stays in
 * the hook (services/studySessionStore).
 *
 * The hook runs in an engine keyed by uid, so a different student signing in
 * on the same tab (sign-out does not reload) starts clean, without remounting
 * the app beneath the provider. The engine also keeps the device's own alerts
 * (the "time's up" notification) in step with the session.
 */

import React, { createContext, memo, useCallback, useContext, useLayoutEffect, useMemo, useState } from 'react';
import { useStudySession } from '../hooks/useStudySession';
import { useStudyTimerAlerts } from '../hooks/useStudyTimerAlerts';
import { useStudyNotifications } from '../hooks/useStudyNotifications';
import { useStudyFocusSession } from '../hooks/useStudyFocus';
import type { UserProgress } from '../types';
import type { CourseData } from '../components/Library';

export type StudySessionState = ReturnType<typeof useStudySession>;

interface Scope { session: StudySessionState | null }

/** The live session: a new value every second while the clock runs. The parts that show the time read it. */
const StudySessionContext = createContext<Scope | null>(null);
/** The same session, held while only the clock moves (`steadyNext`), so the study views and the parts around
 *  the clock are not re-rendered every second. */
const SteadyStudySessionContext = createContext<Scope | null>(null);

/** What changes on each second of a running session: the time, what it is worth so far, and the handlers that
 *  close over the time (each is replaced every second). */
const CLOCK_FIELDS: ReadonlySet<string> = new Set<keyof StudySessionState>([
  'elapsedSeconds', 'basePointsEarned', 'canRecordSession', 'extensionBonus',
  'endSession', 'resumeSession', 'extendSession', 'saveSession', 'getTrackedStrategies',
]);

/**
 * The session the steady scope publishes: the one it holds while a running session differs from it only by
 * the clock, the new one otherwise (a pause, the end, a prompt, any phase but running). Outside a running
 * session it is always the live one, so a reader of the steady scope sees current values whenever the clock
 * is still; a reader that shows or acts on the running clock reads the live scope.
 */
export function steadyNext(held: StudySessionState | null, next: StudySessionState): StudySessionState {
  if (!held || held.phase !== 'active' || next.phase !== 'active') return next;
  for (const key of Object.keys(next) as (keyof StudySessionState)[]) {
    if (!CLOCK_FIELDS.has(key) && held[key] !== next[key]) return next;
  }
  return held;
}

interface EngineProps {
  uid: string | undefined;
  userProgress: UserProgress;
  allCourses: CourseData[];
  roomOpen: boolean;
  notify: boolean;
  identityReady: boolean;
  onSession: (session: StudySessionState) => void;
}

// Memoised: it re-renders on its own clock ticks, not on every publish.
const StudySessionEngine = memo(function StudySessionEngine({ uid, userProgress, allCourses, roomOpen, notify, identityReady, onSession }: EngineProps) {
  const session = useStudySession(uid, userProgress, allCourses);
  useStudyTimerAlerts(session, { uid, roomOpen, enabled: notify });
  useStudyFocusSession(session, uid, identityReady);
  useLayoutEffect(() => { onSession(session); });
  return null;
});

export function StudySessionProvider({ uid, userProgress, allCourses, roomOpen = true, identityReady = true, children }: {
  uid: string | undefined;
  userProgress: UserProgress;
  allCourses: CourseData[];
  /** The study room is on screen (its own "Time's up" needs no banner). */
  roomOpen?: boolean;
  /** Wait for native auth restoration before clearing account-owned Screen Time choices. */
  identityReady?: boolean;
  children: React.ReactNode;
}) {
  const [session, setSession] = useState<StudySessionState | null>(null);
  const [steady, setSteady] = useState<StudySessionState | null>(null);
  const publish = useCallback((next: StudySessionState) => {
    setSession(next);
    setSteady(held => steadyNext(held, next));
  }, []);
  const live = useMemo(() => ({ session }), [session]);
  const held = useMemo(() => ({ session: steady }), [steady]);
  const { enabled: notify } = useStudyNotifications();
  return (
    <SteadyStudySessionContext.Provider value={held}>
      <StudySessionContext.Provider value={live}>
        <StudySessionEngine key={uid ?? 'signed-out'} uid={uid} userProgress={userProgress} allCourses={allCourses} roomOpen={roomOpen} notify={notify} identityReady={identityReady} onSession={publish} />
        {children}
      </StudySessionContext.Provider>
    </SteadyStudySessionContext.Provider>
  );
}

/** The provider's scope (steady: it does not change with the clock), or null when rendered outside one. */
export const useStudySessionScope = (): Scope | null => useContext(SteadyStudySessionContext);

/** The shared running session, or null (no provider, or its first frame). Changes every second while the
 *  clock runs: for the parts that show the time. */
export const useSharedStudySession = (): StudySessionState | null => useContext(StudySessionContext)?.session ?? null;

/** The shared session held while only the clock moves (`steadyNext`): for a view or part that does not show
 *  the running time. Its time and time-bound handlers are current whenever the session is not running. */
export const useSteadyStudySession = (): StudySessionState | null => useContext(SteadyStudySessionContext)?.session ?? null;
