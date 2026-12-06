/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { createContext, useContext, useState, useEffect, useRef, useCallback, useMemo } from 'react';
import { type UserProgress, type NorthStar, type StudyReflection, type TopicMasteryMap, type TopicMasteryV2, type UnifiedMockResult } from '../types';
import { type StudentSubjectProfile } from '../components/subjectData';
import { computeStreak } from '../components/timetableAlgorithm';
import { lastActiveDateFrom } from '../utils/weekDates';
import { useAuth } from './AuthContext';
import { type StudySessionRecord } from '../utils/strategyRegistry';
import { type DebriefEntry } from '../components/StudyDebrief';
import { logError } from '../utils/logError';
import {
  extractModuleProgress,
  getProgressDocument,
  getStudySessions,
  type ProgressDocument,
} from '../services/progressRepository';
import { migrateTopicMastery } from '../services/topicMasteryMigration';
import { reconcileMockResults } from '../services/mockResultsRepository';
import { DEMO_STUDENT_UID, persistDemoStudentProgress } from '../data/devStudent';
import { flushPendingStudySessions, withPendingStudySessions } from '../services/studySessionStore';
import { doc, onSnapshot } from 'firebase/firestore';
import { db } from '../firebase';
import { isSchoolStaff } from '../utils/authUtils';
import {
  addDays,
  applyJourneyEvent,
  irishDay,
  normaliseJourneyEvent,
  paidBucketFor,
  streakView,
  type PaidEntry,
  type JourneyOutcome,
  type JourneyState,
  type StreakView,
} from '../functions/src/journeyRules';
import { writeJourneyEvent, type JourneyEventData, type JourneyEventKind } from '../services/journeyEvents';
import { getStreak as getPaperTrailStreak } from '../components/PaperTrail/streakStore';

// ─── Types ──────────────────────────────────────────────────

export interface PointsData {
  totalEarned: number;
  totalSpent: number;
  balance: number;
  reload: () => void;
}

export interface StreakData {
  currentStreak: number;
  longestStreak: number;
  lastActiveDate: string;
}

interface ProgressContextValue {
  // Core progress
  userProgress: UserProgress;
  setUserProgress: React.Dispatch<React.SetStateAction<UserProgress>>;

  // Student profile
  studentProfile: StudentSubjectProfile | null;
  setStudentProfile: (profile: StudentSubjectProfile | null) => void;

  // North Star
  northStar: NorthStar | null;
  setNorthStar: (ns: NorthStar | null) => void;

  // Timetable
  timetableCompletions: Record<string, string[]>;
  setTimetableCompletions: React.Dispatch<React.SetStateAction<Record<string, string[]>>>;

  // Points & streak (derived from rawProgressDoc)
  pointsData: PointsData;
  streak: StreakData;

  /** Journey Points (Alex, 4 Dec 2026): the server's streak and today's counts
   *  (progress/{uid}/journey/state), with this tab's predictions laid on top
   *  until the server confirms them. Null for the demo account and for staff. */
  journey: JourneyState | null;
  journeyView: StreakView | null;
  /** Tell the server what happened. Returns the predicted lines for the screen;
   *  the server applies the same rules and has the last word. Null when the
   *  account does not earn (demo, staff, admin). */
  sendJourneyEvent: (kind: JourneyEventKind, ref: string, data?: JourneyEventData) => JourneyOutcome | null;
  /** The same prediction, without sending anything. */
  previewJourneyEvent: (kind: JourneyEventKind, ref: string, data?: JourneyEventData) => JourneyOutcome | null;

  // Cosmetic unlocks
  unlockedAvatarSeeds: string[];
  setUnlockedAvatarSeeds: (seeds: string[]) => void;
  unlockedThemes: string[];
  setUnlockedThemes: (themes: string[]) => void;
  unlockedCardStyles: string[];
  setUnlockedCardStyles: (styles: string[]) => void;

  // Dismissed guides
  dismissedGuides: Record<string, string>;
  setDismissedGuides: React.Dispatch<React.SetStateAction<Record<string, string>>>;

