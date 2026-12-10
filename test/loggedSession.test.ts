/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The rules for a session logged afterwards (Already studied? Log it; Alex,
 * 4 Dec 2026: half the timer's points, the last 7 days).
 */
import { describe, expect, it } from 'vitest';
import { LOGGED_SESSION, STUDY_SESSION_POINTS, type StudySessionRecord } from '../studySessionData';
import {
  chosenMinutes, clock, defaultStart, lengthError, logDays, loggedPoints, loggedPointsOn, loggedRecord, parseClock, startError, timeOn,
} from '../utils/loggedSession';

const FRI = new Date(2026, 11, 4, 20, 15); // Friday 4 December 2026, 20:15

const timed = (date: string, from: string, minutes: number, subject = 'Mathematics'): StudySessionRecord => {
  const startedAt = timeOn(date, parseClock(from)!);
  return { id: `ss_${startedAt}`, date, subject, sessionType: 'practice', plannedMinutes: minutes, actualSeconds: minutes * 60,
    startedAt, completedAt: startedAt + minutes * 60_000, pointsEarned: minutes, hadReflection: false };
};

describe('points for a logged session', () => {
  it('is half the timer: 5 JP for each full 10 minutes', () => {
    expect(LOGGED_SESSION.PER_10_MINUTES * 2).toBe(STUDY_SESSION_POINTS.PER_10_MINUTES);
    expect(loggedPoints(9)).toBe(0);
    expect(loggedPoints(15)).toBe(5);
    expect(loggedPoints(25)).toBe(10);
    expect(loggedPoints(45)).toBe(20);
  });
  it('counts only the first hour of a log', () => {
    expect(loggedPoints(60)).toBe(30);
    expect(loggedPoints(90)).toBe(30);
    expect(loggedPoints(120)).toBe(30);
  });
  it('earns at most 60 JP a day from logs', () => {
    expect(loggedPoints(60, 30)).toBe(30);
    expect(loggedPoints(60, 45)).toBe(15);
    expect(loggedPoints(60, 60)).toBe(0);
  });
  it('adds up only the logs of the day studied', () => {
    const sessions = [
      { ...timed('2026-12-04', '10:00', 60), pointsEarned: 60 },
      { ...timed('2026-12-04', '12:00', 30), pointsEarned: 15, source: 'logged' as const },
      { ...timed('2026-12-03', '12:00', 60), pointsEarned: 30, source: 'logged' as const },
    ];
    expect(loggedPointsOn(sessions, '2026-12-04')).toBe(15);
    expect(loggedPointsOn(sessions, '2026-12-03')).toBe(30);
  });
});

describe('the days a session can be logged for', () => {
  it('are today and the six days before it', () => {
    const days = logDays(FRI);
    expect(days).toHaveLength(7);
    expect(days.map(day => day.key)).toEqual(['2026-12-04', '2026-12-03', '2026-12-02', '2026-12-01', '2026-11-30', '2026-11-29', '2026-11-28']);
    expect(days[0].label).toBe('Today');
    expect(days[1].label).toBe('Yesterday');
    expect(days[2].label).toMatch(/Wednesday/);
  });
});

describe('length', () => {
  it('takes a typed number over a preset', () => {
    expect(chosenMinutes(25, '')).toBe(25);
    expect(chosenMinutes(25, '40')).toBe(40);
    expect(chosenMinutes(null, 'x')).toBeNull();
  });
  it('says what is wrong in a sentence', () => {
    expect(lengthError(25, '')).toBe('');
    expect(lengthError(null, '4')).toBe('Log at least 5 minutes.');
    expect(lengthError(null, '121')).toBe('Up to 120 minutes in one log. Log a longer stretch as two sessions.');
    expect(lengthError(null, '120')).toBe('');
  });
});

describe('start', () => {
  it('offers a start that ends about now today, and 17:00 on another day', () => {
    expect(clock(defaultStart('2026-12-04', FRI, 25))).toBe('19:50');
    expect(clock(defaultStart('2026-12-02', FRI, 25))).toBe('17:00');
  });
  it('refuses a session that runs past now', () => {
    expect(startError({ dayKey: '2026-12-04', start: parseClock('20:00')!, minutes: 25, now: FRI, sessions: [] }))
      .toBe('That runs past now (20:15). Choose an earlier start.');
    expect(startError({ dayKey: '2026-12-04', start: parseClock('19:50')!, minutes: 25, now: FRI, sessions: [] })).toBe('');
  });
  it('refuses one that overlaps a timed or logged session on that day', () => {
    const sessions = [timed('2026-12-04', '16:30', 15), { ...timed('2026-12-03', '19:00', 45, 'Irish'), source: 'logged' as const }];
    expect(startError({ dayKey: '2026-12-04', start: parseClock('16:40')!, minutes: 25, now: FRI, sessions }))
      .toBe('That overlaps your timed Mathematics session (16:30 to 16:45). Choose a start outside it.');
    expect(startError({ dayKey: '2026-12-03', start: parseClock('18:45')!, minutes: 25, now: FRI, sessions }))
      .toBe('That overlaps your logged Irish session (19:00 to 19:45). Choose a start outside it.');
    expect(startError({ dayKey: '2026-12-04', start: parseClock('16:45')!, minutes: 25, now: FRI, sessions })).toBe('');
  });
});

describe('the record a log saves', () => {
  it('is a normal session marked as logged, with the day, start and minutes given', () => {
    const record = loggedRecord({ subject: 'Spanish', sessionType: 'practice', dayKey: '2026-12-02', start: parseClock('17:00')!, minutes: 25, points: 10, now: 123 });
    expect(record).toMatchObject({
      id: 'ss_log_123', date: '2026-12-02', subject: 'Spanish', sessionType: 'practice', plannedMinutes: 25, actualSeconds: 1500,
      pointsEarned: 10, hadReflection: false, source: 'logged', studiedOn: '2026-12-02', startTime: '17:00', minutes: 25,
    });
    expect(record.startedAt).toBe(new Date(2026, 11, 2, 17, 0).getTime());
    expect(record.completedAt - record.startedAt).toBe(25 * 60_000);
  });
});
