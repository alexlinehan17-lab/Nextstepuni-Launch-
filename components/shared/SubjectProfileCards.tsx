import React from 'react';
import { ChoiceTile } from '../ui/Choice';
import { getSubjectStarCrew } from '../../data/subjectStarCrew';
import { LC_SUBJECTS, JC_BANDS, LEVEL_LABELS, SUBJECT_GROUP_LABELS, fixedLevelNote, getGradesForLevel, getPointsForGrade, gradeRank, subjectLevels, subjectProgramme, subjectUsesExamGrades, subjectAssessmentNote, targetGradesFor, type Grade, type Level, type LCSubject, type YearGroup, type SubjectProgramme } from '../subjectData';
import { newSubjectConfig, type GradeConfig, type SubjectConfigField } from './subjectProfileModel';
export type { GradeConfig } from './subjectProfileModel';
import './subject-profile.css';

/* The subject picker and the grade cards of Study profile and Change subjects, in the system (area 12, 29 Nov
   2026): a subject is a choice tile with its Star Crew character at the left and the square tick (pick
   several), chosen in the ink outline; a subject's grades lie on the page under a hairline, each control a
   box with a line, chosen in the ink outline (no ink fill, no orange). Every control is today's. */

export function SubjectCardPicker({ groups, selected, onToggle }: { groups: Record<string, LCSubject[]>; selected: Set<string>; onToggle: (name: string) => void }) {
  return <>{Object.entries(groups).map(([group, subjects]) => <section key={group} className="sp-group">
    <p className="t-label sp-group-label">{SUBJECT_GROUP_LABELS[group as LCSubject['group']] ?? group}</p>
    <div className="sp-subjects">{subjects.map(subject => <ChoiceTile key={subject.name} kind="several" className="sp-subject" chosen={selected.has(subject.name)}
      aria-label={subject.label ?? subject.name} art={getSubjectStarCrew(subject.name)?.src} label={subject.label ?? subject.name}
      meta={selected.has(subject.name) ? 'Added' : 'Add'} onClick={() => onToggle(subject.name)} />)}</div>
  </section>)}</>;
}

export function SubjectGradeCards({ selected, configs, onUpdate, yearGroup, programme = subjectProgramme(yearGroup) }: { programme?: SubjectProgramme; yearGroup?: YearGroup; selected: Set<string>; configs: Record<string, GradeConfig>; onUpdate: (name: string, field: SubjectConfigField, value: string) => void }) {
  return <>{Array.from(selected).map(name => {
    const config = configs[name] || newSubjectConfig(programme, name);
    const junior = programme === 'jc';
    const lca = programme === 'lca';
    const levels = subjectLevels(programme, name);
    if (!subjectUsesExamGrades(programme, name)) return <section key={name} className="sp-grade-card"><header className="sp-grade-header"><h3>{name}</h3></header><p className="t-meta sp-note">{subjectAssessmentNote(programme, name)}</p></section>;
    const validLevel = levels.includes(config.level);
    const levelNote = junior || lca ? null : fixedLevelNote(name);
    const grades = junior ? JC_BANDS : getGradesForLevel(config.level);
    const targetGrades = junior ? JC_BANDS : targetGradesFor(config.level);
    const isMaths = LC_SUBJECTS.find(subject => subject.name === name)?.isMaths || false;
    const gain = getPointsForGrade(config.targetGrade, isMaths) - getPointsForGrade(config.currentGrade, isMaths);
    return <section key={name} className="sp-grade-card">
      <header className="sp-grade-header"><h3>{name}</h3>{levels.length > 1 ? <div className="sp-levels" role="group" aria-label={`${name} level`}>
        {levels.map((level: Level) => <button key={level} type="button" className="sp-level" aria-pressed={config.level === level} onClick={() => onUpdate(name, 'level', level)}>{LEVEL_LABELS[level]}</button>)}
      </div> : null}</header>
      {levelNote && <p className="t-meta sp-note">{levelNote}</p>}
      {!validLevel && <p className="t-meta sp-note">Choose your level. Grades can be added later.</p>}
      {validLevel && (junior ? ['currentBand','targetBand'] as const : ['currentGrade','targetGrade'] as const).map(field => <div key={field}>
        <p className="t-meta sp-grade-label">{(field === 'currentGrade' || field === 'currentBand') ? 'Where I am now' : 'My target'}</p>
        <div className="sp-grade-options" role="group" aria-label={`${name} ${(field === 'currentGrade' || field === 'currentBand') ? junior ? 'current band' : 'current grade' : junior ? 'target band' : 'target grade'}`}>
          {((field === 'targetGrade' || field === 'targetBand') ? targetGrades : grades).map(grade => <button key={grade} type="button" className="sp-grade" aria-pressed={config[field] === grade} disabled={!junior && field === 'targetGrade' && gradeRank(grade as Grade) < gradeRank(config.currentGrade)} onClick={() => onUpdate(name,field,grade)}>{grade}</button>)}
        </div>
      </div>)}
      {!lca && !junior && gradeRank(config.targetGrade) > gradeRank(config.currentGrade) && <p className="t-meta sp-grade-result"><span>{config.currentGrade} → {config.targetGrade}</span><span>+{gain} pts</span></p>}
    </section>;
  })}</>;
}
