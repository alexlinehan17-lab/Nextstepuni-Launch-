/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { doc, getDoc } from 'firebase/firestore';
import { db } from '../firebase';
import { saveInBackground } from '../utils/firestoreWrite';
import { useProgress } from '../contexts/ProgressContext';
import { type UserProgress, type NorthStar, type IslandState } from '../types';
import { type StreakData } from './useStreak';
import { type PointsData } from '../contexts/ProgressContext';
import {
  type GamificationState,
  type GamificationFirestoreData,
  type PersonalBests,
  type AchievementDefinition,
  DEFAULT_GAMIFICATION_DATA,
  DEFAULT_PERSONAL_BESTS,
  getRankForPoints,
  getNextRank,
  getRankProgress,
  getWeekStartDate,
} from '../gamificationConfig';
import { getAchievementsForCurriculum } from '../achievementData';
import { ALL_COURSES } from '../courseData';
import { type TimetableCompletions } from '../components/subjectData';
import { saveGamificationFields, unlockAchievements } from '../services/progressRepository';
import { type CurriculumLevel } from '../utils/authUtils';
import { DEMO_STUDENT_UID } from '../data/devStudent';

interface UseGamificationOptions {
  uid?: string;
  userProgress: UserProgress;
  pointsData: PointsData & { reload: () => void };
  streak: StreakData;
  northStar: NorthStar | null;
  curriculumLevel?: CurriculumLevel;
}

interface UseGamificationReturn {
  state: GamificationState;
  isLoaded: boolean;
  checkAndUnlockAchievements: () => Promise<AchievementDefinition[]>;
  updateWeeklyGoalProgress: (metric: 'sections' | 'sessions' | 'reflections', incrementBy?: number) => Promise<void>;
  recordPersonalBest: (type: keyof PersonalBests, value: number) => Promise<void>;
  reload: () => void;
}