  // True after progress data has been synced at least once from auth
  progressLoaded: boolean;
  /** UID and status for the data currently represented by this context. */
  progressDataUid: string | null;
  progressDataStatus: 'pending' | 'loaded' | 'failed';

  // Typed accessors over the raw progress/{uid} doc. Hooks that read these
  // shared fields should use these rather than the underlying doc shape so the
  // schema can evolve without breaking every consumer.
  studySessions: StudySessionRecord[];
  /** Show a just-finished session everywhere at once, before Firestore confirms it. */
  addStudySession: (record: StudySessionRecord) => void;
  studyDebriefs: DebriefEntry[];
  studyReflections: StudyReflection[];
  topicMastery: TopicMasteryMap | undefined;
  /** Canonical, specification-scoped mastery. New decision logic must use this. */
  topicMasteryV2: TopicMasteryV2;
  unifiedMockResults: UnifiedMockResult[];
  questRewards: Record<string, string>;

  /** Escape hatch — only for hooks that own their own field on the progress
   *  doc (useGamification, useIslandShop, useWeeklyChallenge,
   *  useTopicMastery, useMockResults). New code should use the typed
   *  accessors above. */
  rawProgressDoc: ProgressDocument;

  /** Updates the localhost Demo Account's in-memory progress document. This is
   *  a no-op for real accounts, whose feature hooks persist through Firestore. */
  updateDemoProgress: (updater: (current: ProgressDocument) => ProgressDocument) => void;

  /** Re-fetches the progress doc from Firestore and updates all derived state.
   *  Replaces the old per-hook reload() pattern. */
  reloadProgress: () => void;
}

// ─── Context ────────────────────────────────────────────────

const ProgressContext = createContext<ProgressContextValue | null>(null);

export const useProgress = (): ProgressContextValue => {
  const ctx = useContext(ProgressContext);
  if (!ctx) throw new Error('useProgress must be used within ProgressProvider');
  return ctx;
};

/** Optional boundary for tools that also support isolated rendering. */
export const useOptionalProgress = (): ProgressContextValue | null => useContext(ProgressContext);

// ─── Provider ───────────────────────────────────────────────

// One empty value each, so a field the doc lacks does not hand every reader a
// new [] or {} on each render (build 18, 6 Dec 2026: re-renders made taps slow).
// Nothing mutates these; keep it that way.
const NO_SESSIONS: StudySessionRecord[] = [];
const NO_DEBRIEFS: DebriefEntry[] = [];
const NO_REFLECTIONS: StudyReflection[] = [];
const NO_QUEST_REWARDS: Record<string, string> = {};

type ShownJourney = { uid: string; state: JourneyState | null };

/** What the screens show from the Journey Points state: the totals (points),
 *  today's counts (the daily quests) and the streak view (Home, Paper Trail,
 *  Milestones, the planner). Two states with the same key look the same, so the
 *  server's copy of a state this tab already predicted needs no re-render. A
 *  screen that starts reading another field of `journey` must add it here. */
function journeyShownKey(state: JourneyState | null, today: string): string {
  if (!state) return '';
  return JSON.stringify([state.jt, state.js, state.days?.[today] ?? null, streakView(state, today)]);
}

function sameShownJourney(a: ShownJourney | null, b: ShownJourney): boolean {
  if (!a || a.uid !== b.uid || !a.state || !b.state) return false;
  const today = irishDay(Date.now());
  return journeyShownKey(a.state, today) === journeyShownKey(b.state, today);
}

