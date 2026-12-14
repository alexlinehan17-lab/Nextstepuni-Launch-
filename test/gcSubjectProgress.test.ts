/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { describe, expect, it } from 'vitest';
import { getGradeBreakdown, getSubjectProgress, gradeForPoints } from '../components/gc/gcUtils';
import type { GCStudentFullData } from '../components/gc/gcTypes';

// Alex, 9 Dec 2026: Subject-level gaps shows first mock → latest mock → target with the average gap, and a subject in
// Subject health opens how many students are on each grade.
const student = (uid: string, subjects: Array<{ subjectName: string; currentGrade?: string; targetGrade?: string }>, mocks: Array<[string, string, string]>) => ({
  user: { uid, name: uid },
  subjectProfile: { subjects: subjects.map(s => ({ level: 'higher', ...s })) },
  mockResults: mocks.map(([subject, grade, date], i) => ({ id: `${uid}${i}`, subject, grade, date, timestamp: Date.parse(date) })),
}) as unknown as GCStudentFullData;

describe('counsellor subject progress', () => {
  const students = [
    student('a', [{ subjectName: 'Irish', currentGrade: 'H5', targetGrade: 'H2' }], [['Irish', 'H4', '2026-11-20'], ['Irish', 'H5', '2026-10-01']]),
    student('b', [{ subjectName: 'Irish', currentGrade: 'H4', targetGrade: 'H3' }], [['Irish', 'H3', '2026-12-01']]),
    student('c', [{ subjectName: 'Irish', currentGrade: 'H6', targetGrade: 'H1' }], []),
    student('d', [{ subjectName: 'Biology', currentGrade: 'H5', targetGrade: 'H3' }], []),
  ];

  it('averages first mock, latest mock, target and gap over the same students', () => {
    const irish = getSubjectProgress(students).find(row => row.subjectName === 'Irish')!;
    expect(irish.studentCount).toBe(2);
    expect(irish.withMocks).toBe(2);
    expect(irish.firstMock).toBe((56 + 77) / 2);
    expect(irish.latestMock).toBe((66 + 77) / 2);
    expect(irish.target).toBe((88 + 77) / 2);
    expect(irish.avgGap).toBe(Math.round(((88 - 66) + (77 - 77)) / 2));
  });

  it('uses the set-up grades when nobody has a mock in the subject', () => {
    const biology = getSubjectProgress(students).find(row => row.subjectName === 'Biology')!;
    expect(biology).toMatchObject({ withMocks: 0, firstMock: null, latestMock: null, target: 77, avgGap: 21, studentCount: 1 });
  });

  it('counts each student once, on their latest mock', () => {
    const rows = getGradeBreakdown(students, 'Irish', true);
    expect(rows.map(r => r.grade)).toEqual(['H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8']);
    expect(Object.fromEntries(rows.map(r => [r.grade, r.count]))).toMatchObject({ H3: 1, H4: 1, H5: 0 });
  });

  it('names the grade an average falls in', () => {
    expect(gradeForPoints(71.5, true)).toBe('H4');
    expect(gradeForPoints(30, false)).toBe('O4');
  });
});