export function useGamification({
  uid,
  userProgress,
  pointsData,
  streak,
  northStar,
  curriculumLevel = 'senior',
}: UseGamificationOptions): UseGamificationReturn {
  const { rawProgressDoc, progressLoaded, updateDemoProgress, journeyView } = useProgress();
  const isDemo = uid === DEMO_STUDENT_UID;
  const [gamificationData, setGamificationData] = useState<GamificationFirestoreData>({ ...DEFAULT_GAMIFICATION_DATA });
  const [isLoaded, setIsLoaded] = useState(false);
  const [version, setVersion] = useState(0);

  // Separate state for async-loaded counts (fixes state mutation bug)
  const [asyncCounts, setAsyncCounts] = useState({ totalTimetableSessions: 0, totalReflections: 0, journeyMilestones: 0 });

  // Ref to track if achievement check is already in-flight (prevents duplicate checks)
  const checkInFlightRef = useRef(false);

  // Session-level cache of all achievements ever unlocked this session (prevents duplicates from stale Firestore reads)
  const sessionUnlockedRef = useRef<Set<string>>(new Set());

  // Load gamification data from context
  useEffect(() => {
    if (!progressLoaded) return;

    if (!uid) {
      setGamificationData({ ...DEFAULT_GAMIFICATION_DATA });
      setAsyncCounts({ totalTimetableSessions: 0, totalReflections: 0, journeyMilestones: 0 });
      setIsLoaded(true);
      return;
    }

    const data = rawProgressDoc;

    // Load gamification sub-document
    const gd = data.gamification as Partial<GamificationFirestoreData> | undefined;
    if (gd) {
      // Seed session cache with already-unlocked achievements
      const loadedIds = gd.unlockedAchievements ?? [];
      for (const id of loadedIds) {
        sessionUnlockedRef.current.add(id);
      }
      setGamificationData({
        unlockedAchievements: loadedIds,
        achievementTimestamps: gd.achievementTimestamps ?? {},
        weeklyGoalProgress: gd.weeklyGoalProgress ?? {},
        weekStartDate: gd.weekStartDate ?? '',
        lastSurpriseDate: gd.lastSurpriseDate ?? '',
        personalBests: { ...DEFAULT_PERSONAL_BESTS, ...(gd.personalBests ?? {}) },
        streakShields: gd.streakShields ?? 0,
        streakShieldUsedDates: gd.streakShieldUsedDates ?? [],
        lastStreakBreakDate: gd.lastStreakBreakDate ?? '',
        recoveryWindowEnd: gd.recoveryWindowEnd ?? '',
      });
    } else {
      setGamificationData({ ...DEFAULT_GAMIFICATION_DATA });
    }

    // Load timetable sessions and journey milestones
    const completions: TimetableCompletions = data.timetableCompletions ?? {};
    const island: IslandState | undefined = data.islandState;

    let totalSessions = 0;
    for (const dayBlocks of Object.values(completions)) {
      if (Array.isArray(dayBlocks)) {
        totalSessions += dayBlocks.length;
      }
    }

    setAsyncCounts({
      totalTimetableSessions: totalSessions,
      totalReflections: 0,
      journeyMilestones: island?.placements?.length ?? 0,
    });

    setIsLoaded(true);
  }, [uid, version, progressLoaded, rawProgressDoc]);

  // Derive module/section/category counts from existing userProgress
  const { modulesCompleted, sectionsCompleted, categoriesCompleted } = useMemo(() => {
    let modules = 0;
    let sections = 0;
    let categories = 0;

    const categoriesMap: Record<string, { total: number; completed: number }> = {};

    for (const course of ALL_COURSES) {
      const p = userProgress[course.id];
      if (p) {
        sections += p.unlockedSection;
        if (p.unlockedSection >= course.sectionsCount) {
          modules++;
        }
      }
      if (!categoriesMap[course.category]) {
        categoriesMap[course.category] = { total: 0, completed: 0 };
      }
      categoriesMap[course.category].total++;
      if (p && p.unlockedSection >= course.sectionsCount) {
        categoriesMap[course.category].completed++;
      }
    }

    for (const cat of Object.values(categoriesMap)) {
      if (cat.total > 0 && cat.completed >= cat.total) {
        categories++;
      }
    }

    return { modulesCompleted: modules, sectionsCompleted: sections, categoriesCompleted: categories };
  }, [userProgress]);

  // Reset weekly goals if week has changed
  const currentWeekStart = getWeekStartDate();
  const weeklyGoalProgress = useMemo(() => {
    if (gamificationData.weekStartDate !== currentWeekStart) {
      return {}; // New week, reset progress
    }
    return gamificationData.weeklyGoalProgress;
  }, [gamificationData.weeklyGoalProgress, gamificationData.weekStartDate, currentWeekStart]);

  // Build the full GamificationState (immutable, never mutated)
  const state: GamificationState = useMemo(() => {
    const totalPointsEarned = pointsData.totalEarned;
    const currentRank = getRankForPoints(totalPointsEarned);
    const nextRank = getNextRank(currentRank);
    const rankProgress = getRankProgress(totalPointsEarned, currentRank, nextRank);

    // Streak shields: the one streak's own (earned at every 7 days kept, or bought;
    // Journey Points, 4 Dec 2026). Before a student's first event, the old rule
    // stands: 1 at a 7-day streak, another at 14 (max 2).
    let streakShields = gamificationData.streakShields;
    if (journeyView) {
      streakShields = journeyView.shields;
    } else if (streak.longestStreak >= 14 && streakShields < 2) {
      streakShields = 2;
    } else if (streak.longestStreak >= 7 && streakShields < 1) {
      streakShields = 1;
    }

    return {
      totalPointsEarned,
      currentStreak: streak.currentStreak,
      longestStreak: streak.longestStreak,
      modulesCompleted,
      sectionsCompleted,
      categoriesCompleted,
      totalReflections: asyncCounts.totalReflections,
      totalTimetableSessions: asyncCounts.totalTimetableSessions,
      northStarCategory: northStar?.category ?? null,
      currentRank,
      nextRank,
      rankProgress,
      unlockedAchievements: gamificationData.unlockedAchievements,
      achievementTimestamps: gamificationData.achievementTimestamps,
      weeklyGoalProgress,
      weekStartDate: currentWeekStart,
      personalBests: gamificationData.personalBests,
      journeyMilestones: asyncCounts.journeyMilestones,
      streakShields,
    };
  }, [
    pointsData.totalEarned,
    streak,
    modulesCompleted,
    sectionsCompleted,
    categoriesCompleted,
    asyncCounts,
    northStar,
    gamificationData,
    weeklyGoalProgress,
    currentWeekStart,
    journeyView,
  ]);

  // Save gamification data to Firestore
  const saveGamificationData = useCallback(async (data: Partial<GamificationFirestoreData>) => {
    if (!uid) return;
    const merged = { ...gamificationData, ...data };
    // Update local state immediately (optimistic)
    setGamificationData(merged);
    if (isDemo) {
      updateDemoProgress(current => ({
        ...current,
        gamification: { ...(current.gamification ?? {}), ...data },
      }));
      return;
    }
    // Fire-and-forget Firestore write — queues offline via persistence
    saveGamificationFields(uid, data).catch(err => {
      console.error('Failed to save gamification data:', err);
    });
  }, [uid, gamificationData, isDemo, updateDemoProgress]);

  // Check and unlock achievements (with in-flight guard to prevent duplicates)
  const checkAndUnlockAchievements = useCallback(async (): Promise<AchievementDefinition[]> => {
    if (checkInFlightRef.current) return [];
    checkInFlightRef.current = true;

    try {
      // Re-read current unlocked list from Firestore to avoid stale state
      let currentUnlockedIds: string[] = gamificationData.unlockedAchievements;
      let currentTimestamps: Record<string, number> = { ...gamificationData.achievementTimestamps };

      if (uid && !isDemo) {
        try {
          const freshDoc = await getDoc(doc(db, 'progress', uid));
          if (freshDoc.exists()) {
            const freshData = freshDoc.data();
            const freshGd = freshData.gamification as Partial<GamificationFirestoreData> | undefined;
            if (freshGd?.unlockedAchievements) {
              currentUnlockedIds = freshGd.unlockedAchievements;
              currentTimestamps = freshGd.achievementTimestamps ?? {};
            }
          }
        } catch (err) {
          console.error('Failed to read fresh gamification data:', err);
        }
      }

      // Merge Firestore data with session cache to handle stale reads
      const currentUnlocked = new Set([...currentUnlockedIds, ...sessionUnlockedRef.current]);
      const newlyUnlocked: AchievementDefinition[] = [];

      // Senior and Junior Cycle have parallel milestone sets. Evaluating the
      // full catalogue here used to unlock both copies for one student and
      // pay both bonuses. Only the student's active curriculum is eligible.
      for (const achievement of getAchievementsForCurriculum(curriculumLevel)) {
        if (currentUnlocked.has(achievement.id)) continue;
        try {
          if (achievement.condition(state)) {
            newlyUnlocked.push(achievement);
            currentUnlocked.add(achievement.id);
            sessionUnlockedRef.current.add(achievement.id);
          }
        } catch (err) {
          console.error('Failed to evaluate achievement:', err);
        }
      }

      if (newlyUnlocked.length > 0) {
        const timestamps = { ...currentTimestamps };
        for (const a of newlyUnlocked) {
          timestamps[a.id] = Date.now();
        }

        const updatedList = Array.from(currentUnlocked);
        const totalBonus = newlyUnlocked.reduce((sum, a) => sum + a.bonusPoints, 0);

        if (uid) {
          // Save achievements + award bonus points via setDoc merge.
          // arrayUnion handles deduplication server-side — no read needed.
          // increment() handles points atomically — no cache staleness.
          try {
            if (isDemo) {
              updateDemoProgress(current => ({
                ...current,
                gamification: {
                  ...(current.gamification ?? {}),
                  unlockedAchievements: updatedList,
                  achievementTimestamps: timestamps,
                },
                pointsData: {
                  ...current.pointsData,
                  totalEarned: (current.pointsData?.totalEarned ?? 0) + totalBonus,
                },
              }));
              setGamificationData(prev => ({
                ...prev,
                unlockedAchievements: updatedList,
                achievementTimestamps: timestamps,
              }));
              return newlyUnlocked;
            }
            // Fired, not awaited: offline this promise never settles, so the
            // student unlocked an achievement and saw nothing — no toast, no
            // points, no badge — until the next full reload.
            saveInBackground(
              unlockAchievements(
                uid,
                newlyUnlocked.map(item => ({ id: item.id, timestamp: timestamps[item.id] })),
                totalBonus,
              ),
              'useGamification.unlockAchievements',
            );

            // Update local state to match what was written
            setGamificationData(prev => ({
              ...prev,
              unlockedAchievements: updatedList,
              achievementTimestamps: timestamps,
            }));
            pointsData.reload();
          } catch (err) {
            console.error('Failed to save achievements:', err);
            return [];
          }
        }
      }

      return newlyUnlocked;
    } finally {
      checkInFlightRef.current = false;
    }
  }, [state, gamificationData, uid, pointsData, curriculumLevel, isDemo, updateDemoProgress]);

  // Update weekly goal progress
  const updateWeeklyGoalProgress = useCallback(async (metric: 'sections' | 'sessions' | 'reflections', incrementBy = 1) => {
    const currentWeek = getWeekStartDate();
    const isNewWeek = gamificationData.weekStartDate !== currentWeek;

    const progress = isNewWeek ? {} : { ...gamificationData.weeklyGoalProgress };
    progress[metric] = (progress[metric] ?? 0) + incrementBy;

    await saveGamificationData({
      weeklyGoalProgress: progress,
      weekStartDate: currentWeek,
    });
  }, [gamificationData, saveGamificationData]);

  // Record personal best
  const recordPersonalBest = useCallback(async (type: keyof PersonalBests, value: number) => {
    const current = gamificationData.personalBests[type] ?? 0;
    if (value > current) {
      await saveGamificationData({
        personalBests: { ...gamificationData.personalBests, [type]: value },
      });
    }
  }, [gamificationData, saveGamificationData]);

  const reload = useCallback(() => {
    setVersion(v => v + 1);
  }, []);

  return {
    state,
    isLoaded,
    checkAndUnlockAchievements,
    updateWeeklyGoalProgress,
    recordPersonalBest,
    reload,
  };
}
