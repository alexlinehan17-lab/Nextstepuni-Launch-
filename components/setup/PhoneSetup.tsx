/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Your setup on a phone (Alex, 15 Dec 2026): each part is one box that says what it holds and opens its editor, and
 * the subjects, with the points they add up to, have a page of their own. Laptops and iPads keep YourSetupView.tsx's
 * own page; what is stored, and every editor, is the same for both.
 */
import { useState } from 'react';
import { ArrowRight } from 'lucide-react';
import type { SetupSummary } from './yourSetupModel';
import type { YearGroup } from '../subjectData';
import type { useStudyNotifications } from '../../hooks/useStudyNotifications';
import { nextYearAction } from '../../utils/authUtils';
import { Button } from '../ui/Button';
import { ChoiceGroup, Switch } from '../ui/Choice';
import { Drawing, SubjectDrawing } from '../ui/Drawing';
import { List, Row } from '../ui/List';
import { PartBox, PhoneHead, PhonePage, RowWords, useInnerPage } from '../ui/PhonePage';
import { Sheet } from '../ui/Sheet';
import './phone-setup.css';

interface Props {
  setup: SetupSummary;
  hasProfile: boolean;
  yearGroup?: YearGroup;
  darkMode: boolean;
  quiz?: { on: boolean; set: (on: boolean) => void };
  notify: ReturnType<typeof useStudyNotifications>;
  /** The exam date's own form, or nothing where this student has no date to set. */
  dateForm?: (close: () => void) => React.ReactNode;
  onBack: () => void;
  onFinishSetup: () => void;
  onEditSubjects: () => void;
  onEditNorthStar: () => void;
  onAdvanceYear: () => void;
  onOpenPlanner: () => void;
  onSetDarkMode: (dark: boolean) => void;
}

const MOST_POINTS = 625;
const isGrade = (value: string | null) => value === null || value.length <= 2;

/** "7 subjects, all Higher", "7 subjects, 5 Higher, 2 Ordinary", or the count alone where they have no level. */
export function subjectsLine(subjects: SetupSummary['subjects']): string {
  const count = `${subjects.length} ${subjects.length === 1 ? 'subject' : 'subjects'}`;
  const levels = new Map<string, number>();
  for (const subject of subjects) if (subject.level !== 'Common') levels.set(subject.level, (levels.get(subject.level) ?? 0) + 1);
  if (levels.size === 0) return count;
  const [first] = levels;
  if (levels.size === 1 && first[1] === subjects.length) return subjects.length === 1 ? `${count}, ${first[0]}` : `${count}, all ${first[0]}`;
  return `${count}, ${[...levels].map(([level, n]) => `${n} ${level}`).join(', ')}`;
}

