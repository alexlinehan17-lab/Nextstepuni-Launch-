/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState, useMemo, useRef } from 'react';
import { Check } from 'lucide-react';
import { Sheet } from './ui/Sheet';
import { Button, TextButton, type MissingStep } from './ui/Button';
import { Field } from './ui/Field';
import { SubjectCardPicker, SubjectGradeCards } from './shared/SubjectProfileCards';
import './shared/subject-profile.css';
import {
  type StudentSubjectProfile,
  LC_SUBJECTS, catalogueForProgramme, subjectProgramme, subjectLevels, subjectUsesExamGrades, subjectAssessmentNote, LEVEL_LABELS, getPointsForGrade,
  DAYS_OF_WEEK,
  type LCSubject, type YearGroup,
} from './subjectData';
import { getDefaultExamDate } from '../utils/examDates';

import { newSubjectConfig, updateSubjectConfig, saveSubjectConfig, type GradeConfig, type SubjectConfigField } from './shared/subjectProfileModel';
import { yearGroupToCurriculumLevel } from '../utils/authUtils';

interface SubjectOnboardingProps {
  user: { uid: string; yearGroup?: YearGroup };
  existingProfile?: StudentSubjectProfile;
  onComplete: (profile: StudentSubjectProfile) => void;
  onClose: () => void;
}

type Step = 1 | 2 | 3 | 4 | 5 | 6;
const TOTAL_STEPS = 6;

// ─── Helpers ────────────────────────────────────────────────────────────────

function getDaysUntil(dateStr: string): number {
  const target = new Date(dateStr);
  const now = new Date();
  now.setHours(0, 0, 0, 0);
  target.setHours(0, 0, 0, 0);
  return Math.ceil((target.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));
}

const DAY_SHORTS: Record<string, string> = {
  Monday: 'Mon', Tuesday: 'Tue', Wednesday: 'Wed', Thursday: 'Thu',
  Friday: 'Fri', Saturday: 'Sat', Sunday: 'Sun',
};

// ─── Component ──────────────────────────────────────────────────────────────

