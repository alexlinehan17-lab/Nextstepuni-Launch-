/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Points to check (Alex, 6 Dec 2026): the admin's weekly list of students whose
 * Journey Points look unusual, read from the server's weekly tallies.
 */
import { describe, expect, it } from 'vitest';
import { pointsCheck, pointsWeek, type PointsCheckRecord } from '../components/AdminPointsCheck';

const student = (uid: string, wk?: object, pw?: object): PointsCheckRecord => ({
  uid,
  name: `Student ${uid}`,
  school: 'school-a',
  journey: { wk, pw },
});

describe('Points to check', () => {
  it('flags a week far above the typical student, never a modest one', () => {
    const records = [
      student('a', { w: '2026-12-07', jp: 100 }),
      student('b', { w: '2026-12-07', jp: 150 }),
      student('c', { w: '2026-12-07', jp: 200 }),
      student('d', { w: '2026-12-07', jp: 900 }),
      student('e'),
    ];
    const week = pointsWeek(records, '2026-12-07');
    expect(week.earners).toBe(4);
    expect(week.typical).toBe(175);
    expect(week.flagged.map(f => f.uid)).toEqual(['d']);
    expect(week.flagged[0].reasons).toEqual(['5 times the typical student']);
  });

  it('never flags under the 500 JP floor, however few earned', () => {
    const records = [student('a', { w: '2026-12-07', jp: 20 }), student('b', { w: '2026-12-07', jp: 30 }), student('c', { w: '2026-12-07', jp: 400 })];
    expect(pointsWeek(records, '2026-12-07').flagged).toEqual([]);
  });

  it('flags 15 or more attempts refused for rushing, whatever was earned', () => {
    const week = pointsWeek([student('a', { w: '2026-12-07', jp: 40, rf: 15 }), student('b', { w: '2026-12-07', jp: 40, rf: 14 })], '2026-12-07');
    expect(week.flagged.map(f => [f.uid, f.reasons])).toEqual([['a', ['15 attempts refused for rushing']]]);
  });

  it('reads last week from pw, or from wk when the student has not been back since', () => {
    const now = Date.parse('2026-12-09T12:00:00Z'); // a Wednesday
    const { thisWeek, lastWeek } = pointsCheck([
      student('a', { w: '2026-12-07', jp: 10 }, { w: '2026-11-30', jp: 600, rf: 0 }),
      student('b', { w: '2026-11-30', jp: 20, rf: 30 }),
      student('c', { w: '2026-11-23', jp: 9000 }),
      ...['d', 'e', 'f'].map(uid => student(uid, { w: '2026-12-07', jp: 5 }, { w: '2026-11-30', jp: 100, rf: 0 })),
    ], now);
    expect(thisWeek.monday).toBe('2026-12-07');
    expect(lastWeek.monday).toBe('2026-11-30');
    // 600, 20 and three of 100: the typical student is 100, so 600 stands out; c's tally is older.
    expect(lastWeek.earners).toBe(5);
    expect(lastWeek.typical).toBe(100);
    expect(lastWeek.flagged.map(f => f.uid)).toEqual(['a', 'b']);
    expect(thisWeek.flagged).toEqual([]);
  });

  it('ignores a progress doc without the server copy', () => {
    expect(pointsWeek([{ uid: 'x', name: 'X' }, { uid: 'y', name: 'Y', journey: 'junk' }], '2026-12-07')).toEqual({
      monday: '2026-12-07', earners: 0, typical: 0, flagged: [],
    });
  });
});