export const ProgressProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, isLoadingAuth, loadedData, loadedDataUid, loadedDataStatus } = useAuth();

  // Core state
  const [userProgress, setUserProgress] = useState<UserProgress>({});
  const [studentProfile, setStudentProfile] = useState<StudentSubjectProfile | null>(null);
  const [northStar, setNorthStar] = useState<NorthStar | null>(null);
  const [timetableCompletions, setTimetableCompletions] = useState<Record<string, string[]>>({});
  const [unlockedAvatarSeeds, setUnlockedAvatarSeeds] = useState<string[]>([]);
  const [unlockedThemes, setUnlockedThemes] = useState<string[]>([]);
  const [unlockedCardStyles, setUnlockedCardStyles] = useState<string[]>([]);
  const [dismissedGuides, setDismissedGuides] = useState<Record<string, string>>({});
  const [progressLoaded, setProgressLoaded] = useState(false);
  const [progressDataUid, setProgressDataUid] = useState<string | null>(null);
  const [progressDataStatus, setProgressDataStatus] = useState<'pending' | 'loaded' | 'failed'>('pending');
  const [rawProgressDoc, setRawProgressDoc] = useState<ProgressDocument>({});
  const rawProgressDocRef = useRef<ProgressDocument>({});
  const [reloadVersion, setReloadVersion] = useState(0);
  // Study sessions live in /progress/{uid}/sessions/{sessionId} subcollection
  // (migrated from the old rawProgressDoc.studySessions array — see Schema
  // notes). Loaded once on user-change and on reloadProgress().
  const [sessionsFromSubcollection, setSessionsFromSubcollection] = useState<StudySessionRecord[]>([]);

  // ─── Journey Points: the server's ledger state, and this tab's predictions ───
  const earnsJourneyPoints = Boolean(user?.uid) && user?.uid !== DEMO_STUDENT_UID && !user?.isAdmin && !isSchoolStaff(user?.role);
  // journeyRef is the latest state (the server's, or this tab's prediction on
  // top of it) and feeds the next prediction; `journey` is what the screens were
  // last given. They differ only when the difference cannot be seen.
  const [journey, setJourney] = useState<ShownJourney | null>(null);
  const journeyRef = useRef<ShownJourney | null>(null);
  const journeyShownRef = useRef<ShownJourney | null>(null);
  const showJourney = useCallback((next: ShownJourney | null) => {
    journeyRef.current = next;
    if (next && sameShownJourney(journeyShownRef.current, next)) return;
    journeyShownRef.current = next;
    setJourney(next);
  }, []);
  const journeyStartSentRef = useRef<string | null>(null);
  useEffect(() => {
    showJourney(null);
    if (!earnsJourneyPoints || !user?.uid) return;
    const uid = user.uid;
    return onSnapshot(doc(db, 'progress', uid, 'journey', 'state'), snapshot => {
      const next = { uid, state: snapshot.exists() ? (snapshot.data() as JourneyState) : null };
      // Usually the state this tab already predicted: then nothing re-renders.
      showJourney(next);
      // The first time: carry over Paper Trail's own streak, which lived only on this device.
      if (!next.state && journeyStartSentRef.current !== uid) {
        journeyStartSentRef.current = uid;
        const now = Date.now();
        const paperTrail = getPaperTrailStreak(uid, now);
        if (paperTrail.current > 0) {
          const today = irishDay(now);
          void writeJourneyEvent(uid, 'start', '', {
            paperTrail: paperTrail.current,
            paperTrailLast: paperTrail.activeToday ? today : addDays(today, -1),
          });
        }
      }
    }, error => {
      console.warn('[journey] streak state could not be read', error);
    });
  }, [earnsJourneyPoints, user?.uid, showJourney]);
  // What has paid once (past questions, papers, listenings): read so the screen's prediction matches the server's.
  const journeyPaidRef = useRef<{ uid: string; buckets: Record<string, Record<string, PaidEntry>> } | null>(null);
  useEffect(() => {
    journeyPaidRef.current = null;
    if (!earnsJourneyPoints || !user?.uid) return;
    const uid = user.uid;
    journeyPaidRef.current = { uid, buckets: {} };
    const stops = ['atlas', 'papers', 'listening'].map(bucket => onSnapshot(doc(db, 'progress', uid, 'journeyPaid', bucket), snapshot => {
      if (journeyPaidRef.current?.uid !== uid) return;
      journeyPaidRef.current.buckets[bucket] = (snapshot.data()?.entries as Record<string, PaidEntry> | undefined) ?? {};
    }, () => { /* predictions fall back to "not paid yet"; the server still decides */ }));
    return () => stops.forEach(stop => stop());
  }, [earnsJourneyPoints, user?.uid]);
  const journeyState = journey && journey.uid === user?.uid ? journey.state : null;
  const journeyView = useMemo(
    () => (journeyState ? streakView(journeyState, irishDay(Date.now())) : null),
    [journeyState],
  );

  // Derive points from raw doc. The server adds Journey Points after this tab
  // loaded the doc; journeyEarned/journeySpent say how much of the ledger the
  // loaded doc already holds, so the rest is added here (and the predictions).
  const pointsData: PointsData = useMemo(() => {
    const loadedEarned = rawProgressDoc.pointsData?.journeyEarned ?? 0;
    const loadedSpent = rawProgressDoc.pointsData?.journeySpent ?? 0;
    const earned = (rawProgressDoc.pointsData?.totalEarned ?? 0) + Math.max(0, (journeyState?.jt ?? loadedEarned) - loadedEarned);
    const spent = (rawProgressDoc.pointsData?.totalSpent ?? 0) + Math.max(0, (journeyState?.js ?? loadedSpent) - loadedSpent);
    return {
      totalEarned: earned,
      totalSpent: spent,
      balance: earned - spent,
      reload: () => setReloadVersion(v => v + 1),
    };
  }, [rawProgressDoc.pointsData?.totalEarned, rawProgressDoc.pointsData?.totalSpent, rawProgressDoc.pointsData?.journeyEarned, rawProgressDoc.pointsData?.journeySpent, journeyState?.jt, journeyState?.js]);
  const pointsDataRef = useRef(pointsData);
  pointsDataRef.current = pointsData;

  const runJourneyEvent = useCallback((kind: JourneyEventKind, ref: string, data: JourneyEventData, send: boolean): JourneyOutcome | null => {
    const uid = user?.uid;
    if (!uid || !earnsJourneyPoints) return null;
    const raw = rawProgressDocRef.current;
    const current = journeyRef.current?.uid === uid ? journeyRef.current.state : null;
    const event = normaliseJourneyEvent({ kind, ref, data });
    const bucket = paidBucketFor(kind);
    const paidBuckets = journeyPaidRef.current?.uid === uid ? journeyPaidRef.current.buckets : null;
    let outcome: JourneyOutcome | null = null;
    try {
      outcome = applyJourneyEvent({
        nowMs: Date.now(),
        state: current,
        paid: (bucket && paidBuckets?.[bucket]) || {},
        progress: {
          restDays: raw.subjectProfile?.restDays,
          timetableStreak: raw.timetableStreak,
          earned: pointsDataRef.current.totalEarned,
          spent: pointsDataRef.current.totalSpent,
        },
        event,
      });
    } catch (error) {
      logError('journey.predict', error);
    }
    if (send) {
      if (outcome) {
        // A session start changes nothing on screen, so it re-renders nothing.
        showJourney({ uid, state: outcome.state });
        if (bucket && outcome.paid && paidBuckets) paidBuckets[bucket] = { ...(paidBuckets[bucket] ?? {}), ...outcome.paid };
      }
      void writeJourneyEvent(uid, kind, ref, data);
    }
    return outcome;
  }, [user?.uid, earnsJourneyPoints, showJourney]);
  const sendJourneyEvent = useCallback((kind: JourneyEventKind, ref: string, data: JourneyEventData = {}) => runJourneyEvent(kind, ref, data, true), [runJourneyEvent]);
  const previewJourneyEvent = useCallback((kind: JourneyEventKind, ref: string, data: JourneyEventData = {}) => runJourneyEvent(kind, ref, data, false), [runJourneyEvent]);


  // Derive streak from raw doc
  const streak: StreakData = useMemo(() => {
    const completions = rawProgressDoc.timetableCompletions || timetableCompletions || {};
    const restDays = rawProgressDoc.subjectProfile?.restDays || studentProfile?.restDays || [];
    const saved = rawProgressDoc.timetableStreak;
    // Same four-argument call the GC loader and the timetable toggle make, so
    // all three agree for a student who bought a rest-day pass.
    const restDayPasses = (rawProgressDoc.earnedRest?.restDayPasses as string[] | undefined) ?? [];
    const computed = computeStreak(completions, restDays, new Date(), restDayPasses);
    // The one streak (4 Dec 2026) comes from the server once a student has a
    // Journey Points state; before their first event, the planner streak stands.
    if (journeyView) {
      const lastKept = [...journeyView.recent].reverse().find(day => day.status === 'kept' || day.status === 'winback');
      return {
        currentStreak: journeyView.current,
        longestStreak: Math.max(journeyView.longest, saved?.longestStreak ?? 0),
        lastActiveDate: lastKept?.day ?? saved?.lastActiveDate ?? '',
      };
    }
    return {
      currentStreak: computed.currentStreak,
      longestStreak: Math.max(computed.currentStreak, saved?.longestStreak ?? 0),
      // Derived from the completions map, NOT computeStreak's lastActiveDate —
      // that returns TODAY whenever the streak is 0 (`lastActiveDate ||
      // todayKey`), so the `||` fallbacks here were dead and a dormant student
      // read as active today. The GC loader derives it the same way.
      lastActiveDate: lastActiveDateFrom(completions) ?? saved?.lastActiveDate ?? '',
    };
  }, [rawProgressDoc, timetableCompletions, studentProfile?.restDays, journeyView]);

  const reloadProgress = useCallback(() => {
    setReloadVersion(v => v + 1);
  }, []);

  const addStudySession = useCallback((record: StudySessionRecord) => {
    setSessionsFromSubcollection(current => [...current.filter(item => item.id !== record.id), record]);
  }, []);

  // Retry any session a previous page queued but never saw saved (an iPad
  // reload between "log" and Firestore's acknowledgement), then re-read.
  useEffect(() => {
    if (!user?.uid || user.uid === DEMO_STUDENT_UID) return;
    let cancelled = false;
    flushPendingStudySessions(user.uid).then(saved => {
      if (!cancelled && saved > 0) setReloadVersion(v => v + 1);
    });
    return () => { cancelled = true; };
  }, [user?.uid]);

  useEffect(() => {
    rawProgressDocRef.current = rawProgressDoc;
  }, [rawProgressDoc]);

  const updateDemoProgress = useCallback((updater: (current: ProgressDocument) => ProgressDocument) => {
    if (user?.uid !== DEMO_STUDENT_UID) return;
    const next = updater(rawProgressDocRef.current);
    rawProgressDocRef.current = next;
    persistDemoStudentProgress(next);
    setRawProgressDoc(next);
    // Keep the convenience fields in the same React batch. Waiting for the
    // mirror effect below caused subject/timetable changes to show the old
    // value for one route transition and appear to revert.
    setUserProgress(extractModuleProgress(next));
    setStudentProfile((next.subjectProfile as StudentSubjectProfile) ?? null);
    setNorthStar((next.northStar as NorthStar) ?? null);
    setTimetableCompletions(next.timetableCompletions ?? {});
    setUnlockedAvatarSeeds(next.cosmeticUnlocks?.avatarSeeds ?? []);
    setUnlockedThemes(next.cosmeticUnlocks?.themeColors ?? []);
    setUnlockedCardStyles(next.cosmeticUnlocks?.cardStyles ?? []);
    setDismissedGuides(next.dismissedGuides ?? {});
  }, [user?.uid]);

  // Demo tools all update the shared raw document. Mirror its owned fields
  // into the context's convenience state immediately so Home, Journey and the
  // dashboard never show an older profile/timetable after leaving a tool.
  useEffect(() => {
    if (user?.uid !== DEMO_STUDENT_UID) return;
    setUserProgress(extractModuleProgress(rawProgressDoc));
    setStudentProfile((rawProgressDoc.subjectProfile as StudentSubjectProfile) ?? null);
    setNorthStar((rawProgressDoc.northStar as NorthStar) ?? null);
    setTimetableCompletions(rawProgressDoc.timetableCompletions ?? {});
    setUnlockedAvatarSeeds(rawProgressDoc.cosmeticUnlocks?.avatarSeeds ?? []);
    setUnlockedThemes(rawProgressDoc.cosmeticUnlocks?.themeColors ?? []);
    setUnlockedCardStyles(rawProgressDoc.cosmeticUnlocks?.cardStyles ?? []);
    setDismissedGuides(rawProgressDoc.dismissedGuides ?? {});
  }, [rawProgressDoc, user?.uid]);

  // Sync from auth loaded data (initial load). LoginPage can publish the user
  // before AuthContext has loaded that account's progress, so only a matching
  // loadedDataUid may enter this context.
  const syncedAuthKeyRef = useRef<string | null>(null);
  useEffect(() => {
    if (isLoadingAuth) return;

    const clearProgress = () => {
      setUserProgress({});
      setStudentProfile(null);
      setNorthStar(null);
      setTimetableCompletions({});
      setUnlockedAvatarSeeds([]);
      setUnlockedThemes([]);
      setUnlockedCardStyles([]);
      setDismissedGuides({});
      rawProgressDocRef.current = {};
      setRawProgressDoc({});
    };

    if (!user) {
      syncedAuthKeyRef.current = null;
      clearProgress();
      setProgressDataUid(null);
      setProgressDataStatus('pending');
      setProgressLoaded(true);
      return;
    }

    if (loadedDataUid !== user.uid || loadedDataStatus === 'pending') {
      syncedAuthKeyRef.current = null;
      clearProgress();
      setProgressDataUid(null);
      setProgressDataStatus('pending');
      setProgressLoaded(false);
      return;
    }

    const syncKey = `${user.uid}:${loadedDataStatus}`;
    if (syncedAuthKeyRef.current === syncKey) return;

    setUserProgress(loadedData.userProgress);
    setStudentProfile(loadedData.studentProfile);
    setNorthStar(loadedData.northStar);
    setTimetableCompletions(loadedData.timetableCompletions);
    setUnlockedAvatarSeeds(loadedData.unlockedAvatarSeeds);
    setUnlockedThemes(loadedData.unlockedThemes);
    setUnlockedCardStyles(loadedData.unlockedCardStyles);
    setDismissedGuides(loadedData.dismissedGuides);
    rawProgressDocRef.current = loadedData.rawProgressDoc;
    setRawProgressDoc(loadedData.rawProgressDoc);
    syncedAuthKeyRef.current = syncKey;
    setProgressDataUid(user.uid);
    setProgressDataStatus(loadedDataStatus);
    setProgressLoaded(true);
  }, [isLoadingAuth, user, loadedData, loadedDataUid, loadedDataStatus]);

  // Reload: re-fetch progress doc from Firestore when reloadVersion bumps.
  // Used after onboarding completion and any write that the GC/student app
  // wants to surface immediately.
  //
  // BUGFIX 2026-05-24: previously this effect only refreshed
  // rawProgressDoc + timetableCompletions, which meant a post-onboarding
  // reload would silently leave northStar / studentProfile / unlocks /
  // userProgress stuck at their pre-write values. The Journey view then
  // saw northStar=null and asked the user to set one again. Now we
  // refresh every cherry-picked field that came from loadedData.
  useEffect(() => {
    if (reloadVersion === 0 || !user?.uid) return;
    if (user.uid === DEMO_STUDENT_UID) return;
    let cancelled = false;
    getProgressDocument(user.uid).then(pd => {
      if (cancelled) return;
      if (pd) {
        rawProgressDocRef.current = pd;
        setRawProgressDoc(pd);
        // Cherry-picked field refresh (parity with initial sync above).
        setUserProgress(extractModuleProgress(pd));
        setStudentProfile((pd.subjectProfile as StudentSubjectProfile) ?? null);
        setNorthStar((pd.northStar as NorthStar) ?? null);
        setTimetableCompletions(pd.timetableCompletions || {});
        setUnlockedAvatarSeeds(pd.cosmeticUnlocks?.avatarSeeds || []);
        setUnlockedThemes(pd.cosmeticUnlocks?.themeColors || []);
        setUnlockedCardStyles(pd.cosmeticUnlocks?.cardStyles || []);
        setDismissedGuides(pd.dismissedGuides || {});
      }
      // A successful retry (including a valid empty document) can safely
      // establish the rank baseline that an initial failed read could not.
      setProgressDataUid(user.uid);
      setProgressDataStatus('loaded');
      setProgressLoaded(true);
    }).catch((e) => logError('ProgressContext.load', e));
    return () => { cancelled = true; };
  }, [reloadVersion, user?.uid]);

  // Load study sessions from the /progress/{uid}/sessions subcollection.
  // Re-runs on user change and on reloadProgress() bumps.
  useEffect(() => {
    if (!user?.uid) {
      setSessionsFromSubcollection([]);
      return;
    }
    if (user.uid === DEMO_STUDENT_UID) {
      setSessionsFromSubcollection([]);
      return;
    }
    let cancelled = false;
    const uid = user.uid;
    getStudySessions(uid)
      .then(records => {
        if (cancelled) return;
        // A re-read can race a session that is still being written; keep
        // queued sessions so they never vanish from the student's view.
        setSessionsFromSubcollection(withPendingStudySessions(uid, records));
      })
      .catch(err => {
        console.error('Failed to load study sessions:', err);
      });
    return () => { cancelled = true; };
  }, [user?.uid, reloadVersion]);

  // Typed accessors derived from the raw doc — see the interface comment.
  // studySessions is sourced from the /progress/{uid}/sessions subcollection
  // (loaded by the effect above). The legacy rawProgressDoc.studySessions
  // array is no longer written to and is ignored here.
  const studySessions = user?.uid === DEMO_STUDENT_UID
    ? rawProgressDoc.studySessions ?? NO_SESSIONS
    : sessionsFromSubcollection;
  const studyDebriefs: DebriefEntry[] = rawProgressDoc.studyDebriefs ?? NO_DEBRIEFS;
  const studyReflections: StudyReflection[] = rawProgressDoc.reflections ?? NO_REFLECTIONS;
  const topicMastery: TopicMasteryMap | undefined = rawProgressDoc.topicMastery ?? undefined;
  const topicMasteryV2 = useMemo(
    () => rawProgressDoc.topicMasteryV2?.schemaVersion === 2
      ? rawProgressDoc.topicMasteryV2
      : migrateTopicMastery(topicMastery, studentProfile?.examStartDate),
    [rawProgressDoc.topicMasteryV2, topicMastery, studentProfile?.examStartDate],
  );
  const unifiedMockResults: UnifiedMockResult[] = useMemo(
    () => reconcileMockResults(rawProgressDoc),
    [rawProgressDoc],
  );
  const questRewards: Record<string, string> = rawProgressDoc.questRewards ?? NO_QUEST_REWARDS;

  // One value object per real change. Built fresh on every render, it made each
  // provider render (a points prediction, the server's reply) re-render every
  // screen and the open tool. The setters from useState are stable.
  const value: ProgressContextValue = useMemo(() => ({
    userProgress,
    setUserProgress,
    studentProfile,
    setStudentProfile,
    northStar,
    setNorthStar,
    timetableCompletions,
    setTimetableCompletions,
    pointsData,
    streak,
    journey: journeyState,
    journeyView,
    sendJourneyEvent,
    previewJourneyEvent,
    unlockedAvatarSeeds,
    setUnlockedAvatarSeeds,
    unlockedThemes,
    setUnlockedThemes,
    unlockedCardStyles,
    setUnlockedCardStyles,
    dismissedGuides,
    setDismissedGuides,
    progressLoaded,
    progressDataUid,
    progressDataStatus,
    studySessions,
    addStudySession,
    studyDebriefs,
    studyReflections,
    topicMastery,
    topicMasteryV2,
    unifiedMockResults,
    questRewards,
    rawProgressDoc,
    updateDemoProgress,
    reloadProgress,
  }), [
    userProgress,
    studentProfile,
    northStar,
    timetableCompletions,
    pointsData,
    streak,
    journeyState,
    journeyView,
    sendJourneyEvent,
    previewJourneyEvent,
    unlockedAvatarSeeds,
    unlockedThemes,
    unlockedCardStyles,
    dismissedGuides,
    progressLoaded,
    progressDataUid,
    progressDataStatus,
    studySessions,
    addStudySession,
    studyDebriefs,
    studyReflections,
    topicMastery,
    topicMasteryV2,
    unifiedMockResults,
    questRewards,
    rawProgressDoc,
    updateDemoProgress,
    reloadProgress,
  ]);

  return <ProgressContext.Provider value={value}>{children}</ProgressContext.Provider>;
};

export default ProgressContext;