export default function PhoneSetup({
  setup, hasProfile, yearGroup, darkMode, quiz, notify, dateForm,
  onBack, onFinishSetup, onEditSubjects, onEditNorthStar, onAdvanceYear, onOpenPlanner, onSetDarkMode,
}: Props) {
  const inner = useInnerPage<'subjects'>();
  const [sheet, setSheet] = useState<'year' | 'date' | 'appearance' | null>(null);
  const close = () => setSheet(null);
  const nextYear = yearGroup ? nextYearAction(yearGroup) : null;

  if (inner.page === 'subjects') return <SubjectsAndGoals setup={setup} onBack={inner.back} onEditSubjects={onEditSubjects} />;

  const { year, exam, northStar, subjects, points, week, studyDays, blockMinutes } = setup;
  return (
    <PhonePage title="Your setup" over="Your profile" onBack={onBack} className="psu">
      <PhoneHead headline={<>Everything you{' '}<br />set up, in{' '}<br />one place.</>} art={<Drawing src="/assets/star-crew/companions/wayfinder.png" size={104} maxWidth={124} maxHeight={104} eager />} />

      {!hasProfile && <section className="psu-empty" aria-labelledby="psu-empty-title">
        <h2 id="psu-empty-title" className="t-heading">You haven&apos;t finished setting up yet.</h2>
        <p className="t-sub">Tell us your year, your subjects and the grades you&apos;re aiming for, and your plan builds around them.</p>
        <Button kind="main" size="lg" block arrow="forward" onClick={onFinishSetup}>Finish setting up</Button>
      </section>}

      <div className="psu-parts">
        <List boxed>
          <Row key="year" title="School year" value={<RowWords>{year?.label || 'Not set'}</RowWords>} onPress={() => setSheet('year')} />
          {exam || dateForm ? <Row key="exam" title="Exams start" value={<RowWords>{exam?.label ?? 'Not set'}</RowWords>}
            meta={exam ? exam.daysAway > 0 ? `${exam.daysAway} ${exam.daysAway === 1 ? 'day' : 'days'} to go` : 'Underway' : undefined}
            onPress={dateForm ? () => setSheet('date') : undefined} /> : null}
        </List>

        <PartBox name="Your North Star" title={northStar?.title ?? 'Not set yet'} onPress={onEditNorthStar}
          label={northStar ? `Your North Star: ${northStar.title}. Edit` : 'Set your North Star'}>
          {northStar ? <span className="psu-vision">
            {northStar.vision.map(card => card.art ? <Drawing key={card.id} src={card.art} size={42} maxWidth={46} maxHeight={46} /> : null)}
            <span className="t-meta">{northStar.statement}</span>
          </span> : <span className="t-meta psu-quiet">Pick what you&apos;re working towards and it will guide your recommendations.</span>}
        </PartBox>

        {hasProfile && <PartBox name="Subjects and goals" title={subjects.length ? subjectsLine(subjects) : 'No subjects yet'}
          label={subjects.length ? `Subjects and goals: ${subjectsLine(subjects)}. Open` : 'Choose your subjects'}
          onPress={subjects.length ? () => inner.open('subjects') : onEditSubjects}>
          {subjects.length ? <span className="psu-crew">{subjects.map(subject => <SubjectDrawing key={subject.name} subject={subject.name} size={40} maxWidth={44} maxHeight={44} />)}</span> : null}
          {points ? <span className="psu-figures">
            <span><b>{points.current}</b><span className="t-meta">your grades now</span></span>
            <span><b>{points.target}</b><span className="t-meta">your goal</span></span>
          </span> : null}
        </PartBox>}

        {hasProfile && <PartBox name="Your study week" title={`${studyDays} ${studyDays === 1 ? 'day' : 'days'}${blockMinutes ? `, ${blockMinutes}-minute blocks` : ''}`}
          label={`Your study week: ${studyDays} study ${studyDays === 1 ? 'day' : 'days'}, rest on ${week.filter(day => !day.study).map(day => day.day).join(', ') || 'no day'}. Open Planner`} onPress={onOpenPlanner}>
          <span className="psu-week" aria-hidden="true">{week.map(day => <span key={day.day} data-study={day.study || undefined}><i />{day.short}</span>)}</span>
        </PartBox>}

        <List boxed>
          <Row key="appearance" title="Appearance" value={<RowWords>{darkMode ? 'Dark' : 'Light'}</RowWords>} onPress={() => setSheet('appearance')} />
          {quiz ? <Row key="quiz" title="Quiz after each session" meta="From the topics you studied"
            trailing={<Switch checked={quiz.on} onChange={quiz.set} label="Quiz after each session" />} /> : null}
          {notify.available ? <Row key="notify" title="Study timer notifications" meta={notify.blocked ? <span role="status">{notify.hint}</span> : 'One when your study time is up'}
            trailing={<Switch checked={notify.enabled} onChange={on => { if (on) void notify.turnOn(); else notify.turnOff(); }} label="Study timer notifications" />} /> : null}
        </List>
      </div>

      <Sheet open={sheet === 'year'} onClose={close} title="School year" className="psu-sheet">
        <div><p className="t-title">{!yearGroup ? 'We don’t have your school year on file.' : yearGroup === 'graduated' ? 'You’ve completed your Leaving Cert.' : `You’re in ${year?.label}.`}</p>
        {year && yearGroup !== 'graduated' && year.cycle !== 'Leaving Cert Applied' ? <p className="t-sub">{year.cycle}</p> : null}</div>
        {!yearGroup ? <Button size="lg" block onClick={() => { close(); onFinishSetup(); }}>Add my school year</Button>
          : nextYear && nextYear.kind !== 'terminal' ? <Button size="lg" block arrow="forward" onClick={() => { close(); onAdvanceYear(); }}>{nextYear.label}</Button>
            : nextYear?.label ? <p className="t-sub">{nextYear.label}</p> : null}
      </Sheet>
      <Sheet open={sheet === 'date'} onClose={close} title="Exam date" className="psu-sheet">{dateForm?.(close)}</Sheet>
      <Sheet open={sheet === 'appearance'} onClose={close} title="Appearance" className="psu-sheet">
        <ChoiceGroup kind="one" legend="Choose how the app looks." value={darkMode ? 'dark' : 'light'} onChange={value => onSetDarkMode(value === 'dark')}
          options={[{ value: 'light', label: 'Light' }, { value: 'dark', label: 'Dark' }]} />
      </Sheet>
    </PhonePage>
  );
}

function SubjectsAndGoals({ setup, onBack, onEditSubjects }: { setup: SetupSummary; onBack: () => void; onEditSubjects: () => void }) {
  const { points, subjects } = setup;
  const share = (value: number) => `${Math.min(100, (value / MOST_POINTS) * 100).toFixed(1)}%`;
  return (
    <PhonePage title="Subjects and goals" over="Your setup" onBack={onBack} className="psg">
      {points ? <section className="psg-points" aria-label="CAO points from your grades">
        <dl><div><dt className="t-meta">Your grades now</dt><dd>{points.current}</dd></div><div><dt className="t-meta">Your goal</dt><dd>{points.target}</dd></div></dl>
        <div className="psg-bar" aria-hidden="true"><i style={{ width: share(points.current) }} /><b style={{ left: share(points.target) }} /></div>
        <p className="t-meta psg-scale"><span aria-hidden="true">0</span><span>Best six subjects, with the maths bonus{points.counted < 6 ? ` (${points.counted} graded)` : ''}</span><span aria-hidden="true">{MOST_POINTS}</span></p>
      </section> : null}
      <ul className="psg-subjects" aria-label="Your subjects">{subjects.map(({ name, level, current, target }) => {
        // Grades are two characters and stand at the right; a Junior Cycle band is a word, so it goes under the name.
        const grades = isGrade(current) && isGrade(target);
        const under = [level === 'Common' ? null : level, grades ? null : `${current ?? 'Later'} to ${target ?? 'Later'}`].filter(Boolean).join(', ');
        return <li key={name}>
          <span className="psg-art"><SubjectDrawing subject={name} size={42} maxWidth={44} maxHeight={44} /></span>
          <span className="psg-name"><span className="t-row">{name}</span>{under ? <span className="t-meta">{under}</span> : null}</span>
          {grades && (current || target) ? <span className="psg-grades"><span><span className="sr-only">now </span>{current ?? 'Later'}</span><ArrowRight size={16} strokeWidth={1.75} aria-hidden="true" /><b><span className="sr-only">aiming for </span>{target ?? 'Later'}</b></span> : null}
        </li>;
      })}</ul>
      <Button size="lg" block className="psg-change" onClick={onEditSubjects}>Change subjects or goals</Button>
    </PhonePage>
  );
}
