/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The two demo subjects are shared across the landing page and the student workspace.
 * Points Passport needs the full sample profile to calculate the best six.
 */

import { createContext, useContext, useRef, useState } from 'react';
import type { StudentSubjectProfile } from '../../subjectData';
import { SUBJECTS as MARK_BANK_SUBJECTS } from '../../MarkBank/deck';

export const FREE_SUBJECTS: readonly string[] = ['Biology', 'Mathematics'];
export const isFree = (name: string): boolean => FREE_SUBJECTS.includes(name);

/** Mark Bank's subject grid, in the same order as the app. */
export const LANDING_SUBJECTS: readonly string[] = MARK_BANK_SUBJECTS.map(s => s.title);
export const LOCKED_SUBJECTS: readonly string[] = LANDING_SUBJECTS.filter(t => !isFree(t));

/** Paper Trail opens on Mathematics: 200 of its 222 papers carry answer maps. */
export const PAPER_TRAIL_OPEN_SUBJECT = 'Mathematics';

const STAMP = '2026-09-01T09:00:00.000Z';

export const DEMO_PROFILE: StudentSubjectProfile = {
  subjects: [
    { subjectName: 'English', level: 'higher', currentGrade: 'H4', targetGrade: 'H3' },
    { subjectName: 'Irish', level: 'ordinary', currentGrade: 'O2', targetGrade: 'O1' },
    { subjectName: 'Mathematics', level: 'higher', currentGrade: 'H5', targetGrade: 'H3' },
    { subjectName: 'Chemistry', level: 'higher', currentGrade: 'H4', targetGrade: 'H2' },
    { subjectName: 'Economics', level: 'higher', currentGrade: 'H3', targetGrade: 'H2' },
    { subjectName: 'Biology', level: 'higher', currentGrade: 'H4', targetGrade: 'H2' },
    { subjectName: 'French', level: 'higher', currentGrade: 'H4', targetGrade: 'H3' },
  ],
  examStartDate: '2027-06-02',
  restDays: ['Sunday'],
  defaultBlockDuration: 45,
  yearGroup: '6th',
  createdAt: STAMP,
  updatedAt: STAMP,
};

export function studyProfile(profile: StudentSubjectProfile): StudentSubjectProfile {
  return {
    ...profile,
    subjects: profile.subjects.filter(s => isFree(s.subjectName)).sort((a, b) => a.subjectName.localeCompare(b.subjectName)),
  };
}

export const STUDY_PROFILE = studyProfile(DEMO_PROFILE);
export const DEMO_SUBJECT_NAMES = STUDY_PROFILE.subjects.map(s => s.subjectName);
export const DEMO_LEVELS = STUDY_PROFILE.subjects.map(s => ({ name: s.subjectName, level: s.level as string }));

const initialProfile = {
  ...DEMO_PROFILE,
  subjects: [...STUDY_PROFILE.subjects, ...DEMO_PROFILE.subjects.filter(s => !isFree(s.subjectName))],
};

// Keep changes for a single visit, including trips back to the Launchpad.
// A tool rendered outside the shared preview gets an isolated sample.
function useSampleState() {
  const [profile, setProfile] = useState(initialProfile);
  const finderSeeded = useRef(false);
  return { profile, setProfile, finderSeeded };
}
export const DemoStudentContext = createContext<ReturnType<typeof useSampleState> | null>(null);
export function useDemoStudent() {
  const shared = useContext(DemoStudentContext);
  const local = useSampleState();
  return shared ?? local;
}
