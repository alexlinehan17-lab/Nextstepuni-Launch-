/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Planner & Study on a phone (Alex, 15 Dec 2026): the week as a strip of seven days, one day's blocks under it, and
 * the next block on the page's one sheet of paper with its Study button. The balance of the week, with what is
 * behind the plan, is a page of its own. PlannerWorkbench holds the plan, the saving and the sheets; this draws it.
 */
import { useContext, useEffect, useState, type ReactNode } from 'react';
import { ChevronLeft, ChevronRight, SkipForward } from 'lucide-react';
import { DAYS_OF_WEEK as days } from '../subjectData';
import type { SchoolEvent } from '../gc/GCKeyEvents';
import { Artwork } from '../learning/shared';
import { Button, Glyph, IconButton, TextButton } from '../ui/Button';
import { AnswerTick } from '../ui/Choice';
import { SubjectDrawing } from '../ui/Drawing';
import { List, PaperSheet, PressBox, Row } from '../ui/List';
import { useInnerPage } from '../ui/PhonePage';
import { PLAN_METHOD, planTime, type PlannerEntry } from './plannerWeek';
import { ToolBarContext, useToolBar } from './toolBar';
import './phone-planner.css';

export interface PhonePlannerProps {
  entries: PlannerEntry[];
  /** The week's seven dates, Monday first, with their keys. */
  dates: { date: Date; key: string }[];
  today: string;
  weekOffset: number; onWeekChange: (offset: number) => void;
  restDays: string[]; schoolEvents: SchoolEvent[];
  ledger: { subject: string; minutes: number }[];
  isComplete: (entry: PlannerEntry) => boolean; isSkipped: (entry: PlannerEntry) => boolean;
  /** Opens the block's own sheet: its to-dos, Already studied, Skip and the if-then. */
  onOpenBlock: (entry: PlannerEntry) => void;
  onStudy?: (entry: PlannerEntry) => void;
  onSettings: () => void;
  explanation: ReactNode;
}

const plural = (count: number, word: string) => `${count} ${word}${count === 1 ? '' : 's'}`;
const minutesOf = (entries: PlannerEntry[]) => entries.reduce((sum, entry) => sum + entry.block.durationMinutes, 0);
const blockWords = (entry: PlannerEntry) => `${PLAN_METHOD[entry.block.sessionType]}, ${entry.block.durationMinutes} minutes`;
/** "14 to 20 December", "30 November to 6 December". */
function weekWords(first: Date, last: Date): string {
  const month = (date: Date) => date.toLocaleDateString('en-IE', { month: 'long' });
  return `${first.getDate()}${first.getMonth() === last.getMonth() ? '' : ` ${month(first)}`} to ${last.getDate()} ${month(last)}`;
}

