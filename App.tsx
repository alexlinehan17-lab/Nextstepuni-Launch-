import { preparePlannedStudy } from './services/plannedStudyLaunch';

/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
*/

import React, { useState, useEffect, useRef, useCallback, useMemo } from 'react';
import { createPortal } from 'react-dom';
import { House, Compass, ChartNoAxesColumn, Timer, Map as MapIcon } from 'lucide-react';
import { MobileProfileSheet } from './components/UserProfileMenu';
import NextStepUniSidebar from './components/navigation/NextStepUniSidebar';
import { type CategoryType } from './components/KnowledgeTree';
import AppRouter from './components/AppRouter';
import OfflineBanner from './components/OfflineBanner';
import CommandPalette, { TOOL_TITLES } from './components/CommandPalette';
import ShortcutsOverlay from './components/ShortcutsOverlay';
import { recordVisit } from './components/lastVisited';
import SettingsModal from './components/SettingsModal';
import YearTransitionFlow from './components/YearTransitionFlow';
import { type YearGroup, type StudentSubject } from './components/subjectData';
import { type PastJCData } from './types';
import StudyPassportModal from './components/StudyPassportModal';
import { db } from './firebase';
import { doc, setDoc, writeBatch } from 'firebase/firestore';
import { type ModuleProgress, type NorthStar } from './types';
import { createDirectionProfile } from './services/directionProfile';
import { useToast } from './components/Toast';
import { ALL_COURSES, categoryTitles } from './courseData';
import { filterCoursesForStudent } from './utils/courseVisibility';
import { saveInBackground } from './utils/firestoreWrite';
import { useSettings } from './hooks/useSettings';
import { useTodaysFocus } from './hooks/useTodaysFocus';
import { useStrategyMastery } from './hooks/useStrategyMastery';
import { useWeeklyChallenge } from './hooks/useWeeklyChallenge';
import { useRecommendation } from './hooks/useRecommendation';
import { useQuests } from './hooks/useQuests';
import './utils/bootParams'; // eager URL snapshot for deep-link params (must run before NavigationContext rewrites the URL)
import AchievementToast from './components/AchievementToast';
import RankUpModal from './components/RankUpModal';
import StreakCelebration from './components/StreakCelebration';
import { useGamification } from './hooks/useGamification';
import { type AthleteRank, type AchievementDefinition } from './gamificationConfig';
import { type StudentSubjectProfile } from './components/subjectData';
import NorthStarEditModal from './components/NorthStarEditModal';
import ChangeSubjectsModal from './components/ChangeSubjectsModal';
import { POINTS, isModuleJustCompleted, isCategoryJustCompleted } from './journeyPointsConfig';
import { SettingsContext } from './contexts/SettingsContext';
import { useAuth } from './contexts/AuthContext';
import { isSchoolStaff } from './utils/authUtils';
import { useNavigation } from './contexts/NavigationContext';
import { useProgress } from './contexts/ProgressContext';
import { saveModuleProgress } from './services/progressRepository';
import { canMountStudentChrome, shouldShowStudentChrome, shouldShowStudentSidebar } from './utils/studentChrome';
import { isRankBaselineReady, observeRankForSession, type RankUpTracker } from './utils/rankUpTransition';
import { isProgressReadyForUser } from './utils/progressHydration';
import { DEMO_STUDENT_UID } from './data/devStudent';
import SiteGuide, { type GuideAction } from './components/SiteGuide';
import FeedbackModal from './components/FeedbackModal';
import { useMobileAppDesign } from './hooks/useMobileAppDesign';
import './components/mobile-editorial.css';
import { trackProgrammeEvent } from './utils/programmeAnalytics';
import { StudySessionProvider } from './contexts/StudySessionContext';
import StudyMiniTimer from './components/study/StudyMiniTimer';
import { onNotificationOpen } from './services/notifications';
import './services/studyTimerDemo'; // inert unless a DEBUG native build asks (simulator checks)
import { TabBar, type TabBarItem } from './components/ui/Bars';
import { placeOf, type PlaceId } from './utils/places';

/* ── Mobile Bottom Navigation Bar ── */
interface MobileBottomNavProps {
  viewState: string;
  activeTool: string | null;
  onGoHome: () => void;
  onGoToProgress: () => void;
  onGoToStudy: () => void;
  onGoToJourney: () => void;
  onGoToInnovationZone: () => void;
}

/** The phone's five places, drawn by the shared tab bar (navigation.md, "Tab
 *  bar"): outline icons, the current place in ink with its short ink mark.
 *  Which place is current comes from utils/places.ts, the one answer the
 *  sidebar and the top bar also use. */
const MobileBottomNav: React.FC<MobileBottomNavProps> = ({ viewState, activeTool, onGoHome, onGoToProgress, onGoToStudy, onGoToJourney, onGoToInnovationZone }) => {
  const mobileAppDesign = useMobileAppDesign();
  const places: TabBarItem<PlaceId>[] = [
    { id: 'tree', label: 'Home', icon: House },
    { id: 'dashboard', label: 'Progress', icon: ChartNoAxesColumn },
    { id: 'study-session', label: 'Study', icon: Timer },
    { id: 'my-journey', label: 'Journey', icon: MapIcon },
    { id: 'innovation-zone', label: 'Launch', icon: Compass, coach: mobileAppDesign ? 'launchpad' : undefined },
  ];
  const go: Record<PlaceId, () => void> = {
    tree: onGoHome, dashboard: onGoToProgress, 'study-session': onGoToStudy,
    'my-journey': onGoToJourney, 'innovation-zone': onGoToInnovationZone,
  };

  // Portaled to document.body so the nav stays viewport-anchored even when an
  // ancestor (e.g. PullToRefresh) applies a transform, which would otherwise
  // re-anchor position: fixed to the transformed wrapper. The wrapper pins it
  // to the glass; the bar itself owns the home-indicator space (frame-foot).
  return createPortal(
    <div className="editorial-bottom-nav fixed bottom-0 left-0 right-0 z-[var(--z-tabbar)] md:hidden">
      <TabBar label="Main navigation" items={places} current={placeOf({ viewState, activeTool })} onSelect={id => go[id]()} />
    </div>,
    document.body
  );
};

/* LoginPage extracted to components/LoginPage.tsx */

// ─── Remaining inline components ────────────────────────────

const _LoginPageRemoved = null; // placeholder to keep line references stable
if (_LoginPageRemoved) { /* never reached */ }

/* The following components (UserProfile, MobileProfileSheet, etc.) remain inline */

// ─── UserProfile component starts here ──────────────────────

// NOTE: The old LoginPage was here (530 lines). It's now at components/LoginPage.tsx