const SubjectOnboarding: React.FC<SubjectOnboardingProps> = ({ user, existingProfile, onComplete, onClose }) => {
  const isEditMode = !!existingProfile;
  const yearGroup = existingProfile?.yearGroup ?? user.yearGroup;
  const programme = subjectProgramme(yearGroup, existingProfile?.curriculumLevel);
  const isJunior = programme === 'jc';
  const isLca = programme === 'lca';
  const newConfig = (name: string) => newSubjectConfig(programme, name);
  const [step, setStep] = useState<Step>(isEditMode ? 2 : 1);

  // Subject selection
  const [selectedSubjects, setSelectedSubjects] = useState<Set<string>>(() => {
    if (existingProfile) return new Set(existingProfile.subjects.map(s => s.subjectName));
    return new Set<string>();
  });

  // Grade configs
  const [subjectConfigs, setSubjectConfigs] = useState<Record<string, GradeConfig>>(() => {
    if (existingProfile) {
      const configs: Record<string, GradeConfig> = {};
      for (const s of existingProfile.subjects) {
        configs[s.subjectName] = { level: s.level, currentGrade: s.currentGrade, targetGrade: s.targetGrade, currentBand: s.currentBand, targetBand: s.targetBand };
      }
      return configs;
    }
    return {};
  });

  const [examDate, setExamDate] = useState(existingProfile?.examStartDate || getDefaultExamDate());

  // Rest days
  const [restDays, setRestDays] = useState<Set<string>>(() => {
    if (existingProfile?.restDays) return new Set(existingProfile.restDays);
    return new Set<string>();
  });

  // ─── Navigation ─────────────────────────────────────────────────────────

  const goNext = () => { setStep(s => Math.min(TOTAL_STEPS, s + 1) as Step); };
  const goBack = () => { setStep(s => Math.max(1, s - 1) as Step); };

  // ─── Subject toggle ─────────────────────────────────────────────────────

  const toggleSubject = (name: string) => {
    setSelectedSubjects(prev => {
      const next = new Set(prev);
      if (next.has(name)) {
        next.delete(name);
      } else {
        next.add(name);
        if (!subjectConfigs[name]) {
          setSubjectConfigs(prev => ({
            ...prev,
            [name]: newConfig(name),
          }));
        }
      }
      return next;
    });
  };

  // ─── Grade config update ────────────────────────────────────────────────

  const updateConfig = (subjectName: string, field: SubjectConfigField, value: string) => {
    setSubjectConfigs(prev => ({ ...prev, [subjectName]: updateSubjectConfig(programme, subjectName,
      prev[subjectName] ?? newConfig(subjectName), field, value) }));
  };

  // ─── Rest day toggle ────────────────────────────────────────────────────

  const toggleRestDay = (day: string) => {
    setRestDays(prev => {
      const next = new Set(prev);
      if (next.has(day)) next.delete(day); else next.add(day);
      return next;
    });
  };

  // ─── Build final profile ────────────────────────────────────────────────

  const buildProfile = (): StudentSubjectProfile => {
    const subjects = Array.from(selectedSubjects).map(name =>
      saveSubjectConfig(programme, name, subjectConfigs[name] ?? newConfig(name)));
    const now = new Date().toISOString();
    return {
      subjects,
      examStartDate: isJunior && yearGroup !== '3rd' ? null : examDate,
      restDays: Array.from(restDays),
      // Preserve the curriculum plumbing — rebuilding the profile without it
      // leaves the student curriculum-less for the rest of the session.
      // Conditional spreads, not plain assignment: an absent optional field
      // must be omitted, never written as undefined (see the grades above).
      ...(yearGroup ? { yearGroup } : {}),
      ...(yearGroup ? { curriculumLevel: yearGroupToCurriculumLevel(yearGroup) } : existingProfile?.curriculumLevel ? { curriculumLevel: existingProfile.curriculumLevel } : {}),
      ...(existingProfile?.defaultBlockDuration ? { defaultBlockDuration: existingProfile.defaultBlockDuration } : {}),
      createdAt: existingProfile?.createdAt || now,
      updatedAt: now,
    };
  };

  // ─── Projected points gain ──────────────────────────────────────────────

  const projectedGain = useMemo(() => {
    let totalCurrentPoints = 0;
    let totalTargetPoints = 0;
    for (const name of selectedSubjects) {
      const config = subjectConfigs[name];
      if (!config) continue;
      const lcSubject = LC_SUBJECTS.find(s => s.name === name);
      const isMaths = lcSubject?.isMaths || false;
      totalCurrentPoints += getPointsForGrade(config.currentGrade, isMaths);
      totalTargetPoints += getPointsForGrade(config.targetGrade, isMaths);
    }
    return totalTargetPoints - totalCurrentPoints;
  }, [selectedSubjects, subjectConfigs]);

  // ─── Grouped subjects ──────────────────────────────────────────────────

  const groupedSubjects = useMemo(() => {
    const groups: Record<string, LCSubject[]> = {};
    for (const subj of catalogueForProgramme(programme)) {
      if (!groups[subj.group]) groups[subj.group] = [];
      groups[subj.group].push(subj);
    }
    return groups;
  }, [programme]);

  // ─── Step validation ───────────────────────────────────────────────────

  const canProceed = () => {
    switch (step) {
      case 1: return true;
      case 2: return selectedSubjects.size > 0;
      case 3: return Array.from(selectedSubjects).every(name =>
        subjectLevels(programme, name).includes(subjectConfigs[name]?.level ?? 'common'));
      case 4: return (isJunior && yearGroup !== '3rd') || examDate.length > 0 && getDaysUntil(examDate) > 0;
      case 5: return restDays.size < 7; // must have at least 1 study day
      case 6: return true;
      default: return false;
    }
  };


  const daysLeft = getDaysUntil(examDate);
  // Sentence case (owner, 29 Nov 2026, the Study profile in the new look): capital letters only, no
  // other word changed. "Study profile" is the sheet's name; each step's question opens its body.
  const titles = ['Set up your subjects','Select your subjects','Set your grades','When do exams start?','Rest days','Your study profile'];
  const descriptions = [
    'A few details to personalise your Launchpad tools.',
    `Tap to select. ${selectedSubjects.size} selected`,
    'Set where you are now and where you want to be.',
    "We'll use this to plan your study intensity.",
    "Tap any days where study isn't possible. Your sessions will be redistributed across the remaining days.",
    'Review your details before saving.',
  ];
  // Continue goes ahead only when the step allows it (canProceed, as before); when it cannot, the
  // line above it says what is missing and takes the student there (components.md: no silent
  // disabled button). The sentences are new words: in FOR-ALEX for the owner.
  const stepBody = useRef<HTMLDivElement>(null);
  const missing: Record<Step, string | null> = { 1: null, 2: 'Choose at least one subject.', 3: 'Choose a level for each subject.', 4: 'Choose a date after today.', 5: 'Keep at least one study day.', 6: null };
  const waiting: MissingStep | undefined = !canProceed() && missing[step] ? { sentence: missing[step]!, goTo: stepBody } : undefined;
  return <Sheet open onClose={onClose} title="Study profile" titleSize="small" className="sp-sheet" flow={{ step, total: TOTAL_STEPS }} footer={<>
    {step < TOTAL_STEPS
      ? <Button kind="main" size="lg" block arrow="forward" missing={waiting} onClick={goNext}>{step === 1 ? 'Get started' : 'Continue'}</Button>
      : <Button kind="main" size="lg" block arrow="forward" onClick={() => onComplete(buildProfile())}>{isEditMode ? 'Update & save' : 'Save & continue'}</Button>}
    <TextButton tone="quiet" className="sp-back" onClick={step > 1 ? goBack : onClose}>{step > 1 ? 'Back' : 'Do this later'}</TextButton>
  </>}>
    <h3 className="t-title sp-question">{titles[step - 1]}</h3>
    {descriptions[step - 1] ? <p className="t-sub sp-sub">{descriptions[step - 1]}</p> : null}
    <div ref={stepBody} className="sp-body">
    {step === 1 && <>
      <p className="t-sub sp-lead">{isJunior ? 'Tell us about your subjects.' : 'Tell us about your Leaving Cert subjects.'} This takes about 2 minutes.</p>
      <ul className="sp-rows">
        <li><span><span className="t-readout sp-n">01</span>Your subjects and grade targets</span></li>
        <li><span><span className="t-readout sp-n">02</span>Your exam date and study week</span></li>
      </ul>
    </>}
    {step === 2 && <SubjectCardPicker groups={groupedSubjects} selected={selectedSubjects} onToggle={toggleSubject} />}
    {step === 3 && <SubjectGradeCards programme={programme} selected={selectedSubjects} configs={subjectConfigs} onUpdate={updateConfig} />}
    {step === 4 && <>
      <Field id="subject-setup-exam-date" label="Exam start date" type="date" value={examDate} onChange={event => setExamDate(event.target.value)} />
      {daysLeft > 0 && <p className="sp-count"><strong>{daysLeft}</strong><span>days to go</span></p>}
    </>}
    {step === 5 && <>
      <div className="sp-days">{DAYS_OF_WEEK.map(day => <button key={day} type="button" className="sp-day" aria-pressed={restDays.has(day)} aria-label={`${DAY_SHORTS[day]}, ${restDays.has(day) ? 'rest day' : 'study day'}`} onClick={() => toggleRestDay(day)}>
        <span>{DAY_SHORTS[day]}</span>{restDays.has(day) ? <span>Rest</span> : <Check className="ui-icon" width={16} height={16} strokeWidth={1.75} aria-hidden="true" />}
      </button>)}</div>
      <p className="t-meta sp-meta" role="status">{7 - restDays.size} study {7 - restDays.size === 1 ? 'day' : 'days'} per week{restDays.size > 0 ? ` — ${restDays.size} rest ${restDays.size === 1 ? 'day' : 'days'}` : ''}</p>
    </>}
    {step === 6 && <>
      <ul className="sp-rows">
      {Array.from(selectedSubjects).map(name => {
        const config = subjectConfigs[name];
        if (!subjectUsesExamGrades(programme, name)) return <li key={name}><span>{name}</span><span className="sp-value">{subjectAssessmentNote(programme, name)}</span></li>;
        if (!config) return null;
        const isMaths = LC_SUBJECTS.find(subject => subject.name === name)?.isMaths || false;
        const gain = getPointsForGrade(config.targetGrade, isMaths) - getPointsForGrade(config.currentGrade, isMaths);
        return <li key={name}><span>{name}<small>{LEVEL_LABELS[config.level]} Level</small></span><span className="sp-value">{(isJunior ? config.currentBand : config.currentGrade) ?? 'Set later'} → {(isJunior ? config.targetBand : config.targetGrade) ?? 'Set later'}{!isLca && !isJunior && gain > 0 && <small>+{gain} pts</small>}</span></li>;
      })}
      <li><span>Exams start</span><span className="sp-value">{new Date(`${examDate}T12:00:00`).toLocaleDateString('en-IE',{ day: 'numeric', month: 'short', year: 'numeric' })}</span></li>
      <li><span>Rest days</span><span className="sp-value">{restDays.size ? Array.from(restDays).map(day => DAY_SHORTS[day]).join(', ') : 'None selected'}</span></li>
      </ul>
      {!isLca && !isJunior && <p className="sp-gain"><span>Projected CAO points gain</span><strong>{projectedGain > 0 ? `+${projectedGain}` : projectedGain}</strong></p>}
      <p className="t-meta sp-meta">{daysLeft} days left · {restDays.size} rest {restDays.size === 1 ? 'day' : 'days'}</p>
    </>}
    </div>
  </Sheet>;
};

export default SubjectOnboarding;
