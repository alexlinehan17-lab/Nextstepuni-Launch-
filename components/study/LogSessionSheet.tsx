/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Already studied? Log it": a student logs study they did away from the
 * timer (a free class, the library, the bus home). Feedback of 14 Nov and
 * 4 Dec 2026; the design and Alex's three choices of 4 Dec 2026: half the
 * timer's points, the last 7 days, the way in under Study's opening words.
 * Proposal page: https://claude.ai/artifact/T7kH7Dq1o4pj7jNK9VCxPm
 *
 * One sheet (a bottom sheet on a phone, a dialog on a laptop), opened from the
 * Study set-up, My Progress and a Planner block (filled in from the block).
 * It asks the subject (the student's own), the day and start, how long, and
 * how they worked. The main button names what is still missing. Saved, it
 * shows the record and an Undo; the session is written when the sheet closes
 * (services/awardLoggedSession.ts), so Undo never has to take points back.
 * The rules, and the sentence each one says, are in utils/loggedSession.ts.
 */
import React, { useEffect, useId, useLayoutEffect, useRef, useState } from 'react';
import { Sheet } from '../ui/Sheet';
import { Button, TextButton, type MissingStep } from '../ui/Button';
import { ChoiceTile, useRovingRadios } from '../ui/Choice';
import { Menu, MenuPanel, MenuRadioRows } from '../ui/Menu';
import { useAuth } from '../../contexts/AuthContext';
import { useOptionalProgress } from '../../contexts/ProgressContext';
import { DEMO_STUDENT_UID } from '../../data/devStudent';
import { DURATION_PRESETS, LOGGED_SESSION, type StudySessionRecord } from '../../studySessionData';
import { awardLoggedSession, holdLoggedSession, undoLoggedSession, type LoggedSessionAward } from '../../services/awardLoggedSession';
import {
  chosenMinutes, clock, defaultStart, lengthError, logDays, loggedPoints, loggedPointsOn, loggedRecord, parseClock, startError,
  type LoggedSessionType,
} from '../../utils/loggedSession';
import { StudySubjectArtwork } from './StudySubjectPicker';
import './log-session.css';

const HOW: { id: LoggedSessionType; label: string; detail: string }[] = [
  { id: 'new-learning', label: 'New learning', detail: 'Met it for the first time' },
  { id: 'practice', label: 'Practice', detail: 'Worked through questions' },
  { id: 'revision', label: 'Revision', detail: 'Recalled what I know' },
];

export type LogSessionFrom = 'study' | 'progress' | 'plan';

export interface LogSessionPrefill {
  subject?: string;
  sessionType?: LoggedSessionType;
  minutes?: number;
  /** The day of a Planner block; used when it is one of the days a log can go on. */
  dateKey?: string;
}

interface LogSessionSheetProps {
  open: boolean;
  onClose: () => void;
  /** The student's own subjects (the subject picker lists only those). */
  subjects: string[];
  /** Where it was opened from: names the way back once it is logged. */
  from: LogSessionFrom;
  prefill?: LogSessionPrefill;
  /** My Island, for "Spend them on your island". */
  onIsland?: () => void;
  /** Called once the log is written (a Planner block is then marked done). */
  onLogged?: (record: StudySessionRecord) => void;
}

const NO_SESSIONS: StudySessionRecord[] = [];

const BACK: Record<LogSessionFrom, string> = {
  study: 'Back to the study room',
  progress: 'Back to My Progress',
  plan: 'Back to Planner',
};

function words(list: string[]) {
  return list.length < 2 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list[list.length - 1]}`;
}

export default function LogSessionSheet({ open, onClose, subjects, from, prefill, onIsland, onLogged }: LogSessionSheetProps) {
  const id = useId();
  const { user } = useAuth();
  const uid = user?.uid;
  const isDemo = uid === DEMO_STUDENT_UID;
  const progress = useOptionalProgress();
  const studySessions = progress?.studySessions ?? NO_SESSIONS;

  const [now, setNow] = useState(() => new Date());
  const days = logDays(now);
  const firstDay = (key?: string) => (key && days.some(day => day.key === key) ? key : days[0].key);
  const [subject, setSubject] = useState('');
  const [dayKey, setDayKey] = useState(days[0].key);
  const [start, setStart] = useState<number | null>(null);
  const [preset, setPreset] = useState<number | null>(null);
  const [typed, setTyped] = useState('');
  const [how, setHow] = useState<LoggedSessionType | ''>('');
  const [saved, setSaved] = useState<LoggedSessionAward | null>(null);
  const written = useRef(false);

  // Each opening starts afresh, from the Planner block when there is one (before it is drawn, so the
  // last log never shows for a frame).
  useLayoutEffect(() => {
    if (!open) return;
    const at = new Date();
    const fresh = logDays(at);
    setNow(at);
    setSubject(prefill?.subject && subjects.includes(prefill.subject) ? prefill.subject : '');
    setDayKey(prefill?.dateKey && fresh.some(day => day.key === prefill.dateKey) ? prefill.dateKey : fresh[0].key);
    setStart(null);
    const minutes = prefill?.minutes;
    const isPreset = DURATION_PRESETS.some(item => item.minutes === minutes);
    setPreset(minutes && isPreset ? minutes : null);
    setTyped(minutes && !isPreset ? String(minutes) : '');
    setHow(prefill?.sessionType ?? '');
    setSaved(null);
    written.current = false;
    // Only on opening: what the student then changes is theirs.
  }, [open]);

  // The write waits for the sheet to close, so Undo is free. If the sheet goes away some other
  // way (the screen behind it changed), the held log is still written.
  const held = useRef<LoggedSessionAward | null>(null);
  held.current = saved;
  const write = (award: LoggedSessionAward) => {
    if (written.current) return;
    written.current = true;
    if (isDemo) {
      progress?.updateDemoProgress(current => ({
        ...current,
        studySessions: [...(current.studySessions ?? []), award.record],
        pointsData: { ...current.pointsData, totalEarned: (current.pointsData?.totalEarned ?? 0) + award.points },
      }));
    } else if (uid) {
      // Journey Points (4 Dec 2026): the server pays for the log (half the timer's rate, its own
      // daily limit, the streak rules) from what was studied; the record itself carries no award.
      // Sent only now, when the log is kept, so Undo never has anything to take back.
      const outcome = progress?.sendJourneyEvent?.('logged', award.record.id, {
        studiedOn: award.record.studiedOn ?? award.record.date,
        startAt: award.record.startedAt,
        minutes: award.record.minutes ?? Math.round(award.record.actualSeconds / 60),
      });
      const kept = outcome ? { record: { ...award.record, pointsEarned: Math.min((LOGGED_SESSION.MAX_EARNING_MINUTES_PER_LOG / 10) * LOGGED_SESSION.PER_10_MINUTES, outcome.earned) }, points: 0 } : award;
      progress?.addStudySession(kept.record);
      void awardLoggedSession(uid, kept).then(ok => { if (ok) progress?.reloadProgress(); });
    }
    onLogged?.(award.record);
  };
  const writeRef = useRef(write);
  writeRef.current = write;
  useEffect(() => () => { if (held.current) writeRef.current(held.current); }, []);

  // Closing writes the log once; the record stays on show while the sheet leaves.
  const finish = (then?: () => void) => {
    if (saved) write(saved);
    onClose();
    then?.();
  };

  const subjectStep = useRef<HTMLDivElement>(null);
  const whenStep = useRef<HTMLDivElement>(null);
  const lengthStep = useRef<HTMLDivElement>(null);
  const howStep = useRef<HTMLDivElement>(null);
  const howKeys = useRovingRadios(HOW.length, HOW.findIndex(item => item.id === how), index => setHow(HOW[index].id));

  const minutes = chosenMinutes(preset, typed);
  const lengthWrong = lengthError(preset, typed);
  const lengthOk = minutes != null && !lengthWrong && minutes >= LOGGED_SESSION.MIN_MINUTES;
  const startAt = start ?? defaultStart(dayKey, now, lengthOk ? minutes : null);
  const startWrong = lengthOk ? startError({ dayKey, start: startAt, minutes: minutes!, now, sessions: studySessions }) : '';
  const earnedThatDay = loggedPointsOn(studySessions, dayKey);
  const points = lengthOk ? loggedPoints(minutes!, earnedThatDay) : 0;
  const day = days.find(item => item.key === dayKey) ?? days[0];
  const dayWord = day.key === days[0].key ? 'today' : day.key === days[1]?.key ? 'yesterday' : day.label;

  const still: string[] = [];
  if (!subject) still.push('your subject');
  if (!lengthOk) still.push('how long');
  if (!how) still.push('how you worked');
  const missingLabel = !subject ? 'Choose your subject' : !lengthOk ? 'Choose how long' : !how ? 'Choose how you worked' : startWrong ? 'Change the start time' : null;
  const missing: MissingStep | undefined = missingLabel
    ? still.length
      ? { sentence: `Still to choose: ${words(still)}.`, goTo: !subject ? subjectStep : !lengthOk ? lengthStep : howStep }
      : { sentence: 'The start time needs changing.', goTo: whenStep }
    : undefined;

  const log = () => {
    if (missing || !minutes || !how) return;
    const award = { record: loggedRecord({ subject, sessionType: how, dayKey, start: startAt, minutes, points, now: Date.now() }), points };
    if (uid && !isDemo) holdLoggedSession(uid, award);
    setSaved(award);
  };
  const undo = () => {
    if (written.current) return;
    if (saved && uid && !isDemo) undoLoggedSession(uid, saved.record.id);
    setSaved(null);
  };

  const pointsWhy = !lengthOk ? '' : points === 0 && earnedThatDay > 0
    ? `Logs have already earned the most they can for ${dayWord} (${LOGGED_SESSION.MAX_JP_PER_DAY} JP). It still counts towards your time.`
    : earnedThatDay > 0 && points < loggedPoints(minutes!)
      ? `Logs earn up to ${LOGGED_SESSION.MAX_JP_PER_DAY} JP a day, and ${dayWord} has ${LOGGED_SESSION.MAX_JP_PER_DAY - earnedThatDay} left.`
      : minutes! > LOGGED_SESSION.MAX_EARNING_MINUTES_PER_LOG
        ? `Half the timer’s rate: 5 for every 10 minutes. Only the first ${LOGGED_SESSION.MAX_EARNING_MINUTES_PER_LOG} minutes of a log earn points.`
        : `Half the timer’s rate: 5 for every 10 minutes, counting up to ${LOGGED_SESSION.MAX_EARNING_MINUTES_PER_LOG} minutes a log.`;

  const form = (
    <div className="lsn-form">
      <div className="lsn-intro">
        <div>
          <h3 className="t-title">Already studied?</h3>
          <p className="t-sub">Log study you did away from the timer: a free class, the library, the bus home.</p>
        </div>
        {subject ? <span className="lsn-face"><StudySubjectArtwork subject={subject} size={76} /></span> : null}
      </div>

      <div ref={subjectStep} className="lsn-q" data-step="subject">
        <p className="lsn-ql" id={`${id}-subject`}>Subject</p>
        {subjects.length ? (
          <MenuPanel label="Subject" buttonLabel={subject ? `Subject: ${subject}` : 'Choose a subject'} align="start"
            buttonClassName="ui-menu-btn ui-menu-btn--block lsn-subject-btn" className="lsn-subject-menu" face={subject
              ? <><span className="lsn-subject-art" aria-hidden="true"><StudySubjectArtwork subject={subject} size={30} /></span><span className="lsn-subject-name">{subject}</span></>
              : <span className="lsn-subject-name lsn-subject-name--empty">Choose a subject</span>}>
            <MenuRadioRows label="Subject" value={subject} onChange={setSubject}
              options={subjects.map(name => ({ value: name, label: name, art: <StudySubjectArtwork subject={name} size={30} /> }))} />
          </MenuPanel>
        ) : <p className="t-meta">Add your subjects in your profile first, then log a session.</p>}
      </div>

      <div ref={whenStep} className="lsn-q" data-step="when">
        <p className="lsn-ql">When</p>
        <div className="lsn-when">
          <Menu label="Day" block className="lsn-day" value={dayKey} onChange={key => setDayKey(firstDay(key))}
            options={days.map(item => ({ value: item.key, label: item.label }))} />
          <label className="lsn-time" data-wrong={startWrong ? '' : undefined}>
            <span>Started at</span>
            <input type="time" step={300} value={clock(startAt)} aria-invalid={startWrong ? true : undefined}
              aria-describedby={startWrong ? `${id}-start-err` : undefined}
              onChange={event => { const value = parseClock(event.target.value); if (value != null) setStart(value); }} />
          </label>
        </div>
        {startWrong ? <p id={`${id}-start-err`} className="lsn-err" role="status">{startWrong}</p> : null}
      </div>

      <div ref={lengthStep} className="lsn-q" data-step="length">
        <p className="lsn-ql" id={`${id}-length`}>How long</p>
        <div className="lsn-lens" role="group" aria-labelledby={`${id}-length`}>
          {DURATION_PRESETS.map(item => (
            <ChoiceTile key={item.minutes} kind="toggle" compact className="lsn-len" chosen={typed === '' && preset === item.minutes}
              label={`${item.minutes} min`} onClick={() => { setTyped(''); setPreset(item.minutes); }} />
          ))}
          <label className="lsn-other" data-chosen={typed !== '' || undefined}>
            <input type="text" inputMode="numeric" enterKeyHint="done" maxLength={3} placeholder="Other" value={typed}
              aria-label="Other length in minutes" aria-invalid={lengthWrong ? true : undefined}
              aria-describedby={lengthWrong ? `${id}-length-err` : undefined}
              onChange={event => setTyped(event.target.value.replace(/[^\d]/g, ''))} />
            <span aria-hidden="true">min</span>
          </label>
        </div>
        {lengthWrong ? <p id={`${id}-length-err`} className="lsn-err" role="status">{lengthWrong}</p> : null}
      </div>

      <div className="lsn-q" data-step="how">
        <p className="lsn-ql" id={`${id}-how`}>How did you work?</p>
        <div ref={howStep} role="radiogroup" aria-labelledby={`${id}-how`} className="lsn-how">
          {HOW.map((item, index) => (
            <ChoiceTile key={item.id} chosen={how === item.id}
              ref={element => { howKeys.refs.current[index] = element; }}
              tabIndex={howKeys.tabIndexOf(index)} onKeyDown={event => howKeys.onKeyDown(event, index)}
              label={item.label} meta={item.detail} onClick={() => setHow(item.id)} />
          ))}
        </div>
      </div>

      <div className="lsn-onsave">
        <p className="t-label">On saving</p>
        {subject && lengthOk ? <>
          <p className="lsn-onrow"><span>Journey Points</span><b>{`+${points} JP`}</b></p>
          <p className="t-meta">{pointsWhy}</p>
        </> : <p className="t-meta">Choose a subject and how long to see your points.</p>}
      </div>
      <div className="lsn-note">
        <p className="t-label">Logged time</p>
        <p className="t-meta">Earns half the timer’s points and is marked as logged on your record. Only log study you really did.</p>
      </div>
    </div>
  );

  const record = saved?.record;
  // Logged: the record's headline is read out, as the timed session's saved screen does.
  const savedTitle = useRef<HTMLHeadingElement>(null);
  useEffect(() => { if (saved) savedTitle.current?.focus({ preventScroll: true }); }, [saved]);
  const savedView = record ? (
    <div className="lsn-saved">
      <span className="lsn-saved-art"><StudySubjectArtwork subject={record.subject} size={104} /></span>
      <p className="t-label">Your record</p>
      <h3 className="t-title" tabIndex={-1} ref={savedTitle}>Session logged.</h3>
      <p className="t-sub">{`${record.plannedMinutes} minutes of ${record.subject} is on your record, marked as logged.`}</p>
      <dl className="lsn-figs">
        <div><dt>Time logged</dt><dd>{record.plannedMinutes}<small> min</small></dd></div>
        <div><dt>Journey Points</dt><dd>{`+${saved!.points}`}<small> JP</small></dd></div>
      </dl>
      <p className="t-meta lsn-undo">Logged it by mistake? <TextButton className="lsn-undo-btn" onClick={undo}>Undo</TextButton></p>
    </div>
  ) : null;

  const summary = !missing && lengthOk && minutes
    ? `${subject} · ${minutes} min · ${dayWord} from ${clock(startAt)} · +${points} JP`
    : null;

  const footer = record ? (
    <>
      {onIsland && saved!.points > 0 ? <Button kind="main" size="lg" block arrow="forward" onClick={() => finish(onIsland)}>Spend them on your island</Button> : null}
      <Button kind={onIsland && saved!.points > 0 ? 'second' : 'main'} size="lg" block onClick={() => finish()}>{BACK[from]}</Button>
    </>
  ) : (
    <>
      {summary ? <p className="lsn-sum">{summary}</p> : null}
      <Button kind="main" size="lg" block arrow="forward" missing={missing} onClick={log}>
        {missingLabel ?? `Log ${minutes} minutes`}
      </Button>
    </>
  );

  return (
    <Sheet open={open} onClose={() => finish()} title="Log a session" className="lsn-sheet" footer={footer}>
      {savedView ?? form}
    </Sheet>
  );
}

/** "Already studied? Log it": the way in under Study's opening words. */
export function LogSessionLink({ onPress, className = '' }: { onPress: () => void; className?: string }) {
  return <TextButton arrow="forward" className={`lsn-link ${className}`.trim()} onClick={onPress}>Already studied? Log it</TextButton>;
}