// (LoginPage code removed — now in components/LoginPage.tsx)
// The next component below is the inline UserProfile.

/** A handler whose identity never changes but which always runs this render's version, so
 *  passing it to the memoised AppRouter does not re-render the screen on every App render.
 *  For event handlers only (the same render-time ref as `openStudyFromNotification`). */
function useStableHandler<A extends unknown[], R>(handler: (...args: A) => R): (...args: A) => R {
  const latest = useRef(handler);
  latest.current = handler;
  return useCallback((...args: A) => latest.current(...args), []);
}

const App: React.FC = () => {
  const { showToast } = useToast();
  const nav = useNavigation();
  const { viewState, currentCategory, currentModuleId, cameFromJourney: _cameFromJourney, activeTool } = nav.state;
  const [journeyResult, setJourneyResult] = useState<{ endingId: string; finalStats?: any } | null>(null);
  const { user, authResolved, needsOnboarding, handleLogout, markOnboardingComplete, markOnboardingNeeded, patchUser } = useAuth();
  const lastMeasuredRouteRef = useRef<string | null>(null);

  // Progress state from context
  const progress = useProgress();
  const {
    userProgress, setUserProgress,
    studentProfile, setStudentProfile,
    northStar, setNorthStar,
    timetableCompletions,
    pointsData, streak,
    setUnlockedAvatarSeeds,
    unlockedThemes, setUnlockedThemes,
    unlockedCardStyles, setUnlockedCardStyles,
    dismissedGuides, setDismissedGuides,
    progressLoaded, progressDataUid, progressDataStatus,
    studySessions, studyDebriefs, studyReflections,
    topicMasteryV2, unifiedMockResults,
    rawProgressDoc, updateDemoProgress, reloadProgress,
  } = progress;
  // Live mirror of studentProfile, for rollbacks that may run long after the
  // handler returned. A queued Firestore write can be rejected minutes later,
  // and a rollback closure captured at call time would otherwise clobber
  // whatever the student has done since.
  const studentProfileRef = useRef(studentProfile);
  useEffect(() => { studentProfileRef.current = studentProfile; }, [studentProfile]);

  useEffect(() => {
    const saved = rawProgressDoc['journey-simulator'] as { endingId?: string; finalStats?: any } | undefined;
    setJourneyResult(saved?.endingId ? { ...saved, endingId: saved.endingId } : null);
  }, [rawProgressDoc]);

  const handleJourneyComplete = useCallback((result: { endingId: string; finalStats?: any } | null) => {
    setJourneyResult(result);
    if (user?.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({ ...current, 'journey-simulator': result }));
    }
  }, [updateDemoProgress, user?.uid]);

  // Settings is a page now (agreed 26 Nov 2026), with its own place in the
  // navigation (?view=settings): opening it navigates there, and its Back
  // returns to where the student came from.
  const setSettingsOpen = useCallback((open: boolean) => { if (open) nav.navigateToSettings(); }, [nav]);
  const [siteGuideOpen, setSiteGuideOpen] = useState(false);
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [passportOpen, setPassportOpen] = useState(false);
  const [northStarEditOpen, setNorthStarEditOpen] = useState(false);
  const [changeSubjectsOpen, setChangeSubjectsOpen] = useState(false);
  // Phase 8: forward year-progression state. yearTransitionOpen drives
  // the YearTransitionFlow modal (quiet bump / TY-or-5th picker /
  // graduate confirm). transitionToSeniorMode triggers the re-onboarding
  // flow after a successful JC→senior crossover — the Onboarding shell
  // reads it and starts at step 5 (Subjects) instead of step 1.
  const [yearTransitionOpen, setYearTransitionOpen] = useState(false);
  const [transitionToSeniorMode, setTransitionToSeniorMode] = useState(false);
  const [mobileProfileOpen, setMobileProfileOpen] = useState(false);
  const [timetableBlockContext, setTimetableBlockContext] = useState<{ subject: string; sessionType: 'new-learning' | 'practice' | 'revision'; durationMinutes: number; dateKey: string; blockId: string } | null>(null);
  const [unreadNotificationCount, setUnreadNotificationCount] = useState(0);
  const handleAvatarChange = useCallback((avatar: string) => patchUser({ avatar }), [patchUser]);
  const { settings, updateSetting, isLoaded: _settingsLoaded } = useSettings(user?.uid, user?.avatar, handleAvatarChange);
  const { recommendation } = useTodaysFocus(userProgress, ALL_COURSES);

  // Gamification
  const gamificationHook = useGamification({
    uid: user?.uid,
    userProgress,
    pointsData,
    streak,
    northStar,
    curriculumLevel: user?.curriculumLevel,
  });
  // The hook returns a new object each render; its parts are stable, so hold one object per change.
  const gamification = useMemo(() => gamificationHook, [
    gamificationHook.state, gamificationHook.isLoaded, gamificationHook.checkAndUnlockAchievements,
    gamificationHook.updateWeeklyGoalProgress, gamificationHook.recordPersonalBest, gamificationHook.reload,
  ]);
  const [toastQueue, setToastQueue] = useState<AchievementDefinition[]>([]);
  const [currentToast, setCurrentToast] = useState<AchievementDefinition | null>(null);
  const [rankUpModal, setRankUpModal] = useState<AthleteRank | null>(null);
  const rankUpTrackerRef = useRef<RankUpTracker>({ uid: null, rank: null });
  const [streakCelebration, setStreakCelebration] = useState<number | null>(null);
  const lastStreakRef = useRef(0);

  // Process toast queue
  useEffect(() => {
    if (currentToast) return;
    if (toastQueue.length === 0) return;
    const next = toastQueue[0];
    setToastQueue(q => q.slice(1));
    setCurrentToast(next);
  }, [toastQueue, currentToast]);

  // Detect rank changes within one authenticated student session. Loading a
  // saved points total on login establishes the baseline; logout or switching
  // accounts resets it. This avoids treating auth hydration as a rank-up.
  useEffect(() => {
    const trackingUid = user && !user.isAdmin && !isSchoolStaff(user.role) ? user.uid : null;
    const persistedPointsValue = rawProgressDoc.pointsData?.totalEarned;
    const persistedPoints = typeof persistedPointsValue === 'number' && Number.isFinite(persistedPointsValue)
      ? persistedPointsValue
      : 0;
    const previousUid = rankUpTrackerRef.current.uid;
    const observation = observeRankForSession(
      rankUpTrackerRef.current,
      trackingUid,
      gamification.state.currentRank,
      isRankBaselineReady(
        trackingUid,
        progressDataUid,
        progressDataStatus === 'loaded',
        gamification.isLoaded,
        gamification.state.totalPointsEarned,
        persistedPoints,
      ),
    );
    rankUpTrackerRef.current = observation.tracker;

    if (previousUid !== trackingUid) {
      setRankUpModal(null);
    }
    if (observation.rankUp && trackingUid) {
      setRankUpModal(observation.rankUp);
      // Meadow rewards are claimed transactionally when the island opens.
    }
  }, [
    user,
    progressDataUid,
    progressDataStatus,
    rawProgressDoc.pointsData?.totalEarned,
    gamification.state.currentRank,
    gamification.state.totalPointsEarned,
    gamification.isLoaded,
  ]);

  // Detect streak milestones
  useEffect(() => {
    const milestones = [3, 7, 14, 21, 30, 50, 100];
    const current = streak.currentStreak;
    const last = lastStreakRef.current;
    if (current > last && milestones.includes(current)) {
      setStreakCelebration(current);
    }
    lastStreakRef.current = current;
  }, [streak.currentStreak]);

  // Shared with the GC dashboard via utils/courseVisibility — the GC must
  // score a student against the modules that student can actually open, not
  // the full catalogue. Do not re-inline this.
  const studentCourses = useMemo(
    () => filterCoursesForStudent(ALL_COURSES, user?.curriculumLevel, studentProfile),
    [studentProfile, user?.curriculumLevel],
  );

  const strategyMasteryHook = useStrategyMastery(user?.uid, userProgress, studentCourses);
  const strategyMastery = useMemo(() => strategyMasteryHook,
    [strategyMasteryHook.masteryMap, strategyMasteryHook.isLoaded, strategyMasteryHook.recompute]);
  const weeklyChallengeHook = useWeeklyChallenge(user?.uid);
  const weeklyChallenge = useMemo(() => weeklyChallengeHook, [
    weeklyChallengeHook.challenge, weeklyChallengeHook.current, weeklyChallengeHook.isCompleted, weeklyChallengeHook.isClaimed,
    weeklyChallengeHook.isLoaded, weeklyChallengeHook.claimReward, weeklyChallengeHook.reload,
  ]);
  const { recommendation: smartRec } = useRecommendation(user?.uid, userProgress, studentCourses, streak, studentProfile, timetableCompletions);
  const { questState, claimReward: claimQuestReward, reload: reloadQuest } = useQuests(user?.uid, userProgress, studentCourses, streak, studentProfile, timetableCompletions);

  const completedCount = studentCourses.filter(c => {
    const p = userProgress[c.id];
    return p && p.unlockedSection >= c.sectionsCount;
  }).length;

  // History state is now managed by NavigationContext (URL sync + pushState).

  // Redirect to onboarding for users without a subject profile.
  // Gated on authResolved AND progressLoaded to prevent redirect during initial load.
  useEffect(() => {
    if (authResolved && progressLoaded && user && !user.isAdmin && !isSchoolStaff(user.role) && needsOnboarding && viewState === 'tree') {
      nav.navigateToOnboarding();
    }
  }, [authResolved, progressLoaded, user, needsOnboarding, viewState]);

  // Auth state is managed by AuthContext — see contexts/AuthContext.tsx
  // handleLoginSuccess and handleLogout come from useAuth()

  // Record the student's last-visited module/tool for the home page
  // "Pick up where you left off" card. Watching nav state catches every
  // entry path (tiles, command palette, deep links). Tools that know more
  // (e.g. Paper Trail's subject/year) overwrite with a richer record.
  useEffect(() => {
    if (!user || user.isAdmin || isSchoolStaff(user.role)) return;
    let routeKey: string | null = null;
    if (viewState === 'module' && currentModuleId) {
      const course = ALL_COURSES.find(c => c.id === currentModuleId);
      if (course) {
        routeKey = `module:${course.id}`;
        recordVisit(user.uid, { kind: 'module', id: course.id, label: course.title });
      }
    } else if (viewState === 'innovation-zone' && activeTool && TOOL_TITLES[activeTool]) {
      routeKey = `tool:${activeTool}`;
      recordVisit(user.uid, { kind: 'tool', id: activeTool, label: TOOL_TITLES[activeTool] });
    }
    if (!routeKey) {
      lastMeasuredRouteRef.current = null;
      return;
    }
    if (lastMeasuredRouteRef.current === routeKey) return;
    lastMeasuredRouteRef.current = routeKey;
    if (user.uid === DEMO_STUDENT_UID) return;
    if (routeKey.startsWith('module:')) {
      trackProgrammeEvent('module_started', { moduleId: routeKey.slice(7), source: 'module' });
    } else {
      trackProgrammeEvent('feature_started', { featureId: routeKey.slice(5), source: 'launchpad' });
    }
  }, [viewState, currentModuleId, activeTool, user]);

  const handleProgressUpdate = async (moduleId: string, newProgress: ModuleProgress) => {
    if (!user || user.isAdmin) return;

    const prevModuleProgress = userProgress[moduleId];
    const prevSection = prevModuleProgress?.unlockedSection ?? 0;
    const newSection = newProgress.unlockedSection;

    // Optimistic update — rolled back in catch if the write fails
    setUserProgress(prev => ({ ...prev, [moduleId]: newProgress }));

    try {
      // Compute points to award (pure computation, no Firestore reads)
      let pointsToAward = 0;
      if (newSection > prevSection) {
        const sectionsUnlocked = newSection - prevSection;
        pointsToAward = sectionsUnlocked * POINTS.SECTION_COMPLETE;

        const course = ALL_COURSES.find(c => c.id === moduleId);
        if (course) {
          if (isModuleJustCompleted(newSection, course.sectionsCount) && !isModuleJustCompleted(prevSection, course.sectionsCount)) {
            pointsToAward += POINTS.MODULE_COMPLETE_BONUS;
            if (user.uid !== DEMO_STUDENT_UID) {
              trackProgrammeEvent('module_completed', { moduleId, source: 'module' });
            }
          }
          const updatedProgress = { ...userProgress, [moduleId]: newProgress };
          if (isCategoryJustCompleted(moduleId, updatedProgress, ALL_COURSES)) {
            const wasComplete = isCategoryJustCompleted(moduleId, userProgress, ALL_COURSES);
            if (!wasComplete) {
              pointsToAward += POINTS.CATEGORY_COMPLETE_BONUS;
            }
          }
        }
      }

      // Save progress + award points atomically via setDoc merge.
      // increment() is resolved server-side — no read needed, no cache staleness,
      // concurrent section completions can't clobber each other's points.
      // Fired, not awaited. Awaiting meant a student working through a module
      // on bad wifi got no points, no achievement toasts and no weekly-goal
      // credit — everything below sat behind a promise that never settles
      // offline. The write itself queues and flushes on reconnect, and
      // increment() is still resolved server-side at flush time, so concurrent
      // section completions remain safe.
      if (user.uid === DEMO_STUDENT_UID) {
        updateDemoProgress(current => ({
          ...current,
          [moduleId]: newProgress,
          ...(pointsToAward > 0 ? {
            pointsData: {
              ...current.pointsData,
              totalEarned: (current.pointsData?.totalEarned ?? 0) + pointsToAward,
            },
          } : {}),
        }));
      } else {
        saveInBackground(
          saveModuleProgress(user.uid, moduleId, newProgress, pointsToAward),
          'App.saveModuleProgress',
          // Roll back optimistic update — restore the full previous object, not a minimal stub
          () => setUserProgress(prev => ({ ...prev, [moduleId]: prevModuleProgress ?? { unlockedSection: 0 } })),
        );
      }

      // Resume-only checkpoints must not rerun rewards or mastery calculations.
      if (newSection === prevSection) return;
      pointsData.reload();

      if (newSection > prevSection) {
        const sectionsUnlocked = newSection - prevSection;
        gamification.updateWeeklyGoalProgress('sections', sectionsUnlocked);
      }

      // Check for newly unlocked achievements (after points have been written)
      const newAchievements = await gamification.checkAndUnlockAchievements();
      if (newAchievements.length > 0) {
        setToastQueue(q => [...q, ...newAchievements]);
      }
      gamification.reload();
    } catch (error) {
      console.error("Failed to save progress:", error);
      showToast('Couldn\'t save your progress — please try again', 'error');
      // Roll back optimistic update — restore the full previous object, not a minimal stub
      setUserProgress(prev => ({ ...prev, [moduleId]: prevModuleProgress ?? { unlockedSection: 0 } }));
    }
  };

  const _handleSelectCategory = (category: CategoryType) => {
    nav.navigateToCategory(category);
  };

  const handleSelectModule = (moduleId: string) => {
    // JC click interception (Phase 4): if the user is JC and the target
    // module is tagged `jcStatus: 'coming-soon'`, route to the placeholder
    // screen instead of opening the senior LC module body.
    if (user?.curriculumLevel === 'junior') {
      const course = ALL_COURSES.find(c => c.id === moduleId);
      if (course?.jcStatus === 'coming-soon') {
        nav.navigateToJCComingSoon(moduleId);
        return;
      }
    }
    nav.navigateToModule(moduleId, viewState, currentCategory);
  };

  const handleGoToInnovationZone = () => { nav.navigateToInnovationZone(); };

  const handleGoToDashboard = () => { nav.navigateToDashboard(); };

  const _handleGoToLearningPaths = () => { nav.navigateToLearningPaths(); };

  const handleGoToJourney = () => { nav.navigateToJourney(); };

  const handleGoToStudy = () => {
    setTimetableBlockContext(null);
    nav.navigateToStudySession();
  };

  // Tapping "Time's up" brings the student back to the study room, including
  // a tap that launched the app (onNotificationOpen holds it until now).
  const openStudyFromNotification = useRef(handleGoToStudy);
  openStudyFromNotification.current = handleGoToStudy;
  useEffect(() => onNotificationOpen(route => {
    if (route === 'study-session') openStudyFromNotification.current();
  }), []);

  const handleStudyFromTimetable = useCallback((block: { subject: string; sessionType: 'new-learning' | 'practice' | 'revision'; durationMinutes: number; dateKey: string; blockId: string }) => {
    if(user?.uid)preparePlannedStudy(user.uid,block.blockId,block.dateKey);
    setTimetableBlockContext(block);
    nav.navigateToStudySession();
  }, [nav,user?.uid]);

  const handleGoToInsights = useCallback(() => { nav.navigateToInsights(); }, [nav]);

  const handleGoHome = () => { nav.navigateToTree(); };

  const handleGuideGo = useCallback((action: GuideAction) => {
    if (action === 'modules') nav.navigateToModules();
    else if (action === 'learning-paths') nav.navigateToLearningPaths();
    else if (action === 'launchpad') nav.navigateToInnovationZone();
    else if (action === 'dashboard') nav.navigateToDashboard();
    else if (action === 'study') nav.navigateToStudySession();
    else if (action === 'journey') nav.navigateToJourney();
    else if (action.startsWith('tool:')) nav.navigateToInnovationZone(action.slice(5));
  }, [nav]);

  const handleOnboardingComplete = async (profile: StudentSubjectProfile, northStarData?: NorthStar, essentialsMode?: boolean) => {
    if (!user) return;

    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({
        ...current,
        subjectProfile: profile,
        onboardingSkippedAt: null,
        ...(northStarData ? {
          northStar: northStarData,
          directionProfile: createDirectionProfile(northStarData),
        } : {}),
      }));
      setStudentProfile(profile);
      if (northStarData) setNorthStar(northStarData);
      patchUser({
        yearGroup: profile.yearGroup,
        curriculumLevel: profile.curriculumLevel,
      });
      if (essentialsMode !== undefined) updateSetting('essentialsMode', essentialsMode);
      if (transitionToSeniorMode) {
        setTransitionToSeniorMode(false);
        showToast('Welcome to senior cycle!', 'success');
      }
      markOnboardingComplete();
      nav.navigateToTree();
      return;
    }
    // These writes are fired, NOT awaited.
    //
    // Awaiting them stranded any student who finished onboarding without a
    // live connection: with persistentLocalCache a setDoc promise settles only
    // on server acknowledgement, so offline it never resolves and never
    // rejects. markOnboardingComplete() — the only thing that clears
    // AppRouter's needsOnboarding gate — sat after the await, so the student
    // tapped the final button and NOTHING happened: no navigation, no error,
    // no spinner, and the catch below could never fire. The offline banner
    // doesn't rescue it either, because it keys off navigator.onLine, which
    // stays true on captive-portal school wifi — exactly the case that hangs.
    //
    // The writes themselves are safe: Firestore applies them to the local
    // cache immediately and flushes them on reconnect. A rejection here is a
    // REAL failure (rules, quota, malformed data), and only then do we roll
    // back and return the student to onboarding — keeping the 2026-05-23
    // lesson that a student must never end up "onboarded" with no profile.
    const previousProfile = studentProfile;
    const previousNorthStar = northStar;
    const previousYearGroup = user.yearGroup;
    const previousCurriculumLevel = user.curriculumLevel;

    let rolledBack = false;
    const rollback = (err: unknown) => {
      if (rolledBack) return;
      rolledBack = true;
      // A queued write can be rejected minutes later, long after the student
      // has moved on. Only unwind if THIS profile is still the live one —
      // otherwise we'd clobber a newer, successful onboarding and yank them
      // out of whatever they were doing.
      if (studentProfileRef.current !== profile) {
        console.error('Onboarding save rejected after the profile moved on:', err);
        showToast('An earlier change could not be saved.', 'error');
        return;
      }
      console.error('Failed to save subject profile:', err);
      // Surface the actual Firebase error so silent bugs (rules rejection,
      // App Check, quota, malformed data) can't hide behind a generic
      // "check your connection" message.
      const rawMsg = err instanceof Error ? err.message : String(err);
      const trimmed = rawMsg.length > 120 ? rawMsg.slice(0, 120) + '…' : rawMsg;
      showToast(`Couldn't save: ${trimmed}`, 'error');
      setStudentProfile(previousProfile);
      setNorthStar(previousNorthStar);
      patchUser({ yearGroup: previousYearGroup, curriculumLevel: previousCurriculumLevel });
      // Re-raise the gate. markOnboardingComplete() has already run by the time
      // a rejection arrives, and it is one-way — without this the student stays
      // "onboarded" with no profile and AppRouter's gate is dead for the rest
      // of the session.
      markOnboardingNeeded();
      nav.navigateToOnboarding();
    };

    const progressDocRef = doc(db, 'progress', user.uid);
    const saveData: Record<string, any> = { subjectProfile: profile, onboardingSkippedAt: null };
    if (northStarData) {
      saveData.northStar = northStarData;
      saveData.directionProfile = createDirectionProfile(northStarData);
      setNorthStar(northStarData);
    }
    setDoc(progressDocRef, saveData, { merge: true }).catch(rollback);

    // Also save yearGroup + curriculumLevel to the users doc for GC dashboard
    // filtering and content gating (Phase 1 JC plumbing).
    if (profile.yearGroup) {
      const userDocRef = doc(db, 'users', user.uid);
      const userPatch: Record<string, any> = { yearGroup: profile.yearGroup };
      if (profile.curriculumLevel) userPatch.curriculumLevel = profile.curriculumLevel;
      setDoc(userDocRef, userPatch, { merge: true }).catch(rollback);
      // Mirror the write into the in-memory SessionUser so the rest of
      // the app (Settings → School Year, GC dashboard filters, etc.)
      // doesn't have to wait for the next sign-in to see the values.
      patchUser({
        yearGroup: profile.yearGroup,
        curriculumLevel: profile.curriculumLevel,
      });
    }
    // Save essentials mode preference to settings (use updateSetting to sync local state)
    if (essentialsMode !== undefined) {
      updateSetting('essentialsMode', essentialsMode);
    }
    // Trigger a Firestore re-fetch so local state matches the just-written
    // doc. Defensive against any setter drift between handleOnboardingComplete
    // and the next render — surfaced 2026-05-24 when JourneyView reported
    // northStar=null right after a successful onboarding. Safe offline: reads
    // resolve from the persistent cache, which already holds the write above.
    reloadProgress();
    // Phase 8: if this was a JC→senior re-onboarding, clear the
    // transition flag and show a celebratory toast. The flag-clear
    // hands control back to the regular fresh-mode flow for any
    // future re-runs (which wouldn't happen anyway).
    if (transitionToSeniorMode) {
      setTransitionToSeniorMode(false);
      showToast('Welcome to senior cycle!', 'success');
    }
    setStudentProfile(profile);
    markOnboardingComplete();
    nav.navigateToTree();
  };

  const handleNorthStarSave = async (ns: NorthStar) => {
    setNorthStar(ns);
    if (!user) return;
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({
        ...current,
        northStar: ns,
        directionProfile: createDirectionProfile(ns),
      }));
      return;
    }
    try {
      const progressDocRef = doc(db, 'progress', user.uid);
      // setNorthStar already ran above — fire the write so an offline student
      // still keeps their North Star on screen.
      saveInBackground(setDoc(progressDocRef, { northStar: ns, directionProfile: createDirectionProfile(ns) }, { merge: true }), 'App.saveNorthStar');
    } catch (err) {
      console.error('Failed to save North Star:', err);
      showToast('Couldn\'t save — check your connection', 'error');
    }
  };

  const handleOnboardingSkip = () => {
    if (!user) return;
    const skippedAt = new Date().toISOString();
    markOnboardingComplete();
    nav.navigateToTree();
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({ ...current, onboardingSkippedAt: skippedAt }));
      return;
    }
    saveInBackground(
      setDoc(doc(db, 'progress', user.uid), { onboardingSkippedAt: skippedAt }, { merge: true }),
      'App.skipOnboarding',
      () => {
        markOnboardingNeeded();
        nav.navigateToOnboarding();
        showToast("We couldn't save that choice. Please try again.", 'error');
      },
    );
  };

  // ─── Phase 8: year-progression handlers ─────────────────────────────
  //
  // All three handlers write to users/{uid} (and progress/{uid} where
  // relevant), then trigger a ProgressContext reload so the next render
  // reflects the new authoritative Firestore state. The YearTransitionFlow
  // modal closes itself on completion.

  // Quiet bump: write the new yearGroup to users/{uid}, refresh local
  // SessionUser via AuthContext, brief celebratory toast. Curriculum
  // doesn't change for any of these transitions (1st→2nd, 2nd→3rd
  // stay junior; TY→5th, 5th→6th stay senior).
  const handleConfirmYearBump = async (next: YearGroup) => {
    if (!user) return;
    // Optimistic: patch the session first, then fire the write. Awaiting it
    // left the year-progression modal open forever offline — the promise never
    // settles, so neither patchUser nor the toast ever ran.
    const previousYearGroup = user.yearGroup;
    patchUser({ yearGroup: next });
    showToast(`Welcome to ${next === 'TY' ? 'TY' : next + ' Year'}!`, 'success');
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({
        ...current,
        subjectProfile: current.subjectProfile
          ? { ...current.subjectProfile, yearGroup: next }
          : current.subjectProfile,
      }));
      return;
    }
    saveInBackground(
      setDoc(doc(db, 'users', user.uid), { yearGroup: next }, { merge: true }),
      'App.confirmYearBump',
      () => {
        patchUser({ yearGroup: previousYearGroup });
        showToast('Couldn\'t update your year — please try again.', 'error');
      },
    );
  };

  // JC → senior crossover: archive JC data, clear active JC fields,
  // update yearGroup + curriculumLevel, then enter the re-onboarding
  // wrapper so the user picks fresh senior subjects/grades/NS.
  const handleConfirmJCtoSenior = async (target: 'TY' | '5th') => {
    if (!user || !studentProfile) return;
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => {
        const { subjectProfile: _profile, northStar: _northStar, ...rest } = current;
        return rest;
      });
      patchUser({ yearGroup: target, curriculumLevel: 'senior' });
      setStudentProfile(null);
      setNorthStar(null);
      setTransitionToSeniorMode(true);
      nav.navigateToOnboarding();
      return;
    }
    // Both writes are fired, not awaited. Awaiting them offline left the
    // student in the worst possible state: the modal stayed open, nothing
    // happened, and re-tapping re-ran the whole archive-and-clear. Because the
    // archive is built from CURRENT state, a half-applied retry could also
    // archive an already-cleared profile.
    //
    // Ordering matters here. The archive write must be issued BEFORE local
    // state is nulled, so `studentProfile` is still populated when we read it.
    // Both writes hit the local cache synchronously, so the archive is durable
    // (queued) before we clear anything — offline included.
    const now = new Date().toISOString();
    // 1. Build the PastJCData archive from the current active state.
    const archive: PastJCData = {
      transitionedAt: now,
      jcYearGroup: '3rd',
      jcSubjects: studentProfile.subjects.map((s: StudentSubject) => ({ ...s })),
      ...(northStar ? { jcNorthStar: northStar } : {}),
    };

    const previousProfile = studentProfile;
    const previousNorthStar = northStar;
    const previousYearGroup = user.yearGroup;
    const previousCurriculumLevel = user.curriculumLevel;
    let rolledBack = false;
    const rollback = (err: unknown) => {
      if (rolledBack) return;
      rolledBack = true;
      // Only unwind if the student is still mid-transition — a late rejection
      // must not drag them out of a re-onboarding they've since completed.
      if (studentProfileRef.current !== null) {
        console.error('JC->senior rejected after the profile moved on:', err);
        showToast('An earlier change could not be saved.', 'error');
        return;
      }
      console.error('Failed to transition to senior cycle:', err);
      showToast('Couldn\'t move you up a year — please try again.', 'error');
      setStudentProfile(previousProfile);
      setNorthStar(previousNorthStar);
      setTransitionToSeniorMode(false);
      patchUser({ yearGroup: previousYearGroup, curriculumLevel: previousCurriculumLevel });
      nav.navigateToTree();
    };

    // 2+3. ONE ATOMIC BATCH across both documents.
    //
    // These must not be two independent writes. The users doc carries the ONLY
    // copy of the JC archive; the progress doc write DESTROYS the live profile.
    // Issued separately, a rejected archive with a successful clear loses the
    // student's entire Junior Cycle subject list and North Star permanently —
    // and the rollback can't help, because it only restores React state while
    // reloadProgress() re-reads the cleared doc. A batch is all-or-nothing and
    // still queues offline as a single unit, so the offline fix is preserved.
    const batch = writeBatch(db);
    batch.set(doc(db, 'users', user.uid), {
      yearGroup: target,
      curriculumLevel: 'senior',
      pastJCData: archive,
    }, { merge: true });
    batch.set(doc(db, 'progress', user.uid), {
      subjectProfile: null,
      northStar: null,
    }, { merge: true });
    saveInBackground(batch.commit(), 'App.jcToSenior', rollback);
    patchUser({ yearGroup: target, curriculumLevel: 'senior' });
    // 4. Flip local state and open the transition re-onboarding shell.
    setStudentProfile(null);
    setNorthStar(null);
    setTransitionToSeniorMode(true);
    // Onboarding gate in AppRouter will catch needsOnboarding=true and
    // render Onboarding. The transitionToSeniorMode flag passes through
    // to switch the flow to Subjects → Grades → NS.
    // We need to mark onboarding as needed again so the gate fires.
    // markOnboardingNeeded is set via the progressDoc subjectProfile=null
    // write above; AuthContext's loadedData.needsOnboarding derives
    // from that, but it won't auto-refresh — trigger a reload. Safe offline:
    // reads resolve from the persistent cache, which holds the writes above.
    reloadProgress();
    nav.navigateToOnboarding();
  };

  // Graduation: write yearGroup='graduated'. No sign-out, no special
  // screen — the user retains full app access. Settings flips to the
  // soft post-LC label on next render.
  const handleConfirmGraduate = async () => {
    if (!user) return;
    const previousYearGroup = user.yearGroup;
    patchUser({ yearGroup: 'graduated' });
    showToast('Best of luck with what\'s next.', 'success');
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({
        ...current,
        subjectProfile: current.subjectProfile
          ? { ...current.subjectProfile, yearGroup: 'graduated' }
          : current.subjectProfile,
      }));
      return;
    }
    saveInBackground(
      setDoc(doc(db, 'users', user.uid), { yearGroup: 'graduated' }, { merge: true }),
      'App.confirmGraduate',
      () => {
        patchUser({ yearGroup: previousYearGroup });
        showToast('Couldn\'t update — please try again.', 'error');
      },
    );
  };

  const handleChangeSubjectsSave = async (profile: StudentSubjectProfile) => {
    setChangeSubjectsOpen(false);
    if (!user) { setStudentProfile(profile); return; }
    // Optimistic commit + rollback on a real rejection. Awaiting the write
    // before committing would hang forever offline — with persistentLocalCache
    // a setDoc promise settles only on server acknowledgement, so it neither
    // resolves nor rejects, and the student's subject change would silently do
    // nothing with no error shown. The write is still safe offline: Firestore
    // applies it locally at once and flushes it on reconnect.
    const previousProfile = studentProfile;
    setStudentProfile(profile);
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({ ...current, subjectProfile: profile }));
      showToast('Subjects updated.', 'success');
      return;
    }
    const progressDocRef = doc(db, 'progress', user.uid);
    setDoc(progressDocRef, { subjectProfile: profile }, { merge: true })
      .catch(err => {
        console.error('Failed to save updated subject profile:', err);
        showToast('Couldn\'t save your subjects — please try again', 'error');
        setStudentProfile(previousProfile);
      });
  };

  // "i cant change my exam date" (feedback, 16 Oct 2026). The date drives the
  // planner, countdowns and Mark Bank's scheduling, so it saves straight onto
  // the subject profile, optimistically, exactly like a subjects edit.
  const handleExamDateSave = (examStartDate: string) => {
    if (!studentProfile) return;
    const profile: StudentSubjectProfile = { ...studentProfile, examStartDate, updatedAt: new Date().toISOString() };
    if (!user) { setStudentProfile(profile); return; }
    const previousProfile = studentProfile;
    setStudentProfile(profile);
    if (user.uid === DEMO_STUDENT_UID) {
      updateDemoProgress(current => ({ ...current, subjectProfile: profile }));
      showToast('Exam date updated.', 'success');
      return;
    }
    setDoc(doc(db, 'progress', user.uid), { subjectProfile: profile }, { merge: true })
      .catch(err => {
        console.error('Failed to save exam date:', err);
        showToast('Couldn\'t save your exam date — please try again', 'error');
        setStudentProfile(previousProfile);
      });
  };

  const _handleBackToTree = () => { nav.goBack(); };

  const _handleBackToCategory = () => { nav.goBack(); };

  const handleDismissGuide = useCallback(async (guideId: string) => {
    const dismissedAt = new Date().toISOString();
    setDismissedGuides(prev => ({ ...prev, [guideId]: dismissedAt }));
    if (user?.uid) {
      if (user.uid === DEMO_STUDENT_UID) {
        updateDemoProgress(current => ({
          ...current,
          dismissedGuides: { ...current.dismissedGuides, [guideId]: dismissedAt },
        }));
        return;
      }
      try {
        saveInBackground(setDoc(doc(db, 'progress', user.uid),
          { dismissedGuides: { [guideId]: dismissedAt } },
          { merge: true }
        ), 'App.dismissGuide', undefined, { silent: true });
      } catch (err) {
        console.error('Failed to persist guide dismissal:', err);
        showToast('Couldn\'t save — check your connection', 'error');
      }
    }
  }, [user?.uid, showToast, updateDemoProgress]);

  // AppRouter owns the progress-hydration loading state so the account-setup
  // animation stays mounted continuously from registration into onboarding.
  // Keep every piece of student chrome gated here: mounting counters against
  // the logged-out snapshot would still make them animate from zero once the
  // matching account data arrives.
  const userProgressReady = user !== null
    && isProgressReadyForUser(user.uid, progressLoaded, progressDataUid);

  // AppRouter is memoised: every value below keeps its identity until it really changes, so a
  // sheet or guide opening here does not re-render the whole screen underneath.
  const stableProgressUpdate = useStableHandler(handleProgressUpdate);
  const stableOnboardingComplete = useStableHandler(handleOnboardingComplete);
  const stableOnboardingSkip = useStableHandler(handleOnboardingSkip);
  const stableExamDateSave = useStableHandler(handleExamDateSave);
  const openSiteGuide = useCallback(() => setSiteGuideOpen(true), []);
  const openFeedback = useCallback(() => setFeedbackOpen(true), []);
  const openMobileProfile = useCallback(() => setMobileProfileOpen(true), []);
  const { goBack, navigateToOnboarding } = nav;
  const settingsPage = useMemo(() => user ? (
      <SettingsModal
        isOpen
        onClose={goBack}
        settings={settings}
        updateSetting={updateSetting}
        userName={user.name}
        userSchool={user.school}
        userYearGroup={user.yearGroup ?? studentProfile?.yearGroup}
        hasStudyProfile={studentProfile !== null}
        hasNorthStar={northStar !== null}
        onStartProfileSetup={() => navigateToOnboarding()}
        onChangeSubjects={studentProfile ? () => setChangeSubjectsOpen(true) : undefined}
        onResetNorthStar={() => setNorthStarEditOpen(true)}
        onAdvanceYear={() => setYearTransitionOpen(true)}
        onLogout={handleLogout}
      />
    ) : null, [user, goBack, navigateToOnboarding, settings, updateSetting, studentProfile, northStar, handleLogout]);

  const routerProps = {
    studentProfile, userProgress, northStar, timetableCompletions,
    studySessions, studyDebriefs, studyReflections, topicMasteryV2, unifiedMockResults,
    pointsData, streak, settings, updateSetting,
    gamification, currentToast,
    setCurrentToast,
    studentCourses, completedCount, smartRec, questState,
    claimQuestReward, reloadQuest,
    recommendation, strategyMastery, weeklyChallenge,
    dismissedGuides, handleDismissGuide,
    timetableBlockContext, setTimetableBlockContext, handleStudyFromTimetable,
    journeyResult, setJourneyResult: handleJourneyComplete,
    handleOnboardingComplete: stableOnboardingComplete, handleOnboardingSkip: stableOnboardingSkip,
    transitionToSeniorMode, transitionTargetYear: (transitionToSeniorMode ? (user?.yearGroup === 'TY' ? 'TY' : '5th') : undefined) as 'TY' | '5th' | undefined,
    handleProgressUpdate: stableProgressUpdate,
    setSettingsOpen, setYearTransitionOpen, setPassportOpen, setChangeSubjectsOpen, setNorthStarEditOpen,
    handleExamDateSave: stableExamDateSave,
    setUnlockedAvatarSeeds,
    unlockedThemes, setUnlockedThemes,
    setUnlockedCardStyles,
    onOpenSiteGuide: openSiteGuide,
    onOpenFeedback: openFeedback,
    onOpenMobileProfile: openMobileProfile,
    hasUnreadNotifications: unreadNotificationCount > 0,
    settingsPage,
  };
  const settingsValue = useMemo(
    () => ({ settings, updateSetting, unlockedThemes, unlockedCardStyles }),
    [settings, updateSetting, unlockedThemes, unlockedCardStyles],
  );

  // One study session for the whole app, so the timer keeps counting while a
  // student uses Mark Bank, Paper Trail or the Topic Atlas (mini timer).
  const studyUid = user && !user.isAdmin && !isSchoolStaff(user.role) ? user.uid : undefined;

  // While a student must set a new password (a counsellor reset it), the student's own chrome (the tab bar,
  // the sidebar, the guide, the palette, the sheets and celebrations) stays unmounted: the step is the
  // whole screen and ends by logging out (area 9).
  return (
    <SettingsContext.Provider value={settingsValue}>
    <StudySessionProvider uid={studyUid} userProgress={userProgress} allCourses={studentCourses} roomOpen={viewState === 'study-session'} identityReady={authResolved}>
    <OfflineBanner />
    <div className="min-h-screen bg-white dark:bg-surface-canvas">
      {/* Achievements remain available while account controls live in the sidebar. */}
      {user && canMountStudentChrome(user, userProgressReady) && shouldShowStudentChrome(viewState) && !isSchoolStaff(user.role) && !user.isAdmin && (
        <div className="frame-float frame-float-top frame-float-left md:top-auto md:left-auto md:bottom-[calc(24px+var(--edge-bottom))] md:right-[calc(24px+var(--safe-right))] z-[150] pointer-events-none">
          <div className="pointer-events-auto">
            <AchievementToast
              achievement={currentToast}
              onDismiss={() => setCurrentToast(null)}
            />
          </div>
        </div>
      )}

      {user && canMountStudentChrome(user, userProgressReady) && shouldShowStudentSidebar(viewState) && !isSchoolStaff(user.role) && !user.isAdmin ? (
        <NextStepUniSidebar user={user} settings={settings} updateSetting={updateSetting}
          onLogout={handleLogout} onOpenSettings={() => setSettingsOpen(true)}
          onOpenPassport={() => setPassportOpen(true)} onOpenSiteGuide={() => setSiteGuideOpen(true)}
          onOpenFeedback={() => setFeedbackOpen(true)} onUnreadCountChange={setUnreadNotificationCount}
          onOpenDirection={() => (northStar ? nav.navigateToDirection() : setNorthStarEditOpen(true))}
          completedCount={completedCount} totalCount={studentCourses.length} unreadCount={unreadNotificationCount}>
          <AppRouter {...routerProps} />
        </NextStepUniSidebar>
      ) : <AppRouter {...routerProps} />}

      {user && canMountStudentChrome(user, userProgressReady) && !user.isAdmin && !isSchoolStaff(user.role) && (
        <>
          <SiteGuide open={siteGuideOpen} onClose={() => setSiteGuideOpen(false)} onGo={handleGuideGo} curriculumLevel={user?.curriculumLevel} />
          <FeedbackModal open={feedbackOpen} onClose={() => setFeedbackOpen(false)} context={{ surface: viewState }} />
        </>
      )}

      {/* Global QoL overlays — ⌘K jump-to + "?" shortcut card (students only) */}
      {user && canMountStudentChrome(user, userProgressReady) && !user.isAdmin && !isSchoolStaff(user.role) && viewState !== 'onboarding' && (
        <>
          <CommandPalette courses={studentCourses} curriculumLevel={user?.curriculumLevel} />
          <ShortcutsOverlay suppressQuestionKey={viewState === 'tree'} />
        </>
      )}

      {user && canMountStudentChrome(user, userProgressReady) && shouldShowStudentChrome(viewState) && !user.isAdmin && !isSchoolStaff(user.role) && (
        <MobileBottomNav
          viewState={viewState}
          activeTool={activeTool}
          onGoHome={handleGoHome}
          onGoToProgress={handleGoToDashboard}
          onGoToStudy={handleGoToStudy}
          onGoToJourney={handleGoToJourney}
          onGoToInnovationZone={handleGoToInnovationZone}
        />
      )}

      {user && canMountStudentChrome(user, userProgressReady) && !user.isAdmin && !isSchoolStaff(user.role) && (
        <MobileProfileSheet
          isOpen={mobileProfileOpen}
          onUnreadCountChange={setUnreadNotificationCount}
          onClose={() => setMobileProfileOpen(false)}
          user={user}
          onLogout={handleLogout}
          settings={settings}
          updateSetting={updateSetting}
          onOpenSettings={() => setSettingsOpen(true)}
          avatarOverride={settings.avatar}
          streak={streak}
          recommendation={recommendation}
          onSelectModule={handleSelectModule}
          onOpenPassport={() => setPassportOpen(true)}
          onGoToDashboard={handleGoToDashboard}
          onGoToInsights={handleGoToInsights}
          onGoToReferences={() => nav.navigateToAccreditation()}
          onGoToYearPlans={() => nav.navigateToYearPlans()}
          onGoToYourSetup={() => nav.navigateToYourSetup()}
          onOpenSiteGuide={() => setSiteGuideOpen(true)}
          onOpenFeedback={() => setFeedbackOpen(true)}
          completedCount={completedCount}
          totalCount={studentCourses.length}
          onOpenNorthStar={() => setNorthStarEditOpen(true)}
          hasNorthStar={northStar !== null}
          unlockedThemes={unlockedThemes}
        />
      )}

      {user && canMountStudentChrome(user, userProgressReady) && (
        <>
          <YearTransitionFlow
            isOpen={yearTransitionOpen}
            onClose={() => setYearTransitionOpen(false)}
            currentYearGroup={user?.yearGroup ?? studentProfile?.yearGroup}
            onConfirmBump={handleConfirmYearBump}
            onConfirmJCtoSenior={handleConfirmJCtoSenior}
            onConfirmGraduate={handleConfirmGraduate}
          />
          <StudyPassportModal
            isOpen={passportOpen}
            onClose={() => setPassportOpen(false)}
            userProgress={userProgress}
            allCourses={studentCourses}
            categoryTitles={categoryTitles}
            onSelectModule={moduleId => { setPassportOpen(false); handleSelectModule(moduleId); }}
          />
          <NorthStarEditModal
            isOpen={northStarEditOpen}
            onClose={() => setNorthStarEditOpen(false)}
            onSave={handleNorthStarSave}
            currentNorthStar={northStar}
            curriculumLevel={user?.curriculumLevel}
          />
          {studentProfile && (
            <ChangeSubjectsModal
              isOpen={changeSubjectsOpen}
              onClose={() => setChangeSubjectsOpen(false)}
              onSave={handleChangeSubjectsSave}
              currentProfile={studentProfile}
            />
          )}
        </>
      )}

      {/* Gamification overlays */}
      {canMountStudentChrome(user, userProgressReady) && (
        <RankUpModal
          isOpen={rankUpModal !== null}
          newRank={rankUpModal}
          onClose={() => setRankUpModal(null)}
          onGoToJourney={() => { setRankUpModal(null); handleGoToJourney(); }}
        />
      )}

      {/* Streak celebration */}
      {canMountStudentChrome(user, userProgressReady) && (
        <StreakCelebration
          streakCount={streakCelebration ?? 0}
          isOpen={streakCelebration !== null}
          onDismiss={() => setStreakCelebration(null)}
          avatar={settings.avatar || user?.avatar}
          weekDays={(() => {
            const today = new Date();
            const currentDayIdx = today.getDay() === 0 ? 6 : today.getDay() - 1;
            return [0,1,2,3,4,5,6].map(i => {
              const d = new Date(today);
              d.setDate(today.getDate() - (currentDayIdx - i));
              const key = d.toISOString().split('T')[0];
              return (timetableCompletions?.[key]?.length ?? 0) > 0;
            });
          })()}
        />
      )}

      {studyUid && userProgressReady && viewState !== 'study-session' && viewState !== 'onboarding' && (
        <StudyMiniTimer onOpen={handleGoToStudy} view={viewState} />
      )}
    </div>
    </StudySessionProvider>
    </SettingsContext.Provider>
  );
};

export default App;
