/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The rules for a session logged afterwards ("Already studied? Log it"), kept
 * apart from the sheet so they can be checked on their own. Points come from
 * LOGGED_SESSION in studySessionData.ts; the sheet says each rule to the
 * student in a sentence under the part that needs changing.
 */
import { LOGGED_SESSION, type StudySessionRecord } from '../studySessionData';
import { toDateKey } from './weekDates';

export type LoggedSessionType = StudySessionRecord['sessionType'];

/** Journey Points for a log of `minutes`, after `earnedThatDay` already earned by logs on that day. */
export function loggedPoints(minutes: number, earnedThatDay = 0): number {
  const counted = Math.min(Math.max(0, minutes), LOGGED_SESSION.MAX_EARNING_MINUTES_PER_LOG);
  const points = Math.floor(counted / 10) * LOGGED_SESSION.PER_10_MINUTES;
  return Math.max(0, Math.min(points, LOGGED_SESSION.MAX_JP_PER_DAY - earnedThatDay));
}

export const isLoggedSession = (session: Pick<StudySessionRecord, 'source'>) => session.source === 'logged';

/** What logs have already earned for one day studied. */
export function loggedPointsOn(sessions: StudySessionRecord[], dateKey: string): number {
  return sessions.filter(session => isLoggedSession(session) && session.date === dateKey)
    .reduce((sum, session) => sum + Math.max(0, session.pointsEarned || 0), 0);
}

export interface LogDay { key: string; label: string }

/** The days a session can be logged for: today and the six before it, newest first. */
export function logDays(now: Date): LogDay[] {
  return Array.from({ length: LOGGED_SESSION.DAYS_BACK }, (_, back) => {
    const day = new Date(now.getFullYear(), now.getMonth(), now.getDate() - back, 12);
    const label = back === 0 ? 'Today' : back === 1 ? 'Yesterday'
      : day.toLocaleDateString('en-IE', { weekday: 'long', day: 'numeric', month: 'short' });
    return { key: toDateKey(day), label };
  });
}

/** "16:30" for 990 minutes into the day. */
export function clock(minutesOfDay: number): string {
  const whole = ((Math.round(minutesOfDay) % 1440) + 1440) % 1440;
  return `${String(Math.floor(whole / 60)).padStart(2, '0')}:${String(whole % 60).padStart(2, '0')}`;
}

/** Minutes into the day for "HH:MM", or null. */
export function parseClock(value: string): number | null {
  const match = /^(\d{1,2}):(\d{2})$/.exec(value.trim());
  if (!match) return null;
  const hours = Number(match[1]), minutes = Number(match[2]);
  return hours < 24 && minutes < 60 ? hours * 60 + minutes : null;
}

/** The minutes chosen: a typed number wins over a preset. */
export function chosenMinutes(preset: number | null, typed: string): number | null {
  if (typed.trim() === '') return preset;
  return /^\d+$/.test(typed.trim()) ? Number(typed.trim()) : null;
}

/** What is wrong with a typed length, in a sentence; '' when nothing is. */
export function lengthError(preset: number | null, typed: string): string {
  if (typed.trim() === '') return '';
  const minutes = chosenMinutes(preset, typed);
  if (minutes == null) return 'Type the minutes as a number.';
  if (minutes < LOGGED_SESSION.MIN_MINUTES) return `Log at least ${LOGGED_SESSION.MIN_MINUTES} minutes.`;
  if (minutes > LOGGED_SESSION.MAX_MINUTES) return `Up to ${LOGGED_SESSION.MAX_MINUTES} minutes in one log. Log a longer stretch as two sessions.`;
  return '';
}

/** The start offered before the student picks one: today, ending about now; another day, 17:00. */
export function defaultStart(dayKey: string, now: Date, minutes: number | null): number {
  if (dayKey !== toDateKey(now)) return 17 * 60;
  const nowMinutes = now.getHours() * 60 + now.getMinutes();
  return Math.max(0, Math.floor((nowMinutes - (minutes || 25)) / 5) * 5);
}

/** The wall-clock time of a minute on a day, in this device's time zone. */
export function timeOn(dayKey: string, minutesOfDay: number): number {
  const [year, month, day] = dayKey.split('-').map(Number);
  return new Date(year, month - 1, day, Math.floor(minutesOfDay / 60), minutesOfDay % 60).getTime();
}

const minuteOf = (ms: number) => { const date = new Date(ms); return date.getHours() * 60 + date.getMinutes(); };

/** What is wrong with the start, in a sentence; '' when nothing is. */
export function startError({ dayKey, start, minutes, now, sessions }: {
  dayKey: string; start: number; minutes: number; now: Date; sessions: StudySessionRecord[];
}): string {
  const from = timeOn(dayKey, start), to = from + minutes * 60_000;
  if (to > now.getTime()) {
    return dayKey === toDateKey(now)
      ? `That runs past now (${clock(now.getHours() * 60 + now.getMinutes())}). Choose an earlier start.`
      : 'That runs past now. Choose an earlier start.';
  }
  for (const session of sessions) {
    if (session.date !== dayKey || !session.startedAt) continue;
    const end = Math.max(session.completedAt || 0, session.startedAt + (session.actualSeconds || 0) * 1000);
    if (from < end && to > session.startedAt) {
      return `That overlaps your ${isLoggedSession(session) ? 'logged' : 'timed'} ${session.subject} session (${clock(minuteOf(session.startedAt))} to ${clock(minuteOf(end))}). Choose a start outside it.`;
    }
  }
  return '';
}

/** The record a log saves: the same shape as a timed session, marked as logged. */
export function loggedRecord({ subject, sessionType, dayKey, start, minutes, points, now }: {
  subject: string; sessionType: LoggedSessionType; dayKey: string; start: number; minutes: number; points: number; now: number;
}): StudySessionRecord {
  const startedAt = timeOn(dayKey, start);
  return {
    id: `ss_log_${now}`,
    date: dayKey,
    subject,
    sessionType,
    plannedMinutes: minutes,
    actualSeconds: minutes * 60,
    startedAt,
    completedAt: startedAt + minutes * 60_000,
    pointsEarned: points,
    hadReflection: false,
    source: 'logged',
    studiedOn: dayKey,
    startTime: clock(start),
    minutes,
  };
}