export function PhonePlanner({ entries, dates, today, weekOffset, onWeekChange, restDays, schoolEvents, ledger, isComplete, isSkipped, onOpenBlock, onStudy, onSettings, explanation }: PhonePlannerProps) {
  const inner = useInnerPage<'balance'>();
  useToolBar(inner.page === 'balance' ? { over: 'Planner & Study', title: 'The balance of your week' } : null);
  const inLaunchpad = useContext(ToolBarContext) !== null;
  const [chosenDay, setChosenDay] = useState<number | null>(null);
  // Another week opens on its own first day with work in it, not on the weekday last looked at.
  useEffect(() => setChosenDay(null), [weekOffset]);

  const todayIndex = dates.findIndex(({ key }) => key === today);
  const day = chosenDay ?? (todayIndex >= 0 ? todayIndex : entries[0]?.day ?? 0);
  const blocks = entries.filter(entry => entry.day === day);
  const waiting = (entry: PlannerEntry) => !isComplete(entry) && !isSkipped(entry);
  const next = blocks.find(waiting);
  const others = blocks.filter(entry => entry !== next);
  const events = (index: number) => schoolEvents.filter(event => event.date === dates[index].key);
  const planned = minutesOf(entries);
  const plannedSubjects = ledger.filter(row => row.minutes > 0);

  if (inner.page === 'balance') {
    const most = Math.max(1, ...ledger.map(row => row.minutes));
    const rows = [...ledger].sort((a, b) => b.minutes - a.minutes);
    return (
      <div className="ph-tool plp" tabIndex={-1}>
        {inLaunchpad ? null : <TextButton onClick={inner.back}>Back to your week</TextButton>}
        <div className="plp-balance-head">
          <h2 className="t-name">{planned % 60 || !planned ? planTime(planned) : plural(planned / 60, 'hour')}</h2>
          <p className="t-sub">{plural(plannedSubjects.length, 'subject')}, {plural(entries.length, 'block')}</p>
        </div>
        <ul className="plp-ledger" aria-label="Planned time for each subject">
          {rows.map(row => (
            <li key={row.subject}>
              <span className="plp-art"><SubjectDrawing subject={row.subject} size={56} maxHeight={52} maxWidth={52} /></span>
              <span className="plp-ledger-words">
                <span className="plp-ledger-line"><span className="t-row">{row.subject}</span><span className="t-readout">{planTime(row.minutes)}</span></span>
                <span className="plp-track" aria-hidden="true"><i style={{ width: `${row.minutes / most * 100}%` }} /></span>
              </span>
            </li>
          ))}
        </ul>
        <section className="plp-why" aria-labelledby="plp-why"><h3 id="plp-why" className="t-heading">Behind your plan</h3>{explanation}</section>
      </div>
    );
  }

  return (
    <div className="ph-tool plp" tabIndex={-1}>
      <h1 className="plp-title">A little room for what’s next.</h1>
      <div className="plp-week">
        <IconButton label="Previous timetable week" icon={<Glyph icon={ChevronLeft} size={20} />} aria-disabled={weekOffset <= 0 || undefined}
          onClick={() => { if (weekOffset > 0) onWeekChange(weekOffset - 1); }} />
        <div className="plp-week-words" aria-live="polite">
          <h2 className="t-row">{weekWords(dates[0].date, dates[6].date)}</h2>
          <p className="t-meta">{entries.length ? `${entries.filter(isComplete).length} of ${plural(entries.length, 'block')} done` : 'Nothing planned yet'}</p>
        </div>
        <IconButton label="Next timetable week" icon={<Glyph icon={ChevronRight} size={20} />} onClick={() => onWeekChange(weekOffset + 1)} />
      </div>
      {weekOffset !== 0 ? <div className="plp-now"><TextButton onClick={() => onWeekChange(0)}>This week</TextButton></div> : null}

      <div className="plp-days" role="group" aria-label="Choose a day">
        {dates.map(({ date, key }, index) => {
          const count = entries.filter(entry => entry.day === index).length;
          const school = events(index).length;
          return (
            <button key={key} type="button" className="plp-day" aria-pressed={index === day} data-empty={count ? undefined : ''} onClick={() => setChosenDay(index)}
              aria-label={[`${days[index]} ${date.getDate()}${key === today ? ', today' : ''}`, plural(count, 'block'), school ? plural(school, 'school event') : ''].filter(Boolean).join(', ')}>
              <span className="plp-day-letter">{days[index][0]}</span>
              <span className="plp-day-date">{date.getDate()}</span>
              <span className="plp-day-marks">{Array.from({ length: Math.min(count, 4) }, (_, mark) => <i key={mark} />)}{school ? <i data-school="" /> : null}</span>
            </button>
          );
        })}
      </div>

      <section className="plp-agenda" aria-labelledby="plp-day">
        <div className="plp-day-head">
          <h2 id="plp-day" className="t-heading">{days[day]}{dates[day].key === today ? <> <span className="plp-today">Today</span></> : null}</h2>
          {blocks.length ? <p className="t-sub">{plural(blocks.length, 'block')}, {planTime(minutesOf(blocks))}</p> : null}
        </div>
        {events(day).map(event => <p className="plp-event t-sub" key={event.id}>At school: {event.title}</p>)}

        {next ? (
          <PaperSheet className="plp-next" label="Your next block">
            <button type="button" className="plp-next-open" onClick={() => onOpenBlock(next)} aria-label={`${next.block.subjectName}, ${blockWords(next)}. Its to-dos and choices`}>
              <SubjectDrawing subject={next.block.subjectName} size={104} maxWidth={112} maxHeight={112} />
              <span className="plp-next-words">
                <span className="t-meta">{others.some(isComplete) ? 'Next up' : 'First up'}</span>
                <span className="plp-next-name">{next.block.subjectName}</span>
                <span className="t-sub">{blockWords(next)}</span>
              </span>
              <ChevronRight className="ph-chev" size={20} strokeWidth={1.75} aria-hidden="true" />
            </button>
            {onStudy ? <Button kind="main" size="lg" block arrow="forward" onClick={() => onStudy(next)}>Study this block</Button> : null}
          </PaperSheet>
        ) : null}
        {others.length ? (
          <div className="plp-blocks">
            {others.map(entry => (
              <PressBox key={entry.key} className="plp-block" label={`${entry.block.subjectName} ${PLAN_METHOD[entry.block.sessionType]} · ${entry.block.durationMinutes} minutes${isComplete(entry) ? ', done' : isSkipped(entry) ? ', skipped' : ''}`} onPress={() => onOpenBlock(entry)}>
                <span className="plp-art"><SubjectDrawing subject={entry.block.subjectName} size={58} maxWidth={56} maxHeight={60} /></span>
                <span className="plp-block-words">
                  <span className="t-row">{entry.block.subjectName}</span>
                  <span className="t-meta">{isComplete(entry) ? `Done, ${entry.block.durationMinutes} minutes` : isSkipped(entry) ? 'Skipped this time' : blockWords(entry)}</span>
                </span>
                {isComplete(entry) ? <AnswerTick /> : isSkipped(entry) ? <SkipForward className="ph-chev" size={20} strokeWidth={1.75} aria-hidden="true" /> : <ChevronRight className="ph-chev" size={20} strokeWidth={1.75} aria-hidden="true" />}
              </PressBox>
            ))}
          </div>
        ) : null}
        {!entries.length ? (
          <div className="plp-rest"><p className="t-row">No study blocks planned this week.</p><p className="t-sub">Adjust your plan when you’re ready to make some time.</p><Button onClick={onSettings}>Plan settings</Button></div>
        ) : !blocks.length ? (
          <div className="plp-rest" data-art="">
            <Artwork src="/assets/star-crew/companions/thinker.png" size={136} transparentBackground />
            <div><p className="t-row">{dates[day].key === today ? 'Today has a little more space.' : 'A day with a little more space.'}</p>
              <p className="t-sub">{restDays.includes(days[day]) ? 'Rest is part of the plan.' : 'Nothing is planned here.'}</p>
              <TextButton onClick={onSettings}>Adjust rest days</TextButton></div>
          </div>
        ) : null}
      </section>

      <List className="plp-more" label="Your plan">
        <Row title="The balance of your week" meta={`${plural(plannedSubjects.length, 'subject')}, ${planTime(planned)} planned`} onPress={() => inner.open('balance')} />
        <Row title="Plan settings" meta="Rest days and block length" onPress={onSettings} />
      </List>
    </div>
  );
}
