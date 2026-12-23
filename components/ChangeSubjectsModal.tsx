/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState, useMemo, useRef } from 'react';
import { Sheet } from './ui/Sheet';
import { Button, TextButton } from './ui/Button';
import { usePhone } from '../hooks/useNativePhone';
import { SubjectCardPicker, SubjectGradeCards } from './shared/SubjectProfileCards';
import {
  type StudentSubjectProfile,
  catalogueForProgramme, subjectProgramme, subjectLevels, type LCSubject,
} from './subjectData';

import { newSubjectConfig, updateSubjectConfig, saveSubjectConfig, type GradeConfig, type SubjectConfigField } from './shared/subjectProfileModel';

// ─── Props ───────────────────────────────────────────────────────────────────

interface ChangeSubjectsModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (profile: StudentSubjectProfile) => void;
  currentProfile: StudentSubjectProfile;
}

// ─── Component ───────────────────────────────────────────────────────────────

const ChangeSubjectsModal: React.FC<ChangeSubjectsModalProps> = ({ isOpen, onClose, onSave, currentProfile }) => {
  const programme = subjectProgramme(currentProfile.yearGroup, currentProfile.curriculumLevel);
  const isJunior = programme === 'jc';
  const newConfig = (name: string) => newSubjectConfig(programme, name);
  const [step, setStep] = useState<1 | 2>(1);

  // Initialise from current profile
  const [selectedSubjects, setSelectedSubjects] = useState<Set<string>>(() =>
    new Set(currentProfile.subjects.map(s => s.subjectName))
  );

  const [subjectConfigs, setSubjectConfigs] = useState<Record<string, GradeConfig>>(() => {
    const configs: Record<string, GradeConfig> = {};
    for (const s of currentProfile.subjects) {
      configs[s.subjectName] = { level: s.level, currentGrade: s.currentGrade, targetGrade: s.targetGrade, currentBand: s.currentBand, targetBand: s.targetBand };
    }
    return configs;
  });

  // Reset state when modal opens with new profile data
  const [lastProfile, setLastProfile] = useState(currentProfile);
  if (currentProfile !== lastProfile) {
    setLastProfile(currentProfile);
    setSelectedSubjects(new Set(currentProfile.subjects.map(s => s.subjectName)));
    const configs: Record<string, GradeConfig> = {};
    for (const s of currentProfile.subjects) {
      configs[s.subjectName] = { level: s.level, currentGrade: s.currentGrade, targetGrade: s.targetGrade, currentBand: s.currentBand, targetBand: s.targetBand };
    }
    setSubjectConfigs(configs);
    setStep(1);
  }

  // ─── Subject toggle ──────────────────────────────────────────────────────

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

  // ─── Grade config update ─────────────────────────────────────────────────

  const updateConfig = (subjectName: string, field: SubjectConfigField, value: string) => {
    setSubjectConfigs(prev => ({ ...prev, [subjectName]: updateSubjectConfig(programme, subjectName,
      prev[subjectName] ?? newConfig(subjectName), field, value) }));
  };

  // ─── Grouped subjects ───────────────────────────────────────────────────

  const missingLevel = Array.from(selectedSubjects).some(name => !subjectLevels(programme, name).includes(subjectConfigs[name]?.level ?? 'common'));
  const phone = usePhone();
  const groupedSubjects = useMemo(() => {
    const groups: Record<string, LCSubject[]> = {};
    const catalogue = catalogueForProgramme(programme);
    // A phone shows one subject to a row, so the student's own come first (Alex, 15 Dec 2026). They keep their
    // place while the sheet is open: taking one off does not move it.
    const own = phone ? currentProfile.subjects.flatMap(({ subjectName }) => catalogue.find(subj => subj.name === subjectName) ?? []) : [];
    if (own.length) groups['Your subjects'] = own;
    for (const subj of catalogue) {
      if (own.includes(subj)) continue;
      if (!groups[subj.group]) groups[subj.group] = [];
      groups[subj.group].push(subj);
    }
    return groups;
  }, [programme, phone, currentProfile.subjects]);

  // ─── Save handler ───────────────────────────────────────────────────────

  const handleSave = () => {
    if (missingLevel) return;
    const subjects = Array.from(selectedSubjects).map(name =>
      saveSubjectConfig(programme, name, subjectConfigs[name] ?? newConfig(name)));
    const now = new Date().toISOString();
    onSave({
      subjects,
      examStartDate: currentProfile.examStartDate,
      restDays: currentProfile.restDays,
      // Carried through deliberately: dropping these rebuilt the in-memory
      // profile without a curriculum, so the rest of the session ran as if the
      // student had no year group. Conditional spreads, not plain assignment —
      // an absent optional field must be omitted, never written as undefined.
      ...(currentProfile.yearGroup ? { yearGroup: currentProfile.yearGroup } : {}),
      ...(currentProfile.curriculumLevel ? { curriculumLevel: currentProfile.curriculumLevel } : {}),
      ...(currentProfile.defaultBlockDuration ? { defaultBlockDuration: currentProfile.defaultBlockDuration } : {}),
      createdAt: currentProfile.createdAt,
      updatedAt: now,
    });
  };


  // The shared Sheet's flow (area 12, 29 Nov 2026): two steps that slide, sentence case, no other word
  // changed. Continue and Save go ahead only when they could before; when not, the line above says what
  // is missing (new words, in FOR-ALEX).
  const stepBody = useRef<HTMLDivElement>(null);
  return <Sheet open={isOpen} onClose={onClose} title="Change subjects" titleSize="small" className="sp-sheet" flow={{ step, total: 2 }} footer={<>
    {step === 1
      ? <Button kind="main" size="lg" block arrow="forward" missing={selectedSubjects.size === 0 ? { sentence: 'Choose at least one subject.', goTo: stepBody } : undefined} onClick={() => setStep(2)}>Continue</Button>
      : <Button kind="main" size="lg" block missing={missingLevel ? { sentence: 'Choose a level for each subject.', goTo: stepBody } : undefined} onClick={handleSave}>Save changes</Button>}
    {/* One way out (Alex, 24 Nov 2026: Back, Close, Cancel and Exit "shouldn't be duplicated"): Close at the top
        left leaves; step 2 keeps Back to step 1. Cancel under Continue was a second Close, so it is gone. */}
    {step === 2 ? <TextButton tone="quiet" className="sp-back" onClick={() => setStep(1)}>Back</TextButton> : null}
  </>}>
    <h3 className="t-title sp-question">{step === 1 ? 'Change your subjects' : 'Set your grades'}</h3>
    <p className="t-sub sp-sub">{step === 1 ? <>{isJunior ? 'Tap to select your subjects.' : 'Tap to select your Leaving Cert subjects.'} {selectedSubjects.size} selected</> : 'Set where you are now and where you want to be.'}</p>
    <div ref={stepBody} className="sp-body">
      {step === 1 ? <SubjectCardPicker groups={groupedSubjects} selected={selectedSubjects} onToggle={toggleSubject} /> : <SubjectGradeCards programme={programme} selected={selectedSubjects} configs={subjectConfigs} onUpdate={updateConfig} />}
    </div>
  </Sheet>;
};

export default ChangeSubjectsModal;
