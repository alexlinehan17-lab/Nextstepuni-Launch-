/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import { collection, doc, getDocs, setDoc } from 'firebase/firestore';
import { db } from '../firebase';
import { useProgress } from '../contexts/ProgressContext';
import {
  type UserProgress,
  type StrategyMasteryMap,
  type StrategyMasteryRecord,
  type MasteryTier,
} from '../types';
import { type CourseData } from '../components/Library';
import { STRATEGY_REGISTRY, type StudySessionRecord } from '../utils/strategyRegistry';
import { DEMO_STUDENT_UID } from '../data/devStudent';

export function createStrategyMasteryRecord(
  tier: MasteryTier,
  sessionCount: number,
  subjectsSeen: string[],
  milestones: Pick<StrategyMasteryRecord, 'learnedAt' | 'appliedAt' | 'habitualAt'> = {},
): StrategyMasteryRecord {
  const { learnedAt, appliedAt, habitualAt } = milestones;

  // Firestore rejects JavaScript undefined values, including values nested in
  // maps. Older accounts can legitimately have a completed strategy with no
  // matching study session yet, so omit absent milestone fields entirely.
  return {
    tier,
    sessionCount,
    subjectsSeen,
    ...(learnedAt === undefined ? {} : { learnedAt }),
    ...(appliedAt === undefined ? {} : { appliedAt }),
    ...(habitualAt === undefined ? {} : { habitualAt }),
  };
}

export function useStrategyMastery(
  uid: string | undefined,
  userProgress: UserProgress,
  allCourses: CourseData[],
): { masteryMap: StrategyMasteryMap; isLoaded: boolean; recompute: () => Promise<void> } {
  const { studySessions, progressLoaded } = useProgress();
  const isDemo = uid === DEMO_STUDENT_UID;
  const [masteryMap, setMasteryMap] = useState<StrategyMasteryMap>({});
  const [isLoaded, setIsLoaded] = useState(false);
  // The last map this hook published and saved, so a recompute that changes nothing
  // (any progress change re-runs it) neither re-renders the consumers nor writes again.
  const lastComputed = useRef<{ uid: string | undefined; key: string } | null>(null);

  // Shared computation: build mastery map from sessions array, persist to Firestore
  const computeAndPersist = useCallback(async (sessions: StudySessionRecord[]) => {
    const map: StrategyMasteryMap = {};

    for (const strategy of STRATEGY_REGISTRY) {
      const { moduleId } = strategy;

      const course = allCourses.find(c => c.id === moduleId);
      const progress = userProgress[moduleId];
      const isCompleted = course && progress && progress.unlockedSection >= course.sectionsCount;

      if (!isCompleted) {
        map[moduleId] = { tier: 'none', sessionCount: 0, subjectsSeen: [] };
        continue;
      }

      const relevantSessions = sessions.filter(
        s => s.strategiesUsed?.includes(moduleId)
      );

      const sessionCount = relevantSessions.length;
      const subjectsSeen = [...new Set(relevantSessions.map(s => s.subject))];

      let tier: MasteryTier = 'learned';
      let appliedAt: string | undefined;
      let habitualAt: string | undefined;

      if (sessionCount >= 3) {
        tier = 'practiced';
      }

      if (subjectsSeen.length >= 2) {
        tier = 'applied';
        const subjectOrder: string[] = [];
        for (const s of relevantSessions) {
          if (!subjectOrder.includes(s.subject)) {
            subjectOrder.push(s.subject);
            if (subjectOrder.length === 2) {
              appliedAt = s.date;
              break;
            }
          }
        }
      }

      if (tier === 'applied') {
        const habitualDate = checkHabitual(relevantSessions);
        if (habitualDate) {
          tier = 'habitual';
          habitualAt = habitualDate;
        }
      }

      map[moduleId] = createStrategyMasteryRecord(tier, sessionCount, subjectsSeen, {
        learnedAt: relevantSessions.length > 0 ? relevantSessions[0].date : undefined,
        appliedAt,
        habitualAt,
      });
    }

    const key = JSON.stringify(map);
    if (lastComputed.current?.uid === uid && lastComputed.current.key === key) {
      setIsLoaded(true);
      return;
    }
    lastComputed.current = { uid, key };
    setMasteryMap(map);
    setIsLoaded(true);

    // Demo mastery is derived from its in-memory sessions every time this hook
    // loads. Writing that same derived map back into ProgressContext changed
    // rawProgressDoc, rebuilt userProgress, and triggered this effect again in
    // an endless render loop. Real accounts retain the compatibility mirror;
    // Demo needs no persisted copy.
    if (uid && !isDemo) {
      setDoc(doc(db, 'progress', uid), { strategyMastery: map }, { merge: true }).catch(err => {
        console.error('Failed to persist strategy mastery:', err);
      });
    }
  }, [uid, userProgress, allCourses, isDemo]);

  // Initial load from context (no Firestore read)
  useEffect(() => {
    if (!uid) { lastComputed.current = null; setMasteryMap({}); setIsLoaded(true); return; }
    if (!progressLoaded) return;
    computeAndPersist(studySessions);
  }, [uid, progressLoaded, studySessions, computeAndPersist]);

  // Explicit recompute: re-reads from Firestore for fresh data
  const recompute = useCallback(async () => {
    if (!uid) return;
    if (isDemo) {
      await computeAndPersist(studySessions);
      return;
    }
    try {
      // Sessions live in the /progress/{uid}/sessions subcollection (migrated
      // from the dead rawProgressDoc.studySessions array). Reading the legacy
      // array here returned [] and wiped mastery to base tier after every
      // study session — audit 2026-06-01.
      const snap = await getDocs(collection(db, 'progress', uid, 'sessions'));
      const sessions = snap.docs.map(d => d.data() as StudySessionRecord);
      await computeAndPersist(sessions);
    } catch (err) {
      console.error('Failed to recompute strategy mastery:', err);
      setIsLoaded(true);
    }
  }, [uid, computeAndPersist, isDemo, studySessions]);

  return { masteryMap, isLoaded, recompute };
}

/**
 * Check if there are 2 consecutive weeks with 3+ sessions each.
 * Returns the date string of when habitual was achieved, or null.
 */
function checkHabitual(sessions: StudySessionRecord[]): string | null {
  if (sessions.length < 6) return null;

  // Group sessions by ISO week (Mon-Sun)
  const weekMap: Record<string, string[]> = {};
  for (const s of sessions) {
    const d = new Date(s.date);
    const weekKey = getISOWeekKey(d);
    if (!weekMap[weekKey]) weekMap[weekKey] = [];
    weekMap[weekKey].push(s.date);
  }

  // Sort week keys chronologically
  const weekKeys = Object.keys(weekMap).sort();

  for (let i = 1; i < weekKeys.length; i++) {
    const prevWeek = weekKeys[i - 1];
    const currWeek = weekKeys[i];

    // Check consecutive weeks
    if (!areConsecutiveWeeks(prevWeek, currWeek)) continue;

    if (weekMap[prevWeek].length >= 3 && weekMap[currWeek].length >= 3) {
      // Return the last date of the second qualifying week
      const dates = weekMap[currWeek].sort();
      return dates[dates.length - 1];
    }
  }

  return null;
}

function getISOWeekKey(date: Date): string {
  // Get the Thursday of the week to determine ISO week number
  const d = new Date(date.getTime());
  d.setDate(d.getDate() + 3 - ((d.getDay() + 6) % 7));
  const yearStart = new Date(d.getFullYear(), 0, 1);
  const weekNum = Math.ceil((((d.getTime() - yearStart.getTime()) / 86400000) + 1) / 7);
  return `${d.getFullYear()}-W${String(weekNum).padStart(2, '0')}`;
}

function areConsecutiveWeeks(a: string, b: string): boolean {
  const [yearA, weekA] = a.split('-W').map(Number);
  const [yearB, weekB] = b.split('-W').map(Number);
  if (yearA === yearB) return weekB === weekA + 1;
  // Handle year boundary (week 52/53 → week 1)
  if (yearB === yearA + 1 && weekB === 1 && weekA >= 52) return true;
  return false;
}
